#!/usr/bin/env python3
"""
DEV.to Automated Syndication & Historical Backfill Engine
Publishes Jekyll Markdown posts to DEV.to with 100% SEO canonical protection
and UTM conversion funnels back to interactive tools & learning playbooks.
"""

import os
import sys
import glob
import re
import time
import json
import argparse
import requests
import yaml

DEVTO_API_URL = "https://dev.to/api/articles"
SITE_BASE = "https://mach-playbook.github.io"
SYNC_LOG_FILE = ".devto_synced.json"


def load_synced_log():
    if os.path.exists(SYNC_LOG_FILE):
        try:
            with open(SYNC_LOG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_synced_log(log):
    with open(SYNC_LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)


def build_syndication_cta(lang: str, slug: str, title: str) -> tuple:
    canon_utm = f"{SITE_BASE}/posts/{slug}/?utm_source=devto&utm_medium=referral&utm_campaign=syndication"
    tools_utm = f"{SITE_BASE}/tools/?utm_source=devto&utm_medium=referral&utm_campaign=tools_cta"
    playbooks_utm = f"{SITE_BASE}/playbooks/?utm_source=devto&utm_medium=referral&utm_campaign=playbooks_cta"

    if str(lang).lower().startswith("es"):
        top_note = (
            f"> **Guía Original en MACH Playbook:** Consulta diagramas interactivos e índice completo en "
            f"[{title}]({canon_utm}).\n\n"
        )
        footer_cta = (
            "\n\n---\n\n"
            "### Recursos Interactivos en MACH Playbook\n\n"
            f"- **Linter OpenAPI 3.1 / MCP Security & Calculadoras:** [Herramientas Interactivas Gratis]({tools_utm})\n"
            f"- **Rutas Curadas de Arquitectura MACH y Seguridad IA:** [Explorar Playbooks]({playbooks_utm})\n"
            f"- **Artículo Canónico Original:** [{title}]({canon_utm})\n"
        )
    else:
        top_note = (
            f"> **Originally published on MACH Playbook:** Read with interactive diagrams and code references at "
            f"[{title}]({canon_utm}).\n\n"
        )
        footer_cta = (
            "\n\n---\n\n"
            "### Continue Practicing on MACH Playbook\n\n"
            f"- **Free OpenAPI 3.1 / MCP Security Linter & TCO Calculators:** [Interactive Architecture Tools]({tools_utm})\n"
            f"- **Structured Learning Tracks (AI Security, Distributed Data, FinOps):** [MACH Playbooks]({playbooks_utm})\n"
            f"- **Canonical Guide:** [{title}]({canon_utm})\n"
        )
    return top_note, footer_cta


def parse_jekyll_post(post_path):
    with open(post_path, "r", encoding="utf-8") as f:
        raw_text = f.read()

    parts = re.split(r"^---\s*$", raw_text, flags=re.MULTILINE)
    if len(parts) < 3:
        return None

    try:
        frontmatter = yaml.safe_load(parts[1])
    except Exception:
        return None

    body_markdown = "---".join(parts[2:]).strip()
    title = frontmatter.get("title", "")
    lang = frontmatter.get("lang", "es")

    base_name = os.path.basename(post_path)
    match = re.match(r"\d{4}-\d{2}-\d{2}-(.*?)\.md$", base_name)
    slug = match.group(1) if match else os.path.splitext(base_name)[0]
    canonical_url = f"{SITE_BASE}/posts/{slug}/"

    top_note, footer_cta = build_syndication_cta(lang, slug, title or slug)
    enriched_body = f"{top_note}{body_markdown}{footer_cta}"

    raw_tags = frontmatter.get("tags", [])
    if isinstance(raw_tags, str):
        raw_tags = [t.strip() for t in raw_tags.split(",")]

    clean_tags = []
    for t in raw_tags:
        sanitized = re.sub(r"[^a-zA-Z0-9]", "", str(t)).lower()
        if sanitized and sanitized not in clean_tags:
            clean_tags.append(sanitized)
        if len(clean_tags) >= 4:
            break
    if not clean_tags:
        clean_tags = ["architecture", "cloud", "devops"]

    return {
        "title": title,
        "lang": lang,
        "body_markdown": enriched_body,
        "tags": clean_tags,
        "canonical_url": canonical_url,
        "slug": slug,
        "file": base_name,
    }


def publish_to_devto(api_key, post_data, published=True):
    headers = {
        "api-key": api_key,
        "Content-Type": "application/json",
        "User-Agent": "MACH-Playbook-Syndicator/1.1",
    }

    payload = {
        "article": {
            "title": post_data["title"],
            "body_markdown": post_data["body_markdown"],
            "published": published,
            "tags": post_data["tags"],
            "canonical_url": post_data["canonical_url"],
        }
    }

    return requests.post(DEVTO_API_URL, json=payload, headers=headers, timeout=10)


def update_devto_article(api_key, article_id, post_data, published=True):
    """Updates an existing DEV.to article body/tags/canonical via PUT."""
    headers = {
        "api-key": api_key,
        "Content-Type": "application/json",
        "User-Agent": "MACH-Playbook-Syndicator/1.2",
    }
    payload = {
        "article": {
            "title": post_data["title"],
            "body_markdown": post_data["body_markdown"],
            "published": published,
            "tags": post_data["tags"],
            "canonical_url": post_data["canonical_url"],
        }
    }
    return requests.put(f"{DEVTO_API_URL}/{article_id}", json=payload, headers=headers, timeout=10)


def main():
    parser = argparse.ArgumentParser(description="Publish posts to DEV.to")
    parser.add_argument("--api-key", default=os.environ.get("DEVTO_API_KEY"), help="DEV.to API Key")
    parser.add_argument("--all", action="store_true", help="Backfill all historical posts")
    parser.add_argument("--post", help="Path to single Markdown post to publish")
    parser.add_argument("--draft", action="store_true", help="Publish as draft instead of live")
    parser.add_argument("--dry-run", action="store_true", help="Validate payload & UTM CTA generation without API calls")
    parser.add_argument("--update-ctas", action="store_true", help="Backfill UTM CTAs on already synced DEV.to articles")
    parser.add_argument("--limit", type=int, default=0, help="Limit number of posts to publish")
    args = parser.parse_args()

    if args.update_ctas:
        synced_log = load_synced_log()
        candidates = [
            (fname, info)
            for fname, info in sorted(synced_log.items())
            if isinstance(info, dict) and info.get("id") and not info.get("cta_updated")
        ]
        if args.limit:
            candidates = candidates[: args.limit]
        if args.dry_run:
            for fname, info in candidates:
                pf = os.path.join("_posts", fname)
                if not os.path.exists(pf):
                    continue
                post_data = parse_jekyll_post(pf)
                assert post_data and "utm_source=devto" in post_data["body_markdown"], f"Missing CTA in {fname}"
                print(f"[DRY-RUN CTA OK] id={info['id']} file={fname}")
            print(f"DRY-RUN CTA PASSED for {len(candidates)} article(s).")
            return
        api_key = args.api_key
        if not api_key:
            print("ERROR: DEV.to API Key is required for --update-ctas.")
            sys.exit(1)
        updated = 0
        for fname, info in candidates:
            pf = os.path.join("_posts", fname)
            if not os.path.exists(pf):
                continue
            post_data = parse_jekyll_post(pf)
            if not post_data:
                continue
            for attempt in range(4):
                try:
                    resp = update_devto_article(api_key, info["id"], post_data, published=not args.draft)
                    if resp.status_code in [200, 201]:
                        info["cta_updated"] = True
                        info["cta_updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                        save_synced_log(synced_log)
                        updated += 1
                        print(f"[+] Updated CTAs: {fname} (id={info['id']})")
                        break
                    elif resp.status_code == 429:
                        time.sleep(32)
                    else:
                        print(f"[!] FAIL ({resp.status_code}) updating {fname}: {resp.text[:160]}")
                        break
                except Exception as exc:
                    print(f"[!] ERROR updating {fname}: {exc}")
                    time.sleep(3)
            time.sleep(3.0)
        print(f"[*] CTA backfill completed. Updated {updated} article(s).")
        return

    if args.post:
        files = [args.post]
    elif args.all:
        files = sorted(glob.glob("_posts/*.md"))
    else:
        files = sorted(glob.glob("_posts/*.md"))[-1:]

    if args.dry_run:
        target_files = files[: args.limit] if args.limit else files
        for pf in target_files:
            post_data = parse_jekyll_post(pf)
            assert post_data and post_data["title"], f"Invalid post: {pf}"
            assert "utm_source=devto" in post_data["body_markdown"], "Missing UTM CTA"
            assert post_data["canonical_url"].startswith(SITE_BASE), "Invalid canonical URL"
            print(f"[DRY-RUN OK] {post_data['file']} | lang={post_data['lang']} | tags={post_data['tags']} | canonical={post_data['canonical_url']}")
        print(f"DRY-RUN PASSED for {len(target_files)} post(s).")
        return

    api_key = args.api_key
    if not api_key:
        print("ERROR: DEV.to API Key is required. Pass --api-key <key> or set DEVTO_API_KEY.")
        sys.exit(1)

    published = not args.draft
    synced_log = load_synced_log()

    print(f"[*] Found {len(files)} post(s) to process...")
    count = 0

    for post_file in files:
        base_name = os.path.basename(post_file)
        if base_name in synced_log:
            print(f"[-] Already synced: {base_name} -> {synced_log[base_name]['url']}")
            continue

        post_data = parse_jekyll_post(post_file)
        if not post_data or not post_data["title"]:
            print(f"[!] Skipped invalid post: {base_name}")
            continue

        print(f"[+] Publishing: '{post_data['title']}'...")
        for attempt in range(4):
            try:
                resp = publish_to_devto(api_key, post_data, published=published)
                if resp.status_code in [200, 201]:
                    res_json = resp.json()
                    devto_url = res_json.get("url", "")
                    print(f"    SUCCESS: Published at {devto_url}")
                    synced_log[base_name] = {
                        "id": res_json.get("id"),
                        "url": devto_url,
                        "canonical_url": post_data["canonical_url"],
                        "synced_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    }
                    save_synced_log(synced_log)
                    count += 1
                    break
                elif resp.status_code == 429:
                    print(f"    [!] Rate limit 429 hit. Waiting 32 seconds (attempt {attempt+1}/4)...")
                    time.sleep(32)
                else:
                    print(f"    FAIL ({resp.status_code}): {resp.text[:200]}")
                    break
            except Exception as e:
                print(f"    ERROR: {e}")
                time.sleep(5)

        if args.limit and count >= args.limit:
            print(f"[*] Reached limit of {args.limit} posts.")
            break

        time.sleep(3.0)

    print(f"[*] Completed. Synced {count} post(s) to DEV.to.")


if __name__ == "__main__":
    main()
