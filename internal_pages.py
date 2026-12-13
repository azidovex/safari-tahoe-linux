"""macOS Tahoe 27 internal & offline/error pages for Safari for Ubuntu.

Provides:
- render_history_page(storage, resolved_theme=None)       -> safari://history
- render_bookmarks_page(storage, resolved_theme=None)     -> safari://bookmarks
- render_downloads_page(downloads, resolved_theme=None)   -> safari://downloads
- render_about_page(storage, resolved_theme=None)         -> safari://about
- render_error_page(failing_uri, error_message="", error_kind=None, resolved_theme="light")
"""

from __future__ import annotations

import html
import json
from urllib.parse import urlparse


def _resolve_theme(storage, resolved_theme: str | None) -> str:
    if resolved_theme:
        return "dark" if str(resolved_theme).lower() == "dark" else "light"
    if storage is not None and hasattr(storage, "effective_theme"):
        return "dark" if str(storage.effective_theme).lower() == "dark" else "light"
    return "light"


def _base_css() -> str:
    return """
:root {
  --accent: #007AFF;
  --danger: #FF3B30;
  --success: #34C759;
  --bg: #F5F5F7;
  --card-bg: rgba(255, 255, 255, 0.78);
  --card-border: rgba(0, 0, 0, 0.09);
  --card-highlight: rgba(255, 255, 255, 0.75);
  --card-shadow: 0 3px 16px rgba(0, 0, 0, 0.05), 0 1px 2px rgba(0, 0, 0, 0.04);
  --divider: rgba(0, 0, 0, 0.08);
  --text: #1D1D1F;
  --muted: #6E6E73;
  --tertiary: #86868B;
  --hover: rgba(0, 0, 0, 0.04);
  --input-bg: #FFFFFF;
  --input-border: rgba(0, 0, 0, 0.14);
  --btn-bg: rgba(255, 255, 255, 0.9);
  --btn-border: rgba(0, 0, 0, 0.13);
  --pill-bg: rgba(0, 122, 255, 0.12);
}
html[data-theme="dark"] {
  --accent: #0A84FF;
  --danger: #FF453A;
  --success: #30D158;
  --bg: #1E1E20;
  --card-bg: rgba(48, 48, 52, 0.70);
  --card-border: rgba(255, 255, 255, 0.11);
  --card-highlight: rgba(255, 255, 255, 0.10);
  --card-shadow: 0 6px 24px rgba(0, 0, 0, 0.30);
  --divider: rgba(255, 255, 255, 0.09);
  --text: #F5F5F7;
  --muted: #A1A1A6;
  --tertiary: #6E6E73;
  --hover: rgba(255, 255, 255, 0.06);
  --input-bg: #1C1C1E;
  --input-border: rgba(255, 255, 255, 0.15);
  --btn-bg: rgba(60, 60, 66, 0.85);
  --btn-border: rgba(255, 255, 255, 0.14);
  --pill-bg: rgba(10, 132, 255, 0.22);
}
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  min-height: 100%;
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Inter", system-ui, sans-serif;
  font-size: 13px;
  color: var(--text);
  background: var(--bg);
  -webkit-font-smoothing: antialiased;
}
.page {
  max-width: 860px;
  margin: 0 auto;
  padding: 28px 28px 56px;
}
.topbar {
  position: sticky;
  top: 0;
  z-index: 10;
  background: var(--bg);
  padding: 10px 0 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}
.topbar h1 { font-size: 24px; font-weight: 700; letter-spacing: -0.02em; }
.topbar-sub { font-size: 12.5px; color: var(--muted); margin-top: 2px; }
.actions { display: flex; align-items: center; gap: 10px; }
.macos-input {
  height: 30px;
  padding: 0 11px;
  border-radius: 8px;
  border: 1px solid var(--input-border);
  background: var(--input-bg);
  color: var(--text);
  font-size: 12.5px;
  outline: none;
}
.macos-input:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(0, 122, 255, 0.22);
}
.macos-btn {
  height: 30px;
  padding: 0 13px;
  border-radius: 8px;
  border: 1px solid var(--btn-border);
  background: var(--btn-bg);
  color: var(--text);
  font-size: 12.5px;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
}
.macos-btn:hover { filter: brightness(0.96); }
.macos-btn.primary { background: var(--accent); border-color: transparent; color: #FFFFFF; }
.macos-btn.danger { color: var(--danger); }
.glass-card {
  background: var(--card-bg);
  backdrop-filter: blur(22px) saturate(165%);
  -webkit-backdrop-filter: blur(22px) saturate(165%);
  border: 1px solid var(--card-border);
  box-shadow: inset 0 1px 0 var(--card-highlight), var(--card-shadow);
  border-radius: 14px;
  overflow: hidden;
  margin-bottom: 16px;
}
.section-label {
  font-size: 11.5px;
  font-weight: 650;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--muted);
  margin: 0 4px 8px;
}
.group-hdr {
  display: flex;
  align-items: center;
  gap: 6px;
  width: 100%;
  padding: 9px 14px;
  border: none;
  border-bottom: 1px solid var(--divider);
  background: transparent;
  color: var(--text);
  font-size: 12.5px;
  font-weight: 650;
  text-align: left;
  cursor: pointer;
}
.group-hdr .chev { font-size: 10px; color: var(--muted); transition: transform 0.15s; }
.group-hdr.collapsed .chev { transform: rotate(-90deg); }
.group-body.collapsed { display: none; }
.list-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 14px;
  border-bottom: 1px solid var(--divider);
  transition: background 0.12s;
}
.list-row:last-child { border-bottom: none; }
.list-row:hover { background: var(--hover); }
.row-link {
  display: flex;
  align-items: center;
  gap: 11px;
  flex: 1;
  min-width: 0;
  text-decoration: none;
  color: inherit;
  cursor: pointer;
}
.badge {
  width: 22px;
  height: 22px;
  border-radius: 6px;
  background: var(--pill-bg);
  color: var(--accent);
  font-weight: 700;
  font-size: 11px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.row-meta { min-width: 0; flex: 1; display: flex; align-items: baseline; gap: 8px; }
.row-title {
  font-weight: 500;
  font-size: 13px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 55%;
}
.row-url {
  font-size: 12px;
  color: var(--muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  flex: 1;
}
.row-right { display: flex; align-items: center; gap: 10px; flex-shrink: 0; }
.row-time { font-size: 11.5px; color: var(--muted); white-space: nowrap; }
.row-del {
  opacity: 0;
  width: 22px;
  height: 22px;
  border: none;
  border-radius: 50%;
  background: transparent;
  color: var(--muted);
  font-size: 13px;
  cursor: pointer;
  transition: opacity 0.12s, background 0.12s, color 0.12s;
}
.list-row:hover .row-del { opacity: 1; }
.row-del:hover { background: rgba(255, 59, 48, 0.14); color: var(--danger); }
.empty { padding: 36px 20px; text-align: center; color: var(--muted); font-size: 13px; }
"""


def _bridge_js() -> str:
    return """
function sendSafari(payload) {
  try {
    if (window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.safari) {
      window.webkit.messageHandlers.safari.postMessage(JSON.stringify(payload));
    }
  } catch (e) { console.error(e); }
}
function openUrl(url) {
  sendSafari({ type: "open_url", url: url, new_tab: false });
}
"""


def render_history_page(storage, resolved_theme: str | None = None) -> str:
    """Render collapsible date-grouped macOS Tahoe History view (safari://history)."""
    theme = _resolve_theme(storage, resolved_theme)
    theme_color = "#1E1E20" if theme == "dark" else "#F5F5F7"
    items = storage.history if storage is not None else []
    items_json = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="{theme}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="{theme_color}">
<title>History</title>
<style>{_base_css()}</style>
</head>
<body>
<div class="page">
  <div class="topbar">
    <div>
      <h1>History</h1>
      <div class="topbar-sub" id="hist-count">{len(items)} visited item{"s" if len(items) != 1 else ""}</div>
    </div>
    <div class="actions">
      <input type="text" id="hist-search" class="macos-input" placeholder="Search History…" oninput="renderHistory()">
      <button type="button" class="macos-btn danger" onclick="clearAllHistory()">Clear History…</button>
    </div>
  </div>
  <div id="hist-groups"></div>
</div>
<script>
{_bridge_js()}
let historyItems = {items_json};

function esc(s) {{
  return String(s || "").replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
}}

function dateBucket(ts) {{
  if (!ts) return "Older";
  const d = new Date(ts * 1000);
  const now = new Date();
  const startToday = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const diffDays = Math.floor((startToday - new Date(d.getFullYear(), d.getMonth(), d.getDate())) / 86400000);
  if (diffDays <= 0) return "Today";
  if (diffDays === 1) return "Yesterday";
  if (diffDays < 7) return "Earlier This Week";
  if (diffDays < 14) return "Last Week";
  return d.toLocaleDateString(undefined, {{ month: "long", year: "numeric" }});
}}

function fmtTime(ts) {{
  if (!ts) return "";
  try {{
    return new Date(ts * 1000).toLocaleTimeString(undefined, {{ hour: "numeric", minute: "2-digit" }});
  }} catch (e) {{ return ""; }}
}}

function renderHistory() {{
  const q = (document.getElementById("hist-search").value || "").trim().toLowerCase();
  const wrap = document.getElementById("hist-groups");
  const filtered = historyItems.filter(it =>
    !q || (it.title || "").toLowerCase().includes(q) || (it.url || "").toLowerCase().includes(q)
  );
  document.getElementById("hist-count").textContent = filtered.length + " visited item" + (filtered.length === 1 ? "" : "s");
  if (!filtered.length) {{
    wrap.innerHTML = '<div class="glass-card"><div class="empty">No browsing history found.</div></div>';
    return;
  }}
  const groups = new Map();
  filtered.forEach(it => {{
    const b = dateBucket(it.ts);
    if (!groups.has(b)) groups.set(b, []);
    groups.get(b).push(it);
  }});
  let htmlOut = "";
  let gIdx = 0;
  groups.forEach((rows, label) => {{
    const gid = "hg-" + (gIdx++);
    htmlOut += `
      <div class="glass-card">
        <button type="button" class="group-hdr" onclick="toggleGroup('${{gid}}', this)">
          <span class="chev">▾</span><span>${{esc(label)}}</span>
        </button>
        <div class="group-body" id="${{gid}}">
          ${{rows.map(it => {{
            const init = (it.title || it.url || "W").trim().slice(0, 1).toUpperCase();
            let host = it.url || "";
            try {{ host = new URL(it.url).hostname.replace(/^www\\./, ""); }} catch (e) {{}}
            return `
              <div class="list-row">
                <a class="row-link" href="${{esc(it.url)}}" onclick="event.preventDefault(); openUrl(${{JSON.stringify(it.url)}})">
                  <div class="badge">${{esc(init)}}</div>
                  <div class="row-meta">
                    <div class="row-title">${{esc(it.title || it.url)}}</div>
                    <div class="row-url">${{esc(host)}}</div>
                  </div>
                </a>
                <div class="row-right">
                  <span class="row-time">${{esc(fmtTime(it.ts))}}</span>
                  <button type="button" class="row-del" title="Remove" onclick="removeItem(${{JSON.stringify(it.url)}}, ${{JSON.stringify(it.ts || null)}})">✕</button>
                </div>
              </div>
            `;
          }}).join("")}}
        </div>
      </div>
    `;
  }});
  wrap.innerHTML = htmlOut;
}}

function toggleGroup(id, btn) {{
  btn.classList.toggle("collapsed");
  document.getElementById(id).classList.toggle("collapsed");
}}

function removeItem(url, ts) {{
  sendSafari({{ type: "remove_history", url: url, ts: ts }});
  historyItems = historyItems.filter(it => !(it.url === url && (ts === null || it.ts === ts)));
  renderHistory();
}}

function clearAllHistory() {{
  sendSafari({{ type: "clear_history" }});
  historyItems = [];
  renderHistory();
}}

renderHistory();
</script>
</body>
</html>
"""


def render_bookmarks_page(storage, resolved_theme: str | None = None) -> str:
    """Render macOS Tahoe Bookmarks & Reading List editor (safari://bookmarks)."""
    theme = _resolve_theme(storage, resolved_theme)
    theme_color = "#1E1E20" if theme == "dark" else "#F5F5F7"
    favs = storage.favorites if storage is not None else []
    rlist = storage.reading_list if storage is not None else []
    favs_json = json.dumps(favs, ensure_ascii=False).replace("</", "<\\/")
    rlist_json = json.dumps(rlist, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="{theme}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="{theme_color}">
<title>Bookmarks &amp; Reading List</title>
<style>
{_base_css()}
.add-bar {{
  display: flex; gap: 8px; padding: 11px 14px;
  border-bottom: 1px solid var(--divider); flex-wrap: wrap;
}}
.add-bar .macos-input {{ flex: 1; min-width: 170px; }}
</style>
</head>
<body>
<div class="page">
  <div class="topbar">
    <div>
      <h1>Bookmarks</h1>
      <div class="topbar-sub">Manage your Safari Favorites and Reading List.</div>
    </div>
    <div class="actions">
      <input type="text" id="bm-search" class="macos-input" placeholder="Search Bookmarks…" oninput="renderAll()">
    </div>
  </div>

  <div class="section-label">Favorites</div>
  <div class="glass-card">
    <div class="add-bar">
      <input type="text" id="fav-title" class="macos-input" placeholder="Title (e.g. Apple)">
      <input type="text" id="fav-url" class="macos-input" placeholder="https://example.com">
      <button type="button" class="macos-btn primary" onclick="addFav()">Add Favorite</button>
    </div>
    <div id="fav-list"></div>
  </div>

  <div class="section-label">Reading List</div>
  <div class="glass-card">
    <div class="add-bar">
      <input type="text" id="rl-title" class="macos-input" placeholder="Article Title">
      <input type="text" id="rl-url" class="macos-input" placeholder="https://example.com/article">
      <button type="button" class="macos-btn primary" onclick="addReading()">Add to Reading List</button>
    </div>
    <div id="rl-list"></div>
  </div>
</div>
<script>
{_bridge_js()}
let favorites = {favs_json};
let readingList = {rlist_json};

function esc(s) {{
  return String(s || "").replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
}}

function renderAll() {{
  const q = (document.getElementById("bm-search").value || "").trim().toLowerCase();
  const favFiltered = favorites.filter(f => !q || (f.title || "").toLowerCase().includes(q) || (f.url || "").toLowerCase().includes(q));
  const fl = document.getElementById("fav-list");
  if (!favFiltered.length) {{
    fl.innerHTML = '<div class="empty">No matching favorites.</div>';
  }} else {{
    fl.innerHTML = favFiltered.map(f => `
      <div class="list-row">
        <a class="row-link" href="${{esc(f.url)}}" onclick="event.preventDefault(); openUrl(${{JSON.stringify(f.url)}})">
          <div class="badge" style="background:${{esc(f.color || '#007AFF')}};color:#fff">${{esc(f.icon || (f.title || '★').slice(0,1).toUpperCase())}}</div>
          <div class="row-meta">
            <div class="row-title">${{esc(f.title)}}</div>
            <div class="row-url">${{esc(f.url)}}</div>
          </div>
        </a>
        <button type="button" class="macos-btn danger" onclick="removeFav(${{JSON.stringify(f.url)}})">Remove</button>
      </div>
    `).join("");
  }}

  const rlFiltered = readingList.filter(r => !q || (r.title || "").toLowerCase().includes(q) || (r.url || "").toLowerCase().includes(q));
  const rl = document.getElementById("rl-list");
  if (!rlFiltered.length) {{
    rl.innerHTML = '<div class="empty">Your Reading List is empty.</div>';
  }} else {{
    rl.innerHTML = rlFiltered.map(r => `
      <div class="list-row">
        <a class="row-link" href="${{esc(r.url)}}" onclick="event.preventDefault(); openUrl(${{JSON.stringify(r.url)}})">
          <div class="badge">${{esc((r.title || r.url || 'R').slice(0,1).toUpperCase())}}</div>
          <div class="row-meta">
            <div class="row-title">${{esc(r.title || r.url)}}</div>
            <div class="row-url">${{esc(r.url)}}</div>
          </div>
        </a>
        <button type="button" class="macos-btn danger" onclick="removeReading(${{JSON.stringify(r.url)}})">Remove</button>
      </div>
    `).join("");
  }}
}}

function normalizeUrl(u) {{
  u = (u || "").trim();
  if (!u) return "";
  if (!/^https?:\\/\\//i.test(u)) u = "https://" + u;
  return u;
}}

function addFav() {{
  const title = document.getElementById("fav-title").value.trim();
  const url = normalizeUrl(document.getElementById("fav-url").value);
  if (!url) return;
  sendSafari({{ type: "add_favorite", title: title || url, url: url }});
  if (!favorites.some(f => f.url === url)) {{
    favorites.push({{ title: title || url, url: url, color: "#007AFF", icon: (title || url).slice(0,1).toUpperCase() }});
  }}
  document.getElementById("fav-title").value = "";
  document.getElementById("fav-url").value = "";
  renderAll();
}}

function removeFav(url) {{
  sendSafari({{ type: "remove_favorite", url: url }});
  favorites = favorites.filter(f => f.url !== url);
  renderAll();
}}

function addReading() {{
  const title = document.getElementById("rl-title").value.trim();
  const url = normalizeUrl(document.getElementById("rl-url").value);
  if (!url) return;
  sendSafari({{ type: "add_reading_list", title: title || url, url: url }});
  if (!readingList.some(r => r.url === url)) {{
    readingList.unshift({{ title: title || url, url: url }});
  }}
  document.getElementById("rl-title").value = "";
  document.getElementById("rl-url").value = "";
  renderAll();
}}

function removeReading(url) {{
  sendSafari({{ type: "remove_reading_list", url: url }});
  readingList = readingList.filter(r => r.url !== url);
  renderAll();
}}

renderAll();
</script>
</body>
</html>
"""


def render_downloads_page(downloads, resolved_theme: str | None = None) -> str:
    """Render macOS Tahoe Downloads view (safari://downloads)."""
    theme = _resolve_theme(None, resolved_theme)
    theme_color = "#1E1E20" if theme == "dark" else "#F5F5F7"
    items = list(downloads) if downloads else []

    rows = []
    for d in items:
        if isinstance(d, dict):
            name = d.get("filename") or d.get("name") or "Download"
            path = d.get("path") or d.get("destination") or ""
            status = d.get("status") or "Completed"
            progress = d.get("progress")
        else:
            name = str(d)
            path = ""
            status = "Completed"
            progress = None

        pct = 100
        status_text = status
        if progress is not None:
            try:
                pct = max(0, min(100, int(float(progress) * 100)))
                if status.lower() not in ("completed", "done", "finished"):
                    status_text = f"{status} ({pct}%)"
            except Exception:
                pass

        bar_html = (
            f'<div class="dl-bar"><div class="dl-fill" style="width:{pct}%"></div></div>'
            if status.lower() not in ("completed", "done", "finished")
            else ""
        )

        rows.append(
            f'<div class="list-row">'
            f'  <div class="row-link">'
            f'    <div class="badge" style="width:32px;height:32px;border-radius:8px;font-size:15px">↓</div>'
            f'    <div style="min-width:0;flex:1">'
            f'      <div class="row-title" style="max-width:100%">{html.escape(str(name))}</div>'
            f'      <div class="row-url">{html.escape(str(path))}</div>'
            f'      {bar_html}'
            f'    </div>'
            f'  </div>'
            f'  <span class="status-pill">{html.escape(str(status_text))}</span>'
            f'</div>'
        )

    body_html = "\n".join(rows) if rows else '<div class="empty">No Downloads</div>'

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="{theme}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="{theme_color}">
<title>Downloads</title>
<style>
{_base_css()}
.status-pill {{
  font-size: 11.5px; font-weight: 600; padding: 4px 10px;
  border-radius: 999px; background: var(--pill-bg); color: var(--accent); white-space: nowrap;
}}
.dl-bar {{ height: 4px; border-radius: 999px; background: var(--divider); margin-top: 6px; overflow: hidden; }}
.dl-fill {{ height: 100%; background: var(--accent); border-radius: 999px; }}
</style>
</head>
<body>
<div class="page">
  <div class="topbar">
    <div>
      <h1>Downloads</h1>
      <div class="topbar-sub">{len(items)} download{"s" if len(items) != 1 else ""}</div>
    </div>
  </div>
  <div class="glass-card">{body_html}</div>
</div>
</body>
</html>
"""


def render_about_page(storage, resolved_theme: str | None = None) -> str:
    """Render authentic About Safari Tahoe 27 card (safari://about)."""
    theme = _resolve_theme(storage, resolved_theme)
    theme_color = "#1E1E20" if theme == "dark" else "#F5F5F7"
    profile = storage.settings.get("active_profile", "Personal") if storage is not None else "Personal"

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="{theme}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="{theme_color}">
<title>About Safari</title>
<style>
{_base_css()}
.about-wrap {{ min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 32px; }}
.about-card {{ width: 100%; max-width: 440px; text-align: center; padding: 36px 32px 30px; }}
.compass {{
  width: 96px; height: 96px; margin: 0 auto 18px; border-radius: 24px;
  background: linear-gradient(145deg, #32C5FF 0%, #007AFF 60%, #0051D5 100%);
  box-shadow: 0 12px 30px rgba(0, 122, 255, 0.34), inset 0 1px 1px rgba(255,255,255,0.45);
  display: flex; align-items: center; justify-content: center;
}}
.compass svg {{ width: 64px; height: 64px; }}
.about-card h1 {{ font-size: 26px; font-weight: 700; letter-spacing: -0.025em; margin-bottom: 4px; }}
.about-ver {{ font-size: 13.5px; color: var(--muted); margin-bottom: 20px; }}
.spec-list {{ text-align: left; border-top: 1px solid var(--divider); padding-top: 14px; margin-bottom: 18px; }}
.spec-row {{ display: flex; justify-content: space-between; padding: 6px 2px; font-size: 12.5px; }}
.spec-key {{ color: var(--muted); }}
.spec-val {{ font-weight: 550; }}
.about-foot {{ font-size: 11.5px; color: var(--muted); line-height: 1.5; }}
</style>
</head>
<body>
<div class="about-wrap">
  <div class="glass-card about-card">
    <div class="compass">
      <svg viewBox="0 0 64 64" fill="none">
        <circle cx="32" cy="32" r="24" stroke="rgba(255,255,255,0.92)" stroke-width="2.2"/>
        <polygon points="44,20 35.5,35.5 20,44 28.5,28.5" fill="#FFFFFF"/>
        <polygon points="44,20 35.5,35.5 28.5,28.5" fill="#FF3B30"/>
        <circle cx="32" cy="32" r="2.6" fill="#007AFF"/>
      </svg>
    </div>
    <h1>Safari</h1>
    <div class="about-ver">Version 27.2 (Tahoe Edition for Ubuntu)</div>
    <div class="spec-list">
      <div class="spec-row"><span class="spec-key">Rendering Engine</span><span class="spec-val">WebKit2GTK 4.1 (2.52.6)</span></div>
      <div class="spec-row"><span class="spec-key">Design System</span><span class="spec-val">macOS Tahoe 27 Liquid Glass</span></div>
      <div class="spec-row"><span class="spec-key">Active Profile</span><span class="spec-val">{html.escape(str(profile))}</span></div>
      <div class="spec-row"><span class="spec-key">Tracking Prevention</span><span class="spec-val">Intelligent Tracking Prevention</span></div>
    </div>
    <div class="about-foot">Safari Tahoe 27 for Ubuntu Linux.<br>Built on GTK 3.24 &amp; WebKit2GTK.</div>
  </div>
</div>
</body>
</html>
"""


def _classify_error(failing_uri: str, error_message: str, error_kind: str | None) -> str:
    if error_kind:
        return str(error_kind).lower()
    msg = (error_message or "").lower()
    if any(k in msg for k in ("offline", "not connected", "network is unreachable", "temporary failure in name resolution")):
        return "offline"
    if any(k in msg for k in ("resolve", "nxdomain", "name or service not known", "not found", "dns")):
        return "dns"
    if any(k in msg for k in ("tls", "ssl", "certificate", "untrusted", "x509")):
        return "ssl"
    if any(k in msg for k in ("deceptive", "phishing", "malware", "fraudulent")):
        return "deceptive"
    if any(k in msg for k in ("invalid", "unsupported", "scheme", "malformed")):
        return "invalid_url"
    if any(k in msg for k in ("crash", "terminated", "web process")):
        return "crash"
    return "connection"


def render_error_page(
    failing_uri: str,
    error_message: str = "",
    error_kind: str | None = None,
    resolved_theme: str = "light",
) -> str:
    """Render authentic macOS Safari offline & error pages (pages-details.md Part 2)."""
    theme = "dark" if str(resolved_theme).lower() == "dark" else "light"
    kind = _classify_error(failing_uri, error_message, error_kind)
    parsed = urlparse(failing_uri or "")
    host = parsed.hostname or failing_uri or "this website"
    safe_uri = html.escape(failing_uri or "")
    safe_host = html.escape(host)
    safe_err = html.escape(error_message or "")

    is_deceptive = kind == "deceptive"
    theme_color = "#C92A2A" if is_deceptive else ("#1C1C1E" if theme == "dark" else "#F5F5F7")

    # Icons matching pages-details.md Part 2
    icon_wifi = (
        '<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round">'
        '<path d="M10 26a32 32 0 0 1 44 0" opacity="0.45"/>'
        '<path d="M18 35a20 20 0 0 1 28 0" opacity="0.7"/>'
        '<path d="M26 44a9 9 0 0 1 12 0"/>'
        '<circle cx="32" cy="51" r="2.5" fill="currentColor" stroke="none"/>'
        '<line x1="12" y1="12" x2="52" y2="52" stroke-width="3.2"/>'
        '</svg>'
    )
    icon_compass = (
        '<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">'
        '<circle cx="32" cy="32" r="24"/>'
        '<polygon points="43,21 35,35 21,43 29,29" fill="currentColor" opacity="0.22"/>'
        '<polygon points="43,21 35,35 21,43 29,29"/>'
        '</svg>'
    )
    icon_ssl = (
        '<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="14" y="28" width="32" height="24" rx="5"/>'
        '<path d="M21 28v-7a9 9 0 0 1 18 0v7"/>'
        '<polygon points="48,30 59,50 37,50" fill="#FF3B30" stroke="#FF3B30" stroke-width="2"/>'
        '<line x1="48" y1="37" x2="48" y2="43" stroke="#FFFFFF" stroke-width="2.5"/>'
        '<circle cx="48" cy="47" r="1.4" fill="#FFFFFF" stroke="none"/>'
        '</svg>'
    )
    icon_deceptive = (
        '<svg viewBox="0 0 64 64" fill="none" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M32 7l22 9v15c0 13.5-9.2 24.5-22 28C19.2 55.5 10 44.5 10 31V16L32 7z"/>'
        '<line x1="32" y1="22" x2="32" y2="36" stroke-width="3.5"/>'
        '<circle cx="32" cy="44" r="2.2" fill="#FFFFFF" stroke="none"/>'
        '</svg>'
    )

    extra_details = ""
    if kind == "offline":
        icon = icon_wifi
        headline = "You Are Not Connected to the Internet"
        body = "This page can’t be displayed because your computer isn’t currently connected to the internet."
        actions = '<button type="button" class="err-btn primary" onclick="retryPage()">Try Again</button>'
    elif kind == "dns":
        icon = icon_compass
        headline = "Safari Can’t Find the Server"
        body = f"Safari can’t open the page “{safe_uri}” because Safari can’t find the server “{safe_host}”."
        actions = '<button type="button" class="err-btn" onclick="retryPage()">Try Again</button>'
    elif kind == "ssl":
        icon = icon_ssl
        headline = "This Connection Is Not Private"
        body = f"This website may be impersonating “{safe_host}” to steal your personal or financial information. You should go back to the previous page."
        actions = (
            '<button type="button" class="err-btn primary" onclick="goBack()">Go Back</button>'
            '<button type="button" class="err-btn" onclick="toggleDetails()">Show Details</button>'
        )
        extra_details = (
            f'<div id="err-details" class="details-box">'
            f'  <p>Safari warns you when a website has a certificate that is not valid. '
            f'  {safe_err or "The TLS certificate could not be verified."}</p>'
            f'  <p style="margin-top:8px"><a href="{safe_uri}" onclick="event.preventDefault(); retryPage()">Visit this website</a></p>'
            f'</div>'
        )
    elif kind == "deceptive":
        icon = icon_deceptive
        headline = "Deceptive Website Warning"
        body = f"Safari has warned you about visiting “{safe_host}”. This website may try to trick you into doing something dangerous such as installing software or revealing personal information."
        actions = (
            '<button type="button" class="err-btn white" onclick="goBack()">Go Back</button>'
            '<button type="button" class="err-btn ghost" onclick="toggleDetails()">Show Details</button>'
        )
        extra_details = (
            f'<div id="err-details" class="details-box">'
            f'  <p>{safe_err or "This site has been flagged for suspected phishing or malware."}</p>'
            f'</div>'
        )
    elif kind == "invalid_url":
        icon = icon_compass
        headline = "Safari Can’t Open the Specified Address"
        scheme = html.escape(parsed.scheme or "this")
        body = f"Safari doesn’t recognize internet addresses starting with “{scheme}:”."
        actions = '<button type="button" class="err-btn" onclick="goBack()">Go Back</button>'
    elif kind == "crash":
        icon = icon_compass
        headline = "A Problem Repeatedly Occurred"
        body = f"A problem repeatedly occurred on “{safe_uri}”."
        actions = '<button type="button" class="err-btn primary" onclick="retryPage()">Reload Page</button>'
    else:
        icon = icon_compass
        headline = "Safari Can’t Open the Page"
        body = f"Safari can’t open the page “{safe_uri}” because Safari can’t connect to the server “{safe_host}”."
        if safe_err:
            extra_details = f'<div class="tech-note">{safe_err}</div>'
        actions = '<button type="button" class="err-btn" onclick="retryPage()">Try Again</button>'

    deceptive_cls = " deceptive" if is_deceptive else ""
    auto_reload_js = "window.addEventListener('online', () => retryPage());" if kind == "offline" else ""

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="{theme}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="{theme_color}">
<title>{html.escape(headline)}</title>
<style>
:root {{
  --bg: #F5F5F7;
  --text: #1D1D1F;
  --muted: #6E6E73;
  --icon: #86868B;
  --accent: #007AFF;
  --btn-bg: rgba(255, 255, 255, 0.9);
  --btn-border: rgba(0, 0, 0, 0.14);
  --detail-bg: rgba(0, 0, 0, 0.045);
}}
html[data-theme="dark"] {{
  --bg: #1C1C1E;
  --text: #F5F5F7;
  --muted: #A1A1A6;
  --icon: #86868B;
  --accent: #0A84FF;
  --btn-bg: rgba(58, 58, 64, 0.9);
  --btn-border: rgba(255, 255, 255, 0.16);
  --detail-bg: rgba(255, 255, 255, 0.07);
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  height: 100%;
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Inter", system-ui, sans-serif;
  background: var(--bg);
  color: var(--text);
  -webkit-font-smoothing: antialiased;
}}
body.deceptive {{
  background: #C92A2A;
  color: #FFFFFF;
}}
body.deceptive .err-body {{ color: rgba(255, 255, 255, 0.88); }}
body.deceptive .details-box {{ background: #A61E1E; color: rgba(255, 255, 255, 0.9); }}

.stage {{
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 32px 24px 12vh;
  text-align: center;
}}
.err-box {{ max-width: 540px; width: 100%; }}
.err-icon {{
  width: 60px; height: 60px; margin: 0 auto 18px; color: var(--icon);
}}
.err-icon svg {{ width: 60px; height: 60px; }}
.err-title {{
  font-size: 24px; font-weight: 600; line-height: 30px; letter-spacing: -0.02em; margin-bottom: 10px;
}}
.err-body {{
  font-size: 14px; line-height: 1.55; color: var(--muted); margin-bottom: 22px; word-break: break-word;
}}
.err-actions {{ display: flex; justify-content: center; gap: 10px; flex-wrap: wrap; }}
.err-btn {{
  height: 32px; padding: 0 18px; border-radius: 8px; border: 1px solid var(--btn-border);
  background: var(--btn-bg); color: var(--text); font-size: 13px; font-weight: 500; cursor: pointer;
}}
.err-btn:hover {{ filter: brightness(0.95); }}
.err-btn.primary {{ background: var(--accent); border-color: transparent; color: #FFFFFF; }}
.err-btn.white {{ background: #FFFFFF; border-color: transparent; color: #C92A2A; font-weight: 600; }}
.err-btn.ghost {{ background: rgba(255,255,255,0.16); border-color: rgba(255,255,255,0.35); color: #FFFFFF; }}
.details-box {{
  display: none; margin-top: 20px; padding: 14px 16px; border-radius: 10px;
  background: var(--detail-bg); font-size: 12.5px; line-height: 1.5; text-align: left;
}}
.details-box.open {{ display: block; }}
.details-box a {{ color: var(--accent); text-decoration: underline; }}
.tech-note {{ margin-top: 16px; font-size: 11.5px; color: var(--muted); opacity: 0.8; }}
</style>
</head>
<body class="{deceptive_cls.strip()}">
<div class="stage">
  <div class="err-box">
    <div class="err-icon">{icon}</div>
    <h1 class="err-title">{html.escape(headline)}</h1>
    <p class="err-body">{body}</p>
    <div class="err-actions">{actions}</div>
    {extra_details}
  </div>
</div>
<script>
{_bridge_js()}
function retryPage() {{
  sendSafari({{ type: "retry_page" }});
  try {{ window.location.href = {json.dumps(failing_uri or "")}; }} catch (e) {{}}
}}
function goBack() {{
  sendSafari({{ type: "go_back" }});
  try {{ window.history.back(); }} catch (e) {{}}
}}
function toggleDetails() {{
  const el = document.getElementById("err-details");
  if (el) el.classList.toggle("open");
}}
{auto_reload_js}
</script>
</body>
</html>
"""
