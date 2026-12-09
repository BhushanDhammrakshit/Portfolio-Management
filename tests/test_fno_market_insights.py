import unittest

import pandas as pd

from application import app
from application.services.fno_gap_forecast import _historical_summary


class FnoMarketInsightsTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_legacy_forecast_page_redirects_to_market_insights(self):
        with self.client.session_transaction() as session:
            session["email"] = "insights@example.com"
            session["name"] = "Insights"
            session["persona"] = "investor"
        response = self.client.get("/fno-gap-forecast")
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith("/fno-market-insights"))

    def test_legacy_forecast_apis_return_gone(self):
        for path in (
            "/api/fno-gap-forecast/list",
            "/api/fno-gap-forecast/detail",
            "/api/fno-gap-forecast/summary",
            "/api/option-chain/gap-history",
            "/api/option-chain/preopen-analysis",
        ):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 410, path)
            self.assertIn(b"endpoint_removed", response.data)

    def test_market_insights_requires_authentication(self):
        response = self.client.get("/fno-market-insights")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.location)

    def test_historical_summary_is_descriptive_only(self):
        frame = pd.DataFrame({
            "Open": [100, 101, 99, 104, 103, 106],
            "High": [102, 103, 101, 106, 105, 108],
            "Low": [99, 100, 98, 102, 101, 104],
            "Close": [101, 100, 103, 103, 105, 107],
            "Volume": [1000, 1100, 1200, 1300, 1400, 1500],
        })

        from unittest.mock import patch
        with patch(
            "application.services.fno_gap_forecast.market_data.get_history",
            return_value=frame,
        ):
            result = _historical_summary("RELIANCE.NS")

        self.assertIsNotNone(result)
        for key in (
            "average_open_gap_pct",
            "positive_gap_frequency_pct",
            "negative_gap_frequency_pct",
            "historical_daily_volatility_pct",
            "atr_14",
            "volume_vs_20day_avg_pct",
        ):
            self.assertIn(key, result)
        forbidden = (
            "label", "prediction", "forecast", "target", "stop",
            "entry", "buy", "sell",
        )
        for key in result:
            self.assertNotIn(key.lower(), forbidden)


if __name__ == "__main__":
    unittest.main()
