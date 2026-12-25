"""Deterministic financial and rationality calculators."""

from __future__ import annotations

from .models import (
    BNPLAnalysis,
    PurchaseInput,
    SubscriptionAnalysis,
    TCOBreakdown,
    UserProfile,
)


def calculate_true_tco(item: PurchaseInput, profile: UserProfile) -> TCOBreakdown:
    """Compute True Total Cost of Ownership excluding removable pre-checked add-ons."""
    extra_fees = (
        max(0.0, item.shipping_and_handling)
        + max(0.0, item.taxes_and_duties)
        + max(0.0, item.mandatory_addons)
    )
    lifecycle_maint = max(0.0, item.annual_maintenance_cost) * max(
        0.1, item.expected_lifespan_years
    )
    resale = max(0.0, item.resale_value)

    true_tco = max(0.0, item.listed_price + extra_fees + lifecycle_maint - resale)
    base = max(0.01, item.listed_price)
    hidden_fee_markup_pct = (extra_fees / base) * 100.0

    uses = max(1, item.expected_uses)
    cost_per_use = true_tco / uses

    wage = max(0.01, profile.net_hourly_wage)
    work_hours = true_tco / wage

    budget = max(0.01, profile.monthly_discretionary_budget)
    budget_pct = (true_tco / budget) * 100.0

    alt_premium_pct = None
    if (
        item.cheapest_comparable_alternative is not None
        and item.cheapest_comparable_alternative > 0
    ):
        alt_premium_pct = (
            (true_tco - item.cheapest_comparable_alternative)
            / item.cheapest_comparable_alternative
        ) * 100.0

    return TCOBreakdown(
        listed_price=round(item.listed_price, 2),
        hidden_and_extra_fees=round(extra_fees, 2),
        prechecked_addons_removed=round(max(0.0, item.prechecked_addons), 2),
        lifecycle_maintenance=round(lifecycle_maint, 2),
        expected_resale_value=round(resale, 2),
        true_tco=round(true_tco, 2),
        hidden_fee_markup_pct=round(hidden_fee_markup_pct, 2),
        cost_per_use=round(cost_per_use, 2),
        work_hours_equivalent=round(work_hours, 2),
        budget_impact_pct=round(budget_pct, 2),
        alternative_premium_pct=round(alt_premium_pct, 2)
        if alt_premium_pct is not None
        else None,
    )


def calculate_bnpl_effective_apr(
    principal: float,
    installments: int,
    installment_amount: float,
    upfront_fee: float = 0.0,
    period_days: int = 30,
) -> BNPLAnalysis:
    """Solve for the exact periodic IRR and annualized effective APR of a BNPL/loan offer.

    Net amount received at t=0 is (principal - upfront_fee).
    If payments start at t=1..installments, solves:
      (principal - upfront_fee) = sum_{k=1..N} installment_amount / (1 + r)^k
    """
    n = max(1, installments)
    net_financed = principal - max(0.0, upfront_fee)
    total_paid = max(0.0, upfront_fee) + n * max(0.0, installment_amount)
    total_cost = total_paid - principal
    markup_pct = (total_cost / max(0.01, principal)) * 100.0

    if net_financed <= 0 or total_paid <= principal:
        period_rate = 0.0
    else:
        # Bisection search for periodic rate r in [0.0, 5.0]
        low, high = 0.0, 5.0
        for _ in range(80):
            mid = (low + high) / 2.0
            if mid == 0.0:
                pv = n * installment_amount
            else:
                pv = sum(installment_amount / ((1.0 + mid) ** k) for k in range(1, n + 1))
            if pv > net_financed:
                low = mid
            else:
                high = mid
        period_rate = (low + high) / 2.0

    periods_per_year = 365.0 / max(1, period_days)
    effective_apr = ((1.0 + period_rate) ** periods_per_year - 1.0) * 100.0

    if effective_apr >= 36.0:
        warning = (
            f"Predatory/high-cost financing: {effective_apr:.1f}% effective APR "
            f"(even if marketed as low or 0% interest)."
        )
    elif effective_apr >= 15.0:
        warning = (
            f"Expensive financing: {effective_apr:.1f}% effective APR. "
            "Paying cash or waiting saves money."
        )
    elif effective_apr > 0.0:
        warning = f"Moderate financing cost: {effective_apr:.1f}% effective APR."
    else:
        warning = "True 0% financing (no fee or interest markup detected)."

    return BNPLAnalysis(
        principal=round(principal, 2),
        total_paid=round(total_paid, 2),
        total_financing_cost=round(total_cost, 2),
        markup_pct=round(markup_pct, 2),
        effective_apr_pct=round(effective_apr, 2),
        period_rate_pct=round(period_rate * 100.0, 3),
        installments=n,
        warning=warning,
    )


def calculate_subscription_compounding(
    price_per_cycle: float,
    billing_cycle_months: int = 1,
    annual_opportunity_rate: float = 0.05,
    cancellation_difficulty: int = 1,
) -> SubscriptionAnalysis:
    """Compute multi-year subscription compounding and opportunity cost."""
    cycle = max(1, billing_cycle_months)
    monthly_eq = max(0.0, price_per_cycle) / cycle
    annual_cost = monthly_eq * 12.0

    y1 = annual_cost
    y3 = annual_cost * 3.0
    y5 = annual_cost * 5.0

    # Future value of monthly payments invested at annual_opportunity_rate
    r_m = max(0.0, annual_opportunity_rate) / 12.0
    months = 60
    if r_m == 0.0:
        y5_opp = y5
    else:
        y5_opp = monthly_eq * (((1.0 + r_m) ** months - 1.0) / r_m)

    if cancellation_difficulty >= 4:
        warning = (
            "High Roach-Motel risk: cancellation requires high friction. "
            "Set a calendar reminder or use a virtual/capped card."
        )
    elif y5_opp >= 1000.0:
        warning = (
            f"Silent wealth drain: 5-year opportunity cost is {y5_opp:.2f}. "
            "Verify monthly usage justifies keeping it active."
        )
    else:
        warning = "Manageable recurring cost; review usage every 90 days."

    return SubscriptionAnalysis(
        monthly_equivalent=round(monthly_eq, 2),
        year_1_cost=round(y1, 2),
        year_3_cost=round(y3, 2),
        year_5_cost=round(y5, 2),
        year_5_with_opportunity_cost=round(y5_opp, 2),
        cancellation_friction_score=cancellation_difficulty,
        warning=warning,
    )
