"""Neutral F&O market and historical analytics.

This module provides descriptive derivatives data only. It does not generate
next-session forecasts, directional signals, or stock-specific trade calls.
"""
from __future__ import annotations

import datetime as _dt
import math
from typing import Any, Dict, Optional

import pandas as pd

from application.services import market_data, snapshot_store

_IST = _dt.timezone(_dt.timedelta(hours=5, minutes=30))
_LIST_CACHE_KEY = "fno:insights:list:v1"

_UNIVERSE_RAW = [
    ("RELIANCE", "Reliance Industries"),
    ("HDFCBANK", "HDFC Bank"),
    ("ICICIBANK", "ICICI Bank"),
    ("SBIN", "State Bank of India"),
    ("INFY", "Infosys"),
    ("TCS", "Tata Consultancy Svcs"),
    ("AXISBANK", "Axis Bank"),
    ("KOTAKBANK", "Kotak Mahindra Bank"),
    ("BHARTIARTL", "Bharti Airtel"),
    ("ITC", "ITC"),
    ("LT", "Larsen & Toubro"),
    ("HINDUNILVR", "Hindustan Unilever"),
    ("BAJFINANCE", "Bajaj Finance"),
    ("MARUTI", "Maruti Suzuki"),
    ("TATAMOTORS", "Tata Motors"),
    ("TATASTEEL", "Tata Steel"),
    ("SUNPHARMA", "Sun Pharma"),
    ("WIPRO", "Wipro"),
]

UNIVERSE: Dict[str, Dict[str, str]] = {
    symbol: {
        "name": name,
        "yahoo": f"{symbol}.NS",
        "fyers": f"NSE:{symbol}-EQ",
        "pkey": f"FNO:{symbol}",
    }
    for symbol, name in _UNIVERSE_RAW
}
UNIVERSE["M&M"] = {
    "name": "Mahindra & Mahindra",
    "yahoo": "M&M.NS",
    "fyers": "NSE:M&M-EQ",
    "pkey": "FNO:M&M",
}


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        result = float(value)
        return result if math.isfinite(result) else default
    except (TypeError, ValueError):
        return default


def _historical_summary(symbol: str, days: int = 260) -> Optional[Dict[str, Any]]:
    frame = market_data.get_history(symbol, days=days, interval="1d")
    if frame is None or frame.empty:
        return None
    frame = frame.copy()
    required = {"Open", "High", "Low", "Close"}
    if not required.issubset(frame.columns):
        return None

    close = frame["Close"].astype(float)
    prior_close = close.shift(1)
    open_gap_pct = ((frame["Open"].astype(float) - prior_close) / prior_close * 100).dropna()
    returns = close.pct_change().dropna() * 100
    if len(open_gap_pct) < 5:
        return None

    high = frame["High"].astype(float)
    low = frame["Low"].astype(float)
    prev_close = close.shift(1)
    true_range = pd.concat([
        high - low,
        (high - prev_close).abs(),
        (low - prev_close).abs(),
    ], axis=1).max(axis=1)
    atr = true_range.rolling(14).mean().iloc[-1] if len(true_range) >= 14 else None

    positive = open_gap_pct[open_gap_pct >= 0.15]
    negative = open_gap_pct[open_gap_pct <= -0.15]
    flat_count = int(((open_gap_pct > -0.15) & (open_gap_pct < 0.15)).sum())
    total = len(open_gap_pct)
    volume = frame["Volume"].astype(float) if "Volume" in frame.columns else None
    current_volume = _safe_float(volume.iloc[-1]) if volume is not None and len(volume) else 0.0
    average_volume = _safe_float(volume.tail(20).mean()) if volume is not None and len(volume) else 0.0

    return {
        "symbol": symbol,
        "observed_sessions": int(total),
        "average_open_gap_pct": round(float(open_gap_pct.mean()), 3),
        "median_open_gap_pct": round(float(open_gap_pct.median()), 3),
        "largest_positive_gap_pct": round(float(open_gap_pct.max()), 3),
        "largest_negative_gap_pct": round(float(open_gap_pct.min()), 3),
        "positive_gap_frequency_pct": round(len(positive) / total * 100, 1),
        "negative_gap_frequency_pct": round(len(negative) / total * 100, 1),
        "flat_gap_frequency_pct": round(flat_count / total * 100, 1),
        "historical_daily_volatility_pct": round(float(returns.std() * (252 ** 0.5)) if len(returns) > 1 else 0.0, 2),
        "atr_14": round(float(atr), 2) if pd.notna(atr) else None,
        "latest_close": round(float(close.iloc[-1]), 2),
        "latest_volume": round(current_volume, 0),
        "volume_vs_20day_avg_pct": round(
            (current_volume / average_volume - 1) * 100 if average_volume else 0.0,
            1,
        ),
        "period_sessions": int(days),
    }


def get_market_insights(force_refresh: bool = False) -> Dict[str, Any]:
    """Aggregate neutral historical and descriptive F&O market statistics."""
    del force_refresh
    return snapshot_store.serve_or_refresh(
        _LIST_CACHE_KEY,
        _build_market_insights,
        live=False,
    )


def _build_market_insights() -> Dict[str, Any]:
    rows = []
    for symbol, meta in UNIVERSE.items():
        summary = _historical_summary(f"{symbol}.NS")
        if not summary:
            summary = _historical_summary(meta["yahoo"])
        if summary:
            summary["name"] = meta["name"]
            rows.append(summary)

    try:
        from application.services import oi_buildup
        oi_payload = oi_buildup.oi_buildup(force=False)
    except Exception:
        oi_payload = {}

    oi_rows = []
    for buckets in (oi_payload.get("buckets") or {}).values():
        for row in buckets or []:
            oi_rows.append({
                "symbol": row.get("symbol"),
                "ltp": row.get("ltp"),
                "price_change_pct": row.get("price_chg_pct"),
                "oi_change_pct": row.get("oi_chg_pct"),
                "oi_change": row.get("oi_chg"),
                "market_state": row.get("market_state"),
            })

    return {
        "historical_open_gap": rows,
        "oi_and_volume_snapshot": oi_rows[:50],
        "as_of": _dt.datetime.now(_IST).strftime("%d %b %Y, %I:%M %p IST"),
        "source": oi_payload.get("source") or "market data providers",
        "stale": bool(oi_payload.get("stale")),
        "count": len(rows),
        "data_basis": "Historical OHLC, OI and volume observations. No next-session direction or trade instruction is generated.",
        "cached": False,
    }


def get_stock_insights(symbol: str) -> Dict[str, Any]:
    """Return descriptive chain and historical statistics for one listed F&O symbol."""
    symbol = (symbol or "").strip().upper()
    meta = UNIVERSE.get(symbol)
    if not meta:
        return {"error": "unknown_symbol", "detail": f"{symbol} is not in the F&O universe."}

    historical = _historical_summary(meta["yahoo"], days=260)
    chain = None
    try:
        from application.services.option_chain import _fetch_stock_chain_dhan
        chain = _fetch_stock_chain_dhan(symbol)
    except Exception:
        chain = None

    result: Dict[str, Any] = {
        "symbol": symbol,
        "name": meta["name"],
        "historical": historical,
        "option_chain": None,
        "as_of": _dt.datetime.now(_IST).strftime("%d %b %Y, %I:%M %p IST"),
    }
    if chain:
        totals = chain.get("totals") or {}
        rows = chain.get("rows") or []
        max_call_oi = max(rows, key=lambda r: _safe_float((r.get("ce") or {}).get("oi"))) if rows else None
        max_put_oi = max(rows, key=lambda r: _safe_float((r.get("pe") or {}).get("oi"))) if rows else None
        result["option_chain"] = {
            "spot": chain.get("spot"),
            "expiry": chain.get("expiry"),
            "pcr": chain.get("pcr"),
            "call_oi": totals.get("ce_oi"),
            "put_oi": totals.get("pe_oi"),
            "call_oi_change": totals.get("ce_oi_chg"),
            "put_oi_change": totals.get("pe_oi_chg"),
            "call_volume": totals.get("ce_vol"),
            "put_volume": totals.get("pe_vol"),
            "maximum_call_oi_strike": max_call_oi.get("strike") if max_call_oi else None,
            "maximum_put_oi_strike": max_put_oi.get("strike") if max_put_oi else None,
        }
    else:
        result["option_chain"] = {
            "available": False,
            "detail": "Option-chain data is unavailable for this symbol or session.",
        }
    return result
