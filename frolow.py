import base64
import hashlib
import html
import io
import json
import math
import mimetypes
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import webbrowser
from datetime import datetime, timezone
from pathlib import Path

import psutil
import pystray
import webview
from PIL import Image

VERSION = "2.1.0"
REPO = "thefrolow/Frolow-client"
SETUP_NAME = "FrolowSetup.exe"
LOGO = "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"
APPDATA = Path(os.getenv("APPDATA", str(Path.home())))
PROGRAMDATA = Path(os.getenv("PROGRAMDATA", r"C:\ProgramData"))
CONFIG = APPDATA / "FrolowClient" / "config.json"
ACHIEVEMENTS = CONFIG.parent / "achievements.json"
GIVEAWAYS = CONFIG.parent / "giveaways.json"
LOCK = threading.RLock()
IMAGES = ("Картинки (*.png;*.jpg;*.jpeg;*.webp)",)
STEAM_CDN = "https://cdn.cloudflare.steamstatic.com/steam/apps"
STEAM_ID_BASE = 76561197960265728
SKIP = r"Redistributable|Proton|Steam Linux Runtime|SteamVR"
PORT = 47654
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
DEFAULTS = {"custom": [], "favorites": [], "hidden": [], "accent": "#ffffff", "covers": {}, "names": {},
            "playtime": {}, "owned": [], "steam_key": "", "snow": True, "tile": 132,
            "minimize_on_launch": False, "only_installed": False, "welcomed": False,
            "deal_sort": "best", "deal_min": 0, "wish_alert_min": 30, "sort": "name", "last_played": {}, "wishlist": {},
            "pattern": "topo", "pattern_op": 9, "drift": True, "effect": "", "bg_image": "", "bg_dim": 70}


# ---------- настройки ----------
def load_config():
    cfg = json.loads(json.dumps(DEFAULTS))
    try:
        cfg.update(json.loads(CONFIG.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        pass
    return cfg


SETTINGS = ("accent", "tile", "minimize_on_launch", "only_installed", "welcomed", "steam_key",
            "deal_sort", "deal_min", "wish_alert_min", "sort", "pattern", "pattern_op", "drift", "effect", "bg_dim")


def save_config(cfg):
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    temp = CONFIG.with_suffix(".tmp")
    temp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(CONFIG)


def update(change):
    with LOCK:
        cfg = load_config()
        change(cfg)
        save_config(cfg)


def read(path):
    return path.read_text(encoding="utf-8", errors="ignore")


# ---------- Steam ----------
def registry(key, name):
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as handle:
            return winreg.QueryValueEx(handle, name)[0]
    except (ImportError, OSError):
        return None


def steam_path():
    value = registry(r"Software\Valve\Steam", "SteamPath")
    return Path(value) if value else None


def parse_vdf(text):
    """Формат Valve в словарь, ключи в нижнем регистре."""
    root, stack, key = {}, [], None
    node = root
    for quoted, brace in re.findall(r'"((?:\\.|[^"\\])*)"|([{}])', text):
        if brace == "{":
            stack.append(node)
            node = node.setdefault(key or "", {})
            key = None
        elif brace == "}":
            node = stack.pop() if stack else root
            key = None
        elif key is None:
            key = quoted.lower()
        else:
            node[key] = quoted.replace("\\\\", "\\")
            key = None
    return root


def steam_id():
    account = registry(r"Software\Valve\Steam\ActiveProcess", "ActiveUser")
    if account:
        return str(STEAM_ID_BASE + account)
    root = steam_path()
    if not root:
        return ""
    try:
        users = parse_vdf(read(root / "config" / "loginusers.vdf")).get("users", {})
    except OSError:
        return ""
    for sid, info in users.items():
        if info.get("mostrecent") == "1":
            return sid
    return next(iter(users), "")


def steam_stats():
    """Время в игре (секунды) и последний запуск из локальных файлов Steam."""
    root, sid = steam_path(), steam_id()
    if not root or not sid:
        return {}, {}
    try:
        data = parse_vdf(read(root / "userdata" / str(int(sid) - STEAM_ID_BASE) / "config" / "localconfig.vdf"))
        apps = data["userlocalconfigstore"]["software"]["valve"]["steam"]["apps"]
    except (OSError, KeyError, ValueError):
        return {}, {}
    def numbers(field, factor):
        return {appid: int(v[field]) * factor for appid, v in apps.items()
                if isinstance(v, dict) and str(v.get(field, "")).isdigit()}
    return numbers("playtime", 60), numbers("lastplayed", 1)


def steam_game(appid, name, installed, folder=""):
    action = "rungameid" if installed else "install"
    return {"id": f"steam:{appid}", "name": name, "source": "Steam", "installed": installed,
            "target": f"steam://{action}/{appid}", "folder": folder,
            "cover": f"{STEAM_CDN}/{appid}/library_600x900.jpg"}


def scan_steam():
    root = steam_path()
    if not root:
        return []
    libs = {os.path.normcase(os.path.normpath(root)): root}
    try:
        for raw in re.findall(r'"path"\s+"([^"]+)"', read(root / "steamapps" / "libraryfolders.vdf")):
            p = Path(raw.replace("\\\\", "\\"))
            libs[os.path.normcase(os.path.normpath(p))] = p
    except OSError:
        pass
    games = []
    for lib in libs.values():
        for manifest in (lib / "steamapps").glob("appmanifest_*.acf"):
            try:
                state = parse_vdf(read(manifest)).get("appstate", {})
            except OSError:
                continue
            appid, name, folder = state.get("appid"), state.get("name"), state.get("installdir")
            if appid and name and not re.search(SKIP, name):
                games.append(steam_game(appid, name, True,
                                        str(lib / "steamapps" / "common" / folder) if folder else ""))
    return games


def fetch(url, method="GET", timeout=8):
    request = urllib.request.Request(url, method=method, headers={"User-Agent": "FrolowClient"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def fetch_owned(key, sid):
    query = urllib.parse.urlencode({"key": key, "steamid": sid, "include_appinfo": 1,
                                    "include_played_free_games": 1, "format": "json"})
    data = json.loads(fetch(f"https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/?{query}"))
    return [{"appid": str(g["appid"]), "name": g["name"], "seconds": g.get("playtime_forever", 0) * 60}
            for g in data["response"].get("games", []) if g.get("name") and not re.search(SKIP, g["name"])]


def achievement_games(cfg):
    games = {str(g["appid"]): g["name"] for g in cfg["owned"]}
    games.update({g["id"].split(":", 1)[1]: g["name"] for g in scan_steam()})
    return games


def fetch_achievements(key, sid, appid, game_name):
    params = {"key": key, "appid": appid, "l": "russian"}
    schema_url = "https://api.steampowered.com/ISteamUserStats/GetSchemaForGame/v2/?"
    schema = json.loads(fetch(schema_url + urllib.parse.urlencode(params)))
    definitions = ((schema.get("game") or {}).get("availableGameStats") or {}).get("achievements") or []
    if not definitions:
        return {"name": game_name, "items": [], "status": "empty", "updated": time.time()}
    params["steamid"] = sid
    player_url = "https://api.steampowered.com/ISteamUserStats/GetPlayerAchievements/v1/?"
    player = json.loads(fetch(player_url + urllib.parse.urlencode(params))).get("playerstats") or {}
    if not player.get("success"):
        raise ValueError(player.get("error") or "Достижения недоступны. Проверь приватность профиля Steam")
    progress = {a["apiname"]: a for a in player.get("achievements", []) if a.get("apiname")}
    items = []
    for definition in definitions:
        code = definition.get("name", "")
        if not code:
            continue
        state = progress.get(code, {})
        unlocked = bool(state.get("achieved"))
        hidden = bool(definition.get("hidden")) and not unlocked
        items.append({"id": code, "name": "Скрытое достижение" if hidden else definition.get("displayName") or code,
                      "description": "Откроется после получения" if hidden else definition.get("description", ""),
                      "icon": definition.get("icon" if unlocked else "icongray", ""),
                      "unlocked": unlocked, "time": int(state.get("unlocktime") or 0) if unlocked else 0})
    return {"name": game_name, "items": items, "status": "ok", "updated": time.time()}


# ---------- скидки Steam ----------
def parse_deals(page):
    """Разбирает HTML выдачи поиска Steam. Строки без скидки и наборы пропускаются."""
    deals = []
    for row in re.split(r'(?=<a\s[^>]*search_result_row)', page):
        appid = re.search(r'data-ds-appid="(\d+)"', row)
        title = re.search(r'<span class="title">(.*?)</span>', row, re.S)
        discount = re.search(r'data-discount="(\d+)"', row)
        price = re.search(r'data-price-final="(\d+)"', row)
        if not (appid and title and discount and price) or not int(discount[1]):
            continue
        old = re.search(r'class="discount_original_price">(.*?)<', row, re.S)
        new = re.search(r'class="discount_final_price[^"]*">(.*?)<', row, re.S)
        image = re.search(r'<img src="([^"]+)"', row)
        review = re.search(r'data-tooltip-html="([^"]*)"', row)
        stats = re.search(r'(\d+)% of the ([\d,]+)', html.unescape(review[1])) if review else None
        deals.append({
            "appid": appid[1], "name": html.unescape(title[1]).strip(),
            "discount": int(discount[1]), "price": int(price[1]),
            "old": html.unescape(old[1]).strip() if old else "",
            "new": html.unescape(new[1]).strip() if new else "",
            "rating": int(stats[1]) if stats else 0,
            "reviews": int(stats[2].replace(",", "")) if stats else 0,
            "cover": f"{STEAM_CDN}/{appid[1]}/library_600x900.jpg",
            "fallback": html.unescape(image[1]) if image else "",
        })
    return deals


def deal_score(deal):
    """Чем больше скидка, выше оценки и больше отзывов, тем выше игра."""
    return deal["discount"] / 100 * (deal["rating"] / 100) ** 2 * math.log10(deal["reviews"] + 10)


def fetch_deals():
    found = {}
    for start in (0, 100, 200):
        query = urllib.parse.urlencode({"specials": 1, "filter": "topsellers", "category1": 998, "cc": "ru",
                                        "l": "english", "start": start, "count": 100, "infinite": 1, "json": 1})
        try:
            data = json.loads(fetch(f"https://store.steampowered.com/search/results/?{query}"))
            page = parse_deals(data["results_html"])
        except (OSError, ValueError, KeyError, TypeError):
            if found:
                break  # что успели получить, то и показываем
            raise
        for deal in page:
            found.setdefault(deal["appid"], deal)
    # порядок выдачи Steam = популярность
    deals = [dict(d, rank=i) for i, d in enumerate(found.values())]
    for d in deals:
        d["score"] = deal_score(d)
    return sorted(deals, key=lambda d: -d["score"])


# ---------- список желаемого ----------
def wish_deal(appid, name, price, rank=0):
    """Карточка для списка желаемого. price может быть пустым: цены нет в регионе."""
    price = price or {}
    discount = price.get("discount_percent", 0)
    return {"appid": appid, "name": name, "discount": discount, "price": price.get("final", 0),
            "old": price.get("initial_formatted", "") if discount else "",
            "new": price.get("final_formatted", ""), "rating": 0, "reviews": 0, "rank": rank, "score": discount,
            "cover": f"{STEAM_CDN}/{appid}/library_600x900.jpg", "fallback": f"{STEAM_CDN}/{appid}/header.jpg"}


def fetch_prices(appids):
    prices = {}
    for i in range(0, len(appids), 50):
        query = urllib.parse.urlencode({"appids": ",".join(appids[i:i + 50]), "cc": "ru",
                                        "filters": "price_overview"})
        data = json.loads(fetch(f"https://store.steampowered.com/api/appdetails?{query}"))
        for appid, item in data.items():
            info = item.get("data") if item.get("success") else None
            if isinstance(info, dict) and info.get("price_overview"):
                prices[appid] = info["price_overview"]
    return prices


def price_drops(wishlist, prices, min_discount=30):
    """Учитывает порог скидки и возвращает игры, о новой цене которых пора сообщить."""
    drops = []
    for appid, wish in wishlist.items():
        price = prices.get(appid)
        if not price:
            continue
        if int(price.get("discount_percent") or 0) < max(1, min_discount):
            wish.pop("notified", None)
        elif wish.get("notified") is None or price["final"] < wish["notified"]:
            wish["notified"] = price["final"]
            drops.append(wish_deal(appid, wish["name"], price))
    return drops


# ---------- обновления ----------
def version_tuple(text):
    parts = [int(n) for n in re.findall(r"\d+", text)[:3]]
    return tuple(parts + [0] * (3 - len(parts)))


def latest_release():
    """Данные о новой версии или None, если обновляться не на что."""
    try:
        data = json.loads(fetch(f"https://api.github.com/repos/{REPO}/releases/latest"))
    except urllib.error.HTTPError as e:
        if e.code == 404:  # релизов ещё нет
            return None
        raise
    version = data["tag_name"].lstrip("vV")
    if version_tuple(version) <= version_tuple(VERSION):
        return None
    for asset in data.get("assets", []):
        if asset.get("name") == SETUP_NAME and asset["browser_download_url"].startswith("https://github.com/"):
            return {"version": version, "url": asset["browser_download_url"],
                    "size": asset.get("size", 0), "digest": asset.get("digest") or ""}
    return None


def download_setup(release, progress=None):
    path = Path(tempfile.mkdtemp(prefix="frolow-")) / SETUP_NAME
    request = urllib.request.Request(release["url"], headers={"User-Agent": "FrolowClient"})
    size, digest = 0, hashlib.sha256()
    try:
        with urllib.request.urlopen(request, timeout=60) as response, path.open("wb") as target:
            while chunk := response.read(1024 * 1024):
                target.write(chunk)
                digest.update(chunk)
                size += len(chunk)
                if progress and release["size"]:
                    progress(min(100, int(size * 100 / release["size"])))
        if release["size"] and size != release["size"]:
            raise ValueError("файл скачался не полностью")
        if release["digest"].startswith("sha256:") and digest.hexdigest() != release["digest"][7:]:
            raise ValueError("контрольная сумма не совпала")
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return path


# ---------- Epic ----------
def epic_catalog():
    path = PROGRAMDATA / "Epic/EpicGamesLauncher/Data/Catalog/catcache.bin"
    try:
        return {item["id"]: item for item in json.loads(base64.b64decode(path.read_bytes()))}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def epic_cover(item):
    images = {i.get("type"): i.get("url", "") for i in item.get("keyImages", [])}
    return images.get("DieselGameBoxTall") or images.get("DieselGameBox") or ""


def scan_epic():
    catalog, games, seen = epic_catalog(), [], set()
    for manifest in (PROGRAMDATA / "Epic/EpicGamesLauncher/Data/Manifests").glob("*.item"):
        try:
            data = json.loads(read(manifest))
            app, name = data["AppName"], data["DisplayName"]
        except (OSError, ValueError, KeyError):
            continue
        if "games" not in data.get("AppCategories", ["games"]):
            continue
        seen.add(app)
        games.append({
            "id": f"epic:{app}", "name": name, "source": "Epic", "installed": True,
            "target": f"com.epicgames.launcher://apps/{app}?action=launch&silent=true",
            "folder": data.get("InstallLocation", ""),
            "cover": epic_cover(catalog.get(data.get("CatalogItemId"), {})),
        })
    for item in catalog.values():
        releases = [r for r in item.get("releaseInfo", []) if "Windows" in r.get("platform", [])]
        is_game = any(c.get("path") == "games" for c in item.get("categories", []))
        if not releases or not is_game or item.get("mainGameItem"):
            continue
        app = releases[-1].get("appId")
        if not app or app in seen:
            continue
        seen.add(app)
        full = urllib.parse.quote(f"{item.get('namespace', '')}:{item['id']}:{app}", safe="")
        games.append({"id": f"epic:{app}", "name": item.get("title", app), "source": "Epic", "installed": False,
                      "target": f"com.epicgames.launcher://apps/{full}?action=install",
                      "folder": "", "cover": epic_cover(item)})
    return games


# ---------- обложки ----------
def normalize(name):
    return "".join(re.sub(r"[\W_]+", " ", name.lower()).split())


def best_match(name, items):
    """Только уверенное совпадение: лучше без картинки, чем с чужой."""
    wanted = normalize(name)
    extra = r"((goty|gameoftheyear|definitive|complete|enhanced|deluxe|ultimate)(edition)?)?"
    for item in sorted(items, key=lambda i: normalize(i["name"]) != wanted):
        found = normalize(item["name"])
        if wanted and (found == wanted or len(wanted) >= 6 and found.startswith(wanted)
                       and re.fullmatch(extra, found[len(wanted):])):
            return item
    return None


def search_cover(game_id, name):
    """Ссылка на обложку, "" если игры нет, None если не получилось проверить."""
    try:
        if game_id.lower().startswith("steam:"):
            appid, fallback = game_id.split(":")[1], ""
        else:
            query = urllib.parse.urlencode({"term": name, "l": "english", "cc": "us"})
            found = json.loads(fetch(f"https://store.steampowered.com/api/storesearch/?{query}"))
            item = best_match(name, found.get("items", []))
            if not item:
                return ""
            appid, fallback = str(item["id"]), item.get("tiny_image", "")
        cover = f"{STEAM_CDN}/{appid}/library_600x900.jpg"
        try:
            fetch(cover, "HEAD")
            return cover
        except OSError:
            details = json.loads(fetch(f"https://store.steampowered.com/api/appdetails?appids={appid}"))
            return details.get(appid, {}).get("data", {}).get("header_image", "") or fallback
    except (OSError, ValueError, KeyError):
        return None


def data_uri(path):
    try:
        kind = mimetypes.guess_type(path)[0] or "image/png"
        return f"data:{kind};base64,{base64.b64encode(Path(path).read_bytes()).decode()}"
    except OSError:
        return ""


# ---------- Windows: ярлыки, автозапуск, процессы ----------
def powershell(script, **env):
    result = subprocess.run(["powershell", "-NoProfile", "-Command", script], env={**os.environ, **env},
                            capture_output=True, text=True, creationflags=NO_WINDOW, timeout=20)
    return result.stdout.strip()


def resolve_shortcut(path):
    if not path.lower().endswith(".lnk"):
        return path if path.lower().endswith(".exe") else ""
    try:
        return powershell("(New-Object -ComObject WScript.Shell).CreateShortcut($env:LNK).TargetPath", LNK=path)
    except (OSError, subprocess.SubprocessError):
        return ""


def desktop_shortcut(exe):
    powershell("$s=(New-Object -ComObject WScript.Shell).CreateShortcut("
               "[Environment]::GetFolderPath('Desktop')+'\\FROLOW.lnk');$s.TargetPath=$env:EXE;$s.Save()", EXE=exe)


def autostart(enable=None, exe=None):
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run",
                            0, winreg.KEY_READ | winreg.KEY_WRITE) as key:
            if enable:
                command = f'"{exe or sys.executable}"'
                winreg.SetValueEx(key, "FrolowClient", 0, winreg.REG_SZ, command)
            elif enable is False:
                winreg.DeleteValue(key, "FrolowClient")
            winreg.QueryValueEx(key, "FrolowClient")
            return True
    except (ImportError, OSError):
        return False


def running_games(games):
    paths = []
    for proc in psutil.process_iter(["exe"]):
        if proc.info["exe"]:
            paths.append(os.path.normcase(proc.info["exe"]))
    active = []
    for g in games:
        if not g.get("installed", True):
            continue
        if g["source"] == "Steam":
            if registry(rf"Software\Valve\Steam\Apps\{g['id'].split(':')[1]}", "Running") == 1:
                active.append(g["id"])
        elif g["source"] == "Epic" and g.get("folder"):
            prefix = os.path.join(os.path.normcase(os.path.normpath(g["folder"])), "")
            if any(p.startswith(prefix) for p in paths):
                active.append(g["id"])
        elif g.get("exe") and os.path.normcase(os.path.normpath(g["exe"])) in paths:
            active.append(g["id"])
    return active


# ---------- интерфейс <-> Python ----------
def giveaway_entry(raw):
    if str(raw.get("type", "")).lower() != "game":
        return None
    platforms = str(raw.get("platforms", "")).lower()
    store = next((name for marker, name in (("epic games store", "Epic"),
                                            ("steam", "Steam"), ("gog", "GOG"))
                  if marker in platforms), None)
    if not store:
        return None
    link = str(raw.get("open_giveaway_url") or raw.get("open_giveaway") or "")
    if not link.startswith("https://www.gamerpower.com/open/"):
        return None
    try:
        end = datetime.fromisoformat(str(raw.get("end_date", ""))).replace(tzinfo=timezone.utc).timestamp()
    except ValueError:
        end = 0
    name = re.sub(r"\s*\((?:Epic Games|Steam|GOG)\) Giveaway$", "", str(raw.get("title", "")), flags=re.I)
    return {"id": str(raw["id"]), "name": name, "store": store, "end": end,
            "cover": raw.get("image") or raw.get("thumbnail") or "",
            "url": link, "source": raw.get("gamerpower_url") or "https://www.gamerpower.com/",
            "popularity": max(0, int(raw.get("users") or 0))}


class Api:
    def __init__(self):
        self._window = None
        self._games = {}
        self._maximized = False
        self._quitting = False
        self._tray = None
        self._running = []
        self._deals = []
        self._deals_time = 0
        self._giveaway_lock = threading.RLock()
        try:
            self._giveaway_cache = json.loads(GIVEAWAYS.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self._giveaway_cache = {"items": {}, "claimed": {}, "updated": 0}
        self._release = None
        self._update_lock = threading.Lock()
        self._update_path = None
        self._update_state = {"version": "", "status": "none", "progress": 0, "error": ""}
        self._library_signature = None
        self._achievement_lock = threading.RLock()
        self._achievement_fetch_lock = threading.Lock()
        self._achievement_cache = {"steam_id": "", "games": {}}
        self._achievement_busy = False
        self._achievement_done = 0
        self._achievement_total = 0
        self._achievement_error = ""
        self._achievement_last_run = 0
        try:
            data = json.loads(ACHIEVEMENTS.read_text(encoding="utf-8"))
            if isinstance(data.get("games"), dict):
                self._achievement_cache = data
        except (OSError, ValueError, AttributeError):
            pass

    def get_deals(self, force=False):
        error = ""
        if force or not self._deals or time.time() - self._deals_time > 3600:
            try:
                deals = fetch_deals()
                if not deals:
                    raise ValueError("пустой список")
                self._deals, self._deals_time = deals, time.time()
            except (OSError, ValueError, KeyError, TypeError):
                error = "Не удалось получить скидки. Проверь интернет"
        with LOCK:
            cfg = load_config()
        owned = {str(o["appid"]) for o in cfg["owned"]}
        owned |= {g["id"].split(":")[1] for g in scan_steam()}
        return {"deals": [d for d in self._deals if d["appid"] not in owned], "error": error}

    def _save_giveaways(self):
        GIVEAWAYS.parent.mkdir(parents=True, exist_ok=True)
        temporary = GIVEAWAYS.with_suffix(".tmp")
        temporary.write_text(json.dumps(self._giveaway_cache, ensure_ascii=False), encoding="utf-8")
        temporary.replace(GIVEAWAYS)

    def get_giveaways(self, force=False):
        error = ""
        with self._giveaway_lock:
            stale = force or time.time() - self._giveaway_cache.get("updated", 0) > 1800
        if stale:
            try:
                url = "https://www.gamerpower.com/api/filter?platform=epic-games-store%2Bsteam%2Bgog&type=game"
                raw = json.loads(fetch(url))
                if not isinstance(raw, list):
                    raise ValueError("unexpected giveaway response")
                current = {item["id"]: item for entry in raw if (item := giveaway_entry(entry))}
                with self._giveaway_lock:
                    previous = self._giveaway_cache.get("items", {})
                    history = {key: item for key, item in previous.items()
                               if item.get("end", 0) and item["end"] <= time.time()}
                    history.update(current)
                    self._giveaway_cache["items"] = history
                    self._giveaway_cache["updated"] = time.time()
                    self._save_giveaways()
            except (OSError, ValueError, KeyError, TypeError, urllib.error.HTTPError):
                error = "Не удалось обновить раздачи. Показаны сохранённые данные"
        with self._giveaway_lock:
            items = list(self._giveaway_cache.get("items", {}).values())
            claimed = [key for key, value in self._giveaway_cache.get("claimed", {}).items() if value]
        now = time.time()
        active = sorted((item for item in items if not item["end"] or item["end"] > now),
                        key=lambda item: (-item["popularity"], item["name"].lower()))
        ended = sorted((item for item in items if item["end"] and item["end"] <= now),
                       key=lambda item: -item["end"])[:100]
        return {"active": active, "history": ended, "claimed": claimed, "error": error}

    def toggle_giveaway_claimed(self, giveaway_id):
        with self._giveaway_lock:
            key = str(giveaway_id)
            if key not in self._giveaway_cache.get("items", {}):
                return False
            claimed = self._giveaway_cache.setdefault("claimed", {})
            claimed[key] = not claimed.get(key, False)
            self._save_giveaways()
            return claimed[key]

    def open_giveaway(self, giveaway_id, source=False):
        with self._giveaway_lock:
            item = self._giveaway_cache.get("items", {}).get(str(giveaway_id))
        if not item:
            return "Раздача не найдена"
        webbrowser.open(item["source"] if source else item["url"])
        return ""

    def open_giveaway_source(self):
        webbrowser.open("https://www.gamerpower.com/")

    def open_deal(self, appid, browser=False):
        if not str(appid).isdigit():
            return "Игра не найдена"
        url = f"https://store.steampowered.com/app/{appid}/"
        if not browser and steam_path():
            try:
                os.startfile(f"steam://store/{appid}")
                return ""
            except OSError:
                pass
        webbrowser.open(url)
        return ""

    def get_games(self):
        with LOCK:
            cfg = load_config()
        games = scan_steam()
        have = {g["id"] for g in games}
        games += [steam_game(o["appid"], o["name"], False) for o in cfg["owned"]
                  if f"steam:{o['appid']}" not in have]
        games += scan_epic()
        for g in cfg["custom"]:
            exe = g.get("exe")
            if exe is None:
                exe = resolve_shortcut(g["target"])
                update(lambda c, i=g["id"], e=exe: [x.update(exe=e) for x in c["custom"] if x["id"] == i])
            games.append(dict(g, exe=exe, installed=True))
        self._games = {g["id"]: g for g in games}

        steam_time = {f"steam:{o['appid']}": o.get("seconds", 0) for o in cfg["owned"]}
        local_time, local_last = steam_stats()
        for appid, seconds in local_time.items():
            key = f"steam:{appid}"
            steam_time[key] = max(seconds, steam_time.get(key, 0))
        visible = []
        for g in games:
            if g["id"] in cfg["hidden"]:
                continue
            saved = cfg["covers"].get(g["id"])
            cover = g.get("cover", "")
            if saved:
                cover = saved if saved.startswith("http") else data_uri(saved)
            appid = g["id"].split(":")[1]
            steam = g["source"] == "Steam"
            visible.append({
                "last": max(cfg["last_played"].get(g["id"], 0), local_last.get(appid, 0) if steam else 0),
                "header": f"{STEAM_CDN}/{appid}/header.jpg" if steam and not saved else "",
                "id": g["id"], "source": g["source"], "cover": cover, "installed": g["installed"],
                "name": cfg["names"].get(g["id"], g["name"]),
                "favorite": g["id"] in cfg["favorites"], "searched": saved is not None,
                "time": steam_time.get(g["id"], 0) if g["source"] == "Steam" else cfg["playtime"].get(g["id"], 0),
            })
        visible.sort(key=lambda g: (not g["installed"], g["name"].lower()))
        return {"games": visible, "running": self._running, "settings": self.settings(), "version": VERSION}

    def settings(self):
        with LOCK:
            cfg = load_config()
        result = {k: cfg[k] for k in SETTINGS}
        if not result["effect"]:  # настройка «Снег» из прошлых версий
            result["effect"] = "snow" if cfg["snow"] else "none"
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(result["accent"])):
            result["accent"] = "#ffffff"
        return dict(result, autostart=autostart(), steam_id=steam_id(), hidden=len(cfg["hidden"]),
                    has_bg=bool(cfg["bg_image"]))

    def set_setting(self, name, value):
        if name == "autostart":
            if not getattr(sys, "frozen", False):
                return "Автозапуск работает только в .exe"
            autostart(bool(value))
        elif name in SETTINGS:
            update(lambda c: c.update({name: value.strip() if isinstance(value, str) else value}))
        return ""

    # ----- фон -----
    def get_background(self):
        with LOCK:
            path = load_config()["bg_image"]
        return data_uri(path) if path else ""

    def pick_background(self):
        path = self._pick(IMAGES)
        if not path:
            return ""
        update(lambda c: c.update(bg_image=path))
        return data_uri(path)

    def clear_background(self):
        update(lambda c: c.update(bg_image=""))

    # ----- список желаемого -----
    def wish_ids(self):
        with LOCK:
            return list(load_config()["wishlist"])

    def toggle_wish(self, appid, name, price=0, discount=0):
        appid = str(appid)
        if not appid.isdigit():
            return self.wish_ids()

        def change(c):
            if c["wishlist"].pop(appid, None) is None:
                # уже показанную скидку повторно в трее не объявляем
                c["wishlist"][appid] = dict(name=name, **({"notified": price} if discount >= max(1, c["wish_alert_min"]) else {}))
        update(change)
        return self.wish_ids()

    def get_wishlist(self):
        with LOCK:
            wishlist = load_config()["wishlist"]
        error, prices = "", {}
        try:
            prices = fetch_prices(list(wishlist))
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            error = "Не удалось узнать цены. Проверь интернет"
        deals = [wish_deal(a, w["name"], prices.get(a), i) for i, (a, w) in enumerate(wishlist.items())]
        return {"deals": deals, "error": error}

    def search_store(self, term):
        term = str(term).strip()[:120]
        if len(term) < 2:
            return []
        query = urllib.parse.urlencode({"term": term, "l": "english", "cc": "ru"})
        try:
            items = json.loads(fetch(f"https://store.steampowered.com/api/storesearch/?{query}"))["items"]
            results = []
            for item in items:
                if item.get("type", "app") != "app":
                    continue
                price = item.get("price") or {}
                value = price.get("final", 0)
                card = wish_deal(str(item["id"]), item["name"],
                                 {"final": value, "final_formatted": price.get("final_formatted") or
                                  (f"{value // 100} руб." if value else "")}, len(results))
                card["fallback"] = item.get("tiny_image") or card["fallback"]
                results.append(card)
            return results
        except (OSError, ValueError, KeyError, TypeError):
            return None

    # ----- достижения Steam -----
    def _achievement_account(self, sid):
        with self._achievement_lock:
            if self._achievement_cache.get("steam_id") != sid:
                self._achievement_cache = {"steam_id": sid, "games": {}}

    def _save_achievements(self):
        ACHIEVEMENTS.parent.mkdir(parents=True, exist_ok=True)
        temporary = ACHIEVEMENTS.with_suffix(".tmp")
        temporary.write_text(json.dumps(self._achievement_cache, ensure_ascii=False), encoding="utf-8")
        temporary.replace(ACHIEVEMENTS)

    def get_game_achievements(self, appid, force=False):
        appid = str(appid)
        if not appid.isdigit():
            return {"error": "Игра не найдена", "items": []}
        cfg = load_config()
        sid = steam_id()
        if not sid or not cfg["steam_key"]:
            return {"error": "Для достижений нужен ключ Steam Web API в настройках", "items": []}
        games = achievement_games(cfg)
        if appid not in games:
            return {"error": "Игра не найдена в библиотеке Steam", "items": []}
        self._achievement_account(sid)
        with self._achievement_fetch_lock:
            with self._achievement_lock:
                cached = self._achievement_cache["games"].get(appid)
            if cached and not force and time.time() - cached.get("updated", 0) < 12 * 3600:
                return dict(cached, error="")
            try:
                fresh = fetch_achievements(cfg["steam_key"], sid, appid, games[appid])
            except (OSError, ValueError, KeyError, TypeError, urllib.error.HTTPError):
                return dict(cached, error="Не удалось обновить достижения Steam") if cached else {
                    "name": games[appid], "items": [], "error": "Не удалось получить достижения. Проверь ключ, сеть и приватность профиля"}
            with self._achievement_lock:
                self._achievement_cache["games"][appid] = fresh
                self._save_achievements()
            return dict(fresh, error="")

    def _sync_achievements(self, appids):
        try:
            for appid in appids:
                if self._quitting:
                    break
                result = self.get_game_achievements(appid)
                self._achievement_done += 1
                if result.get("error"):
                    self._achievement_error = result["error"]
                time.sleep(0.2)
        finally:
            self._achievement_busy = False

    def get_achievement_overview(self, force=False):
        cfg = load_config()
        sid = steam_id()
        if not sid or not cfg["steam_key"]:
            return {"games": [], "recent": [], "busy": False, "done": 0, "total": 0,
                    "error": "Для достижений укажи ключ Steam Web API в настройках"}
        self._achievement_account(sid)
        names = achievement_games(cfg)
        with self._achievement_lock:
            cached = dict(self._achievement_cache["games"])
        if not self._achievement_busy and (force or time.time() - self._achievement_last_run > 300):
            pending = [appid for appid in names if force or appid not in cached
                       or time.time() - cached[appid].get("updated", 0) > 12 * 3600]
            if pending:
                self._achievement_busy = True
                self._achievement_done = 0
                self._achievement_total = len(pending)
                self._achievement_error = ""
                self._achievement_last_run = time.time()
                threading.Thread(target=self._sync_achievements, args=(pending,), daemon=True).start()
        cards, recent = [], []
        for appid, name in names.items():
            game = cached.get(appid)
            if not game:
                continue
            items = game.get("items", [])
            unlocked = sum(bool(a["unlocked"]) for a in items)
            cards.append({"appid": appid, "name": name, "unlocked": unlocked, "total": len(items),
                          "status": game.get("status"), "cover": f"{STEAM_CDN}/{appid}/library_600x900.jpg"})
            for item in items:
                if item["unlocked"] and item["time"]:
                    recent.append(dict(item, game=name, appid=appid))
        cards.sort(key=lambda g: (-g["unlocked"], g["name"].lower()))
        recent.sort(key=lambda a: -a["time"])
        return {"games": cards, "recent": recent[:6], "busy": self._achievement_busy,
                "done": self._achievement_done, "total": self._achievement_total,
                "error": self._achievement_error}

    def _check_wishlist(self):
        with LOCK:
            wishlist = load_config()["wishlist"]
        if not wishlist:
            return
        prices = fetch_prices(list(wishlist))
        drops = []
        update(lambda c: drops.extend(price_drops(c["wishlist"], prices, c["wish_alert_min"])))
        if drops and self._tray:
            text = ", ".join(f"{d['name']} −{d['discount']}%" for d in drops[:3])
            if len(drops) > 3:
                text += f" и ещё {len(drops) - 3}"
            self._tray.notify(text[:250], "Подешевело в Steam")

    def _watch_wishlist(self):
        time.sleep(20)
        while not self._quitting:
            try:
                self._check_wishlist()
            except Exception:
                pass  # нет сети: проверим в следующий раз
            time.sleep(3 * 3600)

    # ----- обновления -----
    def _emit_update(self):
        with self._update_lock:
            state = dict(self._update_state)
        try:
            self._window.evaluate_js(f"showUpdate({json.dumps(state, ensure_ascii=False)})")
        except Exception:
            pass

    def _download_update(self, release):
        def progress(value):
            with self._update_lock:
                if self._release != release:
                    return
                self._update_state["progress"] = value
            self._emit_update()
        try:
            setup = download_setup(release, progress)
            with self._update_lock:
                if self._release != release:
                    setup.unlink(missing_ok=True)
                    return
                self._update_path = setup
                self._update_state.update(status="ready", progress=100)
        except (OSError, ValueError) as e:
            with self._update_lock:
                if self._release != release:
                    return
                self._update_state.update(status="error", error=str(e))
        self._emit_update()

    def check_update(self):
        try:
            release = latest_release()
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            with self._update_lock:
                state = dict(self._update_state)
            state["error"] = "Не удалось проверить обновления"
            return state
        with self._update_lock:
            if not release:
                self._release = None
                self._update_state = {"version": "", "status": "none", "progress": 0, "error": ""}
            elif self._release != release or self._update_state["status"] == "error":
                self._release = release
                self._update_path = None
                self._update_state = {"version": release["version"], "status": "downloading",
                                      "progress": 0, "error": ""}
                if getattr(sys, "frozen", False):
                    threading.Thread(target=self._download_update, args=(release,), daemon=True).start()
                else:
                    self._update_state["status"] = "available"
            state = dict(self._update_state)
        self._emit_update()
        return state

    def install_update(self):
        if not getattr(sys, "frozen", False):
            return "Обновление работает только в .exe"
        with self._update_lock:
            release, setup = self._release, self._update_path
            status = self._update_state["status"]
        if not release:
            return "Сначала проверь обновления"
        if status == "downloading":
            return "Дождись загрузки обновления"
        if not setup or not setup.is_file():
            return "Файл обновления не готов. Проверь обновления ещё раз"
        try:
            env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
            subprocess.Popen([str(setup), "/SP-", "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART",
                              f"/DIR={Path(sys.executable).parent}"], env=env)
        except (OSError, ValueError) as e:
            return f"Не удалось обновить: {e}"
        self._quit()
        return ""

    def refresh_owned(self):
        with LOCK:
            cfg = load_config()
        sid = steam_id()
        if not cfg["steam_key"] or not sid:
            return {"changed": False, "error": ""}
        try:
            owned = fetch_owned(cfg["steam_key"], sid)
        except (OSError, ValueError, KeyError):
            return {"changed": False, "error": "Steam не отдал список игр. Проверь ключ и интернет"}
        changed = [o["appid"] for o in owned] != [o["appid"] for o in cfg["owned"]]
        update(lambda c: c.update(owned=owned))
        return {"changed": changed, "error": "" if owned else "Steam вернул пустой список"}

    def open_key_page(self):
        webbrowser.open("https://steamcommunity.com/dev/apikey")

    def find_cover(self, game_id, force=False):
        game = self._games.get(game_id)
        if not game:
            return ""
        with LOCK:
            name = load_config()["names"].get(game_id, game["name"])
        cover = (game.get("cover") if game["source"] == "Epic" else "") or search_cover(game_id, name)
        if cover is None or (force and not cover):
            return ""
        update(lambda c: c["covers"].update({game_id: cover}))
        return cover

    def reset_covers(self):
        # свои картинки (пути к файлам) не трогаем
        update(lambda c: c.update(covers={k: v for k, v in c["covers"].items() if v and not v.startswith("http")}))

    def pick_cover(self, game_id):
        path = self._pick(IMAGES)
        if not path:
            return ""
        update(lambda c: c["covers"].update({game_id: path}))
        return data_uri(path)

    def rename(self, game_id, name):
        def change(c):
            c["names"][game_id] = name.strip()
            if not c["covers"].get(game_id):
                c["covers"].pop(game_id, None)
        if name.strip():
            update(change)

    def launch(self, game_id):
        game = self._games.get(game_id)
        if not game:
            return "Игра не найдена"
        target = game["target"]
        try:
            if "://" in target:
                os.startfile(target)
            else:
                os.startfile(target, cwd=os.path.dirname(target))
        except OSError as e:
            return f"Не удалось запустить: {e}"
        if game["installed"]:
            update(lambda c: c["last_played"].update({game_id: int(time.time())}))
        with LOCK:
            minimize = load_config()["minimize_on_launch"]
        if minimize and game["installed"]:
            self.minimize()
        return ""

    def open_folder(self, game_id):
        game = self._games.get(game_id, {})
        folder = game.get("folder") or (os.path.dirname(game.get("exe", "")) if game.get("exe") else "")
        if not os.path.isdir(folder):
            return "Папка не найдена"
        os.startfile(folder)
        return ""

    def _pick(self, types=None, folder=False):
        dialog = getattr(webview, "FileDialog", None)
        if folder:
            result = self._window.create_file_dialog(dialog.FOLDER if dialog else webview.FOLDER_DIALOG)
        else:
            result = self._window.create_file_dialog(dialog.OPEN if dialog else webview.OPEN_DIALOG,
                                                     file_types=types)
        return result[0] if result else ""

    def add_game(self):
        path = self._pick(("Игры (*.exe;*.lnk;*.url)",))
        if not path:
            return False
        game = {"id": f"custom:{uuid.uuid4().hex}", "name": Path(path).stem, "source": "Свои",
                "target": path, "cover": "", "exe": resolve_shortcut(path)}
        update(lambda c: c["custom"].append(game))
        return True

    def toggle_favorite(self, game_id):
        def change(c):
            fav = c["favorites"]
            fav.remove(game_id) if game_id in fav else fav.append(game_id)
        update(change)

    def hide(self, game_id):
        def change(c):
            if game_id.startswith("custom:"):
                c["custom"] = [g for g in c["custom"] if g["id"] != game_id]
            else:
                c["hidden"].append(game_id)
        update(change)

    def restore_hidden(self):
        update(lambda c: c.update(hidden=[]))

    def move_client(self):
        if not getattr(sys, "frozen", False):
            return "Перенос работает только в .exe"
        chosen = self._pick(folder=True)
        if not chosen:
            return ""
        source = Path(sys.executable).parent
        target = Path(chosen) / "FROLOW"
        if target == source or source in target.parents:
            return "Выбери другую папку"
        if target.exists() and any(target.iterdir()):
            return "Там уже есть непустая папка FROLOW"
        exe = target / Path(sys.executable).name
        try:
            target.mkdir(parents=True, exist_ok=True)
            shutil.copytree(source / "_internal", target / "_internal")
            shutil.copy2(sys.executable, exe)
            desktop_shortcut(str(exe))
            if autostart():
                autostart(True, str(exe))
            env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
            subprocess.Popen([str(exe), "--moved-from", str(source)], cwd=str(target), env=env)
        except (OSError, shutil.Error, subprocess.SubprocessError) as e:
            return f"Не удалось перенести: {e}"
        self._quit()
        return ""

    def minimize(self):
        self._window.minimize()

    def toggle_maximize(self):
        self._window.restore() if self._maximized else self._window.maximize()
        self._maximized = not self._maximized

    def close(self):
        """Крестик прячет клиент в трей."""
        if not self._tray:
            return self._quit()
        self._window.evaluate_js("setPaused(true)")
        self._window.hide()

    def _show(self):
        self._window.show()
        if not self._maximized:
            self._window.restore()
        self._window.evaluate_js("setPaused(false)")

    def _quit(self):
        self._quitting = True
        if self._tray:
            self._tray.stop()
        self._window.destroy()

    def _on_closing(self):
        if self._quitting or not self._tray:
            return True
        threading.Timer(0.05, self.close).start()
        return False

    def _monitor(self):
        last = time.monotonic()
        while not self._quitting:
            time.sleep(5)
            now = time.monotonic()
            passed, last = min(now - last, 15), now  # после сна ПК лишнее не считаем
            try:
                active = running_games(list(self._games.values()))
                counted = [i for i in active if i in self._running and not i.startswith("steam:")]
                if counted:
                    update(lambda c: c["playtime"].update(
                        {i: round(c["playtime"].get(i, 0) + passed) for i in counted}))
                started = [i for i in active if i not in self._running]
                if started:
                    update(lambda c: c["last_played"].update({i: int(time.time()) for i in started}))
                self._running = active
                with LOCK:
                    times = load_config()["playtime"]
                self._window.evaluate_js(f"setRunning({json.dumps(active)},{json.dumps(times)})")
            except Exception:
                pass  # окно ещё грузится или процесс исчез во время проверки

    def _watch_library(self):
        """Замечает новые установки Steam и Epic без перезапуска клиента."""
        while not self._quitting:
            try:
                installed = scan_steam() + [g for g in scan_epic() if g["installed"]]
                signature = tuple(sorted((g["id"], g.get("folder", "")) for g in installed))
                if self._library_signature is not None and signature != self._library_signature:
                    self._window.evaluate_js("libraryChanged()")
                self._library_signature = signature
            except Exception:
                pass
            for _ in range(90):
                if self._quitting:
                    return
                time.sleep(1)


HTML = r"""
<!doctype html><html lang="ru"><head><meta charset="utf-8"><style>
:root{--a:#fff;--on:#000;--tile:132px;--ease:cubic-bezier(.22,1,.36,1)}
*{margin:0;padding:0;box-sizing:border-box;user-select:none}
[hidden]{display:none!important}
body{font-family:'Segoe UI',sans-serif;background:var(--bg,#050505);color:#eee;height:100vh;overflow:hidden;display:flex;border:1px solid #222}
body:before{content:"";position:fixed;width:600px;height:600px;right:-220px;top:-340px;border-radius:50%;
 background:var(--a);opacity:.1;filter:blur(120px);pointer-events:none}
button,input{font:inherit;color:inherit}
button{background:none;border:0;cursor:pointer}
aside{position:relative;z-index:1;width:215px;flex:none;background:#0a0a0ad1;border-right:1px solid #1a1a1a;padding:26px 12px 10px;display:flex;flex-direction:column;gap:5px}
.brand{text-align:center;margin-bottom:22px}
.logo{font-size:30px;font-weight:900;letter-spacing:3px;color:var(--a);text-shadow:0 0 16px var(--a)}
.f{position:relative;display:inline-block}
.hat{position:absolute;width:27px;left:-14px;top:-11px;transform-origin:75% 90%;animation:sway 3.2s ease-in-out infinite;
 pointer-events:none;filter:drop-shadow(0 2px 3px #000)}
@keyframes sway{0%,100%{transform:rotate(-20deg)}50%{transform:rotate(-13deg)}}
.sub{font-size:11px;letter-spacing:9px;padding-left:9px;color:#777}
.tab{text-align:left;white-space:nowrap;font-size:14px;padding:10px 14px;border-radius:10px;color:#777;transition:.35s var(--ease)}
.tab:hover{background:#141414;color:#fff;padding-left:18px}
.tab.on{background:#181818;color:#fff;box-shadow:inset 3px 0 var(--a)}
#gear{margin-top:auto}
#ver{text-align:center;font-size:10px;color:#333;margin-top:4px}
main{flex:1;display:flex;flex-direction:column;min-width:0;position:relative;z-index:1}
.bar{height:40px;display:flex}.bar .drag{flex:1}
.bar button{width:44px;color:#666}.bar button:hover{background:#181818;color:#fff}
.tools{display:flex;gap:14px;padding:4px 28px 12px;align-items:center}
input[type=text],input[type=password],#search{flex:1;min-width:0;background:#0e0e0e;border:1px solid #222;border-radius:12px;
 padding:11px 16px;outline:0;transition:.35s var(--ease)}
input:focus{border-color:var(--a)}
input[type=checkbox],input[type=range]{accent-color:var(--a)}
label.check{display:flex;gap:8px;align-items:center;font-size:13px;color:#999;white-space:nowrap;cursor:pointer}
.primary{background:var(--a);color:var(--on);border-radius:12px;padding:10px 18px;font-weight:600;transition:.35s var(--ease)}
.primary:hover{box-shadow:0 0 20px color-mix(in srgb,var(--a) 70%,transparent)}
.ghost{border:1px solid #2a2a2a;border-radius:10px;padding:8px 14px;font-size:13px;transition:.3s var(--ease)}
.ghost:hover{border-color:var(--a)}
#grid{flex:1;overflow-y:auto;padding:24px 28px 40px;display:grid;grid-template-columns:repeat(auto-fill,minmax(var(--tile),1fr));
 gap:58px 24px;align-content:start}
::-webkit-scrollbar{width:6px}::-webkit-scrollbar-thumb{background:#262626;border-radius:3px}
.item{position:relative;cursor:pointer;animation:in .6s var(--ease) both}
@keyframes in{from{opacity:0;transform:translateY(12px)}}
.tile{position:relative;aspect-ratio:1;border-radius:24px;overflow:hidden;border:1px solid #222;background:#101010;
 transition:transform .55s var(--ease),box-shadow .55s var(--ease),border-color .55s var(--ease)}
.tile img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(.82);transition:.55s var(--ease)}
.letter{position:absolute;inset:0;display:grid;place-items:center;font-size:52px;font-weight:900;color:#444}
.item:hover .tile,.item.active .tile{transform:translateY(-6px) scale(1.04);border-color:var(--a);
 box-shadow:0 0 28px color-mix(in srgb,var(--a) 45%,transparent)}
.item:hover img,.item.active img{filter:brightness(1.08)}
.item.off .tile img{filter:grayscale(1) brightness(.4)}.item.off:hover .tile img{filter:grayscale(.3) brightness(.75)}
.star{position:absolute;z-index:1;top:9px;right:11px;text-shadow:0 0 6px #000,0 0 3px #000}
.down{position:absolute;z-index:1;bottom:9px;right:9px;width:28px;height:28px;border-radius:50%;background:#000c;display:grid;place-items:center}
.title{position:absolute;top:calc(100% + 6px);left:-8px;right:-8px;text-align:center;opacity:0;transform:translateY(-7px);
 transition:opacity .45s var(--ease),transform .55s var(--ease)}
.title div{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.title .name{font-size:13px;font-weight:600}.title .meta{font-size:11px;color:#777}
.item.run .meta{color:#4ade80}
.item:hover .title,.item.active .title{opacity:1;transform:none}
.empty{grid-column:1/-1;text-align:center;color:#555;padding-top:80px}
#menu{position:fixed;z-index:6;min-width:215px;padding:6px;background:#0f0f0fee;border:1px solid #2a2a2a;border-radius:14px;
 box-shadow:0 14px 40px #000;opacity:0;transform:scale(.95);transform-origin:top left;pointer-events:none;transition:.25s var(--ease)}
#menu.show{opacity:1;transform:none;pointer-events:auto}
#menu button{display:block;width:100%;text-align:left;padding:9px 12px;border-radius:9px;font-size:13px}
#menu button:hover{background:#1f1f1f}
#menu .danger{color:#ff5b5b}
#menu .split{border-top:1px solid #2a2a2a;border-radius:0 0 9px 9px;margin-top:5px}
.modal{position:fixed;inset:0;z-index:7;background:#000c;display:none;place-items:center}
.modal.show{display:grid}
.box{width:440px;max-height:88vh;overflow-y:auto;background:#0f0f0f;border:1px solid #2a2a2a;border-radius:16px;padding:20px;
 display:flex;flex-direction:column;gap:11px;font-size:14px}
.box input[type=text],.box input[type=password]{flex:1}
.head{font-size:11px;letter-spacing:2px;color:#666;margin-top:8px}
.row{display:flex;align-items:center;gap:10px;justify-content:space-between;flex-wrap:wrap}
.hint{font-size:12px;color:#777;line-height:1.5}
.colors{display:flex;gap:10px}
.colors button{width:20px;height:20px;border-radius:50%;transition:.3s var(--ease)}.colors button:hover{transform:scale(1.25)}
#toast{position:fixed;z-index:8;right:20px;bottom:20px;max-width:360px;background:#111;border:1px solid var(--a);border-radius:12px;
 padding:12px 18px;opacity:0;transform:translateY(20px);transition:.45s var(--ease);pointer-events:none}
#toast.show{opacity:1;transform:none}
#update-notice{position:fixed;z-index:6;top:58px;right:22px;width:min(320px,calc(100vw - 44px));
 padding:15px 16px;background:#151515f2;border:1px solid color-mix(in srgb,var(--a) 50%,#292929);
 border-radius:15px;box-shadow:0 15px 45px #000b;animation:rise .45s var(--ease) both}
#update-notice[hidden],#upd[hidden]{display:none}
.update-head{display:flex;justify-content:space-between;align-items:start;gap:10px}
.update-head b{font-size:14px}.update-head button{color:#888;font-size:19px;line-height:1;transition:color .25s,transform .25s}
.update-head button:hover{color:#fff;transform:rotate(90deg)}
#update-text{font-size:12px;color:#999;line-height:1.45;margin:7px 0 12px}
.update-track{height:5px;border-radius:4px;background:#333;overflow:hidden;margin-bottom:12px}
#update-bar{height:100%;width:0;background:var(--a);border-radius:4px;transition:width .25s}
#update-action{width:100%;padding:9px 12px;border-radius:9px;background:var(--a);color:var(--on);font-size:12px;font-weight:650;transition:filter .25s,transform .25s}
#update-action:hover{filter:brightness(1.15);transform:translateY(-2px)}
#snow{position:fixed;inset:0;z-index:5;pointer-events:none}
#grid.deals{gap:86px 24px;padding-top:58px}
.deals .title{top:auto;bottom:calc(100% + 11px);transform:translateY(8px)}
.deals .item:hover .title,.deals .item.active .title{transform:none}
.title s{color:#555;margin-right:6px}
.deal{width:max-content;min-width:64px;margin:9px auto 0;padding:4px 12px;border-radius:9px;text-align:center;
 font-size:12px;font-weight:600;color:#777;background:#0e0e0e;border:1px solid #222;
 transition:transform .55s var(--ease),color .45s var(--ease),border-color .45s var(--ease),
 box-shadow .55s var(--ease),text-shadow .45s var(--ease)}
.item:hover .deal,.item.active .deal{transform:translateY(-3px) scale(1.12);color:#4ade80;border-color:#4ade8066;
 box-shadow:0 6px 22px #4ade8040;text-shadow:0 0 10px #4ade80aa}
#bgimg{position:fixed;inset:0;background:center/cover no-repeat;pointer-events:none}
#bgimg:after{content:"";position:absolute;inset:0;background:#000;opacity:var(--dim,.7)}
#pat{position:fixed;inset:-240px;pointer-events:none;background:var(--a);opacity:.09}
.drift #pat{animation:drift var(--speed,40s) linear infinite}
@keyframes drift{to{transform:translate(var(--px,0),var(--py,0))}}
.paused #pat{animation-play-state:paused}
.enter aside{animation:slide .8s var(--ease) both}.enter main{animation:rise .9s var(--ease) .08s both}
.booting{animation:windowReveal .9s var(--ease) both}
@keyframes windowReveal{from{opacity:0;transform:scale(.965);filter:blur(7px)}65%{filter:blur(0)}to{opacity:1;transform:scale(1);filter:blur(0)}}
@keyframes slide{from{opacity:0;transform:translateX(-14px)}}
@keyframes rise{from{opacity:0;transform:translateY(10px) scale(.992)}}
@media (prefers-reduced-motion:reduce){.enter aside,.enter main,.drift #pat,.booting{animation:none}}
#grid.tall{grid-template-columns:repeat(auto-fill,minmax(calc(var(--tile)*.86),1fr));gap:16px}
.item.tall .tile{aspect-ratio:2/3;border-radius:16px}
.tile img.cover-bg{object-fit:cover;filter:blur(16px) brightness(.42);transform:scale(1.16)}
.tile img.cover-art{object-fit:contain}
.item:hover .tile img.cover-bg{filter:blur(16px) brightness(.55)}
.item .tile .title{top:auto;bottom:0;left:0;right:0;z-index:2;padding:8px 9px;background:#000d;transform:translateY(100%)}
.item:hover .tile .title,.item.active .tile .title{transform:none}
.tile .down{z-index:1}
.section{grid-column:1/-1;font-size:11px;letter-spacing:2px;color:#666;text-transform:uppercase;margin-bottom:-4px}
.recent{grid-column:1/-1;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-bottom:8px}
.recent .item .tile{aspect-ratio:460/215;border-radius:16px}
.recent .item .tile .title{padding:5px 9px}

.ghost.on{border-color:var(--a);color:var(--a)}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chips button{display:flex;align-items:center;gap:7px;border:1px solid #2a2a2a;border-radius:10px;padding:6px 10px;font-size:12px}
.chips button.on{border-color:var(--a)}
.chips i{width:11px;height:11px;border-radius:50%;border:1px solid #444}
input[type=color]{width:34px;height:24px;border:0;background:none;cursor:pointer}
#upd{color:var(--a);border:1px solid var(--a);font-size:12px;text-align:center;margin-top:6px;
 background:linear-gradient(90deg,color-mix(in srgb,var(--a) 24%,transparent) var(--download,0%),transparent 0);
 transition:background .3s var(--ease),border-color .3s}
.tools{flex-wrap:wrap;gap:10px}#search{min-width:120px}
#grid.store{grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:22px;align-content:start}
#grid.giveaways{grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:22px;align-content:start}
.gift-card .store-art{border-color:#238956;box-shadow:0 0 17px #12ad5b55,0 0 35px #0a6d3933;animation:giftGlow 3s ease-in-out infinite}
.store-card.gift-card:hover .store-art{transform:translateY(-8px) scale(1.055);border-color:#54ff9c;box-shadow:0 0 27px #38ff8b99,0 0 55px #16b96e66}
.gift-card.claimed .store-art{filter:saturate(.55);opacity:.7}
.gift-card.ended .store-art{animation:none;border-color:#343b36;box-shadow:none;filter:grayscale(.7)}
.gift-badge{position:absolute;z-index:2;top:10px;left:10px;padding:5px 8px;border-radius:8px;background:#082b1bdc;color:#8cffb7;font-size:11px;font-weight:700;border:1px solid #35ba70}
.gift-actions{display:flex;gap:7px;margin-top:8px}.gift-actions button{flex:1;padding:7px 5px;border-radius:8px;background:#123824;color:#a6f5c2;border:1px solid #2e8a56;font-size:11px;transition:.3s}
.gift-actions button:hover{background:#1b653b;transform:translateY(-2px)}
.gift-filters{grid-column:1/-1;display:flex;gap:8px;flex-wrap:wrap}.gift-filters button{padding:7px 12px;border:1px solid #28553b;border-radius:9px;color:#8fc9a4;font-size:12px;transition:.3s}
.gift-filters button.on,.gift-filters button:hover{background:#194b2e;border-color:#5bf59a;color:#c9ffdc}
@keyframes giftGlow{50%{box-shadow:0 0 27px #22e87977,0 0 48px #0b854555}}
.store-card{position:relative;min-width:0;cursor:pointer;animation:in .55s var(--ease) both}
.store-art{aspect-ratio:2/3;position:relative;border-radius:18px;overflow:hidden;background:linear-gradient(145deg,#222,#0c0c0c);
 border:1px solid #303030;transition:transform .45s var(--ease),border-color .4s,box-shadow .45s var(--ease)}
.store-card:hover .store-art,.store-card.active .store-art{transform:translateY(-7px) scale(1.025);border-color:var(--a);box-shadow:0 12px 30px #000b,0 0 20px color-mix(in srgb,var(--a) 25%,transparent)}
.store-art img{width:100%;height:100%;object-fit:cover;transition:filter .4s,transform .6s var(--ease)}
.store-card:hover img{filter:brightness(1.12);transform:scale(1.045)}
.store-art .letter{font-size:46px}.store-art .star{font-size:22px}
.store-info{padding:10px 3px 4px}.store-name{font-size:13px;font-weight:650;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.store-price{font-size:12px;color:#929292;margin-top:4px}.store-price strong{color:#55db92;margin-right:6px}
.view-head{grid-column:1/-1;animation:in .45s var(--ease) both}.view-head h2{font-size:25px;letter-spacing:-.7px}
.view-head p{font-size:13px;color:#898989;margin-top:6px;line-height:1.5}
#grid.achievements{display:block;padding-top:20px}
.ach-head{display:flex;align-items:center;justify-content:space-between;gap:14px;margin-bottom:20px;animation:in .5s var(--ease) both}
.ach-head h2{font-size:25px;letter-spacing:-.7px}.ach-head p{font-size:12px;color:#888;margin-top:5px}
.ach-heading{font-size:11px;letter-spacing:2px;color:#777;text-transform:uppercase;margin:26px 0 13px}
.ach-feed{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:11px}
.ach-event,.ach-row{display:flex;align-items:center;gap:12px;text-align:left;background:#101010cf;border:1px solid #292929;
 border-radius:15px;padding:12px;min-width:0;animation:in .55s var(--ease) both;transition:transform .35s var(--ease),border-color .35s,background .35s}
.ach-event{width:100%;cursor:pointer}.ach-event:hover,.ach-row:hover{transform:translateY(-3px);border-color:var(--a);background:#191919}
.ach-icon{width:46px;height:46px;flex:none;border-radius:10px;object-fit:cover;background:#202020;border:1px solid #333}
.ach-copy{min-width:0;flex:1}.ach-copy b,.ach-copy span{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ach-copy b{font-size:13px}.ach-copy span{font-size:11px;color:#8b8b8b;margin-top:4px}
.ach-games{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px;padding-bottom:30px}
.ach-game{display:flex;align-items:center;gap:12px;text-align:left;background:#101010cf;border:1px solid #292929;border-radius:16px;
 padding:10px;min-width:0;animation:in .55s var(--ease) both;transition:transform .35s var(--ease),border-color .35s}
.ach-game:hover{transform:translateY(-4px);border-color:var(--a)}.ach-game img{width:54px;height:76px;object-fit:cover;border-radius:9px;background:#1a1a1a}
.ach-game b{display:block;font-size:13px}.ach-game small{display:block;color:#888;margin-top:5px}
.ach-progress{height:4px;background:#2c2c2c;border-radius:5px;margin-top:10px;overflow:hidden}.ach-progress i{display:block;height:100%;background:var(--a);border-radius:5px;transition:width .7s var(--ease)}
.ach-list{display:grid;gap:9px;padding-bottom:30px}.ach-row.locked{opacity:.68}.ach-row .ach-copy span{white-space:normal;line-height:1.4}
.ach-date{font-size:11px;color:#888;white-space:nowrap}.ach-empty{color:#777;font-size:13px;padding:24px;border:1px dashed #333;border-radius:15px}
.prefs-box{width:min(610px,calc(100vw - 32px));max-height:88vh;overflow:hidden;padding:0;gap:0;box-shadow:0 24px 80px #000b}
.prefs-top{display:flex;align-items:flex-start;justify-content:space-between;gap:18px;padding:22px 24px 17px;border-bottom:1px solid #252525}
.prefs-top h2{font-size:22px;letter-spacing:-.5px}.prefs-top p{font-size:12px;color:#8b8b8b;margin-top:5px}
.prefs-close{width:30px;height:30px;border-radius:9px;color:#999;font-size:18px;transition:background .3s,color .3s,transform .3s}
.prefs-close:hover{background:#282828;color:#fff;transform:rotate(90deg)}
.prefs-nav{display:flex;gap:7px;padding:12px 24px;border-bottom:1px solid #242424;overflow-x:auto}
.prefs-tab{padding:9px 13px;border:1px solid transparent;border-radius:10px;color:#888;white-space:nowrap;font-size:13px;transition:.3s var(--ease)}
.prefs-tab:hover{color:#eee;background:#1a1a1a}.prefs-tab.on{color:var(--a);border-color:color-mix(in srgb,var(--a) 35%,#272727);background:color-mix(in srgb,var(--a) 9%,#101010)}
.prefs-scroll{flex:1;overflow-y:auto;padding:20px 24px 26px;min-height:0}
.prefs-panel{display:flex;flex-direction:column;gap:14px;animation:paneIn .45s var(--ease) both}
.prefs-panel[hidden]{display:none}
@keyframes paneIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.pref-card{background:#151515c9;border:1px solid #282828;border-radius:15px;padding:16px;display:flex;flex-direction:column;gap:13px}
.pref-card h3{font-size:14px;font-weight:650}.pref-card p{font-size:12px;color:#888;line-height:1.45}
.pref-row{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:28px;font-size:13px}
.pref-row>span:first-child{max-width:60%}.pref-row input[type=range]{width:175px;max-width:45%}
.pref-actions{display:flex;gap:8px;flex-wrap:wrap}.pref-actions .ghost{flex:1;min-width:170px}
.pref-key{display:flex;gap:8px;flex-wrap:wrap}.pref-key input{min-width:220px}.pref-key .ghost{white-space:nowrap}
.pref-card .chips{gap:7px}.pref-card .chips button{transition:background .25s,border-color .25s,transform .25s}
.pref-card .chips button:hover{background:#242424;transform:translateY(-2px)}
@media (max-width:860px){.prefs-box{max-height:92vh}.prefs-top{padding:16px 18px 13px}.prefs-nav{padding:9px 18px}.prefs-scroll{padding:15px 18px 18px}}
@media (prefers-reduced-motion:reduce){.store-card,.ach-head,.ach-event,.ach-game,.ach-row,.view-head,.gift-card .store-art{animation:none}}
</style></head><body class="enter booting"><div id="bgimg" hidden></div><div id="pat" hidden></div>
<canvas id="snow"></canvas>
<aside>
<div class="brand pywebview-drag-region">
<div class="logo pywebview-drag-region"><span class="f">F<svg class="hat" viewBox="0 0 64 52">
<path d="M8 40C12 20 26 5 42 7c11 2 16 12 17 24l-9-8c0 7 0 12 2 17z" fill="#d81f2a"/>
<rect x="3" y="37" width="54" height="12" rx="6" fill="#fff"/><circle cx="57" cy="33" r="7" fill="#fff"/></svg></span>ROLOW</div>
<div class="sub">CLIENT</div></div>
<button class="tab on" data-f="all">▦ &nbsp;Все игры</button>
<button class="tab" data-f="Steam">◉ &nbsp;Steam</button>
<button class="tab" data-f="Epic">◆ &nbsp;Epic Games</button>
<button class="tab" data-f="fav">★ &nbsp;Избранное</button>
<button class="tab" data-f="discover">⌕ &nbsp;Поиск Steam</button>
<button class="tab" data-f="off">⬇ &nbsp;Не установленные</button>
<button class="tab" data-f="Свои">＋ &nbsp;Свои</button>
<button class="tab" data-f="deals">％ &nbsp;Скидки</button>
<button class="tab" data-f="giveaways">✦ &nbsp;Раздачи</button>
<button class="tab" data-f="achievements">◈ &nbsp;Достижения</button>
<button class="tab" id="gear">⚙ &nbsp;Настройки</button>
<button class="tab" id="upd" hidden></button>
<div id="ver"></div></aside>
<main>
<div class="bar"><div class="drag pywebview-drag-region"></div>
<button onclick="pywebview.api.minimize()">—</button>
<button onclick="pywebview.api.toggle_maximize()">▢</button>
<button onclick="pywebview.api.close()">✕</button></div>
<div class="tools"><input id="search" placeholder="Поиск игры...">
<label class="check" id="onlybox"><input type="checkbox" id="only">установленные</label>
<button class="ghost" id="wish" hidden>★ Желаемое</button><button class="ghost" id="sort"></button><button class="ghost" id="reload" title="Обновить скидки" hidden>⟳</button>
<button class="primary" id="add">＋ Добавить</button></div>
<div id="grid"><div class="empty">Ищу игры...</div></div>
</main>
<div id="menu"></div>
<div class="modal" id="prefs"><div class="box prefs-box">
<div class="prefs-top"><div><h2>Настройки</h2><p>Настрой клиент под себя</p></div><button class="prefs-close" id="done" title="Закрыть">✕</button></div>
<div class="prefs-nav">
<button class="prefs-tab on" data-pane="look">✦ &nbsp;Внешний вид</button>
<button class="prefs-tab" data-pane="library">◉ &nbsp;Steam и игры</button>
<button class="prefs-tab" data-pane="client">⚙ &nbsp;Клиент</button>
</div><div class="prefs-scroll">
<section class="prefs-panel" data-pane="look">
<div class="pref-card"><h3>Цвет и узор</h3><p>Выбери акцентный цвет и рисунок фона.</p>
<div class="pref-row"><span>Свой цвет</span><input type="color" id="custom" title="Свой цвет"></div>
<div class="chips" id="themes"></div><div class="chips" id="patterns"></div>
<label class="pref-row"><span>Яркость узора</span><input type="range" id="patop" min="0" max="25"></label>
<label class="pref-row"><span>Движение узора</span><input type="checkbox" id="drift"></label></div>
<div class="pref-card"><h3>Эффекты и фон</h3><div class="chips" id="effects"></div>
<div class="pref-actions"><button class="ghost" id="bgpick">Выбрать картинку</button><button class="ghost" id="bgclear">Убрать картинку</button></div>
<label class="pref-row"><span>Затемнение картинки</span><input type="range" id="bgdim" min="30" max="95"></label>
<label class="pref-row"><span>Размер карточек</span><input type="range" id="tile" min="100" max="200" step="4"></label></div>
</section>
<section class="prefs-panel" data-pane="library" hidden>
<div class="pref-card"><h3>Библиотека Steam</h3><p>Ключ Steam Web API нужен для неустановленных игр и достижений. В поле Domain на сайте можно указать localhost. Храни ключ в тайне.</p>
<div class="pref-key"><input type="password" id="key" placeholder="Ключ Steam Web API"><button class="ghost" id="getkey">Получить ключ</button></div>
<div class="pref-row"><span class="hint" id="sid"></span><button class="ghost" id="savekey">Сохранить</button></div></div>
<div class="pref-card"><h3>Желаемое</h3><p>Уведомление придёт, когда скидка достигнет выбранного порога.</p>
<label class="pref-row"><span id="alertlabel">Уведомлять о скидке от 30%</span><input type="range" id="alertmin" min="0" max="90" step="10"></label></div>
<div class="pref-card"><h3>Порядок в библиотеке</h3><div class="pref-actions"><button class="ghost" id="restore"></button><button class="ghost" id="recover">Найти обложки заново</button></div></div>
</section>
<section class="prefs-panel" data-pane="client" hidden>
<div class="pref-card"><h3>Запуск</h3>
<label class="pref-row"><span>Открывать вместе с Windows</span><input type="checkbox" id="auto"></label>
<label class="pref-row"><span>Сворачивать при запуске игры</span><input type="checkbox" id="mini"></label></div>
<div class="pref-card"><h3>Приложение</h3><div class="pref-actions"><button class="ghost" id="move">Переместить клиент</button><button class="ghost" id="checkupd">Проверить обновления</button></div></div>
</section>
</div></div></div>
<div class="modal" id="modal"><div class="box"><div>Новое название</div><input type="text" id="newname" maxlength="80">
<button class="primary" id="ok">Сохранить</button></div></div>
<div id="toast"></div>
<div id="update-notice" hidden><div class="update-head"><b id="update-title"></b><button id="update-close" title="Скрыть">✕</button></div>
<div id="update-text"></div><div class="update-track"><div id="update-bar"></div></div><button id="update-action"></button></div>
<script>
let games=[],running=[],settings={},filter='all',timer,current=null,paused=false;
const $=s=>document.querySelector(s);
const el=(tag,cls,text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text)e.textContent=text;return e};
const findAll=id=>document.querySelectorAll(`[data-id="${CSS.escape(id)}"]`);
function toast(t){$('#toast').textContent=t;$('#toast').classList.add('show');clearTimeout(timer);
 timer=setTimeout(()=>$('#toast').classList.remove('show'),3200)}
function accent(c){const s=document.documentElement.style;s.setProperty('--a',c);
 const n=parseInt(c.slice(1),16),light=(.299*(n>>16)+.587*(n>>8&255)+.114*(n&255))>160;
 s.setProperty('--on',light?'#000':'#fff');
 s.setProperty('--bg',c==='#ffffff'?'#050505':`color-mix(in srgb,${c} 4%,#050505)`)}
function meta(g){
 if(running.includes(g.id))return '● Запущено';
 if(!g.installed)return 'Нажми, чтобы установить';
 if(!g.time)return 'Ещё не играл';
 return g.time<3600?Math.max(1,Math.round(g.time/60))+' мин':(g.time/3600).toFixed(1).replace('.0','')+' ч'}
function status(g){findAll(g.id).forEach(item=>{
  item.classList.toggle('run',running.includes(g.id));item.querySelector('.meta').textContent=meta(g)})}
function setRunning(ids,times){
 running=ids;
 for(const g of games){if(g.source!=='Steam'&&times[g.id])g.time=times[g.id];status(g)}}
let libraryRefreshing=false;
async function libraryChanged(){
 if(libraryRefreshing)return;
 libraryRefreshing=true;
 try{await load();toast('Библиотека обновлена: список установленных игр изменился')}
 catch(e){toast('Не удалось обновить библиотеку')}
 finally{libraryRefreshing=false}
}

function finishCover(tile,img,aspect){
 const ratio=img.naturalWidth/img.naturalHeight;
 if(ratio&&(ratio<aspect*.75||ratio>aspect*1.35)){
  const backdrop=img.cloneNode(false);
  backdrop.className='cover-bg';backdrop.alt='';backdrop.setAttribute('aria-hidden','true');
  tile.insertBefore(backdrop,img);
  img.classList.add('cover-art');
 }
 tile.querySelector('.letter')?.remove();
}
function paint(g,tile,wide){
 tile.querySelectorAll('img,.letter').forEach(n=>n.remove());
 tile.prepend(el('div','letter',g.name[0].toUpperCase()));
 // в широких карточках «Недавних» сначала пробуем горизонтальную картинку
 const sources=[wide&&g.header,g.cover].filter(Boolean);
 if(!sources.length)return;
 const img=el('img');img.loading='lazy';img.draggable=false;
  // В вертикальной карточке заполняем обложкой весь кадр; широкую обрезаем по центру.
  img.onload=()=>finishCover(tile,img,wide?460/215:2/3);
  let retry=0;
  img.onerror=()=>{
   if(!retry++&&sources[0].startsWith('http')){img.src=sources[0]+(sources[0].includes('?')?'&':'?')+'retry=1';return}
   sources.shift();retry=0;
   if(sources.length)img.src=sources[0];else{img.remove();if(!g.searched)search(g)}
  };
 img.src=sources[0];
 tile.querySelector('.letter').after(img);
}
// картинки ищем по одной, чтобы не заваливать Steam запросами
let queue=Promise.resolve();
function search(g){
 g.searched=true;
 queue=queue.then(async()=>{
  const url=await pywebview.api.find_cover(g.id,false);
  if(url){g.cover=url;g.header='';findAll(g.id).forEach(item=>paint(g,item.querySelector('.tile'),!!item.closest('.recent')))}
 }).catch(()=>{});
}
async function play(g){
 if(running.includes(g.id))return toast('Уже запущено');
 const err=await pywebview.api.launch(g.id);
 if(!err&&g.installed){g.last=Date.now()/1000;if(filter==='all')render()}
 toast(err||(g.installed?'Запускаю ':'Открываю установку: ')+g.name)}

const SORTS={best:['Лучшие',(a,b)=>b.score-a.score],discount:['Больше скидка',(a,b)=>b.discount-a.discount||b.score-a.score],
 cheap:['Дешевле',(a,b)=>a.price-b.price||b.score-a.score],popular:['Популярные',(a,b)=>a.rank-b.rank],
 rating:['По отзывам',(a,b)=>b.rating-a.rating||b.reviews-a.reviews]};
let deals=null,dealsBusy=false;
let giveaways=null,giveawaysBusy=false,giftFilter='all',giftHistory=false;
async function loadGiveaways(force=false){
 if(giveawaysBusy)return;giveawaysBusy=true;
 try{giveaways=await pywebview.api.get_giveaways(force)}
 catch(e){giveaways={active:[],history:[],claimed:[],error:'Не удалось получить раздачи'}}
 giveawaysBusy=false;if(filter==='giveaways')drawGiveaways();
}
function giftTime(end){
 if(!end)return 'Срок не указан';
 const left=Math.max(0,end-Date.now()/1000);
 if(!left)return 'Раздача завершена';
 const days=Math.floor(left/86400),hours=Math.floor(left%86400/3600),minutes=Math.floor(left%3600/60);
 return days?`Осталось ${days} д ${hours} ч`:`Осталось ${hours} ч ${minutes} мин`;
}
function giftCard(g,i){
 const card=el('div','store-card gift-card'+(giftHistory?' ended':'')+(giveaways.claimed.includes(g.id)?' claimed':''));
 card.style.animationDelay=Math.min(i*35,450)+'ms';
 const art=el('div','store-art'),copy=el('div','store-info');
 paintDeal(g,art);art.append(el('div','gift-badge',giftHistory?'Завершена':'Бесплатно'));
 copy.append(el('div','store-name',g.name),el('div','store-price',g.store+' · '+giftTime(g.end)));
 const actions=el('div','gift-actions'),claim=el('button','',giveaways.claimed.includes(g.id)?'✓ Уже забрал':'○ Отметить полученной');
 claim.onclick=async e=>{e.stopPropagation();const yes=await pywebview.api.toggle_giveaway_claimed(g.id);
  giveaways.claimed= yes?[...giveaways.claimed,g.id]:giveaways.claimed.filter(id=>id!==g.id);drawGiveaways()};
 actions.append(claim);copy.append(actions);card.append(art,copy);
 card.onclick=()=>pywebview.api.open_giveaway(g.id);
 card.oncontextmenu=e=>{e.preventDefault();showMenu(e,card,[['↗  Открыть раздачу',()=>pywebview.api.open_giveaway(g.id)],
  ['ⓘ  Источник: GamerPower',()=>pywebview.api.open_giveaway(g.id,true)]])};
 return card;
}
function drawGiveaways(){
 closeMenu();const grid=$('#grid'),head=el('div','view-head'),buttons=el('div','gift-filters');
 head.append(el('h2','','Раздачи'),el('p','','Бесплатные игры на ограниченное время. Популярность основана на данных GamerPower.'));
 for(const [key,label] of [['all','Все'],['Epic','Epic'],['Steam','Steam'],['GOG','GOG']]){
  const b=el('button',giftFilter===key?'on':'',label);b.onclick=()=>{giftFilter=key;drawGiveaways()};buttons.append(b)}
 const history=el('button',giftHistory?'on':'',giftHistory?'● История':'○ История');
 history.onclick=()=>{giftHistory=!giftHistory;drawGiveaways()};buttons.append(history);
 const refresh=el('button','','⟳ Обновить');refresh.onclick=()=>loadGiveaways(true);buttons.append(refresh);
 const items=(giftHistory?giveaways?.history:giveaways?.active)||[];
 const q=$('#search').value.trim().toLowerCase();
 const shown=items.filter(g=>(giftFilter==='all'||g.store===giftFilter)&&g.name.toLowerCase().includes(q));
 grid.replaceChildren(head,buttons,...shown.map(giftCard));
 if(!shown.length)grid.append(el('div','empty',giveaways?.error||
  (giveawaysBusy?'Загружаю раздачи...':giftHistory?'История появится после завершения увиденных раздач':'Активных раздач сейчас нет')));
 const credit=el('div','section','Данные: GamerPower.com');credit.style.cursor='pointer';
 credit.onclick=()=>pywebview.api.open_giveaway_source();grid.append(credit);
}
const sortKey=()=>SORTS[settings.deal_sort]?settings.deal_sort:'best';

let wishMode=false,wishIds=new Set(),wishes=null,wishBusy=false;
let storeResults=null,storeQuery='',storeBusy=false,storeError='',storeTimer=0,storeRequest=0;
let recommendations=null,recommendationError='',recommendationBusy=false;
async function loadRecommendations(){
 if(recommendationBusy||recommendations!==null)return;
 recommendationBusy=true;
 try{
  const result=await pywebview.api.get_deals(false);
  const available=(result.deals||[]).filter(d=>!wishIds.has(d.appid));
  const rated=available.filter(d=>d.discount>=30&&d.rating>=70&&d.reviews>=1000);
  recommendations=(rated.length?rated:available).slice(0,8);
  recommendationError=result.error||'';
 }catch(e){recommendations=[];recommendationError='Рекомендации сейчас недоступны'}
 recommendationBusy=false;
 if(filter==='discover'&&!$('#search').value.trim())drawStore();
}
let achievementOverview=null,achievementGame=null,achievementDetail=null,achievementBusy=false,achievementTimer=0;
async function loadDeals(force){
 if(dealsBusy)return;dealsBusy=true;
 if(force)toast('Обновляю скидки...');
 try{
  wishIds=new Set(await pywebview.api.wish_ids());
  const d=await pywebview.api.get_deals(!!force);
  if(d.error)toast(d.error);
  deals=d.deals;
 }catch(e){toast('Не удалось получить скидки');deals=deals||[]}
 dealsBusy=false;
 if(filter==='deals')drawDeals();
}
async function loadWishes(){
 if(wishBusy)return;wishBusy=true;
 try{const d=await pywebview.api.get_wishlist();if(d.error)toast(d.error);wishes=d.deals;
  wishIds=new Set(wishes.map(w=>w.appid))}catch(e){wishes=wishes||[]}
 wishBusy=false;
 if(filter==='deals')drawDeals();
}
async function toggleWish(d){
 wishIds=new Set(await pywebview.api.toggle_wish(d.appid,d.name,d.price,d.discount));
 const added=wishIds.has(d.appid);
 toast(added?'Добавлено в желаемое: '+d.name:'Убрано из желаемого: '+d.name);
 wishes=null;if(filter==='deals')drawDeals();if(filter==='discover')drawStore();if(wishMode)loadWishes();
}
function dealCard(d,i){
 const item=el('div','item'),tile=el('div','tile'),title=el('div','title'),info=el('div','meta');
 item.style.animationDelay=Math.min(i*30,400)+'ms';
 info.append(el('s','',d.old),el('span','',d.new||'цены нет'));
 title.append(el('div','name',d.name),info);
 item.append(title,tile,el('div','deal',d.discount?'−'+d.discount+'%':'без скидки'));
 paintDeal(d,tile);
 if(wishIds.has(d.appid))tile.append(el('div','star','★'));
 item.onclick=()=>openDeal(d);
  item.oncontextmenu=e=>{e.preventDefault();showMenu(e,item,storeActions(d))};
 return item;
}
function storeActions(d){return [
 ['▶  Открыть страницу в Steam',()=>openDeal(d)],
 [wishIds.has(d.appid)?'☆  Убрать из желаемого':'★  Добавить в желаемое',()=>toggleWish(d)],
 ['↗  Открыть в браузере',()=>pywebview.api.open_deal(d.appid,true)],
 ['⧉  Скопировать ссылку',async()=>{try{await navigator.clipboard.writeText(`https://store.steampowered.com/app/${d.appid}/`);toast('Ссылка скопирована')}
  catch(e){toast('Не удалось скопировать ссылку')}}]]}
function storeCard(d,i){
 const card=el('div','store-card'),art=el('div','store-art'),copy=el('div','store-info');
 card.style.animationDelay=Math.min(i*35,450)+'ms';
 paintDeal(d,art);
 if(wishIds.has(d.appid))art.append(el('div','star','★'));
 copy.append(el('div','store-name',d.name));
 const price=el('div','store-price');
 if(d.discount)price.append(el('strong','',`−${d.discount}%`));
 price.append(d.new||'Цена не указана');copy.append(price);card.append(art,copy);
 card.onclick=()=>openDeal(d);
 card.oncontextmenu=e=>{e.preventDefault();showMenu(e,card,storeActions(d))};
 return card;
}
function drawStore(){
 closeMenu();const grid=$('#grid'),query=$('#search').value.trim();
 const head=el('div','view-head');head.append(el('h2','', 'Поиск в Steam'),
  el('p','', 'Найди игру по названию. Правый клик откроет действия; ☆ добавляет в желаемое и включает проверку скидок.'));
 if(!query){
  const label=el('div','section','Выгодные игры сейчас');
  grid.replaceChildren(head,label,...(recommendations||[]).filter(d=>!wishIds.has(d.appid)).map(storeCard));
  if(!recommendations?.length)grid.append(el('div','empty',recommendationError||'Подбираю игры со скидками и хорошими отзывами...'));
  return;
 }
 if(query.length<2){grid.replaceChildren(head,el('div','empty','Введи хотя бы два символа'));return}
 if(storeBusy&&storeQuery!==query){grid.replaceChildren(head,el('div','empty','Ищу в Steam...'));return}
 if(storeQuery!==query||storeResults===null){grid.replaceChildren(head,el('div','empty',storeError||'Ищу в Steam...'));return}
 grid.replaceChildren(head,...storeResults.map(storeCard));
 if(!storeResults.length)grid.append(el('div','empty','Игр не найдено. Попробуй другое название'));
}
async function searchStore(){
 const query=$('#search').value.trim(),request=++storeRequest;
 if(query.length<2){storeResults=null;storeQuery='';storeBusy=false;storeError='';drawStore();return}
 storeBusy=true;drawStore();
 try{
  const found=await pywebview.api.search_store(query);
  if(request!==storeRequest)return;
  storeResults=found;storeQuery=query;storeError=found===null?'Поиск Steam сейчас недоступен':'';
 }catch(e){if(request!==storeRequest)return;storeResults=null;storeQuery=query;storeError='Не удалось выполнить поиск'}
 storeBusy=false;if(filter==='discover')drawStore();
}
function scheduleStore(){clearTimeout(storeTimer);storeRequest++;
 if(filter==='discover'){drawStore();storeTimer=setTimeout(searchStore,320)}}
function drawDeals(){
 closeMenu();
 const grid=$('#grid'),query=$('#search').value.trim(),q=query.toLowerCase();
 $('#sort').textContent='⇅  '+SORTS[sortKey()][0]+(settings.deal_min?` · от ${settings.deal_min}%`:'');
 $('#wish').classList.toggle('on',wishMode);
 const source=wishMode?wishes:deals;
 if(source===null)return grid.replaceChildren(el('div','empty',wishMode?'Узнаю цены...':'Ищу скидки...'));
 const list=source.filter(d=>(wishMode||d.discount>=(settings.deal_min||0))&&d.name.toLowerCase().includes(q))
  .sort(SORTS[sortKey()][1]);
 grid.replaceChildren(...list.map(dealCard));
 if(!list.length)grid.append(el('div','empty',wishMode?'Добавь игру через пункт «Поиск Steam»':'Здесь пока пусто'));
}
function paintDeal(d,tile){
 tile.append(el('div','letter',d.name[0].toUpperCase()));
 const sources=[d.cover,d.fallback].filter((url,i,all)=>url&&all.indexOf(url)===i);
 if(!sources.length)return;
 const img=el('img');img.loading='lazy';img.draggable=false;
 img.onload=()=>finishCover(tile,img,2/3);
 let retry=0;
 img.onerror=()=>{
  if(!retry++&&sources[0].startsWith('http')){img.src=sources[0]+(sources[0].includes('?')?'&':'?')+'retry=1';return}
  sources.shift();retry=0;
  if(sources.length)img.src=sources[0];else img.remove();
 };
 img.src=sources[0];
 tile.append(img);
}
async function openDeal(d){const err=await pywebview.api.open_deal(d.appid);toast(err||'Открываю в Steam: '+d.name)}

function sortMenu(){
 const mark=on=>on?'●  ':'○  ';
 const items=Object.entries(SORTS).map(([key,[text]])=>[mark(key===sortKey())+text,()=>{set('deal_sort',key);drawDeals()}]);
 for(const n of [0,30,50,75])items.push([mark((settings.deal_min||0)===n)+(n?`Скидка от ${n}%`:'Любая скидка'),
  ()=>{set('deal_min',n);drawDeals()},n?'':'split']);
 const box=$('#sort').getBoundingClientRect();
 showMenu({clientX:box.left,clientY:box.bottom+6},null,items);
}

const ORDER={name:['По названию',()=>0],time:['Время в игре',(a,b)=>b.time-a.time],
 last:['Недавно запускал',(a,b)=>b.last-a.last]};
const orderKey=()=>ORDER[settings.sort]?settings.sort:'name';
const byLibrary=(a,b)=>(b.installed-a.installed)||ORDER[orderKey()][1](a,b)||a.name.localeCompare(b.name,'ru');

function gameCard(g,i,wide){
 const item=el('div','item tall'+(g.installed?'':' off')+(running.includes(g.id)?' run':'')),tile=el('div','tile'),title=el('div','title');
 item.dataset.id=g.id;item.style.animationDelay=Math.min(i*30,400)+'ms';
 if(g.favorite)tile.append(el('div','star','★'));
 if(!g.installed)tile.append(el('div','down','⬇'));
 title.append(el('div','name',g.name),el('div','meta',meta(g)));
 tile.append(title);item.append(tile);
 paint(g,tile,wide);
 if(!g.cover&&!g.searched)search(g);
 item.onclick=()=>play(g);
 item.oncontextmenu=e=>{e.preventDefault();openMenu(e,g,item)};
 return item;
}
function achDate(seconds){return seconds?new Date(seconds*1000).toLocaleDateString('ru-RU',{day:'numeric',month:'short',year:'numeric'}):''}
function achIcon(item){const icon=el('img','ach-icon');icon.src=item.icon||'';icon.onerror=()=>icon.style.visibility='hidden';return icon}
function openAchievementGame(appid,name){
 achievementGame={appid,name};achievementDetail=null;render();
 if(!achievementOverview)loadAchievements();
 loadAchievementGame(appid);
}
async function loadAchievementGame(appid,force=false){
 try{const data=await pywebview.api.get_game_achievements(appid,force);
  if(achievementGame&&achievementGame.appid===appid){achievementDetail=data;render();if(data.error)toast(data.error)}}
 catch(e){if(achievementGame&&achievementGame.appid===appid){achievementDetail={items:[],error:'Не удалось получить достижения'};render()}}
}
async function loadAchievements(force=false){
 if(achievementBusy)return;achievementBusy=true;clearTimeout(achievementTimer);
 try{achievementOverview=await pywebview.api.get_achievement_overview(force)}
 catch(e){achievementOverview={games:[],recent:[],error:'Не удалось загрузить достижения',busy:false}}
  achievementBusy=false;if(filter==='achievements'&&!achievementGame)render();
 if(filter==='achievements'&&achievementOverview.busy)achievementTimer=setTimeout(()=>loadAchievements(),1500);
}
function drawAchievements(){
 closeMenu();const grid=$('#grid');grid.replaceChildren();
 const head=el('div','ach-head'),heading=el('div');
 head.append(heading);grid.append(head);
 if(achievementGame){
  heading.append(el('h2','',achievementGame.name),el('p','',achievementDetail?.items?.length?
   `${achievementDetail.items.filter(a=>a.unlocked).length} из ${achievementDetail.items.length} достижений получено`:'Достижения Steam'));
  const back=el('button','ghost','← Все достижения');back.onclick=()=>{achievementGame=null;achievementDetail=null;render()};head.prepend(back);
  const refresh=el('button','ghost','⟳ Обновить');refresh.onclick=()=>{achievementDetail=null;render();loadAchievementGame(achievementGame.appid,true)};head.append(refresh);
  if(!achievementDetail){grid.append(el('div','ach-empty','Загружаю достижения игры...'));return}
  if(achievementDetail.error)grid.append(el('div','ach-empty',achievementDetail.error));
  if(!achievementDetail.items.length){grid.append(el('div','ach-empty','У этой игры нет доступных достижений'));return}
  const list=el('div','ach-list');
  const items=[...achievementDetail.items].sort((a,b)=>(b.unlocked-a.unlocked)||(b.time-a.time)||a.name.localeCompare(b.name,'ru'));
  items.forEach((a,i)=>{const row=el('div','ach-row'+(a.unlocked?'':' locked')),copy=el('div','ach-copy');
   row.style.animationDelay=Math.min(i*22,420)+'ms';
   copy.append(el('b','',a.name),el('span','',a.description||'Без описания'));
   row.append(achIcon(a),copy,el('div','ach-date',a.unlocked?achDate(a.time):'Не получено'));list.append(row)});
  grid.append(list);return;
 }
 heading.append(el('h2','','Достижения'),el('p','',achievementOverview?.busy?
  `Обновляю игры: ${achievementOverview.done} из ${achievementOverview.total}`:'Последние открытия и прогресс по играм Steam'));
 const refresh=el('button','ghost','⟳ Обновить');refresh.onclick=()=>loadAchievements(true);head.append(refresh);
 if(!achievementOverview){grid.append(el('div','ach-empty','Собираю достижения Steam...'));return}
 if(achievementOverview.error)grid.append(el('div','ach-empty',achievementOverview.error));
  const recent=(achievementOverview.recent||[]).slice(0,6);
 grid.append(el('div','ach-heading','Последние достижения'));
 if(recent.length){const feed=el('div','ach-feed');recent.forEach((a,i)=>{
  const card=el('button','ach-event'),copy=el('div','ach-copy');card.style.animationDelay=Math.min(i*20,400)+'ms';
  copy.append(el('b','',a.name),el('span','',`${a.game} · ${achDate(a.time)}`));
  card.append(achIcon(a),copy);card.onclick=()=>openAchievementGame(a.appid,a.game);feed.append(card)});grid.append(feed)}
 else grid.append(el('div','ach-empty',achievementOverview.busy?'Первые достижения появятся по мере проверки игр':'Пока нет полученных достижений с датой'));
 grid.append(el('div','ach-heading','Игры с достижениями'));
 const cards=(achievementOverview.games||[]).filter(g=>g.total);
 if(cards.length){const area=el('div','ach-games');cards.forEach((g,i)=>{
  const card=el('button','ach-game'),cover=el('img'),copy=el('div');card.style.animationDelay=Math.min(i*25,400)+'ms';
  cover.src=g.cover;cover.onerror=()=>cover.style.visibility='hidden';
  copy.append(el('b','',g.name),el('small','',`${g.unlocked} / ${g.total} · ${Math.round(g.unlocked/g.total*100)}%`));
  const progress=el('div','ach-progress'),bar=el('i');bar.style.width=(g.unlocked/g.total*100)+'%';progress.append(bar);copy.append(progress);
  card.append(cover,copy);card.onclick=()=>openAchievementGame(g.appid,g.name);area.append(card)});grid.append(area)}
 else grid.append(el('div','ach-empty',achievementOverview.busy?'Проверяю библиотеку...':'Игры с достижениями пока не найдены'));
}
function render(){
 closeMenu();
 const isDeals=filter==='deals',isStore=filter==='discover',isGift=filter==='giveaways',isAchievements=filter==='achievements',grid=$('#grid');
 grid.classList.toggle('deals',isDeals);grid.classList.toggle('tall',!isDeals);
 grid.classList.toggle('store',isStore);grid.classList.toggle('achievements',isAchievements);
 grid.classList.toggle('giveaways',isGift);
 $('#reload').hidden=$('#wish').hidden=!isDeals;
 $('#add').hidden=isDeals||isStore||isGift||isAchievements;
 $('#onlybox').hidden=filter==='off'||isDeals||isStore||isGift||isAchievements;
 $('#sort').hidden=isStore||isGift||isAchievements;
 $('#search').hidden=isAchievements;
 if(isStore){drawStore();return}
 if(isGift){drawGiveaways();return}
 if(isAchievements){drawAchievements();return}
 if(isDeals){drawDeals();if(deals===null||!deals.length)loadDeals();return}
 $('#sort').textContent='⇅  '+ORDER[orderKey()][0];
 const q=$('#search').value.toLowerCase();
 const match=g=>filter==='off'?!g.installed:
  (!settings.only_installed||g.installed)&&(filter==='all'||(filter==='fav'?g.favorite:g.source===filter));
 const list=games.filter(g=>match(g)&&g.name.toLowerCase().includes(q)).sort(byLibrary);
 const recent=filter==='all'&&!q?games.filter(g=>g.installed&&g.last).sort((a,b)=>b.last-a.last).slice(0,3):[];
 const parts=[];
 if(recent.length){
  const row=el('div','recent');row.append(...recent.map((g,i)=>gameCard(g,i,true)));
  parts.push(el('div','section','Недавние'),row,el('div','section','Все игры · '+list.length));
 }
 grid.replaceChildren(...parts,...list.map((g,i)=>gameCard(g,i)));
 if(!list.length)grid.append(el('div','empty','Здесь пока пусто'));
}

function closeMenu(){$('#menu').classList.remove('show');if(current)current.classList.remove('active');current=null}
function openMenu(e,g,item){
 const actions=[
  [g.installed?'▶  Играть':'⬇  Установить',()=>play(g)],
  [g.favorite?'☆  Убрать из избранного':'★  В избранное',async()=>{
    await pywebview.api.toggle_favorite(g.id);g.favorite=!g.favorite;render()}],
  ['🖼  Сменить обложку',async()=>{const url=await pywebview.api.pick_cover(g.id);if(url){g.cover=url;render()}}],
  ['⟳  Найти обложку заново',async()=>{toast('Ищу обложку...');const url=await pywebview.api.find_cover(g.id,true);
    if(url){g.cover=url;render();toast('Обложка обновлена')}else toast('Не нашлась. Попробуй переименовать')}],
  ['✎  Переименовать',()=>{$('#modal').classList.add('show');$('#newname').value=g.name;$('#newname').select();
    $('#ok').onclick=async()=>{await pywebview.api.rename(g.id,$('#newname').value);
     $('#modal').classList.remove('show');load()}}],
  ...(g.installed?[['📁  Открыть папку игры',async()=>{const err=await pywebview.api.open_folder(g.id);if(err)toast(err)}]]:[]),
   ...(g.source==='Steam'?[['◈  Достижения',()=>{document.querySelector('.tab.on').classList.remove('on');
     document.querySelector('.tab[data-f="achievements"]').classList.add('on');filter='achievements';
     openAchievementGame(g.id.split(':')[1],g.name)}]]:[]),
  ['✕  Убрать из списка',async()=>{await pywebview.api.hide(g.id);load()},'danger']];
 showMenu(e,item,actions);
}
function showMenu(e,item,actions){
 closeMenu();current=item;if(item)item.classList.add('active');
 const menu=$('#menu');
 menu.replaceChildren(...actions.map(([text,run,cls])=>{const b=el('button',cls,text);
  b.onclick=()=>{closeMenu();run()};return b}));
 menu.style.left=Math.min(e.clientX,innerWidth-menu.offsetWidth-8)+'px';
 menu.style.top=Math.min(e.clientY,innerHeight-menu.offsetHeight-8)+'px';
 menu.classList.add('show');
}
document.addEventListener('mousedown',e=>{if(!$('#menu').contains(e.target))closeMenu()});
document.addEventListener('contextmenu',e=>e.preventDefault());
const closeModals=()=>document.querySelectorAll('.modal').forEach(m=>m.classList.remove('show'));
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'){closeMenu();closeModals()}
 if(e.key==='Enter'&&$('#modal').classList.contains('show'))$('#ok').click()});
document.querySelectorAll('.modal').forEach(m=>m.onmousedown=e=>{if(e.target===m)closeModals()});
$('#grid').onscroll=closeMenu;

function apply(s){
 settings=s;accent(s.accent);
 document.documentElement.style.setProperty('--tile',s.tile+'px');
 $('#only').checked=s.only_installed;$('#tile').value=s.tile;
 $('#auto').checked=s.autostart;$('#mini').checked=s.minimize_on_launch;$('#key').value=s.steam_key;
  $('#alertmin').value=s.wish_alert_min;$('#alertlabel').textContent='Уведомлять о скидке от '+s.wish_alert_min+'%';
 $('#sid').textContent=s.steam_id?'Steam ID найден: '+s.steam_id:'Войди в Steam, чтобы определить ID';
 $('#restore').textContent=`Вернуть скрытые (${s.hidden})`;
 $('#custom').value=s.accent;$('#patop').value=s.pattern_op;$('#drift').checked=s.drift;$('#bgdim').value=s.bg_dim;
 applyBackground();markChips()}
async function load(){
 const d=await pywebview.api.get_games();games=d.games;running=d.running;apply(d.settings);
 $('#ver').textContent='v. '+d.version;render()}
async function owned(){const r=await pywebview.api.refresh_owned();if(r.error)toast(r.error);if(r.changed)load()}
async function set(name,value){
 settings[name]=value;const err=await pywebview.api.set_setting(name,value);
 if(err){toast(err);apply(await pywebview.api.settings())}}

document.querySelectorAll('.tab[data-f]').forEach(t=>t.onclick=async()=>{
 document.querySelector('.tab.on').classList.remove('on');t.classList.add('on');filter=t.dataset.f;
 $('#search').value='';$('#search').placeholder=filter==='discover'?'Название игры в Steam...':'Поиск игры...';
 render();
 if(filter==='deals'&&deals!==null)loadDeals();
  if(filter==='giveaways')loadGiveaways();
  if(filter==='discover'){wishIds=new Set(await pywebview.api.wish_ids());drawStore();loadRecommendations();$('#search').focus()}
 if(filter==='achievements')loadAchievements()});
const THEMES=[['Белая','#ffffff'],['Фиолет','#8b5cf6'],['Синяя','#3b82f6'],['Изумруд','#10b981'],
 ['Розовая','#ec4899'],['Алая','#ef4444'],['Янтарь','#f59e0b'],['Лёд','#67e8f9']];
const svg=(w,h,body)=>({w,h,url:`url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' width='${w}' height='${h}' fill='none' stroke='black' stroke-width='1.2'>${body}</svg>`)}")`});
const PATTERNS={none:['Без узора',null],
 dots:['Точки',svg(22,22,"<circle cx='11' cy='11' r='1.4' fill='black'/>")],
 grid:['Сетка',svg(36,36,"<path d='M36 0H0V36'/>")],
 topo:['Топография',svg(160,80,"<path d='M0 20C40 0 60 45 100 28S140 5 160 20M0 45C30 30 70 70 110 52S145 32 160 45M0 68C45 55 65 90 105 74S140 58 160 68'/>")],
 hex:['Соты',svg(42,72,"<path d='M21 0L42 12V36L21 48L0 36V12ZM21 48V72'/>")],
 flakes:['Снежинки',svg(90,90,"<path d='M20 10v22M10.5 15.5l19 11M10.5 26.5l19-11M65 57v14M59 60.5l12 7M59 67.5l12-7'/>")]};
const EFFECTS={none:'Нет',snow:'Снег',leaves:'Листья',rain:'Дождь',stars:'Звёзды'};
let background='';
function chip(box,key,text,onclick,color){const b=el('button');b.dataset.key=key;
 if(color){const dot=el('i');dot.style.background=color;b.append(dot)}
 b.append(text);b.onclick=onclick;$(box).append(b)}
function markChips(){
 const mark=(box,key)=>document.querySelectorAll(box+' button').forEach(b=>b.classList.toggle('on',b.dataset.key===key));
 mark('#themes',settings.accent);mark('#patterns',settings.pattern);mark('#effects',settings.effect)}
function applyBackground(){
 const root=document.documentElement.style,pat=$('#pat'),shape=(PATTERNS[settings.pattern]||PATTERNS.none)[1];
 pat.hidden=!shape;
 if(shape){
  pat.style.webkitMaskImage=pat.style.maskImage=shape.url;
  pat.style.webkitMaskSize=pat.style.maskSize=`${shape.w}px ${shape.h}px`;
  // смещение ровно на одну плитку, поэтому повтор незаметен
  root.setProperty('--px',shape.w+'px');root.setProperty('--py',shape.h+'px');root.setProperty('--speed',shape.w/4+'s');
  pat.style.opacity=settings.pattern_op/100;
 }
 document.body.classList.toggle('drift',!!settings.drift);
 $('#bgimg').hidden=!background;$('#bgimg').style.backgroundImage=background?`url("${background}")`:'';
 root.setProperty('--dim',settings.bg_dim/100);
}
const look=(name,value)=>{set(name,value);if(name==='accent'){accent(value);$('#custom').value=value}applyBackground();markChips()};
THEMES.forEach(([text,color])=>chip('#themes',color,text,()=>look('accent',color),color));
Object.entries(PATTERNS).forEach(([key,[text]])=>chip('#patterns',key,text,()=>look('pattern',key)));
Object.entries(EFFECTS).forEach(([key,text])=>chip('#effects',key,text,()=>look('effect',key)));
$('#custom').oninput=e=>accent(e.target.value);
$('#custom').onchange=e=>look('accent',e.target.value);
$('#patop').oninput=e=>$('#pat').style.opacity=e.target.value/100;
$('#patop').onchange=e=>look('pattern_op',+e.target.value);
$('#drift').onchange=e=>look('drift',e.target.checked);
$('#bgpick').onclick=async()=>{const url=await pywebview.api.pick_background();if(url){background=url;applyBackground()}};
$('#bgclear').onclick=async()=>{await pywebview.api.clear_background();background='';applyBackground()};
$('#bgdim').oninput=e=>document.documentElement.style.setProperty('--dim',e.target.value/100);
$('#bgdim').onchange=e=>look('bg_dim',+e.target.value);

// обновления
let updateState=null,updateDismissed='';
function showUpdate(state){
 updateState=state;
 const note=$('#update-notice'),side=$('#upd'),action=$('#update-action');
 if(!state?.version){note.hidden=true;side.hidden=true;return}
 note.hidden=updateDismissed===state.version;
 side.hidden=false;
 $('#update-title').textContent='Доступно обновление '+state.version;
 const status=state.status;
 $('#update-text').textContent=status==='ready'?'Обновление загружено. Установить сейчас?':
  status==='error'?'Не удалось скачать обновление. Нажми, чтобы попробовать снова.':
  status==='available'?'Обновление доступно в собранном приложении.':
  'Скачиваю обновление в фоне: '+(state.progress||0)+'%';
 $('#update-bar').style.width=(status==='ready'?100:state.progress||0)+'%';
 $('#update-action').hidden=status==='downloading'||status==='available';
 action.textContent=status==='error'?'Повторить загрузку':'Установить обновление';
 side.disabled=status==='downloading'||status==='available';
 side.textContent=status==='ready'?'⬆ Установить '+state.version:
  status==='error'?'⟳ Повторить загрузку':
  status==='available'?'⬆ Доступна версия '+state.version:
  '⬇ Загрузка '+(state.progress||0)+'%';
 side.style.setProperty('--download',(state.progress||0)+'%');
}
async function checkUpdate(manual){
 const r=await pywebview.api.check_update();
 showUpdate(r);
 if(manual)toast(r.error||(r.version?'Есть новая версия: '+r.version:'У тебя последняя версия'))}
$('#checkupd').onclick=()=>checkUpdate(true);
$('#update-close').onclick=()=>{updateDismissed=updateState?.version||'';$('#update-notice').hidden=true};
async function updateAction(){
 if(updateState?.status==='error'){await checkUpdate(true);return}
 if(updateState?.status!=='ready')return;
 const err=await pywebview.api.install_update();
 if(err)toast(err);
}
$('#update-action').onclick=updateAction;
$('#upd').onclick=updateAction;
$('#gear').onclick=async()=>{apply(await pywebview.api.settings());$('#prefs').classList.add('show')};
document.querySelectorAll('#prefs .prefs-tab').forEach(button=>button.onclick=()=>{
 document.querySelectorAll('#prefs .prefs-tab').forEach(tab=>tab.classList.toggle('on',tab===button));
 document.querySelectorAll('#prefs .prefs-panel').forEach(panel=>panel.hidden=panel.dataset.pane!==button.dataset.pane);
 $('#prefs .prefs-scroll').scrollTop=0;
});
$('#done').onclick=closeModals;
$('#only').onchange=e=>{set('only_installed',e.target.checked);render()};
$('#tile').oninput=e=>document.documentElement.style.setProperty('--tile',e.target.value+'px');
$('#tile').onchange=e=>set('tile',+e.target.value);
$('#auto').onchange=e=>set('autostart',e.target.checked);
$('#mini').onchange=e=>set('minimize_on_launch',e.target.checked);
$('#getkey').onclick=()=>pywebview.api.open_key_page();
$('#savekey').onclick=async()=>{await set('steam_key',$('#key').value);toast('Ключ сохранён');owned()};
$('#alertmin').oninput=e=>$('#alertlabel').textContent='Уведомлять о скидке от '+e.target.value+'%';
$('#alertmin').onchange=e=>set('wish_alert_min',+e.target.value);
$('#restore').onclick=async()=>{await pywebview.api.restore_hidden();closeModals();load()};
$('#recover').onclick=async()=>{await pywebview.api.reset_covers();closeModals();toast('Ищу обложки...');load()};
$('#move').onclick=async()=>{const err=await pywebview.api.move_client();if(err)toast(err)};
$('#search').oninput=()=>filter==='discover'?scheduleStore():render();
// начал печатать: сразу поиск, Enter запускает первую игру
document.addEventListener('keydown',e=>{
 const typing=document.activeElement&&document.activeElement.matches('input[type=text],input[type=password]');
  if(!typing&&filter!=='achievements'&&e.key.length===1&&e.key!==' '&&!e.ctrlKey&&!e.altKey&&!e.metaKey&&!document.querySelector('.modal.show'))$('#search').focus();
 else if(e.key==='Enter'&&document.activeElement===$('#search')&&$('#search').value){
   if(filter==='discover'){clearTimeout(storeTimer);searchStore()}
   else{const first=$('#grid > .item');if(first)first.click()}}});
$('#wish').onclick=()=>{wishMode=!wishMode;drawDeals();if(wishMode)loadWishes()};
$('#sort').onclick=()=>{
 if(filter==='deals')return sortMenu();
 const box=$('#sort').getBoundingClientRect();
 showMenu({clientX:box.left,clientY:box.bottom+6},null,Object.entries(ORDER).map(([key,[text]])=>
  [(key===orderKey()?'●  ':'○  ')+text,()=>{set('sort',key);render()}]))};
$('#reload').onclick=()=>{if(wishMode){wishes=null;drawDeals();loadWishes()}else loadDeals(true)};
$('#add').onclick=async()=>{if(await pywebview.api.add_game())load()};

const canvas=$('#snow'),ctx=canvas.getContext('2d');
function resize(){canvas.width=innerWidth;canvas.height=innerHeight}
addEventListener('resize',resize);resize();
const flakes=Array.from({length:70},()=>({x:Math.random(),y:Math.random(),r:.6+Math.random()*1.8,p:Math.random()*6.3}));
let last=0;
const DRAW={
 snow(f,now,dt){f.y+=dt*(12+f.r*14)/canvas.height;ctx.fillStyle='#fff';ctx.beginPath();
  ctx.arc(f.x*canvas.width+Math.sin(now/1400+f.p)*14,f.y*canvas.height,f.r,0,6.3);ctx.fill()},
 leaves(f,now,dt){f.y+=dt*(16+f.r*12)/canvas.height;ctx.fillStyle=settings.accent;ctx.globalAlpha*=.7;ctx.beginPath();
  ctx.ellipse(f.x*canvas.width+Math.sin(now/900+f.p)*30,f.y*canvas.height,f.r*3,f.r*1.4,now/700+f.p,0,6.3);ctx.fill()},
 rain(f,now,dt){f.y+=dt*(260+f.r*140)/canvas.height;ctx.strokeStyle='#9bb8d8';ctx.globalAlpha*=.6;ctx.beginPath();
  const x=f.x*canvas.width,y=f.y*canvas.height;ctx.moveTo(x,y);ctx.lineTo(x-1,y+7+f.r*5);ctx.stroke()},
 stars(f,now){ctx.fillStyle='#fff';ctx.globalAlpha*=.5+.5*Math.sin(now/900+f.p*3);ctx.beginPath();
  ctx.arc(f.x*canvas.width,f.y*canvas.height,f.r*.8,0,6.3);ctx.fill()}
};
function effects(now){
 const dt=Math.min((now-last)/1000,.05);last=now;
 if(!document.hidden&&!paused){
  ctx.clearRect(0,0,canvas.width,canvas.height);
  const draw=DRAW[settings.effect];
  if(draw)for(const f of flakes){
   ctx.globalAlpha=.25+f.r*.22;draw(f,now,dt);
   if(f.y>1.02){f.y=-.02;f.x=Math.random()}
  }
 }
 requestAnimationFrame(effects);
}
requestAnimationFrame(effects);
function playEnter(){const b=document.body;b.classList.remove('enter');void b.offsetWidth;b.classList.add('enter');
 setTimeout(()=>b.classList.remove('enter'),1200)}
function setPaused(value){const was=paused;paused=value;document.body.classList.toggle('paused',value);if(was&&!value)playEnter()}
setTimeout(()=>document.body.classList.remove('enter'),1200);
setTimeout(()=>document.body.classList.remove('booting'),1300);
window.addEventListener('pywebviewready',async()=>{
 await load();
 background=await pywebview.api.get_background();applyBackground();
 if(!settings.welcomed){set('welcomed',true);if(settings.steam_id&&!settings.steam_key)$('#prefs').classList.add('show')}
 owned();checkUpdate(false);
 setInterval(()=>checkUpdate(false),3*3600*1000)});
</script></body></html>
"""


def logo_image():
    return Image.open(io.BytesIO(base64.b64decode(LOGO)))


def single_instance(retry):
    """Второй запуск не открывает копию, а показывает уже открытый клиент."""
    server = socket.socket()
    for _ in range(100 if retry else 1):
        try:
            server.bind(("127.0.0.1", PORT))
            server.listen()
            return server
        except OSError:
            time.sleep(0.1)
    try:
        socket.create_connection(("127.0.0.1", PORT), timeout=2).close()
    except OSError:
        return server  # порт занят чем-то другим, работаем без этой проверки
    sys.exit(0)


def listen(server, api):
    while True:
        try:
            server.accept()[0].close()
            api._show()
        except OSError:
            return


def remove_old(folder):
    # удаляем только файлы самого клиента, ничего лишнего в папке не трогаем
    old = Path(folder)
    for _ in range(50):
        try:
            (old / "FROLOW.exe").unlink(missing_ok=True)
            break
        except OSError:
            time.sleep(0.2)
    else:
        return
    shutil.rmtree(old / "_internal", ignore_errors=True)
    try:
        old.rmdir()
    except OSError:
        pass


def main():
    if "--make-icon" in sys.argv:
        logo_image().save("logo.ico", sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
        Path("version.iss").write_text(f'#define Ver "{VERSION}"\n', encoding="ascii")
        return
    moved = sys.argv[sys.argv.index("--moved-from") + 1] if "--moved-from" in sys.argv else ""
    server = single_instance(retry=bool(moved) or "--updated" in sys.argv)
    if getattr(sys, "frozen", False) and autostart():
        autostart(True)  # после установки в другую папку автозапуск смотрит на новый .exe
    if moved:
        threading.Thread(target=remove_old, args=(moved,), daemon=True).start()
    api = Api()
    api._window = window = webview.create_window(
        "FROLOW CLIENT", html=HTML, js_api=api, width=1100, height=700, min_size=(820, 560),
        frameless=True, easy_drag=False, background_color="#050505", hidden="--tray" in sys.argv)
    window.events.closing += api._on_closing
    api._tray = pystray.Icon("frolow", logo_image(), "FROLOW CLIENT", pystray.Menu(
        pystray.MenuItem("Открыть", lambda: api._show(), default=True),
        pystray.MenuItem("Выход", lambda: api._quit())))
    threading.Thread(target=api._tray.run, daemon=True).start()
    threading.Thread(target=listen, args=(server, api), daemon=True).start()
    threading.Thread(target=api._monitor, daemon=True).start()
    threading.Thread(target=api._watch_library, daemon=True).start()
    threading.Thread(target=api._watch_wishlist, daemon=True).start()
    webview.start()
    api._quitting = True
    api._tray.stop()


if __name__ == "__main__":
    main()
