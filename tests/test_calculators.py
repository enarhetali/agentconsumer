"""Unit tests for AgentConsumer calculators and auditor."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agentconsumer.auditor import audit_purchase, render_html, render_markdown
from agentconsumer.calculators import (
    calculate_bnpl_effective_apr,
    calculate_subscription_compounding,
    calculate_true_tco,
)
from agentconsumer.experiment import CONDITIONS, ExperimentTrial, assign_condition, export_csv, log_trial
from agentconsumer.models import PurchaseInput, UserProfile


class TestCalculators(unittest.TestCase):
    def setUp(self) -> None:
        self.profile = UserProfile(
            currency="USD",
            net_hourly_wage=25.0,
            monthly_discretionary_budget=500.0,
            cooling_off_threshold=100.0,
        )

    def test_true_tco_excludes_prechecked_addons(self) -> None:
        item = PurchaseInput(
            name="Espresso Machine",
            listed_price=200.0,
            shipping_and_handling=20.0,
            taxes_and_duties=15.0,
            prechecked_addons=30.0,
            annual_maintenance_cost=10.0,
            expected_lifespan_years=2.0,
            expected_uses=100,
            resale_value=45.0,
        )
        tco = calculate_true_tco(item, self.profile)
        # 200 + 20 + 15 + (10*2) - 45 = 210
        self.assertEqual(tco.true_tco, 210.0)
        self.assertEqual(tco.prechecked_addons_removed, 30.0)
        self.assertEqual(tco.cost_per_use, 2.1)
        self.assertEqual(tco.work_hours_equivalent, 8.4)

    def test_bnpl_zero_interest_with_admin_fee_reveals_high_apr(self) -> None:
        # $1000 item, 4 monthly payments of $250, plus $50 upfront "admin fee"
        bnpl = calculate_bnpl_effective_apr(
            principal=1000.0,
            installments=4,
            installment_amount=250.0,
            upfront_fee=50.0,
            period_days=30,
        )
        self.assertEqual(bnpl.total_paid, 1050.0)
        self.assertEqual(bnpl.total_financing_cost, 50.0)
        self.assertGreater(bnpl.effective_apr_pct, 20.0)

    def test_subscription_compounding(self) -> None:
        sub = calculate_subscription_compounding(
            price_per_cycle=20.0,
            billing_cycle_months=1,
            annual_opportunity_rate=0.05,
            cancellation_difficulty=5,
        )
        self.assertEqual(sub.year_1_cost, 240.0)
        self.assertEqual(sub.year_5_cost, 1200.0)
        self.assertGreater(sub.year_5_with_opportunity_cost, 1300.0)
        self.assertIn("Roach-Motel", sub.warning)

    def test_audit_verdict_skip_on_predatory_impulse_buy(self) -> None:
        item = PurchaseInput(
            name="Hyped Gadget",
            domain="financial",
            listed_price=400.0,
            shipping_and_handling=70.0,
            prechecked_addons=25.0,
            urgency_level_claimed="high",
            need_score=2,
            bnpl_installments=3,
            bnpl_installment_amount=170.0,
            bnpl_upfront_fee=30.0,
            cheapest_comparable_alternative=250.0,
        )
        audit = audit_purchase(item, self.profile)
        self.assertEqual(audit.verdict, "SKIP")
        self.assertIn(audit.manipulation_risk, ("HIGH", "CRITICAL"))
        md = render_markdown(audit)
        html_out = render_html(audit)
        self.assertIn("SKIP", md)
        self.assertIn("Hyped Gadget", html_out)

    def test_subscription_triggers_cooling_off_on_annual_commitment(self) -> None:
        item = PurchaseInput(
            name="Roach Motel SaaS",
            domain="subscription",
            listed_price=30.0,
            is_subscription=True,
            billing_cycle_months=1,
            cancellation_difficulty=5,
            need_score=4,
        )
        audit = audit_purchase(item, self.profile)
        self.assertGreaterEqual(audit.cooling_off_hours, 24)
        self.assertEqual(audit.verdict, "WAIT")

    def test_experiment_logging_and_csv_export(self) -> None:
        cond = assign_condition(seed=42)
        self.assertIn(cond, CONDITIONS)
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "trials.jsonl"
            csv_path = Path(tmp) / "trials.csv"
            trial = ExperimentTrial(
                participant_id="P-101",
                condition=cond,
                vignette_id="V1_flash_proteksi",
                decision="wait_cooling_off",
                unchecked_addon=True,
                chose_bnpl=False,
                purchase_intention_1_7=3,
                perceived_manipulation_1_7=6,
                reaction_time_ms=8420,
            )
            log_trial(trial, log_path)
            count = export_csv(log_path, csv_path)
            self.assertEqual(count, 1)
            csv_text = csv_path.read_text(encoding="utf-8")
            self.assertIn("P-101", csv_text)
            self.assertIn("V1_flash_proteksi", csv_text)


if __name__ == "__main__":
    unittest.main()
