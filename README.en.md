<p align="center">
  <img src="assets/app-icon.png" alt="singletool logo" width="96" height="96" />
</p>

<h1 align="center">singletool</h1>

<p align="center">
  <a href="README.md">简体中文</a> &nbsp;|&nbsp; <strong>English</strong>
</p>

<p align="center">
  <strong>A clean, ready-to-use desktop utility workbench for Windows &amp; Linux</strong><br />
  <sub>Python 3.13 + PyWebView2 · Standalone executable (no Python required) · 11 utilities · 7 themes · 9 languages</sub>
</p>

<p align="center">
  <a href="https://github.com/hdggweg/singletool/releases/latest">
    <img src="https://img.shields.io/github/v/release/hdggweg/singletool?style=flat-square&label=Release&color=0062cc" alt="Latest Release" />
  </a>
  <img src="https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011%20%7C%20Linux-0078D4?style=flat-square" alt="Windows & Linux" />
  <img src="https://img.shields.io/badge/Stack-Python%203.13%20%2B%20WebView2-1f4638?style=flat-square" alt="Python + WebView2" />
  <img src="https://img.shields.io/badge/Tests-115%20passed-177a63?style=flat-square" alt="Tests" />
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-5c7369?style=flat-square" alt="MIT License" />
  </a>
  <a href="CHANGELOG.md">
    <img src="https://img.shields.io/badge/Changelog-View-5c7369?style=flat-square" alt="Changelog" />
  </a>
</p>

---

## Screenshots

| Performance Monitor · Frosted Glass | Time Tools · Millisecond Clock |
| :---: | :---: |
| ![Performance Monitor - Frosted Glass](docs/screenshots/perf-glass.png) | ![Time Tools - Millisecond Clock](docs/screenshots/clock-ms.png) |

| Random Draw · Wheel Mode | Dark Glass Theme |
| :---: | :---: |
| ![Random Draw - Wheel Mode](docs/screenshots/lottery-wheel.png) | ![Performance Monitor - Dark Glass](docs/screenshots/dark-glass.png) |

---

## Key Highlights

- **Zero-setup executables**: Prebuilt standalone binaries for Windows (`singletool.exe`) and Linux x86_64 (`singletool-linux-x86_64.tar.gz`) — **no Python installation required**.
- **7 Modern Themes**: Defaults to **Frosted Glass**, plus `Dark Glass`, `Minimal White`, `Warm Ivory`, `Celadon`, `Mist Blue`, and `Deep Black`, synced with Windows 11 DWM light/dark title bars.
- **9 Languages Built-In**: Instant switching with persistence — `简体中文`, `繁體中文`, `한국어`, `日本語`, `English`, `Français`, `Español`, `Deutsch`, and `Português`.
- **Millisecond Time Precision**: Analog clock, world clock, stopwatch, countdown, and Pomodoro all display `HH:MM:SS.mmm` with `tabular-nums` alignment and automatic pause when hidden.
- **Universal 3-Tier Time Sync**:
  1. Multi-region **SNTP (UDP 123)**: Queries Aliyun, Tencent, Cloudflare, Windows, and NTP Pool in parallel and picks the **lowest RTT** server.
  2. **HTTPS `Date` header fallback**: Works on restricted networks where UDP 123 is blocked.
  3. **Local clock fallback**: Graceful offline degradation with automatic retry.
- **Safety First**: Hosts editing elevates only a minimal helper process with backup verification and ACL preservation; close-guard protects active timers and unsaved edits.

---

## Included Utilities (5 Categories / 11 Tools)

| Category | Tool | Description |
| --- | --- | --- |
| **System** | Shutdown Timer | Schedule local shutdown by exact time or countdown with preview and cancel support |
| **System** | Performance | Live CPU total/per-core load & frequency, RAM specs, Intel/AMD/NVIDIA GPU usage/VRAM/temp, disk I/O, network throughput, process sorting, and battery status |
| **System** | Shortcuts | Built-in searchable library of 73 Windows 11 shortcuts with category filters and one-click copy |
| **Network** | Hosts Manager | Edit, validate, reset, back up, and safely restore system Hosts file |
| **Network** | Speed Test | Capped download/upload/HTTP latency test with live chart and cancel support |
| **Network** | Network Info | Local adapters (IPv4/IPv6, gateway, DNS, MAC, DHCP) plus multi-source public IP & geolocation |
| **Network** | Diagnostics | Ping, DNS lookup, and TCP port connectivity checks |
| **Image** | Image Toolbox | Batch convert, compress, and resize JPEG / PNG / WebP / ICO without overwriting originals |
| **Image** | QR Tools | Offline QR code generator (PNG export) and image decoder |
| **Time** | Time Tools | Unified **Analog Clock**, **World Clock**, **Stopwatch (laps)**, **Countdown**, and **Pomodoro** — all with millisecond precision |
| **Daily** | Random Draw | **Name List**, sparse **Number Range**, and weighted **Wheel** modes with presets, fullscreen stage, and history export |

---

## Quick Start

### Option 1: Download Prebuilt Binary (Recommended)

Go to [Releases](https://github.com/hdggweg/singletool/releases/latest) and download the package for your OS:

- **Windows**: Download **`singletool.exe`** and double-click to run (Windows 11 includes WebView2 by default).
  > If SmartScreen warns on first launch, right-click the file → **Properties** → check **Unblock**, or click **More info → Run anyway**.
- **Linux (x86_64)**: Download **`singletool-linux-x86_64.tar.gz`**, extract, and launch:
  ```bash
  tar -xzf singletool-linux-x86_64.tar.gz
  chmod +x singletool
  ./singletool
  ```
  > Requires GTK3 + WebKit2GTK (Ubuntu/Debian: `sudo apt install libwebkit2gtk-4.1-0 gir1.2-webkit2-4.1`).

### Option 2: Run from Source

1. Download the source code (`Code → Download ZIP` and extract) or clone via Git:

```bash
git clone https://github.com/hdggweg/singletool.git
cd singletool
```

2. Install dependencies and launch (Python 3.13+):

```bash
python -m pip install -r requirements.txt
python app.py
```

### Run Unit Tests

```bash
python -m unittest -q
```

All **115** unit tests currently pass.

### Build from Source

- **Windows**: `python -m PyInstaller --noconfirm --clean "singletool.spec"` → `dist/singletool.exe`
- **Linux**: Trigger the GitHub Actions workflow `.github/workflows/build-linux.yml` or run `python -m PyInstaller --noconfirm --clean singletool-linux.spec` on Ubuntu/Debian.

---

## Local Data Storage

- **Windows**: `%LOCALAPPDATA%\UtilityWorkbench` (kept for backward compatibility)
- **Linux**: `~/.local/share/singletool`

Stored files: `theme.json`, `language.json`, `settings.json`, `recent-tools.json`, and `backups/`.

---

## Changelog & Attribution

- Full version history: [CHANGELOG.md](CHANGELOG.md)
- Icon attribution: [assets/ATTRIBUTION.md](assets/ATTRIBUTION.md)
