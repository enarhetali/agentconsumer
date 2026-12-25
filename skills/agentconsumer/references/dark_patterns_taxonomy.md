# Dark Patterns & Rationality Detection Checklist

Use this checklist when inspecting live pages (via `browser` subagent), screenshots, or T&Cs.

## 1. E-Commerce & Checkout
- **Fake Urgency / Scarcity (`fake_urgency`)**: Resetting countdown timers, "Only 1 left at this price!", "Sale ends in 04:59" that resets on reload.
- **Drip Pricing / Hidden Fees (`drip_pricing`)**: Mandatory service, platform, handling, or convenience fees that appear only at the final payment screen.
- **Sneak into Basket (`prechecked_addon`)**: Pre-checked shipping protection, extended warranty, charity round-up, or priority processing.
- **Decoy Pricing (`decoy_pricing`)**: An intentionally unattractive middle tier designed to steer buyers to the highest-priced option.
- **Confirmshaming (`confirmshaming`)**: Manipulative opt-out buttons ("No thanks, I prefer paying full price").

## 2. Subscription & SaaS
- **Roach Motel (`roach_motel`)**: 1-click signup, but cancellation requires calling support, waiting in live chat, or navigating hidden settings.
- **Forced Continuity (`forced_continuity`)**: "Free trial" requiring a card that auto-converts to full billing without a prominent pre-charge reminder.
- **Bait-and-Switch Renewal (`bait_and_switch_renewal`)**: Year-1 promo price jumps 2x–5x at renewal in fine print.

## 3. Financial & BNPL
- **0% Interest Fee Illusion (`bnpl_fee_illusion`)**: Marketed as "0% APR" while charging upfront admin, processing, or per-installment fees. Always compute effective APR.
- **Pre-checked Credit Insurance (`prechecked_insurance`)**: Bundled payment protection or life insurance added silently.
- **Dynamic Currency Conversion (`fx_markup_trap`)**: Offering to charge in your home currency at a 3–7% worse exchange rate.

## 4. Behavioral / Cognitive Triggers
- **Manufactured Social Proof (`social_proof_fabrication`)**: "23 people have this in their cart" or unverified 5-star review floods.
- **Payment Decoupling**: Splitting a \$300 impulse buy into "just 4 payments of \$75" to mask budget impact.
