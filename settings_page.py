"""macOS Tahoe 27 Safari Settings page (safari://settings & safari://setting).

Matches real macOS Safari Settings (02-Settings/apple-block-pop-ups-sfri40696-01.png,
pages-details.md Part 4, and Design.md):
- Horizontal macOS icon toolbar across the top with all 11 standard tabs
  (General, Tabs, AutoFill, Passwords, Search, Security, Privacy, Websites,
  Profiles, Extensions, Advanced) + 2 dynamic tabs (Developer, Feature Flags)
  revealed when "Show features for web developers" is enabled.
- Two-pane master-detail Websites, Profiles, and Extensions tabs.
- Live search filter across all tabs and instant WebKit postMessage persistence.
"""

from __future__ import annotations

import html
import json


TAB_ICONS = {
    "general": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="3.2"/>'
        '<path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06'
        'a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09'
        'a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83'
        'l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09'
        'a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83'
        'l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09'
        'a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83'
        'l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09'
        'a1.65 1.65 0 0 0-1.51 1z"/></svg>'
    ),
    "tabs": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="3.5" y="4.5" width="12.5" height="12.5" rx="2.3"/>'
        '<path d="M8.5 19.5h9a2.5 2.5 0 0 0 2.5-2.5V8.5"/></svg>'
    ),
    "autofill": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="3" y="6.5" width="15" height="11" rx="2.2"/>'
        '<path d="M6.5 12h4.5M14.5 9.5l5.5-5.5 1.5 1.5-5.5 5.5-2 .5.5-2z"/></svg>'
    ),
    "passwords": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="8" r="4"/>'
        '<path d="M12 12v9M12 17h3M12 20h2.2"/></svg>'
    ),
    "search": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/></svg>'
    ),
    "security": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="5" y="10.5" width="14" height="10" rx="2.4"/>'
        '<path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/></svg>'
    ),
    "privacy": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M18 11V6.5a1.5 1.5 0 0 0-3 0V10"/>'
        '<path d="M15 9.5V5a1.5 1.5 0 0 0-3 0v5"/>'
        '<path d="M12 10V5.8a1.5 1.5 0 0 0-3 0V12"/>'
        '<path d="M9 12V8.5a1.5 1.5 0 0 0-3 0V15a6 6 0 0 0 12 0v-4"/></svg>'
    ),
    "websites": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="8.8"/>'
        '<path d="M3.4 12h17.2M12 3.2a13 13 0 0 1 0 17.6M12 3.2a13 13 0 0 0 0 17.6"/></svg>'
    ),
    "profiles": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="8.5" r="3.6"/>'
        '<path d="M5 19.5c.8-3.6 3.5-5.5 7-5.5s6.2 1.9 7 5.5"/></svg>'
    ),
    "extensions": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M14.5 4.5a2 2 0 1 1 3 1.7V9h2a2 2 0 1 1 0 4h-2v5a1.5 1.5 0 0 1-1.5 1.5h-5v-2a2 2 0 1 0-4 0v2H5.5A1.5 1.5 0 0 1 4 18v-5h2a2 2 0 1 0 0-4H4V6.5A1.5 1.5 0 0 1 5.5 5H11v-.5a2 2 0 0 1 3.5 0z"/></svg>'
    ),
    "advanced": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="9.5" cy="9.5" r="2.6"/>'
        '<path d="M9.5 4.5v1.3M9.5 13.2v1.3M4.5 9.5h1.3M13.2 9.5h1.3M6 6l.9.9M12.1 12.1l.9.9M13 6l-.9.9M6.9 12.1l-.9.9"/>'
        '<circle cx="16.5" cy="16.5" r="2"/>'
        '<path d="M16.5 12.8v1M16.5 19.2v1M12.8 16.5h1M19.2 16.5h1"/></svg>'
    ),
    "developer": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<polyline points="8 7 3 12 8 17"/><polyline points="16 7 21 12 16 17"/>'
        '<line x1="14" y1="5" x2="10" y2="19"/></svg>'
    ),
    "flags": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M5 20V5"/><path d="M5 5.5h12.5l-2.4 4.2 2.4 4.3H5"/></svg>'
    ),
}

STANDARD_TABS = [
    ("general", "General"),
    ("tabs", "Tabs"),
    ("autofill", "AutoFill"),
    ("passwords", "Passwords"),
    ("search", "Search"),
    ("security", "Security"),
    ("privacy", "Privacy"),
    ("websites", "Websites"),
    ("profiles", "Profiles"),
    ("extensions", "Extensions"),
    ("advanced", "Advanced"),
]

DEV_TABS = [
    ("developer", "Developer"),
    ("flags", "Feature Flags"),
]

WEBSITE_CATEGORIES = [
    ("reader_auto", "Reader", "#5856D6", "≡", [("false", "Off"), ("true", "On")], "Use Reader automatically on the websites below:"),
    ("content_blockers", "Content Blockers", "#34C759", "✓", [("true", "On"), ("false", "Off")], "Enable content blockers on the websites below:"),
    ("default_zoom", "Page Zoom", "#FF9500", "Q", [("50", "50%"), ("75", "75%"), ("85", "85%"), ("100", "100%"), ("115", "115%"), ("125", "125%"), ("150", "150%"), ("175", "175%"), ("200", "200%")], "Set default page zoom on the websites below:"),
    ("autoplay", "Auto-Play", "#FF9500", "▶", [("Allow All Auto-Play", "Allow All Auto-Play"), ("Stop Media with Sound", "Stop Media with Sound"), ("Never Auto-Play", "Never Auto-Play")], "Allow automatic playback on the websites below:"),
    ("popups", "Pop-up Windows", "#8E8E93", "❐", [("Block and Notify", "Block and Notify"), ("Block", "Block"), ("Allow", "Allow")], "Allow pop-up windows on the websites below:"),
    ("downloads_perm", "Downloads", "#5856D6", "↓", [("Ask", "Ask"), ("Deny", "Deny"), ("Allow", "Allow")], "Allow downloads on the websites below:"),
    ("camera", "Camera", "#636366", "◉", [("Ask", "Ask"), ("Deny", "Deny"), ("Allow", "Allow")], "Allow websites below to use your camera:"),
    ("microphone", "Microphone", "#8E8E93", "🎙", [("Ask", "Ask"), ("Deny", "Deny"), ("Allow", "Allow")], "Allow websites below to use your microphone:"),
    ("screen_sharing", "Screen Sharing", "#007AFF", "▣", [("Ask", "Ask"), ("Deny", "Deny"), ("Allow", "Allow")], "Allow websites below to share your screen:"),
    ("location", "Location", "#007AFF", "➤", [("Ask", "Ask"), ("Deny", "Deny"), ("Allow", "Allow")], "Allow websites below to access your location:"),
    ("notifications_ask", "Notifications", "#FF3B30", "🔔", [("true", "Allow"), ("false", "Deny")], "Allow websites below to send notifications:"),
]

PROFILE_COLORS = [
    "#007AFF", "#AF52DE", "#FF2D55", "#FF3B30", "#FF9500",
    "#FFCC00", "#34C759", "#5AC8FA", "#5856D6", "#8E8E93",
]

FEATURE_FLAGS_CATALOG = [
    ("CSS", "CSS Anchor Positioning", "Stable", True),
    ("CSS", "CSS Scroll-Driven Animations", "Preview", True),
    ("CSS", "CSS View Transitions Level 2", "Preview", True),
    ("CSS", "CSS Container Queries & Style Queries", "Stable", True),
    ("HTML & DOM", "Popover API & Invoker Commands", "Stable", True),
    ("HTML & DOM", "Declarative Shadow DOM", "Stable", True),
    ("JavaScript & WebAssembly", "WebAssembly Garbage Collection (WasmGC)", "Stable", True),
    ("JavaScript & WebAssembly", "Temporal API", "Experimental", False),
    ("Media & WebRTC", "AV1 Hardware Decoding", "Stable", True),
    ("WebGPU & Graphics", "WebGPU API", "Preview", True),
    ("Privacy & Security", "Advanced Tracking & Fingerprinting Protection", "Stable", True),
    ("Privacy & Security", "Private Click Measurement (PCM)", "Stable", True),
]


def _select_options(options: list[tuple[str, str]], selected: str) -> str:
    parts = []
    sel_str = str(selected)
    for val, label in options:
        is_sel = " selected" if str(val) == sel_str else ""
        parts.append(
            f'<option value="{html.escape(str(val))}"{is_sel}>{html.escape(str(label))}</option>'
        )
    return "".join(parts)


def _checkbox_row(key: str, title: str, checked: bool, subtitle: str = "", keywords: str = "") -> str:
    chk = " checked" if checked else ""
    sub = f'<div class="row-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    kw = html.escape(f"{title} {subtitle} {keywords}".lower())
    return (
        f'<div class="setting-row" data-search="{kw}">'
        f'  <div class="row-text">'
        f'    <div class="row-title">{html.escape(title)}</div>{sub}'
        f'  </div>'
        f'  <label class="macos-switch">'
        f'    <input type="checkbox" data-setting="{html.escape(key)}"{chk}>'
        f'    <span class="slider"></span>'
        f'  </label>'
        f'</div>'
    )


def _select_row(key: str, title: str, options: list[tuple[str, str]], selected, subtitle: str = "", keywords: str = "") -> str:
    sub = f'<div class="row-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    kw = html.escape(f"{title} {subtitle} {keywords}".lower())
    return (
        f'<div class="setting-row" data-search="{kw}">'
        f'  <div class="row-text">'
        f'    <div class="row-title">{html.escape(title)}</div>{sub}'
        f'  </div>'
        f'  <div class="select-wrap">'
        f'    <select class="macos-select" data-setting="{html.escape(key)}">'
        f'      {_select_options(options, str(selected))}'
        f'    </select>'
        f'  </div>'
        f'</div>'
    )


def _input_row(key: str, title: str, value: str, placeholder: str = "", subtitle: str = "", keywords: str = "") -> str:
    sub = f'<div class="row-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    kw = html.escape(f"{title} {subtitle} {keywords}".lower())
    return (
        f'<div class="setting-row" data-search="{kw}">'
        f'  <div class="row-text">'
        f'    <div class="row-title">{html.escape(title)}</div>{sub}'
        f'  </div>'
        f'  <input type="text" class="macos-input" data-setting="{html.escape(key)}" '
        f'value="{html.escape(str(value))}" placeholder="{html.escape(placeholder)}">'
        f'</div>'
    )


def render_settings_page(storage, resolved_theme: str | None = None) -> str:
    """Render the authentic macOS Tahoe 27 Safari Settings window."""
    s = storage.settings
    theme = resolved_theme or storage.effective_theme
    theme = "dark" if str(theme).lower() == "dark" else "light"
    theme_color = "#1E1E20" if theme == "dark" else "#F5F5F7"
    dev_enabled = bool(s.get("show_developer_features", False))

    # Top horizontal macOS Safari Settings toolbar
    toolbar_btns = []
    for idx, (tid, label) in enumerate(STANDARD_TABS):
        active_cls = " active" if idx == 0 else ""
        toolbar_btns.append(
            f'<button class="tab-btn{active_cls}" data-tab="{tid}" type="button">'
            f'  <span class="tab-ico">{TAB_ICONS[tid]}</span>'
            f'  <span class="nav-label">{html.escape(label)}</span>'
            f'</button>'
        )
    for tid, label in DEV_TABS:
        hidden_cls = "" if dev_enabled else " dev-hidden"
        toolbar_btns.append(
            f'<button class="tab-btn dev-tab{hidden_cls}" data-tab="{tid}" type="button">'
            f'  <span class="tab-ico">{TAB_ICONS[tid]}</span>'
            f'  <span class="nav-label">{html.escape(label)}</span>'
            f'</button>'
        )
    toolbar_html = "\n".join(toolbar_btns)

    # Privacy stats & dynamic JSON
    stats = storage.privacy_stats
    trackers_prevented = int(stats.get("trackers_prevented", 0))
    sites_protected = int(stats.get("sites_protected", 0))
    passwords_json = json.dumps(storage.passwords, ensure_ascii=False).replace("</", "<\\/")
    profiles_json = json.dumps(storage.profiles, ensure_ascii=False).replace("</", "<\\/")
    active_profile = s.get("active_profile", "Personal")
    tab_layout = s.get("tab_layout", "separate")
    appearance = s.get("appearance", "auto")

    # Website categories JSON for two-pane Websites tab (matching apple-block-pop-ups-sfri40696-01.png)
    websites_meta = []
    for key, label, color, glyph, opts, desc in WEBSITE_CATEGORIES:
        cur = s.get(key)
        if isinstance(cur, bool):
            cur_val = "true" if cur else "false"
        else:
            cur_val = str(cur if cur is not None else opts[0][0])
        websites_meta.append({
            "key": key,
            "label": label,
            "color": color,
            "glyph": glyph,
            "options": opts,
            "value": cur_val,
            "desc": desc,
        })
    websites_json = json.dumps(websites_meta, ensure_ascii=False).replace("</", "<\\/")

    # Configured / recently visited domains for Websites right pane
    sample_domains = []
    seen_hosts = set()
    for fav in storage.favorites[:4]:
        u = fav.get("url", "")
        host = u.replace("https://", "").replace("http://", "").split("/")[0].replace("www.", "")
        if host and host not in seen_hosts:
            seen_hosts.add(host)
            sample_domains.append({"domain": host, "title": fav.get("title", host), "color": fav.get("color", "#007AFF")})
    domains_json = json.dumps(sample_domains, ensure_ascii=False).replace("</", "<\\/")

    # --- Panel 1: General ---
    safari_open_opts = [
        ("A new window", "A new window"),
        ("A new private window", "A new private window"),
        ("All windows from last session", "All windows from last session"),
        ("All non-private windows from last session", "All non-private windows from last session"),
    ]
    open_opts = [
        ("Start Page", "Start Page"),
        ("Homepage", "Homepage"),
        ("Empty Page", "Empty Page"),
        ("Same Page", "Same Page"),
    ]
    history_opts = [
        ("After one day", "After one day"),
        ("After one week", "After one week"),
        ("After two weeks", "After two weeks"),
        ("After one month", "After one month"),
        ("After one year", "After one year"),
        ("Manually", "Manually"),
    ]
    rm_dl_opts = [
        ("After one day", "After one day"),
        ("When Safari quits", "When Safari quits"),
        ("Upon successful download", "Upon successful download"),
        ("Manually", "Manually"),
    ]
    general_panel = f"""
    <section class="panel active" id="panel-general" data-panel="general">
      <div class="glass-card">
        {_select_row("safari_opens_with", "Safari opens with", safari_open_opts, s.get("safari_opens_with", "A new window"), "", "startup session")}
        {_select_row("new_window_opens_with", "New windows open with", open_opts, s.get("new_window_opens_with", "Start Page"), "", "window start")}
        {_select_row("new_tab_opens_with", "New tabs open with", open_opts, s.get("new_tab_opens_with", "Start Page"), "", "tab start")}
        {_input_row("homepage", "Homepage", s.get("homepage", "https://www.apple.com"), "https://www.apple.com", "", "home url")}
      </div>
      <div class="glass-card">
        {_select_row("remove_history_items", "Remove history items", history_opts, s.get("remove_history_items", "After one year"), "", "history retention")}
        {_input_row("download_location", "File download location", s.get("download_location", "~/Downloads"), "~/Downloads", "", "downloads folder")}
        {_select_row("remove_downloads", "Remove download list items", rm_dl_opts, s.get("remove_downloads", "After one day"), "", "downloads clear")}
        {_checkbox_row("open_safe_files", "Open “safe” files after downloading", bool(s.get("open_safe_files", True)), "Includes images, PDFs, text, and archives.", "downloads safe")}
      </div>
      <div class="glass-card">
        <div class="setting-row" data-search="clear history browsing data">
          <div class="row-text">
            <div class="row-title">Browsing History</div>
            <div class="row-sub">Clear visited websites from History and Frequently Visited.</div>
          </div>
          <button class="macos-btn danger" type="button" onclick="clearHistoryAction()">Clear History…</button>
        </div>
      </div>
    </section>
    """

    # --- Panel 2: Tabs ---
    auto_close_opts = [
        ("Manually", "Manually"),
        ("After one day", "After one day"),
        ("After one week", "After one week"),
        ("After one month", "After one month"),
    ]
    open_tabs_opts = [("Never", "Never"), ("Automatically", "Automatically"), ("Always", "Always")]
    sep_active = " active" if tab_layout != "compact" else ""
    cmp_active = " active" if tab_layout == "compact" else ""
    tabs_panel = f"""
    <section class="panel" id="panel-tabs" data-panel="tabs">
      <div class="glass-card">
        <div class="setting-row layout-row" data-search="tab layout separate compact bar">
          <div class="row-text">
            <div class="row-title">Tab layout</div>
            <div class="row-sub">Separate displays a dedicated tab strip; Compact merges tabs into the toolbar.</div>
          </div>
          <div class="layout-picker">
            <button type="button" class="layout-option{sep_active}" data-layout="separate" onclick="setTabLayout('separate')">
              <div class="layout-preview">
                <div class="lp-bar"><span class="lp-pill"></span></div>
                <div class="lp-tabs"><span></span><span class="lp-tab-on"></span><span></span></div>
              </div>
              <span>Separate</span>
            </button>
            <button type="button" class="layout-option{cmp_active}" data-layout="compact" onclick="setTabLayout('compact')">
              <div class="layout-preview">
                <div class="lp-bar lp-compact"><span class="lp-tab-on"></span><span class="lp-pill-sm"></span><span></span></div>
              </div>
              <span>Compact</span>
            </button>
          </div>
        </div>
        {_checkbox_row("adaptive_toolbar_color", "Show color in tab bar", bool(s.get("adaptive_toolbar_color", True)), "Tint toolbar & window controls to match the active website.", "adaptive color")}
        {_checkbox_row("always_show_titles", "Always show website titles in tabs", bool(s.get("always_show_titles", True)), "", "titles")}
        {_select_row("open_pages_in_tabs", "Open pages in tabs instead of windows", open_tabs_opts, s.get("open_pages_in_tabs", "Automatically"), "", "windows")}
        {_checkbox_row("cmd_click_opens_tab", "Ctrl-click opens a link in a new tab", bool(s.get("cmd_click_opens_tab", True)), "", "click link")}
        {_checkbox_row("make_new_tab_active", "When a new tab or window opens, make it active", bool(s.get("make_new_tab_active", True)), "", "active tab")}
        {_checkbox_row("cmd_1_to_9_tabs", "Use Ctrl-1 through Ctrl-9 to switch tabs", bool(s.get("cmd_1_to_9_tabs", True)), "", "shortcut")}
        {_select_row("auto_close_tabs", "Automatically close tabs", auto_close_opts, s.get("auto_close_tabs", "Manually"), "", "close tabs")}
      </div>
    </section>
    """

    # --- Panel 3: AutoFill ---
    autofill_panel = f"""
    <section class="panel" id="panel-autofill" data-panel="autofill">
      <div class="glass-card">
        {_checkbox_row("autofill_contacts", "Using information from my contacts", bool(s.get("autofill_contacts", True)), "Fill name, email, and address fields automatically.", "contacts")}
        {_checkbox_row("autofill_passwords", "User names and passwords", bool(s.get("autofill_passwords", True)), "Suggest saved credentials from Passwords.", "passwords login")}
        {_checkbox_row("autofill_credit_cards", "Credit cards", bool(s.get("autofill_credit_cards", True)), "Offer saved payment cards on checkout forms.", "cards payment")}
        {_checkbox_row("autofill_other_forms", "Other forms", bool(s.get("autofill_other_forms", True)), "Remember common non-sensitive form entries.", "forms")}
      </div>
    </section>
    """

    # --- Panel 4: Passwords ---
    passwords_panel = """
    <section class="panel" id="panel-passwords" data-panel="passwords">
      <div class="glass-card">
        <div class="card-section-title">Add Saved Password</div>
        <div class="pw-form" data-search="add password credential login username">
          <input type="text" id="pw-site" class="macos-input" placeholder="Website (e.g. github.com)">
          <input type="text" id="pw-user" class="macos-input" placeholder="User Name / Email">
          <input type="password" id="pw-pass" class="macos-input" placeholder="Password">
          <button type="button" class="macos-btn primary" onclick="addPasswordAction()">Add</button>
        </div>
      </div>
      <div class="glass-card">
        <div class="card-section-header">
          <span class="card-section-title">Saved Passwords &amp; Passkeys</span>
          <input type="text" id="pw-filter" class="macos-input pw-filter" placeholder="Filter passwords…" oninput="renderPasswords()">
        </div>
        <div id="passwords-list" class="pw-list"></div>
      </div>
    </section>
    """

    # --- Panel 5: Search ---
    engine_opts = [("google", "Google"), ("yahoo", "Yahoo"), ("bing", "Bing"), ("duckduckgo", "DuckDuckGo"), ("ecosia", "Ecosia")]
    priv_engine_opts = [("same", "Same as Search Engine")] + engine_opts
    search_panel = f"""
    <section class="panel" id="panel-search" data-panel="search">
      <div class="glass-card">
        {_select_row("search_engine", "Search engine", engine_opts, s.get("search_engine", "google"), "", "google duckduckgo bing yahoo ecosia")}
        {_select_row("private_search_engine", "Private Browsing Search Engine", priv_engine_opts, s.get("private_search_engine", "same"), "", "private search")}
      </div>
      <div class="glass-card">
        {_checkbox_row("search_suggestions", "Include search engine suggestions", bool(s.get("search_suggestions", True)), "", "suggestions")}
        {_checkbox_row("safari_suggestions", "Include Safari Suggestions", bool(s.get("safari_suggestions", True)), "", "safari suggestions")}
        {_checkbox_row("quick_website_search", "Enable Quick Website Search", bool(s.get("quick_website_search", True)), "", "quick website")}
        {_checkbox_row("preload_top_hit", "Preload Top Hit in the background", bool(s.get("preload_top_hit", True)), "", "preload")}
        {_checkbox_row("show_favorites_under_search", "Show Favorites", bool(s.get("show_favorites_under_search", True)), "Show Favorites beneath the Smart Search Field.", "favorites")}
      </div>
    </section>
    """

    # --- Panel 6: Security ---
    security_panel = f"""
    <section class="panel" id="panel-security" data-panel="security">
      <div class="glass-card">
        {_checkbox_row("fraudulent_warning", "Warn when visiting a fraudulent website", bool(s.get("fraudulent_warning", True)), "Shows the Deceptive Website Warning for phishing and malware sites.", "phishing fraudulent")}
        {_checkbox_row("enable_javascript", "Enable JavaScript", bool(s.get("enable_javascript", True)), "Allow websites to run JavaScript. Applied live to open tabs.", "javascript scripts")}
      </div>
    </section>
    """

    # --- Panel 7: Privacy ---
    privacy_panel = f"""
    <section class="panel" id="panel-privacy" data-panel="privacy">
      <div class="glass-card privacy-banner">
        <div class="privacy-shield">{TAB_ICONS["privacy"]}</div>
        <div class="privacy-copy">
          <div class="privacy-title">Intelligent Tracking Prevention Active</div>
          <div class="privacy-sub"><strong>{trackers_prevented}</strong> trackers prevented from profiling you across <strong>{sites_protected}</strong> websites.</div>
        </div>
      </div>
      <div class="glass-card">
        {_checkbox_row("itp_enabled", "Prevent cross-site tracking", bool(s.get("itp_enabled", True)), "Block third-party trackers from following you across websites.", "itp tracking")}
        {_checkbox_row("hide_ip_trackers", "Hide IP address from trackers", bool(s.get("hide_ip_trackers", True)), "", "ip trackers")}
        {_checkbox_row("require_auth_private", "Require password to view locked tabs", bool(s.get("require_auth_private", False)), "Lock Private Browsing tabs after inactivity.", "private lock")}
        {_checkbox_row("apple_pay_check", "Allow websites to check for Apple Pay and Apple Card", bool(s.get("apple_pay_check", True)), "", "apple pay")}
        {_checkbox_row("block_all_cookies", "Block all cookies", bool(s.get("block_all_cookies", False)), "Websites may not work properly if all cookies are blocked.", "cookies")}
      </div>
      <div class="glass-card">
        <div class="setting-row" data-search="website data cookies cache clear manage">
          <div class="row-text">
            <div class="row-title">Cookies and website data</div>
            <div class="row-sub">Remove stored cookies, caches, and local storage for websites.</div>
          </div>
          <div class="btn-group">
            <button class="macos-btn" type="button" onclick="clearWebsiteDataAction()">Manage / Clear Website Data…</button>
            <button class="macos-btn danger" type="button" onclick="clearHistoryAction()">Clear History…</button>
          </div>
        </div>
      </div>
    </section>
    """

    # --- Panel 8: Websites (Two-pane Master-Detail matching apple-block-pop-ups-sfri40696-01.png!) ---
    websites_panel = """
    <section class="panel" id="panel-websites" data-panel="websites">
      <div class="split-pane">
        <div class="split-left">
          <div class="split-left-header">General</div>
          <div id="websites-cat-list" class="cat-list"></div>
        </div>
        <div class="split-right">
          <div class="split-right-desc" id="ws-desc">Allow pop-up windows on the websites below:</div>
          <div class="ws-table-box">
            <div class="ws-table-head">Currently Open &amp; Configured Websites</div>
            <div id="ws-domains-list" class="ws-domains-list"></div>
          </div>
          <div class="ws-footer">
            <button type="button" class="macos-btn" onclick="showToast('Select a configured website to remove')">Remove</button>
            <div class="ws-default-wrap">
              <span class="ws-default-lbl">When visiting other websites:</span>
              <div class="select-wrap">
                <select id="ws-global-select" class="macos-select"></select>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
    """

    # --- Panel 9: Profiles (Two-pane matching pages-details.md Tab 9) ---
    swatches_html = "".join(
        f'<button type="button" class="swatch{" active" if i == 0 else ""}" data-color="{c}" style="background:{c}"></button>'
        for i, c in enumerate(PROFILE_COLORS)
    )
    profiles_panel = f"""
    <section class="panel" id="panel-profiles" data-panel="profiles">
      <div class="split-pane">
        <div class="split-left">
          <div class="split-left-header">Profiles</div>
          <div id="profiles-list" class="cat-list"></div>
          <div class="split-left-footer">
            <button type="button" class="mini-sq-btn" onclick="focusNewProfile()" title="Add Profile">+</button>
            <button type="button" class="mini-sq-btn" onclick="removeSelectedProfile()" title="Remove Profile">−</button>
          </div>
        </div>
        <div class="split-right">
          <div class="glass-card" style="margin-bottom:14px">
            <div class="card-section-title">Active Profile</div>
            <div id="profile-detail" class="profile-detail"></div>
          </div>
          <div class="glass-card" style="margin-bottom:0">
            <div class="card-section-title">Create New Profile</div>
            <div class="profile-form" data-search="new profile create add">
              <input type="text" id="profile-name" class="macos-input" placeholder="Profile name (e.g. Study)">
              <div class="color-swatches" id="profile-swatches">{swatches_html}</div>
              <button type="button" class="macos-btn primary" onclick="addProfileAction()">Add Profile</button>
            </div>
          </div>
        </div>
      </div>
    </section>
    """

    # --- Panel 10: Extensions (Two-pane matching pages-details.md Tab 10) ---
    extensions_panel = f"""
    <section class="panel" id="panel-extensions" data-panel="extensions">
      <div class="split-pane">
        <div class="split-left">
          <div class="split-left-header">Installed Extensions</div>
          <div class="cat-list">
            <button type="button" class="cat-item active" data-ext="0" onclick="selectExt(0)">
              <span class="cat-icon" style="background:#34C759">✓</span>
              <span>Content Blocker</span>
            </button>
            <button type="button" class="cat-item" data-ext="1" onclick="selectExt(1)">
              <span class="cat-icon" style="background:#5856D6">Aa</span>
              <span>Safari Reader Engine</span>
            </button>
          </div>
        </div>
        <div class="split-right">
          <div id="ext-detail" class="ext-detail"></div>
          <div class="ws-footer" style="margin-top:auto">
            <label class="inline-check">
              <input type="checkbox" data-setting="share_extensions" {"checked" if s.get("share_extensions", True) else ""}>
              <span>Share across devices</span>
            </label>
            <button type="button" class="macos-btn" onclick="showToast('Safari Extensions Gallery')">More Extensions…</button>
          </div>
        </div>
      </div>
    </section>
    """

    # --- Panel 11: Advanced ---
    font_opts = [
        ("0", "Off (default)"), ("9", "9 pt"), ("10", "10 pt"), ("11", "11 pt"),
        ("12", "12 pt"), ("14", "14 pt"), ("16", "16 pt"), ("18", "18 pt"), ("24", "24 pt"),
    ]
    fp_opts = [("Off", "Off"), ("in Private Browsing", "in Private Browsing"), ("in all browsing", "in all browsing")]
    enc_opts = [("Unicode (UTF-8)", "Unicode (UTF-8)"), ("Western (ISO Latin 1)", "Western (ISO Latin 1)")]
    app_auto = " active" if appearance == "auto" else ""
    app_light = " active" if appearance == "light" else ""
    app_dark = " active" if appearance == "dark" else ""
    advanced_panel = f"""
    <section class="panel" id="panel-advanced" data-panel="advanced">
      <div class="glass-card">
        <div class="setting-row" data-search="appearance theme light dark auto system">
          <div class="row-text">
            <div class="row-title">Appearance</div>
            <div class="row-sub">Auto follows your Ubuntu system Light/Dark color scheme.</div>
          </div>
          <div class="segmented" id="appearance-seg">
            <button type="button" class="seg-btn{app_auto}" data-val="auto" onclick="setAppearance('auto')">Auto</button>
            <button type="button" class="seg-btn{app_light}" data-val="light" onclick="setAppearance('light')">Light</button>
            <button type="button" class="seg-btn{app_dark}" data-val="dark" onclick="setAppearance('dark')">Dark</button>
          </div>
        </div>
        {_checkbox_row("show_full_url", "Show full website address", bool(s.get("show_full_url", False)), "Always show full https:// URL in the Smart Search Field.", "full url")}
        {_select_row("min_font_size", "Never use font sizes smaller than", font_opts, s.get("min_font_size", 0), "", "accessibility font size")}
        {_checkbox_row("press_tab_highlight", "Press Tab to highlight each item on a webpage", bool(s.get("press_tab_highlight", False)), "", "accessibility tab")}
        {_checkbox_row("offline_reading_list", "Save articles for reading offline automatically", bool(s.get("offline_reading_list", True)), "", "reading list")}
        {_select_row("default_encoding", "Default encoding", enc_opts, s.get("default_encoding", "Unicode (UTF-8)"), "", "encoding")}
      </div>
      <div class="glass-card">
        {_select_row("advanced_fingerprinting", "Use advanced tracking and fingerprinting protection", fp_opts, s.get("advanced_fingerprinting", "in Private Browsing"), "", "privacy fingerprinting")}
        {_checkbox_row("pcm_enabled", "Allow privacy-preserving measurement of ad effectiveness", bool(s.get("pcm_enabled", True)), "", "pcm privacy")}
        {_checkbox_row("hardware_acceleration", "Use hardware acceleration when available", bool(s.get("hardware_acceleration", True)), "", "gpu")}
        <div class="setting-row" data-search="show features web developers inspector">
          <div class="row-text">
            <div class="row-title">Show features for web developers</div>
            <div class="row-sub">Reveals the Developer and Feature Flags tabs plus Web Inspector (Ctrl+Shift+I).</div>
          </div>
          <label class="macos-switch">
            <input type="checkbox" id="dev-features-toggle" data-setting="show_developer_features" {"checked" if dev_enabled else ""}>
            <span class="slider"></span>
          </label>
        </div>
      </div>
      <div class="glass-card">
        <div class="setting-row" data-search="reset defaults factory restore">
          <div class="row-text">
            <div class="row-title">Reset Settings</div>
            <div class="row-sub">Restore all Safari Tahoe settings to their factory defaults.</div>
          </div>
          <button class="macos-btn danger" type="button" onclick="resetDefaultsAction()">Reset to Defaults</button>
        </div>
      </div>
    </section>
    """

    # --- Panel 12: Developer ---
    developer_panel = f"""
    <section class="panel" id="panel-developer" data-panel="developer">
      <div class="glass-card">
        {_checkbox_row("dev_allow_unsigned_ext", "Allow unsigned extensions", bool(s.get("dev_allow_unsigned_ext", False)), "Permit loading unpacked local extensions during development.", "developer")}
        {_checkbox_row("dev_disable_local_file", "Disable local file restrictions", bool(s.get("dev_disable_local_file", False)), "Allow local HTML files to fetch sibling assets.", "developer")}
        {_checkbox_row("dev_disable_cors", "Disable cross-origin restrictions", bool(s.get("dev_disable_cors", False)), "For local web development and testing only.", "developer cors")}
        {_checkbox_row("dev_disable_site_hacks", "Disable site-specific hacks", bool(s.get("dev_disable_site_hacks", False)), "", "developer")}
      </div>
    </section>
    """

    # --- Panel 13: Feature Flags ---
    flag_rows = []
    for cat, name, badge, default_on in FEATURE_FLAGS_CATALOG:
        badge_cls = badge.lower()
        flag_rows.append(
            f'<div class="setting-row flag-row" data-search="{html.escape((cat + " " + name + " " + badge).lower())}">'
            f'  <div class="row-text">'
            f'    <div class="row-title">{html.escape(name)} <span class="flag-badge {badge_cls}">{html.escape(badge)}</span></div>'
            f'    <div class="row-sub">{html.escape(cat)}</div>'
            f'  </div>'
            f'  <label class="macos-switch">'
            f'    <input type="checkbox" {"checked" if default_on else ""} onchange="showToast(\'Flag updated\')">'
            f'    <span class="slider"></span>'
            f'  </label>'
            f'</div>'
        )
    flags_panel = f"""
    <section class="panel" id="panel-flags" data-panel="flags">
      <div class="glass-card">
        <div class="card-section-header">
          <span class="card-section-title">WebKit Feature Flags</span>
          <button type="button" class="macos-btn" onclick="showToast('Feature flags reset to defaults')">Reset All to Defaults</button>
        </div>
        {"".join(flag_rows)}
      </div>
    </section>
    """

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="{theme}" data-appearance="{html.escape(str(appearance))}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="{theme_color}">
<title>Safari Settings</title>
<style>
:root {{
  --accent: #007AFF;
  --accent-hover: #0066D6;
  --danger: #FF3B30;
  --switch-on: #34C759;
  --bg-window: #F5F5F7;
  --bg-toolbar: rgba(246, 246, 248, 0.84);
  --bg-card: rgba(255, 255, 255, 0.82);
  --bg-card-solid: #FFFFFF;
  --border-hairline: rgba(0, 0, 0, 0.09);
  --border-glass-highlight: rgba(255, 255, 255, 0.78);
  --card-shadow: 0 2px 12px rgba(0, 0, 0, 0.045), 0 1px 2px rgba(0, 0, 0, 0.035);
  --text-primary: #1D1D1F;
  --text-secondary: #6E6E73;
  --tab-hover: rgba(0, 0, 0, 0.05);
  --tab-active-bg: rgba(255, 255, 255, 0.92);
  --tab-active-shadow: 0 1px 4px rgba(0, 0, 0, 0.09);
  --input-bg: #FFFFFF;
  --input-border: rgba(0, 0, 0, 0.14);
  --switch-off: rgba(120, 120, 128, 0.24);
  --seg-bg: rgba(118, 118, 128, 0.12);
  --seg-active: #FFFFFF;
  --btn-bg: rgba(255, 255, 255, 0.92);
  --btn-border: rgba(0, 0, 0, 0.13);
  --toast-bg: rgba(28, 28, 30, 0.88);
  --toast-text: #FFFFFF;
}}
html[data-theme="dark"] {{
  --accent: #0A84FF;
  --accent-hover: #409CFF;
  --danger: #FF453A;
  --switch-on: #30D158;
  --bg-window: #1E1E20;
  --bg-toolbar: rgba(38, 38, 42, 0.86);
  --bg-card: rgba(48, 48, 52, 0.72);
  --bg-card-solid: #2C2C2E;
  --border-hairline: rgba(255, 255, 255, 0.11);
  --border-glass-highlight: rgba(255, 255, 255, 0.10);
  --card-shadow: 0 4px 18px rgba(0, 0, 0, 0.28);
  --text-primary: #F5F5F7;
  --text-secondary: #A1A1A6;
  --tab-hover: rgba(255, 255, 255, 0.07);
  --tab-active-bg: rgba(255, 255, 255, 0.14);
  --tab-active-shadow: 0 1px 4px rgba(0, 0, 0, 0.25);
  --input-bg: #1C1C1E;
  --input-border: rgba(255, 255, 255, 0.15);
  --switch-off: rgba(120, 120, 128, 0.38);
  --seg-bg: rgba(118, 118, 128, 0.24);
  --seg-active: rgba(99, 99, 102, 0.65);
  --btn-bg: rgba(62, 62, 68, 0.85);
  --btn-border: rgba(255, 255, 255, 0.14);
  --toast-bg: rgba(245, 245, 247, 0.94);
  --toast-text: #1C1C1E;
}}

* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  height: 100%;
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Inter", system-ui, sans-serif;
  font-size: 13px;
  color: var(--text-primary);
  background: var(--bg-window);
  -webkit-font-smoothing: antialiased;
  overflow: hidden;
}}

.settings-app {{
  display: flex;
  flex-direction: column;
  height: 100vh;
  width: 100vw;
}}

/* Authentic macOS Safari Settings Horizontal Top Icon Toolbar */
.top-bar {{
  background: var(--bg-toolbar);
  backdrop-filter: blur(28px) saturate(185%);
  -webkit-backdrop-filter: blur(28px) saturate(185%);
  border-bottom: 1px solid var(--border-hairline);
  padding: 10px 20px 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  user-select: none;
  flex-shrink: 0;
}}

.top-bar-header {{
  width: 100%;
  max-width: 960px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}}

.win-title {{
  font-size: 13.5px;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: -0.01em;
}}

.search-box {{
  position: relative;
  width: 210px;
}}

.search-box svg {{
  position: absolute;
  left: 9px;
  top: 50%;
  transform: translateY(-50%);
  width: 13px;
  height: 13px;
  color: var(--text-secondary);
  pointer-events: none;
}}

.search-box input {{
  width: 100%;
  height: 26px;
  padding: 0 24px 0 27px;
  border-radius: 7px;
  border: 1px solid var(--input-border);
  background: var(--input-bg);
  color: var(--text-primary);
  font-size: 12px;
  outline: none;
  transition: border-color 0.15s, box-shadow 0.15s;
}}

.search-box input:focus {{
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(0, 122, 255, 0.22);
}}

.search-clear {{
  position: absolute;
  right: 5px;
  top: 50%;
  transform: translateY(-50%);
  width: 16px;
  height: 16px;
  border: none;
  border-radius: 50%;
  background: var(--seg-bg);
  color: var(--text-secondary);
  font-size: 11px;
  cursor: pointer;
  display: none;
  align-items: center;
  justify-content: center;
}}
.search-clear.visible {{ display: flex; }}

.icon-strip {{
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  flex-wrap: wrap;
  max-width: 960px;
}}

.tab-btn {{
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 3px;
  min-width: 64px;
  padding: 6px 8px 5px;
  border: 1px solid transparent;
  border-radius: 9px;
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  transition: background 0.14s, color 0.14s, box-shadow 0.14s;
}}

.tab-btn:hover {{
  background: var(--tab-hover);
  color: var(--text-primary);
}}

.tab-btn.active {{
  background: var(--tab-active-bg);
  border-color: var(--border-hairline);
  box-shadow: var(--tab-active-shadow);
  color: var(--accent);
}}

.tab-btn.dev-hidden {{ display: none; }}

.tab-ico {{
  width: 22px;
  height: 22px;
  display: flex;
  align-items: center;
  justify-content: center;
}}
.tab-ico svg {{ width: 21px; height: 21px; }}
.nav-label {{ font-size: 11px; font-weight: 500; line-height: 13px; white-space: nowrap; }}

/* Content Pane */
.content {{
  flex: 1;
  overflow-y: auto;
  padding: 22px 28px 42px;
}}

.content-inner {{
  max-width: 820px;
  margin: 0 auto;
}}

.panel {{ display: none; }}
.panel.active {{ display: block; animation: fadeIn 0.14s ease-out; }}
.panel.search-mode {{ display: block; margin-bottom: 18px; }}

@keyframes fadeIn {{
  from {{ opacity: 0; transform: translateY(3px); }}
  to {{ opacity: 1; transform: translateY(0); }}
}}

/* Grouped Liquid Glass Cards */
.glass-card {{
  background: var(--bg-card);
  backdrop-filter: blur(20px) saturate(160%);
  -webkit-backdrop-filter: blur(20px) saturate(160%);
  border: 1px solid var(--border-hairline);
  box-shadow: inset 0 1px 0 var(--border-glass-highlight), var(--card-shadow);
  border-radius: 11px;
  margin-bottom: 14px;
  overflow: hidden;
}}

.setting-row {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 11px 16px;
  border-bottom: 1px solid var(--border-hairline);
}}
.setting-row:last-child {{ border-bottom: none; }}
.setting-row.hidden-search {{ display: none; }}

.row-text {{ flex: 1; min-width: 0; }}
.row-title {{ font-size: 13px; font-weight: 500; line-height: 1.35; }}
.row-sub {{ font-size: 11.5px; color: var(--text-secondary); margin-top: 2px; line-height: 1.35; }}

/* macOS Switch (Design.md 38x22px) */
.macos-switch {{
  position: relative;
  display: inline-block;
  width: 38px;
  height: 22px;
  flex-shrink: 0;
  cursor: pointer;
}}
.macos-switch input {{ opacity: 0; width: 0; height: 0; }}
.macos-switch .slider {{
  position: absolute;
  inset: 0;
  background: var(--switch-off);
  border-radius: 999px;
  transition: background 0.2s cubic-bezier(0.22, 1, 0.36, 1);
}}
.macos-switch .slider::before {{
  content: "";
  position: absolute;
  width: 18px;
  height: 18px;
  left: 2px;
  top: 2px;
  background: #FFFFFF;
  border-radius: 50%;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.22);
  transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1);
}}
.macos-switch input:checked + .slider {{ background: var(--switch-on); }}
.macos-switch input:checked + .slider::before {{ transform: translateX(16px); }}

/* macOS Pop-Up Select */
.select-wrap {{ position: relative; flex-shrink: 0; }}
.macos-select {{
  appearance: none;
  -webkit-appearance: none;
  height: 26px;
  min-width: 165px;
  max-width: 245px;
  padding: 0 26px 0 9px;
  border-radius: 6px;
  border: 1px solid var(--input-border);
  background: var(--btn-bg);
  color: var(--text-primary);
  font-size: 12.5px;
  cursor: pointer;
  outline: none;
}}
.select-wrap::after {{
  content: "⌃⌄";
  position: absolute;
  right: 7px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 9px;
  letter-spacing: -1px;
  color: var(--text-secondary);
  pointer-events: none;
}}
.macos-select:focus {{
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(0, 122, 255, 0.22);
}}

/* Inputs & Buttons */
.macos-input {{
  height: 26px;
  min-width: 200px;
  padding: 0 9px;
  border-radius: 6px;
  border: 1px solid var(--input-border);
  background: var(--input-bg);
  color: var(--text-primary);
  font-size: 12.5px;
  outline: none;
}}
.macos-input:focus {{
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(0, 122, 255, 0.22);
}}

.macos-btn {{
  height: 26px;
  padding: 0 12px;
  border-radius: 6px;
  border: 1px solid var(--btn-border);
  background: var(--btn-bg);
  color: var(--text-primary);
  font-size: 12.5px;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
  transition: filter 0.12s, transform 0.08s;
}}
.macos-btn:hover {{ filter: brightness(0.96); }}
.macos-btn:active {{ transform: scale(0.97); }}
.macos-btn.primary {{ background: var(--accent); border-color: transparent; color: #FFFFFF; }}
.macos-btn.danger {{ color: var(--danger); }}
.btn-group {{ display: flex; gap: 8px; flex-wrap: wrap; }}

/* Segmented Control */
.segmented {{
  display: inline-flex;
  background: var(--seg-bg);
  border-radius: 7px;
  padding: 2px;
  gap: 2px;
}}
.seg-btn {{
  border: none;
  background: transparent;
  color: var(--text-primary);
  font-size: 12px;
  font-weight: 500;
  padding: 4px 12px;
  border-radius: 5px;
  cursor: pointer;
}}
.seg-btn.active {{
  background: var(--seg-active);
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.14);
  font-weight: 600;
}}

/* Tab Layout Visual Picker */
.layout-row {{ align-items: flex-start; flex-direction: column; gap: 10px; }}
.layout-picker {{ display: flex; gap: 14px; width: 100%; }}
.layout-option {{
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 7px;
  padding: 10px;
  border-radius: 10px;
  border: 2px solid var(--border-hairline);
  background: var(--input-bg);
  color: var(--text-primary);
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
}}
.layout-option.active {{ border-color: var(--accent); }}
.layout-preview {{
  width: 100%;
  height: 44px;
  border-radius: 6px;
  border: 1px solid var(--border-hairline);
  background: var(--bg-window);
  padding: 6px;
  display: flex;
  flex-direction: column;
  gap: 5px;
  justify-content: center;
}}
.lp-bar {{ display: flex; align-items: center; justify-content: center; gap: 5px; }}
.lp-pill {{ width: 58%; height: 9px; border-radius: 4px; background: var(--seg-bg); }}
.lp-tabs {{ display: flex; gap: 4px; }}
.lp-tabs span {{ flex: 1; height: 8px; border-radius: 4px; background: var(--seg-bg); }}
.lp-tab-on {{ background: var(--accent) !important; opacity: 0.75; }}
.lp-compact span {{ flex: 1; height: 11px; border-radius: 4px; background: var(--seg-bg); }}
.lp-pill-sm {{ flex: 2 !important; }}

/* Two-Pane Master-Detail (Websites, Profiles, Extensions) */
.split-pane {{
  display: flex;
  gap: 14px;
  min-height: 410px;
}}
.split-left {{
  width: 225px;
  min-width: 225px;
  background: var(--bg-card-solid);
  border: 1px solid var(--border-hairline);
  border-radius: 10px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}}
.split-left-header {{
  font-size: 11px;
  font-weight: 600;
  color: var(--text-secondary);
  padding: 7px 10px;
  border-bottom: 1px solid var(--border-hairline);
  background: var(--bg-toolbar);
}}
.cat-list {{
  flex: 1;
  overflow-y: auto;
  padding: 4px;
  display: flex;
  flex-direction: column;
  gap: 1px;
}}
.cat-item {{
  display: flex;
  align-items: center;
  gap: 9px;
  width: 100%;
  padding: 6px 8px;
  border: none;
  border-radius: 6px;
  background: transparent;
  color: var(--text-primary);
  font-size: 12.5px;
  font-weight: 500;
  text-align: left;
  cursor: pointer;
}}
.cat-item:hover {{ background: var(--tab-hover); }}
.cat-item.active {{
  background: var(--accent);
  color: #FFFFFF;
}}
.cat-icon {{
  width: 22px;
  height: 22px;
  border-radius: 6px;
  color: #FFFFFF;
  font-size: 12px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}}
.split-left-footer {{
  display: flex;
  border-top: 1px solid var(--border-hairline);
  padding: 4px 6px;
  gap: 4px;
}}
.mini-sq-btn {{
  width: 24px;
  height: 22px;
  border: 1px solid var(--border-hairline);
  border-radius: 5px;
  background: var(--btn-bg);
  color: var(--text-primary);
  font-size: 14px;
  line-height: 1;
  cursor: pointer;
}}
.split-right {{
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 10px;
  background: var(--bg-card);
  border: 1px solid var(--border-hairline);
  border-radius: 10px;
  padding: 14px;
}}
.split-right-desc {{ font-size: 12.5px; font-weight: 500; }}
.ws-table-box {{
  flex: 1;
  background: var(--bg-card-solid);
  border: 1px solid var(--border-hairline);
  border-radius: 8px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}}
.ws-table-head {{
  font-size: 11px;
  font-weight: 600;
  color: var(--text-secondary);
  padding: 6px 12px;
  border-bottom: 1px solid var(--border-hairline);
  background: var(--bg-toolbar);
}}
.ws-domain-row {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 12px;
  border-bottom: 1px solid var(--border-hairline);
}}
.ws-domain-row:last-child {{ border-bottom: none; }}
.ws-dom-left {{ display: flex; align-items: center; gap: 8px; font-weight: 500; }}
.ws-dom-dot {{
  width: 18px;
  height: 18px;
  border-radius: 4px;
  color: #fff;
  font-size: 10px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}}
.ws-footer {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}}
.ws-default-wrap {{ display: flex; align-items: center; gap: 8px; }}
.ws-default-lbl {{ font-size: 12px; color: var(--text-secondary); }}
.inline-check {{ display: flex; align-items: center; gap: 7px; font-size: 12.5px; cursor: pointer; }}

/* Privacy Banner & Passwords & Profiles */
.privacy-banner {{ display: flex; align-items: center; gap: 14px; padding: 14px 16px; }}
.privacy-shield {{
  width: 38px; height: 38px; border-radius: 10px;
  background: rgba(0, 122, 255, 0.14); color: var(--accent);
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}}
.privacy-shield svg {{ width: 22px; height: 22px; }}
.privacy-title {{ font-weight: 600; font-size: 13.5px; }}
.privacy-sub {{ font-size: 12px; color: var(--text-secondary); margin-top: 2px; }}

.card-section-title {{
  font-size: 11px; font-weight: 600; text-transform: uppercase;
  letter-spacing: 0.04em; color: var(--text-secondary); padding: 10px 14px 4px;
}}
.card-section-header {{
  display: flex; align-items: center; justify-content: space-between;
  padding: 9px 14px; border-bottom: 1px solid var(--border-hairline);
}}
.card-section-header .card-section-title {{ padding: 0; }}
.pw-filter {{ min-width: 165px; height: 24px; font-size: 11.5px; }}
.pw-form, .profile-form {{ display: flex; flex-wrap: wrap; gap: 8px; padding: 6px 14px 12px; align-items: center; }}
.pw-form .macos-input {{ flex: 1; min-width: 135px; }}
.profile-form .macos-input {{ flex: 1; min-width: 170px; }}
.pw-item {{
  display: flex; align-items: center; justify-content: space-between;
  gap: 12px; padding: 10px 14px; border-bottom: 1px solid var(--border-hairline);
}}
.pw-item:last-child {{ border-bottom: none; }}
.pw-site {{ font-weight: 600; font-size: 13px; }}
.pw-user {{ font-size: 11.5px; color: var(--text-secondary); }}
.pw-secret {{ font-family: "SF Mono", ui-monospace, Menlo, monospace; font-size: 11.5px; color: var(--text-secondary); margin-right: 4px; }}
.profile-detail {{ padding: 8px 14px 14px; display: flex; align-items: center; justify-content: space-between; gap: 12px; }}
.profile-avatar {{
  width: 34px; height: 34px; border-radius: 50%; color: #fff;
  font-weight: 700; font-size: 14px; display: flex; align-items: center; justify-content: center;
}}
.active-pill {{
  font-size: 11px; font-weight: 600; padding: 3px 9px; border-radius: 999px;
  background: rgba(52, 199, 89, 0.16); color: #248A3D;
}}
html[data-theme="dark"] .active-pill {{ color: #30D158; }}
.color-swatches {{ display: flex; gap: 5px; flex-wrap: wrap; align-items: center; }}
.swatch {{
  width: 19px; height: 19px; border-radius: 50%; border: 2px solid transparent; cursor: pointer;
}}
.swatch.active {{ border-color: var(--text-primary); transform: scale(1.12); }}
.ext-detail {{ display: flex; flex-direction: column; gap: 8px; padding: 4px 2px; }}
.flag-badge {{
  font-size: 10px; font-weight: 600; padding: 2px 6px; border-radius: 4px; margin-left: 6px;
}}
.flag-badge.stable {{ background: rgba(52, 199, 89, 0.16); color: #248A3D; }}
.flag-badge.preview {{ background: rgba(0, 122, 255, 0.15); color: var(--accent); }}
.flag-badge.experimental {{ background: rgba(255, 149, 0, 0.18); color: #C96A00; }}
.empty-state {{ padding: 20px 14px; text-align: center; color: var(--text-secondary); font-size: 12.5px; }}

/* Toast */
.toast {{
  position: fixed; bottom: 18px; right: 22px; padding: 8px 15px; border-radius: 999px;
  background: var(--toast-bg); color: var(--toast-text); font-size: 12px; font-weight: 500;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.22); opacity: 0; transform: translateY(8px);
  pointer-events: none; transition: opacity 0.16s, transform 0.16s; z-index: 100;
}}
.toast.show {{ opacity: 1; transform: translateY(0); }}

/* Tahoe 27 High-Blur Liquid Glass Enhancement */
body {{
  background-image:
    radial-gradient(ellipse at 18% 0%, rgba(10, 132, 255, 0.14), transparent 48%),
    radial-gradient(ellipse at 84% 12%, rgba(94, 92, 230, 0.12), transparent 46%),
    radial-gradient(ellipse at 50% 100%, rgba(48, 209, 88, 0.06), transparent 52%);
  background-attachment: fixed;
}}
.top-bar {{
  backdrop-filter: blur(38px) saturate(210%);
  -webkit-backdrop-filter: blur(38px) saturate(210%);
  box-shadow: inset 0 -0.5px 0 rgba(255, 255, 255, 0.12);
}}
.card {{
  backdrop-filter: blur(32px) saturate(195%);
  -webkit-backdrop-filter: blur(32px) saturate(195%);
  box-shadow: 0 8px 28px rgba(0, 0, 0, 0.14), inset 0 1px 0 rgba(255, 255, 255, 0.14);
}}

/* Custom macOS Tahoe Liquid Glass Dropdown (replaces native Chrome/GTK <select>) */
select.macos-upgraded {{
  display: none !important;
}}
.tahoe-select {{
  position: relative;
  display: inline-flex;
  align-items: center;
  min-width: 158px;
  max-width: 240px;
}}
.tahoe-select-btn {{
  width: 100%;
  display: inline-flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 5px 10px 5px 11px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--control-bg);
  color: var(--text-primary);
  font-family: inherit;
  font-size: 12.5px;
  font-weight: 500;
  cursor: pointer;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.12), 0 1px 2px rgba(0, 0, 0, 0.10);
  transition: background 120ms ease, border-color 120ms ease, box-shadow 120ms ease;
  text-align: left;
}}
.tahoe-select-btn:hover {{
  background: var(--control-hover);
  border-color: rgba(128, 128, 140, 0.40);
}}
.tahoe-select-btn.open {{
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(0, 122, 255, 0.24);
}}
.tahoe-select-label {{
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}}
.tahoe-select-chev {{
  flex-shrink: 0;
  width: 14px;
  height: 14px;
  border-radius: 4px;
  background: rgba(0, 122, 255, 0.16);
  color: var(--accent);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}}
.tahoe-menu {{
  position: fixed;
  z-index: 9999;
  min-width: 180px;
  max-height: 290px;
  overflow-y: auto;
  padding: 5px;
  border-radius: 12px;
  background: rgba(34, 36, 44, 0.78);
  border: 1px solid rgba(255, 255, 255, 0.18);
  box-shadow: 0 18px 46px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.22);
  backdrop-filter: blur(40px) saturate(220%);
  -webkit-backdrop-filter: blur(40px) saturate(220%);
  opacity: 0;
  transform: translateY(-4px) scale(0.97);
  transition: opacity 130ms cubic-bezier(0.22, 1, 0.36, 1), transform 140ms cubic-bezier(0.22, 1, 0.36, 1);
}}
@media (prefers-color-scheme: light) {{
  :root:not([data-theme="dark"]) .tahoe-menu {{
    background: rgba(248, 248, 252, 0.82);
    border: 1px solid rgba(0, 0, 0, 0.10);
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.16), inset 0 1px 0 rgba(255, 255, 255, 0.85);
  }}
}}
.tahoe-menu.is-open {{
  opacity: 1;
  transform: translateY(0) scale(1);
}}
.tahoe-menu-item {{
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  padding: 6px 10px;
  border: none;
  border-radius: 7px;
  background: transparent;
  color: var(--text-primary);
  font-family: inherit;
  font-size: 12.5px;
  font-weight: 500;
  cursor: pointer;
  text-align: left;
  transition: background 90ms ease, color 90ms ease;
}}
.tahoe-menu-item:hover {{
  background: #007AFF;
  color: #FFFFFF;
}}
.tahoe-menu-check {{
  width: 13px;
  font-size: 12px;
  font-weight: 700;
  opacity: 0;
  flex-shrink: 0;
}}
.tahoe-menu-item.selected .tahoe-menu-check {{
  opacity: 1;
}}
</style>
</head>
<body>
<div class="settings-app">
  <header class="top-bar">
    <div class="top-bar-header">
      <div class="win-title" id="win-title">General</div>
      <div class="search-box">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>
        </svg>
        <input type="text" id="settings-search" placeholder="Search Settings…" autocomplete="off">
        <button type="button" class="search-clear" id="search-clear" title="Clear">×</button>
      </div>
    </div>
    <nav class="icon-strip" id="icon-strip">
      {toolbar_html}
    </nav>
  </header>

  <main class="content">
    <div class="content-inner">
      {general_panel}
      {tabs_panel}
      {autofill_panel}
      {passwords_panel}
      {search_panel}
      {security_panel}
      {privacy_panel}
      {websites_panel}
      {profiles_panel}
      {extensions_panel}
      {advanced_panel}
      {developer_panel}
      {flags_panel}
    </div>
  </main>
</div>
<div class="toast" id="toast">Saved</div>

<script>
let passwordsData = {passwords_json};
let profilesData = {profiles_json};
let activeProfile = {json.dumps(active_profile)};
let selectedProfileName = activeProfile;
let selectedProfileColor = "#007AFF";
let websitesMeta = {websites_json};
let sampleDomains = {domains_json};
let selectedWsIndex = 4; // Pop-up Windows default highlight
let activeTab = "general";
let toastTimer = null;

const extensionsData = [
  {{ name: "Content Blocker", version: "27.2", desc: "Built-in declarative tracker and ad blocker with zero visibility into your browsing history.", enabled: true }},
  {{ name: "Safari Reader Engine", version: "27.2", desc: "Extracts clean editorial articles with typography, sepia/dark themes, and table of contents.", enabled: true }},
];

function sendSafari(payload) {{
  try {{
    if (window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.safari) {{
      window.webkit.messageHandlers.safari.postMessage(JSON.stringify(payload));
    }}
  }} catch (e) {{ console.error(e); }}
}}

function showToast(msg) {{
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("show"), 1700);
}}

function setSetting(key, value, label) {{
  sendSafari({{ type: "set_setting", key: key, value: value }});
  showToast(label || "Setting saved");
}}

// Top icon bar switching
document.querySelectorAll(".tab-btn").forEach(btn => {{
  btn.addEventListener("click", () => {{
    const tab = btn.dataset.tab;
    activeTab = tab;
    clearSearchFilter(false);
    document.getElementById("win-title").textContent = btn.querySelector(".nav-label").textContent;
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === tab));
    document.querySelectorAll(".panel").forEach(p => {{
      p.classList.remove("search-mode");
      p.classList.toggle("active", p.dataset.panel === tab);
    }});
  }});
}});

// Bind checkboxes
document.querySelectorAll('input[type="checkbox"][data-setting]').forEach(el => {{
  el.addEventListener("change", () => {{
    setSetting(el.dataset.setting, el.checked);
    if (el.dataset.setting === "show_developer_features") {{
      document.querySelectorAll(".dev-tab").forEach(t => t.classList.toggle("dev-hidden", !el.checked));
    }}
  }});
}});

// Bind selects
document.querySelectorAll('select[data-setting]').forEach(el => {{
  el.addEventListener("change", () => {{
    let val = el.value;
    if (el.dataset.setting === "default_zoom" || el.dataset.setting === "min_font_size") val = parseInt(val, 10);
    setSetting(el.dataset.setting, val);
  }});
}});

// Bind text inputs
document.querySelectorAll('input[type="text"][data-setting]').forEach(el => {{
  el.addEventListener("change", () => setSetting(el.dataset.setting, el.value.trim()));
}});

function setTabLayout(layout) {{
  document.querySelectorAll(".layout-option").forEach(el => el.classList.toggle("active", el.dataset.layout === layout));
  setSetting("tab_layout", layout, "Tab layout: " + (layout === "compact" ? "Compact" : "Separate"));
}}

function setAppearance(val) {{
  document.querySelectorAll("#appearance-seg .seg-btn").forEach(b => b.classList.toggle("active", b.dataset.val === val));
  document.documentElement.dataset.appearance = val;
  if (val === "dark" || val === "light") {{
    document.documentElement.dataset.theme = val;
  }} else {{
    const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    document.documentElement.dataset.theme = prefersDark ? "dark" : "light";
  }}
  setSetting("appearance", val, "Appearance: " + val.charAt(0).toUpperCase() + val.slice(1));
}}

function clearHistoryAction() {{ sendSafari({{ type: "clear_history" }}); showToast("History cleared"); }}
function clearWebsiteDataAction() {{ sendSafari({{ type: "clear_website_data" }}); showToast("Website data cleared"); }}
function resetDefaultsAction() {{ sendSafari({{ type: "reset_defaults" }}); showToast("Settings reset to defaults"); }}

function esc(s) {{
  return String(s || "").replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
}}

// Websites two-pane master-detail
function renderWebsites() {{
  const catList = document.getElementById("websites-cat-list");
  catList.innerHTML = websitesMeta.map((cat, idx) => `
    <button type="button" class="cat-item${{idx === selectedWsIndex ? " active" : ""}}" onclick="selectWsCat(${{idx}})">
      <span class="cat-icon" style="background:${{cat.color}}">${{esc(cat.glyph)}}</span>
      <span>${{esc(cat.label)}}</span>
    </button>
  `).join("");

  const cur = websitesMeta[selectedWsIndex];
  document.getElementById("ws-desc").textContent = cur.desc;

  const sel = document.getElementById("ws-global-select");
  sel.innerHTML = cur.options.map(([v, l]) =>
    `<option value="${{esc(v)}}"${{String(v) === String(cur.value) ? " selected" : ""}}>${{esc(l)}}</option>`
  ).join("");
  sel.onchange = () => {{
    cur.value = sel.value;
    let sendVal = sel.value;
    if (sendVal === "true") sendVal = true;
    else if (sendVal === "false") sendVal = false;
    else if (cur.key === "default_zoom") sendVal = parseInt(sendVal, 10);
    setSetting(cur.key, sendVal, cur.label + " updated");
  }};

  const domList = document.getElementById("ws-domains-list");
  domList.innerHTML = sampleDomains.map(d => `
    <div class="ws-domain-row">
      <div class="ws-dom-left">
        <span class="ws-dom-dot" style="background:${{esc(d.color)}}">${{esc(d.domain.slice(0,1).toUpperCase())}}</span>
        <span>${{esc(d.domain)}}</span>
      </div>
      <div class="select-wrap">
        <select class="macos-select" style="min-width:140px" onchange="showToast('Updated ' + ${{JSON.stringify(d.domain)}})">
          ${{cur.options.map(([v, l]) => `<option value="${{esc(v)}}"${{String(v) === String(cur.value) ? " selected" : ""}}>${{esc(l)}}</option>`).join("")}}
        </select>
      </div>
    </div>
  `).join("");
}}
function selectWsCat(idx) {{ selectedWsIndex = idx; renderWebsites(); }}

// Passwords
function renderPasswords() {{
  const container = document.getElementById("passwords-list");
  const q = (document.getElementById("pw-filter").value || "").trim().toLowerCase();
  const filtered = passwordsData.filter(p => !q || (p.site || "").toLowerCase().includes(q) || (p.username || "").toLowerCase().includes(q));
  if (!filtered.length) {{
    container.innerHTML = '<div class="empty-state">No saved passwords yet. Add one above to store credentials locally.</div>';
    return;
  }}
  container.innerHTML = filtered.map((p, idx) => `
    <div class="pw-item">
      <div><div class="pw-site">${{esc(p.site)}}</div><div class="pw-user">${{esc(p.username)}}</div></div>
      <div class="btn-group" style="align-items:center">
        <span class="pw-secret" id="pw-sec-${{idx}}" data-shown="0">••••••••</span>
        <button type="button" class="macos-btn" onclick="toggleReveal(${{idx}}, ${{JSON.stringify(p.password || "")}})">Show</button>
        <button type="button" class="macos-btn danger" onclick="removePasswordAction(${{JSON.stringify(p.site)}}, ${{JSON.stringify(p.username)}})">Remove</button>
      </div>
    </div>
  `).join("");
}}
function toggleReveal(idx, secret) {{
  const el = document.getElementById("pw-sec-" + idx);
  if (!el) return;
  const shown = el.dataset.shown === "1";
  el.textContent = shown ? "••••••••" : secret;
  el.dataset.shown = shown ? "0" : "1";
}}
function addPasswordAction() {{
  const site = document.getElementById("pw-site").value.trim();
  const username = document.getElementById("pw-user").value.trim();
  const password = document.getElementById("pw-pass").value;
  if (!site || !username) {{ showToast("Enter website and user name"); return; }}
  sendSafari({{ type: "add_password", site, username, password }});
  const ex = passwordsData.find(p => p.site === site && p.username === username);
  if (ex) ex.password = password; else passwordsData.unshift({{ site, username, password }});
  document.getElementById("pw-site").value = "";
  document.getElementById("pw-user").value = "";
  document.getElementById("pw-pass").value = "";
  renderPasswords();
  showToast("Password saved");
}}
function removePasswordAction(site, username) {{
  sendSafari({{ type: "remove_password", site, username }});
  passwordsData = passwordsData.filter(p => !(p.site === site && p.username === username));
  renderPasswords();
  showToast("Password removed");
}}

// Profiles two-pane
document.querySelectorAll("#profile-swatches .swatch").forEach(sw => {{
  sw.addEventListener("click", () => {{
    selectedProfileColor = sw.dataset.color;
    document.querySelectorAll("#profile-swatches .swatch").forEach(x => x.classList.toggle("active", x === sw));
  }});
}});
function renderProfiles() {{
  const list = document.getElementById("profiles-list");
  list.innerHTML = profilesData.map(p => `
    <button type="button" class="cat-item${{p.name === selectedProfileName ? " active" : ""}}" onclick="selectProfile(${{JSON.stringify(p.name)}})">
      <span class="cat-icon" style="background:${{esc(p.color || '#007AFF')}};border-radius:50%">${{esc((p.name || 'P').slice(0,1).toUpperCase())}}</span>
      <span>${{esc(p.name)}}</span>
    </button>
  `).join("");
  const sel = profilesData.find(p => p.name === selectedProfileName) || profilesData[0];
  if (!sel) return;
  const isAct = sel.name === activeProfile;
  document.getElementById("profile-detail").innerHTML = `
    <div style="display:flex;align-items:center;gap:12px">
      <div class="profile-avatar" style="background:${{esc(sel.color || '#007AFF')}}">${{esc(sel.name.slice(0,1).toUpperCase())}}</div>
      <div>
        <div class="pw-site">${{esc(sel.name)}}</div>
        <div class="pw-user">${{isAct ? "Currently active profile" : "Click Switch to activate this profile"}}</div>
      </div>
    </div>
    <div class="btn-group" style="align-items:center">
      ${{isAct ? '<span class="active-pill">Active</span>' : `<button type="button" class="macos-btn primary" onclick="switchProfileAction(${{JSON.stringify(sel.name)}})">Switch</button>`}}
    </div>
  `;
}}
function selectProfile(name) {{ selectedProfileName = name; renderProfiles(); }}
function focusNewProfile() {{ document.getElementById("profile-name").focus(); }}
function addProfileAction() {{
  const input = document.getElementById("profile-name");
  const name = input.value.trim();
  if (!name) {{ showToast("Enter a profile name"); return; }}
  if (profilesData.some(p => p.name.toLowerCase() === name.toLowerCase())) {{ showToast("Profile already exists"); return; }}
  sendSafari({{ type: "add_profile", name, color: selectedProfileColor }});
  profilesData.push({{ name, color: selectedProfileColor, icon: "person" }});
  selectedProfileName = name;
  input.value = "";
  renderProfiles();
  showToast("Profile added");
}}
function switchProfileAction(name) {{
  activeProfile = name;
  sendSafari({{ type: "switch_profile", name }});
  renderProfiles();
  showToast("Switched to " + name);
}}
function removeSelectedProfile() {{
  if (profilesData.length <= 1) {{ showToast("Cannot delete the last profile"); return; }}
  const name = selectedProfileName;
  sendSafari({{ type: "remove_profile", name }});
  profilesData = profilesData.filter(p => p.name !== name);
  if (activeProfile === name && profilesData.length) activeProfile = profilesData[0].name;
  selectedProfileName = profilesData[0].name;
  renderProfiles();
  showToast("Profile removed");
}}

// Extensions detail
function selectExt(idx) {{
  document.querySelectorAll('[data-ext]').forEach(b => b.classList.toggle("active", parseInt(b.dataset.ext, 10) === idx));
  const ext = extensionsData[idx];
  document.getElementById("ext-detail").innerHTML = `
    <div class="pw-site" style="font-size:15px">${{esc(ext.name)}}</div>
    <div class="pw-user">Version ${{esc(ext.version)}}</div>
    <p style="font-size:12.5px;color:var(--text-secondary);line-height:1.45;margin-top:4px">${{esc(ext.desc)}}</p>
    <label class="inline-check" style="margin-top:8px">
      <input type="checkbox" checked onchange="showToast('Extension updated')">
      <span>Allow in Private Browsing</span>
    </label>
  `;
}}

// Live Search
const searchInput = document.getElementById("settings-search");
const searchClear = document.getElementById("search-clear");
function clearSearchFilter(restorePanels = true) {{
  searchInput.value = "";
  searchClear.classList.remove("visible");
  document.querySelectorAll(".setting-row").forEach(r => r.classList.remove("hidden-search"));
  if (restorePanels) {{
    document.querySelectorAll(".panel").forEach(p => {{
      p.classList.remove("search-mode");
      p.classList.toggle("active", p.dataset.panel === activeTab);
    }});
  }}
}}
searchInput.addEventListener("input", () => {{
  const q = searchInput.value.trim().toLowerCase();
  searchClear.classList.toggle("visible", q.length > 0);
  if (!q) {{ clearSearchFilter(true); return; }}
  document.querySelectorAll(".panel").forEach(panel => {{
    let anyMatch = false;
    panel.querySelectorAll(".setting-row[data-search]").forEach(row => {{
      const match = row.dataset.search.includes(q);
      row.classList.toggle("hidden-search", !match);
      if (match) anyMatch = true;
    }});
    panel.classList.remove("active");
    panel.classList.toggle("search-mode", anyMatch);
  }});
}});
searchClear.addEventListener("click", () => clearSearchFilter(true));

renderWebsites();
renderPasswords();
renderProfiles();
selectExt(0);

// Upgrade all native <select> controls to macOS Tahoe Liquid Glass dropdowns
let activeTahoeMenu = null;
let activeTahoeBtn = null;

function closeTahoeMenu() {{
  if (activeTahoeMenu) {{
    activeTahoeMenu.remove();
    activeTahoeMenu = null;
  }}
  if (activeTahoeBtn) {{
    activeTahoeBtn.classList.remove("open");
    activeTahoeBtn = null;
  }}
}}

function upgradeSelects(root = document) {{
  root.querySelectorAll("select:not(.macos-upgraded)").forEach(sel => {{
    sel.classList.add("macos-upgraded");
    const wrap = document.createElement("div");
    wrap.className = "tahoe-select";

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "tahoe-select-btn";

    const lbl = document.createElement("span");
    lbl.className = "tahoe-select-label";
    lbl.textContent = sel.options[sel.selectedIndex]?.textContent || "";

    const chev = document.createElement("span");
    chev.className = "tahoe-select-chev";
    chev.innerHTML = '<svg viewBox="0 0 12 12" width="10" height="10" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 4.5 6 2 9 4.5"/><polyline points="3 7.5 6 10 9 7.5"/></svg>';

    btn.appendChild(lbl);
    btn.appendChild(chev);
    wrap.appendChild(btn);
    sel.parentNode.insertBefore(wrap, sel.nextSibling);

    btn.addEventListener("click", (e) => {{
      e.stopPropagation();
      if (activeTahoeBtn === btn) {{
        closeTahoeMenu();
        return;
      }}
      closeTahoeMenu();
      const menu = document.createElement("div");
      menu.className = "tahoe-menu";

      Array.from(sel.options).forEach((opt, idx) => {{
        const item = document.createElement("button");
        item.type = "button";
        item.className = "tahoe-menu-item" + (idx === sel.selectedIndex ? " selected" : "");
        item.innerHTML = '<span class="tahoe-menu-check">✓</span><span></span>';
        item.querySelector("span:last-child").textContent = opt.textContent;
        item.addEventListener("click", (ev) => {{
          ev.stopPropagation();
          sel.selectedIndex = idx;
          lbl.textContent = opt.textContent;
          sel.dispatchEvent(new Event("change", {{ bubbles: true }}));
          closeTahoeMenu();
        }});
        menu.appendChild(item);
      }});

      document.body.appendChild(menu);
      const rect = btn.getBoundingClientRect();
      const menuW = Math.max(rect.width, 185);
      menu.style.minWidth = menuW + "px";
      const mh = Math.min(menu.scrollHeight, 290);
      let top = rect.bottom + 5;
      if (top + mh > window.innerHeight - 12) {{
        top = Math.max(12, rect.top - mh - 5);
      }}
      let left = rect.left;
      if (left + menuW > window.innerWidth - 12) {{
        left = Math.max(12, window.innerWidth - menuW - 12);
      }}
      menu.style.top = top + "px";
      menu.style.left = left + "px";
      btn.classList.add("open");
      activeTahoeMenu = menu;
      activeTahoeBtn = btn;
      requestAnimationFrame(() => menu.classList.add("is-open"));
    }});
  }});
}}

document.addEventListener("click", closeTahoeMenu);
document.addEventListener("keydown", (e) => {{ if (e.key === "Escape") closeTahoeMenu(); }});
window.addEventListener("resize", closeTahoeMenu);
upgradeSelects();

// Observe dynamic Website rows so newly rendered <select>s are upgraded automatically
const _obs = new MutationObserver(() => upgradeSelects());
_obs.observe(document.body, {{ childList: true, subtree: true }});
</script>
</body>
</html>
"""
