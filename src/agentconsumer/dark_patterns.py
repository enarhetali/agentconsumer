"""Dark pattern taxonomy, registry, and risk scoring."""

from __future__ import annotations

from dataclasses import dataclass

from .models import DarkPatternFinding, PurchaseInput, RiskLevel


@dataclass(frozen=True)
class DarkPatternDefinition:
    pattern_id: str
    name: str
    category: str
    default_severity: int
    cognitive_mechanism: str
    description: str
    countermeasure: str


DARK_PATTERN_REGISTRY: dict[str, DarkPatternDefinition] = {
    "fake_urgency": DarkPatternDefinition(
        pattern_id="fake_urgency",
        name="Fake Urgency / Countdown Timer",
        category="ecommerce",
        default_severity=3,
        cognitive_mechanism="Scarcity Heuristic & FOMO (System 1)",
        description="Resetting countdowns or 'Only 1 left!' banners designed to bypass deliberation.",
        countermeasure="Open in an incognito tab or wait 24 hours; real stock rarely vanishes on timer.",
    ),
    "drip_pricing": DarkPatternDefinition(
        pattern_id="drip_pricing",
        name="Drip Pricing / Hidden Fees",
        category="ecommerce",
        default_severity=4,
        cognitive_mechanism="Sunk Cost & Anchoring",
        description="Mandatory service, handling, or platform fees revealed only at the final checkout step.",
        countermeasure="Compare True TCO (including all checkout fees) against competitors before paying.",
    ),
    "prechecked_addon": DarkPatternDefinition(
        pattern_id="prechecked_addon",
        name="Sneak into Basket (Pre-checked Add-on)",
        category="ecommerce",
        default_severity=4,
        cognitive_mechanism="Default Bias & Status Quo Bias",
        description="Optional warranty, insurance, or tip pre-selected by default.",
        countermeasure="Uncheck every optional box before clicking Pay.",
    ),
    "decoy_pricing": DarkPatternDefinition(
        pattern_id="decoy_pricing",
        name="Decoy / Anchoring Tier",
        category="ecommerce",
        default_severity=2,
        cognitive_mechanism="Asymmetric Dominance / Anchoring",
        description="An overpriced middle or anchor tier designed to make an expensive plan look like a bargain.",
        countermeasure="Evaluate the cheapest tier against your actual requirements first.",
    ),
    "confirmshaming": DarkPatternDefinition(
        pattern_id="confirmshaming",
        name="Confirmshaming",
        category="ecommerce",
        default_severity=2,
        cognitive_mechanism="Affect Heuristic & Social Guilt Framing",
        description="Guilt-tripping opt-out copy ('No thanks, I hate saving money').",
        countermeasure="Ignore emotional framing; click the decline link.",
    ),
    "roach_motel": DarkPatternDefinition(
        pattern_id="roach_motel",
        name="Roach Motel (Hard-to-Cancel)",
        category="subscription",
        default_severity=5,
        cognitive_mechanism="Friction & Procrastination / Status Quo Bias",
        description="One-click signup but cancellation requires phone calls, chat queues, or hidden menus.",
        countermeasure="Use a single-use or capped virtual card and set a cancellation reminder on day 1.",
    ),
    "forced_continuity": DarkPatternDefinition(
        pattern_id="forced_continuity",
        name="Forced Continuity / Silent Auto-Renewal",
        category="subscription",
        default_severity=4,
        cognitive_mechanism="Inattention & Default Bias",
        description="Free trial silently converts into a full-price recurring charge without clear notice.",
        countermeasure="Cancel immediately after starting a trial if you only want to test it.",
    ),
    "bait_and_switch_renewal": DarkPatternDefinition(
        pattern_id="bait_and_switch_renewal",
        name="Bait-and-Switch Renewal Hike",
        category="subscription",
        default_severity=4,
        cognitive_mechanism="Present Bias & Reference Price Anchoring",
        description="Introductory promo rate jumps 2x–5x on renewal.",
        countermeasure="Calculate the Year-2 renewal price before subscribing.",
    ),
    "bnpl_fee_illusion": DarkPatternDefinition(
        pattern_id="bnpl_fee_illusion",
        name="0% Interest Fee Illusion",
        category="financial",
        default_severity=5,
        cognitive_mechanism="Payment Decoupling & Hyperbolic Discounting",
        description="Marketed as 0% APR while charging upfront admin, platform, or installment fees.",
        countermeasure="Compute effective APR including all fees; pay cash if APR > savings rate.",
    ),
    "prechecked_insurance": DarkPatternDefinition(
        pattern_id="prechecked_insurance",
        name="Pre-checked Credit / Shipping Insurance",
        category="financial",
        default_severity=4,
        cognitive_mechanism="Default Bias & Risk-Aversion Exploitation",
        description="Bundled protection or credit-life insurance added silently to financing.",
        countermeasure="Opt out unless the policy covers a catastrophic risk you cannot self-insure.",
    ),
    "fx_markup_trap": DarkPatternDefinition(
        pattern_id="fx_markup_trap",
        name="Dynamic Currency Conversion / FX Trap",
        category="financial",
        default_severity=3,
        cognitive_mechanism="Familiarity Bias & Opaque Pricing",
        description="Charging in your home currency at an inflated exchange rate instead of local currency.",
        countermeasure="Always choose to pay in the merchant's local currency via a low-FX card.",
    ),
    "social_proof_fabrication": DarkPatternDefinition(
        pattern_id="social_proof_fabrication",
        name="Manufactured Social Proof",
        category="general",
        default_severity=3,
        cognitive_mechanism="Bandwagon / Social Proof Heuristic",
        description="'14 people are viewing this right now' or cherry-picked unverified reviews.",
        countermeasure="Check independent review platforms and look for 3-star reviews for real flaws.",
    ),
}


def auto_detect_patterns(item: PurchaseInput) -> list[DarkPatternFinding]:
    """Infer dark patterns from quantitative PurchaseInput fields if not already listed."""
    findings = list(item.observed_patterns)
    existing_ids = {f.pattern_id for f in findings}

    if item.prechecked_addons > 0 and "prechecked_addon" not in existing_ids:
        findings.append(
            DarkPatternFinding(
                pattern_id="prechecked_addon",
                name=DARK_PATTERN_REGISTRY["prechecked_addon"].name,
                category="ecommerce",
                severity=4,
                evidence=f"Pre-checked add-ons totaling {item.prechecked_addons:.2f} detected.",
                financial_impact=item.prechecked_addons,
            )
        )

    extra_fees = (
        max(0.0, item.shipping_and_handling)
        + max(0.0, item.taxes_and_duties)
        + max(0.0, item.mandatory_addons)
    )
    if item.listed_price > 0 and (extra_fees / item.listed_price) >= 0.15 and "drip_pricing" not in existing_ids:
        findings.append(
            DarkPatternFinding(
                pattern_id="drip_pricing",
                name=DARK_PATTERN_REGISTRY["drip_pricing"].name,
                category="ecommerce",
                severity=4,
                evidence=f"Checkout fees add {(extra_fees / item.listed_price) * 100:.1f}% above listed price.",
                financial_impact=extra_fees,
            )
        )

    if item.urgency_level_claimed.lower() == "high" and "fake_urgency" not in existing_ids:
        findings.append(
            DarkPatternFinding(
                pattern_id="fake_urgency",
                name=DARK_PATTERN_REGISTRY["fake_urgency"].name,
                category="ecommerce",
                severity=3,
                evidence="High-pressure urgency/scarcity claim flagged.",
            )
        )

    if item.is_subscription and item.cancellation_difficulty >= 4 and "roach_motel" not in existing_ids:
        findings.append(
            DarkPatternFinding(
                pattern_id="roach_motel",
                name=DARK_PATTERN_REGISTRY["roach_motel"].name,
                category="subscription",
                severity=5,
                evidence=f"Cancellation difficulty rated {item.cancellation_difficulty}/5.",
            )
        )

    return findings


def classify_manipulation_risk(findings: list[DarkPatternFinding]) -> RiskLevel:
    if not findings:
        return "LOW"
    total_severity = sum(f.severity for f in findings)
    max_sev = max(f.severity for f in findings)
    if total_severity >= 10 or max_sev >= 5 and len(findings) >= 2:
        return "CRITICAL"
    if total_severity >= 6 or max_sev >= 4:
        return "HIGH"
    if total_severity >= 3:
        return "MEDIUM"
    return "LOW"
