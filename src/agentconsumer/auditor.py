"""Core rationality auditor and Markdown/HTML report renderers."""

from __future__ import annotations

import html

from .calculators import (
    calculate_bnpl_effective_apr,
    calculate_subscription_compounding,
    calculate_true_tco,
)
from .dark_patterns import (
    DARK_PATTERN_REGISTRY,
    auto_detect_patterns,
    classify_manipulation_risk,
)
from .models import (
    DarkPatternFinding,
    PurchaseInput,
    RationalityAudit,
    UserProfile,
    VerdictType,
)


def audit_purchase(item: PurchaseInput, profile: UserProfile) -> RationalityAudit:
    """Run a full rationality and dark-pattern audit on a purchase or offer."""
    tco = calculate_true_tco(item, profile)
    findings = auto_detect_patterns(item)

    bnpl = None
    if item.bnpl_installments > 0 and item.bnpl_installment_amount > 0:
        principal = tco.true_tco if tco.true_tco > 0 else item.listed_price
        bnpl = calculate_bnpl_effective_apr(
            principal=principal,
            installments=item.bnpl_installments,
            installment_amount=item.bnpl_installment_amount,
            upfront_fee=item.bnpl_upfront_fee,
            period_days=item.bnpl_period_days,
        )
        if bnpl.effective_apr_pct >= 15.0 and not any(
            f.pattern_id == "bnpl_fee_illusion" for f in findings
        ):
            findings.append(
                DarkPatternFinding(
                    pattern_id="bnpl_fee_illusion",
                    name=DARK_PATTERN_REGISTRY["bnpl_fee_illusion"].name,
                    category="financial",
                    severity=5 if bnpl.effective_apr_pct >= 36.0 else 4,
                    evidence=f"Effective APR is {bnpl.effective_apr_pct:.1f}% (total markup {bnpl.markup_pct:.1f}%).",
                    financial_impact=bnpl.total_financing_cost,
                )
            )

    sub = None
    if item.is_subscription:
        sub = calculate_subscription_compounding(
            price_per_cycle=tco.true_tco if tco.true_tco > 0 else item.listed_price,
            billing_cycle_months=item.billing_cycle_months,
            annual_opportunity_rate=profile.opportunity_cost_annual_rate,
            cancellation_difficulty=item.cancellation_difficulty,
        )

    risk = classify_manipulation_risk(findings)

    # Compute Rationality Score (0..100)
    score = 100
    # Need alignment (need_score 1..10)
    if item.need_score <= 3:
        score -= 25
    elif item.need_score <= 5:
        score -= 10

    # Budget impact
    if tco.budget_impact_pct > profile.max_single_purchase_pct_of_budget:
        score -= min(25, int((tco.budget_impact_pct - profile.max_single_purchase_pct_of_budget) * 0.6) + 5)

    # Hidden fee markup
    if tco.hidden_fee_markup_pct > 10:
        score -= min(15, int(tco.hidden_fee_markup_pct * 0.5))

    # Alternative premium
    if tco.alternative_premium_pct is not None and tco.alternative_premium_pct > 15:
        score -= min(15, int(tco.alternative_premium_pct * 0.3))

    # Dark pattern penalty
    score -= min(30, sum(f.severity for f in findings) * 3)

    # BNPL penalty
    if bnpl and bnpl.effective_apr_pct >= 15.0:
        score -= 15

    score = max(0, min(100, score))

    # Cooling-off period
    cooling_off_hours = 0
    effective_commitment = sub.year_1_cost if sub else tco.true_tco
    if effective_commitment >= profile.cooling_off_threshold:
        cooling_off_hours = 72 if effective_commitment >= profile.cooling_off_threshold * 3 else 24
    if (item.urgency_level_claimed.lower() == "high" or risk in ("HIGH", "CRITICAL")) and cooling_off_hours < 24:
        cooling_off_hours = 24

    # Verdict
    verdict: VerdictType
    if score < 45 or (bnpl and bnpl.effective_apr_pct >= 36.0 and item.need_score < 7):
        verdict = "SKIP"
    elif score < 72 or cooling_off_hours > 0 or risk in ("HIGH", "CRITICAL"):
        verdict = "WAIT"
    else:
        verdict = "BUY"

    # Cognitive bias checks
    bias_checks: list[str] = []
    if item.urgency_level_claimed.lower() == "high":
        bias_checks.append("Scarcity/Urgency Bias: High-pressure timer or stock claim may be manufactured.")
    if item.need_score <= 4:
        bias_checks.append("Impulse / Hedonic Adaptation: Low need score suggests temporary novelty.")
    if tco.alternative_premium_pct is not None and tco.alternative_premium_pct > 20:
        bias_checks.append(
            f"Brand/Anchoring Bias: You are paying {tco.alternative_premium_pct:.1f}% more than a comparable alternative."
        )
    if bnpl is not None:
        bias_checks.append("Payment Decoupling: Installments shrink perceived pain of paying; judge by True TCO.")
    if not bias_checks:
        bias_checks.append("No major cognitive bias triggers detected; verify independent reviews before buying.")

    # Actionable steps
    actions: list[str] = []
    if tco.prechecked_addons_removed > 0:
        actions.append(
            f"Uncheck pre-selected add-ons to save {profile.currency} {tco.prechecked_addons_removed:.2f} immediately."
        )
    if cooling_off_hours > 0:
        actions.append(f"Enforce a {cooling_off_hours}-hour cooling-off rule before completing checkout.")
    for f in findings:
        if f.pattern_id == "prechecked_addon" and tco.prechecked_addons_removed > 0:
            continue
        defn = DARK_PATTERN_REGISTRY.get(f.pattern_id)
        if defn and defn.countermeasure not in actions:
            actions.append(defn.countermeasure)
    if tco.alternative_premium_pct is not None and tco.alternative_premium_pct > 15:
        actions.append(
            f"Inspect the cheaper comparable alternative ({profile.currency} {item.cheapest_comparable_alternative:.2f})."
        )
    if not actions:
        actions.append("Proceed only if it fits your monthly budget and independent reviews are solid.")

    return RationalityAudit(
        item_name=item.name,
        domain=item.domain,
        currency=profile.currency,
        verdict=verdict,
        rationality_score=score,
        manipulation_risk=risk,
        cooling_off_hours=cooling_off_hours,
        tco=tco,
        bnpl=bnpl,
        subscription=sub,
        findings=findings,
        bias_checks=bias_checks,
        action_steps=actions,
    )


def render_markdown(audit: RationalityAudit, frame: str = "full") -> str:
    """Render a concise Markdown scorecard with optional debiasing frame emphasis."""
    c = audit.currency
    lines = [
        f"# AgentConsumer Audit: {audit.item_name}",
        "",
        f"**Verdict:** `{audit.verdict}` | **Rationality Score:** `{audit.rationality_score}/100` | "
        f"**Manipulation Risk:** `{audit.manipulation_risk}`"
        + (f" | **Cooling-Off:** `{audit.cooling_off_hours}h`" if audit.cooling_off_hours else ""),
        "",
    ]

    if frame == "work_hours":
        lines.extend([
            "## Pain-of-Paying (Work-Hours Frame)",
            f"- This purchase costs **{audit.tco.work_hours_equivalent:.1f} hours** of your net labor (**{audit.tco.budget_impact_pct:.1f}%** of your monthly discretionary budget).",
            f"- True TCO: **{c} {audit.tco.true_tco:,.2f}** (Listed: {c} {audit.tco.listed_price:,.2f}).",
        ])
    elif frame == "opportunity_cost":
        five_yr = audit.tco.true_tco * ((1.05) ** 5)
        lines.extend([
            "## Opportunity Cost Frame",
            f"- Spending **{c} {audit.tco.true_tco:,.2f}** today forfeits ~**{c} {five_yr:,.2f}** in 5-year compounded value (at 5% annual return).",
        ])

    if frame in ("full", "opportunity_cost"):
        lines.extend([
            "## 1. True Total Cost of Ownership (TCO)",
            f"- Listed Price: {c} {audit.tco.listed_price:,.2f}",
            f"- Hidden / Extra Fees: {c} {audit.tco.hidden_and_extra_fees:,.2f} (+{audit.tco.hidden_fee_markup_pct:.1f}%)",
            f"- Removable Pre-checked Add-ons: {c} {audit.tco.prechecked_addons_removed:,.2f}",
            f"- Lifecycle Maintenance: {c} {audit.tco.lifecycle_maintenance:,.2f}",
            f"- Expected Resale Value: -{c} {audit.tco.expected_resale_value:,.2f}",
            f"- **True TCO:** **{c} {audit.tco.true_tco:,.2f}**",
            f"- **Work-Hours Equivalent:** {audit.tco.work_hours_equivalent:.1f} hrs | "
            f"**Cost per Use:** {c} {audit.tco.cost_per_use:,.2f} | "
            f"**Monthly Budget Impact:** {audit.tco.budget_impact_pct:.1f}%",
        ])
        if audit.tco.alternative_premium_pct is not None:
            lines.append(f"- **Premium vs. Comparable Alternative:** {audit.tco.alternative_premium_pct:+.1f}%")

    if audit.bnpl:
        lines.extend([
            "",
            "## 2. BNPL / Financing Reality Check",
            f"- Installments: {audit.bnpl.installments} | Total Paid: {c} {audit.bnpl.total_paid:,.2f}",
            f"- Financing Cost: {c} {audit.bnpl.total_financing_cost:,.2f} ({audit.bnpl.markup_pct:.1f}% markup)",
            f"- **Effective APR:** **{audit.bnpl.effective_apr_pct:.2f}%**",
            f"- Note: {audit.bnpl.warning}",
        ])

    if audit.subscription:
        lines.extend([
            "",
            "## 2. Subscription Compounding",
            f"- Monthly Equivalent: {c} {audit.subscription.monthly_equivalent:,.2f}",
            f"- 1-Year: {c} {audit.subscription.year_1_cost:,.2f} | 3-Year: {c} {audit.subscription.year_3_cost:,.2f} | "
            f"5-Year (w/ opportunity cost): **{c} {audit.subscription.year_5_with_opportunity_cost:,.2f}**",
            f"- Note: {audit.subscription.warning}",
        ])

    if frame in ("full", "dark_patterns"):
        lines.extend(["", "## Dark Pattern Radar"])
        if audit.findings:
            for f in audit.findings:
                defn = DARK_PATTERN_REGISTRY.get(f.pattern_id)
                mech = f" | *Mechanism:* {defn.cognitive_mechanism}" if defn else ""
                lines.append(f"- **[{f.severity}/5] {f.name}** ({f.category}{mech}): {f.evidence}")
        else:
            lines.append("- No dark patterns detected.")

    lines.extend(["", "## Cognitive Bias Check"])
    for b in audit.bias_checks:
        lines.append(f"- {b}")

    lines.extend(["", "## Recommended Actions"])
    for idx, step in enumerate(audit.action_steps, 1):
        lines.append(f"{idx}. {step}")

    return "\n".join(lines)


def render_html(audit: RationalityAudit) -> str:
    """Render a self-contained HTML scorecard report."""
    verdict_colors = {
        "BUY": ("#15803d", "#dcfce7"),
        "WAIT": ("#b45309", "#fef3c7"),
        "SKIP": ("#b91c1c", "#fee2e2"),
    }
    fg, bg = verdict_colors[audit.verdict]
    c = html.escape(audit.currency)
    name = html.escape(audit.item_name)

    findings_html = "".join(
        f"<li><strong>[{f.severity}/5] {html.escape(f.name)}</strong> "
        f"({html.escape(f.category)}): {html.escape(f.evidence)}</li>"
        for f in audit.findings
    ) or "<li>No dark patterns detected.</li>"

    biases_html = "".join(f"<li>{html.escape(b)}</li>" for b in audit.bias_checks)
    actions_html = "".join(f"<li>{html.escape(a)}</li>" for a in audit.action_steps)

    extra_sections = ""
    if audit.bnpl:
        extra_sections += f"""
        <div class="card">
          <h2>BNPL / Financing Check</h2>
          <p><strong>Effective APR:</strong> {audit.bnpl.effective_apr_pct:.2f}% |
             <strong>Total Paid:</strong> {c} {audit.bnpl.total_paid:,.2f} |
             <strong>Markup:</strong> {audit.bnpl.markup_pct:.1f}%</p>
          <p>{html.escape(audit.bnpl.warning)}</p>
        </div>"""
    if audit.subscription:
        extra_sections += f"""
        <div class="card">
          <h2>Subscription Compounding</h2>
          <p><strong>Monthly:</strong> {c} {audit.subscription.monthly_equivalent:,.2f} |
             <strong>1-Year:</strong> {c} {audit.subscription.year_1_cost:,.2f} |
             <strong>5-Year (w/ opportunity cost):</strong> {c} {audit.subscription.year_5_with_opportunity_cost:,.2f}</p>
          <p>{html.escape(audit.subscription.warning)}</p>
        </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>AgentConsumer Audit - {name}</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 820px; margin: 2rem auto; padding: 0 1rem; color: #1f2937; background: #f9fafb; }}
  .header {{ display: flex; justify-content: space-between; align-items: center; background: #fff; padding: 1.5rem; border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,.08); margin-bottom: 1rem; }}
  .badge {{ padding: .5rem 1rem; border-radius: 999px; font-weight: 700; color: {fg}; background: {bg}; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: .75rem; margin-bottom: 1rem; }}
  .metric {{ background: #fff; padding: 1rem; border-radius: 10px; box-shadow: 0 1px 2px rgba(0,0,0,.06); }}
  .metric .label {{ font-size: .8rem; color: #6b7280; }}
  .metric .val {{ font-size: 1.25rem; font-weight: 700; margin-top: .25rem; }}
  .card {{ background: #fff; padding: 1.25rem; border-radius: 10px; box-shadow: 0 1px 2px rgba(0,0,0,.06); margin-bottom: 1rem; }}
  h2 {{ margin-top: 0; font-size: 1.05rem; color: #111827; }}
  ul, ol {{ margin: .5rem 0 0; padding-left: 1.25rem; line-height: 1.6; }}
</style>
</head>
<body>
  <div class="header">
    <div>
      <div style="font-size:.85rem;color:#6b7280;">AgentConsumer Rationality Audit</div>
      <h1 style="margin:.2rem 0 0;font-size:1.4rem;">{name}</h1>
    </div>
    <div class="badge">{audit.verdict} &middot; {audit.rationality_score}/100</div>
  </div>
  <div class="grid">
    <div class="metric"><div class="label">True TCO</div><div class="val">{c} {audit.tco.true_tco:,.2f}</div></div>
    <div class="metric"><div class="label">Work Hours</div><div class="val">{audit.tco.work_hours_equivalent:.1f} hrs</div></div>
    <div class="metric"><div class="label">Budget Impact</div><div class="val">{audit.tco.budget_impact_pct:.1f}%</div></div>
    <div class="metric"><div class="label">Manipulation Risk</div><div class="val">{audit.manipulation_risk}</div></div>
  </div>
  {extra_sections}
  <div class="card"><h2>Dark Pattern Radar</h2><ul>{findings_html}</ul></div>
  <div class="card"><h2>Cognitive Bias Check</h2><ul>{biases_html}</ul></div>
  <div class="card"><h2>Recommended Actions</h2><ol>{actions_html}</ol></div>
</body>
</html>"""
