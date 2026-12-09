import unittest

import pandas as pd

from application.services.market_structure import (
    AnalysisConfig,
    analyze_market_structure,
    analyze_ohlc,
)


def _synthetic_bars():
    rows = [
        (9, 10, 8, 9),
        (10, 12, 9, 11),
        (9, 11, 7, 8),
        (10, 13, 9, 12),
        (12, 12, 8, 9),
        (10, 14, 10, 13),
        (13, 13, 10, 12),
        (12, 25, 11, 24),
        (12, 15, 12, 14),
        (10, 11, 6, 7),
    ]
    return [
        {"t": 1_700_000_000 + i * 900, "o": o, "h": h, "l": low, "c": close, "v": 100}
        for i, (o, h, low, close) in enumerate(rows)
    ]


def _close_below_zone_confirmation(candles, index, block):
    return candles[index].close < block.bottom


class MarketStructureTests(unittest.TestCase):
    def setUp(self):
        self.bars = _synthetic_bars()
        self.config = AnalysisConfig(fractal_n=1)

    def test_fractal_is_reported_only_after_right_side_confirmation(self):
        points = analyze_market_structure(self.bars, fractal_n=1)

        self.assertIsNone(points[1].swing_high)
        self.assertEqual(points[2].swing_high.index, 1)

    def test_break_forms_order_block_then_retest_mitigates_and_later_invalidates(self):
        before_retest = analyze_ohlc(self.bars[:8], self.config)
        block = before_retest.order_blocks[0]
        self.assertEqual((block.type, block.index, block.break_index), ("bullish", 6, 7))
        self.assertEqual(block.state, "unmitigated")
        self.assertEqual(before_retest.structure[7].event, "BOS")

        on_retest = analyze_ohlc(self.bars[:9], self.config)
        self.assertEqual(on_retest.order_blocks[0].state, "mitigated")
        self.assertEqual(len(on_retest.signals), 1)
        signal = on_retest.signals[0]
        self.assertEqual(signal.direction, "bullish")
        self.assertEqual(signal.entry_price, block.top)
        self.assertLess(signal.stop_price, block.bottom)

        after_invalidation = analyze_ohlc(self.bars, self.config)
        self.assertEqual(after_invalidation.order_blocks[0].state, "invalidated")
        self.assertNotIn(after_invalidation.order_blocks[0], after_invalidation.active_order_blocks)
        self.assertEqual(after_invalidation.structure[9].event, "CHoCH")
        self.assertEqual(after_invalidation.structure[9].trend, "down")

    def test_confirmation_callback_can_veto_the_default_signal(self):
        result = analyze_ohlc(
            self.bars[:9],
            self.config,
            confirmation_rule=_close_below_zone_confirmation,
        )

        self.assertEqual(result.signals, [])
        self.assertEqual(result.order_blocks[0].state, "mitigated")

    def test_bearish_structure_generates_a_mirrored_short_signal(self):
        ceiling = 30
        bearish_bars = [
            {
                **bar,
                "o": ceiling - bar["o"],
                "h": ceiling - bar["l"],
                "l": ceiling - bar["h"],
                "c": ceiling - bar["c"],
            }
            for bar in self.bars[:9]
        ]
        result = analyze_ohlc(bearish_bars, self.config)

        self.assertEqual(result.structure[7].event, "BOS")
        self.assertEqual(result.order_blocks[0].type, "bearish")
        self.assertEqual(result.order_blocks[0].state, "mitigated")
        self.assertEqual(result.signals[0].direction, "bearish")
        self.assertEqual(result.signals[0].entry_price, result.order_blocks[0].bottom)
        self.assertGreater(result.signals[0].stop_price, result.order_blocks[0].top)

    def test_accepts_dataframe_and_rejects_inconsistent_ohlc(self):
        frame = pd.DataFrame({
            "Open": [bar["o"] for bar in self.bars[:3]],
            "High": [bar["h"] for bar in self.bars[:3]],
            "Low": [bar["l"] for bar in self.bars[:3]],
            "Close": [bar["c"] for bar in self.bars[:3]],
        })
        self.assertEqual(len(analyze_ohlc(frame, self.config).structure), 3)

        bad = [{"open": 10, "high": 9, "low": 8, "close": 9}]
        with self.assertRaises(ValueError):
            analyze_ohlc(bad, self.config)


if __name__ == "__main__":
    unittest.main()
