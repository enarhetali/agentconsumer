"""AgentConsumer: Rational consumer decision co-pilot and dark pattern auditor."""

__version__ = "0.1.0"

from .auditor import audit_purchase, render_html, render_markdown
from .calculators import (
    calculate_bnpl_effective_apr,
    calculate_subscription_compounding,
    calculate_true_tco,
)
from .models import (
    BNPLAnalysis,
    DarkPatternFinding,
    PurchaseInput,
    RationalityAudit,
    SubscriptionAnalysis,
    TCOBreakdown,
    UserProfile,
)

__all__ = [
    "BNPLAnalysis",
    "DarkPatternFinding",
    "PurchaseInput",
    "RationalityAudit",
    "SubscriptionAnalysis",
    "TCOBreakdown",
    "UserProfile",
    "audit_purchase",
    "calculate_bnpl_effective_apr",
    "calculate_subscription_compounding",
    "calculate_true_tco",
    "render_html",
    "render_markdown",
]
