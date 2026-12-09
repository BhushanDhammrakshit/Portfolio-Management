"""Option-chain page + JSON endpoint (NIFTY only)."""
from flask import Blueprint, jsonify, render_template, request, redirect, session, url_for

from application.services import option_chain as oc_service
from application.services.plans import requires_plan
from application.services.event_tracker import track_feature

option_chain_api = Blueprint("option_chain_api", __name__)


@option_chain_api.route("/option-chain")
@track_feature("option_chain")
def option_chain_page():
    if "email" not in session:
        return redirect(url_for("logIn"))
    return render_template(
        "optionChain.html",
        name=session.get("name", "User"),
        email=session.get("email", ""),
        title="Options Analytics",
    )


@option_chain_api.route("/api/option-chain/nifty")
@requires_plan("elite")
def nifty_option_chain():
    if "email" not in session:
        return jsonify({"error": "auth"}), 401
    force = request.args.get("refresh") == "1"
    data = oc_service.get_nifty_option_chain(force_refresh=force)
    if "error" in data:
        # 200 so the UI can render the detail message instead of generic
        # "failed to fetch". Detail field carries the upstream reason.
        return jsonify(data), 200
    return jsonify(data)


@option_chain_api.route("/api/option-chain/gap-history")
def nifty_gap_history():
    """Legacy prediction endpoint; directional gap forecasts are disabled."""
    return jsonify({
        "error": "endpoint_removed",
        "detail": "NIFTY gap-forecast history is no longer available.",
    }), 410


@option_chain_api.route("/api/option-chain/preopen-analysis")
def nifty_preopen_analysis():
    """Legacy directional pre-open endpoint; replaced by descriptive analytics."""
    return jsonify({
        "error": "endpoint_removed",
        "detail": "Directional pre-open verdicts are no longer available.",
    }), 410
