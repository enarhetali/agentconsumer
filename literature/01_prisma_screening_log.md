# PRISMA 2020 Screening & Retrieval Log

- **Source Database:** OpenAlex (`openalex_cli.py`)
- **Date of Search:** 2026-12-25
- **Inclusion Window:** 2018–2026, Open Access (`is_oa: true`), peer-reviewed or major HCI/behavioral economics/AI venues.
- **Research Questions:**
  - **RQ1:** What taxonomies and cognitive mechanisms underlie digital dark patterns?
  - **RQ2:** How do dark patterns affect consumer choice, perceived manipulation, and financial/e-commerce outcomes?
  - **RQ3:** Why does awareness alone fail, and how do cognitive forcing functions and bright patterns support rational debiasing?

## PRISMA Flow Counts

| Stage | Count | Notes |
| :--- | :---: | :--- |
| **Identification (Raw Records)** | 90 | Combined across 5 OpenAlex queries (`rq1_taxonomy`, `rq2_ecommerce_bnpl`, `rq3_debiasing`, `dark_patterns_core`, `dark_patterns_recent`, `cognitive_forcing`) |
| **Duplicates Removed** | 12 | Deduplicated by canonical OpenAlex Work ID and DOI |
| **Records Screened (Title/Abstract)** | 78 | Screened against RQ1–RQ3 relevance |
| **Records Excluded (Off-Topic)** | 64 | Excluded non-UX/non-decision papers matching broad terms (e.g., astronomy "dark matter", clinical guidelines, unrelated LLM benchmarks) |
| **Studies Included in Synthesis** | **14** | 100% Open Access with verified DOIs and metadata |
