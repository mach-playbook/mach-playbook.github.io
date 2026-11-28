# MACH Playbook Wiki Chronological Audit Log

> Append-only changelog and knowledge ingestion ledger following the [Karpathy LLM Wiki Architecture](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).  
> Parseable via standard Unix commands: `grep "^## \[" wiki/log.md`

---

## [2026-11-28] fix+test | GitGuardian Health-Check Cross-Repo Isolation, Zero-Secrets Redaction & Native Node 24 Actions

- **Impacted Files**: `scripts/manage_gitguardian.py`, `scripts/test-gitguardian-probe.py`, `.github/workflows/health-check.yml`, `.github/workflows/pages-deploy.yml`, `Dockerfile`, `wiki/tools-and-operations.md`, `wiki/index.md`, `wiki/log.md`
- **Summary**:
  - **Context & Root Cause (Run `46155894713`)**: Scheduled workflow `Periodic Health & Uptime Audit` failed with exit code 1 because `scripts/manage_gitguardian.py --report --strict` queried `/v1/incidents/secrets?status=TRIGGERED` at the workspace level (`822504`) without filtering by repository. Incident `#41427444` (`Generic High Entropy Secret` in `.env.example` of unrelated sibling repository `merolhack/xeon-nexus-sentinel`, later marked `IGNORED` / `false_positive`) caused `mach-playbook` CI to fail while a hardcoded summary line simultaneously claimed `0 incidentes detectados` in `mach-playbook`. Additionally, `health-check.yml` emitted Node.js 20 deprecation warnings on `actions/checkout@v4` and `actions/setup-python@v5`.
  - **Technical Decisions & Fixes**:
    1. Implemented `extract_incident_repos`, `matches_target_repo`, and `classify_incidents_by_repo` in `scripts/manage_gitguardian.py` to resolve `occurrences[].source.full_name` (fetching `/v1/incidents/secrets/{id}` when list occurrences are empty) and isolate `mach-playbook` incidents from external workspace repositories, enforcing a **fail-closed** policy if source metadata is unavailable.
    2. Fixed the hardcoded repository counter in `--report`, added `--repo` and `--workspace-strict` CLI flags, enforced `DEFAULT_HTTP_TIMEOUT = 10` (Anti-Hang <=10s), and added `redact_incident_secrets` to strip `matches` and `secret_hash` from `--get` output (Zero-Secrets).
    3. Upgraded `.github/workflows/health-check.yml` and `pages-deploy.yml` to `actions/checkout@v6` and `actions/setup-python@v6` (native `node24` runtime), tightened `curl --max-time 10`, and added `/playbooks/` and `/sitemap-posts.xml` to live endpoint smoke checks.
    4. Added 8 unit tests in `scripts/test-gitguardian-probe.py` (wired into `health-check.yml`, `pages-deploy.yml`, and `Dockerfile` Stage 2) and removed residual NTFS `*:Zone.Identifier` artifacts.

---

## [2026-11-22] feat+fix+test | AI-Era Security Remediation, Phases 1–4, 6 Interactive Tools, Learning Playbooks & Full Local Docker Verification

- **Impacted Files**: `wiki/ai-security-incidents-2025-2026.md`, `wiki/sources/audit-2026-11-22/ai-security-research-2026.md`, `_posts/*.md` (150 remediated/described), `_config.yml`, `_includes/head.html`, `_includes/analytics/google.html`, `_includes/structured-data.html`, `_includes/inline-tool-cta.html`, `_includes/post-learning-path.html`, `_layouts/home.html`, `_layouts/post.html`, `assets/js/lang-filter.js`, `_tabs/tools.md`, `_tabs/playbooks.md`, `_tabs/contact.md`, `_tabs/terms.md`, `_tabs/privacy.md`, `_tabs/about.md`, `_tabs/glossary.md`, `_data/locales/*.yml`, `sitemap-posts.xml`, `llms.txt`, `llms-full.txt`, `scripts/check-duplicates.py`, `scripts/test-adsense-compliance.py`, `scripts/test-site-integrity.py`, `scripts/fetch-telemetry-and-logs.py`, `scripts/generate-llms-txt.py`, `scripts/publish_to_devto.py`, `Dockerfile`, `wiki/*.md`
- **Summary**:
  - Researched 2025–2026 AI security incidents (`EchoLeak CVE-2025-32711`, `ForcedLeak CVSS 9.4`, `MCPoison`/`CurXecute CVE-2025-54135`/`54136`, `CursorJack`, Copilot `CVE-2025-53773`, Slopsquatting/LiteLLM, DeepSeek ClickHouse exposure, LangChain/Ollama CVEs, Voice Deepfake vishing, SPIFFE/SPIRE NHIs, OWASP LLM 2025) and ingested modularly into `wiki/ai-security-incidents-2025-2026.md`.
  - Executed Phases 1–4 using local Ollama `qwen3:8b-8k`: rewrote 28 Spanish boilerplate posts, 2 fallback-engine posts (`gRPC`, `SPIFFE/SPIRE`), `2026-08-18-...-edicion-20260818.md`, and enriched the unindexed English OpenAPI post with AI-Era Security controls; restored diacritics + added AI security/code/Mermaid to 12 unaccented posts; moved `## Conclusion` to EOF across 29 English April posts; promoted H3->H2 in 2 posts; applied 22 `seo_title` fixes; generated `description:` across 147 posts (150/150 complete).
  - Disabled broken Giscus in `_config.yml`; added GA4 hostname guard and immediate async load; enforced single `<h1>` + `<h2>` cards on Home; compacted post top bar; added `sitemap-posts.xml`, JSON-LD (`structured-data.html`), 3 new tools on `/tools/` (total 6), interactive `/playbooks/` track hub, contextual post CTA/next-step includes, and DEV.to UTM CTAs.
  - Hardened `check-duplicates.py`, `test-adsense-compliance.py` (18/18), `test-site-integrity.py` (47/47), `fetch-telemetry-and-logs.py` v2, and `Dockerfile`; verified full Docker Stage 2 (`mach-playbook:test` + `HTML-Proofer` 191 files / 1,891 links / 0 errors) and `docker compose` Nginx replica at `http://localhost:8080`.

---

## [2026-11-22] audit+ingest | Postmortem 5 (AdSense Low Value Content), Multi-Platform Telemetry Export & Remediation/Feature Roadmap

- **Impacted Files**: `wiki/adsense-policy-and-compliance.md`, `wiki/tools-and-operations.md`, `wiki/index.md`, `wiki/log.md`, `wiki/sources/audit-2026-11-22/*`
- **Summary**:
  - Verified repo parity (`main == origin/main == production` at `55e1a25`) and archived GitHub Pages/Actions logs (`44330750801`, `44910766443`), live Fastly probes, and exports from AdSense, GSC, GA4, and Bing Webmaster Tools into `wiki/sources/audit-2026-11-22/`.
  - Confirmed AdSense Attempt #4 (Nov 10) successfully eliminated **"Replicated content"**, leaving **"Low value content"** only with a review cooldown until **Nov 28, 2026**.
  - Uncovered deeper content/test blind spots via 6-gram & structural forensics: 28 Spanish posts (Jul 22–Aug 11) share an 800-word Express boilerplate suffix after `## Conclusión`, 57 posts have content after `## Conclusion`, 13 Spanish posts lack diacritics/code/Mermaid, 2 fallback-engine posts + 1 `-edicion-20260818` post survive, 22 `seo_title`s are truncated mid-phrase, 147 posts lack `description:`, and Giscus renders empty `repo_id` / `category_id` on all 150 posts.
  - Drafted clean replacement `seo_title` candidates using `ollama-local`, updated `codebase-memory` ADR and index, and produced a 4-phase remediation and feature roadmap.

---

## [2026-11-18] fix+feat | Multi-Platform Telemetry Audit, Sitemap Noindex Cleanup, Taxonomy Normalization, Node 24 CI, GA4 Key Events, IndexNow, GEO llms.txt & OpenAPI Tool #3

- **Impacted Files**: `_config.yml`, `_plugins/posts-lastmod-hook.rb`, `_includes/head.html`, `_includes/analytics/google.html`, `_tabs/archives.md`, `_tabs/categories.md`, `_tabs/tags.md`, `_tabs/resources.md`, `_tabs/glossary.md`, `_tabs/contact.md`, `_tabs/privacy.md`, `_tabs/tools.md`, `_posts/*.md`, `4f8b9e2d1a7c6b3e5f0d8a9c2e4b7d1f.txt`, `llms.txt`, `llms-full.txt`, `scripts/normalize-taxonomy.py`, `scripts/submit-indexnow.py`, `scripts/generate-llms-txt.py`, `scripts/fetch-telemetry-and-logs.py`, `scripts/publish_daily_jekyll_post.py`, `scripts/test-adsense-compliance.py`, `scripts/test-site-integrity.py`, `.github/workflows/*.yml`, `wiki/tools-and-operations.md`, `AGENTS.md`
- **Summary**:
  - Audited production telemetry across GA4 (81 users/7d, 0 Key Events, 1 view on 404), GSC (41 indexed, 366 `noindex` URLs leaked inside `sitemap.xml`, 1 `Crawled - currently not indexed`), Google AdSense (`Getting ready` since Nov 10, 0 Policy Center issues, US 2027 privacy notice), Bing Webmaster Tools (1K Copilot citations, 7 High Severity errors: missing IndexNow + 6 titles >70 chars), and GitHub Actions server logs (Node.js 20 deprecation warnings).
  - Eliminated 366 `noindex` URL leaks from `sitemap.xml` via `_config.yml` defaults, tab frontmatter `sitemap: false`, and `_plugins/posts-lastmod-hook.rb` `:pre_render` hook (reducing `sitemap.xml` from 522 to 156 clean indexable URLs).
  - Created `scripts/normalize-taxonomy.py` consolidating 70 categories / 291 tags back to the 7 canonical MACH pillars and 21 technical tags, and adding `seo_title` (<= 66 chars) across 143 posts with `<title>` length enforcement (<= 70 chars) in `_includes/head.html`.
  - Upgraded CTR metadata and internal cross-linking across Backstage IDP, Token Bucket, and API Versioning posts (also removing raw math symbols from the Token Bucket guide).
  - Updated all 4 GitHub Actions workflows to `FORCE_JAVASCRIPT_ACTIONS_TO_NODE24: true` and `ubuntu-24.04`.
  - Added GA4 `generate_lead` (`_tabs/contact.md`), `tool_interaction` (`_tabs/tools.md`), `page_not_found` (`_includes/analytics/google.html`), and automatic `navigator.globalPrivacyControl` (GPC / UOOM) consent defaults + US 2027 privacy policy disclosures (`_tabs/privacy.md`).
  - Added native IndexNow key (`4f8b9e2d1a7c6b3e5f0d8a9c2e4b7d1f.txt`), `scripts/submit-indexnow.py`, GEO files (`llms.txt` and `llms-full.txt` via `scripts/generate-llms-txt.py`), Interactive Tool #3 (`#openapi-rate-limit-app` OpenAPI 3.1 + Token Bucket generator in `_tabs/tools.md`), and `scripts/fetch-telemetry-and-logs.py`.
  - Verified full Docker test suite (`mach-playbook:test`): 8 topic tests, 14 AdSense checks, 36 site integrity checks, 11 UI checks, 19 BDD specs, and `HTML-Proofer` (190 files, 1,899 internal links) passing with 0 errors.

---

## [2026-11-07] feat | Operational Zero-Hang Protocol Implementation for Unattended & Autonomous Runs

- **Impacted Files**: `wiki/preventing-unattended-hangs-and-process-timeouts.md`, `wiki/index.md`, `.agents/AGENTS.md`, `.github/workflows/daily-blog-post.yml`, `.github/workflows/pages-deploy.yml`, `.github/workflows/auto-generate-images.yml`, `scripts/publish_to_devto.py`, `scripts/generate-images.js`, `scripts/test-e2e-browser.py`, `scripts/analyze-performance.py`, `scripts/find-live-occurrences.py`, `scripts/inspect-all-imgs.py`, `scripts/inspect-live.py`, `scripts/list-urls.py`, `wiki/log.md`
- **Summary**:
  - Analyzed and adapted the operational Zero-Hang Protocol from `dqro.mx` (`preventing-unattended-hangs-and-process-timeouts.md`) into `mach-playbook`.
  - Created canonical documentation in `wiki/preventing-unattended-hangs-and-process-timeouts.md` establishing the 5 Immutable Principles:
    1. Zero `sudo` (prohibition in shell/CI; use `docker exec -u 0`).
    2. Mandatory timeouts via GNU `timeout` in shell and `timeout-minutes` in GitHub Actions.
    3. Decoupling of stdin (`< /dev/null`) and non-interactive flags (`GIT_TERMINAL_PROMPT=0`, etc.).
    4. Mandatory socket timeouts across all HTTP/network libraries (`requests`, `urllib.request`, `fetch`).
    5. Persistent heartbeat watchdogs and disk checkpoints (`.progress.json`) for batch workflows.
  - Hardened GitHub Actions workflows by adding `timeout-minutes: 15` and `GIT_TERMINAL_PROMPT: '0'` to prevent indefinite runner hangs.
  - Added missing socket timeouts to `scripts/publish_to_devto.py`, `scripts/generate-images.js` (Unsplash fallback), `scripts/test-e2e-browser.py` (CDP JSON endpoints), and inspection scripts.
  - Updated `.agents/AGENTS.md` and `wiki/index.md` so all autonomous AI agent sessions strictly adhere to the Zero-Hang Protocol during unattended runs.

---

## [2026-10-09] feat | Autonomous Daily Post Instant Indexation via Bing Webmaster Tools & Microsoft Copilot API

- **Impacted Files**: `scripts/publish_daily_jekyll_post.py`, `.github/workflows/daily-blog-post.yml`, `wiki/publishing-pipeline-and-deduplication.md`, `wiki/content-syndication-and-distribution.md`, `wiki/index.md`, `wiki/log.md`
- **Summary**:
  - Analyzed and adapted the Bing Webmaster Tools instant indexation architecture from the Freelance México project (`freelancemexico/wiki/blog-automation.md`).
  - Extended `scripts/publish_daily_jekyll_post.py` with `submit_post_to_bing(post_url, site_url, api_key)` calling the `SubmitUrlBatch` endpoint (`POST https://ssl.bing.com/webmaster/api.svc/json/SubmitUrlBatch?apikey={api_key}`).
  - Configured canonical post URL resolution (`https://mach-playbook.github.io/posts/{clean_slug}/`) matching Jekyll Chirpy `:title` permalinks.
  - Built resilient fault tolerance: non-blocking execution, HTTP timeout handling (20s), graceful handling of missing keys, and `--dry-run` safety.
  - Added CLI testing capabilities: `--bing-api-key` override and `--submit-url` for on-demand standalone URL submission.
  - Injected GitHub repository secret `BING_WEBMASTER_API_KEY` into the CI/CD pipeline in `.github/workflows/daily-blog-post.yml` under the `Run Autonomous Daily Post Agent` step.
  - Modularly updated and cross-linked LLM Wiki pages following Karpathy architecture standards (`publishing-pipeline-and-deduplication.md`, `content-syndication-and-distribution.md`, `index.md`, `log.md`).

---

## [2026-10-09] feat | Multi-Platform Content Syndication & Social Amplification (DEV.to, Medium, LinkedIn, X & Buffer)

- **Impacted Files**: `scripts/publish_to_devto.py`, `.devto_synced.json`, `.github/workflows/daily-blog-post.yml`, `wiki/content-syndication-and-distribution.md`, `wiki/publishing-pipeline-and-deduplication.md`, `wiki/index.md`, `wiki/log.md`
- **Summary**:
  - Implemented automated syndication engine (`scripts/publish_to_devto.py`) interfacing with DEV.to REST API:
    - 100% SEO Canonical Protection (`canonical_url` targeting `https://mach-playbook.github.io/posts/{slug}/`).
    - DEV.to frontmatter tag sanitization (maximum 4 alphanumeric tags).
    - Rate limit resilience handling HTTP 429 backoff (sleep 32s) and 3.0s interval throttling.
  - Executed 100% complete historical backfill: all 117 articles in `_posts/` published and recorded in `.devto_synced.json`.
  - Integrated automated syndication into GitHub Actions daily publisher (`.github/workflows/daily-blog-post.yml`) conditioned on repository secret `DEVTO_API_KEY`.
  - Evaluated community Squad on daily.dev (`https://daily.dev/squads/machplaybook`), resolving RSS reputation gate by enabling direct Squad content distribution.
  - Investigated Hashnode API and bulk import: discovered GraphQL deprecation and Pro paywall restriction; made architectural decision to avoid paid tiers ($0 budget rule).
  - Executed Medium web import (`medium.com/p/import`), verified canonical attribution, assigned 5 architectural tags, and published live post.
  - Executed and validated cross-platform social amplification on LinkedIn (offsite share intent with card metadata) and X (Twitter intent with character budget optimization) on `@merolhack`.
  - Documented Buffer middleware architecture (`publish.buffer.com`) connecting blog RSS feed (`feed.xml`) to LinkedIn and X channels with anti-spam rate governance.
  - Authored comprehensive modular wiki topic `wiki/content-syndication-and-distribution.md` and updated `wiki/index.md`.


---

## [2026-10-08] audit+feat | AdSense Policy Remediation: Rate-Limit Postmortem, E-E-A-T Transparency & Interactive Architecture Tools Hub


- **Impacted Files**: `_tabs/tools.md`, `_tabs/about.md`, `_tabs/glossary.md`, `_tabs/contact.md`, `_tabs/privacy.md`, `_tabs/terms.md`, `_data/locales/es.yml`, `_data/locales/en.yml`, `_data/locales/es-ES.yml`, `scripts/test-adsense-compliance.py`, `wiki/adsense-policy-and-compliance.md`
- **Summary**:
  - Investigated official Google AdSense review attempt status for `mach-playbook.github.io` (`ca-pub-2700240339792942`): identified attempt limit rate-lock with cooldown until **October 14, 2026**.
  - Conducted root cause postmortem on recurring "Low value content" violation: lack of organic traffic signals, static-only nature vs need for interactive tools/services, scaled publishing patterns, and `.github.io` subdomain scrutiny.
  - Built and deployed interactive engineering tools hub (`_tabs/tools.md`):
    1. **MACH Architecture Maturity Evaluator**: Quantitative 7-dimension audit (0-100 Pts), animated progress metrics, per-pillar scoring (M, A, C, H), customized technical roadmaps, and 1-click clipboard export.
    2. **TCO, Latency & Scale Simulator**: Real-time slider calculations for RPS, domain counts, and release velocity comparing Monolith vs Enterprise MACH vs Serverless Headless.
  - Reinforced E-E-A-T in `_tabs/about.md`: explicit testing lab methodology, peer review declarations, and empirical benchmark validation.
  - Upgraded AdSense test suite (`scripts/test-adsense-compliance.py`) with Test 11 for interactive utility assertions (100% PASS).
  - Validated full Docker build and HTML-Proofer across 365 files and 1,542 internal links with 0 errors.

---

## [2026-09-02] audit | Initial Google AdSense Compliance Analysis

- **Impacted Files**: `wiki/sources/You need to fix some issues before your site is ready for AdSense.eml`
- **Summary**:
  - Received official AdSense notification regarding "Low-value content" / site readiness requirements.
  - Preserved raw `.eml` email file in `wiki/sources/` as immutable diagnostic baseline.
  - Initiated audit of thin content, missing taxonomy, and template script delivery.

---

## [2026-09-17] audit | Google AdSense Review Submission & Head Script Async Integration

- **Impacted Files**: `_includes/head.html`, `ads.txt`, `wiki/adsense-policy-and-compliance.md`
- **Summary**:
  - Verified site ownership and requested official review on Publisher ID `ca-pub-2700240339792942`.
  - Discovered root cause of initial rejection: AdSense crawler failed to detect the script tag because it was injected via deferred/lazy wrappers.
  - Implemented direct, asynchronous `<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2700240339792942" crossorigin="anonymous"></script>` directly inside `<head>`.
  - Authored automated compliance validation test suite (`scripts/test-adsense-compliance.py`).

---

## [2026-09-23] feat | Autonomous Daily Content Publishing Pipeline Engine

- **Impacted Files**: `scripts/publish_daily_jekyll_post.py`, `wiki/publishing-pipeline-and-deduplication.md`, `wiki/content-and-editorial-standards.md`
- **Summary**:
  - Engineered autonomous daily content publisher driven by Google Gemini API.
  - Implemented 5-pillar MACH matrix (100+ topics) with dynamic fallback algorithmic generator.
  - Integrated Jaccard similarity deduplication engine preventing overlapping content.
  - Integrated Pillow automated companion WebP banner generator for responsive Chirpy themes.

---

## [2026-09-28] perf | Core Web Vitals Optimization & Mobile Zero-CLS Lockdown

- **Impacted Files**: `_includes/head.html`, `_config.yml`, `wiki/architecture.md`
- **Summary**:
  - Achieved Mobile Lighthouse score of 91/100 Performance, 100/100 Accessibility, 100/100 Best Practices, and 100/100 SEO.
  - Eliminated layout reflows, dropping Cumulative Layout Shift (CLS) from 0.275 to 0.000.
  - Inlined critical layout locks in `<head>` for sidebar, dropdowns, and search modals.
  - Converted Mermaid.js to on-demand loading driven by post frontmatter `mermaid: true`.

---

## [2026-10-02] feat | UX: Hybrid In-Article TOC, 2-Column Category Masonry, and Expanded Glossary

- **Impacted Files**: `_includes/head.html`, `_includes/post-bottom-widgets.html`, `_layouts/categories.html`, `_layouts/default.html`, `_layouts/post.html`, `_tabs/glossary.md`
- **Summary**:
  - Implemented dual Hybrid Table of Contents (TOC): in-article navigation widget synchronized with desktop floating sidebar TOC (`#toc-wrapper`), with smooth scroll offset `scroll-margin-top: 5rem`.
  - Engineered 2-column masonry layout for Categories (`/categories/`) using CSS columns (`column-count: 2`, `break-inside: avoid`), eliminating dead white space while cleanly collapsing to 1 column on mobile.
  - Expanded technical glossary (`/glossary/`) with 30+ bilingual MACH, composable commerce, and microservices definitions with letter navigation jump links.
  - Applied dark-mode CSS overrides for Mermaid diagrams, forcing transparent background and `#f8fafc` text contrast.

---

## [2026-10-02] fix | UI: Post Hero Image 100% Width Expansion & 41.6% Constraint Postmortem

- **Impacted Files**: `_includes/head.html`, `_layouts/post.html`
- **Summary**:
  - Identified layout issue where post hero images rendered at less than 50% width inside their container.
  - Root cause postmortem: Bootstrap's `.col-md-5` (41.66666667%) rule on home post cards was mistakenly applied as a global rule `@media (min-width: 768px) { #post-list .preview-img, .post-preview .preview-img, .card-wrapper .preview-img { width: 41.66666667% !important; } }`. On home cards, this caused double-shrinking (41.6% of 41.6% = 17%), while on post pages it constrained `.preview-img` to 41.6%.
  - Removed rogue 41.6% rule from `_includes/head.html`.
  - Added `.post-hero-image-wrapper` with `width: 100% !important; max-width: 100% !important;` and fixed `aspect-ratio: 1200 / 630` for Zero-CLS stability.
  - Configured `.preview-img { width: 100% !important; height: 100% !important; object-fit: cover; }` so images properly occupy 100% of their intended card or hero container.

---

## [2026-10-03] test | CI: Automated Testing Architecture (Unit, BDD, Headless E2E Browser Testing)

- **Impacted Files**: `scripts/test-ui-components.py`, `scripts/test-bdd-specs.py`, `scripts/test-e2e-browser.py`, `tools/test.sh`, `Dockerfile`, `.github/workflows/pages-deploy.yml`
- **Summary**:
  - Built comprehensive 3-tier automated testing framework to prevent regressions and eliminate manual verification:
    1. **Tier 1 (Unit & Component)**: `test-ui-components.py` parses Jekyll layouts, includes, and CSS to assert DOM structure, aspect ratios, and absence of deprecated constraints.
    2. **Tier 2 (BDD Specifications)**: `test-bdd-specs.py` executes 19 Given-When-Then behavioral specifications across Home, Post Hero, Categories, Glossary, Contact, and Mobile viewports.
    3. **Tier 3 (Headless E2E Browser Testing)**: `test-e2e-browser.py` drives Headless Chrome via raw Chrome DevTools Protocol (CDP) WebSocket, evaluating real rendered DOM geometry (`getBoundingClientRect()`) across 1707x932, 1440x900, and 390x844 viewports.
  - Integrated all test suites into Docker multi-stage build (`mach-playbook:test`), `tools/test.sh`, and GitHub Actions deployment workflow.

---

## [2026-10-03] feat | Contact: Formspree Serverless Architecture & Async UI Feedback Loop

- **Impacted Files**: `_tabs/contact.md`
- **Summary**:
  - Upgraded contact system to Jamstack serverless architecture using Formspree endpoint `https://formspree.io/f/xoevgrqq`.
  - Added hidden anti-spam honeypot field `<input type="text" name="_gotcha" style="display:none !important">` to trap automated bots silently without CAPTCHA friction.
  - Implemented modern asynchronous client-side `fetch()` with `Accept: application/json` header.
  - Displays inline Bootstrap success and error feedback banners (`#form-success`, `#form-error`) with smooth auto-reset, keeping the user on `/contact/` without disrupting navigation.
  - Preserved standard HTML POST action and graceful degradation fallback for clients with JavaScript disabled.

---

## [2026-10-03] ingest | Knowledge Base Ingestion per Karpathy LLM Wiki Architecture

- **Impacted Files**: `wiki/SCHEMA.md`, `wiki/log.md`, `wiki/index.md`, `wiki/ui-ux-design-system-and-testing.md`, `wiki/contact-and-formspree-architecture.md`, `wiki/architecture.md`, `wiki/tools-and-operations.md`, `wiki/sources/karpathy-llm-wiki-gist.md`
- **Summary**:
  - Fully ingested all architectural decisions, layout postmortems, test suite frameworks, and serverless patterns from the interactive session into the persistent wiki.
  - Established formal `wiki/SCHEMA.md` and chronological `wiki/log.md`.
  - Cross-linked new domain modules in `wiki/index.md` and updated operational procedures.
