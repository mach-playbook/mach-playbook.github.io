import glob
import os
import re
import sys
from difflib import SequenceMatcher

BANNED_BOILERPLATE_SIGNATURES = [
    "TOPOLOGÍA DE ALTA DISPONIBILIDAD Y RESILIENCIA",
    "middlewareMetricasResiliencia",
    "EnterpriseMACHService",
    "EnterpriseMACHEngine",
    "Edición 20260818",
]


def strip_code_blocks(text: str) -> str:
    return re.sub(r"```.*?```", " ", text, flags=re.DOTALL)


def word_ngrams(words, n=6):
    if len(words) < n:
        return set()
    return {tuple(words[i : i + n]) for i in range(len(words) - n + 1)}


def main():
    files = sorted(glob.glob("_posts/*.md"))
    posts = []

    for f in files:
        content = open(f, encoding="utf-8").read()
        lines = content.splitlines()
        title = ""
        lang = ""
        body_lines = []
        in_meta = False
        fm_done = False
        for l in lines:
            if not fm_done and l.strip() == "---":
                in_meta = not in_meta
                if not in_meta:
                    fm_done = True
                continue
            if in_meta:
                if l.startswith("title:"):
                    title = l.split("title:", 1)[1].strip(" \"'")
                elif l.startswith("lang:"):
                    lang = l.split("lang:", 1)[1].strip(" \"'")
            else:
                body_lines.append(l)

        raw_body = "\n".join(body_lines)
        prose_only = strip_code_blocks(raw_body)
        prose_words = re.findall(r"[a-zA-ZáéíóúüñÁÉÍÓÚÜÑ0-9]{2,}", prose_only.lower())

        paragraphs = []
        for p in prose_only.split("\n\n"):
            norm = re.sub(r"\s+", " ", p).strip().lower()
            if len(norm) >= 120 and not norm.startswith("#") and not norm.startswith("|"):
                paragraphs.append(norm)

        posts.append({
            "file": os.path.basename(f),
            "title": title,
            "lang": lang,
            "body": " ".join(body_lines),
            "raw_body": raw_body,
            "ngrams6": word_ngrams(prose_words, 6),
            "paragraphs": paragraphs,
        })

    print(f"Total posts analyzed: {len(posts)}")
    spanish_posts = [p for p in posts if p["lang"] == "es"]
    english_posts = [p for p in posts if p["lang"] == "en" or not p["lang"]]
    print(f"English posts: {len(english_posts)}")
    print(f"Spanish posts: {len(spanish_posts)}\n")

    failures = []

    # 1. Exact / Near-Duplicate Titles
    title_map = {}
    for p in posts:
        t_lower = p["title"].lower()
        if t_lower in title_map:
            failures.append(f"DUPLICATE TITLE: '{p['title']}' in {title_map[t_lower]} & {p['file']}")
        else:
            title_map[t_lower] = p["file"]

    if not any("DUPLICATE TITLE" in f for f in failures):
        print("OK: No duplicate titles found.")

    # 2. Banned Boilerplate / Fallback Signatures
    for p in posts:
        for sig in BANNED_BOILERPLATE_SIGNATURES:
            if sig in p["raw_body"] or sig in p["title"]:
                failures.append(f"BANNED SIGNATURE '{sig}' found in {p['file']}")

    if not any("BANNED SIGNATURE" in f for f in failures):
        print("OK: Zero banned boilerplate or fallback-engine signatures found.")

    # 3. Identical Long Paragraph Check (>= 120 chars across >= 2 posts)
    para_seen = {}
    for p in posts:
        for para in p["paragraphs"]:
            if para in para_seen and para_seen[para] != p["file"]:
                failures.append(
                    f"IDENTICAL PARAGRAPH ({len(para)} chars) shared between {para_seen[para]} and {p['file']}: '{para[:80]}...'"
                )
            else:
                para_seen[para] = p["file"]

    if not any("IDENTICAL PARAGRAPH" in f for f in failures):
        print("OK: Zero identical long paragraphs shared across posts.")

    # 4. Pairwise 6-gram Containment (>= 12%) & High-Similarity Scan
    for i in range(len(posts)):
        for j in range(i + 1, len(posts)):
            p1, p2 = posts[i], posts[j]
            ng1, ng2 = p1["ngrams6"], p2["ngrams6"]
            if ng1 and ng2:
                shared = len(ng1 & ng2)
                containment = shared / float(min(len(ng1), len(ng2)))
                if containment >= 0.12:
                    failures.append(
                        f"HIGH 6-GRAM CONTAINMENT ({containment*100:.1f}%): {p1['file']} <-> {p2['file']}"
                    )

            words1 = set(p1["body"].lower().split())
            words2 = set(p2["body"].lower().split())
            if words1 and words2:
                jaccard = len(words1 & words2) / float(len(words1 | words2))
                if jaccard > 0.50:
                    ratio = SequenceMatcher(None, p1["body"][:2000], p2["body"][:2000]).ratio()
                    if ratio > 0.65:
                        failures.append(
                            f"HIGH SIMILARITY ({ratio*100:.1f}% / Jaccard {jaccard*100:.1f}%): {p1['file']} <-> {p2['file']}"
                        )

    if failures:
        print(f"\nFAILED: {len(failures)} duplicate/boilerplate issue(s) detected:")
        for err in failures[:25]:
            print(" -", err)
        sys.exit(1)
    else:
        print("OK: No duplicate body content or boilerplate containment (>=12%) across all posts.")


if __name__ == "__main__":
    main()
