---
name: cognitive-debiasing-coach
description: Maps detected dark patterns to validated psychological mechanisms (System 1 heuristics, Default Bias, Scarcity, Anchoring, Payment Decoupling) and delivers tailored debiasing frames (Work-Hours, Opportunity Cost, Future-Self Regret). Use alongside agentconsumer for rational decision coaching and behavioral experiments.
---

# Cognitive Debiasing Coach

Translate financial and UI findings into **System 2 cognitive forcing functions** grounded in behavioral economics and consumer psychology.

## Mechanism-to-Frame Mapping

| Dark Pattern / Trigger | Psychological Mechanism | Recommended Debiasing Frame |
| :--- | :--- | :--- |
| **Fake Urgency / Flash Sale** | Scarcity Heuristic & FOMO (System 1) | **Cooling-Off Rule (24h–72h):** *"If it's still worth it in 72 hours, buy it then."* |
| **BNPL / 0% Installments** | Payment Decoupling & Hyperbolic Discounting | **Effective APR + Total Cash Outlay:** Re-couple the full price and show interest/fee markup. |
| **Pre-checked Add-ons** | Default Bias & Status Quo Bias | **Explicit Opt-Out Prompt:** Name the exact currency amount saved by unchecking. |
| **Strikethrough / Voucher Anchor** | Anchoring & Reference Price Distortion | **Substitute & Market Baseline:** Compare against the cheapest comparable alternative. |
| **Impulse / Status Purchase** | Hedonic Adaptation & Affect Heuristic | **Work-Hours Equivalent:** Express True TCO in hours of the user's net labor. |
| **Subscriptions** | Mental Accounting & Pennies-a-Day Framing | **5-Year Opportunity Cost:** Show 5-year compounded cost if invested instead. |

## Usage with `agentconsumer`
Pass `--frame` to `run_audit.py audit` (`full`, `work_hours`, `opportunity_cost`, or `dark_patterns`) to emphasize the target psychological debiasing frame in the output.
When speaking **Bahasa Indonesia**, translate the frame naturally (e.g., *"Harga ini setara X jam kerja kamu"*, *"Tahan dulu 72 jam sebelum checkout"*, *"Matikan centang Proteksi Gadget untuk langsung hemat Rp X"*).
