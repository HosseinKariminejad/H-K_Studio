<div align="center">

<!-- Minimalist Dynamic Header Banner -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0d1428,50:1f3659,100:24bcef&height=220&section=header&text=H.K%20Studio&fontSize=64&fontColor=f7fcff&animation=fadeIn&fontAlignY=38&desc=Glass%20%E2%80%A2%20Liquid%20%E2%80%A2%20Neo%20Audio%20Studio&descAlignY=60&descSize=18" width="100%" alt="H.K Studio Banner"/>

<br/>

<!-- Minimalist Shields Badges -->
[![Python](https://img.shields.io/badge/Python-3.10%2B-0d1428?style=for-the-badge&logo=python&logoColor=24bcef)](https://www.python.org/)
[![Kivy](https://img.shields.io/badge/UI%20Engine-Kivy-0d1428?style=for-the-badge&logo=kivy&logoColor=24bcef)](https://kivy.org/)
[![Pygame](https://img.shields.io/badge/Audio%20Core-Pygame%20Mixer-0d1428?style=for-the-badge&logo=python&logoColor=24bcef)](https://www.pygame.org/)
[![Themes](https://img.shields.io/badge/Themes-16%20Presets-0d1428?style=for-the-badge&logo=materialdesignicons&logoColor=24bcef)](#-visual-themes-matrix)
[![Bidi](https://img.shields.io/badge/RTL%20%26%20BiDi-Native%20Persian-0d1428?style=for-the-badge&logo=googletranslate&logoColor=24bcef)](#-persian-rtl--typography-engine)

<br/>

**A next-generation desktop audio player blending Glassmorphism, Neumorphism, and Fluid Motion.**  
*Crafted with pure Python, real-time audio seeking, 16 atmospheric themes, and native RTL Persian typography.*

[Features](#-core-features) • [Architecture](#-system-architecture) • [Themes](#-visual-themes-matrix) • [Installation](#-quick-start) • [Controls](#-shortcuts--console-commands)

</div>

---

## ✦ Overview

**H.K Studio** (`MusicPlaye.py`) reimagines local desktop audio playback by replacing rigid, legacy widgets with a custom-rendered **Neo-Glassmorphic** canvas. Built on top of **Kivy** and **Pygame Mixer**, every surface—from floating liquid background blobs to dual-shadowed tactile transport buttons—is dynamically drawn and shaded in real time.

> *"Minimalism isn't the lack of power; it's the clarity of execution."*

---

## ⚡ Core Features

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🎧 Precision Audio Engine</h3>
      <ul>
        <li><b>Dual-Backend Architecture:</b> Primary playback powered by <code>pygame.mixer</code> with automatic fallback to Kivy's native <code>SoundLoader</code>.</li>
        <li><b>True Scrubbing & Seeking:</b> Frame-accurate timeline dragging with live timestamp preview and zero-reset pause/resume states.</li>
        <li><b>Multi-Format Support:</b> Seamless decoding for <code>.mp3</code>, <code>.wav</code>, <code>.ogg</code>, <code>.flac</code>, <code>.m4a</code>, and <code>.aac</code>.</li>
        <li><b>Smart Queue Management:</b> Automatic track progression with cyclic Next/Previous navigation.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>💎 Liquid Neo-Glass UI</h3>
      <ul>
        <li><b>Dynamic Liquid Backdrop:</b> Real-time trigonometric animation of ambient translucent spheres behind frosted glass cards.</li>
        <li><b>Custom Vector Widgets:</b> Bespoke <code>GlassCard</code>, <code>NeoGlassButton</code>, and pulsing <code>IconTransportButton</code> primitives.</li>
        <li><b>16 Hand-Crafted Themes:</b> Instant palette switching plus a full RGBA <code>ColorPicker</code> for custom accent overrides.</li>
        <li><b>Persistent State:</b> JSON & CSV storage for user preferences, imported libraries, playlists, and liked tracks.</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🖋️ Persian RTL & Typography Engine</h3>
      <ul>
        <li><b>BiDi Text Shaping:</b> Automatic glyph reshaping via <code>arabic_reshaper</code> and <code>python-bidi</code> for crisp Persian rendering.</li>
        <li><b>OS Font Auto-Discovery:</b> Scans Windows, macOS, and Linux font directories automatically.</li>
        <li><b>Dual-Script Fallback:</b> Intelligently pairs Persian fonts (like <i>B Nazanin</i>) with clean Latin UI fonts when mixed text appears.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>📂 Library & Command Console</h3>
      <ul>
        <li><b>Instant Search & Filter:</b> Real-time filtering across local directories, imported external files, and custom CSV playlists.</li>
        <li><b>Favorites System:</b> One-click track liking persisted in <code>liked_tracks.csv</code>.</li>
        <li><b>Built-in Dev Console:</b> Execute quick administrative commands (<code>RESET_THEME</code>, <code>CLEAR_LIKED</code>, <code>RESTART</code>).</li>
      </ul>
    </td>
  </tr>
</table>

---

## 🏛️ System Architecture

```mermaid
graph TD
    subgraph UI ["🎨 Presentation Layer (Kivy Canvas)"]
        S1[StartScreen]
        S2[PlayScreen + SeekTimeline]
        S3[PlaylistScreen & Search]
        S4[LikedScreen]
        S5[ThemeAndFontScreen]
        S6[MoreSettingsScreen]
        BG[LiquidBackdropScreen<br/>Animated Sine/Cosine Blobs]
    end

    subgraph CORE ["⚙️ Core Logic & Engines"]
        AE[AudioEngine<br/>Monotonic Clock & Queue]
        FS[SystemFontScanner<br/>Cross-Platform Font Indexer]
        BD[BiDi & Persian Shaper]
    end

    subgraph BACKEND ["🔊 Audio & Storage Backends"]
        PG[(Pygame Mixer)]
        KV[(Kivy SoundLoader)]
        DB[(JSON & CSV Storage<br/>Settings / Library / Playlists)]
    end

    S1 & S2 & S3 & S4 & S5 & S6 --> BG
    S2 <--> AE
    AE --> PG
    AE -. Fallback .-> KV
    S3 & S4 & S5 & S6 <--> DB
    S5 <--> FS
    BG --> BD
```

---

## 🎨 Visual Themes Matrix

H.K Studio ships with **16 curated color palettes**, each defining background depth, three liquid aura layers, frosted glass opacity, inner/outer neumorphic shadows, and accent highlights:

| Dark & Neon Themes | Glass & Atmospheric Themes | Warm & Light Themes |
| :--- | :--- | :--- |
| 🌊 **Liquid Glass** *(Default)* | ❄️ **Neo Frost** | ☀️ **Daylight Glass** *(Light Mode)* |
| 🌌 **Aurora Glass** | 🌊 **Oceanic Depth** | ☁️ **Ivory Cloud** *(Light Mode)* |
| 🔮 **Cyber Violet** | 🍃 **Mint Breeze** | 🔥 **Solar Pulse** |
| 🟢 **Matrix Emerald** | 🏔️ **Nordic Slate** | 👑 **Midnight Gold** |
| ⚡ **Cobalt Pulse** | 🌸 **Sakura Glass** | 🌅 **Amber Dusk** |
| 🍷 **Crimson Velvet** | | |

> 💡 **Custom Accent Override:** Any preset can be customized using the built-in **RGBA Color Picker** in the *Theme & Font* screen.

---

## 🚀 Quick Start

### 1. Prerequisites
Ensure you have **Python 3.10+** installed on Windows, macOS, or Linux.

### 2. Install Dependencies
Install the core framework alongside the recommended audio and Persian text-shaping packages:

```bash
pip install kivy pygame arabic-reshaper python-bidi
```

*(Note: `tkinter` is included with standard Python installations on Windows/macOS and provides native OS file dialogs. On Debian/Ubuntu Linux, install via `sudo apt install python3-tk`.)*

### 3. Run the Application

```bash
python MusicPlaye.py
```

---

## 🗂️ Project Data Structure

Upon first launch, H.K Studio automatically initializes its lightweight local workspace alongside `MusicPlaye.py`:

```text
H.K-Studio/
├── 📄 MusicPlaye.py              # Main application source (UI, Audio Engine, Themes)
├── ⚙️ hk_studio_settings.json    # Active theme, custom RGBA accent, font path & size
├── 📚 hk_studio_library.json     # Paths to externally imported audio tracks
├── ❤️ liked_tracks.csv           # Saved favorite tracks list
├── 📁 playlists/                 # Custom CSV playlists directory (*.csv)
└── 📁 fonts/                     # Optional local custom .ttf / .otf fonts
```

---

## ⌨️ Shortcuts & Console Commands

### Keyboard Shortcuts
| Key | Action | Context |
| :---: | :--- | :--- |
| `Space` | **Play / Pause** toggle | Active whenever a track is loaded and no text input is focused |

### Built-in Command Console
Navigate to **Advanced Settings & Console** (`MoreSettingsScreen`) to execute system commands:

| Command | Description |
| :--- | :--- |
| `HELP` | Displays all available console commands. |
| `HK` | Displays the studio welcome signature. |
| `RESET_THEME` | Resets theme to *Liquid Glass*, clears custom accent, and restores `16px` default font size. |
| `CLEAR_LIKED` | Purges all entries from `liked_tracks.csv`. |
| `RESTART` / `R` | Hot-restarts the application process cleanly. |
| `EXIT` | Terminates the audio engine and closes the window. |

---

## 🛠️ Technical Highlights

- **Drift-Free Playback Timer:** Uses `time.monotonic()` deltas inside a `50ms` Kivy clock loop to keep the visual timeline synchronized with audio hardware even during pause/seek cycles.
- **Responsive DP Scaling:** All paddings, corner radii, borders, and dynamic font sizes (`10px`–`42px`) scale cleanly using `kivy.metrics.dp`.
- **Zero-Asset Vector Graphics:** Play, Pause, Stop, Next, and Previous icons are mathematically rendered via Kivy canvas `Triangle` and `RoundedRectangle` primitives—requiring zero external PNG/SVG icon files.

---

<div align="center">

<!-- Minimalist Footer Wave -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:24bcef,50:1f3659,100:0d1428&height=110&section=footer" width="100%" alt="Footer"/>

**Built with precision for audiophiles & minimalists • H.K Studio**

</div>