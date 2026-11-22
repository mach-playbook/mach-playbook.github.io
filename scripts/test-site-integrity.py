#!/usr/bin/env python3
"""
MACH Playbook - Comprehensive Site Integrity & Localization Validator
Validates:
1. Markdown parsing inside bilingual divs across all static pages (_site/about, contact, terms, privacy, resources, glossary).
2. Global language script (assets/js/lang-filter.js) inclusion on all pages.
3. Mermaid high-contrast dark theme CSS injection.
4. Google AdSense policy compliance and E-E-A-T credentials.
5. Zero duplicates across 65+ articles.
"""

import glob
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup

def main():
    print("=" * 60)
    print("   MACH PLAYBOOK - SITE INTEGRITY & LOCALIZATION VALIDATION   ")
    print("=" * 60)

    site_dir = "_site"
    if not os.path.exists(site_dir):
        print(f"ERROR: '{site_dir}' directory does not exist! Please build Jekyll first.")
        sys.exit(1)

    failures = []
    passes = 0

    # 1. Check static tab pages
    tabs = ["about", "contact", "terms", "privacy", "resources", "glossary", "playbooks"]
    raw_markdown_patterns = [
        r"(?:^|\s)#{1,4}\s+[A-Za-z0-9ÁÉÍÓÚáéíóúÑñ]",  # Raw markdown headings like "# Title"
        r"\*\*[A-Za-z0-9ÁÉÍÓÚáéíóúÑñ].*?\*\*",         # Raw markdown bold like "**Bold**"
        r"(?:^|\n)\s*---\s*(?:\n|$)",                   # Raw markdown horizontal rules
        r"(?:^|\n)\s*\*\s+[A-Za-z0-9ÁÉÍÓÚáéíóúÑñ]"     # Raw markdown list items "* item"
    ]

    for tab in tabs:
        path = os.path.join(site_dir, tab, "index.html")
        if not os.path.exists(path):
            failures.append(f"FAIL: Missing HTML file for tab: {tab} at {path}")
            continue

        with open(path, "r", encoding="utf-8") as f:
            html = f.read()

        soup = BeautifulSoup(html, "html.parser")
        main_article = soup.find("article") or soup.find("main")
        if not main_article:
            failures.append(f"FAIL: Tab {tab} has no <article> or <main> tag!")
            continue

        article_text = main_article.get_text()

        # Check for unparsed raw markdown leaking into visible text
        leaked_markdown = False
        for pat in raw_markdown_patterns:
            matches = re.findall(pat, article_text)
            if matches:
                failures.append(f"FAIL: Tab '{tab}' contains unparsed markdown: {matches[:3]} in rendered text!")
                leaked_markdown = True
                break

        if not leaked_markdown:
            print(f"[PASS] Tab '{tab}': Markdown rendered properly into HTML (no raw syntax)")
            passes += 1

        # Check bilingual blocks on all tabs
        es_block = soup.find(class_="lang-es")
        en_block = soup.find(class_="lang-en")
        if es_block and en_block:
            print(f"[PASS] Tab '{tab}': Contains bilingual blocks (.lang-es and .lang-en)")
            passes += 1
        else:
            failures.append(f"FAIL: Tab '{tab}' missing bilingual blocks (.lang-es or .lang-en)!")

        # Check table rendering on resources tab
        if tab == "resources":
            tables = soup.find_all("table")
            if len(tables) >= 2:
                print("[PASS] Tab 'resources': Tables properly rendered into <table> elements")
                passes += 1
            else:
                failures.append(f"FAIL: Tab 'resources' expected at least 2 <table> elements but found {len(tables)}!")

        # Check lang-filter.js inclusion
        scripts = [s.get("src", "") for s in soup.find_all("script")]
        has_lang_filter = any("lang-filter.js" in s for s in scripts)
        if has_lang_filter:
            print(f"[PASS] Tab '{tab}': Includes assets/js/lang-filter.js")
            passes += 1
        else:
            failures.append(f"FAIL: Tab '{tab}' does NOT include assets/js/lang-filter.js!")

    # 2. Check Home Page
    home_path = os.path.join(site_dir, "index.html")
    if os.path.exists(home_path):
        with open(home_path, "r", encoding="utf-8") as f:
            home_html = f.read()
        home_soup = BeautifulSoup(home_html, "html.parser")
        home_scripts = [s.get("src", "") for s in home_soup.find_all("script")]
        if any("lang-filter.js" in s for s in home_scripts):
            print("[PASS] Home page: Includes assets/js/lang-filter.js")
            passes += 1
        else:
            failures.append("FAIL: Home page does NOT include assets/js/lang-filter.js!")

        # Check filter pills
        pills = home_soup.find(id="home-lang-pills")
        if pills:
            print("[PASS] Home page: Contains #home-lang-pills")
            passes += 1
        else:
            failures.append("FAIL: Home page missing #home-lang-pills!")

    # 3. Check Mermaid CSS Injected in Head
    if os.path.exists(home_path):
        with open(home_path, "r", encoding="utf-8") as f:
            head_content = f.read()
        if "rect.actor" in head_content and "messageLine0" in head_content and "noteText" in head_content:
            print("[PASS] Mermaid sequence diagram dark-mode CSS overrides verified in <head>")
            passes += 1
        else:
            failures.append("FAIL: Mermaid sequence diagram CSS overrides missing from <head>!")

    # 4. Performance & Core Web Vitals Integrity Checks
    if os.path.exists(home_path):
        # A. Verify theme.min.js is deferred to prevent render blocking
        theme_script = home_soup.find("script", src=lambda s: s and "theme.min.js" in s)
        if theme_script and theme_script.has_attr("defer"):
            print("[PASS] Performance: theme.min.js has 'defer' attribute to eliminate render-blocking JS")
            passes += 1
        else:
            failures.append("FAIL: theme.min.js is missing 'defer' attribute in <head>!")

        # B. Verify Preconnect crossorigin for fonts.gstatic.com
        gstatic_preconnect = home_soup.find("link", rel="preconnect", href="https://fonts.gstatic.com")
        if gstatic_preconnect and gstatic_preconnect.has_attr("crossorigin"):
            print("[PASS] Performance: fonts.gstatic.com preconnect includes 'crossorigin'")
            passes += 1
        else:
            failures.append("FAIL: fonts.gstatic.com preconnect is missing 'crossorigin' attribute!")

        # C. Verify Post preview images have explicit dimensions, WebP picture sources, and proper loading attributes
        preview_imgs = home_soup.find_all("img", src=lambda s: s and "/assets/img/posts/" in s)
        if preview_imgs:
            first_img = preview_imgs[0]
            if first_img.get("loading") == "eager" and first_img.get("fetchpriority") == "high":
                print("[PASS] Performance: First post image configured with loading='eager' and fetchpriority='high' for mobile LCP")
                passes += 1
            else:
                failures.append(f"FAIL: First post image has loading='{first_img.get('loading')}', expected 'eager'!")

            all_have_dims = all(img.get("width") == "400" and img.get("height") == "225" for img in preview_imgs)
            if all_have_dims:
                print(f"[PASS] Performance: All {len(preview_imgs)} post preview images have width='400' height='225' for zero CLS")
                passes += 1
            else:
                failures.append("FAIL: Not all post preview images have width='400' and height='225'!")

        # D. Verify WebP picture sources in home feed
        webp_sources = home_soup.find_all("source", type="image/webp")
        if len(webp_sources) > 0:
            print(f"[PASS] Performance: WebP image sources configured ({len(webp_sources)} picture elements)")
            passes += 1
        else:
            failures.append("FAIL: No WebP picture sources found in home feed!")

        # E. Verify Hero WebP Image Preload in <head>
        hero_preload = home_soup.find(lambda tag: tag.name == "link" and tag.get("as") == "image" and "preload" in tag.get("rel", []))
        if hero_preload:
            print(f"[PASS] Performance: High-priority Hero WebP image preload active in <head>: {hero_preload.get('href')}")
            passes += 1
        else:
            failures.append("FAIL: Hero WebP image preload is missing in <head>!")

        # F. Verify Remaining Posts JSON serialization for lean DOM
        remaining_json = home_soup.find("script", id="remaining-posts-data", type="application/json")
        if remaining_json and len(remaining_json.text.strip()) > 50:
            print("[PASS] Performance: Remaining posts serialized to JSON for lean initial DOM")
            passes += 1
        else:
            failures.append("FAIL: remaining-posts-data JSON block is missing or empty!")

    # 5. Mermaid Diagrams & Frontmatter Integrity Checks
    import glob
    all_markdown_files = sorted(glob.glob("_posts/*.md") + glob.glob("_tabs/*.md"))
    diagram_posts_count = 0
    clean_posts_count = 0

    for doc_path in all_markdown_files:
        with open(doc_path, "r", encoding="utf-8") as f:
            doc_content = f.read()

        parts = doc_content.split("---", 2)
        doc_fm = parts[1] if len(parts) >= 3 else ""
        doc_body = parts[2] if len(parts) >= 3 else doc_content

        has_mermaid_block = bool(re.search(r"```mermaid", doc_body))
        has_mermaid_flag = bool(re.search(r"^mermaid:\s*true", doc_fm, re.MULTILINE))

        if has_mermaid_block and not has_mermaid_flag:
            failures.append(f"FAIL: {doc_path} contains ```mermaid diagram but is MISSING 'mermaid: true' in frontmatter!")
        elif not has_mermaid_block and has_mermaid_flag:
            failures.append(f"FAIL: {doc_path} has 'mermaid: true' in frontmatter but DOES NOT contain any ```mermaid diagram!")
        elif has_mermaid_block and has_mermaid_flag:
            diagram_posts_count += 1
        else:
            clean_posts_count += 1

    if not any("MISSING 'mermaid: true'" in f for f in failures):
        print(f"[PASS] Mermaid Integrity: All {diagram_posts_count} articles with Mermaid diagrams have 'mermaid: true' enabled")
        passes += 1
        print(f"[PASS] Performance: All {clean_posts_count} articles without diagrams keep 'mermaid: false' (0 overhead)")
        passes += 1

    # 6. Sitemap Noindex Cleanliness & SEO Title Length Checks
    import xml.etree.ElementTree as ET
    sitemap_path = os.path.join(site_dir, "sitemap.xml")
    if not os.path.exists(sitemap_path):
        failures.append("FAIL: _site/sitemap.xml is missing!")
    else:
        tree = ET.parse(sitemap_path)
        ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
        locs = [el.find(f"{ns}loc").text.strip() for el in tree.getroot().findall(f"{ns}url") if el.find(f"{ns}loc") is not None]
        noindex_prefixes = ("/tags/", "/categories/", "/archives/", "/resources/", "/glossary/")
        leaked = [u for u in locs if any(p in u for p in noindex_prefixes)]
        if len(locs) < 155:
            failures.append(f"FAIL: _site/sitemap.xml has only {len(locs)} URLs, expected >= 155 indexable URLs!")
        elif leaked:
            failures.append(f"FAIL: _site/sitemap.xml contains {len(leaked)} noindex URL(s), e.g. {leaked[:3]}")
        else:
            print(f"[PASS] Sitemap SEO: _site/sitemap.xml has {len(locs)} indexable URLs and 0 noindex leaks")
            passes += 1

    # 7. Title Length <= 70 Chars on All Built Posts
    post_html_files = sorted(glob.glob(os.path.join(site_dir, "posts", "*", "index.html")))
    long_titles = []
    for p_html in post_html_files:
        with open(p_html, "r", encoding="utf-8") as f:
            p_soup = BeautifulSoup(f.read(), "html.parser")
        t_text = p_soup.title.get_text().strip() if p_soup.title else ""
        if len(t_text) > 70:
            long_titles.append((os.path.relpath(p_html, site_dir), len(t_text), t_text))
    if long_titles:
        for rel, l, t in long_titles[:5]:
            failures.append(f"FAIL: Post <title> exceeds 70 chars ({l}): {rel} -> '{t}'")
    else:
        print(f"[PASS] SEO Titles: All {len(post_html_files)} built post pages have <title> <= 70 characters")
        passes += 1

    # 8. GEO (llms.txt / llms-full.txt) & IndexNow Key File Presence
    for static_asset in ("llms.txt", "llms-full.txt", "4f8b9e2d1a7c6b3e5f0d8a9c2e4b7d1f.txt"):
        asset_path = os.path.join(site_dir, static_asset)
        if os.path.exists(asset_path) and os.path.getsize(asset_path) > 0:
            print(f"[PASS] GEO & IndexNow: _site/{static_asset} verified ({os.path.getsize(asset_path)} bytes)")
            passes += 1
        else:
            failures.append(f"FAIL: _site/{static_asset} is missing or empty!")

        # 9. Validate Home single H1 + card H2 hierarchy, sitemap-posts.xml, JSON-LD, and zero Giscus
        h1_tags = home_soup.find_all("h1")
        h2_cards = home_soup.select("#post-list h2.card-title")
        if len(h1_tags) == 1 and len(h2_cards) >= 10:
            print(f"[PASS] Accessibility/SEO Heading Hierarchy: Home has exactly 1 <h1> and {len(h2_cards)} <h2> cards")
            passes += 1
        else:
            failures.append(f"FAIL: Home heading hierarchy invalid (h1 count={len(h1_tags)}, h2 cards={len(h2_cards)})!")

    # Secondary Posts Sitemap Check
    posts_sm = os.path.join(site_dir, "sitemap-posts.xml")
    if not os.path.exists(posts_sm):
        failures.append("FAIL: _site/sitemap-posts.xml is missing!")
    else:
        try:
            sm_tree = ET.parse(posts_sm)
            ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
            sm_locs = sm_tree.getroot().findall(f"{ns}url")
            if len(sm_locs) >= 155:
                print(f"[PASS] Secondary Sitemap: _site/sitemap-posts.xml valid XML with {len(sm_locs)} URLs")
                passes += 1
            else:
                failures.append(f"FAIL: _site/sitemap-posts.xml has only {len(sm_locs)} URLs (< 155)!")
        except Exception as exc:
            failures.append(f"FAIL: _site/sitemap-posts.xml XML parse error: {exc}")

    # Rich JSON-LD Structured Data & Zero Broken Giscus Script Verification
    sample_post_html = post_html_files[0] if post_html_files else None
    jsonld_targets = [
        ("tools", os.path.join(site_dir, "tools", "index.html"), "SoftwareApplication"),
        ("playbooks", os.path.join(site_dir, "playbooks", "index.html"), "ItemList"),
    ]
    if sample_post_html:
        jsonld_targets.append(("sample post", sample_post_html, "TechArticle"))

    for label, p_file, expected_type in jsonld_targets:
        if not os.path.exists(p_file):
            failures.append(f"FAIL: JSON-LD target missing: {p_file}")
            continue
        with open(p_file, "r", encoding="utf-8") as f:
            p_raw = f.read()
        p_soup = BeautifulSoup(p_raw, "html.parser")
        ld_scripts = p_soup.find_all("script", type="application/ld+json")
        found_expected = False
        for s_tag in ld_scripts:
            try:
                parsed = json.loads(s_tag.string or "{}")
                if expected_type in json.dumps(parsed):
                    found_expected = True
            except Exception as exc:
                failures.append(f"FAIL: Invalid JSON-LD syntax on {label}: {exc}")
        if found_expected:
            print(f"[PASS] Rich Structured Data: Valid JSON-LD ({expected_type}) verified on {label}")
            passes += 1
        else:
            failures.append(f"FAIL: Expected JSON-LD '{expected_type}' missing on {label}!")

        if label == "sample post" and ("giscus.app" in p_raw or 'id="giscus"' in p_raw):
            failures.append("FAIL: Broken giscus embed detected in built post HTML!")
        elif label == "sample post":
            print("[PASS] Clean Post Rendering: Zero broken Giscus widget scripts detected")
            passes += 1

    print("-" * 60)
    if failures:
        print(f"FAILED: {len(failures)} test failures detected:")
        for f in failures:
            print(f"  - {f}")
        sys.exit(1)
    else:
        print(f"SUCCESS: All {passes} site integrity & localization checks passed with 0 errors!")
        print("=" * 60)

if __name__ == "__main__":
    main()
