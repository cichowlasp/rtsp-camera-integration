"""Camera platform for the RTSP Camera app."""

from __future__ import annotations

import asyncio
from datetime import timedelta
import logging

import aiohttp

from homeassistant.components.camera import (
    Camera,
    CameraEntityCapabilities,
    CameraEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_SNAPSHOT_URL, CONF_STREAM_URL, DOMAIN

_LOGGER = logging.getLogger(__name__)

SNAPSHOT_TIMEOUT = 10
SCAN_INTERVAL = timedelta(seconds=30)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the RTSP camera from a config entry."""
    data = entry.data
    async_add_entities(
        [
            RtspCamera(
                entry,
                name=data.get(CONF_NAME) or entry.title,
                stream_url=data[CONF_STREAM_URL],
                snapshot_url=data[CONF_SNAPSHOT_URL],
            )
        ]
    )


class RtspCamera(Camera):
    """An RTSP camera that advertises two-way audio to Home Assistant.

    Stream delivery and the WebRTC <-> RTSP backchannel translation are handled
    by go2rtc through Home Assistant's camera WebRTC provider. The entity only
    has to expose the RTSP source and declare that it accepts audio.
    """

    _attr_supported_features = CameraEntityFeature.STREAM
    _attr_camera_entity_capabilities = CameraEntityCapabilities(two_way_audio=True)
    _attr_should_poll = True

    def __init__(
        self,
        entry: ConfigEntry,
        *,
        name: str,
        stream_url: str,
        snapshot_url: str,
    ) -> None:
        """Initialize the camera."""
        super().__init__()
        self._attr_name = name
        self._attr_unique_id = entry.entry_id
        self._attr_available = True
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=name,
            manufacturer="RTSP Camera",
            model="Phone RTSP camera",
            # HA requires an HTTP(S) URL here; the RTSP stream URL is rejected.
            configuration_url=snapshot_url,
        )
        self._stream_url = stream_url
        self._snapshot_url = snapshot_url

    def _set_available(self, available: bool) -> None:
        """Update availability, refreshing state when the entity is attached."""
        if self._attr_available == available:
            return
        self._attr_available = available
        if self.hass is not None and self.entity_id:
            self.async_write_ha_state()

    async def async_update(self) -> None:
        """Poll the snapshot endpoint to keep entity availability fresh."""
        self._attr_available = await self._probe_snapshot()

    async def _probe_snapshot(self) -> bool:
        """Return whether the phone's snapshot endpoint responds successfully."""
        session = async_get_clientsession(self.hass)
        try:
            async with asyncio.timeout(SNAPSHOT_TIMEOUT):
                async with session.get(self._snapshot_url) as response:
                    response.close()
                    return response.status == 200
        except (TimeoutError, aiohttp.ClientError) as err:
            _LOGGER.debug("Snapshot probe failed: %s", err)
            return False

    async def stream_source(self) -> str | None:
        """Return the RTSP URL the phone is serving."""
        return self._stream_url

    async def async_camera_image(
        self, width: int | None = None, height: int | None = None
    ) -> bytes | None:
        """Fetch the latest JPEG snapshot from the phone."""
        session = async_get_clientsession(self.hass)
        try:
            async with asyncio.timeout(SNAPSHOT_TIMEOUT):
                async with session.get(self._snapshot_url) as response:
                    if response.status != 200:
                        _LOGGER.debug(
                            "Snapshot request failed with status %s", response.status
                        )
                        self._set_available(False)
                        return None
                    image = await response.read()
                    self._set_available(True)
                    return image
        except (TimeoutError, aiohttp.ClientError) as err:
            _LOGGER.debug("Snapshot request failed: %s", err)
            self._set_available(False)
            return None
