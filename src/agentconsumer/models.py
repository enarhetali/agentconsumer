"""Data models for AgentConsumer."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Optional

DomainType = Literal["ecommerce", "subscription", "financial", "general"]
VerdictType = Literal["BUY", "WAIT", "SKIP"]
RiskLevel = Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]


@dataclass
class UserProfile:
    currency: str = "USD"
    net_hourly_wage: float = 25.0
    monthly_discretionary_budget: float = 500.0
    cooling_off_threshold: float = 100.0
    max_single_purchase_pct_of_budget: float = 30.0
    opportunity_cost_annual_rate: float = 0.05
    existing_subscriptions_monthly: float = 0.0


@dataclass
class DarkPatternFinding:
    pattern_id: str
    name: str
    category: str
    severity: int  # 1 (minor) to 5 (severe)
    evidence: str
    financial_impact: float = 0.0


@dataclass
class PurchaseInput:
    name: str
    domain: DomainType = "ecommerce"
    listed_price: float = 0.0
    shipping_and_handling: float = 0.0
    taxes_and_duties: float = 0.0
    mandatory_addons: float = 0.0
    prechecked_addons: float = 0.0
    annual_maintenance_cost: float = 0.0
    expected_lifespan_years: float = 3.0
    expected_uses: int = 50
    resale_value: float = 0.0
    cheapest_comparable_alternative: Optional[float] = None
    urgency_level_claimed: str = "none"  # none, low, high
    need_score: int = 5  # 1 (pure impulse) to 10 (essential need)
    # Optional BNPL / financing fields
    bnpl_installments: int = 0
    bnpl_installment_amount: float = 0.0
    bnpl_upfront_fee: float = 0.0
    bnpl_period_days: int = 30
    # Optional subscription fields
    is_subscription: bool = False
    billing_cycle_months: int = 1
    cancellation_difficulty: int = 1  # 1 (one-click) to 5 (phone/retention maze)
    observed_patterns: list[DarkPatternFinding] = field(default_factory=list)


@dataclass
class TCOBreakdown:
    listed_price: float
    hidden_and_extra_fees: float
    prechecked_addons_removed: float
    lifecycle_maintenance: float
    expected_resale_value: float
    true_tco: float
    hidden_fee_markup_pct: float
    cost_per_use: float
    work_hours_equivalent: float
    budget_impact_pct: float
    alternative_premium_pct: Optional[float] = None


@dataclass
class BNPLAnalysis:
    principal: float
    total_paid: float
    total_financing_cost: float
    markup_pct: float
    effective_apr_pct: float
    period_rate_pct: float
    installments: int
    warning: str


@dataclass
class SubscriptionAnalysis:
    monthly_equivalent: float
    year_1_cost: float
    year_3_cost: float
    year_5_cost: float
    year_5_with_opportunity_cost: float
    cancellation_friction_score: int
    warning: str


@dataclass
class RationalityAudit:
    item_name: str
    domain: DomainType
    currency: str
    verdict: VerdictType
    rationality_score: int  # 0 to 100
    manipulation_risk: RiskLevel
    cooling_off_hours: int
    tco: TCOBreakdown
    bnpl: Optional[BNPLAnalysis]
    subscription: Optional[SubscriptionAnalysis]
    findings: list[DarkPatternFinding]
    bias_checks: list[str]
    action_steps: list[str]
