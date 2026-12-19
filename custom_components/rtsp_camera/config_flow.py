"""Config flow for the RTSP Camera integration."""

from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit, urlunsplit

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig

from .const import CONF_SNAPSHOT_URL, CONF_STREAM_URL, DOMAIN

DEFAULT_NAME = "RTSP Camera"


def derive_snapshot_url(stream_url: str) -> str:
    """Derive the phone's HTTP snapshot URL from its RTSP URL.

    The app serves both RTSP and `GET /snapshot.jpg` on the same port.
    """
    parts = urlsplit(stream_url)
    host = parts.hostname or ""
    if ":" in host and not host.startswith("["):
        host = f"[{host}]"
    port = parts.port or 554
    return urlunsplit(("http", f"{host}:{port}", "/snapshot.jpg", "", ""))


def _user_schema(defaults: dict[str, Any] | None = None) -> vol.Schema:
    defaults = defaults or {}
    return vol.Schema(
        {
            vol.Required(
                CONF_NAME, default=defaults.get(CONF_NAME, DEFAULT_NAME)
            ): TextSelector(TextSelectorConfig()),
            vol.Required(
                CONF_STREAM_URL, default=defaults.get(CONF_STREAM_URL, "")
            ): TextSelector(TextSelectorConfig()),
            vol.Optional(
                CONF_SNAPSHOT_URL, default=defaults.get(CONF_SNAPSHOT_URL, "")
            ): TextSelector(TextSelectorConfig()),
        }
    )


class RtspCameraConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for an RTSP Camera app phone."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            name = user_input[CONF_NAME].strip() or DEFAULT_NAME
            stream_url = user_input[CONF_STREAM_URL].strip()
            snapshot_url = (user_input.get(CONF_SNAPSHOT_URL) or "").strip()

            if not stream_url.lower().startswith(("rtsp://", "rtsps://")):
                errors[CONF_STREAM_URL] = "invalid_stream_url"
            else:
                if not snapshot_url:
                    try:
                        snapshot_url = derive_snapshot_url(stream_url)
                    except ValueError:
                        errors[CONF_STREAM_URL] = "invalid_stream_url"
                if not errors and not snapshot_url.lower().startswith(
                    ("http://", "https://")
                ):
                    errors[CONF_SNAPSHOT_URL] = "invalid_snapshot_url"

            if not errors:
                await self.async_set_unique_id(stream_url)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=name,
                    data={
                        CONF_NAME: name,
                        CONF_STREAM_URL: stream_url,
                        CONF_SNAPSHOT_URL: snapshot_url,
                    },
                )

            return self.async_show_form(
                step_id="user",
                data_schema=_user_schema(user_input),
                errors=errors,
            )

        return self.async_show_form(step_id="user", data_schema=_user_schema())
