#!/usr/bin/env python3
"""
In-place audit & repair for function-word homograph hijacks (e.g. FR 'pendant' ADJ -> PREP 'during').
Preserves exact card IDs across all 18 decks so existing mastery & Supabase sync never shift.
"""
import json
import re
from pathlib import Path

ROOT = Path(r"C:\VerbaVia")
DECKS_DIR = ROOT / "decks"
CACHE_DIR = ROOT / "_cache"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261225homographs"

# Core prepositions / conjunctions / adverbs that must NEVER be hijacked by an adj/noun homograph
CORE_FUNCTION_WORDS = {
    "fr": {
        "pendant": ("prep",),
        "durant": ("prep",),
        "devant": ("prep", "adv"),
        "derri\u00e8re": ("prep", "adv"),
        "avant": ("prep", "adv"),
        "apr\u00e8s": ("prep", "adv"),
        "contre": ("prep",),
        "entre": ("prep",),
        "envers": ("prep",),
        "vers": ("prep",),
        "sur": ("prep",),
        "sous": ("prep",),
        "sans": ("prep",),
        "dans": ("prep",),
        "chez": ("prep",),
        "par": ("prep",),
        "pour": ("prep",),
        "selon": ("prep",),
        "parmi": ("prep",),
        "malgr\u00e9": ("prep",),
        "depuis": ("prep", "adv"),
        "hors": ("prep", "adv"),
        "car": ("conj",),
        "donc": ("conj", "adv"),
        "mais": ("conj",),
        "puis": ("adv", "conj"),
        "alors": ("adv", "conj"),
        "pourtant": ("adv", "conj"),
        "cependant": ("adv", "conj"),
        "toutefois": ("adv", "conj"),
        "n\u00e9anmoins": ("adv", "conj"),
        "sinon": ("conj", "adv"),
        "quoique": ("conj",),
        "lorsque": ("conj",),
        "puisque": ("conj",),
        "comme": ("conj", "adv"),
        "quand": ("conj", "adv"),
        "encore": ("adv",),
        "toujours": ("adv",),
        "jamais": ("adv",),
        "souvent": ("adv",),
        "aussi": ("adv", "conj"),
        "ensuite": ("adv",),
        "bien": ("adv",),
        "mal": ("adv",),
        "peu": ("adv",),
        "tr\u00e8s": ("adv",),
        "trop": ("adv",),
        "assez": ("adv",),
        "beaucoup": ("adv",),
    },
    "es": {
        "ante": ("prep",),
        "bajo": ("prep",),
        "contra": ("prep",),
        "desde": ("prep",),
        "durante": ("prep",),
        "entre": ("prep",),
        "hacia": ("prep",),
        "hasta": ("prep",),
        "mediante": ("prep",),
        "para": ("prep",),
        "por": ("prep",),
        "seg\u00fan": ("prep",),
        "sin": ("prep",),
        "sobre": ("prep",),
        "tras": ("prep",),
        "salvo": ("prep",),
        "excepto": ("prep",),
        "aunque": ("conj",),
        "mientras": ("conj", "adv"),
        "pero": ("conj",),
        "sino": ("conj",),
        "porque": ("conj",),
        "pues": ("conj", "adv"),
        "como": ("conj", "adv"),
        "cuando": ("conj", "adv"),
        "donde": ("adv", "conj"),
        "incluso": ("adv",),
        "adem\u00e1s": ("adv",),
        "siempre": ("adv",),
        "nunca": ("adv",),
        "todav\u00eda": ("adv",),
        "a\u00fan": ("adv",),
        "tambi\u00e9n": ("adv",),
        "tampoco": ("adv",),
        "luego": ("adv", "conj"),
        "despu\u00e9s": ("adv",),
        "antes": ("adv",),
        "ahora": ("adv",),
        "entonces": ("adv",),
        "muy": ("adv",),
        "bien": ("adv",),
        "mal": ("adv",),
    },
    "de": {
        "w\u00e4hrend": ("prep", "conj"),
        "trotz": ("prep",),
        "wegen": ("prep",),
        "statt": ("prep",),
        "anstatt": ("prep",),
        "gegen": ("prep",),
        "ohne": ("prep",),
        "durch": ("prep",),
        "f\u00fcr": ("prep",),
        "aus": ("prep",),
        "au\u00dfer": ("prep",),
        "bei": ("prep",),
        "mit": ("prep",),
        "nach": ("prep",),
        "seit": ("prep",),
        "von": ("prep",),
        "zu": ("prep",),
        "auf": ("prep",),
        "hinter": ("prep",),
        "neben": ("prep",),
        "\u00fcber": ("prep",),
        "unter": ("prep",),
        "vor": ("prep",),
        "zwischen": ("prep",),
        "bis": ("prep", "conj"),
        "entlang": ("prep",),
        "innerhalb": ("prep",),
        "au\u00dferhalb": ("prep",),
        "weil": ("conj",),
        "dass": ("conj",),
        "obwohl": ("conj",),
        "wenn": ("conj",),
        "als": ("conj",),
        "bevor": ("conj",),
        "nachdem": ("conj",),
        "sobald": ("conj",),
        "solange": ("conj",),
        "damit": ("conj", "adv"),
        "sodass": ("conj",),
        "falls": ("conj",),
        "indem": ("conj",),
        "wobei": ("conj",),
        "sondern": ("conj",),
        "denn": ("conj",),
        "aber": ("conj",),
        "oder": ("conj",),
        "jedoch": ("adv", "conj"),
        "allerdings": ("adv",),
        "trotzdem": ("adv",),
        "deshalb": ("adv",),
        "deswegen": ("adv",),
        "au\u00dferdem": ("adv",),
        "dennoch": ("adv",),
        "zwar": ("adv",),
        "leider": ("adv",),
        "sofort": ("adv",),
    },
}

HARD_SKIP_TAGS = {"obsolete", "archaic", "misspelling", "form-of", "alt-of", "dated", "dialectal", "rare"}
BAD_GLOSS_RE = re.compile(r"^(?:alternative|obsolete|archaic|misspelling|inflection|plural|feminine|masculine)\b.*\bof\b", re.I)


def clean_text(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().rstrip(".;:")


def extract_entry(obj, lang):
    glosses = []
    seen = set()
    example = ""
    example_en = ""
    for s in obj.get("senses") or []:
        if s.get("form_of") or s.get("alt_of"):
            continue
        stags = set(s.get("tags") or [])
        if stags & HARD_SKIP_TAGS:
            continue
        raw = s.get("glosses") or []
        if not raw:
            continue
        g = clean_text(raw[0])
        if not g or len(g) < 2 or BAD_GLOSS_RE.search(g):
            continue
        gl = g.lower()
        if gl not in seen and len(glosses) < 2:
            seen.add(gl)
            glosses.append(g)
        if not example:
            for ex in s.get("examples") or []:
                tx = clean_text(ex.get("text") or "")
                tr = clean_text(ex.get("english") or ex.get("translation") or "")
                if 12 <= len(tx) <= 170 and "\n" not in tx:
                    example = tx
                    example_en = tr[:190]
                    break
    if not glosses:
        return None
    meaning = "; ".join(glosses)
    if len(meaning) > 135:
        meaning = glosses[0][:135]

    ipa = ""
    for snd in obj.get("sounds") or []:
        val = snd.get("ipa")
        if val and len(val) <= 60:
            ipa = val
            tags = set(snd.get("tags") or [])
            if (lang == "fr" and ("France" in tags or "Paris" in tags)) or \
               (lang == "es" and ("Castilian" in tags or "Spain" in tags)) or \
               (lang == "de" and ("Germany" in tags or "Standard" in tags)):
                break

    return {
        "word": str(obj.get("word") or "").strip(),
        "pos": str(obj.get("pos") or "").strip(),
        "meaning": meaning,
        "ipa": ipa,
        "example": example,
        "exampleEn": example_en,
    }


def load_wiktionary_function_words(lang, targets):
    jsonl = CACHE_DIR / f"kaikki-{lang}.jsonl"
    if not jsonl.exists():
        raise FileNotFoundError(f"Missing cache file {jsonl}")
    found = {}
    with open(jsonl, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if not line or line[0] != "{":
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            w = str(obj.get("word") or "").strip()
            wl = w.lower()
            if wl not in targets:
                continue
            pos = str(obj.get("pos") or "").lower()
            allowed_pos = targets[wl]
            if pos not in allowed_pos:
                continue
            # Prefer lowercase headword for function words
            if w != wl:
                continue
            data = extract_entry(obj, lang)
            if not data:
                continue
            prio = allowed_pos.index(pos)
            prev = found.get(wl)
            if prev is None or prio < prev[0] or (prio == prev[0] and len(data["example"]) > len(prev[1]["example"])):
                found[wl] = (prio, data)
    return {k: v[1] for k, v in found.items()}


def repair_language(lang):
    targets = CORE_FUNCTION_WORDS[lang]
    wikt = load_wiktionary_function_words(lang, targets)
    fixed = []

    for lvl in ("a1", "a2", "b1", "b2", "c1", "c2"):
        fp = DECKS_DIR / lang / f"{lvl}.json"
        if not fp.exists():
            continue
        cards = json.loads(fp.read_text(encoding="utf-8"))
        changed = False

        for c in cards:
            w = str(c.get("word") or "").strip()
            wl = w.lower()
            if wl not in targets or wl not in wikt:
                continue
            allowed_pos = targets[wl]
            cur_pos = str(c.get("pos") or "").lower()
            if cur_pos in allowed_pos:
                continue

            old_desc = f"{c.get('article','')} {w}".strip() + f" ({cur_pos}) = {c.get('meaning','')}"
            rep = wikt[wl]
            old_pos = cur_pos
            old_meaning = str(c.get("meaning") or "").strip()

            c["word"] = rep["word"]
            c["pos"] = rep["pos"]
            c["gender"] = rep["pos"]
            c["article"] = ""
            c["meaning"] = rep["meaning"]
            if rep["ipa"]:
                c["ipa"] = rep["ipa"]
            c["example"] = rep["example"]
            c["exampleEn"] = rep["exampleEn"]
            if old_meaning:
                c["note"] = f"Secondary ({old_pos}): {old_meaning[:70]}"
            else:
                c["note"] = ""

            new_desc = f"{c['word']} ({c['pos']}) = {c['meaning']}"
            fixed.append((lvl.upper(), c["id"], old_desc, new_desc))
            changed = True

        if changed:
            fp.write_text(json.dumps(cards, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    return fixed


def main():
    total_fixed = 0
    for lang in ("fr", "de", "es"):
        fixed = repair_language(lang)
        total_fixed += len(fixed)
        print(f"\n=== {lang.upper()} FUNCTION-WORD REPAIR: {len(fixed)} card(s) fixed in-place ===")
        for lvl, cid, before, after in fixed:
            print(f"  [{cid}] {before}  -->  {after}")

    if total_fixed > 0 and SW_PATH.exists():
        sw = SW_PATH.read_text(encoding="utf-8")
        sw = re.sub(r"const\s+CACHE_VERSION\s*=\s*'[^']+';", f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';", sw)
        SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
        print(f"\n[OK] Bumped sw.js cache version to verbavia-{CACHE_TAG}")
    print(f"\nTOTAL REPAIRED (0 IDs shifted): {total_fixed}")


if __name__ == "__main__":
    main()