# RTSP Camera — Home Assistant integration

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=cichowlasp&repository=rtsp-camera-integration&category=integration)
[![Validate](https://github.com/cichowlasp/rtsp-camera-integration/actions/workflows/validate.yaml/badge.svg)](https://github.com/cichowlasp/rtsp-camera-integration/actions/workflows/validate.yaml)

Custom Home Assistant integration for the **RTSP Camera** phone app. It exposes the phone as a Home Assistant camera entity with **two-way audio**, so Home Assistant 2026.11+ can show the **Talk** button on the camera live view.

## Features

- Live H.264 + AAC stream from the phone over RTSP.
- Still-image snapshots for camera cards and dashboards.
- Two-way audio through go2rtc over the RTSP backchannel: wideband 16 kHz `L16` PCM with `G.711 PCMU/PCMA` fallback.
- The phone appears as its own device and becomes unavailable when it stops responding.
- Local brand icon and logo included.

## Requirements

- Home Assistant **2026.11 or newer** (required for the Talk button and the Marketplace).
- The **RTSP Camera** phone app running and streaming on the same network:
  - [App Store](https://apps.apple.com/app/id6824245126)
  - [Google Play](https://play.google.com/store/apps/details?id=com.cichowlasp.rtspcamera)
- **Settings → System → Labs → Two-way audio** enabled in Home Assistant.
- Microphone access in a browser requires a **secure context** (HTTPS or `localhost`). Use your HTTPS external URL, Home Assistant Cloud, Cloudflared, or Tailscale Serve when accessing Home Assistant over the local network.

## Installation

### HACS (custom repository)

1. In Home Assistant, open **HACS** (or **Marketplace** on 2026.11+).
2. Open the menu → **Custom repositories**.
3. Add `https://github.com/cichowlasp/rtsp-camera-integration` with category **Integration**.
4. Install **RTSP Camera** and restart Home Assistant.

Or use the My Home Assistant badge above to open the repository directly in HACS / Marketplace.

### Manual

Copy `custom_components/rtsp_camera` into your Home Assistant `config/custom_components/` folder and restart Home Assistant.

## Configuration

1. Go to **Settings → Devices & Services → Add Integration → RTSP Camera**.
2. Enter the RTSP stream URL shown in the phone app, for example `rtsp://192.168.1.50:8554/stream`.
3. Optionally override the snapshot URL. By default it is derived as `http://<same host and port>/snapshot.jpg`.
4. Open the camera live view and press **Start talking**.

Give the phone a static IP (or DHCP reservation) so the URLs stay stable. The backchannel is a separate RTSP session initiated by go2rtc; the phone advertises it as an `a=sendonly` audio track. No WebRTC or ONVIF code runs in the app.

## Troubleshooting

- **Camera unavailable:** check that the phone is streaming and reachable at the configured RTSP URL.
- **Talk button missing:** make sure Home Assistant is 2026.11+, **Labs → Two-way audio** is enabled, and the microphone permission is allowed.
- **Browser blocks the microphone:** open Home Assistant over HTTPS (or `localhost`); plain HTTP on a LAN IP is not a secure context.

## Versioning

The integration version in `custom_components/rtsp_camera/manifest.json` matches the release tag. Releases are published on GitHub and picked up by HACS / the Marketplace.
