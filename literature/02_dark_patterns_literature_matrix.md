# Dark Patterns & Cognitive Debiasing: MECE Literature Synthesis

This synthesis grounds **AgentConsumer** and your Psychology thesis in 14 verified, Open-Access studies retrieved from OpenAlex (2018–2025).

---

## 1. MECE Data Extraction Matrix

| Study ID | Citation | Pillar (RQ) | Venue & Citations | Core Focus & Empirical / Conceptual Contribution | Relevance to AgentConsumer & Thesis |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | Gray et al. (2018) | RQ1 | CHI (1,723) | Foundational UX dark-pattern taxonomy: *Nagging, Obstruction, Sneaking, Interface Interference, Forced Action*. | Defines `prechecked_addon` (*Sneaking*) and `roach_motel` (*Obstruction*). |
| **S02** | Mathur et al. (2019) | RQ1, RQ2 | CSCW / PACMHCI (1,801) | Large-scale crawl of ~11K shopping websites identifying 1,818 dark patterns across 15 types; links UI patterns to cognitive biases (scarcity, anchoring, default). | Empirical baseline for e-commerce dark patterns (`fake_urgency`, `drip_pricing`, `confirmshaming`). |
| **S03** | Nouwens et al. (2020) | RQ2 | CHI (982) | Scraped 10,000+ consent pop-ups; showed removing an explicit reject button increases consent by ~22–23 percentage points. | Quantifies **Default Bias** and asymmetric friction in choice architecture. |
| **S04** | Di Geronimo et al. (2020) | RQ2 | CHI (498) | Audited 240 mobile apps: 95% contained dark patterns, yet users often failed to recognize them ("dark pattern blindness"). | Justifies automated detection in AgentConsumer rather than relying on user vigilance. |
| **S05** | Luguri & Strahilevitz (2021) | RQ2 | J. Legal Analysis (949) | Randomized experiments ($N > 3,000$): mild dark patterns doubled uptake of dubious programs; aggressive dark patterns nearly quadrupled it, while causing **post-decision resentment**. | Direct template for your 3-arm RCT (`decision` + `perceived_manipulation_1_7` DVs). |
| **S06** | Mathur et al. (2021) | RQ1 | CHI (705) | Normative framework defining *what makes a dark pattern dark*: asymmetric, covert, deceptive, information-hiding, and restrictive choice architectures. | Operationalizes manipulation severity scoring (`1–5`) in `dark_patterns.py`. |
| **S07** | Bongard-Blanchy et al. (2021) | RQ2, RQ3 | DIS (397) | End-user study showing consumers **still get manipulated even when aware** of dark patterns ("I am definitely manipulated, even when I am aware of it"). | Proves *generic warnings* fail (your `generic_warning` arm) and motivates active **cognitive forcing**. |
| **S08** | Buçinca et al. (2021) | RQ3 | PACMHCI (2,834) | Demonstrated that **cognitive forcing functions** (e.g., delaying AI/default suggestions, requiring deliberation) significantly reduce System 1 overreliance. | Theoretical backbone for AgentConsumer's `24h/72h` cooling-off and work-hours framing. |
| **S09** | Gray et al. (2021) | RQ2 | PACMHCI (197) | Qualitative & empirical accounts of dark patterns as **felt manipulation** by end users. | Validates measuring subjective `perceived_manipulation` in your experiment. |
| **S10** | Graßl et al. (2021) | RQ3 | J. Digital Social Res. (181) | Contrasts dark patterns with **bright patterns** (pro-consumer nudges that make privacy-protective/rational choices salient). | Positions AgentConsumer as a **bright-pattern co-pilot**. |
| **S11** | OECD (2022) | RQ1, RQ2 | OECD Digital Economy (257) | Policy synthesis of commercial dark patterns: drip pricing, hidden subscription traps, bait-and-switch, and consumer welfare harms. | Supports BNPL/subscription TCO calculations and consumer protection framing. |
| **S12** | Kollmer & Eckhardt (2022) | RQ1 | BISE (129) | Information-systems conceptualization distinguishing dark patterns from benign persuasion and outlining behavioral research agendas. | Useful for theoretical demarcation in Thesis Chapter 2. |
| **S13** | Gray et al. (2024) | RQ1 | CHI (266) | Unified **Ontology of Dark Patterns Knowledge** harmonizing HCI, legal, and regulatory taxonomies. | Standardizes pattern IDs across `dark_patterns.py`. |
| **S14** | Kran et al. (2025) | RQ1, RQ3 | ICLR (115) | *DarkBench*: benchmarks manipulative/dark patterns in LLM outputs (sycophancy, sneaking, brand bias). | Ensures AgentConsumer itself remains neutral and pro-consumer. |

---

## 2. Thematic Cross-Comparison (Thesis Synthesis Starter)

- **Why Dark Patterns Work (RQ1–RQ2):** Rather than simple UI tricks, Gray et al. (2018) and Mathur et al. (2019, 2021) show that dark patterns systematically exploit **System 1** heuristics—such as default bias (Nouwens et al., 2020), artificial scarcity, and drip pricing (OECD, 2022). Critically, Di Geronimo et al. (2020) found that 95% of mobile apps use dark patterns while users frequently fail to notice them.
- **The Awareness–Action Gap (RQ2–RQ3):** Even when consumers *do* notice manipulative designs, Bongard-Blanchy et al. (2021) demonstrated that awareness alone does not prevent compliance, and Luguri and Strahilevitz (2021) showed that aggressive dark patterns nearly quadruple unwanted sign-ups while increasing post-decision resentment (Gray et al., 2021).
- **From Passive Warnings to Cognitive Forcing (RQ3):** To bridge the awareness–action gap, Buçinca et al. (2021) proved that **cognitive forcing functions**—interventions that introduce deliberate friction and slow down System 1 processing—outperform passive explanations. Combined with **bright-pattern** choice architecture (Graßl et al., 2021), this directly justifies **AgentConsumer**'s work-hours framing, effective APR exposure, and 24–72h cooling-off prompts over generic consumer tips.

---

## 3. Verified References (APA 7th, Open Access)

1. Bongard-Blanchy, K., Rossi, A., Rivas, S., Doublet, S., Koenig, V., & Lenzini, G. (2021). "I am definitely manipulated, even when I am aware of it. It's ridiculous!" - Dark patterns from the end-user perspective. *Proceedings of the Designing Interactive Systems Conference (DIS)*, 763–776. https://doi.org/10.1145/3461778.3462086
2. Buçinca, Z., Malaya, M. B., & Gajos, K. Z. (2021). To trust or to think: Cognitive forcing functions can reduce overreliance on AI in AI-assisted decision-making. *Proceedings of the ACM on Human-Computer Interaction*, 5(CSCW1), 1–21. https://doi.org/10.1145/3449287
3. Di Geronimo, L., Braz, L., Fregnan, E., Palomba, F., & Bacchelli, A. (2020). UI dark patterns and where to find them: A study on mobile applications and user perception. *Proceedings of the CHI Conference on Human Factors in Computing Systems*, 1–14. https://doi.org/10.1145/3313831.3376600
4. Graßl, P., Schraffenberger, H., Zuiderveen Borgesius, F., & Buijzen, M. (2021). Dark and bright patterns in cookie consent requests. *Journal of Digital Social Research*, 3(1), 1–38. https://doi.org/10.33621/jdsr.v3i1.54
5. Gray, C. M., Chen, J., Chivukula, S. S., & Qu, L. (2021). End user accounts of dark patterns as felt manipulation. *Proceedings of the ACM on Human-Computer Interaction*, 5(CSCW2), 1–25. https://doi.org/10.1145/3479516
6. Gray, C. M., Kou, Y., Battles, B., Hoggatt, J., & Toombs, A. L. (2018). The dark (patterns) side of UX design. *Proceedings of the CHI Conference on Human Factors in Computing Systems*, 1–14. https://doi.org/10.1145/3173574.3174108
7. Gray, C. M., Santos, C. T., & Bielova, N. (2024). An ontology of dark patterns knowledge: Foundations, definitions, and a pathway for shared knowledge-building. *Proceedings of the CHI Conference on Human Factors in Computing Systems*. https://doi.org/10.1145/3613904.3642436
8. Kollmer, T., & Eckhardt, A. (2022). Dark patterns: Conceptualization and future research directions. *Business & Information Systems Engineering*, 65, 201–208. https://doi.org/10.1007/s12599-022-00783-7
9. Kran, E., Nguyen, H. M., Kundu, A., et al. (2025). DarkBench: Benchmarking dark patterns in large language models. *International Conference on Learning Representations (ICLR)*. https://doi.org/10.48550/arxiv.2503.10728
10. Luguri, J. B., & Strahilevitz, L. J. (2021). Shining a light on dark patterns. *Journal of Legal Analysis*, 13(1), 43–109. https://doi.org/10.1093/jla/laaa006
11. Mathur, A., Acar, G., Friedman, M. J., Lucherini, E., Mayer, J., Chetty, M., & Narayanan, A. (2019). Dark patterns at scale: Findings from a crawl of 11K shopping websites. *Proceedings of the ACM on Human-Computer Interaction*, 3(CSCW), 1–32. https://doi.org/10.1145/3359183
12. Mathur, A., Kshirsagar, M., & Mayer, J. R. (2021). What makes a dark pattern... dark? Design attributes, normative considerations, and measurement methods. *Proceedings of the CHI Conference on Human Factors in Computing Systems*, 1–18. https://doi.org/10.1145/3411764.3445610
13. Nouwens, M., Liccardi, I., Veale, M., Karger, D., & Kagal, L. (2020). Dark patterns after the GDPR: Scraping consent pop-ups and demonstrating their influence. *Proceedings of the CHI Conference on Human Factors in Computing Systems*, 1–13. https://doi.org/10.1145/3313831.3376321
14. OECD. (2022). *Dark commercial patterns* (OECD Digital Economy Papers No. 336). OECD Publishing. https://doi.org/10.1787/44f5e846-en
