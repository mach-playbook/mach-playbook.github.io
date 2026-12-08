# MACH Playbook LLM Wiki & Knowledge Base

> **MANDATORY DIRECTIVE FOR ALL AI AGENTS & SKILLS**:
> Always consult this Karpathy-style LLM Wiki ([`wiki/index.md`](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/index.md)) and the **codebase-memory-mcp** knowledge graph tools (`search_graph`, `trace_path`, `get_code_snippet`, `get_architecture`, `query_graph`) as the primary, single source of truth for project architecture, coding standards, environment gotchas, deployment workflows, Core Web Vitals performance benchmarks, and E-E-A-T / AdSense compliance rules before executing tasks.

---

## 1. Wiki Navigation & Core Modules

This LLM Wiki is structured according to the [Karpathy LLM Wiki Architecture](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) to provide structured, interconnected modular knowledge for both autonomous AI agents and human engineers.

| Document | Purpose & Key Topics |
| :--- | :--- |
| [**SCHEMA.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/SCHEMA.md) | Canonical structural specification, 3-tier architectural layering (`sources/`, topic pages, registry), markdown formatting standards, and ingestion protocol. |
| [**log.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/log.md) | Chronological append-only ledger tracking all knowledge ingestions, technical fixes, and architectural decisions. Parseable via `grep "^## \[" wiki/log.md`. |
| [**architecture.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/architecture.md) | High-level system architecture, Jekyll Chirpy static generator, GitHub Pages CI/CD, local multi-stage Docker environment, mobile Core Web Vitals optimizations (0.000 CLS, >90 Performance), Spanish primary i18n architecture, and Google Analytics 4 (GA4) telemetry. |
| [**ui-ux-design-system-and-testing.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/ui-ux-design-system-and-testing.md) | Complete design system and testing specification: post hero 100% width layout, postmortem of the rogue 41.6% Bootstrap collision, 2-column pure CSS categories masonry, hybrid in-article TOC, dark-mode Mermaid overrides, and 3-tier automated testing pyramid (Unit, BDD, E2E). |
| [**contact-and-formspree-architecture.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/contact-and-formspree-architecture.md) | Serverless Jamstack contact architecture, Formspree endpoint `https://formspree.io/f/xoevgrqq`, silent honeypot anti-spam defense (`_gotcha`), async AJAX JSON feedback loop, and graceful degradation. |
| [**adsense-policy-and-compliance.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/adsense-policy-and-compliance.md) | Complete Google AdSense integration guide, Publisher ID `ca-pub-2700240339792942`, mandatory direct `<script async>` loading requirement, postmortem of "Low-value content" rejections, and automated compliance test suite. |
| [**ai-security-incidents-2025-2026.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/ai-security-incidents-2025-2026.md) | Curated 2025–2026 AI security incidents taxonomy (EchoLeak `CVE-2025-32711`, ForcedLeak, MCP Tool Poisoning, `CurXecute`/`MCPoison`, `CursorJack`, DeepSeek ClickHouse, LangChain/Ollama CVEs, Voice Deepfake vishing, OWASP LLM 2025) and concrete MACH defense patterns guiding editorial rewrites and the MCP/OpenAPI security linter. |
| [**publishing-pipeline-and-deduplication.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/publishing-pipeline-and-deduplication.md) | Architecture of the Autonomous Daily Blog Post Agent (`scripts/publish_daily_jekyll_post.py`), 8-pillar MACH matrix (200+ topics), smart Jaccard deduplication engine, dynamic Gemini AI topic discovery, Pillow companion WebP generation, continuous pages deployment, and Instant Indexation Engine for Bing Webmaster Tools & Microsoft Copilot. |
| [**content-and-editorial-standards.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/content-and-editorial-standards.md) | E-E-A-T editorial standards, mandatory word count (>1,000 words), YAML frontmatter schema, 7 core MACH pillars, 21 technical tags, and the Content Validation Trinity (Depth, Physical Assets, Mermaid Diagrams). |
| [**content-syndication-and-distribution.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/content-syndication-and-distribution.md) | Multi-platform developer distribution architecture: DEV.to REST API engine (`scripts/publish_to_devto.py`), Bing Webmaster Tools & Microsoft Copilot instant indexation (`SubmitUrlBatch`), 100% canonical SEO protection, adaptive rate limit backoff (HTTP 429), 117-post historical backfill ledger (`.devto_synced.json`), daily.dev Squad (`machplaybook`) curation, Buffer social queuing, and CI/CD secret scoping. |
| [**tools-and-operations.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/tools-and-operations.md) | Operational playbooks, Docker testing commands (`mach-playbook:test`), compliance test scripts (`test-adsense-compliance.py`, `check-duplicates.py`, `test-ui-components.py`, `test-bdd-specs.py`, `test-e2e-browser.py`), Google Search Console submissions log, Google Analytics 4 (GA4) setup assistant protocol, secondary model delegation (`ai-router` → `delegar_ia`: `groq-cloud`, `nvidia-nim`, `ollama-local`/`qwen3:8b-agent`), MCP budget ledger (`scripts/mcp_budget_ledger.py`), NTFS cleaner (`scripts/clean_ntfs_zones.py`), known environment gotchas & solutions, and agent workflows. |
| [**orchestration-efficiency-and-delegation.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/orchestration-efficiency-and-delegation.md) | Mixed-stack profile (Python 3.8/3.12 + Node v20 CommonJS + Jekyll), P0/P1/P2 disk-writing delegation (`tools/delegate_file.py`, `tools/llm-context.md`, `tools/log_delegation.py`), tripartite MCP governance, and deterministic monitoring rules. |
| [**preventing-unattended-hangs-and-process-timeouts.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/preventing-unattended-hangs-and-process-timeouts.md) | Operational Zero-Hang Protocol: 5 immutable rules to eliminate unattended hangs, timeouts, stdin wait traps, missing HTTP socket timeouts, and GitHub Actions runner locks during autonomous runs. |
| [**gemini-notebook-integration.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/gemini-notebook-integration.md) | Bidirectional integration with Gemini Notebook (`77885330-843f-4314-924f-f7d95e52dc63`) via `@arlinamid/notebooklm-mcp`, `scripts/sync-wiki-to-notebook.mjs`, source purge ledger, and `type: "text"` rule. |
| [**custom-domain-and-hosting-roadmap.md**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/custom-domain-and-hosting-roadmap.md) | **ROADMAP (Pending):** TLD domain selection (`machplaybook.com` #1 / `machplaybook.dev` #2), zero-cost hosting comparison (GitHub Pages vs Cloudflare Pages vs Vercel), and migration checklist. |
| [**sources/**](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/wiki/sources/) | Directory containing raw diagnostic evidence, official AdSense notification emails (`.eml`), and compliance audit artifacts. |

---

## 2. Quick Repository Metadata

- **Repository**: `mach-playbook/mach-playbook.github.io`
- **Live Production URL**: [https://mach-playbook.github.io](https://mach-playbook.github.io)
- **Local Testing URL**: `http://localhost:8080` (via Docker `mach-playbook:prod`)
- **Primary Language**: Spanish (`lang: es`) with native English support (`lang: en`)
- **AdSense Publisher ID**: `ca-pub-2700240339792942`
- **Google Analytics 4 (GA4)**: Property ID `531281877` | Measurement ID `G-98D95S3VXX` | Stream ID `14312315619`
- **Content Inventory**: **150 deep technical guides** (34 English, 116 Spanish)
- **Multi-Platform Distribution & Indexation**:
  - **Google Search Console**: `49` indexed / `2` not indexed (2026-12-02); `/sitemap.xml` stuck in `Couldn't fetch` (do NOT re-submit); `7` clicks / `833` impressions (28d)
  - **Bing Webmaster Tools & MS Copilot**: `11` clicks / `631` impressions; `1.1K` Copilot citations (post-Nov 3 drop observed); `158` URLs submitted via IndexNow (Nov 18)
  - **DEV.to**: 117+ articles live with `<link rel="canonical">` protection (`@merolhack`); automated UTM CTA backfill via `referral-drip.yml` (Mon/Wed/Fri)
  - **daily.dev Squad**: Live at [https://daily.dev/squads/machplaybook](https://daily.dev/squads/machplaybook) (`/tools/` shared 2026-12-02)
  - **Buffer / Social Channels**: Automated LinkedIn & X (`@merolhack`) UTM spotlights via Buffer GraphQL API (`referral-drip.yml`)
- **Interactive Tools**: 6 engineering apps live at [`/tools/`](https://mach-playbook.github.io/tools/) (MACH Maturity Evaluator, TCO Simulator, OpenAPI Rate-Limit Generator, Composite Multi-SaaS SLA Calculator, OpenAPI 3.1 / MCP Security Linter + Pact Generator, Outbox + CDC Sizer) + 4 interactive Learning Playbooks at [`/playbooks/`](https://mach-playbook.github.io/playbooks/) + GCP ACE Simulator
- **Automated Test Pyramid**: 9 Automated Test Suites passing locally in Docker (`HTML-Proofer` 191 files / 1,891 internal links, AdSense Policy 18/18, Full-Body 6-Gram Duplicate Detector, Site Integrity 47/47, Topic Generator 8/8, GitGuardian Probe Isolation 8/8, UI Components 11/11, BDD Specs 19/19) + Nginx replica verified at `http://localhost:8080`
- **AdSense Status**: `Needs attention` — **`Low value content`** only (**`Replicated content` cleared**; cooldown expired Nov 28, 2026; **Verdict: `WAIT` until ~Dec 16, 2026** while `referral-drip.yml` builds indexing ≥65–80 and GA4 referrals >0)
- **Author**: Lenin Meza (`author: leninmeza`), Senior Solutions Architect & Enterprise Software Engineer
- **Gemini Notebook**: `mach-playbook-arquitectura-com` ([77885330-843f-4314-924f-f7d95e52dc63](https://notebook.google.com/notebook/77885330-843f-4314-924f-f7d95e52dc63)) — synced via `npm run wiki:sync-notebook`
- **Codebase Memory Graph**: `home-merolhack-fl-mach-playbook` (maintained via `codebase-memory-mcp`)

