"""Neutral F&O market-insights page and JSON endpoints."""
from __future__ import annotations

import traceback

from flask import (Blueprint, jsonify, redirect, render_template, request,
                   session, url_for)

from application.services import fno_gap_forecast as fno_svc
from application.services.plans import requires_plan

fno_gap_api = Blueprint("fno_gap_api", __name__)


def _auth_ok() -> bool:
    return "email" in session


def _force_flag() -> bool:
    return request.args.get("refresh") == "1"


@fno_gap_api.route("/fno-gap-forecast")
def fno_gap_page():
    return redirect(url_for("fno_gap_api.fno_market_insights_page"), code=302)


@fno_gap_api.route("/fno-gap-forecast/summary")
def fno_gap_summary_page():
    return redirect(url_for("fno_gap_api.fno_market_insights_page"), code=302)


@fno_gap_api.route("/fno-market-insights")
def fno_market_insights_page():
    if not _auth_ok():
        return redirect(url_for("logIn"))
    return render_template(
        "fnoMarketInsights.html",
        name=session.get("name", "User"),
        email=session.get("email", ""),
        title="F&O Market Insights",
    )


@fno_gap_api.route("/api/fno-gap-forecast/list")
def api_fno_list():
    return jsonify({
        "error": "endpoint_removed",
        "detail": "Directional F&O forecasts are no longer available.",
    }), 410


@fno_gap_api.route("/api/fno-gap-forecast/detail")
def api_fno_detail():
    return jsonify({
        "error": "endpoint_removed",
        "detail": "Stock-specific directional forecasts are no longer available.",
    }), 410


@fno_gap_api.route("/api/fno-gap-forecast/summary")
def api_fno_summary():
    return jsonify({
        "error": "endpoint_removed",
        "detail": "Prediction-accuracy reporting is no longer available.",
    }), 410


@fno_gap_api.route("/api/fno-market-insights")
@requires_plan("elite")
def api_fno_market_insights():
    if not _auth_ok():
        return jsonify({"error": "auth"}), 401
    try:
        return jsonify(fno_svc.get_market_insights(force_refresh=_force_flag()))
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        return jsonify({"error": "insights_failed", "detail": str(e)}), 500


@fno_gap_api.route("/api/fno-market-insights/stock")
@requires_plan("elite")
def api_fno_stock_insights():
    if not _auth_ok():
        return jsonify({"error": "auth"}), 401
    symbol = (request.args.get("symbol") or "").strip().upper()
    if not symbol:
        return jsonify({"error": "missing_symbol"}), 400
    try:
        data = fno_svc.get_stock_insights(symbol)
        status = 404 if data.get("error") == "unknown_symbol" else 200
        return jsonify(data), status
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        return jsonify({"error": "stock_insights_failed", "detail": str(e)}), 500
