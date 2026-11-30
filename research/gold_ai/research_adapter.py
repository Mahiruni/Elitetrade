"""Offline-only XAUBot inference boundary; never sends broker orders."""
from math import isfinite

SOURCE_REVISION = "10301c8665443d2b83569840df65de49b6890cbe"

def _hold(reason):
    return {"mode": "research", "signal": "HOLD", "reason": reason,
            "execution_allowed": False}

def predict_closed_bar(bars, model, regime_detector, feature_engineer, feature_names):
    """Caller must supply chronological, closed XAUUSD M15 bars only.

    Models must be fitted locally on a disjoint, earlier training window.
    This interface does not deserialize models, train them or access MT5.
    SMC features are excluded pending a causal/leakage audit.
    """
    if not getattr(model, "fitted", False) or not getattr(regime_detector, "fitted", False):
        return _hold("untrained_model")
    if not feature_names or list(feature_names) != list(getattr(model, "feature_names", [])):
        return _hold("feature_schema_mismatch")
    if any(not isinstance(n, str) or any(s in n.lower() for s in
           ("target", "future", "label", "forward", "lead")) for n in feature_names):
        return _hold("prohibited_feature")
    try:
        if len(bars) < 500:
            return _hold("insufficient_history")
        if not {"time", "open", "high", "low", "close"}.issubset(bars.columns):
            return _hold("missing_ohlc")
        times = bars["time"].to_list()
        if any(t is None for t in times) or any(a >= b for a, b in zip(times, times[1:])):
            return _hold("invalid_bar_order")
        for row in bars.select(["open", "high", "low", "close"]).iter_rows():
            o, h, low, c = row
            if not all(isfinite(v) and v > 0 for v in row) or not low <= min(o,c) <= max(o,c) <= h:
                return _hold("invalid_ohlc")
        features = feature_engineer.calculate_all(bars)
        if not set(feature_names).issubset(features.columns):
            return _hold("missing_features")
        if not all(isfinite(v) for v in features.select(feature_names).tail(1).row(0)):
            return _hold("invalid_features")
        regime = regime_detector.get_current_state(bars)
        if regime.recommendation != "TRADE" or regime.regime.value not in ("low_volatility", "medium_volatility"):
            return _hold("regime_block")
        prediction = model.predict(features, feature_cols=list(feature_names))
        confidence = float(prediction.confidence)
        if prediction.signal not in ("BUY", "SELL") or not isfinite(confidence) or not 0 <= confidence <= 1:
            return _hold("invalid_or_neutral_prediction")
        return {"mode": "research", "signal": prediction.signal,
                "confidence": confidence, "regime": regime.regime.value,
                "source_revision": SOURCE_REVISION, "execution_allowed": False}
    except Exception:
        return _hold("inference_failed")

def assess_paper_candidate(*, signal, symbol, account_mode, planned_loss,
                           remaining_daily_budget, remaining_total_budget,
                           per_trade_cap, fresh_data, confirmed_entry,
                           session_exit_planned, news_clear):
    """Research-only eligibility; inputs are supplied by a paper simulator.
    Monetary values must include estimated commissions, spread and slippage.
    No broker action is possible through this function.
    """
    if account_mode != "paper" or symbol != "XAUUSD":
        return _hold("paper_xauusd_only")
    if signal not in ("BUY", "SELL"):
        return _hold("no_direction")
    if not all(flag is True for flag in (fresh_data, confirmed_entry, session_exit_planned, news_clear)):
        return _hold("confirmation_missing")
    values = (planned_loss, remaining_daily_budget, remaining_total_budget, per_trade_cap)
    if not all(type(x) in (int, float) and isfinite(x) and x > 0 for x in values):
        return _hold("invalid_risk_inputs")
    if planned_loss > min(remaining_daily_budget, remaining_total_budget, per_trade_cap):
        return _hold("risk_budget_exceeded")
    return {"mode": "research", "signal": signal, "paper_eligible": True,
            "execution_allowed": False}
