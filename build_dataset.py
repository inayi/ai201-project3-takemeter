import csv
import json
import re
from pathlib import Path
from typing import Any

SOURCE_FILE = Path("reddit_ai.txt")
OUTPUT_FILE = Path("reddit_comments_labeled.csv")

LABEL_RULES = {
    "analysis": "Structured reasoning, mechanism, caveats, evidence, or balanced argument.",
    "hot_take": "Sweeping prediction, strong opinion, speculation, or unsupported future claim.",
    "reaction": "Short emotional reaction, agreement, disagreement, sarcasm, or low-information response.",
}

REACT_PATTERNS = [
    r"\blol\b",
    r"\blmao\b",
    r"\bimo\b",
    r"\bi think\b",
    r"\bi feel\b",
    r"\bagree\b",
    r"\bdisagree\b",
    r"\bnice try\b",
    r"\bnope\b",
    r"\bexactly\b",
    r"\bsame\b",
    r"\btrue\b",
    r"\bfair\b",
]

ANALYSIS_STRONG_PATTERNS = [
    r"\bdata\b",
    r"\bevidence\b",
    r"\bbenchmark\b",
    r"\bcontext\b",
    r"\bmechanism\b",
    r"\btradeoff\b",
    r"\bvalidate\b",
    r"\breasoning\b",
    r"\baccording to\b",
    r"\bfor example\b",
    r"\bin other words\b",
]

ANALYSIS_PATTERNS = [
    r"\bbecause\b",
    r"\btherefore\b",
    r"\bhowever\b",
    r"\balthough\b",
    r"\bfor example\b",
    r"\bin other words\b",
    r"\bthe way i see it\b",
    r"\bif .* then\b",
]

HOT_TAKE_PATTERNS = [
    r"\beveryone\b",
    r"\ball\b",
    r"\bnever\b",
    r"\balways\b",
    r"\bwill\b",
    r"\bgoing to\b",
    r"\breplace\b",
    r"\bcollapse\b",
    r"\bdoomed\b",
    r"\bbubble\b",
    r"\bmass layoffs?\b",
    r"\bagi\b",
    r"\bskynet\b",
    r"\bsaturated\b",
    r"\bno chance\b",
    r"\bclearly\b",
]


def decode_all_json(text: str) -> list[Any]:
    decoder = json.JSONDecoder()
    idx = 0
    values = []
    while True:
        while idx < len(text) and text[idx].isspace():
            idx += 1
        if idx >= len(text):
            break
        obj, next_idx = decoder.raw_decode(text, idx)
        values.append(obj)
        idx = next_idx
    return values


def walk_comment_tree(children: list[dict[str, Any]]) -> list[str]:
    comments: list[str] = []
    for child in children:
        if child.get("kind") != "t1":
            continue
        data = child["data"]
        body = data.get("body", "").strip()
        if body and body not in {"[deleted]", "[removed]"}:
            comments.append(body)
        replies = data.get("replies")
        if isinstance(replies, dict):
            comments.extend(walk_comment_tree(replies.get("data", {}).get("children", [])))
    return comments


def extract_comments(source_path: Path) -> list[str]:
    text = source_path.read_text(encoding="utf-8")
    values = decode_all_json(text)
    comments: list[str] = []
    for value in values:
        if not isinstance(value, list):
            continue
        for item in value:
            if item.get("kind") == "Listing":
                comments.extend(walk_comment_tree(item["data"]["children"]))
    deduped = []
    seen = set()
    for comment in comments:
        normalized = " ".join(comment.split())
        if normalized and normalized not in seen:
            seen.add(normalized)
            deduped.append(normalized)
    return deduped


def has_any(patterns: list[str], text: str) -> bool:
    return any(re.search(pattern, text, flags=re.I) for pattern in patterns)


def count_matches(patterns: list[str], text: str) -> int:
    return sum(1 for pattern in patterns if re.search(pattern, text, flags=re.I))


def label_comment(text: str) -> str:
    clean = text.strip()
    words = clean.split()
    word_count = len(words)
    char_count = len(clean)

    reaction_strength = count_matches(REACT_PATTERNS, clean)
    strong_analysis = count_matches(ANALYSIS_STRONG_PATTERNS, clean)
    weak_analysis = count_matches(ANALYSIS_PATTERNS, clean)

    if word_count <= 12 or char_count <= 80:
        if reaction_strength or not strong_analysis:
            return "reaction"

    if strong_analysis >= 1:
        if has_any(HOT_TAKE_PATTERNS, clean) and word_count < 45:
            return "hot_take"
        return "analysis"

    if weak_analysis >= 2 and word_count >= 24:
        if has_any(HOT_TAKE_PATTERNS, clean) and word_count < 45:
            return "hot_take"
        return "analysis"

    if reaction_strength:
        return "reaction"

    if has_any(HOT_TAKE_PATTERNS, clean):
        return "hot_take"

    if word_count >= 45:
        return "analysis"

    return "hot_take"


def main() -> None:
    comments = extract_comments(SOURCE_FILE)
    rows = []
    for comment in comments:
        rows.append({"text": comment, "label": label_comment(comment)})

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["text", "label"])
        writer.writeheader()
        writer.writerows(rows)

    label_counts = {}
    for row in rows:
        label_counts[row["label"]] = label_counts.get(row["label"], 0) + 1

    print(f"saved {len(rows)} rows to {OUTPUT_FILE}")
    print(label_counts)


if __name__ == "__main__":
    main()
