# MACH Playbook Wiki Chronological Audit Log

> Append-only changelog and knowledge ingestion ledger following the [Karpathy LLM Wiki Architecture](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).  
> Formato compacto obligatorio para nuevas entradas: 1 línea por evento (`- [YYYY-MM-DD] <action> | <resumen conciso>`). Parseable via `grep "^## \|^- \[" wiki/log.md`.

---

- [2026-12-02] roadmap+ingest | Added `wiki/custom-domain-and-hosting-roadmap.md` (ROADMAP pending execution: `machplaybook.com` #1, GitHub Pages USD 0/mo + ~USD 10.44/yr domain, Cloudflare Pages Plan B, Vercel discarded) and linked from `wiki/index.md` & `wiki/adsense-policy-and-compliance.md`.
- [2026-12-02] feat+ingest | Integrated Gemini Notebook `77885330-843f-4314-924f-f7d95e52dc63` (`mach-playbook-arquitectura-com`), purged 140 obsolete/KDP sources (298 → 158), added `scripts/sync-wiki-to-notebook.mjs` + `scripts/purge-notebook-sources.mjs`, synced LLM Wiki, and ingested TLD recommendation (`machplaybook.com` #1 / `machplaybook.dev` #2) into `wiki/gemini-notebook-integration.md` & `wiki/adsense-policy-and-compliance.md`.
- [2026-12-02] ingest | Modularly ingested session learnings into `wiki/orchestration-efficiency-and-delegation.md`, `wiki/adsense-policy-and-compliance.md` (§9 WAIT audit), `wiki/content-syndication-and-distribution.md` (§11 CI/daily.dev gotchas), and `wiki/index.md`.
- [2026-12-02] feat+docs | Added DEV.to `--update-ctas` backfill, Buffer `--campaign tools|playbooks` UTM spotlights, `.github/workflows/referral-drip.yml` (Mon/Wed/Fri), and documented channel ROI verdict (skip Facebook/new X; keep `@merolhack` + LinkedIn + DEV.to + daily.dev) in `wiki/content-syndication-and-distribution.md`.
- [2026-12-02] feat+audit | Implemented P0/P1/P2 orchestration efficiency (`tools/llm-context.md`, `tools/delegate_file.py`, `tools/log_delegation.py`, `wiki/SCHEMA.md`, compacted `wiki/log.md`) and audited AdSense pre-review signals (GSC: 49 indexed, 7 clicks/833 imp, `/sitemap.xml` `Couldn't fetch`; GA4: 23 organic, 0 dev.to/daily.dev/linkedin referrals -> Verdict: WAIT).

## [2026-11-28] fix+test | GitGuardian Health-Check Cross-Repo Isolation, Zero-Secrets Redaction & Native Node 24 Actions

- **Impacted Files**: `scripts/manage_gitguardian.py`, `scripts/test-gitguardian-probe.py`, `.github/workflows/health-check.yml`, `.github/workflows/pages-deploy.yml`, `Dockerfile`, `wiki/tools-and-operations.md`, `wiki/index.md`, `wiki/log.md`
- **Summary**: Isolated GitGuardian `--strict` probe to `mach-playbook` (`#41427444` belonged to `merolhack/xeon-nexus-sentinel`), added fail-closed origin check + `redact_incident_secrets` + 8 unit tests, upgraded workflows to `actions/checkout@v6` and `actions/setup-python@v6` (Node 24), and verified runs `46159749042` & `46159748994` green.

---

## [2026-11-22] feat+fix+test | AI-Era Security Remediation, Phases 1–4, 6 Interactive Tools & Local Docker Verification

- **Impacted Files**: `wiki/ai-security-incidents-2025-2026.md`, `_posts/*.md` (150), `_config.yml`, `_includes/*`, `_layouts/*`, `_tabs/*`, `scripts/*`, `Dockerfile`
- **Summary**: Ingested 2025–2026 AI security incidents; rewrote 28 Spanish boilerplate posts, 2 fallback posts, and 1 `-edicion-`; restored diacritics in 12 posts; fixed `## Conclusion` placement in 29 EN posts; added 22 `seo_title`s and 150 `description:`s; disabled broken Giscus; added 3 new `/tools/` + `/playbooks/`; verified 8 suites + `HTML-Proofer` (191 files, 1,891 links, 0 errors).

---

## [2026-11-22] audit+ingest | Postmortem 5 (AdSense Low Value Content) & Multi-Platform Telemetry Export

- **Impacted Files**: `wiki/adsense-policy-and-compliance.md`, `wiki/tools-and-operations.md`, `wiki/sources/audit-2026-11-22/*`
- **Summary**: Confirmed Attempt #4 cleared `Replicated content` leaving `Low value content` only (cooldown Nov 28, 2026); uncovered 6-gram Spanish boilerplate, missing `description:`s, and broken Giscus via forensic exports.

---

## [2026-11-18] fix+feat | Telemetry Audit, Sitemap Noindex Cleanup, Taxonomy Normalization, Node 24 CI, GA4/GPC, IndexNow & GEO

- **Impacted Files**: `_config.yml`, `_plugins/posts-lastmod-hook.rb`, `_includes/*`, `_tabs/*`, `scripts/normalize-taxonomy.py`, `scripts/submit-indexnow.py`, `scripts/generate-llms-txt.py`, `llms.txt`, `llms-full.txt`, `.github/workflows/*.yml`
- **Summary**: Eliminated 366 `noindex` URL leaks from `sitemap.xml` (522 -> 156 URLs); normalized 70 categories / 291 tags to 7 pillars + 21 tags; enforced `<=70` char titles; enabled Node 24 CI, GA4 key events + GPC, IndexNow, `llms.txt`, and Tool #3.

---

## [2026-11-07] feat | Operational Zero-Hang Protocol for Unattended Runs

- **Impacted Files**: `wiki/preventing-unattended-hangs-and-process-timeouts.md`, `.agents/AGENTS.md`, `.github/workflows/*.yml`, `scripts/*.py`, `scripts/generate-images.js`
- **Summary**: Enforced 5 Zero-Hang rules (zero `sudo`, GNU `timeout` / `timeout-minutes: 15`, decoupled `stdin`, explicit HTTP socket timeouts, `.progress.json` checkpoints).

---

## [2026-09-02 — 2026-10-09] Historical Batch Summary (Compacted)

- [2026-10-09] feat | Added Bing Webmaster Tools instant indexation (`SubmitUrlBatch`) and multi-platform syndication (`scripts/publish_to_devto.py`, 117 posts synced, Buffer RSS -> LinkedIn/X).
- [2026-10-08] audit+feat | Postmortem 3 (cooldown Oct 14): built `/tools/` (`MACH Maturity Evaluator`, `TCO Simulator`), reinforced E-E-A-T in `_tabs/about.md`, and upgraded `test-adsense-compliance.py`.
- [2026-10-03] feat+test | Upgraded `/contact/` to Formspree async AJAX + `_gotcha` honeypot; built 3-tier test pyramid (`test-ui-components.py`, `test-bdd-specs.py`, `test-e2e-browser.py` via CDP); ingested Karpathy LLM Wiki (`SCHEMA.md`, `index.md`, `log.md`).
- [2026-10-02] feat+fix | Added hybrid in-article + floating TOC, 2-column category masonry, 30+ term `/glossary/`, dark-mode Mermaid CSS, and fixed 41.6% post hero image width bug.
- [2026-09-28] perf | Achieved Mobile Lighthouse 91/100 Performance, 100 Accessibility/SEO/BP, and 0.000 CLS by loading core CSS synchronously and Mermaid on-demand.
- [2026-09-23] feat | Built autonomous daily publisher (`scripts/publish_daily_jekyll_post.py`) with 100+ topic matrix, Jaccard dedup, and Pillow WebP companion generation.
- [2026-09-17] audit | Postmortem 2: replaced lazy AdSense loader with direct `<script async>`, fixed CI `Pillow` + `workflow_run` trigger, and passed `test-adsense-compliance.py`.
- [2026-09-02] audit | Initial Google AdSense compliance analysis (`wiki/sources/*.eml` baseline).
