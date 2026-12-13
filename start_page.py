"""Authentic macOS Safari 27 (Tahoe, Liquid Glass) Start Page & Private Browsing Page.

Aligned with Safari Looks specifications (Design.md, pages-details.md, animation.md).
"""

import html
import json
import urllib.parse


def _svg_data_uri(svg_str: str) -> str:
    encoded = urllib.parse.quote(" ".join(svg_str.split()))
    return f"url('data:image/svg+xml;utf8,{encoded}')"


# Built-in macOS Tahoe 27 Liquid Glass backdrops (selected inside Customize popover only)
WALLPAPER_BACKDROPS = {
    "tahoe_glass": {
        "label": "Tahoe Glass",
        "light": _svg_data_uri("""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1200" preserveAspectRatio="xMidYMid slice">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0.85" y2="1">
      <stop offset="0%" stop-color="#dceaf8"/>
      <stop offset="40%" stop-color="#e9f2fb"/>
      <stop offset="74%" stop-color="#f0f5fc"/>
      <stop offset="100%" stop-color="#e4edf7"/>
    </linearGradient>
    <radialGradient id="sunGlow" cx="76%" cy="18%" r="48%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.90"/>
      <stop offset="55%" stop-color="#eef6ff" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#dceaf8" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="mistGlow" cx="22%" cy="32%" r="45%">
      <stop offset="0%" stop-color="#b8d7f5" stop-opacity="0.40"/>
      <stop offset="100%" stop-color="#b8d7f5" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ridge1" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#8bb8e2" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#c6ddf3" stop-opacity="0.14"/>
    </linearGradient>
    <linearGradient id="ridge2" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#6fa3d6" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#b8d5ef" stop-opacity="0.15"/>
    </linearGradient>
    <linearGradient id="lake" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#a5c9ea" stop-opacity="0.24"/>
      <stop offset="50%" stop-color="#d5e6f7" stop-opacity="0.36"/>
      <stop offset="100%" stop-color="#eaf2fa" stop-opacity="0.56"/>
    </linearGradient>
  </defs>
  <rect width="1920" height="1200" fill="url(#sky)"/>
  <rect width="1920" height="1200" fill="url(#sunGlow)"/>
  <rect width="1920" height="1200" fill="url(#mistGlow)"/>
  <path d="M0 780 C320 620, 620 710, 960 640 C1280 575, 1600 660, 1920 610 L1920 1200 L0 1200 Z" fill="url(#ridge1)"/>
  <path d="M0 865 C380 735, 760 830, 1140 760 C1480 698, 1730 760, 1920 740 L1920 1200 L0 1200 Z" fill="url(#ridge2)"/>
  <path d="M0 935 C480 895, 960 950, 1440 915 C1680 898, 1820 912, 1920 918 L1920 1200 L0 1200 Z" fill="url(#lake)"/>
</svg>
"""),
        "dark": _svg_data_uri("""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1200" preserveAspectRatio="xMidYMid slice">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0.85" y2="1">
      <stop offset="0%" stop-color="#0d1724"/>
      <stop offset="45%" stop-color="#132234"/>
      <stop offset="100%" stop-color="#141c28"/>
    </linearGradient>
    <radialGradient id="moonGlow" cx="75%" cy="18%" r="46%">
      <stop offset="0%" stop-color="#4e8fd8" stop-opacity="0.22"/>
      <stop offset="55%" stop-color="#2a5585" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#0d1724" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="auroraGlow" cx="22%" cy="30%" r="44%">
      <stop offset="0%" stop-color="#3568a8" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#0d1724" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ridge1" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#1f426b" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#0f1b2b" stop-opacity="0.80"/>
    </linearGradient>
    <linearGradient id="ridge2" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#295280" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#0c1522" stop-opacity="0.86"/>
    </linearGradient>
    <linearGradient id="lake" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#1b385a" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#0c131d" stop-opacity="0.90"/>
    </linearGradient>
  </defs>
  <rect width="1920" height="1200" fill="url(#sky)"/>
  <rect width="1920" height="1200" fill="url(#moonGlow)"/>
  <rect width="1920" height="1200" fill="url(#auroraGlow)"/>
  <path d="M0 780 C320 620, 620 710, 960 640 C1280 575, 1600 660, 1920 610 L1920 1200 L0 1200 Z" fill="url(#ridge1)"/>
  <path d="M0 865 C380 735, 760 830, 1140 760 C1480 698, 1730 760, 1920 740 L1920 1200 L0 1200 Z" fill="url(#ridge2)"/>
  <path d="M0 935 C480 895, 960 950, 1440 915 C1680 898, 1820 912, 1920 918 L1920 1200 L0 1200 Z" fill="url(#lake)"/>
</svg>
"""),
        "theme_color_light": "#dceaf8",
        "theme_color_dark": "#0e1927",
        "swatch_light": "linear-gradient(135deg, #c7e1fa 0%, #eef5fc 55%, #a7cceb 100%)",
        "swatch_dark": "linear-gradient(135deg, #0d1724 0%, #1d3c61 60%, #0c131d 100%)",
    },
    "tahoe_dusk": {
        "label": "Tahoe Dusk",
        "light": _svg_data_uri("""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1200" preserveAspectRatio="xMidYMid slice">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0.9" y2="1">
      <stop offset="0%" stop-color="#f2dfd8"/>
      <stop offset="44%" stop-color="#f3e8e6"/>
      <stop offset="100%" stop-color="#dde6f5"/>
    </linearGradient>
    <radialGradient id="glow" cx="72%" cy="20%" r="48%">
      <stop offset="0%" stop-color="#fff4eb" stop-opacity="0.88"/>
      <stop offset="60%" stop-color="#f8d8c8" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#f2dfd8" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="m1" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#b998b8" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#d8cbe3" stop-opacity="0.16"/>
    </linearGradient>
    <linearGradient id="m2" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#8da0cc" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="#cad6ec" stop-opacity="0.20"/>
    </linearGradient>
  </defs>
  <rect width="1920" height="1200" fill="url(#sky)"/>
  <rect width="1920" height="1200" fill="url(#glow)"/>
  <path d="M0 790 C360 645, 720 740, 1080 655 C1440 570, 1710 660, 1920 630 L1920 1200 L0 1200 Z" fill="url(#m1)"/>
  <path d="M0 890 C420 770, 860 855, 1320 790 C1620 745, 1780 785, 1920 775 L1920 1200 L0 1200 Z" fill="url(#m2)"/>
</svg>
"""),
        "dark": _svg_data_uri("""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1200" preserveAspectRatio="xMidYMid slice">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0.9" y2="1">
      <stop offset="0%" stop-color="#1c1528"/>
      <stop offset="48%" stop-color="#221c34"/>
      <stop offset="100%" stop-color="#141a29"/>
    </linearGradient>
    <radialGradient id="glow" cx="74%" cy="20%" r="48%">
      <stop offset="0%" stop-color="#cf6f8d" stop-opacity="0.20"/>
      <stop offset="55%" stop-color="#6b4e94" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#1c1528" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="m1" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#48305f" stop-opacity="0.46"/>
      <stop offset="100%" stop-color="#171424" stop-opacity="0.86"/>
    </linearGradient>
    <linearGradient id="m2" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#35325c" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#10121e" stop-opacity="0.92"/>
    </linearGradient>
  </defs>
  <rect width="1920" height="1200" fill="url(#sky)"/>
  <rect width="1920" height="1200" fill="url(#glow)"/>
  <path d="M0 790 C360 645, 720 740, 1080 655 C1440 570, 1710 660, 1920 630 L1920 1200 L0 1200 Z" fill="url(#m1)"/>
  <path d="M0 890 C420 770, 860 855, 1320 790 C1620 745, 1780 785, 1920 775 L1920 1200 L0 1200 Z" fill="url(#m2)"/>
</svg>
"""),
        "theme_color_light": "#f2dfd8",
        "theme_color_dark": "#1c1528",
        "swatch_light": "linear-gradient(135deg, #f3cfc4 0%, #f4e6e6 55%, #cdd8ef 100%)",
        "swatch_dark": "linear-gradient(135deg, #2b1a36 0%, #48305f 60%, #141a29 100%)",
    },
    "minimal": {
        "label": "Minimal",
        "light": "linear-gradient(180deg, #f5f5f7 0%, #ebebf0 100%)",
        "dark": "linear-gradient(180deg, #1e1e20 0%, #161618 100%)",
        "theme_color_light": "#f5f5f7",
        "theme_color_dark": "#1e1e20",
        "swatch_light": "linear-gradient(180deg, #f7f7f9 0%, #e5e5ea 100%)",
        "swatch_dark": "linear-gradient(180deg, #2c2c2e 0%, #18181a 100%)",
    },
}

# Authentic brand squircle styles (background + crisp brand SVG)
BRAND_TILES = {
    "apple.com": {
        "bg": "linear-gradient(180deg, #323236 0%, #1c1c1e 100%)",
        "svg": (
            '<svg viewBox="0 0 24 24" width="30" height="30" fill="#ffffff">'
            '<path d="M16.36 12.76c-.02-2.12 1.73-3.15 1.81-3.2-1-1.45-2.54-1.64-3.09-1.67'
            '-1.31-.13-2.57.78-3.24.78-.67 0-1.7-.76-2.8-.74-1.44.02-2.77.84-3.51 2.13'
            '-1.5 2.6-.38 6.45 1.07 8.56.71 1.03 1.56 2.19 2.68 2.15 1.08-.04 1.49-.7 2.8-.7'
            ' 1.31 0 1.68.7 2.81.68 1.16-.02 1.89-1.05 2.6-2.09.82-1.2 1.16-2.36 1.18-2.42'
            '-.03-.01-2.29-.88-2.31-3.48zM14.23 6.43c.59-.72.99-1.72.88-2.72-.85.03-1.89.57'
            '-2.5 1.28-.55.63-1.03 1.65-.9 2.63.95.07 1.93-.48 2.52-1.19z"/></svg>'
        ),
    },
    "icloud.com": {
        "bg": "linear-gradient(180deg, #5ac8fa 0%, #007aff 100%)",
        "svg": (
            '<svg viewBox="0 0 24 24" width="34" height="34" fill="#ffffff">'
            '<path d="M18.6 18.2H6.5a4.2 4.2 0 0 1-.42-8.38 5.7 5.7 0 0 1 11.02-1.42'
            'A4.65 4.65 0 0 1 18.6 18.2z"/></svg>'
        ),
    },
    "google.com": {
        "bg": "linear-gradient(180deg, #ffffff 0%, #f5f5f7 100%)",
        "svg": (
            '<svg viewBox="0 0 24 24" width="30" height="30">'
            '<path fill="#4285F4" d="M21.6 12.23c0-.71-.06-1.4-.18-2.05H12v3.88h5.39'
            'a4.61 4.61 0 0 1-2 3.02v2.51h3.23c1.89-1.74 2.98-4.3 2.98-7.36z"/>'
            '<path fill="#34A853" d="M12 22c2.7 0 4.96-.9 6.62-2.41l-3.23-2.51'
            'c-.9.6-2.04.96-3.39.96-2.6 0-4.81-1.76-5.6-4.12H3.06v2.59A10 10 0 0 0 12 22z"/>'
            '<path fill="#FBBC05" d="M6.4 13.92a6.01 6.01 0 0 1 0-3.84V7.49H3.06'
            'a10 10 0 0 0 0 9.02l3.34-2.59z"/>'
            '<path fill="#EA4335" d="M12 5.96c1.47 0 2.79.5 3.83 1.5l2.87-2.87'
            'C16.95 2.97 14.7 2 12 2a10 10 0 0 0-8.94 5.49l3.34 2.59c.79-2.36 3-4.12 5.6-4.12z"/>'
            '</svg>'
        ),
    },
    "youtube.com": {
        "bg": "linear-gradient(180deg, #ff1e1e 0%, #d90000 100%)",
        "svg": (
            '<svg viewBox="0 0 24 24" width="32" height="32" fill="#ffffff">'
            '<path d="M9.6 7.6c0-.45.49-.73.88-.5l7.4 4.4c.38.22.38.78 0 1l-7.4 4.4'
            'c-.39.23-.88-.05-.88-.5V7.6z"/></svg>'
        ),
    },
    "github.com": {
        "bg": "linear-gradient(180deg, #2b3137 0%, #161b22 100%)",
        "svg": (
            '<svg viewBox="0 0 24 24" width="30" height="30" fill="#ffffff">'
            '<path d="M12 2.4a9.6 9.6 0 0 0-3.03 18.7c.48.09.66-.21.66-.46v-1.62'
            'c-2.67.58-3.23-1.29-3.23-1.29-.44-1.11-1.07-1.4-1.07-1.4-.87-.6.07-.59.07-.59'
            '.96.07 1.47.99 1.47.99.86 1.47 2.25 1.04 2.8.8.09-.62.34-1.05.61-1.29'
            '-2.13-.24-4.37-1.07-4.37-4.74 0-1.05.37-1.91.99-2.58-.1-.24-.43-1.23.09-2.55'
            ' 0 0 .81-.26 2.64.99a9.2 9.2 0 0 1 4.8 0c1.83-1.25 2.64-.99 2.64-.99'
            '.52 1.32.19 2.31.09 2.55.62.67.99 1.53.99 2.58 0 3.68-2.24 4.5-4.38 4.73'
            '.35.3.66.89.66 1.79v2.66c0 .25.17.56.66.46A9.6 9.6 0 0 0 12 2.4z"/></svg>'
        ),
    },
    "wikipedia.org": {
        "bg": "linear-gradient(180deg, #ffffff 0%, #ededf0 100%)",
        "svg": (
            '<svg viewBox="0 0 24 24" width="32" height="32" fill="#1d1d1f">'
            '<path d="M3.2 6.3h3.2v.65c-.55.06-.82.22-.82.5 0 .18.08.45.22.8l3.15 7.55'
            ' 1.85-4.3-1.4-3.25c-.28-.64-.55-1.02-.82-1.16-.18-.09-.44-.14-.78-.14V6.3h3.45v.65'
            'c-.58.05-.87.2-.87.46 0 .18.08.45.24.82l.93 2.22 1.04-2.36c.14-.32.2-.55.2-.7'
            ' 0-.24-.29-.39-.86-.44V6.3h3.12v.65c-.44.06-.75.18-.93.37-.18.18-.4.54-.64 1.08'
            'l-1.36 3.04 1.88 4.35 2.98-7.4c.16-.4.24-.7.24-.88 0-.31-.3-.5-.9-.56V6.3h3.05v.65'
            'c-.42.06-.74.2-.96.42-.22.22-.46.63-.72 1.24l-3.95 9.6h-.55l-2.3-5.32-2.32 5.32h-.55'
            'L4.95 8.5c-.26-.6-.5-.99-.72-1.18-.22-.19-.56-.32-1.03-.37V6.3z"/></svg>'
        ),
    },
    "reddit.com": {
        "bg": "linear-gradient(180deg, #ff5414 0%, #e03d00 100%)",
        "svg": (
            '<svg viewBox="0 0 24 24" width="32" height="32" fill="#ffffff">'
            '<circle cx="17.8" cy="5.8" r="1.45"/>'
            '<path d="M12.2 10.1l1.2-4.6 3.2.7" fill="none" stroke="#ffffff" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'
            '<path d="M19.8 12.2a1.9 1.9 0 0 0-3.1-1.45 9.1 9.1 0 0 0-4.7-1.3 9.1 9.1 0 0 0-4.7 1.3'
            ' 1.9 1.9 0 1 0-2.1 3.12c-.05.28-.08.56-.08.85 0 2.95 3.08 5.35 6.88 5.35s6.88-2.4 6.88-5.35'
            'c0-.29-.03-.57-.08-.85a1.9 1.9 0 0 0 1-1.67z"/>'
            '<circle cx="9.4" cy="13.8" r="1.15" fill="#ff4500"/>'
            '<circle cx="14.6" cy="13.8" r="1.15" fill="#ff4500"/>'
            '<path d="M9.4 16.9c.75.62 1.65.9 2.6.9s1.85-.28 2.6-.9" fill="none" stroke="#ff4500" stroke-width="1.25" stroke-linecap="round"/>'
            '</svg>'
        ),
    },
    "duckduckgo.com": {
        "bg": "linear-gradient(180deg, #e36540 0%, #c94927 100%)",
        "svg": (
            '<svg viewBox="0 0 24 24" width="32" height="32">'
            '<circle cx="12" cy="12" r="8.6" fill="#ffffff"/>'
            '<path d="M10.2 18.8c-.3-2.5-.6-4.8-.4-6.9.2-2.2 1.7-3.6 3.5-3.4 1.5.2 2.4 1.2 2.5 2.5'
            '.1.9-.2 1.6-.6 2.1.8.2 1.8.3 2.2.8.3.4.1 1-.6 1.2-.8.2-1.7.1-2.5-.1-.2 1.2-.2 2.6-.1 3.8z" fill="#e05832"/>'
            '<circle cx="13.2" cy="10.8" r="0.85" fill="#ffffff"/>'
            '<circle cx="13.4" cy="10.8" r="0.4" fill="#1d1d1f"/>'
            '<path d="M9.6 17.6l2.2-1.1 2.2 1.1-2.2 1.2z" fill="#2d6cdf"/>'
            '</svg>'
        ),
    },
}


def _resolve_theme(storage, is_private: bool, resolved_theme: str) -> str:
    if is_private:
        return "dark"
    if resolved_theme in ("light", "dark"):
        return resolved_theme
    eff = getattr(storage, "effective_theme", None)
    if eff in ("light", "dark"):
        return eff
    appearance = (getattr(storage, "settings", None) or {}).get("appearance", "light")
    return "dark" if appearance == "dark" else "light"


def _tile_visual(url: str, fallback_color: str, fallback_icon: str):
    host = urllib.parse.urlparse(url).netloc.lower()
    for domain, spec in BRAND_TILES.items():
        if domain in host:
            return spec["bg"], spec["svg"]
    safe_color = html.escape(fallback_color or "#007aff", quote=True)
    safe_glyph = html.escape((fallback_icon or "S")[:2])
    return safe_color, f'<span class="fav-mono">{safe_glyph}</span>'


def _clean_host(url: str) -> str:
    parsed = urllib.parse.urlparse(url or "")
    host = (parsed.netloc or parsed.path or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host or url


def render_start_page(storage, is_private: bool = False, resolved_theme: str = "light") -> str:
    """Render an authentic macOS Safari 27 (Tahoe, Liquid Glass) Start Page."""
    settings = getattr(storage, "settings", None) or {}
    theme = _resolve_theme(storage, is_private, resolved_theme)
    is_dark = theme == "dark"

    show_favorites = bool(settings.get("sp_favorites", True))
    show_freq = bool(settings.get("sp_frequently_visited", True))
    show_privacy = bool(settings.get("sp_privacy_report", True))
    show_reading = bool(settings.get("sp_reading_list", True))
    show_background = bool(settings.get("sp_background", True))

    wp_key = settings.get("wallpaper", "tahoe_glass")
    if wp_key not in WALLPAPER_BACKDROPS:
        wp_key = "tahoe_glass"
    wp_spec = WALLPAPER_BACKDROPS[wp_key]

    if is_private:
        # Exact Private Browsing canvas from Design.md §2.3 & pages-details.md §2
        theme_color = "#1F1F24"
        bg_image_css = "linear-gradient(180deg, #1F1F24 0%, #141417 100%)"
        plain_bg_css = "#1C1C1F"
    elif is_dark:
        theme_color = wp_spec["theme_color_dark"] if show_background else "#1E1E20"
        bg_image_css = wp_spec["dark"]
        plain_bg_css = "#1E1E20"
    else:
        theme_color = wp_spec["theme_color_light"] if show_background else "#F5F5F7"
        bg_image_css = wp_spec["light"]
        plain_bg_css = "#F5F5F7"

    # Build Favorites tiles
    favorites = getattr(storage, "favorites", None) or []
    fav_tiles_html = []
    for fav in favorites:
        title = html.escape(fav.get("title", "Site"))
        url = html.escape(fav.get("url", "https://www.apple.com"), quote=True)
        bg_style, glyph_html = _tile_visual(
            fav.get("url", ""),
            fav.get("color", "#007aff"),
            fav.get("icon", (fav.get("title") or "S")[:1].upper()),
        )
        fav_tiles_html.append(f"""
        <a class="fav-tile" href="{url}" title="{title}">
          <div class="fav-squircle" style="background:{bg_style};">{glyph_html}</div>
          <div class="fav-label">{title}</div>
        </a>""")

    # Build Frequently Visited cards
    freq_items = []
    if not is_private and hasattr(storage, "get_frequently_visited"):
        try:
            freq_items = storage.get_frequently_visited(limit=6) or []
        except Exception:
            freq_items = []

    freq_cards_html = []
    for item in freq_items:
        raw_url = item.get("url", "")
        title = html.escape((item.get("title") or _clean_host(raw_url))[:52])
        url = html.escape(raw_url, quote=True)
        host = html.escape(_clean_host(raw_url))
        initial = html.escape((_clean_host(raw_url)[:1] or "W").upper())
        freq_cards_html.append(f"""
        <a class="glass-row-card" href="{url}" title="{title}">
          <div class="row-badge">{initial}</div>
          <div class="row-meta">
            <div class="row-title">{title}</div>
            <div class="row-sub">{host}</div>
          </div>
        </a>""")

    # Build Reading List cards
    reading_items = (getattr(storage, "reading_list", None) or [])[:6]
    reading_cards_html = []
    for item in reading_items:
        raw_url = item.get("url", "")
        title = html.escape((item.get("title") or _clean_host(raw_url))[:52])
        url = html.escape(raw_url, quote=True)
        host = html.escape(_clean_host(raw_url))
        reading_cards_html.append(f"""
        <a class="glass-row-card" href="{url}" title="{title}">
          <div class="row-badge reading-badge">
            <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="7.2" cy="13.2" r="3.4"/>
              <circle cx="16.8" cy="13.2" r="3.4"/>
              <path d="M10.6 13.2h2.8M3.8 13.2L5.5 7.5M20.2 13.2L18.5 7.5"/>
            </svg>
          </div>
          <div class="row-meta">
            <div class="row-title">{title}</div>
            <div class="row-sub">{host}</div>
          </div>
        </a>""")

    # Privacy Report stats
    privacy_stats = getattr(storage, "privacy_stats", None) or {}
    trackers = int(privacy_stats.get("trackers_prevented", 0) or 0)
    sites_protected = int(privacy_stats.get("sites_protected", 0) or 0)
    tracker_word = "tracker" if trackers == 1 else "trackers"
    privacy_sub = (
        f"In the last seven days, Safari has prevented {trackers} {tracker_word} "
        "from profiling you and hid your IP address from known trackers."
        if trackers > 0
        else "In the last seven days, Safari has prevented 0 trackers from profiling you. "
        "Intelligent Tracking Prevention is active."
    )

    # Private Browsing top info banner (pages-details.md §2 & Design.md §2.3)
    private_banner_html = ""
    if is_private:
        private_banner_html = """
    <section class="section-wrap" id="sec-private-banner">
      <div class="section-inner">
        <div class="private-banner" role="region" aria-label="Private Browsing Enabled">
          <button type="button" class="private-dismiss" id="dismissPrivateBtn" title="Dismiss" aria-label="Dismiss Private Browsing notice">
            <svg viewBox="0 0 14 14" width="11" height="11" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">
              <line x1="3" y1="3" x2="11" y2="11"/>
              <line x1="11" y1="3" x2="3" y2="11"/>
            </svg>
          </button>
          <div class="private-banner-title">Private Browsing Enabled</div>
          <p class="private-banner-desc">
            Safari won't remember the pages you visit, your search history, or your AutoFill information after you close a tab in Private Browsing. Advanced Tracking and Fingerprinting Protection is active.
            <button type="button" class="learn-more-link" id="privateLearnMoreBtn" aria-expanded="false">Learn More&hellip;</button>
          </p>
          <div class="private-more-wrap" id="privateMoreWrap">
            <div class="private-more-inner">
              <p class="private-more-text">
                Each Private Browsing tab is isolated with ephemeral storage, blocks known trackers and fingerprinting scripts, removes tracking parameters from links, and automatically clears cookies and cache when closed.
              </p>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    freq_section_html = ""
    if freq_cards_html:
        collapsed_cls = "" if show_freq else " is-collapsed"
        freq_section_html = f"""
    <section class="section-wrap{collapsed_cls}" id="sec-frequently-visited">
      <div class="section-inner">
        <h2 class="section-title">Frequently Visited</h2>
        <div class="row-grid">{''.join(freq_cards_html)}</div>
      </div>
    </section>"""

    reading_section_html = ""
    if reading_cards_html:
        collapsed_cls = "" if show_reading else " is-collapsed"
        reading_section_html = f"""
    <section class="section-wrap{collapsed_cls}" id="sec-reading-list">
      <div class="section-inner">
        <h2 class="section-title">Reading List</h2>
        <div class="row-grid">{''.join(reading_cards_html)}</div>
      </div>
    </section>"""

    fav_collapsed = "" if show_favorites else " is-collapsed"
    priv_collapsed = "" if show_privacy else " is-collapsed"

    # Privacy Report section (omitted on Private Browsing per pages-details.md §2)
    privacy_section_html = ""
    if not is_private:
        shield_svg = (
            '<svg viewBox="0 0 24 24" width="24" height="24" fill="none">'
            '<path d="M12 2.8L4.6 5.9v5.4c0 4.9 3.2 8.4 7.4 9.9 4.2-1.5 7.4-5 7.4-9.9V5.9L12 2.8z"'
            ' stroke="currentColor" stroke-width="1.65" stroke-linejoin="round"/>'
            '<path d="M12 2.8L4.6 5.9v5.4c0 4.9 3.2 8.4 7.4 9.9V2.8z" fill="currentColor" fill-opacity="0.22"/>'
            '</svg>'
        )
        chevron_svg = (
            '<svg class="card-chevron" viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            '<polyline points="6 3.5 10.5 8 6 12.5"/>'
            '</svg>'
        )
        privacy_section_html = f"""
    <section class="section-wrap{priv_collapsed}" id="sec-privacy-report">
      <div class="section-inner">
        <h2 class="section-title">Privacy Report</h2>
        <button type="button" class="glass-card privacy-card-btn" id="openPrivacySheetBtn" aria-haspopup="dialog">
          <div class="shield-pill">{shield_svg}</div>
          <div class="card-body">
            <div class="privacy-metric-row">
              <span class="privacy-count">{trackers}</span>
              <span class="card-headline">Trackers prevented from profiling you</span>
            </div>
            <div class="card-sub">{html.escape(privacy_sub)}</div>
          </div>
          {chevron_svg}
        </button>
      </div>
    </section>"""

    body_classes = ["theme-dark" if is_dark else "theme-light"]
    if is_private:
        body_classes.append("is-private")
    if show_background or is_private:
        body_classes.append("has-bg")

    # Wallpaper map for live 360ms cross-fade inside Customize Popover
    wp_map_js = {
        k: (v["dark"] if is_dark else v["light"])
        for k, v in WALLPAPER_BACKDROPS.items()
    }

    init_state_json = json.dumps({
        "sp_favorites": show_favorites,
        "sp_frequently_visited": show_freq,
        "sp_privacy_report": show_privacy,
        "sp_reading_list": show_reading,
        "sp_background": show_background,
        "wallpaper": wp_key,
        "is_private": is_private,
        "is_dark": is_dark,
        "wallpapers": wp_map_js,
    })

    # Authentic SF-Symbol slider.horizontal.3 icon for the single Customize button
    sliders_svg = (
        '<svg viewBox="0 0 20 20" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round">'
        '<line x1="3.5" y1="5.5" x2="16.5" y2="5.5"/>'
        '<circle cx="7" cy="5.5" r="1.6" fill="var(--btn-dot-fill)"/>'
        '<line x1="3.5" y1="10" x2="16.5" y2="10"/>'
        '<circle cx="13" cy="10" r="1.6" fill="var(--btn-dot-fill)"/>'
        '<line x1="3.5" y1="14.5" x2="16.5" y2="14.5"/>'
        '<circle cx="8.5" cy="14.5" r="1.6" fill="var(--btn-dot-fill)"/>'
        '</svg>'
    )

    check_svg = (
        '<svg class="chk-icon" viewBox="0 0 14 14" width="10" height="10" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        '<polyline points="2.5 7.2 5.6 10.3 11.5 3.8"/>'
        '</svg>'
    )

    def _toggle_row(key: str, label: str, checked: bool, disabled: bool = False) -> str:
        chk_cls = " is-checked" if checked else ""
        dis_cls = " is-disabled" if disabled else ""
        dis_attr = ' disabled aria-disabled="true"' if disabled else ""
        return (
            f'<button type="button" class="pop-row{chk_cls}{dis_cls}" data-key="{key}"'
            f' role="checkbox" aria-checked="{"true" if checked else "false"}"{dis_attr}>'
            f'<span class="pop-check">{check_svg}</span>'
            f'<span class="pop-label">{html.escape(label)}</span>'
            f'</button>'
        )

    # Miniature wallpaper thumbnail strip (ONLY inside the Customize popover when Background Image is checked)
    wp_thumbs_html = ""
    if not is_private:
        thumbs = []
        for k, spec in WALLPAPER_BACKDROPS.items():
            swatch = spec["swatch_dark"] if is_dark else spec["swatch_light"]
            active = " is-active" if k == wp_key else ""
            thumbs.append(
                f'<button type="button" class="wp-thumb{active}" data-wp="{k}" '
                f'title="{html.escape(spec["label"])}" aria-label="{html.escape(spec["label"])}">'
                f'<span class="wp-swatch" style="background:{swatch};"></span>'
                f'<span class="wp-name">{html.escape(spec["label"])}</span>'
                f'</button>'
            )
        strip_cls = "" if show_background else " is-collapsed"
        wp_thumbs_html = (
            f'<div class="wp-strip-wrap{strip_cls}" id="wpStripWrap">'
            f'<div class="wp-strip-inner">'
            f'<div class="wp-strip">{"".join(thumbs)}</div>'
            f'</div>'
            f'</div>'
        )

    # Privacy Report modal sheet (pages-details.md §16)
    pct_contacted = min(100, int((sites_protected / max(sites_protected + 3, 1)) * 100)) if trackers > 0 else 0
    privacy_modal_html = ""
    if not is_private:
        privacy_modal_html = f"""
  <div class="sheet-backdrop" id="privacySheetBackdrop" aria-hidden="true">
    <div class="privacy-sheet" role="dialog" aria-modal="true" aria-labelledby="privacySheetTitle">
      <div class="sheet-header">
        <div class="sheet-title-wrap">
          <div class="sheet-shield">
            <svg viewBox="0 0 24 24" width="18" height="18" fill="none">
              <path d="M12 2.8L4.6 5.9v5.4c0 4.9 3.2 8.4 7.4 9.9 4.2-1.5 7.4-5 7.4-9.9V5.9L12 2.8z" stroke="currentColor" stroke-width="1.75" stroke-linejoin="round"/>
              <path d="M12 2.8L4.6 5.9v5.4c0 4.9 3.2 8.4 7.4 9.9V2.8z" fill="currentColor" fill-opacity="0.25"/>
            </svg>
          </div>
          <div>
            <div class="sheet-title" id="privacySheetTitle">Privacy Report</div>
            <div class="sheet-date">Last 30 Days &middot; Intelligent Tracking Prevention</div>
          </div>
        </div>
        <button type="button" class="sheet-close" id="closePrivacySheetBtn" aria-label="Close Privacy Report">
          <svg viewBox="0 0 14 14" width="11" height="11" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round">
            <line x1="3" y1="3" x2="11" y2="11"/>
            <line x1="11" y1="3" x2="3" y2="11"/>
          </svg>
        </button>
      </div>
      <div class="sheet-stats">
        <div class="stat-box">
          <div class="stat-num">{trackers}</div>
          <div class="stat-lbl">Trackers prevented from profiling you</div>
        </div>
        <div class="stat-box">
          <div class="stat-num">{pct_contacted}%</div>
          <div class="stat-lbl">Websites that contacted trackers ({sites_protected} sites)</div>
        </div>
        <div class="stat-box">
          <div class="stat-num">Active</div>
          <div class="stat-lbl">IP Address &amp; Cross-Site Protection</div>
        </div>
      </div>
      <div class="sheet-note">
        Safari uses Intelligent Tracking Prevention to identify trackers and prevent them from profiling you across websites.
      </div>
    </div>
  </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="{"dark" if is_dark else "light"}">
<meta name="theme-color" content="{theme_color}">
<title>{"Private Browsing" if is_private else "Start Page"}</title>
<style>
  :root {{
    --bg-image: {bg_image_css};
    --bg-plain: {plain_bg_css};
    --radius-card: 14px;
    --radius-tile: 14px;
    --radius-pop: 12px;
    --ease-fluid: cubic-bezier(0.22, 1, 0.36, 1);
    --ease-spring: cubic-bezier(0.25, 0.9, 0.3, 1.05);
    --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
    --ease-inout: cubic-bezier(0.4, 0, 0.2, 1);
  }}

  body.theme-light {{
    --accent: #007AFF;
    --fg: #1D1D1F;
    --fg-secondary: #6E6E73;
    --fg-tertiary: #86868B;
    --fg-label: #1D1D1F;
    --label-shadow: 0 1px 2px rgba(255, 255, 255, 0.55);
    --glass-bg: rgba(255, 255, 255, 0.76);
    --glass-bg-hover: rgba(255, 255, 255, 0.88);
    --glass-border: rgba(255, 255, 255, 0.65);
    --glass-outer-ring: rgba(0, 0, 0, 0.07);
    --glass-highlight: inset 0 1px 0 rgba(255, 255, 255, 0.85);
    --glass-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
    --tile-shadow: 0 4px 14px rgba(0, 0, 0, 0.11), 0 1px 3px rgba(0, 0, 0, 0.07);
    --tile-shadow-hover: 0 8px 20px rgba(0, 0, 0, 0.14), 0 2px 5px rgba(0, 0, 0, 0.08);
    --shield-bg: rgba(0, 122, 255, 0.11);
    --shield-fg: #007AFF;
    --badge-bg: rgba(0, 0, 0, 0.06);
    --badge-fg: #1D1D1F;
    --btn-bg: rgba(255, 255, 255, 0.72);
    --btn-bg-hover: rgba(255, 255, 255, 0.90);
    --btn-border: rgba(255, 255, 255, 0.78);
    --btn-fg: rgba(29, 29, 31, 0.78);
    --btn-dot-fill: #eef4fb;
    --pop-bg: rgba(255, 255, 255, 0.84);
    --pop-border: rgba(255, 255, 255, 0.80);
    --pop-ring: rgba(0, 0, 0, 0.09);
    --pop-shadow: 0 12px 32px rgba(0, 0, 0, 0.16), 0 2px 6px rgba(0, 0, 0, 0.08);
    --pop-divider: rgba(0, 0, 0, 0.09);
    --pop-row-hover: rgba(0, 122, 255, 0.10);
    --chk-border: rgba(29, 29, 31, 0.28);
    --chk-bg: rgba(255, 255, 255, 0.78);
    --stat-bg: rgba(0, 0, 0, 0.04);
  }}

  body.theme-dark {{
    --accent: #0A84FF;
    --fg: #F5F5F7;
    --fg-secondary: #A1A1A6;
    --fg-tertiary: #6E6E73;
    --fg-label: #F5F5F7;
    --label-shadow: 0 1px 4px rgba(0, 0, 0, 0.48);
    --glass-bg: rgba(34, 38, 48, 0.46);
    --glass-bg-hover: rgba(48, 54, 68, 0.58);
    --glass-border: rgba(255, 255, 255, 0.18);
    --glass-outer-ring: rgba(0, 0, 0, 0.34);
    --glass-highlight: inset 0 1px 0 rgba(255, 255, 255, 0.22);
    --glass-shadow: 0 12px 32px rgba(0, 0, 0, 0.36);
    --tile-shadow: 0 6px 18px rgba(0, 0, 0, 0.36), 0 1px 3px rgba(0, 0, 0, 0.24);
    --tile-shadow-hover: 0 10px 24px rgba(0, 0, 0, 0.46), 0 2px 6px rgba(0, 0, 0, 0.28);
    --shield-bg: rgba(10, 132, 255, 0.18);
    --shield-fg: #5AC8FA;
    --badge-bg: rgba(255, 255, 255, 0.10);
    --badge-fg: #F5F5F7;
    --btn-bg: rgba(48, 48, 52, 0.66);
    --btn-bg-hover: rgba(66, 66, 72, 0.82);
    --btn-border: rgba(255, 255, 255, 0.16);
    --btn-fg: rgba(245, 245, 247, 0.84);
    --btn-dot-fill: #242428;
    --pop-bg: rgba(30, 34, 44, 0.68);
    --pop-border: rgba(255, 255, 255, 0.22);
    --pop-ring: rgba(0, 0, 0, 0.44);
    --pop-shadow: 0 16px 40px rgba(0, 0, 0, 0.55);
    --pop-divider: rgba(255, 255, 255, 0.11);
    --pop-row-hover: rgba(255, 255, 255, 0.09);
    --chk-border: rgba(255, 255, 255, 0.32);
    --chk-bg: rgba(255, 255, 255, 0.08);
    --stat-bg: rgba(255, 255, 255, 0.06);
  }}

  body.is-private {{
    --glass-bg: rgba(255, 255, 255, 0.08);
    --glass-bg-hover: rgba(255, 255, 255, 0.12);
    --btn-bg: rgba(255, 255, 255, 0.09);
    --btn-bg-hover: rgba(255, 255, 255, 0.16);
    --btn-dot-fill: #222227;
  }}

  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}

  html, body {{
    min-height: 100vh;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Inter", system-ui, sans-serif;
    background-color: var(--bg-plain);
    color: var(--fg);
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    user-select: none;
    overflow-x: hidden;
  }}

  /* Cross-fading Background Layer (animation.md §5.5: 360ms Apple Ease-In-Out) */
  .bg-layer {{
    position: fixed;
    inset: 0;
    z-index: 0;
    background-image: var(--bg-image);
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    opacity: 0;
    transition: opacity 360ms var(--ease-inout);
    pointer-events: none;
  }}

  body.has-bg .bg-layer-primary {{
    opacity: 1;
  }}

  .bg-layer-next {{
    z-index: 1;
    opacity: 0;
  }}

  body.has-bg .bg-layer-next.is-visible {{
    opacity: 1;
  }}

  /* Centered Content Column (Design.md & pages-details.md) */
  .page {{
    position: relative;
    z-index: 2;
    max-width: 880px;
    margin: 0 auto;
    padding: 56px 40px 88px;
    animation: pageFadeIn 140ms var(--ease-out) both;
  }}

  @keyframes pageFadeIn {{
    from {{ opacity: 0; }}
    to {{ opacity: 1; }}
  }}

  /* Smooth Collapsible Section Wrapper (animation.md §5.5: 220ms Apple Ease-Out) */
  .section-wrap {{
    display: grid;
    grid-template-rows: 1fr;
    opacity: 1;
    margin-bottom: 36px;
    transition: grid-template-rows 220ms var(--ease-out), opacity 200ms var(--ease-out), margin-bottom 220ms var(--ease-out);
  }}

  .section-wrap.is-collapsed {{
    grid-template-rows: 0fr;
    opacity: 0;
    margin-bottom: 0;
    pointer-events: none;
  }}

  .section-inner {{
    overflow: hidden;
  }}

  .section-title {{
    font-size: 20px;
    font-weight: 700;
    line-height: 24px;
    letter-spacing: -0.02em;
    margin-bottom: 16px;
    color: var(--fg);
  }}

  /* Private Browsing Top Info Banner (pages-details.md §2 & Design.md §2.3) */
  .private-banner {{
    position: relative;
    max-width: 680px;
    margin: 0 auto;
    padding: 20px 44px 20px 24px;
    border-radius: 16px;
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.13);
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.14);
    backdrop-filter: blur(36px) saturate(210%);
    -webkit-backdrop-filter: blur(36px) saturate(210%);
  }}

  .private-dismiss {{
    position: absolute;
    top: 14px;
    right: 14px;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    border: none;
    background: rgba(255, 255, 255, 0.08);
    color: rgba(245, 245, 247, 0.72);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: background 120ms ease, color 120ms ease, transform 70ms ease-out;
  }}

  .private-dismiss:hover {{
    background: rgba(255, 255, 255, 0.16);
    color: #FFFFFF;
  }}

  .private-dismiss:active {{
    transform: scale(0.93);
  }}

  .private-banner-title {{
    font-size: 16px;
    font-weight: 600;
    letter-spacing: -0.015em;
    color: #F5F5F7;
    margin-bottom: 6px;
  }}

  .private-banner-desc {{
    font-size: 13px;
    line-height: 1.48;
    color: rgba(235, 235, 245, 0.74);
  }}

  .learn-more-link {{
    border: none;
    background: none;
    color: #409CFF;
    font-family: inherit;
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    padding: 0 2px;
    margin-left: 2px;
  }}

  .learn-more-link:hover {{
    text-decoration: underline;
  }}

  .private-more-wrap {{
    display: grid;
    grid-template-rows: 0fr;
    opacity: 0;
    transition: grid-template-rows 200ms var(--ease-out), opacity 180ms var(--ease-out), margin-top 200ms var(--ease-out);
  }}

  .private-more-wrap.is-open {{
    grid-template-rows: 1fr;
    opacity: 1;
    margin-top: 10px;
  }}

  .private-more-inner {{
    overflow: hidden;
  }}

  .private-more-text {{
    font-size: 12.5px;
    line-height: 1.48;
    color: rgba(235, 235, 245, 0.62);
    padding-top: 10px;
    border-top: 1px solid rgba(255, 255, 255, 0.10);
  }}

  /* Favorites Grid — clean single row of 8 on desktop, 4x2 on narrower widths */
  .fav-grid {{
    display: grid;
    grid-template-columns: repeat(8, minmax(0, 1fr));
    gap: 22px 14px;
    padding: 4px 2px 6px;
  }}

  @media (max-width: 760px) {{
    .fav-grid {{
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 22px 16px;
    }}
  }}

  @media (max-width: 440px) {{
    .fav-grid {{
      grid-template-columns: repeat(3, minmax(0, 1fr));
    }}
  }}

  .fav-tile {{
    display: flex;
    flex-direction: column;
    align-items: center;
    text-decoration: none;
    color: var(--fg-label);
    outline: none;
    transition: transform 140ms var(--ease-out);
  }}

  .fav-tile:hover {{
    transform: translateY(-2px) scale(1.04);
  }}

  .fav-tile:active {{
    transform: scale(0.96);
    transition-duration: 70ms;
  }}

  .fav-squircle {{
    width: 64px;
    height: 64px;
    border-radius: var(--radius-tile);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 8px;
    position: relative;
    overflow: hidden;
    box-shadow: var(--tile-shadow), inset 0 1px 0.5px rgba(255, 255, 255, 0.36), inset 0 -1px 0 rgba(0, 0, 0, 0.10);
    transition: box-shadow 140ms ease;
  }}

  .fav-tile:hover .fav-squircle {{
    box-shadow: var(--tile-shadow-hover), inset 0 1px 0.5px rgba(255, 255, 255, 0.44), inset 0 -1px 0 rgba(0, 0, 0, 0.12);
  }}

  .fav-mono {{
    font-size: 26px;
    font-weight: 600;
    color: #FFFFFF;
    letter-spacing: -0.02em;
  }}

  .fav-label {{
    font-size: 12px;
    font-weight: 400;
    line-height: 15px;
    text-align: center;
    max-width: 82px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    text-shadow: var(--label-shadow);
  }}

  /* Liquid Glass Privacy Report Card (pages-details.md §1 & Design.md §3) */
  .glass-card {{
    width: 100%;
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 14px 18px;
    border-radius: var(--radius-card);
    background: var(--glass-bg);
    border: 1px solid var(--glass-border);
    box-shadow: var(--glass-shadow), var(--glass-highlight), 0 0 0 0.5px var(--glass-outer-ring);
    backdrop-filter: blur(36px) saturate(210%);
    -webkit-backdrop-filter: blur(36px) saturate(210%);
    color: var(--fg);
    font-family: inherit;
    text-align: left;
  }}

  .privacy-card-btn {{
    cursor: pointer;
    transition: background 140ms ease, transform 140ms var(--ease-out);
  }}

  .privacy-card-btn:hover {{
    background: var(--glass-bg-hover);
  }}

  .privacy-card-btn:active {{
    transform: scale(0.992);
    transition-duration: 70ms;
  }}

  .shield-pill {{
    width: 44px;
    height: 44px;
    border-radius: 12px;
    background: var(--shield-bg);
    color: var(--shield-fg);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}

  .card-body {{
    flex: 1;
    min-width: 0;
  }}

  .privacy-metric-row {{
    display: flex;
    align-items: baseline;
    gap: 10px;
    margin-bottom: 2px;
  }}

  .privacy-count {{
    font-size: 24px;
    font-weight: 700;
    letter-spacing: -0.025em;
    line-height: 1.1;
  }}

  .card-headline {{
    font-size: 14px;
    font-weight: 600;
    letter-spacing: -0.01em;
  }}

  .card-sub {{
    font-size: 13px;
    color: var(--fg-secondary);
    line-height: 1.42;
  }}

  .card-chevron {{
    color: var(--fg-tertiary);
    flex-shrink: 0;
    transition: transform 140ms ease, color 140ms ease;
  }}

  .privacy-card-btn:hover .card-chevron {{
    transform: translateX(2px);
    color: var(--fg-secondary);
  }}

  /* Frequently Visited & Reading List Grids (240px cards per pages-details.md) */
  .row-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: 12px;
  }}

  .glass-row-card {{
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 14px;
    border-radius: var(--radius-card);
    background: var(--glass-bg);
    border: 1px solid var(--glass-border);
    box-shadow: var(--glass-shadow), var(--glass-highlight), 0 0 0 0.5px var(--glass-outer-ring);
    backdrop-filter: blur(36px) saturate(210%);
    -webkit-backdrop-filter: blur(36px) saturate(210%);
    text-decoration: none;
    color: var(--fg);
    transition: transform 140ms var(--ease-out), background 140ms ease;
  }}

  .glass-row-card:hover {{
    transform: translateY(-1.5px);
    background: var(--glass-bg-hover);
  }}

  .row-badge {{
    width: 34px;
    height: 34px;
    border-radius: 9px;
    background: var(--badge-bg);
    color: var(--badge-fg);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    font-weight: 700;
    flex-shrink: 0;
  }}

  .row-meta {{
    min-width: 0;
    overflow: hidden;
  }}

  .row-title {{
    font-size: 13px;
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin-bottom: 1px;
  }}

  .row-sub {{
    font-size: 11.5px;
    color: var(--fg-secondary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}

  /* Single Authentic Safari Customize Button (20px from bottom-right) */
  .customize-btn {{
    position: fixed;
    right: 20px;
    bottom: 20px;
    width: 32px;
    height: 32px;
    border-radius: 50%;
    border: 1px solid var(--btn-border);
    background: var(--btn-bg);
    color: var(--btn-fg);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.12), var(--glass-highlight);
    backdrop-filter: blur(24px) saturate(180%);
    -webkit-backdrop-filter: blur(24px) saturate(180%);
    transition: background 140ms ease, transform 70ms ease-out, color 140ms ease;
    z-index: 40;
  }}

  .customize-btn:hover {{
    background: var(--btn-bg-hover);
    color: var(--fg);
  }}

  .customize-btn:active {{
    transform: scale(0.93);
  }}

  .customize-btn[aria-expanded="true"] {{
    background: var(--btn-bg-hover);
    color: var(--accent);
  }}

  /* macOS Liquid Glass Customize Start Page Popover (animation.md §4.2: 180ms Snappy Micro-Spring) */
  .customize-popover {{
    position: fixed;
    right: 20px;
    bottom: 60px;
    width: 268px;
    padding: 10px 8px 8px;
    border-radius: var(--radius-pop);
    background: var(--pop-bg);
    border: 1px solid var(--pop-border);
    box-shadow: var(--pop-shadow), var(--glass-highlight), 0 0 0 0.5px var(--pop-ring);
    backdrop-filter: blur(42px) saturate(220%);
    -webkit-backdrop-filter: blur(42px) saturate(220%);
    z-index: 50;
    opacity: 0;
    transform: translateY(6px) scale(0.94);
    transform-origin: bottom right;
    pointer-events: none;
    transition: opacity 120ms ease, transform 120ms ease;
  }}

  .customize-popover.is-open {{
    opacity: 1;
    transform: translateY(0) scale(1);
    pointer-events: auto;
    transition: opacity 180ms var(--ease-spring), transform 180ms var(--ease-spring);
  }}

  .pop-header {{
    font-size: 12px;
    font-weight: 700;
    letter-spacing: -0.01em;
    color: var(--fg-secondary);
    padding: 2px 8px 7px;
  }}

  .pop-divider {{
    height: 1px;
    background: var(--pop-divider);
    margin: 5px 8px;
  }}

  .pop-row {{
    width: 100%;
    display: flex;
    align-items: center;
    gap: 9px;
    padding: 6px 8px;
    border: none;
    border-radius: 6px;
    background: transparent;
    color: var(--fg);
    font-family: inherit;
    font-size: 13px;
    font-weight: 400;
    text-align: left;
    cursor: pointer;
    transition: background 110ms ease;
  }}

  .pop-row:hover:not(.is-disabled) {{
    background: var(--pop-row-hover);
  }}

  .pop-row.is-disabled {{
    opacity: 0.40;
    cursor: default;
  }}

  /* Authentic 14x14px macOS Checkbox (Design.md §6.4) */
  .pop-check {{
    width: 14px;
    height: 14px;
    border-radius: 4px;
    border: 1.25px solid var(--chk-border);
    background: var(--chk-bg);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    transition: background 140ms ease, border-color 140ms ease;
  }}

  .pop-check .chk-icon {{
    opacity: 0;
    transform: scale(0.65);
    transition: opacity 120ms ease, transform 140ms var(--ease-spring);
  }}

  .pop-row.is-checked .pop-check {{
    background: var(--accent);
    border-color: var(--accent);
  }}

  .pop-row.is-checked .pop-check .chk-icon {{
    opacity: 1;
    transform: scale(1);
  }}

  .pop-label {{
    flex: 1;
    line-height: 18px;
  }}

  /* Wallpaper Thumbnail Strip inside Customize Popover (pages-details.md §1) */
  .wp-strip-wrap {{
    display: grid;
    grid-template-rows: 1fr;
    opacity: 1;
    transition: grid-template-rows 200ms var(--ease-out), opacity 180ms var(--ease-out);
  }}

  .wp-strip-wrap.is-collapsed {{
    grid-template-rows: 0fr;
    opacity: 0;
    pointer-events: none;
  }}

  .wp-strip-inner {{
    overflow: hidden;
  }}

  .wp-strip {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    padding: 8px 8px 4px;
  }}

  .wp-thumb {{
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    border: none;
    background: transparent;
    cursor: pointer;
    color: var(--fg-secondary);
    font-family: inherit;
    padding: 0;
  }}

  .wp-swatch {{
    width: 100%;
    height: 40px;
    border-radius: 8px;
    border: 1.5px solid var(--pop-divider);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.35);
    transition: border-color 140ms ease, transform 120ms ease, box-shadow 140ms ease;
  }}

  .wp-thumb:hover .wp-swatch {{
    transform: scale(1.03);
  }}

  .wp-thumb.is-active .wp-swatch {{
    border-color: var(--accent);
    box-shadow: 0 0 0 2px rgba(0, 122, 255, 0.32);
  }}

  .wp-thumb.is-active .wp-name {{
    color: var(--fg);
    font-weight: 600;
  }}

  .wp-name {{
    font-size: 10.5px;
    line-height: 13px;
    white-space: nowrap;
  }}

  /* Privacy Report Liquid Glass Modal Sheet (pages-details.md §16 & animation.md §4.3) */
  .sheet-backdrop {{
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.22);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
    z-index: 80;
    opacity: 0;
    pointer-events: none;
    transition: opacity 160ms ease;
  }}

  .sheet-backdrop.is-open {{
    opacity: 1;
    pointer-events: auto;
  }}

  .privacy-sheet {{
    width: 100%;
    max-width: 560px;
    padding: 20px 22px 22px;
    border-radius: 16px;
    background: var(--pop-bg);
    border: 1px solid var(--pop-border);
    box-shadow: var(--pop-shadow), var(--glass-highlight), 0 0 0 0.5px var(--pop-ring);
    backdrop-filter: blur(36px) saturate(200%);
    -webkit-backdrop-filter: blur(36px) saturate(200%);
    transform: translateY(-18px) scale(0.97);
    transition: transform 220ms var(--ease-fluid);
  }}

  .sheet-backdrop.is-open .privacy-sheet {{
    transform: translateY(0) scale(1);
  }}

  .sheet-header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 16px;
  }}

  .sheet-title-wrap {{
    display: flex;
    align-items: center;
    gap: 11px;
  }}

  .sheet-shield {{
    width: 34px;
    height: 34px;
    border-radius: 9px;
    background: var(--shield-bg);
    color: var(--shield-fg);
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  .sheet-title {{
    font-size: 16px;
    font-weight: 700;
    letter-spacing: -0.02em;
  }}

  .sheet-date {{
    font-size: 12px;
    color: var(--fg-secondary);
  }}

  .sheet-close {{
    width: 26px;
    height: 26px;
    border-radius: 50%;
    border: none;
    background: var(--stat-bg);
    color: var(--fg-secondary);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: background 120ms ease, color 120ms ease;
  }}

  .sheet-close:hover {{
    background: var(--pop-row-hover);
    color: var(--fg);
  }}

  .sheet-stats {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    margin-bottom: 14px;
  }}

  .stat-box {{
    padding: 12px 13px;
    border-radius: 11px;
    background: var(--stat-bg);
    border: 0.5px solid var(--pop-divider);
  }}

  .stat-num {{
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.025em;
    margin-bottom: 3px;
  }}

  .stat-lbl {{
    font-size: 11.5px;
    line-height: 1.35;
    color: var(--fg-secondary);
  }}

  .sheet-note {{
    font-size: 12.5px;
    line-height: 1.48;
    color: var(--fg-secondary);
  }}

  /* Reduced Motion Fallback (animation.md §1) */
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{
      animation-duration: 120ms !important;
      transition-duration: 120ms !important;
      transition-timing-function: linear !important;
    }}
    .fav-tile:hover, .glass-row-card:hover, .customize-popover, .privacy-sheet {{
      transform: none !important;
    }}
  }}
</style>
</head>
<body class="{' '.join(body_classes)}">
  <div class="bg-layer bg-layer-primary" id="bgLayerPrimary" aria-hidden="true"></div>
  <div class="bg-layer bg-layer-next" id="bgLayerNext" aria-hidden="true"></div>

  <main class="page">
    {private_banner_html}

    <section class="section-wrap{fav_collapsed}" id="sec-favorites">
      <div class="section-inner">
        <h2 class="section-title">Favorites</h2>
        <div class="fav-grid">{''.join(fav_tiles_html)}</div>
      </div>
    </section>

    {privacy_section_html}
    {freq_section_html}
    {reading_section_html}
  </main>

  <button type="button" class="customize-btn" id="customizeBtn" title="Customize Start Page" aria-label="Customize Start Page" aria-expanded="false" aria-controls="customizePopover">
    {sliders_svg}
  </button>

  <div class="customize-popover" id="customizePopover" role="dialog" aria-label="Customize Start Page">
    <div class="pop-header">Customize Start Page</div>
    {_toggle_row("sp_favorites", "Favorites", show_favorites)}
    {_toggle_row("sp_frequently_visited", "Frequently Visited", show_freq, disabled=is_private)}
    {_toggle_row("sp_privacy_report", "Privacy Report", show_privacy, disabled=is_private)}
    {_toggle_row("sp_reading_list", "Reading List", show_reading)}
    <div class="pop-divider"></div>
    {_toggle_row("sp_background", "Background Image", show_background, disabled=is_private)}
    {wp_thumbs_html}
  </div>

  {privacy_modal_html}

<script>
(function() {{
  const state = {init_state_json};
  const btn = document.getElementById('customizeBtn');
  const pop = document.getElementById('customizePopover');
  const wpStripWrap = document.getElementById('wpStripWrap');
  const bgPrimary = document.getElementById('bgLayerPrimary');
  const bgNext = document.getElementById('bgLayerNext');

  const sectionMap = {{
    sp_favorites: document.getElementById('sec-favorites'),
    sp_frequently_visited: document.getElementById('sec-frequently-visited'),
    sp_privacy_report: document.getElementById('sec-privacy-report'),
    sp_reading_list: document.getElementById('sec-reading-list'),
  }};

  function sendSetting(key, value) {{
    try {{
      if (window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.safari) {{
        window.webkit.messageHandlers.safari.postMessage(JSON.stringify({{
          type: 'set_setting',
          key: key,
          value: value
        }}));
      }}
    }} catch (e) {{}}
  }}

  function setPopoverOpen(open) {{
    pop.classList.toggle('is-open', open);
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  }}

  btn.addEventListener('click', function(e) {{
    e.stopPropagation();
    setPopoverOpen(!pop.classList.contains('is-open'));
  }});

  document.addEventListener('click', function(e) {{
    if (pop.classList.contains('is-open') && !pop.contains(e.target) && e.target !== btn) {{
      setPopoverOpen(false);
    }}
  }});

  // Private Browsing banner controls
  const dismissPrivateBtn = document.getElementById('dismissPrivateBtn');
  const secPrivateBanner = document.getElementById('sec-private-banner');
  if (dismissPrivateBtn && secPrivateBanner) {{
    dismissPrivateBtn.addEventListener('click', function() {{
      secPrivateBanner.classList.add('is-collapsed');
    }});
  }}

  const learnMoreBtn = document.getElementById('privateLearnMoreBtn');
  const privateMoreWrap = document.getElementById('privateMoreWrap');
  if (learnMoreBtn && privateMoreWrap) {{
    learnMoreBtn.addEventListener('click', function() {{
      const open = !privateMoreWrap.classList.contains('is-open');
      privateMoreWrap.classList.toggle('is-open', open);
      learnMoreBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    }});
  }}

  // Privacy Report Modal Sheet
  const openPrivacyBtn = document.getElementById('openPrivacySheetBtn');
  const closePrivacyBtn = document.getElementById('closePrivacySheetBtn');
  const privacyBackdrop = document.getElementById('privacySheetBackdrop');

  function setSheetOpen(open) {{
    if (!privacyBackdrop) return;
    privacyBackdrop.classList.toggle('is-open', open);
    privacyBackdrop.setAttribute('aria-hidden', open ? 'false' : 'true');
  }}

  if (openPrivacyBtn) {{
    openPrivacyBtn.addEventListener('click', function() {{ setSheetOpen(true); }});
  }}
  if (closePrivacyBtn) {{
    closePrivacyBtn.addEventListener('click', function() {{ setSheetOpen(false); }});
  }}
  if (privacyBackdrop) {{
    privacyBackdrop.addEventListener('click', function(e) {{
      if (e.target === privacyBackdrop) setSheetOpen(false);
    }});
  }}

  document.addEventListener('keydown', function(e) {{
    if (e.key === 'Escape') {{
      if (pop.classList.contains('is-open')) setPopoverOpen(false);
      if (privacyBackdrop && privacyBackdrop.classList.contains('is-open')) setSheetOpen(false);
    }}
  }});

  // Customize Popover Checkboxes
  pop.querySelectorAll('.pop-row[data-key]').forEach(function(row) {{
    row.addEventListener('click', function() {{
      if (row.classList.contains('is-disabled')) return;
      const key = row.getAttribute('data-key');
      const nextVal = !state[key];
      state[key] = nextVal;
      row.classList.toggle('is-checked', nextVal);
      row.setAttribute('aria-checked', nextVal ? 'true' : 'false');

      if (key === 'sp_background' && !state.is_private) {{
        document.body.classList.toggle('has-bg', nextVal);
        if (wpStripWrap) wpStripWrap.classList.toggle('is-collapsed', !nextVal);
      }} else if (sectionMap[key]) {{
        sectionMap[key].classList.toggle('is-collapsed', !nextVal);
      }}

      sendSetting(key, nextVal);
    }});
  }});

  // Wallpaper thumbnail selection inside Customize Popover (360ms cross-fade)
  let wpSwapTimer = null;
  pop.querySelectorAll('.wp-thumb[data-wp]').forEach(function(thumb) {{
    thumb.addEventListener('click', function() {{
      const wpKey = thumb.getAttribute('data-wp');
      if (!wpKey || wpKey === state.wallpaper || !state.wallpapers[wpKey]) return;
      state.wallpaper = wpKey;

      pop.querySelectorAll('.wp-thumb').forEach(function(t) {{
        t.classList.toggle('is-active', t.getAttribute('data-wp') === wpKey);
      }});

      const nextBg = state.wallpapers[wpKey];
      if (bgPrimary && bgNext) {{
        if (wpSwapTimer) clearTimeout(wpSwapTimer);
        bgNext.style.backgroundImage = nextBg;
        bgNext.classList.add('is-visible');
        wpSwapTimer = setTimeout(function() {{
          bgPrimary.style.backgroundImage = nextBg;
          bgNext.classList.remove('is-visible');
        }}, 370);
      }}

      sendSetting('wallpaper', wpKey);
    }});
  }});
}})();
</script>
</body>
</html>
"""
