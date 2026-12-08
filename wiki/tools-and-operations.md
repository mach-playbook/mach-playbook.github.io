# Operational Tools, Testing & Codebase Memory

## 1. Codebase Memory Knowledge Graph (`codebase-memory-mcp`)

This project uses `codebase-memory-mcp` to maintain a persistent semantic graph of the repository.

### Mandatory Directive
AI agents MUST prefer graph queries over brute-force grep/find:
- `search_graph`: Query functions, classes, templates, and patterns.
- `trace_path`: Trace dependencies between layouts, includes, and scripts.
- `get_code_snippet`: Read exact symbols directly.
- `index_status`: Verify graph index state for project `home-merolhack-fl-mach-playbook`.
- `detect_changes` / `index_repository`: Re-index modified files after major commits.

---

## 2. Validation & Compliance Test Suites

Execute these commands inside WSL Ubuntu-20.04 before pushing changes to GitHub:

### A. AdSense Policy Compliance Suite
```bash
python3 scripts/test-adsense-compliance.py
```
Validates 13 critical policy assertions: `ads.txt`, `<head>` script direct loading, word counts, legal tabs, taxonomy, and near-duplicate topic detection.

### B. Duplicate Content Checker
```bash
python3 scripts/check-duplicates.py
```
Scans all post titles and body content for duplicate strings or high similarity scores.

### C. WebP Companion Image Generator
```bash
python3 scripts/generate-webp-images.py
```
Converts all PNGs in `assets/img/posts/` into optimized WebP assets for responsive Chirpy image rendering.

### D. Site Integrity Checker
```bash
python3 scripts/test-site-integrity.py
```
Validates Markdown parsing, Kramdown block tags, script defer attributes, and dark-mode Mermaid styling.

### E. Topic Generator & Matrix Unit Test Suite
```bash
python3 scripts/test-topic-generator.py
```
Validates the autonomous publisher (`scripts/publish_daily_jekyll_post.py`): confirms all 8 enterprise pillars, minimum 200 predefined topics (>=25 per pillar), 0 duplicate slugs/titles, strict title formula banning, similarity threshold compliance, and tridimensional algorithmic fallback generation.

---

### F. UI Components & Template Integrity Suite
```bash
python3 scripts/test-ui-components.py
```
Validates DOM invariants, container styling, eradication of rogue 41.6% image width constraints, Zero-CLS aspect ratios (1200/630 and 16/9), and Formspree honeypot contracts.

### G. BDD Behavioral Specifications (Given-When-Then)
```bash
python3 scripts/test-bdd-specs.py
```
Executes 19 behavioral specifications across Home post feeds, post hero image layout, categories masonry, glossary anchors, and mobile drawer behavior.

### H. E2E Headless Chrome Browser Suite (CDP Automation)
```bash
python3 scripts/test-e2e-browser.py
```
Drives Headless Chrome via WebSocket connection to Chrome DevTools Protocol (CDP), validating computed geometry (`getBoundingClientRect()`), layout stability, and responsive rendering across 1707x932, 1440x900, and 390x844 viewports.

### I. GitGuardian Security Posture & Health Probe
```bash
python3 scripts/test-gitguardian-probe.py
python3 scripts/manage_gitguardian.py --report --strict
```
Queries the GitGuardian v1 REST API (`timeout=10s`) using `GITGUARDIAN_API_KEY` (configured in `.env` and GitHub Actions Secrets) and isolates incidents by repository (`classify_incidents_by_repo` matching `mach-playbook`, with fail-closed fallback if source metadata is absent and Zero-Secrets redaction on `--get`). Integrated into `.github/workflows/health-check.yml` ("Periodic Health & Uptime Audit") so incidents in sibling workspace repositories (e.g., `merolhack/xeon-nexus-sentinel`) emit an informational notice without falsely breaking `mach-playbook` CI, while any incident affecting `mach-playbook` fails `--strict` immediately.

### J. Taxonomy Normalizer, GEO Index, IndexNow & Telemetry Auditor
```bash
# Normalize taxonomy to 7 pillars + 21 tags and enforce seo_title <= 66 chars
python3 scripts/normalize-taxonomy.py

# Regenerate /llms.txt and /llms-full.txt for AI search engines (GEO)
python3 scripts/generate-llms-txt.py

# Submit canonical indexable URLs + llms.txt to IndexNow (Bing & Copilot)
python3 scripts/submit-indexnow.py

# Unified audit of sitemap noindex leaks, title lengths, and GH Actions logs
python3 scripts/fetch-telemetry-and-logs.py --sitemap-source live
```

### K. Orchestration Efficiency, Operational Scripts & Deterministic Monitoring (P0/P1/P2)
- **Disk-Writing Delegation (`tools/delegate_file.py` + `tools/llm-context.md`)**: Invokes external models with automatic fallback (`architecture`, `boilerplate`, `offline`) and validates `.py` (`py_compile`) / `.js` (`node --check` CommonJS), returning only `OK <lines> <bytes>`.
- **Deterministic Monitoring Rule (P1.2)**: All recurring audits MUST run via CLI scripts (`fetch-telemetry-and-logs.py`, `audit-gsc-indexation.py`, `manage_gitguardian.py`, `test-e2e-browser.py`). Before launching `browser` or `chrome-devtools`, state in 1 line why the deterministic script cannot cover it (e.g. OAuth-authenticated GSC/GA4/AdSense consoles).
- **Delegation Telemetry (`tools/log_delegation.py`)**: Tracks model, size threshold (`>=150` lines), and coordinator correction rate (`< 20%` target).
- **MCP Budget Ledger (`scripts/mcp_budget_ledger.py` / `npm run ops:ledger`)**: Aggregates `.metrics/ai_telemetry.jsonl` and global `agent-telemetry.jsonl` into a Markdown table (`Fallo %`, `P95`, quota alerts `≤ 20%`, `ALERTA ESTABILIDAD`, `ALERTA ROUTING`).
- **NTFS Zone Cleaner (`scripts/clean_ntfs_zones.py` / `npm run ops:clean-ntfs`)**: Pure Python 3.8+ cleaner for `*:Zone.Identifier` artifacts without inline `find` (supports `--dry-run`).

---

## 3. Local Docker Testing (HTML-Proofer)

To replicate GitHub Pages build and test conditions locally:
```bash
# Build and run HTML-Proofer in container
docker build --target test -t mach-playbook:test .

# Run local production preview on http://localhost:8080
docker compose up -d
```

---

## 4. Google Search Console Sitemap Submissions Log

Tracking of all formal `sitemap.xml` submissions to Google Search Console (`https://search.google.com/search-console/sitemaps?resource_id=https%3A%2F%2Fmach-playbook.github.io%2F`):

| # | Date & Time | Trigger / Reason | URLs in Sitemap | GSC Behavior / Status |
|---|---|---|---|---|
| **1** | **2026-08-13** | Initial site launch and search engine registration | 240 URLs | Typo `/sitemap.xm` corrected to `/sitemap.xml`. Initial `Couldn't fetch` transitioned to `Success` after crawler pass. |
| **2** | **2026-08-14** | Taxonomy Consolidation: Reduced 55 categories to 7 pillars, 201 tags to 21 tags | 117 URLs | Eliminating thin taxonomy suppressed crawl budget; re-submitted clean sitemap. Status: `Success`. |
| **3** | **2026-08-15** | Multilingual Launch: Introduction of bilingual tags and `assets/js/lang-filter.js` | 287 URLs | Re-submitted to index newly created Spanish and English post variants. Status: `Success`. |
| **4** | **2026-08-21** | Performance & CWV Milestone: 0.000 CLS & Mobile Lighthouse >90 | 141 URLs | Re-submitted following layout shift elimination and CSS optimization. Status: `Success`. |
| **5** | **2026-09-02 10:50** | AdSense Remediation: Purged 11 duplicates, published 12 unique technical articles | 223 URLs | Submitted via automated browser subagent. GSC enqueued with status `Success` (discovered pages: 117 prior). |
| **6** | **2026-09-02 11:10** | SEO Pagination Cleanup: Disabled static `paginate: 10`, eliminated `/page2/`..`/page8/` | **222 Clean URLs** | Old sitemap entry deleted via GSC options menu and re-submitted fresh as `sitemap.xml`. Transient `Couldn't fetch` displayed while enqueued in Googlebot asynchronous crawler worker. |
| **7** | **2026-09-17 11:25** | AdSense & CI/CD Freeze Remediation: Re-submitted after fixing WebP assets and continuous deployment | **238 Clean URLs** | Re-submitted via browser subagent. GSC confirmed: 'Sitemap submitted successfully'. Enqueued for Googlebot processing to discover and crawl all 96 deep articles. |
| **8** | **2026-09-23 15:05** | Crawl Path Restoration & XML Deduplication: Eliminated 3 duplicate URLs, added discovery nav & noscript crawl fallback, submitted `/archives/` to GSC Priority Crawl Queue | **306 Clean URLs** | Solved root cause: repaired severed HTML crawl path (hidden JSON pagination) via `<noscript>` & `/archives/` bridge. Deduplicated `composable-commerce`, `mach-architecture`, and `API-First` slugs. Submitted `https://mach-playbook.github.io/archives/` (hosting 108 HTML post links) directly to Google's Priority Crawl Queue. |
| **9** | **2026-09-26 09:09** | Full GSC Audit: Added HTML tag verification, fixed sitemap lastmod for 200/314 URLs, linked GA4 to GSC, re-submitted fresh sitemap | **314 Clean URLs** | Deleted stale eed.xml + sitemap.xml stuck on Couldn't fetch since Sep 17. Re-submitted sitemap.xml. HTML tag verification: 3Xpaut9lHT-31Qw8eh8YS5Wia4iYxaXu7HaFtva6CeI — both HTML tag + Google Analytics methods now show green Successfully verified. GA4 property G-98D95S3VXX linked to GSC via Product Links. |

### Technical Gotcha: The Asynchronous "Couldn't fetch" State & Crawl Path Dependency
When any sitemap is submitted in GSC:
- `Type` initially appears as `Unknown`.
- `Last read` remains blank.
- `Status` displays in red as `Couldn't fetch` (*Sitemap could not be read*).
**Crucial Rule:** Never delete and re-submit `sitemap.xml` repeatedly when stuck on `Couldn't fetch`. Dominios alojados en GitHub Pages (CDN Fastly) experimentan periódicamente renegociaciones TLS y micro-latencias ante el worker asíncrono de sitemaps. Reenviar el sitemap resetea la cola de Googlebot.
**Solución Arquitectónica:** Googlebot descubre contenido principalmente a través de enlaces `<a href="...">` en el HTML estático. Si la paginación se maneja por JavaScript/JSON en el cliente, Googlebot solo indexará las páginas enlazadas estáticamente. Mantener siempre un camino de rastreo estático accesible (como `/archives/` o bloques `<noscript>`) garantiza la indexación orgánica completa de los 100+ artículos sin depender del worker de sitemaps.


---

## 5. Google Analytics 4 (GA4) Telemetry & Setup Assistant Protocol

Google Analytics 4 is integrated for production telemetry, engagement tracking, and Google Search Console audience insights:

### A. Core Telemetry Identifiers
- **Account ID**: `389930119`
- **Property ID**: `531281877`
- **Measurement ID**: `G-98D95S3VXX`
- **Web Data Stream**: `MACH Playbook` (Stream ID: `14312315619`)
- **Product Links**: Connected to Google Search Console (`https://mach-playbook.github.io/`)

### B. Setup Assistant (Task Assistant) Sequential Dependency
In Google Analytics 4, the Setup Assistant (`task-assistant`) enforces a **progressive activation model** based on incoming data events rather than manual task completion:
1. **Initial State (10 / 13 tasks remaining)**:
   - 3 tasks completed: *Enable enhanced measurement*, *Confirm privacy settings*, and product linking.
   - 9 advanced tasks (*Google Signals*, *Key Events*, *Audiences*, *Google Ads link*, *Custom Insights*, *User-ID*, *User-provided data*, *Offline event data*, *Measurement Protocol*) are restricted with the message:
     > `This panel is restricted. Start collecting data to unlock this task.`
   - The primary gateway task is **"Set up data collection"** (*Collect website and app data*).
2. **Live Event Dispatch & Realtime Validation (2026-09-28)**:
   - Live browser interactions on [mach-playbook.github.io](https://mach-playbook.github.io/) dispatched `page_view`, `user_engagement`, and `session_start` beacons.
   - GA4 Realtime Overview (`/#/p531281877/realtime/overview`) confirmed **1 active user** and validated event capture across multiple routes.
   - Data Stream status transitioned from idle to **"Receiving traffic in past 48 hours"**.
3. **Automated Unlock Lifecycle**:
   - Following initial event collection, GA4 requires a standard **24–48 hour batch processing cycle** to index the event schema and unlock the dependent configuration panels.

---

## 6. Secondary Model Delegation (`ai-router` → `delegar_ia`) & Session Governance

To minimize primary LLM token utilization, all agents MUST use **`ai-router` → `delegar_ia(prompt, task_type, sensitive)`** as the single delegation entry point (`gemma4:cloud` and `qwen3:8b-8k` are retired/obsolete):

### Active Provider Matrix
- **Sin secretos** (copy, docs, wiki, summaries, diffs, boilerplate): **`groq-cloud`** (`openai/gpt-oss-120b` / `gpt-oss-20b`), fallback **`nvidia-nim`** (`lightning`).
- **Arquitectura / priorización P0–P3 / visión**: **`nvidia-nim`** (`nvidia/nemotron-3.5-lightning-30b` / `nvidia/nemotron-3.5-super-vl-120b`).
- **Secretos** (`.env`, tokens, SSH keys, PII) **u offline (≤ 1.5 KB)**: **`ollama-local`** (`qwen3:8b-agent`, `offline_only=True`, fail-closed via `/api/chat` with `think: false`).

### Session & Shell Rules
- **Control de Historial**: 1 single phase per conversation; when switching phases, generate a handoff ≤ 2 KB and use `/compact` or open a new conversation.
- **PowerShell 5.1 → WSL**: Prohibited to pass nested double quotes or inline pipes `|` inside `wsl.exe -- bash -c`; use dedicated `.py`/`.sh` scripts with `timeout <N>s ... < /dev/null`.

---

## 7. Known Environment Gotchas & Solutions

| Gotcha | Root Cause | Solution |
| :--- | :--- | :--- |
| **GitHub CLI Auth Failure on Windows** | PowerShell sets invalid `GITHUB_TOKEN` environment variable | Run `wsl gh` to bypass env var and use valid `hosts.yml` token |
| **Jekyll Missing Future Dated Posts** | UTC build time offset excludes posts with local timestamps | Set `future: true` in `_config.yml` |
| **Sidebar Menu Subtitle Overlap** | Chirpy theme `height: 3rem` hardcoded constraint | Override with `height: auto !important` in `_includes/head.html` |
| **Inline Script Liquid Minification Error** | Inline `<script>` tags in `_layouts/home.html` cause syntax truncation | Load external script `assets/js/lang-filter.js` |
| **Cumulative Layout Shift from Async CSS** | Async CSS preload pops topbar dropdowns and breadcrumbs | Load self-hosted core CSS synchronously and lock `.dropdown-menu { display: none; }` in inline critical CSS |
| **Mermaid 3 MB JS Overhead on Text Posts** | Global `mermaid: true` in `_config.yml` bundled Mermaid on all pages | Set `mermaid: false` by default; enable only in frontmatter for diagram posts |
| **Circuit Breaker Slug Typo** | Initial post slug had `circuit-breer` | Renamed slug & cover image asset to `circuit-breaker` |
| **Missing `lang: es` Tag in New Posts** | `test-adsense-compliance.py` fails if explicit `lang: es` or `lang: en` flag is missing in frontmatter | Always include `lang: es` or `lang: en` in frontmatter of new posts |
| **GA4 Setup Assistant Restricted Tasks** | Sequential progressive activation: GA4 locks advanced tasks (`This panel is restricted`) until stream receives initial events and completes 24–48h batch | Trigger live web stream traffic (`page_view`), verify in Realtime report, and allow standard 24–48h processing latency to unlock tasks automatically |

---

## 8. Agent Workflows & Custom Skills

The project maintains registered Agent skills and autonomous CI/CD pipelines:

1. **`gsc-48h-indexation-audit`** (`.agents/skills/gsc-48h-indexation-audit/SKILL.md`):
   - Autonomous 48-hour audit workflow for Google Search Console and Google AdSense.
   - Executes pre-flight HTTP diagnostics (`scripts/audit-gsc-indexation.py`).
   - Dispatches browser subagent to verify GSC sitemap status transition from `Couldn't fetch` to `Success` with ~140 discovered pages.
   - Inspects the Page Indexing report for indexed vs non-indexed growth.

2. **`add-new-post-test-deploy`** (`.agents/skills/add-new-post-test-deploy/SKILL.md`):
   - Standardized workflow to create new Jekyll Markdown posts, check duplicate content, run AdSense policy tests, execute Docker HTML-Proofer unit tests, commit, push, and validate GitHub Actions deployment.

3. **`gsc-manual-url-submission`** (`.agents/skills/gsc-manual-url-submission/SKILL.md`):
   - Automated workflow for sitemap URL extraction (`scripts/list-urls.py`), HTTP header verification, and manual URL Inspection & Request Indexing via `browser_subagent` in Google Search Console.

4. **`daily-blog-post` Autonomous Publishing Pipeline** (`.github/workflows/daily-blog-post.yml` & `scripts/publish_daily_jekyll_post.py`):
   - Daily cron (`0 13 * * *` = 07:00 AM America/Mexico_City) and `workflow_dispatch` trigger.
   - Automatically executes Gemini API calls with dynamic model discovery (`GET /v1beta/models`) prioritizing the Gemini 3 fleet (`gemini-3.7-flash`, `gemini-3.6-flash`, etc.) with intelligent fallback to autonomous high-quality deep-dive synthesis.
   - Leverages an expanded 8-pillar enterprise matrix with **200+ structured Day-2 topics** and a **tridimensional algorithmic topic generator** (`[Pattern] x [Production Pain] x [Enterprise Context]`) yielding 1,000+ unique permutations.
   - Scans `_posts/` for deduplication (Jaccard similarity threshold `<= 0.40`), bans repetitive title formulas and introductory definitions, generates 1,500-2,500 word Senior Architect deep-dives with production code and Mermaid architecture diagrams, synthesizes matching cover images, runs AdSense compliance and duplicate tests, and pushes to `main`.
   - Granular `permissions: contents: write` configured at the workflow level to allow git write operations even when repo default token is set to read-only.

5. **Resources & Ecosystem Hub (`_tabs/resources.md`) & MACH Glossary (`_tabs/glossary.md`)**:
   - Authoritative directory connecting MACH Playbook directly to the MACH Alliance (`machalliance.org`), CNCF landscape, OpenAPI 3.1, AsyncAPI 3.0, and Martin Fowler / Sam Newman canonical literature.
   - Categorized A-Z technical glossary of 30+ terms cross-linked with corresponding published articles for maximum internal linking, SEO authority, and user engagement.

---

## 9. 2026-11-22 Multi-Platform Telemetry Audit (AdSense, GSC, GA4, Bing, GitHub Actions Logs)

Raw exports and server logs are archived under [`wiki/sources/audit-2026-11-22/`](sources/audit-2026-11-22/):

- **GitHub Sync & Hosting Logs**: Local `main` == `origin/main` == production (`55e1a25`, deployed 2026-11-18T15:03:02Z via `Build and Deploy` run `44330750801`; all 150 posts, 156 sitemap URLs, 0 noindex leaks). Daily `Periodic Health & Uptime Audit` (`44910766443`, `45028899249`) returns HTTP 200 across all 12 core endpoints with 0 GitGuardian secret incidents. Note: GitHub Pages does not expose raw Fastly HTTP access logs; CI logs still show a Node 20 deprecation warning for `actions/configure-pages@v5` / `actions/deploy-pages@v4`.
- **Google AdSense (`pub-2700240339792942`)**: `mach-playbook.github.io` is `Needs attention` (Last updated Nov 21, 2026 1:16 PM CST) with **`Low value content`** only (**`Replicated content` cleared**), cooldown until **Nov 28, 2026**, Policy Center clean (`No current issues`), `ads.txt` `Authorized`. 30d API v2 shows `248` PV on `mach-playbook.github.io` and `212` PV leaked on `proxy.anoto.io`.
- **Google Search Console**: 28d Performance: `6` clicks, `503` impressions, `1.2%` CTR, `12.8` avg pos (3m: `6` clicks, `603` imp, `1.0%` CTR, `14.7` pos). Indexing (`11/15/26`): **`45` Indexed** / **`4` Not indexed** (`1` `Crawled - currently not indexed` Failed on `/posts/the-role-of-openapi-in-contract-driven-development/`, `1` intentional `noindex` on `/categories/arquitectura-cloud/`, `2` stale `404` validations started Nov 10 that now return live `HTTP/2 200`). `/sitemap.xml` remains in `Couldn't fetch` since `Sep 26, 2026`.
- **Google Analytics 4 (`G-98D95S3VXX`)**: 28d (`Oct 25 – Nov 21, 2026`): `331` Active users, `336` Sessions, `341` Views (`1.03` views/user), `20` Engaged sessions (`5.95%` engagement rate), `2s` avg engagement time, `0` Key Events. `92.86%` Direct `0s` traffic vs `google / organic` (`7` sessions, `42.86%` eng, `1m 11s` avg). `0` referrals from `dev.to`, `daily.dev`, or `linkedin.com`. `_includes/analytics/google.html` delays `gtag.js` by `7–7.5s`.
- **Bing Webmaster Tools**: Search Performance (`Oct 12 – Nov 20`): `11` clicks, `631` impressions, `1.74%` CTR, `291` keywords. AI Performance: `1.1K` total Copilot citations (`7` avg cited pages/day), but citations dropped from `32–70/day` (Oct 12–Nov 1) to `0–7/day` after Nov 3. IndexNow received `158` URLs on Nov 18, while Bing Sitemaps still holds the stale `Oct 8, 2026` crawl (`363` URLs) and `6` cached `Title too long` SEO alerts.

---

## 10. Historical Local Batch Workflow (`qwen3:8b-8k`, 2026-11-22 — Migrated to `qwen3:8b-agent`)

1. **Historical Direct Local Ollama Orchestration (`qwen3:8b-8k`, later migrated to `qwen3:8b-agent`)**:
   - Invoked `http://localhost:11434/api/chat` with `"model": "qwen3:8b-8k"`, `"stream": false`, `"think": false`, `"num_ctx": 8192`, `"repeat_penalty": 1.15`, explicit HTTP socket timeouts (`120–240s`), defensive `<think>` tag stripping, and resumable `.progress.json` checkpoints outside git.
   - **Hard-won safeguards built from runtime catches**:
     - Exact **OWASP Top 10 for LLM Applications 2025** legend embedded in system prompts to prevent label misattribution (`LLM01`..`LLM10`).
     - Strict verified-CVE allowlist validator + deterministic scrubber (`CVE-2025-32711`, `CVE-2025-54135`, `CVE-2025-54136`, `CVE-2025-53773`, `CVE-2025-68664`, `CVE-2026-34070`, `CVE-2025-67644`, `CVE-2025-51471`, `CVE-2025-48889`) to block hallucinated CVE IDs.
     - `<texto>...</texto>` delimiters + per-paragraph word-count ratio checks (`0.88–1.18`) for diacritic restoration.
     - Code-fence normalization (```` ``` ````) and Mermaid node double-quoting for special characters.
2. **Upgraded Auditor v2 (`scripts/fetch-telemetry-and-logs.py`) & Docker Gates**:
   - `fetch-telemetry-and-logs.py` now inspects description completeness, dangling `seo_title`s, Spanish diacritics (`≥10`), banned boilerplate signatures, Giscus `config` hygiene, and `llms-full.txt` freshness alongside sitemap/GitHub Actions status.
   - Verified end-to-end locally on 2026-11-22: `check-duplicates.py` (0 failures), `test-topic-generator.py` (8 tests OK), `test-adsense-compliance.py` (18/18 checks PASS), `test-site-integrity.py` (47/47 checks PASS), `test-ui-components.py` (11/11 PASS), `test-bdd-specs.py` (19/19 PASS), `HTML-Proofer` (191 files, 1,891 internal links, 0 errors), and `docker compose` Nginx replica smoke tests on `http://localhost:8080` (all assertions passed).




