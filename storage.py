"""Persistent storage for Safari Tahoe 27 for Ubuntu.

Manages all macOS Safari 27 settings, favorites, reading list, history,
saved passwords, profiles, website permissions, and privacy report stats.
"""

from __future__ import annotations

import copy
import json
import os
import subprocess
import time
from pathlib import Path

CONFIG_DIR = Path.home() / ".config" / "safari-tahoe"
DATA_DIR = Path.home() / ".local" / "share" / "safari-tahoe"
CACHE_DIR = Path.home() / ".cache" / "safari-tahoe"
STATE_FILE = CONFIG_DIR / "state.json"

DEFAULT_FAVORITES = [
    {"title": "Apple", "url": "https://www.apple.com", "color": "#1d1d1f", "icon": "A"},
    {"title": "iCloud", "url": "https://www.icloud.com", "color": "#007aff", "icon": "☁"},
    {"title": "Google", "url": "https://www.google.com", "color": "#4285f4", "icon": "G"},
    {"title": "YouTube", "url": "https://www.youtube.com", "color": "#ff0000", "icon": "▶"},
    {"title": "GitHub", "url": "https://github.com", "color": "#24292f", "icon": "⌘"},
    {"title": "Wikipedia", "url": "https://www.wikipedia.org", "color": "#636466", "icon": "W"},
    {"title": "Reddit", "url": "https://www.reddit.com", "color": "#ff4500", "icon": "R"},
    {"title": "DuckDuckGo", "url": "https://duckduckgo.com", "color": "#de5833", "icon": "D"},
]

SEARCH_ENGINES = {
    "google": ("Google", "https://www.google.com/search?q={}"),
    "duckduckgo": ("DuckDuckGo", "https://duckduckgo.com/?q={}"),
    "bing": ("Bing", "https://www.bing.com/search?q={}"),
    "yahoo": ("Yahoo", "https://search.yahoo.com/search?p={}"),
    "ecosia": ("Ecosia", "https://www.ecosia.org/search?q={}"),
}

DEFAULT_SETTINGS = {
    # General
    "safari_opens_with": "A new window",
    "new_window_opens_with": "Start Page",
    "new_tab_opens_with": "Start Page",
    "homepage": "https://www.apple.com",
    "remove_history_items": "After one year",
    "download_location": "~/Downloads",
    "remove_downloads": "After one day",
    "open_safe_files": True,
    # Tabs
    "tab_layout": "separate",  # "separate" or "compact"
    "always_show_titles": True,
    "auto_close_tabs": "Manually",
    "open_pages_in_tabs": "Automatically",
    "cmd_click_opens_tab": True,
    "make_new_tab_active": True,
    "cmd_1_to_9_tabs": True,
    # AutoFill
    "autofill_contacts": True,
    "autofill_passwords": True,
    "autofill_credit_cards": True,
    "autofill_other_forms": True,
    # Search
    "search_engine": "google",
    "private_search_engine": "same",
    "search_suggestions": True,
    "safari_suggestions": True,
    "quick_website_search": True,
    "preload_top_hit": True,
    "show_favorites_under_search": True,
    # Security
    "fraudulent_warning": True,
    "enable_javascript": True,
    # Privacy
    "itp_enabled": True,
    "hide_ip_trackers": True,
    "block_all_cookies": False,
    "require_auth_private": False,
    "apple_pay_check": True,
    # Websites
    "default_zoom": 100,
    "reader_auto": False,
    "content_blockers": True,
    "autoplay": "Stop Media with Sound",
    "popups": "Block and Notify",
    "downloads_perm": "Ask",
    "camera": "Ask",
    "microphone": "Ask",
    "screen_sharing": "Ask",
    "location": "Ask",
    "notifications_ask": True,
    # Profiles
    "active_profile": "Personal",
    # Extensions
    "share_extensions": True,
    # Advanced
    "show_full_url": False,
    "min_font_size": 0,
    "press_tab_highlight": False,
    "offline_reading_list": True,
    "default_encoding": "Unicode (UTF-8)",
    "advanced_fingerprinting": "in Private Browsing",
    "pcm_enabled": True,
    "show_developer_features": False,
    "hardware_acceleration": True,
    "adaptive_toolbar_color": True,
    "appearance": "auto",  # "auto", "light", "dark"
    # Developer
    "dev_allow_unsigned_ext": False,
    "dev_disable_local_file": False,
    "dev_disable_cors": False,
    "dev_disable_site_hacks": False,
    # Start Page toggles
    "sp_sync_all_devices": True,
    "sp_favorites": True,
    "sp_frequently_visited": True,
    "sp_privacy_report": True,
    "sp_reading_list": True,
    "sp_recently_closed": True,
    "sp_shared_with_you": False,
    "sp_icloud_tabs": False,
    "sp_background": True,
    "wallpaper": "tahoe_glass",  # "tahoe_glass", "tahoe_dusk", "minimal"
}

DEFAULT_PROFILES = [
    {"name": "Personal", "color": "#007aff", "icon": "person"},
    {"name": "Work", "color": "#5856d6", "icon": "briefcase"},
]

DEFAULT_STATE = {
    "settings": DEFAULT_SETTINGS,
    "favorites": DEFAULT_FAVORITES,
    "reading_list": [],
    "history": [],
    "passwords": [],
    "profiles": DEFAULT_PROFILES,
    "website_permissions": {},
    "privacy_stats": {
        "trackers_prevented": 14,
        "sites_protected": 6,
    },
}


def detect_system_theme() -> str:
    """Detect Ubuntu / GNOME dark or light color scheme."""
    try:
        out = subprocess.check_output(
            ["gsettings", "get", "org.gnome.desktop.interface", "color-scheme"],
            stderr=subprocess.DEVNULL,
            timeout=1.0,
        ).decode("utf-8", errors="ignore").strip().lower()
        if "dark" in out:
            return "dark"
        if "light" in out or "default" in out:
            return "light"
    except Exception:
        pass
    try:
        out = subprocess.check_output(
            ["gsettings", "get", "org.gnome.desktop.interface", "gtk-theme"],
            stderr=subprocess.DEVNULL,
            timeout=1.0,
        ).decode("utf-8", errors="ignore").strip().lower()
        if "dark" in out:
            return "dark"
    except Exception:
        pass
    return "light"


class SafariStorage:
    """Persistent JSON-backed storage for Safari Tahoe 27."""

    def __init__(self, state_file: Path | None = None):
        self.state_file = Path(state_file) if state_file else STATE_FILE
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        self.state = self._load()

    def _load(self) -> dict:
        merged = copy.deepcopy(DEFAULT_STATE)
        if self.state_file.exists():
            try:
                with open(self.state_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    for key in merged:
                        if key in data:
                            if isinstance(merged[key], dict) and isinstance(data[key], dict):
                                merged[key].update(data[key])
                            elif type(merged[key]) is type(data[key]):
                                merged[key] = data[key]
            except Exception:
                pass
        # Ensure active profile exists in profiles list
        profile_names = [p.get("name") for p in merged["profiles"] if isinstance(p, dict)]
        if not profile_names:
            merged["profiles"] = copy.deepcopy(DEFAULT_PROFILES)
            profile_names = [p["name"] for p in merged["profiles"]]
        if merged["settings"].get("active_profile") not in profile_names:
            merged["settings"]["active_profile"] = profile_names[0]
        return merged

    def save(self) -> None:
        try:
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.state_file.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.state, f, indent=2, ensure_ascii=False)
            os.replace(tmp, self.state_file)
        except Exception:
            pass

    # --- Properties ---

    @property
    def settings(self) -> dict:
        return self.state["settings"]

    @property
    def favorites(self) -> list:
        return self.state["favorites"]

    @property
    def reading_list(self) -> list:
        return self.state["reading_list"]

    @property
    def history(self) -> list:
        return self.state["history"]

    @property
    def passwords(self) -> list:
        return self.state["passwords"]

    @property
    def profiles(self) -> list:
        return self.state["profiles"]

    @property
    def website_permissions(self) -> dict:
        return self.state["website_permissions"]

    @property
    def privacy_stats(self) -> dict:
        return self.state["privacy_stats"]

    @property
    def effective_theme(self) -> str:
        appearance = str(self.settings.get("appearance", "auto")).lower()
        if appearance in ("light", "dark"):
            return appearance
        return detect_system_theme()

    def get_effective_theme(self) -> str:
        return self.effective_theme

    # --- Settings ---

    def set_setting(self, key: str, value) -> None:
        if key == "default_zoom":
            try:
                value = int(value)
            except (TypeError, ValueError):
                value = 100
        elif key == "min_font_size":
            try:
                value = int(value)
            except (TypeError, ValueError):
                value = 0
        self.state["settings"][key] = value
        self.save()

    def reset_settings(self) -> None:
        self.state["settings"] = copy.deepcopy(DEFAULT_SETTINGS)
        self.save()

    def get_search_url(self, query: str) -> str:
        from urllib.parse import quote_plus

        engine_key = self.settings.get("search_engine", "google")
        _, template = SEARCH_ENGINES.get(engine_key, SEARCH_ENGINES["google"])
        return template.format(quote_plus(query))

    # --- History ---

    def add_history(self, title: str, url: str) -> None:
        if not url or url.startswith(("safari://", "about:", "data:", "javascript:")):
            return
        now = int(time.time())
        if self.state["history"] and self.state["history"][0].get("url") == url:
            self.state["history"][0]["title"] = title or url
            self.state["history"][0]["ts"] = now
        else:
            self.state["history"].insert(0, {"title": title or url, "url": url, "ts": now})
            self.state["history"] = self.state["history"][:1000]
        self.save()

    def remove_history_item(self, url: str, ts: int | None = None) -> None:
        if ts is not None:
            self.state["history"] = [
                h for h in self.state["history"]
                if not (h.get("url") == url and h.get("ts") == ts)
            ]
        else:
            self.state["history"] = [h for h in self.state["history"] if h.get("url") != url]
        self.save()

    def clear_history(self) -> None:
        self.state["history"] = []
        self.save()

    # --- Favorites ---

    def add_favorite(self, title: str, url: str) -> None:
        url = (url or "").strip()
        if not url or url.startswith(("safari://", "about:", "data:")):
            return
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        if any(f.get("url") == url for f in self.state["favorites"]):
            return
        palette = ["#007aff", "#34c759", "#ff9500", "#af52de", "#ff2d55", "#5856d6", "#00c7be"]
        color = palette[len(self.state["favorites"]) % len(palette)]
        clean_title = (title or url).strip()
        icon = clean_title[:1].upper() or "★"
        self.state["favorites"].append(
            {"title": clean_title, "url": url, "color": color, "icon": icon}
        )
        self.save()

    def remove_favorite(self, url: str) -> None:
        self.state["favorites"] = [f for f in self.state["favorites"] if f.get("url") != url]
        self.save()

    # --- Reading List ---

    def add_reading_list(self, title: str, url: str) -> None:
        url = (url or "").strip()
        if not url or url.startswith(("safari://", "about:", "data:")):
            return
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        if any(r.get("url") == url for r in self.state["reading_list"]):
            return
        self.state["reading_list"].insert(
            0, {"title": (title or url).strip(), "url": url, "ts": int(time.time())}
        )
        self.save()

    def remove_reading_list(self, url: str) -> None:
        self.state["reading_list"] = [r for r in self.state["reading_list"] if r.get("url") != url]
        self.save()

    # --- Passwords ---

    def add_password(self, site: str, username: str, password: str) -> None:
        site = (site or "").strip()
        username = (username or "").strip()
        if not site or not username:
            return
        # Update existing entry if same site + username
        for entry in self.state["passwords"]:
            if entry.get("site") == site and entry.get("username") == username:
                entry["password"] = password
                entry["updated_ts"] = int(time.time())
                self.save()
                return
        self.state["passwords"].insert(
            0,
            {
                "site": site,
                "username": username,
                "password": password,
                "updated_ts": int(time.time()),
            },
        )
        self.save()

    def remove_password(self, site: str, username: str) -> None:
        self.state["passwords"] = [
            p
            for p in self.state["passwords"]
            if not (p.get("site") == site and p.get("username") == username)
        ]
        self.save()

    # --- Profiles ---

    def add_profile(self, name: str, color: str = "#007aff", icon: str = "person") -> bool:
        name = (name or "").strip()
        if not name:
            return False
        if any(p.get("name", "").lower() == name.lower() for p in self.state["profiles"]):
            return False
        self.state["profiles"].append({"name": name, "color": color or "#007aff", "icon": icon or "person"})
        self.save()
        return True

    def switch_profile(self, name: str) -> bool:
        if any(p.get("name") == name for p in self.state["profiles"]):
            self.state["settings"]["active_profile"] = name
            self.save()
            return True
        return False

    def remove_profile(self, name: str) -> bool:
        if len(self.state["profiles"]) <= 1:
            return False
        new_profiles = [p for p in self.state["profiles"] if p.get("name") != name]
        if len(new_profiles) == len(self.state["profiles"]):
            return False
        self.state["profiles"] = new_profiles
        if self.state["settings"].get("active_profile") == name:
            self.state["settings"]["active_profile"] = new_profiles[0]["name"]
        self.save()
        return True

    # --- Website Permissions ---

    def set_website_permission(self, domain: str, key: str, value) -> None:
        domain = (domain or "").strip().lower()
        if not domain:
            return
        perms = self.state["website_permissions"].setdefault(domain, {})
        perms[key] = value
        self.save()

    # --- Privacy Stats ---

    def record_tracker_blocked(self, count: int = 1, sites: int = 0) -> None:
        self.state["privacy_stats"]["trackers_prevented"] = (
            self.state["privacy_stats"].get("trackers_prevented", 0) + count
        )
        if sites:
            self.state["privacy_stats"]["sites_protected"] = (
                self.state["privacy_stats"].get("sites_protected", 0) + sites
            )
        self.save()

    # --- Queries ---

    def get_frequently_visited(self, limit: int = 6) -> list[dict]:
        counts: dict[str, int] = {}
        titles: dict[str, str] = {}
        for item in self.state["history"]:
            u = item.get("url", "")
            if not u:
                continue
            counts[u] = counts.get(u, 0) + 1
            if u not in titles:
                titles[u] = item.get("title", u)
        ranked = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:limit]
        return [{"url": u, "title": titles[u], "visits": c} for u, c in ranked]

    def search_suggestions(self, query: str, limit: int = 8) -> list[tuple[str, str, str]]:
        q = (query or "").strip().lower()
        if not q:
            return []
        results: list[tuple[str, str, str]] = []
        seen: set[str] = set()
        for fav in self.state["favorites"]:
            if q in fav.get("title", "").lower() or q in fav.get("url", "").lower():
                if fav["url"] not in seen:
                    seen.add(fav["url"])
                    results.append(("Favorite", fav["title"], fav["url"]))
        for item in self.state["history"]:
            if q in item.get("title", "").lower() or q in item.get("url", "").lower():
                if item["url"] not in seen:
                    seen.add(item["url"])
                    results.append(("History", item["title"], item["url"]))
                    if len(results) >= limit:
                        break
        return results[:limit]
