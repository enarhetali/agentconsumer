---
name: tnc-fineprint-extractor
description: Extracts hidden fees, auto-renewal traps, cancellation friction, late-payment penalties, and warranty exclusions from Terms & Conditions, screenshots, or PDF contracts. Use alongside agentconsumer when evaluating subscriptions, BNPL, insurance, or high-ticket warranties.
---

# T&C Fine-Print Extractor

Turn dense Terms & Conditions, checkout disclaimers, and warranty notes into 3–5 concrete financial and behavioral risk bullets.

## Extraction Protocol

1. **Read the Source**
   - Use `read_file` for PDFs, DOCX, or screenshots of fine print.
2. **Scan for 5 High-Risk Clauses**
   - **Renewal & Price-Hike Triggers:** Introductory promo rate vs. standard renewal rate, and exact notice window (e.g., *"cancel 48h before renewal"*).
   - **Cancellation Friction (Roach Motel):** Does cancellation require email, phone call, live chat, or visiting a branch?
   - **Hidden Fees & Penalties:** Admin fees, platform fees, early termination fees, late-payment compounding, or FX conversion markups.
   - **Warranty Exclusions:** Distributor vs. official service center coverage, dead-pixel thresholds, or void-on-seal-break clauses.
   - **Binding Arbitration / No-Refund Clauses:** Non-refundable deposits or "store credit only" return rules.
3. **Output Format**
   - Return a concise **Fine-Print Risk Summary** with exact quoted clauses and feed any discovered fees or cancellation-difficulty scores (`1–5`) into `agentconsumer`.
