"""Command-line interface for AgentConsumer."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .auditor import audit_purchase, render_html, render_markdown
from .calculators import calculate_bnpl_effective_apr, calculate_subscription_compounding
from .models import DarkPatternFinding, PurchaseInput, UserProfile
from .profile import load_profile, save_profile


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agentconsumer",
        description="Rational consumer decision co-pilot and dark pattern auditor.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # audit command
    audit_p = sub.add_parser("audit", help="Run a full rationality & dark-pattern audit.")
    audit_p.add_argument("--name", required=True, help="Product or offer name.")
    audit_p.add_argument("--domain", default="ecommerce", choices=["ecommerce", "subscription", "financial", "general"])
    audit_p.add_argument("--price", type=float, required=True, help="Listed price.")
    audit_p.add_argument("--shipping", type=float, default=0.0)
    audit_p.add_argument("--taxes", type=float, default=0.0)
    audit_p.add_argument("--mandatory-addons", type=float, default=0.0)
    audit_p.add_argument("--prechecked-addons", type=float, default=0.0)
    audit_p.add_argument("--annual-maint", type=float, default=0.0)
    audit_p.add_argument("--lifespan-years", type=float, default=3.0)
    audit_p.add_argument("--expected-uses", type=int, default=50)
    audit_p.add_argument("--resale", type=float, default=0.0)
    audit_p.add_argument("--alternative-price", type=float, default=None)
    audit_p.add_argument("--urgency", default="none", choices=["none", "low", "high"])
    audit_p.add_argument("--need", type=int, default=5, help="Need score 1-10.")
    audit_p.add_argument("--bnpl-installments", type=int, default=0)
    audit_p.add_argument("--bnpl-amount", type=float, default=0.0)
    audit_p.add_argument("--bnpl-fee", type=float, default=0.0)
    audit_p.add_argument("--bnpl-period-days", type=int, default=30)
    audit_p.add_argument("--subscription", action="store_true")
    audit_p.add_argument("--cycle-months", type=int, default=1)
    audit_p.add_argument("--cancel-difficulty", type=int, default=1)
    audit_p.add_argument("--format", default="markdown", choices=["markdown", "json", "html"])
    audit_p.add_argument("--frame", default="full", choices=["full", "work_hours", "opportunity_cost", "dark_patterns"])
    audit_p.add_argument("--out", type=Path, default=None, help="Optional output file path.")

    # bnpl command
    bnpl_p = sub.add_parser("bnpl", help="Calculate effective APR of a BNPL or installment plan.")
    bnpl_p.add_argument("--principal", type=float, required=True)
    bnpl_p.add_argument("--installments", type=int, required=True)
    bnpl_p.add_argument("--amount", type=float, required=True)
    bnpl_p.add_argument("--fee", type=float, default=0.0)
    bnpl_p.add_argument("--period-days", type=int, default=30)

    # sub command
    sub_p = sub.add_parser("sub", help="Calculate multi-year subscription compounding.")
    sub_p.add_argument("--price", type=float, required=True)
    sub_p.add_argument("--cycle-months", type=int, default=1)
    sub_p.add_argument("--opp-rate", type=float, default=0.05)
    sub_p.add_argument("--cancel-difficulty", type=int, default=1)

    # profile command
    prof_p = sub.add_parser("profile", help="View or update user rationality profile.")
    prof_p.add_argument("--currency", default=None)
    prof_p.add_argument("--wage", type=float, default=None, help="Net hourly wage.")
    prof_p.add_argument("--budget", type=float, default=None, help="Monthly discretionary budget.")
    prof_p.add_argument("--cooling-off", type=float, default=None, help="Cooling-off threshold.")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "profile":
        profile = load_profile()
        changed = False
        if args.currency is not None:
            profile.currency = args.currency
            changed = True
        if args.wage is not None:
            profile.net_hourly_wage = args.wage
            changed = True
        if args.budget is not None:
            profile.monthly_discretionary_budget = args.budget
            changed = True
        if args.cooling_off is not None:
            profile.cooling_off_threshold = args.cooling_off
            changed = True
        if changed:
            path = save_profile(profile)
            print(f"Saved profile to {path}")
        print(json.dumps(asdict(profile), indent=2))
        return 0

    if args.command == "bnpl":
        res = calculate_bnpl_effective_apr(
            principal=args.principal,
            installments=args.installments,
            installment_amount=args.amount,
            upfront_fee=args.fee,
            period_days=args.period_days,
        )
        print(json.dumps(asdict(res), indent=2))
        return 0

    if args.command == "sub":
        res = calculate_subscription_compounding(
            price_per_cycle=args.price,
            billing_cycle_months=args.cycle_months,
            annual_opportunity_rate=args.opp_rate,
            cancellation_difficulty=args.cancel_difficulty,
        )
        print(json.dumps(asdict(res), indent=2))
        return 0

    if args.command == "audit":
        profile = load_profile()
        item = PurchaseInput(
            name=args.name,
            domain=args.domain,
            listed_price=args.price,
            shipping_and_handling=args.shipping,
            taxes_and_duties=args.taxes,
            mandatory_addons=args.mandatory_addons,
            prechecked_addons=args.prechecked_addons,
            annual_maintenance_cost=args.annual_maint,
            expected_lifespan_years=args.lifespan_years,
            expected_uses=args.expected_uses,
            resale_value=args.resale,
            cheapest_comparable_alternative=args.alternative_price,
            urgency_level_claimed=args.urgency,
            need_score=args.need,
            bnpl_installments=args.bnpl_installments,
            bnpl_installment_amount=args.bnpl_amount,
            bnpl_upfront_fee=args.bnpl_fee,
            bnpl_period_days=args.bnpl_period_days,
            is_subscription=args.subscription,
            billing_cycle_months=args.cycle_months,
            cancellation_difficulty=args.cancel_difficulty,
        )
        audit = audit_purchase(item, profile)
        if args.format == "json":
            output = json.dumps(asdict(audit), indent=2)
        elif args.format == "html":
            output = render_html(audit)
        else:
            output = render_markdown(audit, frame=args.frame)

        if args.out:
            args.out.write_text(output, encoding="utf-8")
            print(f"Wrote {args.format} audit to {args.out}")
        else:
            print(output)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
