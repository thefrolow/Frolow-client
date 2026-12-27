import unittest
import json
from unittest.mock import patch

import frolow


class CurrencyTests(unittest.TestCase):
    def test_tenge_choice_prefers_kazakhstan_and_shows_ruble_estimate(self):
        ru = {"final": 10000, "final_formatted": "100 ₽"}
        kz = {"final": 250000, "final_formatted": "2 500 ₸"}
        with patch.object(frolow, "kzt_to_rub_rate", return_value=0.2):
            shown = frolow.display_price(ru, kz, currency="KZT")
        self.assertEqual(shown["price_region"], "KZ")
        self.assertEqual(shown["final_formatted"], "2 500 ₸")
        self.assertEqual(shown["secondary_formatted"], "≈ 500 ₽")

    def test_ruble_choice_uses_kazakhstan_if_russia_has_no_price(self):
        kz = {"final": 250000, "final_formatted": "2 500 ₸"}
        with patch.object(frolow, "kzt_to_rub_rate", return_value=0.2):
            shown = frolow.display_price(kz=kz, currency="RUB")
        self.assertEqual(shown["price_region"], "KZ")
        self.assertEqual(shown["final_formatted"], "≈ 500 ₽")
        self.assertEqual(shown["secondary_formatted"], "2 500 ₸")

    def test_usd_follows_missing_kazakhstan_and_russia_prices(self):
        usd = {"final": 1999, "final_formatted": "$19.99"}
        with patch.object(frolow, "fetch_prices", side_effect=[{}, {}, {"42": usd}]) as fetch:
            shown = frolow.prices_for_currency(["42"], "KZT")["42"]
        self.assertEqual([call.args[1] for call in fetch.call_args_list], ["kz", "ru", "us"])
        self.assertEqual(shown["price_region"], "US")
        self.assertEqual(shown["final_formatted"], "$19.99")
        self.assertIn("Казахстана и России", shown["price_note"])

    def test_price_alert_resets_when_region_changes(self):
        wish = {"42": {"name": "Game", "notified": 500, "notified_region": "KZ"}}
        price = {"42": {"final": 1999, "final_formatted": "$19.99", "price_region": "US",
                        "discount_percent": 50}}
        drops = frolow.price_drops(wish, price, 30)
        self.assertEqual(len(drops), 1)
        self.assertEqual(wish["42"]["notified_region"], "US")

    def test_search_includes_us_only_game_with_dollar_price(self):
        def fake_fetch(url):
            items = [{"id": 42, "name": "Game", "type": "app"}] if "cc=us" in url else []
            return json.dumps({"items": items}).encode()

        def fake_prices(ids, cc):
            return {"42": {"final": 1999, "final_formatted": "$19.99"}} if cc == "us" else {}

        with patch.object(frolow, "load_config", return_value={"currency": "KZT"}), \
             patch.object(frolow, "fetch", side_effect=fake_fetch), \
             patch.object(frolow, "fetch_prices", side_effect=fake_prices):
            results = frolow.Api().search_store("Game")
        self.assertEqual(results[0]["new"], "$19.99")
        self.assertEqual(results[0]["price_region"], "US")
        self.assertIn("Казахстана и России", results[0]["price_note"])

    def test_game_page_uses_us_price_after_ru_and_kz(self):
        details = {"42": {"success": True, "data": {"short_description": "Adventure"}}}
        def fake_prices(ids, cc):
            return {"42": {"final": 1999, "final_formatted": "$19.99"}} if cc == "us" else {}
        with patch.object(frolow, "load_config", return_value={"currency": "RUB"}), \
             patch.object(frolow, "fetch", return_value=json.dumps(details).encode()), \
             patch.object(frolow, "fetch_prices", side_effect=fake_prices):
            result = frolow.Api().game_details("steam:42")
        self.assertEqual(result["price"], "$19.99")
        self.assertIn("Казахстана и России", result["price_note"])


if __name__ == "__main__":
    unittest.main()
