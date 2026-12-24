#!/usr/bin/env python3
"""Forensic quality audit across all 18 VerbaVia JSON decks (FR, DE, ES | A1-C2)."""
import json
import re
from pathlib import Path

ROOT = Path(r"C:\VerbaVia")
DECKS = ROOT / "decks"
REPORT_PATH = ROOT / "_cache" / "audit_report.txt"

INFLECTION_RE = re.compile(
    r"^(?:(?:first|second|third|1st|2nd|3rd|singular|plural|masculine|feminine|neuter|"
    r"nominative|accusative|dative|genitive|present|past|simple past|imperfect|preterite|"
    r"future|conditional|subjunctive|indicative|imperative|participle|gerund|comparative|"
    r"superlative|inflection|conjugation|declension|alternative|obsolete|archaic|dated|"
    r"superseded|misspelling|contraction|clipping|abbreviation|initialism|acronym|ellipsis|"
    r"short form|short|synonym|antonym|diminutive|augmentative)\b[^.]{0,65}\bof\b|"
    r"(?:the\s+)?(?:name\s+of\s+the\s+)?(?:latin[- ]script\s+)?letter\b|"
    r"(?:the\s+)?musical\s+note\b|a\s+(?:surname|given\s+name|male\s+given|female\s+given|"
    r"city|town|village|commune|municipality|river)\b|see\s+\w)",
    re.I,
)

ASPIRATE_H_FR = {
    "h\u00e9ros", "hasard", "honte", "haricot", "hibou", "haut", "hauteur", "haine",
    "hache", "haie", "hall", "hamac", "hamburger", "hameau", "handicap", "hangar",
    "harpe", "hausse", "h\u00e9risson", "hernie", "h\u00eatre", "hi\u00e9rarchie",
    "hoquet", "horde", "hublot", "hu\u00e9e", "hutte",
}

FR_VERB_END = ("er", "ir", "re", "oir", "a\u00eetre", "o\u00eetre")
DE_VERB_END = ("en", "ern", "eln", "tun", "sein")
ES_VERB_END = ("ar", "er", "ir", "arse", "erse", "irse", "\u00edr", "\u00edrse")

HOMOGRAPH_TRAPS = {
    "fr": {"est", "sont", "suis", "es", "\u00e9t\u00e9", "car", "or", "vers", "pas", "fait", "son", "sur", "par", "pour", "dans"},
    "de": {"ist", "sind", "war", "hat", "wird", "kann", "muss", "soll", "aus", "ein", "der", "die", "das", "den", "dem", "acht", "sein"},
    "es": {"el", "la", "los", "las", "es", "son", "era", "fue", "mi", "si", "do", "re", "fa", "como", "para", "sin", "con", "por"},
}

def audit_lang(lang):
    issues = {
        "inflection_or_meta_gloss": [],
        "non_infinitive_verb": [],
        "homograph_hijack_a1_a2": [],
        "missing_noun_article": [],
        "fr_aspirate_h_article": [],
        "wrong_case_or_proper_noun": [],
        "mojibake_or_empty": [],
        "duplicate_words": [],
    }
    seen_words = {}
    total = 0

    for lvl in ("a1", "a2", "b1", "b2", "c1", "c2"):
        fp = DECKS / lang / f"{lvl}.json"
        if not fp.exists():
            continue
        cards = json.loads(fp.read_text(encoding="utf-8"))
        for c in cards:
            total += 1
            w = str(c.get("word") or "").strip()
            wl = w.lower()
            pos = str(c.get("pos") or "").lower()
            art = str(c.get("article") or "").strip()
            m = str(c.get("meaning") or "").strip()
            ref = f"{lvl.upper()} | {art + ' ' if art else ''}{w} ({pos}) -> {m[:65]}"

            if not w or not m or "\ufffd" in w or "\ufffd" in m or "\u00c3" in w or "\u00c3" in m:
                issues["mojibake_or_empty"].append(ref)

            if INFLECTION_RE.search(m):
                issues["inflection_or_meta_gloss"].append(ref)

            if pos == "verb" and " " not in wl:
                ends = FR_VERB_END if lang == "fr" else (DE_VERB_END if lang == "de" else ES_VERB_END)
                if not wl.endswith(ends):
                    issues["non_infinitive_verb"].append(ref)

            if lvl in ("a1", "a2") and pos in ("noun", "adj") and wl in HOMOGRAPH_TRAPS[lang]:
                issues["homograph_hijack_a1_a2"].append(ref)

            if pos == "noun" and not art:
                issues["missing_noun_article"].append(ref)

            if lang == "fr" and pos == "noun" and wl in ASPIRATE_H_FR and art == "l'":
                issues["fr_aspirate_h_article"].append(ref)

            if lang in ("fr", "es") and pos == "noun" and w and w[0].isupper():
                issues["wrong_case_or_proper_noun"].append(ref)
            if lang == "de" and pos == "noun" and w and not w[0].isupper():
                issues["wrong_case_or_proper_noun"].append(ref)

            dup_key = (wl, pos)
            if dup_key in seen_words:
                issues["duplicate_words"].append(f"{ref} [also in {seen_words[dup_key]}]")
            else:
                seen_words[dup_key] = lvl.upper()

    return total, issues

def main():
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    grand_cards = 0
    grand_issues = 0

    for lang in ("fr", "de", "es"):
        total, issues = audit_lang(lang)
        grand_cards += total
        lang_sum = sum(len(v) for v in issues.values())
        grand_issues += lang_sum
        header = f"\n=== {lang.upper()} AUDIT ({total:,} cards | {lang_sum:,} flagged) ==="
        print(header)
        lines.append(header)
        for cat, items in issues.items():
            if not items:
                continue
            summary = f"  - {cat:<28}: {len(items):,}"
            print(summary)
            lines.append(summary)
            for sample in items[:5]:
                print(f"      e.g. {sample}")
            for sample in items[:40]:
                lines.append(f"      {sample}")

    footer = f"\nTOTAL AUDITED: {grand_cards:,} cards | TOTAL FLAGGED: {grand_issues:,}"
    print(footer)
    lines.append(footer)
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Full sample report saved to: {REPORT_PATH}")

if __name__ == "__main__":
    main()