import json
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import Mock, patch
import hashlib

import frolow


class AchievementTests(unittest.TestCase):
    def test_giveaways_sort_by_popularity_and_keep_claimed_history(self):
        now = frolow.time.time()
        from datetime import datetime, timezone, timedelta
        def item(number, users, end):
            return {"id": number, "title": f"Game {number} (Steam) Giveaway", "type": "Game",
                    "platforms": "PC, Steam", "users": users,
                    "end_date": datetime.fromtimestamp(end, timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                    "open_giveaway_url": f"https://www.gamerpower.com/open/game-{number}",
                    "gamerpower_url": f"https://www.gamerpower.com/game-{number}"}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "giveaways.json"
            first = [item(1, 200, now + 3600), item(2, 900, now + 3600)]
            with patch.object(frolow, "GIVEAWAYS", path), \
                    patch.object(frolow, "fetch", side_effect=[json.dumps(first).encode(), b"[]"]):
                api = frolow.Api()
                self.assertEqual([g["id"] for g in api.get_giveaways()["active"]], ["2", "1"])
                self.assertTrue(api.toggle_giveaway_claimed("2"))
                with patch.object(frolow.time, "time", return_value=now + 7200):
                    result = api.get_giveaways(force=True)
                self.assertIn("2", result["claimed"])
                self.assertEqual([g["id"] for g in result["history"]], ["1", "2"])
            self.assertTrue(path.is_file())
    def test_sidebar_order_and_achievement_feed_limit(self):
        import re
        menu = re.findall(r'data-f="([^"]+)"', frolow.HTML)
        self.assertEqual(menu[:5], ["all", "discover", "deals", "giveaways", "achievements"])
        self.assertIn("['all','Все']", frolow.HTML)
        self.assertIn("['fav','Избранное']", frolow.HTML)
        self.assertIn("recent[:6]", Path(frolow.__file__).read_text(encoding="utf-8"))

    def test_game_page_uses_real_steam_gallery(self):
        api = frolow.Api()
        api._games = {"steam:42": {"source": "Steam", "name": "Test"}}
        payload = {"42": {"success": True, "data": {"short_description": "<b>Adventure</b>",
                   "screenshots": [{"path_full": "https://example.com/shot.jpg"}],
                   "movies": [{"name": "Trailer", "thumbnail": "http://example.com/trailer.jpg"}],
                   "genres": [{"description": "Adventure"}], "developers": ["Studio"]}}}
        with patch.object(frolow, "fetch", return_value=json.dumps(payload).encode()):
            details = api.game_details("steam:42")
        self.assertEqual(details["screenshots"], ["https://example.com/shot.jpg"])
        self.assertEqual(details["trailers"][0]["name"], "Trailer")
        self.assertEqual(details["trailers"][0]["poster"], "https://example.com/trailer.jpg")
        self.assertEqual(details["description"], "Adventure")

    def test_stop_game_only_terminates_identified_process(self):
        api = frolow.Api()
        api._games = {"custom:one": {"installed": True, "exe": "C:/Games/One.exe"}}
        game_proc = Mock(pid=1234)
        with patch.object(frolow, "game_processes", return_value=[game_proc]), \
             patch.object(frolow.psutil, "wait_procs", return_value=([game_proc], [])):
            result = api.stop_game("custom:one", force=True)
        game_proc.terminate.assert_called_once()
        self.assertTrue(result["stopped"])

    def test_steam_friends_display_game_status(self):
        api = frolow.Api()
        listing = {"friendslist": {"friends": [{"steamid": "1"}, {"steamid": "2"}]}}
        players = {"response": {"players": [
            {"steamid": "1", "personaname": "Offline", "personastate": 0},
            {"steamid": "2", "personaname": "Playing", "personastate": 1,
             "gameextrainfo": "Some Game", "gameid": "42"}]}}
        with patch.object(frolow, "load_config", return_value={"steam_key": "key"}), \
             patch.object(frolow, "steam_id", return_value="123"), \
             patch.object(frolow, "fetch", side_effect=[json.dumps(listing).encode(), json.dumps(players).encode()]):
            result = api.get_friends()
        self.assertEqual([f["name"] for f in result["friends"]], ["Playing", "Offline"])
        self.assertEqual(result["friends"][0]["game"], "Some Game")

    def test_logo_does_not_make_webview_html_too_large(self):
        self.assertLess(len(frolow.HTML.encode("utf-8")), 500_000)
        self.assertEqual(frolow.HTML.count("data:image/png;base64,"), 1)

    def test_update_download_streams_and_reports_progress(self):
        payload = b"setup-content" * 100
        with tempfile.TemporaryDirectory() as directory:
            release = {"url": "https://github.com/example/setup", "size": len(payload),
                       "digest": "sha256:" + hashlib.sha256(payload).hexdigest()}
            progress = []
            with patch.object(frolow.tempfile, "mkdtemp", return_value=directory), \
                    patch.object(frolow.urllib.request, "urlopen", return_value=BytesIO(payload)):
                path = frolow.download_setup(release, progress.append)
            self.assertEqual(path.read_bytes(), payload)
            self.assertEqual(progress[-1], 100)

    def test_update_downloads_in_background_and_installs_cached_setup(self):
        release = {"version": "9.0.0", "url": "https://github.com/example/setup",
                   "size": 12, "digest": ""}
        with tempfile.TemporaryDirectory() as directory:
            setup = Path(directory) / frolow.SETUP_NAME
            setup.write_bytes(b"valid setup")
            api = frolow.Api()
            api._window = Mock()
            with patch.object(frolow, "latest_release", return_value=release), \
                    patch.object(frolow.sys, "frozen", True, create=True), \
                    patch.object(frolow.threading, "Thread") as thread:
                self.assertEqual(api.check_update()["status"], "downloading")
                thread.return_value.start.assert_called_once()
            with patch.object(frolow, "download_setup", return_value=setup):
                api._download_update(release)
            self.assertEqual(api._update_state["status"], "ready")
            with patch.object(frolow.sys, "frozen", True, create=True), \
                    patch.object(frolow.subprocess, "Popen") as launch, \
                    patch.object(api, "_quit"):
                self.assertEqual(api.install_update(), "")
            self.assertEqual(launch.call_args.args[0][0], str(setup))

    def test_library_watcher_notifies_when_installed_games_change(self):
        api = object.__new__(frolow.Api)
        api._quitting = False
        api._library_signature = None
        api._window = Mock()
        before = [{"id": "Steam:1", "folder": "C:/Games/One"}]
        after = before + [{"id": "Steam:2", "folder": "C:/Games/Two"}]
        ticks = 0

        def advance(_):
            nonlocal ticks
            ticks += 1
            if ticks > 90:
                raise StopIteration

        with patch.object(frolow, "scan_steam", side_effect=[before, after]), \
                patch.object(frolow, "scan_epic", return_value=[]), \
                patch.object(frolow.time, "sleep", side_effect=advance):
            with self.assertRaises(StopIteration):
                api._watch_library()
        api._window.evaluate_js.assert_called_once_with("libraryChanged()")

    def test_cover_lookup_uses_exact_steam_app_id(self):
        with patch.object(frolow, "fetch", return_value=b"") as fetch:
            cover = frolow.search_cover("Steam:42", "An Ambiguous Title")
        self.assertEqual(cover, f"{frolow.STEAM_CDN}/42/library_600x900.jpg")
        fetch.assert_called_once_with(cover, "HEAD")

    def test_wishlist_alerts_only_when_discount_crosses_threshold_or_price_falls(self):
        wishlist = {"42": {"name": "Тестовая игра"}}
        small = {"42": {"discount_percent": 20, "final": 800}}
        good = {"42": {"discount_percent": 40, "final": 600}}
        better = {"42": {"discount_percent": 50, "final": 500}}
        self.assertEqual(frolow.price_drops(wishlist, small, 30), [])
        self.assertEqual(len(frolow.price_drops(wishlist, good, 30)), 1)
        self.assertEqual(frolow.price_drops(wishlist, good, 30), [])
        self.assertEqual(len(frolow.price_drops(wishlist, better, 30)), 1)

    def test_merges_steam_schema_and_player_progress(self):
        schema = {"game": {"availableGameStats": {"achievements": [
            {"name": "FIRST", "displayName": "Первый шаг", "description": "Начать игру",
             "icon": "unlocked.png", "icongray": "locked.png"},
            {"name": "SECRET", "displayName": "Секрет", "description": "Скрытый путь",
             "hidden": 1, "icon": "secret.png", "icongray": "secret_gray.png"},
        ]}}}
        player = {"playerstats": {"success": True, "achievements": [
            {"apiname": "FIRST", "achieved": 1, "unlocktime": 1234567890},
            {"apiname": "SECRET", "achieved": 0, "unlocktime": 0},
        ]}}
        with patch.object(frolow, "fetch", side_effect=[json.dumps(schema).encode(), json.dumps(player).encode()]):
            result = frolow.fetch_achievements("test-key", "7656119", "42", "Тестовая игра")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["items"][0]["name"], "Первый шаг")
        self.assertEqual(result["items"][0]["time"], 1234567890)
        self.assertEqual(result["items"][0]["icon"], "unlocked.png")
        self.assertEqual(result["items"][1]["name"], "Скрытое достижение")
        self.assertEqual(result["items"][1]["description"], "Откроется после получения")

    def test_cache_is_saved_and_reused_for_same_steam_account(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "config.json"
            cache = Path(directory) / "achievements.json"
            config.write_text(json.dumps({"steam_key": "test-key", "owned": [
                {"appid": "42", "name": "Тестовая игра"}]}), encoding="utf-8")
            fresh = {"name": "Тестовая игра", "status": "ok", "updated": 99999999999,
                     "items": [{"id": "FIRST", "name": "Первый шаг", "description": "", "icon": "",
                                "unlocked": True, "time": 1234567890}]}
            with patch.object(frolow, "CONFIG", config), patch.object(frolow, "ACHIEVEMENTS", cache), \
                    patch.object(frolow, "steam_id", return_value="7656119"), \
                    patch.object(frolow, "scan_steam", return_value=[]), \
                    patch.object(frolow, "fetch_achievements", return_value=fresh) as fetch:
                api = frolow.Api()
                self.assertEqual(api.get_game_achievements("42")["items"][0]["name"], "Первый шаг")
                self.assertEqual(api.get_game_achievements("42")["items"][0]["name"], "Первый шаг")
                self.assertEqual(fetch.call_count, 1)
                self.assertEqual(json.loads(cache.read_text(encoding="utf-8"))["steam_id"], "7656119")


if __name__ == "__main__":
    unittest.main()
