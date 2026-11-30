# EliteTrade AI — Gold Intelligence (research foundation)

Upstream: https://github.com/GifariKemal/xaubot-ai/tree/10301c8665443d2b83569840df65de49b6890cbe
Four upstream research modules are vendored unchanged under upstream/src; see upstream/LICENSE (MIT). No pretrained pickle files, live trading orchestrator, broker connector, account credentials or execution scripts are imported. Quant Trading is a reference for risk architecture only; no code from it is copied.

## Verification
From this directory run `python -m unittest -v test_research_adapter` (stdlib-only risk tests). The upstream inference modules require a separately isolated Python environment with Polars, NumPy, XGBoost, hmmlearn, scikit-learn and loguru. Pin versions after compatibility testing; never install dependencies into the existing Node production service.

## Boundaries
The adapter consumes only externally supplied closed bars and locally trained models. It cannot place or manage orders. It rejects unfitted models, incomplete or invalid data, schema mismatches, unsafe regimes and invalid predictions. Its paper candidate gate rejects non-XAUUSD, non-paper account mode, missing entry/session/news checks and insufficient monetary risk budget. Eligibility does not mean profitability. The caller must validate symbol, timeframe, bar completeness and training provenance independently. Never load downloaded pickle artifacts: they can execute arbitrary code.

## Remaining milestones
1. Audit upstream features and SMC for look-ahead bias and model lifecycle; build chronological feature and label pipeline.
2. Acquire authorized broker-quality historical tick data, train locally with purged walk-forward splits, and reserve untouched final evaluation periods.
3. Implement the owner-approved strategy confirmation rules and simulated cost-aware sizing; use explicit private runtime parameters rather than hardcoding account details in this public repository.
4. Compare against a deterministic baseline, include spreads, slippage, commissions and adverse conditions. Publish reproducible out-of-sample metrics and uncertainty.
5. Add demo terminal integration only after validation and owner review. Live execution remains out of scope. No production changes or external services are required by this foundation.

Upstream backtest numbers are claims, not independently validated results for EliteTrade.
