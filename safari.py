#!/usr/bin/env python3
"""Safari Tahoe 27 for Ubuntu — macOS Tahoe 27 (Liquid Glass) browser powered by GTK 3.24 + WebKit2GTK 4.1."""

import json
import re
import subprocess
import sys
import threading
import urllib.parse
import urllib.request
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
gi.require_version("WebKit2", "4.1")

from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk, Pango, WebKit2

from icons import get_icon_pixbuf, make_icon_image
import internal_pages
from settings_page import render_settings_page
from start_page import render_start_page
from storage import CACHE_DIR, DATA_DIR, SEARCH_ENGINES, SafariStorage

APP_DIR = Path(__file__).resolve().parent
SAFARI_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/27.2 Safari/605.1.15"
)

THEME_COLOR_JS = r"""
(function() {
  try {
    const metas = document.querySelectorAll('meta[name="theme-color"]');
    for (const m of metas) {
      const media = m.getAttribute('media');
      if (!media || (window.matchMedia && window.matchMedia(media).matches)) {
        const c = (m.getAttribute('content') || '').trim();
        if (c) return c;
      }
    }
    const probe = (el) => {
      if (!el) return null;
      const bg = getComputedStyle(el).backgroundColor;
      if (!bg || bg === 'transparent' || bg === 'rgba(0, 0, 0, 0)') return null;
      const m = bg.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/);
      if (m && (m[4] === undefined || parseFloat(m[4]) > 0.25)) return bg;
      return null;
    };
    const midX = Math.max(10, Math.floor((window.innerWidth || 800) / 2));
    let el = document.elementFromPoint ? document.elementFromPoint(midX, 8) : null;
    for (let i = 0; i < 6 && el; i++) {
      const c = probe(el);
      if (c) return c;
      el = el.parentElement;
    }
    return probe(document.body) || probe(document.documentElement) || '';
  } catch (e) {
    return '';
  }
})();
"""

# Authentic macOS Safari Tahoe 27 Reader View with Summary, Table of Contents, and 4 Themes
READER_MODE_JS = r"""
(function() {
  const existing = document.getElementById('__safari_reader_overlay');
  if (existing) {
    existing.style.opacity = '0';
    try { window.webkit.messageHandlers.safari.postMessage(JSON.stringify({type:'reader_theme', color:''})); } catch(e){}
    setTimeout(() => {
      existing.remove();
      document.documentElement.style.overflow = '';
    }, 180);
    return;
  }

  const esc = (s) => String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  const candidates = document.querySelectorAll('article, main, [role="main"], .post-content, .article-body');
  const root = candidates[0] || document.body;
  const title = (document.querySelector('h1') && document.querySelector('h1').innerText.trim()) || document.title || 'Reader View';
  const host = (location.hostname || '').replace(/^www\./, '');

  const nodes = Array.from(root.querySelectorAll('h1, h2, h3, p, blockquote, pre, li'))
    .filter(el => el.innerText && el.innerText.trim().length > 22)
    .slice(0, 140);

  const headings = [];
  const summaryParts = [];
  let hIdx = 0;
  const bodyHtml = nodes.length
    ? nodes.map(el => {
        const tag = el.tagName.toLowerCase();
        const txt = el.innerText.trim();
        if ((tag === 'h2' || tag === 'h3') && headings.length < 10) {
          const id = '__sr_h_' + (hIdx++);
          headings.push({ id, text: txt.slice(0, 80) });
          return `<${tag} id="${id}" style="margin:28px 0 12px;line-height:1.25;">${esc(txt)}</${tag}>`;
        }
        if (tag === 'p' && summaryParts.length < 2 && txt.length > 50) {
          summaryParts.push(txt.slice(0, 180));
        }
        if (tag === 'h1') return `<h2 style="margin:26px 0 12px;">${esc(txt)}</h2>`;
        if (tag === 'blockquote') return `<blockquote style="border-left:3px solid #007aff;padding-left:16px;margin:18px 0;opacity:0.86;">${esc(txt)}</blockquote>`;
        if (tag === 'pre') return `<pre style="padding:14px;border-radius:10px;background:rgba(128,128,128,0.12);overflow-x:auto;font-size:14px;">${esc(txt)}</pre>`;
        return `<p style="margin:0 0 18px;">${esc(txt)}</p>`;
      }).join('\n')
    : '<p>Safari Reader could not extract a long-form article from this webpage.</p>';

  const summaryText = summaryParts.length
    ? esc(summaryParts.join(' '))
    : 'Clean, distraction-free reading view formatted with Safari Tahoe 27 typography.';

  const tocHtml = headings.length
    ? headings.map((h, i) =>
        `<a href="#${h.id}" data-sr-jump="${h.id}" style="display:block;padding:5px 0;color:inherit;text-decoration:none;opacity:0.84;font-size:13.5px;line-height:1.35;">${i + 1}. ${esc(h.text)}</a>`
      ).join('')
    : '<div style="font-size:13px;opacity:0.65;">No section headings detected.</div>';

  const THEMES = {
    white: { outer: '#ececef', sheet: '#ffffff', text: '#1b1b1b', sub: '#666666', side: '#f4f4f6', border: 'rgba(0,0,0,0.10)', ctrl: '#f2f2f5' },
    sepia: { outer: '#efe5d2', sheet: '#f8f1e3', text: '#4f321c', sub: '#7a5c43', side: '#f3e9d6', border: 'rgba(79,50,28,0.16)', ctrl: '#ece0c8' },
    gray:  { outer: '#4a4a4c', sheet: '#5a5a5c', text: '#f2f2f5', sub: '#c7c7cc', side: '#505052', border: 'rgba(255,255,255,0.16)', ctrl: '#3e3e42' },
    black: { outer: '#0b0b0d', sheet: '#121214', text: '#f2f2f7', sub: '#98989d', side: '#18181b', border: 'rgba(255,255,255,0.14)', ctrl: '#242428' }
  };

  let curTheme = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'black' : 'white';
  let fontSize = 19;
  let fontFamily = '"New York", Georgia, serif';

  const overlay = document.createElement('div');
  overlay.id = '__safari_reader_overlay';
  overlay.style.cssText = 'position:fixed;inset:0;z-index:2147483647;display:flex;opacity:0;transition:opacity 240ms cubic-bezier(0.4,0,0.2,1),background-color 200ms ease,color 200ms ease;font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text",sans-serif;';

  overlay.innerHTML = `
    <style>
      #__safari_reader_overlay h1,
      #__safari_reader_overlay h2,
      #__safari_reader_overlay h3,
      #__safari_reader_overlay p,
      #__safari_reader_overlay li,
      #__safari_reader_overlay blockquote,
      #__safari_reader_overlay a {
        color: inherit !important;
        border-bottom: none !important;
        background: transparent !important;
      }
      #__safari_reader_overlay select#__sr_font,
      #__safari_reader_overlay select#__sr_font option {
        background-color: var(--sr-ctrl) !important;
        color: var(--sr-text) !important;
        border: 1px solid var(--sr-border) !important;
      }
    </style>
    <div id="__sr_main" style="flex:1;overflow-y:auto;padding:28px 32px 96px;display:flex;justify-content:center;">
      <article id="__sr_sheet" style="width:100%;max-width:740px;border-radius:14px;padding:48px 56px 72px;box-shadow:0 6px 28px rgba(0,0,0,0.10);transition:background-color 200ms ease,color 200ms ease;height:fit-content;">
        <div id="__sr_hud" style="display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:28px;padding-bottom:14px;border-bottom:1px solid rgba(128,128,128,0.22);font-size:12.5px;">
          <span style="opacity:0.68;font-weight:500;">${esc(host || 'Safari Reader')}</span>
          <div style="display:flex;align-items:center;gap:8px;">
            <button data-sr-theme="white" title="White" style="width:18px;height:18px;border-radius:50%;border:1.5px solid #c7c7cc;background:#fff;cursor:pointer;"></button>
            <button data-sr-theme="sepia" title="Sepia" style="width:18px;height:18px;border-radius:50%;border:1.5px solid #c9b594;background:#f8f1e3;cursor:pointer;"></button>
            <button data-sr-theme="gray" title="Gray" style="width:18px;height:18px;border-radius:50%;border:1.5px solid #7c7c80;background:#5a5a5c;cursor:pointer;"></button>
            <button data-sr-theme="black" title="Black" style="width:18px;height:18px;border-radius:50%;border:1.5px solid #48484a;background:#121212;cursor:pointer;"></button>
            <span style="width:1px;height:14px;background:rgba(128,128,128,0.28);margin:0 2px;"></span>
            <button id="__sr_fminus" style="border:1px solid rgba(128,128,128,0.28);background:transparent;color:inherit;border-radius:6px;padding:2px 8px;cursor:pointer;font-size:12px;">A−</button>
            <button id="__sr_fplus" style="border:1px solid rgba(128,128,128,0.28);background:transparent;color:inherit;border-radius:6px;padding:2px 8px;cursor:pointer;font-size:13px;">A+</button>
            <select id="__sr_font" style="border-radius:6px;padding:3px 8px;font-size:12px;cursor:pointer;">
              <option value='"New York", Georgia, serif'>New York</option>
              <option value='-apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif'>San Francisco</option>
              <option value='Charter, Georgia, serif'>Charter</option>
              <option value='Georgia, serif'>Georgia</option>
            </select>
            <button id="__safari_reader_close" style="border:1px solid rgba(128,128,128,0.28);background:rgba(128,128,128,0.14);color:inherit;border-radius:7px;padding:3px 11px;cursor:pointer;font-size:12px;font-weight:500;">Close</button>
          </div>
        </div>
        <h1 style="font-size:36px;line-height:1.18;font-weight:700;letter-spacing:-0.02em;margin:0 0 24px;font-family:-apple-system,BlinkMacSystemFont,'SF Pro Display',sans-serif;">${esc(title)}</h1>
        <div id="__sr_body" style="line-height:1.72;">${bodyHtml}</div>
      </article>
    </div>
    <aside id="__sr_aside" style="width:290px;padding:32px 24px;overflow-y:auto;border-left:1px solid rgba(128,128,128,0.16);transition:background-color 200ms ease,color 200ms ease;">
      <div style="font-size:15px;font-weight:700;margin-bottom:10px;">Summary</div>
      <p style="font-size:13.5px;line-height:1.55;opacity:0.82;margin:0 0 28px;">${summaryText}</p>
      <div style="font-size:15px;font-weight:700;margin-bottom:10px;">Table of Contents</div>
      <div>${tocHtml}</div>
    </aside>
  `;

  document.body.appendChild(overlay);
  document.documentElement.style.overflow = 'hidden';

  const sheet = document.getElementById('__sr_sheet');
  const aside = document.getElementById('__sr_aside');
  const bodyEl = document.getElementById('__sr_body');

  const applyTheme = () => {
    const t = THEMES[curTheme];
    overlay.style.setProperty('--sr-ctrl', t.ctrl);
    overlay.style.setProperty('--sr-text', t.text);
    overlay.style.setProperty('--sr-border', t.border);
    overlay.style.backgroundColor = t.outer;
    overlay.style.color = t.text;
    sheet.style.backgroundColor = t.sheet;
    sheet.style.color = t.text;
    aside.style.backgroundColor = t.side;
    aside.style.borderLeftColor = t.border;
    bodyEl.style.fontSize = fontSize + 'px';
    bodyEl.style.fontFamily = fontFamily;
    try { window.webkit.messageHandlers.safari.postMessage(JSON.stringify({type:'reader_theme', color: t.outer})); } catch(e){}
  };
  applyTheme();
  requestAnimationFrame(() => { overlay.style.opacity = '1'; });

  overlay.querySelectorAll('[data-sr-theme]').forEach(btn => {
    btn.onclick = () => { curTheme = btn.getAttribute('data-sr-theme'); applyTheme(); };
  });
  document.getElementById('__sr_fminus').onclick = () => { fontSize = Math.max(14, fontSize - 2); applyTheme(); };
  document.getElementById('__sr_fplus').onclick = () => { fontSize = Math.min(28, fontSize + 2); applyTheme(); };
  document.getElementById('__sr_font').onchange = (e) => { fontFamily = e.target.value; applyTheme(); };
  overlay.querySelectorAll('[data-sr-jump]').forEach(a => {
    a.onclick = (e) => {
      e.preventDefault();
      const target = document.getElementById(a.getAttribute('data-sr-jump'));
      if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    };
  });
  document.getElementById('__safari_reader_close').onclick = () => {
    overlay.style.opacity = '0';
    try { window.webkit.messageHandlers.safari.postMessage(JSON.stringify({type:'reader_theme', color:''})); } catch(e){}
    setTimeout(() => { overlay.remove(); document.documentElement.style.overflow = ''; }, 180);
  };
})();
"""

# Interactive Safari Tahoe 27 Distraction Control ("Hide Distracting Items")
DISTRACTION_CONTROL_JS = r"""
(function() {
  if (window.__safariDistractionCleanup) {
    window.__safariDistractionCleanup();
    return;
  }
  const banner = document.createElement('div');
  banner.id = '__safari_dc_banner';
  banner.style.cssText = 'position:fixed;top:12px;left:50%;transform:translateX(-50%);z-index:2147483647;display:flex;align-items:center;gap:14px;padding:9px 16px;border-radius:14px;background:rgba(0,122,255,0.92);color:#fff;font-family:-apple-system,BlinkMacSystemFont,sans-serif;font-size:13px;font-weight:500;box-shadow:0 10px 28px rgba(0,0,0,0.28);';
  banner.innerHTML = '<span>Select distracting items to hide</span><button id="__safari_dc_done" style="border:none;background:#fff;color:#007aff;border-radius:8px;padding:4px 12px;font-weight:600;cursor:pointer;font-size:12px;">Done</button>';
  document.body.appendChild(banner);

  let highlighted = null;
  let prevOutline = '';
  const clearHighlight = () => {
    if (highlighted) { highlighted.style.outline = prevOutline; highlighted = null; }
  };
  const onMove = (e) => {
    const el = e.target;
    if (!el || banner.contains(el) || el === document.body || el === document.documentElement) return;
    if (highlighted !== el) {
      clearHighlight();
      highlighted = el;
      prevOutline = el.style.outline;
      el.style.outline = '2px solid #007aff';
    }
  };
  const onClick = (e) => {
    const el = e.target;
    if (!el || banner.contains(el)) return;
    e.preventDefault();
    e.stopPropagation();
    clearHighlight();
    el.style.transition = 'opacity 360ms ease, transform 360ms ease, filter 360ms ease';
    el.style.opacity = '0';
    el.style.transform = 'scale(0.94)';
    el.style.filter = 'blur(6px)';
    setTimeout(() => { el.style.display = 'none'; }, 370);
  };
  document.addEventListener('mousemove', onMove, true);
  document.addEventListener('click', onClick, true);

  const cleanup = () => {
    clearHighlight();
    document.removeEventListener('mousemove', onMove, true);
    document.removeEventListener('click', onClick, true);
    banner.remove();
    window.__safariDistractionCleanup = null;
  };
  window.__safariDistractionCleanup = cleanup;
  document.getElementById('__safari_dc_done').onclick = cleanup;
})();
"""

NAMED_COLORS = {
    "white": (255, 255, 255),
    "black": (0, 0, 0),
    "silver": (192, 192, 192),
    "gray": (128, 128, 128),
    "grey": (128, 128, 128),
    "navy": (0, 0, 128),
    "blue": (0, 0, 255),
    "red": (255, 0, 0),
    "green": (0, 128, 0),
}


def detect_ubuntu_color_scheme():
    """Detect Ubuntu GNOME dark/light preference via gsettings."""
    try:
        out = subprocess.check_output(
            ["gsettings", "get", "org.gnome.desktop.interface", "color-scheme"],
            stderr=subprocess.DEVNULL,
            timeout=1.5,
            text=True,
        ).strip().strip("'\"")
        if "dark" in out.lower():
            return "dark"
        if "light" in out.lower():
            return "light"
    except Exception:
        pass
    try:
        out = subprocess.check_output(
            ["gsettings", "get", "org.gnome.desktop.interface", "gtk-theme"],
            stderr=subprocess.DEVNULL,
            timeout=1.5,
            text=True,
        ).strip().strip("'\"")
        if "dark" in out.lower():
            return "dark"
    except Exception:
        pass
    return "light"


def parse_css_color(color_str):
    """Parse hex, rgb(), rgba(), or named CSS color into (r, g, b) ints, or None."""
    if not color_str or not isinstance(color_str, str):
        return None
    s = color_str.strip().lower()
    if not s or s == "transparent":
        return None
    if s in NAMED_COLORS:
        return NAMED_COLORS[s]
    if s.startswith("#"):
        h = s[1:]
        if len(h) == 3:
            try:
                return tuple(int(c * 2, 16) for c in h)
            except ValueError:
                return None
        if len(h) in (6, 8):
            try:
                return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            except ValueError:
                return None
    m = re.match(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*([\d.]+))?\s*\)", s)
    if m:
        alpha = float(m.group(4)) if m.group(4) is not None else 1.0
        if alpha < 0.25:
            return None
        return (
            max(0, min(255, int(m.group(1)))),
            max(0, min(255, int(m.group(2)))),
            max(0, min(255, int(m.group(3)))),
        )
    return None


def relative_luminance(rgb):
    """Compute WCAG 2.1 relative luminance in [0.0, 1.0]."""
    def _lin(c):
        v = c / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def shift_rgb(rgb, delta):
    """Lighten (delta > 0) or darken (delta < 0) an RGB tuple."""
    return tuple(max(0, min(255, c + delta)) for c in rgb)


def normalize_input_to_url(text, search_engine_key="google"):
    raw = text.strip()
    if not raw:
        return "safari://start"
    lower = raw.lower()
    if lower in ("safari://setting", "safari://settings"):
        return "safari://settings"
    if raw.startswith(("http://", "https://", "safari://", "file://", "about:")):
        return raw
    if " " not in raw and ("." in raw or raw.startswith("localhost")):
        return "https://" + raw
    _, template = SEARCH_ENGINES.get(search_engine_key, SEARCH_ENGINES["google"])
    return template.format(urllib.parse.quote_plus(raw))


def display_text_for_bar(uri, show_full_url=False):
    """Return Safari Smart Search Field text when unfocused."""
    if not uri or uri == "safari://start":
        return ""
    if uri.startswith("safari://"):
        if show_full_url:
            return uri
        host = urllib.parse.urlparse(uri).netloc.lower()
        labels = {
            "settings": "Safari Settings",
            "setting": "Safari Settings",
            "history": "History",
            "bookmarks": "Bookmarks",
            "downloads": "Downloads",
            "about": "About Safari",
            "offline": "Offline",
            "error": "Cannot Open Page",
        }
        return labels.get(host, uri)
    if show_full_url:
        return uri
    parsed = urllib.parse.urlparse(uri)
    host = parsed.netloc or uri
    if host.startswith("www."):
        host = host[4:]
    return host


class BrowserTab:
    def __init__(self, window, webview):
        self.window = window
        self.webview = webview
        self.title = "Start Page"
        self.uri = "safari://start"
        self.loading = False
        self.progress = 0.0
        self.theme_rgb = None
        self.tab_widget = None
        self.tab_box = None
        self.tab_label = None
        self.favicon_img = None
        self.close_btn = None
        self.close_img = None
        self.has_real_favicon = False


class SafariWindow(Gtk.ApplicationWindow):
    def __init__(self, app, storage, is_private=False, initial_url=None):
        super().__init__(application=app, title="Safari")
        self.app = app
        self.storage = storage
        self.is_private = is_private
        self.tabs = []
        self.active_tab = None
        self.closed_urls = []
        self.downloads = []
        self.sidebar_section = "bookmarks"
        self.overview_active = False
        self._updating_url = False
        self._themed_icons = []  # (Gtk.Image, icon_name, size)
        self._toolbar_is_dark = False
        self._close_hovered = False
        self._ctx_popover = None

        # Enable RGBA visual for crisp Liquid Glass translucency & soft shadows
        screen = self.get_screen()
        if screen:
            visual = screen.get_rgba_visual()
            if visual and screen.is_composited():
                self.set_visual(visual)

        # Dedicated CSS provider for live Tahoe 27 adaptive toolbar tinting
        self.adaptive_css_provider = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            self.adaptive_css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 10,
        )

        self.set_default_size(1340, 860)
        self.set_decorated(False)
        self.set_position(Gtk.WindowPosition.CENTER)

        ctx = self.get_style_context()
        ctx.add_class("safari-window")

        # Enable smooth edge/corner resizing on frameless CSD window
        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.POINTER_MOTION_MASK)
        self.connect("button-press-event", self._on_window_edge_press)
        self.connect("window-state-event", self._on_window_state_event)

        self.ucm = self._create_user_content_manager()
        self.web_context = self._create_web_context()
        self.web_settings = self._create_web_settings()

        # Root layout
        root_vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(root_vbox)

        # 1. Unified macOS Tahoe 27 Liquid Glass Toolbar (with grouped glass pills & right-side Chrome window controls)
        self.toolbar = self._build_toolbar()
        root_vbox.pack_start(self.toolbar, False, False, 0)

        # 2. Separate Tab Bar Strip wrapped in Gtk.Revealer (200ms slide-down per animation.md)
        self.tabbar_revealer = Gtk.Revealer()
        self.tabbar_revealer.set_transition_type(Gtk.RevealerTransitionType.SLIDE_DOWN)
        self.tabbar_revealer.set_transition_duration(200)
        self.tabbar_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        self.tabbar_box.set_homogeneous(True)
        self.tabbar_box.get_style_context().add_class("safari-tabbar")
        self.tabbar_revealer.add(self.tabbar_box)
        root_vbox.pack_start(self.tabbar_revealer, False, False, 0)

        # 3. Optional Favorites Bar (Ctrl+Shift+F, 180ms slide-down per Structure.md [A3])
        self.favbar_revealer = Gtk.Revealer()
        self.favbar_revealer.set_transition_type(Gtk.RevealerTransitionType.SLIDE_DOWN)
        self.favbar_revealer.set_transition_duration(180)
        self.favbar_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        self.favbar_box.get_style_context().add_class("safari-favorites-bar")
        self.favbar_revealer.add(self.favbar_box)
        root_vbox.pack_start(self.favbar_revealer, False, False, 0)

        # 4. Main Content Area (Animated Collapsible Sidebar + WebViews + Overlays)
        self.content_hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        root_vbox.pack_start(self.content_hbox, True, True, 0)

        self.sidebar_revealer = Gtk.Revealer()
        self.sidebar_revealer.set_transition_type(Gtk.RevealerTransitionType.SLIDE_RIGHT)
        self.sidebar_revealer.set_transition_duration(240)
        self.sidebar = self._build_sidebar()
        self.sidebar_revealer.add(self.sidebar)
        self.content_hbox.pack_start(self.sidebar_revealer, False, False, 0)

        self.web_overlay = Gtk.Overlay()
        self.content_hbox.pack_start(self.web_overlay, True, True, 0)

        self.main_stack = Gtk.Stack()
        self.main_stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        self.main_stack.set_transition_duration(120)
        self.web_overlay.add(self.main_stack)

        # Tab Overview grid
        self.overview_scroller = Gtk.ScrolledWindow()
        self.overview_scroller.get_style_context().add_class("tab-overview-bg")
        self.overview_flow = Gtk.FlowBox()
        self.overview_flow.set_valign(Gtk.Align.START)
        self.overview_flow.set_max_children_per_line(4)
        self.overview_flow.set_row_spacing(16)
        self.overview_flow.set_column_spacing(16)
        self.overview_flow.set_selection_mode(Gtk.SelectionMode.NONE)
        self.overview_scroller.add(self.overview_flow)
        self.main_stack.add_named(self.overview_scroller, "__overview__")

        # Floating Safari Find Bar (top-right, animated 180ms slide-down)
        self.find_revealer = Gtk.Revealer()
        self.find_revealer.set_transition_type(Gtk.RevealerTransitionType.SLIDE_DOWN)
        self.find_revealer.set_transition_duration(180)
        self.find_revealer.set_halign(Gtk.Align.END)
        self.find_revealer.set_valign(Gtk.Align.START)
        self.find_bar = self._build_find_bar()
        self.find_revealer.add(self.find_bar)
        self.web_overlay.add_overlay(self.find_revealer)

        # Floating Safari Link Hover Status Pill (bottom-left)
        self.status_pill = Gtk.Label(label="")
        self.status_pill.get_style_context().add_class("safari-status-pill")
        self.status_pill.set_halign(Gtk.Align.START)
        self.status_pill.set_valign(Gtk.Align.END)
        self.status_pill.set_ellipsize(Pango.EllipsizeMode.END)
        self.status_pill.set_max_width_chars(85)
        self.web_overlay.add_overlay(self.status_pill)

        self.connect("key-press-event", self._on_key_press)
        self.connect("map-event", self._on_window_mapped)

        self._apply_theme_classes()
        self._refresh_favorites_bar()
        self.show_all()
        self.sidebar_revealer.set_reveal_child(False)
        self.find_revealer.set_reveal_child(False)
        self.favbar_revealer.set_reveal_child(bool(self.storage.settings.get("show_favorites_bar", False)))
        self.tabbar_revealer.set_reveal_child(False)
        self.status_pill.hide()
        self.lock_img.hide()
        self.compact_tabs_box.hide()

        self.new_tab(initial_url or self._default_new_window_url())
        self._focus_active_webview_async()

    def _on_window_mapped(self, *_):
        self._focus_active_webview_async()
        return False

    def _focus_active_webview_async(self):
        def _do():
            if self.active_tab and self.active_tab.webview:
                self.active_tab.webview.grab_focus()
                self._sync_toolbar_with_active_tab()
            return False
        GLib.idle_add(_do)

    # ------------------------------------------------------------------
    # Theme & Adaptive Tahoe 27 Toolbar Color Matching
    # ------------------------------------------------------------------
    def _effective_theme(self):
        if self.is_private:
            return "dark"
        appearance = self.storage.settings.get("appearance", "auto")
        if appearance == "dark":
            return "dark"
        if appearance == "light":
            return "light"
        return detect_ubuntu_color_scheme()

    def _is_dark(self):
        return self._effective_theme() == "dark"

    def _icon_color(self):
        return "#e5e5ea" if self._toolbar_is_dark else "#3c3c43"

    def _win_ctrl_color(self):
        return "#f2f2f7" if self._toolbar_is_dark else "#1d1d1f"

    def _apply_theme_classes(self):
        ctx = self.get_style_context()
        ctx.remove_class("safari-dark")
        ctx.remove_class("safari-private")
        if self.is_private:
            ctx.add_class("safari-private")
            self._toolbar_is_dark = True
        elif self._is_dark():
            ctx.add_class("safari-dark")
            self._toolbar_is_dark = True
        else:
            self._toolbar_is_dark = False
        self._apply_adaptive_toolbar_rgb(
            self.active_tab.theme_rgb if (self.active_tab and self.storage.settings.get("adaptive_toolbar_color", True)) else None
        )

    def _apply_adaptive_toolbar_rgb(self, rgb):
        ctx = self.get_style_context()
        if rgb is None or not self.storage.settings.get("adaptive_toolbar_color", True):
            self._toolbar_is_dark = self.is_private or self._is_dark()
            ctx.remove_class("toolbar-is-dark")
            self.adaptive_css_provider.load_from_data(b"")
            self._refresh_all_icons()
            return

        r, g, b = rgb
        lum = relative_luminance(rgb)
        self._toolbar_is_dark = lum < 0.42

        if self._toolbar_is_dark:
            ctx.add_class("toolbar-is-dark")
            tr, tg, tb = shift_rgb(rgb, -10)
            ar, ag, ab = shift_rgb(rgb, 20)
            border = "rgba(255, 255, 255, 0.11)"
            sheen = "rgba(255, 255, 255, 0.09)"
            tab_active_border = "rgba(255, 255, 255, 0.14)"
            pill_bg = "rgba(255, 255, 255, 0.085)"
            pill_border = "rgba(255, 255, 255, 0.12)"
            url_bg = "rgba(255, 255, 255, 0.10)"
            url_bg_hover = "rgba(255, 255, 255, 0.14)"
            url_border = "rgba(255, 255, 255, 0.13)"
            url_focus_bg = "#1c1c1e"
            url_focus_border = "#0a84ff"
            url_focus_ring = "rgba(10, 132, 255, 0.34)"
            url_text = "#f5f5f7"
            url_placeholder = "rgba(245, 245, 247, 0.50)"
            btn_hover = "rgba(255, 255, 255, 0.12)"
            btn_active = "rgba(255, 255, 255, 0.18)"
            sep_bg = "rgba(255, 255, 255, 0.14)"
            tab_lbl = "#a1a1a6"
            tab_lbl_active = "#f5f5f7"
        else:
            ctx.remove_class("toolbar-is-dark")
            tr, tg, tb = shift_rgb(rgb, -10)
            ar, ag, ab = shift_rgb(rgb, 14)
            border = "rgba(0, 0, 0, 0.09)"
            sheen = "rgba(255, 255, 255, 0.72)"
            tab_active_border = "rgba(0, 0, 0, 0.08)"
            pill_bg = "rgba(255, 255, 255, 0.72)"
            pill_border = "rgba(0, 0, 0, 0.08)"
            url_bg = "rgba(0, 0, 0, 0.055)"
            url_bg_hover = "rgba(0, 0, 0, 0.085)"
            url_border = "rgba(0, 0, 0, 0.09)"
            url_focus_bg = "#ffffff"
            url_focus_border = "#007aff"
            url_focus_ring = "rgba(0, 122, 255, 0.28)"
            url_text = "#1d1d1f"
            url_placeholder = "rgba(29, 29, 31, 0.46)"
            btn_hover = "rgba(0, 0, 0, 0.075)"
            btn_active = "rgba(0, 0, 0, 0.13)"
            sep_bg = "rgba(0, 0, 0, 0.10)"
            tab_lbl = "#515154"
            tab_lbl_active = "#1d1d1f"

        css = f"""
        @define-color placeholder_text_color {url_placeholder};
        .safari-toolbar {{
            background-color: rgb({r}, {g}, {b});
            border-bottom: 1px solid {border};
            box-shadow: inset 0 1px 0 {sheen};
        }}
        .safari-window .toolbar-glass-pill {{
            background-color: {pill_bg};
            border: 1px solid {pill_border};
            box-shadow: inset 0 1px 0 {sheen};
        }}
        .safari-window .toolbar-sep,
        .safari-window .pill-sep {{
            background-color: {sep_bg};
        }}
        .safari-window button.safari-icon-btn:hover,
        .safari-window button.win-ctrl-btn:hover,
        .safari-window button.url-inner-btn:hover {{
            background-color: {btn_hover};
        }}
        .safari-window button.safari-icon-btn:active,
        .safari-window button.win-ctrl-btn:active {{
            background-color: {btn_active};
        }}
        .safari-window button.win-ctrl-close:hover {{
            background-color: #e81123;
        }}
        .safari-window button.win-ctrl-close:active {{
            background-color: #c50f1f;
        }}
        .safari-window .url-bar-shell {{
            background-color: {url_bg};
            border: 1px solid {url_border};
            box-shadow: inset 0 1px 0 {sheen};
        }}
        .safari-window .url-bar-shell:hover {{
            background-color: {url_bg_hover};
        }}
        .safari-window .url-bar-shell.focused {{
            background-color: {url_focus_bg};
            border: 1.5px solid {url_focus_border};
            box-shadow: 0 0 0 3px {url_focus_ring};
        }}
        .safari-window entry.safari-url-entry {{
            color: {url_text};
            caret-color: {url_focus_border};
        }}
        .safari-window .url-placeholder-lbl {{
            color: {url_placeholder};
        }}
        .safari-tabbar {{
            background-color: rgb({tr}, {tg}, {tb});
            border-bottom: 1px solid {border};
        }}
        .safari-tab.active {{
            background-color: rgb({ar}, {ag}, {ab});
            border-color: {tab_active_border};
        }}
        .safari-window .safari-tab label {{
            color: {tab_lbl};
        }}
        .safari-window .safari-tab.active label {{
            color: {tab_lbl_active};
        }}
        """.encode("utf-8")
        try:
            self.adaptive_css_provider.load_from_data(css)
        except Exception:
            pass
        self._refresh_all_icons()

    def _sample_tab_theme_color(self, tab):
        if not tab or tab not in self.tabs:
            return
        if not self.storage.settings.get("adaptive_toolbar_color", True):
            tab.theme_rgb = None
            if tab is self.active_tab:
                self._apply_adaptive_toolbar_rgb(None)
            return

        def _on_eval_done(webview, res):
            try:
                js_val = webview.evaluate_javascript_finish(res)
                color_str = js_val.to_string() if js_val else ""
            except Exception:
                color_str = ""
            rgb = parse_css_color(color_str)
            tab.theme_rgb = rgb
            if tab is self.active_tab:
                self._apply_adaptive_toolbar_rgb(rgb)

        try:
            tab.webview.evaluate_javascript(THEME_COLOR_JS, -1, None, None, None, _on_eval_done)
        except Exception:
            pass

    def _refresh_all_icons(self):
        color = self._icon_color()
        for img, name, size in self._themed_icons:
            img.set_from_pixbuf(get_icon_pixbuf(name, color=color, size=size))
        if hasattr(self, "reload_img") and self.active_tab:
            icon_name = "stop" if self.active_tab.loading else "reload"
            self.reload_img.set_from_pixbuf(get_icon_pixbuf(icon_name, color=color, size=15))
        if hasattr(self, "win_min_img"):
            wc = self._win_ctrl_color()
            self.win_min_img.set_from_pixbuf(get_icon_pixbuf("win_min", color=wc, size=14))
            max_icon = "win_restore" if self.is_maximized() else "win_max"
            self.win_max_img.set_from_pixbuf(get_icon_pixbuf(max_icon, color=wc, size=14))
            close_c = "#ffffff" if self._close_hovered else wc
            self.win_close_img.set_from_pixbuf(get_icon_pixbuf("win_close", color=close_c, size=14))
        for tab in self.tabs:
            if tab.close_img:
                tab.close_img.set_from_pixbuf(get_icon_pixbuf("close_sm", color=color, size=11))
            if not tab.has_real_favicon and tab.favicon_img:
                tab.favicon_img.set_from_pixbuf(get_icon_pixbuf("globe", color=color, size=13))

    def _register_icon(self, name, size=17):
        img = make_icon_image(name, color=self._icon_color(), size=size)
        self._themed_icons.append((img, name, size))
        return img

    def _on_window_state_event(self, widget, event):
        if hasattr(self, "win_max_img"):
            is_max = bool(event.new_window_state & Gdk.WindowState.MAXIMIZED)
            max_icon = "win_restore" if is_max else "win_max"
            self.win_max_img.set_from_pixbuf(
                get_icon_pixbuf(max_icon, color=self._win_ctrl_color(), size=14)
            )
            self.win_max_btn.set_tooltip_text("Restore" if is_max else "Maximize")
        return False

    def _on_window_edge_press(self, widget, event):
        if event.button != 1 or self.is_maximized():
            return False
        alloc = self.get_allocation()
        x, y, w, h = event.x, event.y, alloc.width, alloc.height
        m = 7
        edge = None
        if x < m and y < m:
            edge = Gdk.WindowEdge.NORTH_WEST
        elif x > w - m and y < m:
            edge = Gdk.WindowEdge.NORTH_EAST
        elif x < m and y > h - m:
            edge = Gdk.WindowEdge.SOUTH_WEST
        elif x > w - m and y > h - m:
            edge = Gdk.WindowEdge.SOUTH_EAST
        elif x < m:
            edge = Gdk.WindowEdge.WEST
        elif x > w - m:
            edge = Gdk.WindowEdge.EAST
        elif y > h - m:
            edge = Gdk.WindowEdge.SOUTH
        if edge is not None:
            self.begin_resize_drag(edge, event.button, int(event.x_root), int(event.y_root), event.time)
            return True
        return False

    # ------------------------------------------------------------------
    # WebKit2 Context, Settings, safari:// Scheme & JS Bridge
    # ------------------------------------------------------------------
    def _create_user_content_manager(self):
        ucm = WebKit2.UserContentManager()
        ucm.register_script_message_handler("safari")
        ucm.connect("script-message-received::safari", self._on_js_message)
        return ucm

    def _create_web_context(self):
        if self.is_private:
            mgr = WebKit2.WebsiteDataManager.new_ephemeral()
        else:
            mgr = WebKit2.WebsiteDataManager(
                base_data_directory=str(DATA_DIR),
                base_cache_directory=str(CACHE_DIR),
            )
            try:
                mgr.set_itp_enabled(self.storage.settings.get("itp_enabled", True))
            except Exception:
                pass
            try:
                policy = (
                    WebKit2.CookieAcceptPolicy.NEVER
                    if self.storage.settings.get("block_all_cookies", False)
                    else WebKit2.CookieAcceptPolicy.NO_THIRD_PARTY
                )
                mgr.get_cookie_manager().set_accept_policy(policy)
            except Exception:
                pass

        context = WebKit2.WebContext.new_with_website_data_manager(mgr)
        context.set_favicon_database_directory(str(CACHE_DIR / "favicons"))
        context.register_uri_scheme("safari", self._handle_safari_scheme)
        context.connect("download-started", self._on_download_started)
        return context

    def _create_web_settings(self):
        s = WebKit2.Settings()
        cfg = self.storage.settings
        s.set_enable_javascript(bool(cfg.get("enable_javascript", True)))
        s.set_enable_webgl(True)
        s.set_enable_smooth_scrolling(True)
        s.set_enable_developer_extras(bool(cfg.get("show_developer_features", True)))
        s.set_enable_media_stream(True)
        s.set_enable_mediasource(True)
        s.set_enable_encrypted_media(True)
        s.set_enable_back_forward_navigation_gestures(True)
        s.set_enable_html5_database(True)
        s.set_enable_html5_local_storage(True)
        min_font = int(cfg.get("min_font_size", 0) or 0)
        if min_font > 0:
            s.set_minimum_font_size(min_font)
        hw = bool(cfg.get("hardware_acceleration", True))
        s.set_hardware_acceleration_policy(
            WebKit2.HardwareAccelerationPolicy.ALWAYS
            if hw
            else WebKit2.HardwareAccelerationPolicy.NEVER
        )
        s.set_user_agent(SAFARI_UA)
        return s

    def _render_error_html(self, failing_uri, error_message="", error_kind=None):
        theme = self._effective_theme()
        if hasattr(internal_pages, "render_error_page"):
            try:
                return internal_pages.render_error_page(
                    failing_uri,
                    error_message=error_message,
                    resolved_theme=theme,
                    error_kind=error_kind,
                )
            except TypeError:
                return internal_pages.render_error_page(failing_uri, error_message, theme)
        return f"<html><body style='font-family:-apple-system,sans-serif;text-align:center;padding:80px'><h2>Safari Can't Open the Page</h2><p>{failing_uri}</p><p>{error_message}</p></body></html>"

    def _handle_safari_scheme(self, request):
        uri = request.get_uri()
        parsed = urllib.parse.urlparse(uri)
        route = (parsed.netloc or "start").lower()
        theme = self._effective_theme()

        try:
            if route in ("settings", "setting"):
                html_str = render_settings_page(self.storage, resolved_theme=theme)
            elif route == "history":
                html_str = internal_pages.render_history_page(self.storage, resolved_theme=theme)
            elif route == "bookmarks":
                html_str = internal_pages.render_bookmarks_page(self.storage, resolved_theme=theme)
            elif route == "downloads":
                try:
                    html_str = internal_pages.render_downloads_page(self.downloads, storage=self.storage, resolved_theme=theme)
                except TypeError:
                    html_str = internal_pages.render_downloads_page(self.downloads)
            elif route == "about":
                html_str = internal_pages.render_about_page(self.storage, resolved_theme=theme)
            elif route == "offline":
                html_str = self._render_error_html("https://www.apple.com", "The Internet connection appears to be offline.", error_kind="offline")
            elif route == "error":
                html_str = self._render_error_html("https://example.invalid", "Safari can't find the server.", error_kind="dns")
            else:
                html_str = render_start_page(self.storage, is_private=self.is_private, resolved_theme=theme)
        except Exception as exc:
            html_str = f"<html><body style='font-family:sans-serif;padding:40px'><h2>Safari Internal Page Error</h2><pre>{exc}</pre></body></html>"

        data = html_str.encode("utf-8")
        stream = Gio.MemoryInputStream.new_from_bytes(GLib.Bytes.new(data))
        request.finish(stream, len(data), "text/html")

    def _on_js_message(self, _ucm, js_result):
        try:
            raw = js_result.get_js_value().to_string()
            msg = json.loads(raw)
        except Exception:
            return
        if not isinstance(msg, dict):
            return

        mtype = msg.get("type", "")
        if mtype == "set_setting":
            key = msg.get("key")
            value = msg.get("value")
            if key:
                self.storage.set_setting(key, value)
                self._apply_live_setting(key, value)
        elif mtype in ("reset_settings", "reset_defaults"):
            if hasattr(self.storage, "reset_defaults"):
                self.storage.reset_defaults()
            elif hasattr(self.storage, "reset_settings"):
                self.storage.reset_settings()
            self._apply_all_live_settings()
            self._reload_internal_tabs()
        elif mtype == "clear_history":
            self.storage.clear_history()
            if self.sidebar_revealer.get_reveal_child():
                self._refresh_sidebar()
            self._reload_internal_tabs(only_routes=("history", "start"))
        elif mtype == "remove_history":
            if hasattr(self.storage, "remove_history"):
                self.storage.remove_history(msg.get("url", ""), msg.get("ts"))
            if self.sidebar_revealer.get_reveal_child():
                self._refresh_sidebar()
        elif mtype == "clear_website_data":
            try:
                self.web_context.get_website_data_manager().clear(
                    WebKit2.WebsiteDataTypes.ALL, 0, None, None, None
                )
            except Exception:
                pass
        elif mtype == "add_password":
            if hasattr(self.storage, "add_password"):
                self.storage.add_password(
                    msg.get("site", ""), msg.get("username", ""), msg.get("password", "")
                )
        elif mtype == "remove_password":
            if hasattr(self.storage, "remove_password"):
                self.storage.remove_password(msg.get("site", ""), msg.get("username", ""))
        elif mtype == "add_profile":
            if hasattr(self.storage, "add_profile"):
                try:
                    self.storage.add_profile(msg.get("name", ""), msg.get("color", "#007aff"))
                except TypeError:
                    self.storage.add_profile(msg.get("name", ""))
        elif mtype == "switch_profile":
            if hasattr(self.storage, "switch_profile"):
                self.storage.switch_profile(msg.get("name", "Personal"))
        elif mtype == "remove_profile":
            if hasattr(self.storage, "remove_profile"):
                self.storage.remove_profile(msg.get("name", ""))
        elif mtype == "add_favorite":
            self.storage.add_favorite(msg.get("title", ""), msg.get("url", ""))
            self._refresh_favorites_bar()
            if self.sidebar_revealer.get_reveal_child():
                self._refresh_sidebar()
            self._reload_internal_tabs(only_routes=("start",))
        elif mtype == "remove_favorite":
            self.storage.remove_favorite(msg.get("url", ""))
            self._refresh_favorites_bar()
            if self.sidebar_revealer.get_reveal_child():
                self._refresh_sidebar()
            self._reload_internal_tabs(only_routes=("start",))
        elif mtype == "add_reading_list":
            self.storage.add_reading_list(msg.get("title", ""), msg.get("url", ""))
            if self.sidebar_revealer.get_reveal_child():
                self._refresh_sidebar()
            self._reload_internal_tabs(only_routes=("start",))
        elif mtype == "remove_reading_list":
            self.storage.remove_reading_list(msg.get("url", ""))
            if self.sidebar_revealer.get_reveal_child():
                self._refresh_sidebar()
            self._reload_internal_tabs(only_routes=("start",))
        elif mtype == "open_url":
            url = msg.get("url", "")
            if url:
                if msg.get("new_tab"):
                    self.new_tab(url)
                else:
                    self.load_in_active_tab(url)
        elif mtype == "retry_page":
            self._on_reload_or_stop()
        elif mtype == "go_back":
            self._nav_back()
        elif mtype == "reader_theme":
            color_str = msg.get("color", "")
            if color_str:
                rgb = parse_css_color(color_str)
                if rgb is not None:
                    self._apply_adaptive_toolbar_rgb(rgb)
            elif self.active_tab:
                self._sample_tab_theme_color(self.active_tab)
        elif mtype == "open_download":
            path = msg.get("path", "")
            if path and Path(path).exists():
                try:
                    subprocess.Popen(["xdg-open", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                except Exception:
                    pass
        elif mtype == "clear_downloads":
            self.downloads.clear()
            self._reload_internal_tabs(only_routes=("downloads",))

    def _apply_live_setting(self, key, value):
        if key == "appearance":
            self._apply_theme_classes()
            theme = self._effective_theme()
            for tab in self.tabs:
                if tab.uri.startswith("safari://"):
                    if tab is self.active_tab and urllib.parse.urlparse(tab.uri).netloc.lower() in ("settings", "setting"):
                        js = f"document.documentElement.setAttribute('data-theme','{theme}');document.body.classList.toggle('dark',{str(theme=='dark').lower()});"
                        tab.webview.evaluate_javascript(js, -1, None, None, None, None)
                        GLib.timeout_add(120, lambda t=tab: (self._sample_tab_theme_color(t), False)[1])
                    else:
                        tab.webview.reload()
        elif key == "tab_layout":
            self._apply_tab_layout()
        elif key == "show_favorites_bar":
            self.favbar_revealer.set_reveal_child(bool(value))
        elif key == "show_full_url":
            self._sync_toolbar_with_active_tab()
        elif key == "adaptive_toolbar_color":
            if value:
                if self.active_tab:
                    self._sample_tab_theme_color(self.active_tab)
            else:
                self._apply_adaptive_toolbar_rgb(None)
        elif key == "enable_javascript":
            self.web_settings.set_enable_javascript(bool(value))
        elif key == "show_developer_features":
            self.web_settings.set_enable_developer_extras(bool(value))
        elif key == "min_font_size":
            self.web_settings.set_minimum_font_size(int(value or 0))
        elif key == "default_zoom":
            zoom = max(0.5, min(3.0, float(value or 100) / 100.0))
            for tab in self.tabs:
                if not tab.uri.startswith("safari://"):
                    tab.webview.set_zoom_level(zoom)
        elif key == "hardware_acceleration":
            self.web_settings.set_hardware_acceleration_policy(
                WebKit2.HardwareAccelerationPolicy.ALWAYS
                if value
                else WebKit2.HardwareAccelerationPolicy.NEVER
            )
        elif key == "itp_enabled":
            try:
                self.web_context.get_website_data_manager().set_itp_enabled(bool(value))
            except Exception:
                pass
        elif key == "block_all_cookies":
            try:
                policy = (
                    WebKit2.CookieAcceptPolicy.NEVER
                    if value
                    else WebKit2.CookieAcceptPolicy.NO_THIRD_PARTY
                )
                self.web_context.get_website_data_manager().get_cookie_manager().set_accept_policy(policy)
            except Exception:
                pass
        elif key.startswith("sp_") or key == "wallpaper":
            for tab in self.tabs:
                if tab.uri == "safari://start" and tab is not self.active_tab:
                    tab.webview.reload()

    def _apply_all_live_settings(self):
        for k in (
            "appearance",
            "tab_layout",
            "show_favorites_bar",
            "show_full_url",
            "adaptive_toolbar_color",
            "enable_javascript",
            "show_developer_features",
            "min_font_size",
            "default_zoom",
            "hardware_acceleration",
            "itp_enabled",
            "block_all_cookies",
        ):
            if k in self.storage.settings:
                self._apply_live_setting(k, self.storage.settings[k])

    def _reload_internal_tabs(self, only_routes=None):
        for tab in self.tabs:
            if tab.uri.startswith("safari://"):
                route = urllib.parse.urlparse(tab.uri).netloc.lower()
                if only_routes is None or route in only_routes:
                    tab.webview.reload()

    def _default_new_window_url(self):
        mode = self.storage.settings.get("new_window_opens_with", "Start Page")
        if mode == "Homepage":
            return self.storage.settings.get("homepage", "https://www.apple.com")
        if mode == "Empty Page":
            return "about:blank"
        return "safari://start"

    def _default_new_tab_url(self):
        mode = self.storage.settings.get("new_tab_opens_with", "Start Page")
        if mode == "Homepage":
            return self.storage.settings.get("homepage", "https://www.apple.com")
        if mode == "Empty Page":
            return "about:blank"
        if mode == "Same Page" and self.active_tab and self.active_tab.uri:
            return self.active_tab.uri
        return "safari://start"

    # ------------------------------------------------------------------
    # Toolbar (Tahoe 27 Grouped Liquid Glass Pills + Far-Right Chrome Controls)
    # ------------------------------------------------------------------
    def _build_toolbar(self):
        ev = Gtk.EventBox()
        ev.connect("button-press-event", self._on_toolbar_drag)

        bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        bar.get_style_context().add_class("safari-toolbar")
        ev.add(bar)

        # Left Liquid Glass Pill 1: Sidebar toggle (NO macOS traffic lights on the left!)
        pill_sidebar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        pill_sidebar.get_style_context().add_class("toolbar-glass-pill")
        pill_sidebar.set_valign(Gtk.Align.CENTER)
        self.sidebar_btn = self._sf_btn("sidebar", "Show Sidebar (Ctrl+Shift+B)", self._toggle_sidebar)
        pill_sidebar.pack_start(self.sidebar_btn, False, False, 0)
        bar.pack_start(pill_sidebar, False, False, 0)

        # Left Liquid Glass Pill 2: Grouped Back | Forward
        pill_nav = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        pill_nav.get_style_context().add_class("toolbar-glass-pill")
        pill_nav.set_valign(Gtk.Align.CENTER)
        self.back_btn = self._sf_btn("back", "Back (Alt+Left)", lambda *_: self._nav_back())
        nav_sep = Gtk.Box()
        nav_sep.get_style_context().add_class("pill-sep")
        self.fwd_btn = self._sf_btn("forward", "Forward (Alt+Right)", lambda *_: self._nav_forward())
        pill_nav.pack_start(self.back_btn, False, False, 0)
        pill_nav.pack_start(nav_sep, False, False, 0)
        pill_nav.pack_start(self.fwd_btn, False, False, 0)
        bar.pack_start(pill_nav, False, False, 0)

        if self.is_private:
            badge = Gtk.Label(label="Private")
            badge.get_style_context().add_class("private-badge")
            badge.set_valign(Gtk.Align.CENTER)
            bar.pack_start(badge, False, False, 2)

        # Left flex spacer
        self.left_spacer = Gtk.Box()
        bar.pack_start(self.left_spacer, True, True, 0)

        # Center cluster: Floating Tahoe 27 Liquid Glass Capsule Smart Search Field
        url_wrapper = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        url_wrapper.set_size_request(530, -1)
        url_wrapper.set_valign(Gtk.Align.CENTER)

        self.url_shell = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=2)
        self.url_shell.get_style_context().add_class("url-bar-shell")

        self.page_menu_btn = self._sf_inner_btn("page_menu", "Page Menu & Reader Tools", self._show_page_menu_popover, size=15)
        self.shield_btn = self._sf_inner_btn("shield", "Privacy Report", self._show_privacy_popover, size=14)
        self.url_shell.pack_start(self.page_menu_btn, False, False, 0)
        self.url_shell.pack_start(self.shield_btn, False, False, 0)

        self.lock_img = self._register_icon("lock", size=12)
        self.lock_img.set_margin_start(3)
        self.url_shell.pack_start(self.lock_img, False, False, 0)

        url_entry_overlay = Gtk.Overlay()
        self.url_entry = Gtk.Entry()
        self.url_entry.set_placeholder_text("")
        self.url_entry.get_style_context().add_class("safari-url-entry")
        self.url_entry.set_alignment(0.5)
        self.url_entry.connect("activate", self._on_url_activate)
        self.url_entry.connect("focus-in-event", self._on_url_focus_in)
        self.url_entry.connect("focus-out-event", self._on_url_focus_out)
        self.url_entry.connect("changed", self._on_url_changed)
        url_entry_overlay.add(self.url_entry)

        self.url_placeholder_lbl = Gtk.Label(label="Search or enter website name")
        self.url_placeholder_lbl.get_style_context().add_class("url-placeholder-lbl")
        self.url_placeholder_lbl.set_halign(Gtk.Align.CENTER)
        self.url_placeholder_lbl.set_valign(Gtk.Align.CENTER)
        url_entry_overlay.add_overlay(self.url_placeholder_lbl)
        url_entry_overlay.set_overlay_pass_through(self.url_placeholder_lbl, True)

        self.url_shell.pack_start(url_entry_overlay, True, True, 0)

        self.reload_img = self._register_icon("reload", size=15)
        self.reload_btn = Gtk.Button()
        self.reload_btn.set_image(self.reload_img)
        self.reload_btn.set_tooltip_text("Reload This Page (Ctrl+R)")
        self.reload_btn.set_can_focus(False)
        self.reload_btn.get_style_context().add_class("url-inner-btn")
        self.reload_btn.connect("clicked", self._on_reload_or_stop)
        self.url_shell.pack_end(self.reload_btn, False, False, 0)

        url_wrapper.pack_start(self.url_shell, False, False, 0)

        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.get_style_context().add_class("safari-progress")
        self.progress_bar.set_fraction(0.0)
        url_wrapper.pack_start(self.progress_bar, False, False, 0)

        bar.pack_start(url_wrapper, False, False, 0)

        # Compact inline tab strip (used only when tab_layout == "compact")
        self.compact_tabs_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=3)
        self.compact_tabs_box.get_style_context().add_class("compact-tabs-box")
        self.compact_tabs_box.set_valign(Gtk.Align.CENTER)
        bar.pack_start(self.compact_tabs_box, False, False, 2)

        # Autocomplete suggestions popover
        self.suggest_popover = Gtk.Popover.new(self.url_shell)
        self.suggest_popover.set_modal(False)
        self.suggest_popover.get_style_context().add_class("safari-popover")
        self.suggest_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        self.suggest_popover.add(self.suggest_box)

        # Right flex spacer
        self.right_spacer = Gtk.Box()
        bar.pack_start(self.right_spacer, True, True, 0)

        # Right Liquid Glass Pill 3: Grouped Safari Action Buttons
        pill_actions = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=1)
        pill_actions.get_style_context().add_class("toolbar-glass-pill")
        pill_actions.set_valign(Gtk.Align.CENTER)

        self.downloads_btn = self._sf_btn("downloads", "Show Downloads (Ctrl+J)", self._show_downloads_popover, size=16)
        self.share_btn = self._sf_btn("share", "Share", self._show_share_popover, size=16)
        self.new_tab_btn = self._sf_btn("plus", "New Tab (Ctrl+T)", lambda *_: self.new_tab(self._default_new_tab_url()), size=16)
        self.overview_btn = self._sf_btn("tabs", "Show Tab Overview", self._toggle_overview, size=16)
        self.settings_btn = self._sf_btn("more", "Safari Menu & Developer Tools", self._show_safari_menu_popover, size=16)

        for b in [self.downloads_btn, self.share_btn, self.new_tab_btn, self.overview_btn, self.settings_btn]:
            pill_actions.pack_start(b, False, False, 0)
        bar.pack_start(pill_actions, False, False, 0)

        # Subtle vertical glass separator before far-right Chrome window controls
        sep_r = Gtk.Box()
        sep_r.get_style_context().add_class("toolbar-sep")
        bar.pack_start(sep_r, False, False, 0)

        # Far-Right Chrome-Style Window Controls (Minimize, Maximize/Restore, Close)
        win_ctrl_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        win_ctrl_box.get_style_context().add_class("win-controls")
        win_ctrl_box.set_valign(Gtk.Align.CENTER)

        self.win_min_img = make_icon_image("win_min", color=self._win_ctrl_color(), size=14)
        self.win_min_btn = Gtk.Button()
        self.win_min_btn.set_image(self.win_min_img)
        self.win_min_btn.set_tooltip_text("Minimize")
        self.win_min_btn.set_can_focus(False)
        self.win_min_btn.get_style_context().add_class("win-ctrl-btn")
        self.win_min_btn.connect("clicked", lambda *_: self.iconify())

        self.win_max_img = make_icon_image("win_max", color=self._win_ctrl_color(), size=14)
        self.win_max_btn = Gtk.Button()
        self.win_max_btn.set_image(self.win_max_img)
        self.win_max_btn.set_tooltip_text("Maximize")
        self.win_max_btn.set_can_focus(False)
        self.win_max_btn.get_style_context().add_class("win-ctrl-btn")
        self.win_max_btn.connect("clicked", self._toggle_maximize)

        self.win_close_img = make_icon_image("win_close", color=self._win_ctrl_color(), size=14)
        self.win_close_btn = Gtk.Button()
        self.win_close_btn.set_image(self.win_close_img)
        self.win_close_btn.set_tooltip_text("Close")
        self.win_close_btn.set_can_focus(False)
        self.win_close_btn.get_style_context().add_class("win-ctrl-btn")
        self.win_close_btn.get_style_context().add_class("win-ctrl-close")
        self.win_close_btn.add_events(Gdk.EventMask.ENTER_NOTIFY_MASK | Gdk.EventMask.LEAVE_NOTIFY_MASK)
        self.win_close_btn.connect("enter-notify-event", self._on_close_btn_enter)
        self.win_close_btn.connect("leave-notify-event", self._on_close_btn_leave)
        self.win_close_btn.connect("clicked", lambda *_: self.close())

        win_ctrl_box.pack_start(self.win_min_btn, False, False, 0)
        win_ctrl_box.pack_start(self.win_max_btn, False, False, 0)
        win_ctrl_box.pack_start(self.win_close_btn, False, False, 0)

        bar.pack_start(win_ctrl_box, False, False, 0)
        return ev

    def _on_close_btn_enter(self, *_):
        self._close_hovered = True
        self.win_close_img.set_from_pixbuf(get_icon_pixbuf("win_close", color="#ffffff", size=14))
        return False

    def _on_close_btn_leave(self, *_):
        self._close_hovered = False
        self.win_close_img.set_from_pixbuf(get_icon_pixbuf("win_close", color=self._win_ctrl_color(), size=14))
        return False

    def _sf_btn(self, icon_name, tooltip, callback, size=17):
        btn = Gtk.Button()
        btn.set_image(self._register_icon(icon_name, size=size))
        btn.set_tooltip_text(tooltip)
        btn.set_can_focus(False)
        btn.get_style_context().add_class("safari-icon-btn")
        btn.connect("clicked", callback)
        return btn

    def _sf_inner_btn(self, icon_name, tooltip, callback, size=15):
        btn = Gtk.Button()
        btn.set_image(self._register_icon(icon_name, size=size))
        btn.set_tooltip_text(tooltip)
        btn.set_can_focus(False)
        btn.get_style_context().add_class("url-inner-btn")
        btn.connect("clicked", callback)
        return btn

    def _on_toolbar_drag(self, widget, event):
        if event.button == 1:
            if event.type == Gdk.EventType._2BUTTON_PRESS:
                self._toggle_maximize()
            elif event.type == Gdk.EventType.BUTTON_PRESS:
                self.begin_move_drag(event.button, int(event.x_root), int(event.y_root), event.time)
        return False

    def _toggle_maximize(self, *_):
        if self.is_maximized():
            self.unmaximize()
        else:
            self.maximize()

    def open_settings_tab(self):
        for tab in self.tabs:
            if tab.uri.lower() in ("safari://settings", "safari://setting"):
                self.switch_to_tab(tab)
                return
        self.new_tab("safari://settings")

    # ------------------------------------------------------------------
    # Favorites Bar (Optional, Ctrl+Shift+F)
    # ------------------------------------------------------------------
    def _refresh_favorites_bar(self):
        for child in self.favbar_box.get_children():
            self.favbar_box.remove(child)
        for fav in self.storage.favorites[:12]:
            b = Gtk.Button(label=fav.get("title", "")[:18])
            b.set_can_focus(False)
            b.get_style_context().add_class("favbar-item-btn")
            b.set_tooltip_text(fav.get("url", ""))
            b.connect("clicked", lambda *_, u=fav.get("url", ""): self.load_in_active_tab(u))
            self.favbar_box.pack_start(b, False, False, 0)
        self.favbar_box.show_all()

    def _toggle_favorites_bar(self):
        show = not self.favbar_revealer.get_reveal_child()
        self.storage.set_setting("show_favorites_bar", show)
        self.favbar_revealer.set_reveal_child(show)

    # ------------------------------------------------------------------
    # Sidebar (Animated 240ms Slide via Gtk.Revealer)
    # ------------------------------------------------------------------
    def _build_sidebar(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        box.set_size_request(264, -1)
        box.get_style_context().add_class("safari-sidebar")

        seg_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=3)
        self.seg_buttons = {}
        for key, label in [("bookmarks", "Bookmarks"), ("reading", "Reading"), ("history", "History"), ("tabs", "Tabs")]:
            b = Gtk.Button(label=label)
            b.set_can_focus(False)
            b.get_style_context().add_class("sidebar-seg-btn")
            if key == self.sidebar_section:
                b.get_style_context().add_class("active")
            b.connect("clicked", self._on_sidebar_section, key)
            seg_box.pack_start(b, True, True, 0)
            self.seg_buttons[key] = b
        box.pack_start(seg_box, False, False, 0)

        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.sidebar_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        scroller.add(self.sidebar_list)
        box.pack_start(scroller, True, True, 0)
        return box

    def _toggle_sidebar(self, *_):
        if self.sidebar_revealer.get_reveal_child():
            self.sidebar_revealer.set_reveal_child(False)
        else:
            self._refresh_sidebar()
            self.sidebar_revealer.set_reveal_child(True)

    def _on_sidebar_section(self, btn, key):
        self.sidebar_section = key
        for k, b in self.seg_buttons.items():
            ctx = b.get_style_context()
            if k == key:
                ctx.add_class("active")
            else:
                ctx.remove_class("active")
        self._refresh_sidebar()

    def _refresh_sidebar(self):
        for child in self.sidebar_list.get_children():
            self.sidebar_list.remove(child)

        if self.sidebar_section == "bookmarks":
            self.sidebar_list.pack_start(self._sidebar_action_btn("+ Bookmark Current Page", self._bookmark_current), False, False, 2)
            self.sidebar_list.pack_start(self._sidebar_action_btn("Manage Bookmarks…", lambda *_: self.load_in_active_tab("safari://bookmarks")), False, False, 2)
            for fav in self.storage.favorites:
                self._add_sidebar_row(
                    fav["title"],
                    fav["url"],
                    on_open=lambda u=fav["url"]: self.load_in_active_tab(u),
                    on_delete=lambda u=fav["url"]: (self.storage.remove_favorite(u), self._refresh_favorites_bar(), self._refresh_sidebar()),
                )
        elif self.sidebar_section == "reading":
            self.sidebar_list.pack_start(self._sidebar_action_btn("+ Add to Reading List", self._add_current_reading_list), False, False, 2)
            for item in self.storage.reading_list:
                self._add_sidebar_row(
                    item["title"],
                    item["url"],
                    on_open=lambda u=item["url"]: self.load_in_active_tab(u),
                    on_delete=lambda u=item["url"]: (self.storage.remove_reading_list(u), self._refresh_sidebar()),
                )
        elif self.sidebar_section == "history":
            self.sidebar_list.pack_start(self._sidebar_action_btn("Show Full History…", lambda *_: self.load_in_active_tab("safari://history")), False, False, 2)
            self.sidebar_list.pack_start(self._sidebar_action_btn("Clear History", lambda *_: (self.storage.clear_history(), self._refresh_sidebar())), False, False, 2)
            for item in self.storage.history[:60]:
                self._add_sidebar_row(
                    item.get("title", item["url"]),
                    item["url"],
                    on_open=lambda u=item["url"]: self.load_in_active_tab(u),
                )
        elif self.sidebar_section == "tabs":
            for tab in self.tabs:
                self._add_sidebar_row(
                    tab.title or "Start Page",
                    tab.uri,
                    on_open=lambda t=tab: self.switch_to_tab(t),
                    on_delete=lambda t=tab: self.close_tab(t),
                )

        self.sidebar_list.show_all()

    def _sidebar_action_btn(self, label, cb):
        b = Gtk.Button(label=label)
        b.set_can_focus(False)
        b.get_style_context().add_class("sidebar-item-btn")
        b.connect("clicked", cb)
        return b

    def _add_sidebar_row(self, title, subtitle, on_open, on_delete=None):
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        btn = Gtk.Button()
        btn.set_can_focus(False)
        btn.get_style_context().add_class("sidebar-item-btn")
        lbl = Gtk.Label(label=title[:32])
        lbl.set_xalign(0.0)
        lbl.set_ellipsize(Pango.EllipsizeMode.END)
        btn.add(lbl)
        btn.set_tooltip_text(subtitle)
        btn.connect("clicked", lambda *_: on_open())
        row.pack_start(btn, True, True, 0)
        if on_delete:
            db = Gtk.Button()
            db.set_image(make_icon_image("close_sm", color=self._icon_color(), size=11))
            db.set_can_focus(False)
            db.get_style_context().add_class("tab-close-btn")
            db.connect("clicked", lambda *_: on_delete())
            row.pack_end(db, False, False, 0)
        self.sidebar_list.pack_start(row, False, False, 0)

    # ------------------------------------------------------------------
    # Find Bar (Animated 180ms Slide via Gtk.Revealer)
    # ------------------------------------------------------------------
    def _build_find_bar(self):
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        box.get_style_context().add_class("safari-find-bar")

        self.find_entry = Gtk.Entry()
        self.find_entry.set_placeholder_text("Find on page…")
        self.find_entry.set_width_chars(22)
        self.find_entry.connect("changed", self._on_find_changed)
        self.find_entry.connect("activate", lambda *_: self._find_next())
        box.pack_start(self.find_entry, False, False, 0)

        self.find_count_lbl = Gtk.Label(label="")
        box.pack_start(self.find_count_lbl, False, False, 4)

        box.pack_start(self._sf_inner_btn("back", "Previous Match", lambda *_: self._find_prev(), size=13), False, False, 0)
        box.pack_start(self._sf_inner_btn("forward", "Next Match", lambda *_: self._find_next(), size=13), False, False, 0)
        done_btn = Gtk.Button(label="Done")
        done_btn.set_can_focus(False)
        done_btn.get_style_context().add_class("url-inner-btn")
        done_btn.connect("clicked", lambda *_: self._close_find_bar())
        box.pack_start(done_btn, False, False, 0)
        return box

    def _open_find_bar(self):
        self.find_revealer.set_reveal_child(True)
        self.find_entry.grab_focus()
        self.find_entry.select_region(0, -1)

    def _close_find_bar(self):
        self.find_revealer.set_reveal_child(False)
        if self.active_tab:
            self.active_tab.webview.get_find_controller().search_finish()
            self.active_tab.webview.grab_focus()

    def _on_find_changed(self, entry):
        if not self.active_tab:
            return
        text = entry.get_text()
        fc = self.active_tab.webview.get_find_controller()
        if not text:
            fc.search_finish()
            self.find_count_lbl.set_text("")
            return
        opts = WebKit2.FindOptions.CASE_INSENSITIVE | WebKit2.FindOptions.WRAP_AROUND
        fc.search(text, opts, 1000)
        fc.count_matches(text, opts, 1000)

    def _find_next(self):
        if self.active_tab:
            self.active_tab.webview.get_find_controller().search_next()

    def _find_prev(self):
        if self.active_tab:
            self.active_tab.webview.get_find_controller().search_previous()

    # ------------------------------------------------------------------
    # Custom macOS Tahoe Liquid Glass Right-Click Context Menu
    # ------------------------------------------------------------------
    def _on_webview_context_menu(self, webview, _context_menu, event, hit_test, tab):
        if self._ctx_popover is not None:
            try:
                self._ctx_popover.popdown()
            except Exception:
                pass

        pop = Gtk.Popover.new(webview)
        pop.get_style_context().add_class("safari-context-menu")
        pop.set_position(Gtk.PositionType.BOTTOM)
        pop.set_constrain_to(Gtk.PopoverConstraint.WINDOW)

        # Position popover cleanly at pointer coordinates
        try:
            rect = Gdk.Rectangle()
            rect.x = int(event.x)
            rect.y = int(event.y)
            rect.width = 1
            rect.height = 1
            pop.set_pointing_to(rect)
        except Exception:
            pass

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        box.set_size_request(235, -1)

        def add_item(label, cb, shortcut="", sensitive=True):
            btn = Gtk.Button()
            btn.set_can_focus(False)
            btn.set_sensitive(sensitive)
            btn.get_style_context().add_class("ctx-menu-item")
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
            lbl = Gtk.Label(label=label)
            lbl.set_xalign(0.0)
            row.pack_start(lbl, True, True, 0)
            if shortcut:
                sc = Gtk.Label(label=shortcut)
                sc.get_style_context().add_class("ctx-shortcut-lbl")
                row.pack_end(sc, False, False, 0)
            btn.add(row)
            btn.connect("clicked", lambda *_: (pop.popdown(), cb()))
            box.pack_start(btn, False, False, 0)

        def add_sep():
            sep = Gtk.Box()
            sep.get_style_context().add_class("ctx-menu-sep")
            box.pack_start(sep, False, False, 0)

        # Link-specific actions
        if hit_test.context_is_link():
            link_uri = hit_test.get_link_uri()
            if link_uri:
                add_item("Open Link in New Tab", lambda u=link_uri: self.new_tab(u))
                add_item("Open Link in New Private Window", lambda u=link_uri: self.app.open_window(is_private=True, initial_url=u))
                add_item("Copy Link", lambda u=link_uri: Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(u, -1))
                add_item("Add Link to Reading List", lambda u=link_uri: self.storage.add_reading_list(u, u))
                add_sep()

        # Image-specific actions
        if hit_test.context_is_image():
            img_uri = hit_test.get_image_uri()
            if img_uri:
                add_item("Open Image in New Tab", lambda u=img_uri: self.new_tab(u))
                add_item("Copy Image Address", lambda u=img_uri: Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(u, -1))
                add_sep()

        # Selection actions
        if hit_test.context_is_selection():
            add_item("Copy", lambda: webview.execute_editing_command(WebKit2.EDITING_COMMAND_COPY), "Ctrl+C")
            add_sep()

        # Navigation & Page actions
        add_item("Back", self._nav_back, "Alt+←", sensitive=webview.can_go_back())
        add_item("Forward", self._nav_forward, "Alt+→", sensitive=webview.can_go_forward())
        add_item("Reload Page", self._on_reload_or_stop, "Ctrl+R")
        add_sep()

        is_web = tab.uri.startswith(("http://", "https://"))
        if is_web:
            add_item("Show Reader View", self._toggle_reader_mode, "Ctrl+Shift+R")
            add_item("Hide Distracting Items", self._toggle_distraction_control)
            add_sep()

        add_item("Add Bookmark…", self._bookmark_current, "Ctrl+D")
        add_item("Add to Reading List", self._add_current_reading_list)
        add_sep()
        add_item("Inspect Element", self._open_inspector, "Ctrl+Shift+I")

        pop.add(box)
        pop.show_all()
        pop.popup()
        self._ctx_popover = pop
        return True

    # ------------------------------------------------------------------
    # Tabs & WebViews (Separate + Compact Tab Bar Layouts, Async Favicons)
    # ------------------------------------------------------------------
    def _make_webview(self, related_view=None):
        if related_view is not None:
            wv = WebKit2.WebView.new_with_related_view(related_view)
        else:
            wv = WebKit2.WebView(web_context=self.web_context, user_content_manager=self.ucm)
        wv.set_settings(self.web_settings)
        default_zoom = float(self.storage.settings.get("default_zoom", 100) or 100) / 100.0
        if abs(default_zoom - 1.0) > 0.01:
            wv.set_zoom_level(default_zoom)
        return wv

    def _tab_container(self):
        layout = self.storage.settings.get("tab_layout", "separate")
        return self.compact_tabs_box if layout == "compact" else self.tabbar_box

    def _apply_tab_layout(self):
        layout = self.storage.settings.get("tab_layout", "separate")
        target = self.compact_tabs_box if layout == "compact" else self.tabbar_box
        other = self.tabbar_box if layout == "compact" else self.compact_tabs_box

        for tab in self.tabs:
            parent = tab.tab_widget.get_parent()
            if parent is other:
                other.remove(tab.tab_widget)
                if layout == "compact":
                    tab.tab_label.set_max_width_chars(14)
                    target.pack_start(tab.tab_widget, False, False, 0)
                else:
                    tab.tab_label.set_max_width_chars(28)
                    target.pack_start(tab.tab_widget, True, True, 0)

        self._update_tabbar_visibility()

    def new_tab(self, url="safari://start", related_view=None, switch=True):
        wv = self._make_webview(related_view=related_view)
        tab = BrowserTab(self, wv)
        self.tabs.append(tab)

        tab_ev = Gtk.EventBox()
        tab_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        tab_box.get_style_context().add_class("safari-tab")

        close_img = make_icon_image("close_sm", color=self._icon_color(), size=11)
        close_btn = Gtk.Button()
        close_btn.set_image(close_img)
        close_btn.set_can_focus(False)
        close_btn.get_style_context().add_class("tab-close-btn")
        close_btn.connect("clicked", lambda *_: self.close_tab(tab))
        tab_box.pack_start(close_btn, False, False, 0)

        center_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        center_box.set_halign(Gtk.Align.CENTER)

        fav_img = make_icon_image("globe", color=self._icon_color(), size=13)
        lbl = Gtk.Label(label="Start Page")
        lbl.set_ellipsize(Pango.EllipsizeMode.END)
        is_compact = self.storage.settings.get("tab_layout", "separate") == "compact"
        lbl.set_max_width_chars(14 if is_compact else 28)

        center_box.pack_start(fav_img, False, False, 0)
        center_box.pack_start(lbl, False, False, 0)
        tab_box.pack_start(center_box, True, True, 0)

        spacer = Gtk.Box()
        spacer.set_size_request(14, -1)
        tab_box.pack_end(spacer, False, False, 0)

        tab_ev.add(tab_box)
        tab_ev.connect("button-press-event", self._on_tab_click, tab)

        # Wrap tab in Gtk.Revealer for smooth 180ms new-tab / close-tab slide animation
        tab_rev = Gtk.Revealer()
        tab_rev.set_transition_type(Gtk.RevealerTransitionType.SLIDE_RIGHT)
        tab_rev.set_transition_duration(180)
        tab_rev.add(tab_ev)
        tab_rev.set_reveal_child(False)

        tab.tab_widget = tab_rev
        tab.tab_box = tab_box
        tab.tab_label = lbl
        tab.favicon_img = fav_img
        tab.close_btn = close_btn
        tab.close_img = close_img

        container = self._tab_container()
        if is_compact:
            container.pack_start(tab_rev, False, False, 0)
        else:
            container.pack_start(tab_rev, True, True, 0)
        tab_rev.show_all()
        GLib.idle_add(tab_rev.set_reveal_child, True)

        self.main_stack.add(wv)
        wv.show()

        wv.connect("notify::title", self._on_tab_title_changed, tab)
        wv.connect("notify::uri", self._on_tab_uri_changed, tab)
        wv.connect("notify::favicon", self._on_tab_favicon_changed, tab)
        wv.connect("notify::estimated-load-progress", self._on_tab_progress, tab)
        wv.connect("load-changed", self._on_tab_load_changed, tab)
        wv.connect("load-failed", self._on_tab_load_failed, tab)
        wv.connect("load-failed-with-tls-errors", self._on_tab_tls_error, tab)
        wv.connect("context-menu", self._on_webview_context_menu, tab)
        wv.connect("mouse-target-changed", self._on_mouse_target_changed)
        wv.connect("create", self._on_webview_create)
        wv.connect("close", lambda *_: self.close_tab(tab))
        wv.get_find_controller().connect(
            "counted-matches",
            lambda fc, count: self.find_count_lbl.set_text(f"{count} matches" if count else "No matches"),
        )

        if url:
            wv.load_uri(url)
        if switch:
            self.switch_to_tab(tab)

        self._update_tabbar_visibility()
        return tab

    def _on_tab_load_failed(self, webview, _load_event, failing_uri, error, tab):
        err_msg = str(getattr(error, "message", "") or "")
        err_code = getattr(error, "code", 0)
        # Ignore cancelled / interrupted loads during normal rapid navigation
        if err_code in (302, 102) or "cancelled" in err_msg.lower() or "interrupted" in err_msg.lower():
            return False
        html = self._render_error_html(failing_uri, error_message=err_msg)
        webview.load_alternate_html(html, failing_uri, failing_uri)
        return True

    def _on_tab_tls_error(self, webview, failing_uri, _certificate, _errors, tab):
        html = self._render_error_html(
            failing_uri,
            error_message="This website's security certificate is not trusted.",
            error_kind="ssl",
        )
        webview.load_alternate_html(html, failing_uri, failing_uri)
        return True

    def _on_tab_favicon_changed(self, webview, _pspec, tab):
        try:
            surface = webview.get_favicon()
            if surface is not None:
                w = surface.get_width()
                h = surface.get_height()
                if w > 0 and h > 0:
                    pb = Gdk.pixbuf_get_from_surface(surface, 0, 0, w, h)
                    if pb is not None:
                        scaled = pb.scale_simple(14, 14, GdkPixbuf.InterpType.BILINEAR)
                        tab.favicon_img.set_from_pixbuf(scaled)
                        tab.has_real_favicon = True
                        return
        except Exception:
            pass

        uri = tab.uri or ""
        if uri.startswith(("http://", "https://")):
            try:
                fav_uri = webview.get_context().get_favicon_database().get_favicon_uri(uri)
            except Exception:
                fav_uri = None
            if not fav_uri:
                parsed = urllib.parse.urlparse(uri)
                fav_uri = f"{parsed.scheme}://{parsed.netloc}/favicon.ico"
            self._fetch_favicon_async(fav_uri, tab)
            return

        tab.has_real_favicon = False
        tab.favicon_img.set_from_pixbuf(get_icon_pixbuf("globe", color=self._icon_color(), size=13))

    def _fetch_favicon_async(self, fav_uri, tab):
        def _worker():
            try:
                req = urllib.request.Request(fav_uri, headers={"User-Agent": SAFARI_UA})
                with urllib.request.urlopen(req, timeout=4) as resp:
                    data = resp.read(256 * 1024)
                if not data:
                    return
                stream = Gio.MemoryInputStream.new_from_bytes(GLib.Bytes.new(data))
                pb = GdkPixbuf.Pixbuf.new_from_stream_at_scale(stream, 14, 14, True, None)
                if pb is not None:
                    def _apply():
                        if tab in self.tabs:
                            tab.favicon_img.set_from_pixbuf(pb)
                            tab.has_real_favicon = True
                        return False
                    GLib.idle_add(_apply)
            except Exception:
                pass

        threading.Thread(target=_worker, daemon=True).start()

    def _on_mouse_target_changed(self, webview, hit_test, _modifiers):
        if hit_test.context_is_link():
            uri = hit_test.get_link_uri()
            if uri and not uri.startswith("safari://cmd"):
                self.status_pill.set_text(uri)
                self.status_pill.show()
                return
        self.status_pill.hide()

    def _on_tab_click(self, widget, event, tab):
        if event.button == 2:
            self.close_tab(tab)
            return True
        if event.button == 1:
            self.switch_to_tab(tab)
            return True
        return False

    def switch_to_tab(self, tab):
        if tab not in self.tabs:
            return
        self.overview_active = False
        self.active_tab = tab
        self.main_stack.set_visible_child(tab.webview)
        for t in self.tabs:
            ctx = t.tab_box.get_style_context()
            if t is tab:
                ctx.add_class("active")
            else:
                ctx.remove_class("active")
        self._apply_adaptive_toolbar_rgb(
            tab.theme_rgb if self.storage.settings.get("adaptive_toolbar_color", True) else None
        )
        tab.webview.grab_focus()
        self._sync_toolbar_with_active_tab()
        if self.sidebar_revealer.get_reveal_child() and self.sidebar_section == "tabs":
            self._refresh_sidebar()

    def close_tab(self, tab):
        if tab not in self.tabs:
            return
        idx = self.tabs.index(tab)
        if tab.uri and not tab.uri.startswith("safari://"):
            self.closed_urls.append(tab.uri)
        self.tabs.remove(tab)
        widget_to_remove = tab.tab_widget
        if isinstance(widget_to_remove, Gtk.Revealer):
            widget_to_remove.set_reveal_child(False)
            def _finish_remove(w=widget_to_remove):
                p = w.get_parent()
                if p:
                    p.remove(w)
                w.destroy()
                return False
            GLib.timeout_add(190, _finish_remove)
        else:
            parent = widget_to_remove.get_parent()
            if parent:
                parent.remove(widget_to_remove)
        self.main_stack.remove(tab.webview)
        tab.webview.destroy()

        if not self.tabs:
            self.new_tab("safari://start")
        elif self.active_tab is tab:
            self.switch_to_tab(self.tabs[min(idx, len(self.tabs) - 1)])
        self._update_tabbar_visibility()
        if self.overview_active:
            self._populate_overview()
        if self.sidebar_revealer.get_reveal_child() and self.sidebar_section == "tabs":
            self._refresh_sidebar()

    def _update_tabbar_visibility(self):
        layout = self.storage.settings.get("tab_layout", "separate")
        show_tabs = len(self.tabs) > 1
        if layout == "compact":
            self.tabbar_revealer.set_reveal_child(False)
            if show_tabs:
                self.compact_tabs_box.show_all()
            else:
                self.compact_tabs_box.hide()
        else:
            self.compact_tabs_box.hide()
            self.tabbar_revealer.set_reveal_child(show_tabs)

    def _on_webview_create(self, webview, nav_action):
        req = nav_action.get_request()
        uri = req.get_uri() if req else "safari://start"
        tab = self.new_tab(url=None, related_view=webview, switch=True)
        if uri:
            tab.webview.load_uri(uri)
        return tab.webview

    def _on_tab_title_changed(self, webview, _pspec, tab):
        title = webview.get_title()
        if not title:
            if tab.uri.startswith("safari://"):
                route = urllib.parse.urlparse(tab.uri).netloc.lower()
                title = {
                    "settings": "Safari Settings",
                    "setting": "Safari Settings",
                    "history": "History",
                    "bookmarks": "Bookmarks",
                    "downloads": "Downloads",
                    "about": "About Safari",
                }.get(route, "Private Browsing" if self.is_private else "Start Page")
            else:
                title = "Start Page"
        tab.title = title
        tab.tab_label.set_text(title)
        if tab is self.active_tab:
            self.set_title(f"{title} — Safari")

    def _on_tab_uri_changed(self, webview, _pspec, tab):
        uri = webview.get_uri() or ""
        tab.uri = uri
        if uri.startswith("safari://"):
            tab.has_real_favicon = False
            tab.favicon_img.set_from_pixbuf(get_icon_pixbuf("globe", color=self._icon_color(), size=13))
        if tab is self.active_tab:
            self._sync_toolbar_with_active_tab()

    def _on_tab_progress(self, webview, _pspec, tab):
        p = webview.get_estimated_load_progress()
        tab.progress = p
        if tab is self.active_tab:
            self.progress_bar.set_fraction(0.0 if p >= 1.0 else p)

    def _on_tab_load_changed(self, webview, event, tab):
        if event == WebKit2.LoadEvent.STARTED:
            tab.loading = True
        elif event == WebKit2.LoadEvent.COMMITTED:
            GLib.timeout_add(140, lambda t=tab: (self._sample_tab_theme_color(t), False)[1])
        elif event == WebKit2.LoadEvent.FINISHED:
            tab.loading = False
            tab.progress = 0.0
            self._sample_tab_theme_color(tab)
            GLib.timeout_add(400, lambda t=tab: (self._sample_tab_theme_color(t), False)[1])
            if not self.is_private and not tab.uri.startswith("safari://"):
                self.storage.add_history(tab.title, tab.uri)
            if tab.uri.startswith(("http://", "https://")) and self.storage.settings.get("itp_enabled", True):
                self.storage.record_tracker_blocked(1)
        if tab is self.active_tab:
            self._sync_toolbar_with_active_tab()

    def _sync_toolbar_with_active_tab(self):
        tab = self.active_tab
        if not tab:
            return
        self.back_btn.set_sensitive(tab.webview.can_go_back())
        self.fwd_btn.set_sensitive(tab.webview.can_go_forward())

        icon_name = "stop" if tab.loading else "reload"
        self.reload_img.set_from_pixbuf(get_icon_pixbuf(icon_name, color=self._icon_color(), size=15))
        self.progress_bar.set_fraction(tab.progress if tab.loading and tab.progress < 1.0 else 0.0)

        if not self.url_entry.has_focus():
            show_full = bool(self.storage.settings.get("show_full_url", False))
            self._updating_url = True
            self.url_entry.set_text(display_text_for_bar(tab.uri, show_full_url=show_full))
            self._updating_url = False
            if tab.uri.startswith("https://"):
                self.lock_img.show()
            else:
                self.lock_img.hide()
        self._update_url_placeholder()

    def _update_url_placeholder(self):
        if not hasattr(self, "url_placeholder_lbl"):
            return
        if not self.url_entry.get_text() and not self.url_entry.has_focus():
            self.url_placeholder_lbl.show()
        else:
            self.url_placeholder_lbl.hide()

    # ------------------------------------------------------------------
    # Navigation & Smart Search Field
    # ------------------------------------------------------------------
    def load_in_active_tab(self, url):
        if not self.active_tab:
            self.new_tab(url)
            return
        self.overview_active = False
        self.main_stack.set_visible_child(self.active_tab.webview)
        self.active_tab.webview.load_uri(url)
        self.active_tab.webview.grab_focus()

    def _nav_back(self):
        if self.active_tab and self.active_tab.webview.can_go_back():
            self.active_tab.webview.go_back()

    def _nav_forward(self):
        if self.active_tab and self.active_tab.webview.can_go_forward():
            self.active_tab.webview.go_forward()

    def _on_reload_or_stop(self, *_):
        if not self.active_tab:
            return
        if self.active_tab.loading:
            self.active_tab.webview.stop_loading()
        else:
            self.active_tab.webview.reload()

    def _on_url_activate(self, entry):
        self.suggest_popover.popdown()
        url = normalize_input_to_url(entry.get_text(), self.storage.settings.get("search_engine", "google"))
        self.load_in_active_tab(url)

    def _on_url_focus_in(self, entry, _event):
        self.url_shell.get_style_context().add_class("focused")
        self.lock_img.hide()
        entry.set_alignment(0.0)
        if self.active_tab and self.active_tab.uri and self.active_tab.uri != "safari://start":
            self._updating_url = True
            entry.set_text(self.active_tab.uri)
            self._updating_url = False
        GLib.idle_add(entry.select_region, 0, -1)
        self._update_url_placeholder()
        return False

    def _on_url_focus_out(self, entry, _event):
        self.url_shell.get_style_context().remove_class("focused")
        entry.set_alignment(0.5)
        self.suggest_popover.popdown()
        self._sync_toolbar_with_active_tab()
        self._update_url_placeholder()
        return False

    def _on_url_changed(self, entry):
        self._update_url_placeholder()
        if self._updating_url or not entry.has_focus():
            return
        if not self.storage.settings.get("search_suggestions", True):
            return
        q = entry.get_text().strip()
        if not q:
            self.suggest_popover.popdown()
            return
        suggestions = self.storage.search_suggestions(q, limit=6)
        if not suggestions:
            self.suggest_popover.popdown()
            return

        for child in self.suggest_box.get_children():
            self.suggest_box.remove(child)

        for kind, title, url in suggestions:
            btn = Gtk.Button()
            btn.set_can_focus(False)
            btn.get_style_context().add_class("sidebar-item-btn")
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            k_lbl = Gtk.Label(label=kind)
            k_lbl.set_opacity(0.6)
            t_lbl = Gtk.Label(label=f"{title[:38]}  —  {url[:44]}")
            t_lbl.set_xalign(0.0)
            t_lbl.set_ellipsize(Pango.EllipsizeMode.END)
            row.pack_start(k_lbl, False, False, 0)
            row.pack_start(t_lbl, True, True, 0)
            btn.add(row)
            btn.connect("clicked", lambda *_, u=url: (self.suggest_popover.popdown(), self.load_in_active_tab(u)))
            self.suggest_box.pack_start(btn, False, False, 0)

        self.suggest_box.show_all()
        self.suggest_popover.popup()

    # ------------------------------------------------------------------
    # Reader Mode, Distraction Control, Page Menu, Tab Overview & Popovers
    # ------------------------------------------------------------------
    def _toggle_reader_mode(self, *_):
        if self.active_tab and not self.active_tab.uri.startswith("safari://"):
            self.active_tab.webview.evaluate_javascript(READER_MODE_JS, -1, None, None, None, None)

    def _toggle_distraction_control(self, *_):
        if self.active_tab and not self.active_tab.uri.startswith("safari://"):
            self.active_tab.webview.evaluate_javascript(DISTRACTION_CONTROL_JS, -1, None, None, None, None)

    def _show_page_menu_popover(self, btn):
        pop = Gtk.Popover.new(btn)
        pop.get_style_context().add_class("safari-popover")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box.set_size_request(255, -1)

        uri = self.active_tab.uri if self.active_tab else ""
        is_web = uri.startswith(("http://", "https://"))
        hdr = Gtk.Label()
        hdr.set_xalign(0.0)
        hdr.set_markup(f"<b>{GLib.markup_escape_text(display_text_for_bar(uri) or 'Safari Page')}</b>")
        box.pack_start(hdr, False, False, 2)

        def add_row(label, cb, sensitive=True):
            b = Gtk.Button(label=label)
            b.set_can_focus(False)
            b.set_sensitive(sensitive)
            b.get_style_context().add_class("ctx-menu-item")
            b.get_child().set_xalign(0.0)
            b.connect("clicked", lambda *_: (pop.popdown(), cb()))
            box.pack_start(b, False, False, 0)

        add_row("Show Reader View", self._toggle_reader_mode, sensitive=is_web)
        add_row("Hide Distracting Items", self._toggle_distraction_control, sensitive=is_web)

        # Page Zoom row
        z_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        z_lbl = Gtk.Label(label="Page Zoom")
        z_lbl.set_xalign(0.0)
        z_lbl.set_margin_start(10)
        z_row.pack_start(z_lbl, True, True, 0)
        for lbl, delta in [("+", 0.1), ("100%", 0.0), ("−", -0.1)]:
            zb = Gtk.Button(label=lbl)
            zb.set_can_focus(False)
            zb.get_style_context().add_class("url-inner-btn")
            zb.connect("clicked", lambda *_, d=delta: self._adjust_zoom(d))
            z_row.pack_end(zb, False, False, 0)
        box.pack_start(z_row, False, False, 2)

        sep = Gtk.Box()
        sep.get_style_context().add_class("ctx-menu-sep")
        box.pack_start(sep, False, False, 0)

        add_row("Toggle Favorites Bar", self._toggle_favorites_bar)
        add_row("Website Settings…", self.open_settings_tab)

        pop.add(box)
        pop.show_all()
        pop.popup()

    def _toggle_overview(self, *_):
        if self.overview_active:
            self.overview_active = False
            if self.active_tab:
                self.main_stack.set_visible_child(self.active_tab.webview)
        else:
            self.overview_active = True
            self._populate_overview()
            self.main_stack.set_visible_child_name("__overview__")

    def _populate_overview(self):
        for child in self.overview_flow.get_children():
            self.overview_flow.remove(child)

        for tab in self.tabs:
            card = Gtk.Button()
            card.set_can_focus(False)
            card.get_style_context().add_class("overview-card")
            vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)

            top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
            t_lbl = Gtk.Label(label=tab.title or "Start Page")
            t_lbl.set_xalign(0.0)
            t_lbl.set_ellipsize(Pango.EllipsizeMode.END)
            x_btn = Gtk.Button()
            x_btn.set_image(make_icon_image("close_sm", color=self._icon_color(), size=11))
            x_btn.set_can_focus(False)
            x_btn.get_style_context().add_class("tab-close-btn")
            x_btn.connect("clicked", lambda *_, t=tab: self.close_tab(t))
            top.pack_start(t_lbl, True, True, 0)
            top.pack_end(x_btn, False, False, 0)

            u_lbl = Gtk.Label(label=display_text_for_bar(tab.uri) or "Start Page")
            u_lbl.set_xalign(0.0)
            u_lbl.set_opacity(0.65)
            u_lbl.set_ellipsize(Pango.EllipsizeMode.END)

            vbox.pack_start(top, False, False, 0)
            vbox.pack_start(u_lbl, False, False, 0)
            card.add(vbox)
            card.connect("clicked", lambda *_, t=tab: self.switch_to_tab(t))
            self.overview_flow.add(card)

        self.overview_flow.show_all()

    def _show_privacy_popover(self, btn):
        pop = Gtk.Popover.new(btn)
        pop.get_style_context().add_class("safari-popover")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.set_size_request(280, -1)

        title = Gtk.Label()
        title.set_xalign(0.0)
        title.set_markup("<b>Privacy Report</b>")
        box.pack_start(title, False, False, 0)

        uri = self.active_tab.uri if self.active_tab else ""
        if uri.startswith("https://"):
            conn = f"Connection to {display_text_for_bar(uri)} is encrypted (HTTPS)"
        elif uri.startswith("safari://"):
            conn = "Safari Internal Page"
        else:
            conn = "Connection is not encrypted"
        c_lbl = Gtk.Label(label=conn)
        c_lbl.set_xalign(0.0)
        c_lbl.set_line_wrap(True)
        box.pack_start(c_lbl, False, False, 0)

        t_count = self.storage.privacy_stats.get("trackers_prevented", 0)
        s_lbl = Gtk.Label(label=f"Trackers prevented: {t_count}\nWebKit 2.52 Intelligent Tracking Prevention")
        s_lbl.set_xalign(0.0)
        s_lbl.set_opacity(0.72)
        box.pack_start(s_lbl, False, False, 0)

        pop.add(box)
        pop.show_all()
        pop.popup()

    def _show_safari_menu_popover(self, btn):
        pop = Gtk.Popover.new(btn)
        pop.get_style_context().add_class("safari-popover")
        pop.get_style_context().add_class("safari-context-popover")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        box.set_size_request(248, -1)

        def add_item(label, shortcut, cb):
            b = Gtk.Button()
            b.set_can_focus(False)
            b.get_style_context().add_class("ctx-menu-item")
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            l1 = Gtk.Label(label=label)
            l1.set_xalign(0.0)
            row.pack_start(l1, True, True, 0)
            if shortcut:
                l2 = Gtk.Label(label=shortcut)
                l2.get_style_context().add_class("ctx-shortcut")
                row.pack_end(l2, False, False, 0)
            b.add(row)
            b.connect("clicked", lambda *_: (pop.popdown(), cb()))
            box.pack_start(b, False, False, 0)

        def add_sep():
            s = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
            s.get_style_context().add_class("ctx-sep")
            box.pack_start(s, False, False, 3)

        def add_header(text):
            h = Gtk.Label(label=text)
            h.set_xalign(0.0)
            h.set_margin_start(10)
            h.set_margin_top(2)
            h.set_margin_bottom(2)
            h.set_opacity(0.55)
            box.pack_start(h, False, False, 0)

        add_item("New Tab", "Ctrl+T", lambda: self.new_tab(self._default_new_tab_url()))
        add_item("New Private Window", "Ctrl+Shift+N", lambda: self.app.open_window(is_private=True))
        add_sep()
        add_item("History", "safari://history", lambda: self.open_or_switch_internal("safari://history"))
        add_item("Bookmarks", "safari://bookmarks", lambda: self.open_or_switch_internal("safari://bookmarks"))
        add_item("Downloads", "Ctrl+J", lambda: self.open_or_switch_internal("safari://downloads"))
        add_item("Settings…", "Ctrl+,", self.open_settings_tab)
        add_sep()
        add_header("Develop")
        add_item("Show Web Inspector", "Ctrl+Shift+I", self._open_inspector)
        add_item("Show Page Source", "Ctrl+U", self._show_page_source)
        dev_on = bool(self.storage.settings.get("show_developer_features", True))
        add_item(
            "✓ Developer Mode Enabled" if dev_on else "Enable Developer Mode",
            "",
            lambda: self._apply_setting_live("show_developer_features", not dev_on),
        )
        add_item("Empty Caches", "", self._clear_website_data)
        add_sep()
        add_item("About Safari", "", lambda: self.open_or_switch_internal("safari://about"))

        pop.add(box)
        pop.show_all()
        pop.popup()

    def _show_page_source(self, *_):
        if not self.active_tab or not self.active_tab.uri:
            return
        uri = self.active_tab.uri
        if uri.startswith(("http://", "https://")):
            self.active_tab.webview.evaluate_javascript(
                "(function(){var w=window.open('','_blank');if(w){w.document.write('<pre style=\"white-space:pre-wrap;font-family:monospace;padding:16px;\">'+document.documentElement.outerHTML.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</pre>');w.document.close();}})();",
                -1, None, None, None, None, None,
            )

    def _show_share_popover(self, btn):
        pop = Gtk.Popover.new(btn)
        pop.get_style_context().add_class("safari-popover")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        box.set_size_request(230, -1)

        for label, cb in [
            ("Copy Link", self._copy_current_url),
            ("Add Bookmark…", self._bookmark_current),
            ("Add to Reading List", self._add_current_reading_list),
            ("New Private Window", lambda *_: self.app.open_window(is_private=True)),
            ("Show Web Inspector", self._open_inspector),
            ("Safari Settings…", self.open_settings_tab),
            ("About Safari", lambda *_: self.new_tab("safari://about")),
        ]:
            b = Gtk.Button(label=label)
            b.set_can_focus(False)
            b.get_style_context().add_class("ctx-menu-item")
            b.get_child().set_xalign(0.0)
            b.connect("clicked", lambda *_, fn=cb, p=pop: (p.popdown(), fn()))
            box.pack_start(b, False, False, 0)

        pop.add(box)
        pop.show_all()
        pop.popup()

    # ------------------------------------------------------------------
    # Downloads
    # ------------------------------------------------------------------
    def _on_download_started(self, context, download):
        dl_loc = self.storage.settings.get("download_location", "~/Downloads")
        dl_dir = Path(dl_loc).expanduser()
        dl_dir.mkdir(parents=True, exist_ok=True)
        info = {"name": "Downloading…", "progress": 0.0, "done": False, "path": ""}
        self.downloads.insert(0, info)

        def on_decide_dest(dl, suggested):
            fname = suggested or "download"
            dest = dl_dir / fname
            counter = 1
            while dest.exists():
                dest = dl_dir / f"{dest.stem} ({counter}){dest.suffix}"
                counter += 1
            info["name"] = dest.name
            info["path"] = str(dest)
            dl.set_destination(dest.as_uri())
            return True

        download.connect("decide-destination", on_decide_dest)
        download.connect("notify::estimated-progress", lambda dl, _: info.__setitem__("progress", dl.get_estimated_progress()))
        download.connect("finished", lambda dl: info.__setitem__("done", True))

    def _show_downloads_popover(self, btn):
        pop = Gtk.Popover.new(btn)
        pop.get_style_context().add_class("safari-popover")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        box.set_size_request(280, -1)

        hdr = Gtk.Label()
        hdr.set_markup("<b>Downloads</b>")
        hdr.set_xalign(0.0)
        box.pack_start(hdr, False, False, 0)

        if not self.downloads:
            empty = Gtk.Label(label="No downloads yet.")
            empty.set_opacity(0.65)
            box.pack_start(empty, False, False, 6)
        else:
            for item in self.downloads[:8]:
                status = "Done" if item["done"] else f"{int(item['progress'] * 100)}%"
                lbl = Gtk.Label(label=f"{item['name']}  ({status})")
                lbl.set_xalign(0.0)
                lbl.set_ellipsize(Pango.EllipsizeMode.END)
                box.pack_start(lbl, False, False, 2)

        all_btn = Gtk.Button(label="Show All Downloads…")
        all_btn.set_can_focus(False)
        all_btn.get_style_context().add_class("ctx-menu-item")
        all_btn.get_child().set_xalign(0.0)
        all_btn.connect("clicked", lambda *_: (pop.popdown(), self.new_tab("safari://downloads")))
        box.pack_start(all_btn, False, False, 2)

        pop.add(box)
        pop.show_all()
        pop.popup()

    # ------------------------------------------------------------------
    # Actions & Shortcuts
    # ------------------------------------------------------------------
    def _copy_current_url(self, *_):
        if self.active_tab and self.active_tab.uri:
            Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(self.active_tab.uri, -1)

    def _bookmark_current(self, *_):
        if self.active_tab:
            self.storage.add_favorite(self.active_tab.title, self.active_tab.uri)
            self._refresh_favorites_bar()
            if self.sidebar_revealer.get_reveal_child():
                self._refresh_sidebar()

    def _add_current_reading_list(self, *_):
        if self.active_tab:
            self.storage.add_reading_list(self.active_tab.title, self.active_tab.uri)
            if self.sidebar_revealer.get_reveal_child():
                self._refresh_sidebar()

    def _open_inspector(self, *_):
        if self.active_tab:
            self.active_tab.webview.get_inspector().show()

    def _adjust_zoom(self, delta):
        if not self.active_tab:
            return
        if delta == 0.0:
            self.active_tab.webview.set_zoom_level(1.0)
        else:
            cur = self.active_tab.webview.get_zoom_level()
            self.active_tab.webview.set_zoom_level(max(0.5, min(3.0, cur + delta)))

    def _on_key_press(self, widget, event):
        ctrl = bool(event.state & Gdk.ModifierType.CONTROL_MASK)
        shift = bool(event.state & Gdk.ModifierType.SHIFT_MASK)
        alt = bool(event.state & Gdk.ModifierType.MOD1_MASK)
        key = Gdk.keyval_name(event.keyval)

        if ctrl and not shift:
            if key == "comma":
                self.open_settings_tab()
                return True
            if key in ("t", "T"):
                self.new_tab(self._default_new_tab_url())
                return True
            if key in ("w", "W"):
                self.close_tab(self.active_tab)
                return True
            if key in ("l", "L"):
                self.url_entry.grab_focus()
                return True
            if key in ("r", "R"):
                self._on_reload_or_stop()
                return True
            if key in ("f", "F"):
                self._open_find_bar()
                return True
            if key in ("d", "D"):
                self._bookmark_current()
                return True
            if key in ("y", "Y", "h", "H"):
                self.new_tab("safari://history")
                return True
            if key in ("j", "J"):
                self.new_tab("safari://downloads")
                return True
            if key in ("plus", "equal"):
                self._adjust_zoom(0.1)
                return True
            if key == "minus":
                self._adjust_zoom(-0.1)
                return True
            if key == "0":
                self._adjust_zoom(0.0)
                return True
            if key == "Tab":
                if len(self.tabs) > 1:
                    idx = (self.tabs.index(self.active_tab) + 1) % len(self.tabs)
                    self.switch_to_tab(self.tabs[idx])
                return True
            if key in "123456789":
                idx = int(key) - 1
                if idx < len(self.tabs):
                    self.switch_to_tab(self.tabs[idx])
                return True

        if ctrl and shift:
            if key in ("t", "T") and self.closed_urls:
                self.new_tab(self.closed_urls.pop())
                return True
            if key in ("b", "B"):
                self._toggle_sidebar()
                return True
            if key in ("f", "F"):
                self._toggle_favorites_bar()
                return True
            if key in ("r", "R"):
                self._toggle_reader_mode()
                return True
            if key in ("n", "N"):
                self.app.open_window(is_private=True)
                return True
            if key in ("i", "I"):
                self._open_inspector()
                return True
            if key in ("o", "O"):
                self.new_tab("safari://bookmarks")
                return True
            if key == "ISO_Left_Tab":
                if len(self.tabs) > 1:
                    idx = (self.tabs.index(self.active_tab) - 1) % len(self.tabs)
                    self.switch_to_tab(self.tabs[idx])
                return True

        if alt:
            if key == "Left":
                self._nav_back()
                return True
            if key == "Right":
                self._nav_forward()
                return True

        if key == "F5":
            self._on_reload_or_stop()
            return True
        if key == "F11":
            if self.get_window().get_state() & Gdk.WindowState.FULLSCREEN:
                self.unfullscreen()
            else:
                self.fullscreen()
            return True
        if key == "Escape":
            if self.find_revealer.get_reveal_child():
                self._close_find_bar()
                return True
            if self.overview_active:
                self._toggle_overview()
                return True

        return False


class SafariApp(Gtk.Application):
    def __init__(self, initial_url=None, start_private=False):
        super().__init__(application_id="com.ubuntu.SafariTahoe27", flags=Gio.ApplicationFlags.NON_UNIQUE)
        self.storage = SafariStorage()
        self.initial_url = initial_url
        self.start_private = start_private
        self.connect("activate", self._on_activate)

    def _load_css(self):
        provider = Gtk.CssProvider()
        provider.load_from_path(str(APP_DIR / "style.css"))
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

    def _on_activate(self, _app):
        self._load_css()
        self.open_window(is_private=self.start_private, initial_url=self.initial_url)

    def open_window(self, is_private=False, initial_url=None):
        win = SafariWindow(self, self.storage, is_private=is_private, initial_url=initial_url)
        win.present()
        return win


def main():
    args = sys.argv[1:]
    start_private = False
    initial_url = None
    for a in args:
        if a in ("--private", "-p"):
            start_private = True
        elif not a.startswith("-"):
            initial_url = a
    app = SafariApp(initial_url=initial_url, start_private=start_private)
    sys.exit(app.run([]))


if __name__ == "__main__":
    main()
