<div align="center">

<img src="assets/app-icon.png" alt="singletool logo" width="96" height="96" />

# singletool

**A clean, fast, ready-to-use desktop utility workbench for Windows &amp; Linux**

<sub>No Python required · 11 everyday utilities · 7 frosted/minimal themes · 9 languages · System tray</sub>

<br />

<p>
  <a href="README.md">简体中文</a> &nbsp;|&nbsp; <strong>English</strong>
</p>

<p>
  <a href="https://github.com/hdggweg/singletool/releases/latest">
    <img src="https://img.shields.io/github/v/release/hdggweg/singletool?style=flat-square&label=Release&color=0062cc" alt="Latest Release" />
  </a>
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11%20%7C%20Linux-0078D4?style=flat-square" alt="Platform" />
  <img src="https://img.shields.io/badge/Python-3.13%20%2B%20WebView2-1f4638?style=flat-square" alt="Tech Stack" />
  <img src="https://img.shields.io/badge/i18n-9%20Languages-6f42c1?style=flat-square" alt="Languages" />
  <img src="https://img.shields.io/badge/Tests-116%20passed-177a63?style=flat-square" alt="Tests" />
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-5c7369?style=flat-square" alt="MIT License" />
  </a>
</p>

<p>
  <a href="https://github.com/hdggweg/singletool/releases/latest"><strong>Download v1.4.0</strong></a>
  &nbsp;·&nbsp;
  <a href="#screenshots">Screenshots</a>
  &nbsp;·&nbsp;
  <a href="#utilities">Utilities</a>
  &nbsp;·&nbsp;
  <a href="#quick-start">Quick Start</a>
  &nbsp;·&nbsp;
  <a href="CHANGELOG.md">Changelog</a>
</p>

</div>

---

## Why singletool?

Everyday desktop tasks rarely need bloated software suites. **singletool** packs 11 focused, privacy-first local utilities into one calm, modern desktop app — **no ads, no telemetry, no accounts, and no Python installation required**.

### Highlights

- **Ready-to-run builds**: Choose between a Windows single-file EXE, an instant-launch Windows portable ZIP (`--onedir`), or a native Linux x86_64 archive.
- **7 Polished Themes**: Defaults to **Frosted Glass**, plus `Dark Glass`, `Minimal White`, `Warm Ivory`, `Celadon`, `Mist Blue`, and `Deep Black`, synced with Windows 11 DWM light/dark title bars.
- **9 Built-In Languages**: Instant switching with persistence — `简体中文`, `繁體中文`, `한국어`, `日本語`, `English`, `Français`, `Español`, `Deutsch`, and `Português` (**346 keys + live telemetry phrases + all 73 shortcut titles**).
- **Millisecond Time & 3-Tier Sync**: Analog clock, world clock, stopwatch, countdown, and Pomodoro all render `HH:MM:SS.mmm`, backed by **multi-region SNTP (lowest RTT) → HTTPS `Date` header fallback → local clock fallback**.
- **System Tray Resident**: Closing the window hides it to the Windows system tray so timers and monitoring keep running in the background; double-click or right-click the tray icon to restore or quit.
- **Thoughtful UX & Safety**:
  - Remembers your **last opened tool** (defaults to **Performance** on first launch).
  - **Customize sidebar**: Hide tools you don't use from the **Customize** button.
  - **Lottery auto-draft**: Names, number ranges, wheel options, and prize settings persist locally so you never lose work mid-event.
  - **Fast & light**: Async Windows PDH telemetry (**4.1 ms** steady-state `perf_snapshot`), incremental i18n DOM observer, and auto-pause when hidden.
  - **Safe by design**: Hosts edits elevate only a minimal helper with backup + ACL preservation; image conversions never overwrite source files.
  - **One-click update check**: Click the version tag in the sidebar footer to check GitHub Releases.

---

## Screenshots

| Performance Monitor · Frosted Glass | Time Tools · Millisecond Clock |
| :---: | :---: |
| ![Performance Monitor - Frosted Glass](docs/screenshots/perf-glass.png) | ![Time Tools - Millisecond Clock](docs/screenshots/clock-ms.png) |

| Random Draw · Wheel Mode | Dark Glass Theme |
| :---: | :---: |
| ![Random Draw - Wheel Mode](docs/screenshots/lottery-wheel.png) | ![Performance Monitor - Dark Glass](docs/screenshots/dark-glass.png) |

---

## Utilities (5 Categories / 11 Tools)

| Category | Tool | Capabilities |
| --- | --- | --- |
| **System** | **Shutdown Timer** | Schedule local shutdown by exact time or countdown with preview & cancel |
| **System** | **Performance** | Live CPU total/per-core load & frequency, RAM specs, Intel/AMD/NVIDIA GPU usage/VRAM/temp, disk I/O, network rates, process sorting, and battery status |
| **System** | **Shortcuts** | Searchable reference of 73 Windows 11 shortcuts with categories and one-click copy |
| **Network** | **Hosts Manager** | Edit, validate, reset, back up, and safely restore system Hosts file |
| **Network** | **Speed Test** | Capped download, upload, and HTTP latency test with live chart and cancel |
| **Network** | **Network Info** | Local adapters (IPv4/IPv6, gateway, DNS, MAC, DHCP) plus multi-source public IP & geolocation |
| **Network** | **Diagnostics** | Ping, DNS lookup, and TCP port connectivity tests |
| **Image** | **Image Toolbox** | Batch convert, compress, and resize JPEG / PNG / WebP / ICO without overwriting originals |
| **Image** | **QR Tools** | Offline QR generator (PNG export) and local image decoder |
| **Time** | **Time Tools** | Unified **Analog Clock**, **World Clock**, **Stopwatch (laps)**, **Countdown**, and **Pomodoro** — all in milliseconds |
| **Daily** | **Random Draw** | **Name List**, sparse **Number Range**, and weighted **Wheel** with presets, fullscreen stage, auto-drafts, and history export |

---

## Quick Start

### Option 1: Download Prebuilt Binary (Recommended)

Visit **[GitHub Releases](https://github.com/hdggweg/singletool/releases/latest)**:

| Platform / Package | File | Best For |
| --- | --- | --- |
| **Windows Portable (Instant Launch)** | `singletool-portable-win64.zip` | **Fastest startup & fewer AV false positives** (extract & run `singletool.exe`) |
| **Windows Single-File** | `singletool.exe` | Drop on a desktop or USB drive and double-click (~1s unpack on launch) |
| **Linux (x86_64)** | `singletool-linux-x86_64.tar.gz` | Ubuntu / Debian desktop (includes `.sha256` checksum) |

**Linux launch:**

```bash
tar -xzf singletool-linux-x86_64.tar.gz
chmod +x singletool
./singletool
```

> **Runtime notes**:
> - Windows 11 includes Edge WebView2 by default; stripped Windows 10 builds may need Microsoft Edge WebView2 Runtime.
> - Linux requires GTK3 + WebKit2GTK (Ubuntu/Debian: `sudo apt install libwebkit2gtk-4.1-0 gir1.2-webkit2-4.1`).

### Option 2: Run from Source

1. Download via **`Code → Download ZIP`** and extract, or clone with Git:

```bash
git clone https://github.com/hdggweg/singletool.git
cd singletool
```

2. Install dependencies and launch (Python 3.13+):

```bash
python -m pip install -r requirements.txt
python app.py
```

### Tests & Building

```bash
# Run all 116 unit tests
python -m unittest -q

# Build Windows single-file EXE -> dist/singletool.exe
python -m PyInstaller --noconfirm --clean singletool.spec

# Build Windows portable folder -> dist/singletool-portable/
python -m PyInstaller --noconfirm singletool-onedir.spec
```

Linux binaries are built automatically by `.github/workflows/build-linux.yml` whenever a `v*` tag is pushed.

---

## Platform Parity (Windows vs Linux)

| Feature | Windows | Linux (x86_64) |
| --- | :---: | :---: |
| Time / Lottery / Image / QR / Speed / Diagnostics / 9 langs / 7 themes | ✅ | ✅ |
| Performance (CPU / RAM / Disk / Net / Processes) | ✅ | ✅ |
| Temperature & GPU probes | ✅ (PDH / `nvidia-smi`) | 🟡 (`sensors_temperatures` / optional `nvidia-smi`) |
| Shutdown Timer | ✅ (`shutdown.exe`) | ✅ (`shutdown -h`, requires permission) |
| Hosts File Editing | ✅ (elevated UAC helper) | 🟡 (read-only view; edit via `sudo`/terminal) |
| System Tray & Close Behavior Toggle | ✅ | ⚪ (exits directly) |

---

## FAQ

<details>
<summary><strong>Why does Windows SmartScreen show an "Unknown publisher" warning?</strong></summary>
<br />
This open-source app is signed with a self-signed certificate (timestamped via DigiCert) rather than a paid commercial CA certificate. Right-click the file → <strong>Properties</strong> → check <strong>Unblock</strong>, or click <strong>More info → Run anyway</strong>.
</details>

<details>
<summary><strong>Does closing the window exit the app?</strong></summary>
<br />
On Windows, clicking the close button hides the window to the <strong>system tray</strong> so timers and monitoring keep running. Double-click the tray icon to restore it, or right-click and choose quit to exit completely.
</details>

<details>
<summary><strong>Where are settings and drafts stored?</strong></summary>
<br />
Everything stays strictly local on your machine:
<ul>
  <li><strong>Windows</strong>: <code>%LOCALAPPDATA%\UtilityWorkbench</code> (kept for backward compatibility)</li>
  <li><strong>Linux</strong>: <code>~/.local/share/singletool</code></li>
</ul>
Files: <code>theme.json</code>, <code>language.json</code>, <code>prefs.json</code>, <code>lottery-draft.json</code>, <code>recent-tools.json</code>, <code>settings.json</code>, and <code>backups/</code>.
</details>

---

## Changelog & License

- Full version history: [CHANGELOG.md](CHANGELOG.md)
- Icon attribution: [assets/ATTRIBUTION.md](assets/ATTRIBUTION.md)
- Licensed under the **[MIT License](LICENSE)**.
