"""Crisp Apple SF-Symbol-style monochrome SVG icons & Chrome-style window controls for Safari Tahoe 27."""

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("GdkPixbuf", "2.0")

from gi.repository import GdkPixbuf, Gio, GLib, Gtk

ICONS = {
    "sidebar": (
        '<svg viewBox="0 0 20 20" fill="none" stroke="{color}" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="2.5" y="3.5" width="15" height="13" rx="2.6"/>'
        '<line x1="7.2" y1="3.5" x2="7.2" y2="16.5"/>'
        '<line x1="4.4" y1="6.8" x2="5.6" y2="6.8"/>'
        '<line x1="4.4" y1="9.3" x2="5.6" y2="9.3"/>'
        '<line x1="4.4" y1="11.8" x2="5.6" y2="11.8"/>'
        "</svg>"
    ),
    "back": (
        '<svg viewBox="0 0 20 20" fill="none" stroke="{color}" stroke-width="1.75" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<polyline points="12.5 4.5 7 10 12.5 15.5"/>'
        "</svg>"
    ),
    "forward": (
        '<svg viewBox="0 0 20 20" fill="none" stroke="{color}" stroke-width="1.75" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<polyline points="7.5 4.5 13 10 7.5 15.5"/>'
        "</svg>"
    ),
    "shield": (
        '<svg viewBox="0 0 20 20" fill="none" stroke="{color}" stroke-width="1.45" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M10 2.6L4 5v4.6c0 3.7 2.5 6.5 6 7.8 3.5-1.3 6-4.1 6-7.8V5l-6-2.4z"/>'
        '<path d="M10 3.2v13.6" stroke-opacity="0.45"/>'
        "</svg>"
    ),
    "reader": (
        '<svg viewBox="0 0 20 20" fill="none" stroke="{color}" stroke-width="1.45" '
        'stroke-linecap="round">'
        '<line x1="3.5" y1="5.5" x2="16.5" y2="5.5"/>'
        '<line x1="3.5" y1="9.2" x2="16.5" y2="9.2"/>'
        '<line x1="3.5" y1="12.9" x2="13.5" y2="12.9"/>'
        '<line x1="3.5" y1="16.2" x2="10.5" y2="16.2"/>'
        "</svg>"
    ),
    "page_menu": (
        '<svg viewBox="0 0 20 20" fill="none" stroke="{color}" stroke-width="1.45" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="3.2" y="3.8" width="13.6" height="9.2" rx="2.0"/>'
        '<line x1="6.0" y1="7.0" x2="14.0" y2="7.0"/>'
        '<line x1="6.0" y1="10.0" x2="11.6" y2="10.0"/>'
        '<line x1="4.5" y1="16.0" x2="15.5" y2="16.0"/>'
        "</svg>"
    ),
    "lock": (
        '<svg viewBox="0 0 16 16" fill="none" stroke="{color}" stroke-width="1.4" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="3.5" y="7" width="9" height="6.8" rx="1.6" fill="{color}" fill-opacity="0.16"/>'
        '<path d="M5.4 7V5.2a2.6 2.6 0 0 1 5.2 0V7"/>'
        "</svg>"
    ),
    "reload": (
        '<svg viewBox="0 0 20 20" fill="none" stroke="{color}" stroke-width="1.55" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M15.4 10.6a5.6 5.6 0 1 1-1.3-4.3"/>'
        '<polyline points="14.5 3.3 14.8 6.8 11.3 6.5"/>'
        "</svg>"
    ),
    "stop": (
        '<svg viewBox="0 0 20 20" fill="none" stroke="{color}" stroke-width="1.65" '
        'stroke-linecap="round">'
        '<line x1="5.5" y1="5.5" x2="14.5" y2="14.5"/>'
        '<line x1="14.5" y1="5.5" x2="5.5" y2="14.5"/>'
        "</svg>"
    ),
    "downloads": (
        '<svg viewBox="0 0 20 20" fill="none" stroke="{color}" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="10" cy="10" r="7.2"/>'
        '<line x1="10" y1="6.4" x2="10" y2="12.8"/>'
        '<polyline points="7.3 10.4 10 13.1 12.7 10.4"/>'
        "</svg>"
    ),
    "share": (
        '<svg viewBox="0 0 20 20" fill="none" stroke="{color}" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M6.8 8.2H5.2A1.7 1.7 0 0 0 3.5 9.9v5.9a1.7 1.7 0 0 0 1.7 1.7h9.6a1.7 1.7 0 0 0 1.7-1.7V9.9a1.7 1.7 0 0 0-1.7-1.7h-1.6"/>'
        '<line x1="10" y1="12.2" x2="10" y2="3.2"/>'
        '<polyline points="7.2 5.8 10 3 12.8 5.8"/>'
        "</svg>"
    ),
    "plus": (
        '<svg viewBox="0 0 20 20" fill="none" stroke="{color}" stroke-width="1.65" '
        'stroke-linecap="round">'
        '<line x1="10" y1="4.2" x2="10" y2="15.8"/>'
        '<line x1="4.2" y1="10" x2="15.8" y2="10"/>'
        "</svg>"
    ),
    "tabs": (
        '<svg viewBox="0 0 20 20" fill="none" stroke="{color}" stroke-width="1.45" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="3.2" y="6.2" width="10.2" height="10.2" rx="2.2"/>'
        '<path d="M6.6 6.2V4.8a1.6 1.6 0 0 1 1.6-1.6h7a1.6 1.6 0 0 1 1.6 1.6v7a1.6 1.6 0 0 1-1.6 1.6h-1.8"/>'
        "</svg>"
    ),
    "settings": (
        '<svg viewBox="0 0 20 20" fill="none" stroke="{color}" stroke-width="1.45" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="10" cy="10" r="2.7"/>'
        '<path d="M10 2.6v1.6M10 15.8v1.6M2.6 10h1.6M15.8 10h1.6'
        'M4.77 4.77l1.13 1.13M14.1 14.1l1.13 1.13'
        'M15.23 4.77l-1.13 1.13M5.9 14.1l-1.13 1.13"/>'
        '<circle cx="10" cy="10" r="5.6" stroke-dasharray="1.8 1.9" stroke-opacity="0.55"/>'
        "</svg>"
    ),
    "more": (
        '<svg viewBox="0 0 20 20" fill="{color}">'
        '<circle cx="4.8" cy="10" r="1.45"/>'
        '<circle cx="10" cy="10" r="1.45"/>'
        '<circle cx="15.2" cy="10" r="1.45"/>'
        "</svg>"
    ),
    "globe": (
        '<svg viewBox="0 0 16 16" fill="none" stroke="{color}" stroke-width="1.25">'
        '<circle cx="8" cy="8" r="6"/>'
        '<ellipse cx="8" cy="8" rx="2.7" ry="6"/>'
        '<line x1="2.2" y1="8" x2="13.8" y2="8"/>'
        "</svg>"
    ),
    "close_sm": (
        '<svg viewBox="0 0 14 14" fill="none" stroke="{color}" stroke-width="1.6" '
        'stroke-linecap="round">'
        '<line x1="3.8" y1="3.8" x2="10.2" y2="10.2"/>'
        '<line x1="10.2" y1="3.8" x2="3.8" y2="10.2"/>'
        "</svg>"
    ),
    "search": (
        '<svg viewBox="0 0 16 16" fill="none" stroke="{color}" stroke-width="1.5" '
        'stroke-linecap="round">'
        '<circle cx="7.2" cy="7.2" r="4.6"/>'
        '<line x1="10.7" y1="10.7" x2="13.8" y2="13.8"/>'
        "</svg>"
    ),
    # Chrome-style right-side window controls matching user reference
    "win_min": (
        '<svg viewBox="0 0 16 16" fill="none" stroke="{color}" stroke-width="1.85" '
        'stroke-linecap="round">'
        '<line x1="2.8" y1="11.6" x2="13.2" y2="11.6"/>'
        "</svg>"
    ),
    "win_max": (
        '<svg viewBox="0 0 16 16" fill="none" stroke="{color}" stroke-width="1.75" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="2.8" y="2.8" width="10.4" height="10.4" rx="2.2"/>'
        "</svg>"
    ),
    "win_restore": (
        '<svg viewBox="0 0 16 16" fill="none" stroke="{color}" stroke-width="1.75" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="5.2" y="2.4" width="8.4" height="8.4" rx="2.2"/>'
        '<path d="M2.5 5.5v5.8a2.2 2.2 0 0 0 2.2 2.2h5.8"/>'
        "</svg>"
    ),
    "win_close": (
        '<svg viewBox="0 0 16 16" fill="none" stroke="{color}" stroke-width="1.85" '
        'stroke-linecap="round">'
        '<line x1="3.3" y1="3.3" x2="12.7" y2="12.7"/>'
        '<line x1="12.7" y1="3.3" x2="3.3" y2="12.7"/>'
        "</svg>"
    ),
}

_PIXBUF_CACHE = {}


def get_icon_pixbuf(name, color="#424245", size=17):
    key = (name, color, size)
    if key in _PIXBUF_CACHE:
        return _PIXBUF_CACHE[key]
    svg_template = ICONS.get(name, ICONS["globe"])
    svg_bytes = svg_template.format(color=color).encode("utf-8")
    stream = Gio.MemoryInputStream.new_from_bytes(GLib.Bytes.new(svg_bytes))
    pb = GdkPixbuf.Pixbuf.new_from_stream_at_scale(stream, size, size, True, None)
    _PIXBUF_CACHE[key] = pb
    return pb


def make_icon_image(name, color="#424245", size=17):
    return Gtk.Image.new_from_pixbuf(get_icon_pixbuf(name, color=color, size=size))
