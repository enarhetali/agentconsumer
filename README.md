# AgentConsumer

Rational consumer decision co-pilot and dark pattern auditor (English & Bahasa Indonesia).

## What It Does
- **True TCO Calculator**: Computes listed price + hidden checkout fees + lifecycle maintenance - resale value, plus work-hours equivalent, cost-per-use, and monthly budget impact.
- **BNPL / Cicilan Effective APR**: Solves exact IRR to expose "0% interest" offers that hide upfront admin or platform fees.
- **Subscription Compounding**: Calculates 1-, 3-, and 5-year costs with opportunity cost and cancellation friction (Roach Motel) risk.
- **Dark Pattern Radar & Debiasing**: Detects 12+ dark patterns mapped to psychological mechanisms (*Default Bias*, *Scarcity Heuristic*, *Payment Decoupling*, *Anchoring*) and delivers a `BUY` / `WAIT` / `SKIP` verdict.
- **Bundled Antigravity Skills (`skills/`)**:
  - `agentconsumer` (core orchestrator, bilingual EN/ID)
  - `indonesian-marketplace-auditor` (Shopee, Tokopedia, TikTok Shop, Blibli)
  - `tnc-fineprint-extractor` (fine-print & warranty extraction)
  - `cognitive-debiasing-coach` (psychological framing & `--frame` modes)

## Installation (For Others Trying This Agent)

### Windows (PowerShell)
```powershell
git clone https://github.com/<your-username>/agentconsumer.git
cd agentconsumer
.\install.ps1
```

### macOS / Linux
```bash
git clone https://github.com/<your-username>/agentconsumer.git
cd agentconsumer
chmod +x install.sh && ./install.sh
```

### Configure Your Personal Baseline
```powershell
agentconsumer profile --currency IDR --wage 150000 --budget 3000000 --cooling-off 500000
```

## CLI Usage & Tests
Run unit tests:
```powershell
python -m unittest discover -s tests -v
```

Run an audit:
```powershell
agentconsumer audit --name "Noise-Canceling Headphones" --price 299 --shipping 15 --prechecked-addons 29 --urgency high --need 4 --alternative-price 199
```

## Browser Extension (Chrome / Edge)
1. Open `chrome://extensions` (or `edge://extensions`).
2. Enable **Developer mode** (top right).
3. Click **Load unpacked** and select the `extension/` folder.
4. Visit any marketplace or SaaS checkout page (Shopee, Tokopedia, Lazada, Blibli, TikTok Shop, Amazon, eBay, etc.) and click the **AgentConsumer** toolbar icon.
