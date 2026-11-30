import unittest
from types import SimpleNamespace
from research_adapter import assess_paper_candidate, predict_closed_bar

class RiskTests(unittest.TestCase):
    def candidate(self, **overrides):
        args = dict(signal="BUY", symbol="XAUUSD", account_mode="paper",
                    planned_loss=100, remaining_daily_budget=200,
                    remaining_total_budget=300, per_trade_cap=100,
                    fresh_data=True, confirmed_entry=True,
                    session_exit_planned=True, news_clear=True)
        return assess_paper_candidate(**(args | overrides))

    def test_eligible_is_never_executable(self):
        self.assertTrue(self.candidate()["paper_eligible"])
        self.assertFalse(self.candidate()["execution_allowed"])

    def test_fail_closed(self):
        for change in (dict(account_mode="live"), dict(account_mode="demo"),
                       dict(symbol="EURUSD"), dict(signal="HOLD"),
                       dict(planned_loss=101), dict(planned_loss=float("nan")),
                       dict(per_trade_cap=True), dict(remaining_daily_budget=0),
                       dict(fresh_data=False), dict(confirmed_entry=False),
                       dict(news_clear=None), dict(session_exit_planned=False)):
            with self.subTest(change=change):
                out = self.candidate(**change)
                self.assertEqual(out["signal"], "HOLD")
                self.assertFalse(out["execution_allowed"])

    def test_untrained_model(self):
        out = predict_closed_bar(None, SimpleNamespace(fitted=False),
                                 SimpleNamespace(fitted=True), None, [])
        self.assertEqual(out["reason"], "untrained_model")
        self.assertFalse(out["execution_allowed"])

    def test_feature_schema_mismatch(self):
        model = SimpleNamespace(fitted=True, feature_names=["rsi"])
        out = predict_closed_bar(None, model, SimpleNamespace(fitted=True), None, ["future_close"])
        self.assertEqual(out["reason"], "feature_schema_mismatch")

if __name__ == "__main__":
    unittest.main()
