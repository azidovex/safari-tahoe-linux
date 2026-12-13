# Safari Tahoe 27 for Ubuntu

A native Linux desktop browser crafted to bring **macOS Safari 27 (Tahoe Liquid Glass)** aesthetics and workflow to Ubuntu, powered by **GTK 3** and the open-source **WebKit2GTK 4.1 (WebKit 2.52)** rendering engine.

## Features
- **Open-Source WebKit Engine:** Hardware-accelerated WebKit2GTK with smooth scrolling, WebGL, Intelligent Tracking Prevention (ITP), and built-in WebKit Web Inspector.
- **Tahoe 27 Liquid Glass UI:** Grouped frosted glass toolbar pills, floating capsule Smart Search Field with centered domain display, adaptive active-webpage toolbar tinting, and high-blur translucent surfaces.
- **Chrome-Style Window Controls:** Clean far-right Minimize, Maximize/Restore, and Close controls that automatically adapt to the active toolbar color and contrast.
- **Interactive Start Page (`safari://start`):** Balanced 8-column Favorites squircles, clickable Privacy Report modal, Frequently Visited, Reading List, and a subtle Customize Start Page popover with live cross-fading wallpapers (`Tahoe Glass`, `Tahoe Dusk`, `Minimal`).
- **Complete `safari://settings` (and `safari://setting`):** Horizontal macOS Safari Settings top icon bar with all 11 standard tabs (**General, Tabs, AutoFill, Passwords, Search, Security, Privacy, Websites, Profiles, Extensions, Advanced**) + **Developer** & **Feature Flags**, custom Liquid Glass dropdowns, and live persistence.
- **Built-In Pages & Tools:** `safari://history`, `safari://bookmarks`, `safari://downloads`, `safari://about`, all 7 Offline/Error pages, Tahoe Reader View (Summary, TOC, 4 themes), Distraction Control, Private Browsing (`Ctrl+Shift+N`), custom macOS Liquid Glass right-click context menu, Safari Menu with Developer tools, and smooth tab animations.

## Requirements (Ubuntu 24.04 / 26.04)
- Python 3
- `gir1.2-gtk-3.0`
- `gir1.2-webkit2-4.1`

## Quick Start
```bash
git clone https://github.com/azidovex/safari-tahoe-linux.git
cd safari-tahoe-linux
chmod +x launch.sh
./launch.sh
```

## Keyboard Shortcuts
| Shortcut | Action |
| :--- | :--- |
| `Ctrl+T` / `Ctrl+W` | New Tab / Close Tab |
| `Ctrl+Shift+T` | Reopen Closed Tab |
| `Ctrl+L` | Focus Smart Search Field |
| `Ctrl+,` | Open `safari://settings` |
| `Ctrl+Shift+N` | New Private Window |
| `Ctrl+Shift+B` | Toggle Sidebar |
| `Ctrl+Shift+R` | Toggle Reader View |
| `Ctrl+Shift+I` | Show Web Inspector |
| `Ctrl+F` | Floating Find Bar |
| `Alt+Left` / `Alt+Right` | Back / Forward |
| `F11` | Fullscreen |
