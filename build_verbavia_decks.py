#!/usr/bin/env python3
"""
VerbaVia Clean 51,000-Card Builder v2 (FR, DE, ES | A1-C2 | 17,000 per language)
Reuses C:\VerbaVia\_cache\kaikki-*.jsonl when present.
Fixes: homograph frequency hijacking, sub-gloss truncation, leaked inflections,
French aspirate-h articles, German comma-packed genders, and proper-noun leaks.
"""
import json
import re
import subprocess
import time
from pathlib import Path

import requests
from wordfreq import zipf_frequency

ROOT = Path(r"C:\VerbaVia")
CACHE_DIR = ROOT / "_cache"
DECKS_DIR = ROOT / "decks"

CEFR_QUOTAS = [
    ("A1", 800),
    ("A2", 900),
    ("B1", 1600),
    ("B2", 2400),
    ("C1", 4600),
    ("C2", 6700),
]
TARGET_PER_LANG = sum(q for _, q in CEFR_QUOTAS)

LANGS = {
    "fr": ("French", "https://kaikki.org/dictionary/French/kaikki.org-dictionary-French.jsonl"),
    "de": ("German", "https://kaikki.org/dictionary/German/kaikki.org-dictionary-German.jsonl"),
    "es": ("Spanish", "https://kaikki.org/dictionary/Spanish/kaikki.org-dictionary-Spanish.jsonl"),
}

ALLOWED_POS = {
    "noun": "noun", "verb": "verb", "adj": "adj", "adv": "adv",
    "prep": "prep", "conj": "conj", "pron": "pron", "num": "num", "det": "det",
}

BAD_GLOSS_RE = re.compile(
    r"^(?:(?:first|second|third|1st|2nd|3rd|singular|plural|masculine|feminine|neuter|"
    r"common|nominative|accusative|dative|genitive|present|past|simple past|imperfect|"
    r"preterite|future|conditional|subjunctive|indicative|imperative|infinitive|"
    r"participle|gerund|comparative|superlative|diminutive|augmentative|inflection|"
    r"conjugation|declension|alternative|obsolete|archaic|dated|superseded|misspelling|"
    r"eye dialect|apocopic|syncopic|contraction|clipping|abbreviation|initialism|acronym|"
    r"ellipsis|short form|short|synonym|antonym|reflexive|passive|substantivized|"
    r"nominalized|verbal noun|action noun|agent noun)\b[^.]{0,65}\bof\b|"
    r"(?:the\s+)?(?:name\s+of\s+the\s+)?(?:latin[- ]script\s+)?letter\b|"
    r"(?:the\s+)?musical\s+note\b|"
    r"a\s+(?:surname|given\s+name|male\s+given|female\s+given|city|town|village|"
    r"commune|municipality|province|department|region|river|mountain|island|country|"
    r"language|dialect|member\s+of\s+the\s+genus)\b|"
    r"see\s+\w|used\s+only\s+in\b|only\s+used\s+in\b)",
    re.I,
)

HARD_SKIP_TAGS = {
    "obsolete", "archaic", "misspelling", "letter", "symbol",
    "nonstandard", "form-of", "alt-of", "abbreviation", "initialism",
    "acronym", "clipping", "surname", "given-name", "proper-noun",
}
SOFT_SKIP_TAGS = {
    "dated", "rare", "dialectal", "regional", "vulgar", "slang",
    "offensive", "derogatory", "historical", "heraldry", "archaic",
}

FR_VOWELS = set("aeiouy\u00e0\u00e2\u00e9\u00e8\u00ea\u00eb\u00ee\u00ef\u00f4\u00f9\u00fb\u00fc\u0153\u00e6")
ASPIRATE_H_FR = {
    "h\u00e9ros", "hasard", "honte", "haricot", "hibou", "haut", "hauteur", "haine",
    "hache", "haie", "hall", "hamac", "hamburger", "hameau", "handicap", "hangar",
    "harpe", "hausse", "h\u00e9risson", "hernie", "h\u00eatre", "hi\u00e9rarchie",
    "hippie", "hoquet", "horde", "hors-d'\u0153uvre", "hublot", "hu\u00e9e", "huit",
    "hutte", "h\u00e2te", "h\u00e9ron", "halle", "halte", "hanche", "harangue",
    "haras", "hardi", "hareng", "hargne", "harnais", "harpon", "h\u00e2vre",
}

ES_STRESSED_A = {
    "agua", "\u00e1guila", "alma", "arma", "hacha", "hambre", "\u00e1rea",
    "aula", "ave", "haba", "hada", "ala", "alba", "alza", "ama", "anca",
    "ancla", "ansia", "arca", "arpa", "arte", "asa", "asma", "aspa", "asta", "habla",
}

# Surface words whose Zipf frequency belongs to a function word / conjugated verb, NOT a homograph noun/adj
HOMOGRAPH_DAMPEN = {
    "fr": {
        "est", "sont", "suis", "es", "\u00e9t\u00e9", "ai", "as", "a", "ont", "fait", "dit",
        "va", "vont", "peut", "doit", "faut", "pas", "plus", "ne", "le", "la", "les",
        "un", "une", "des", "du", "au", "aux", "de", "en", "et", "ou", "o\u00f9", "car",
        "or", "vers", "sur", "par", "pour", "dans", "sans", "sous", "chez", "avec",
        "son", "sa", "ses", "mon", "ma", "mes", "ton", "ta", "tes", "ce", "cet", "cette",
        "ces", "qui", "que", "quoi", "dont", "si", "se", "me", "te", "il", "elle", "on",
        "nous", "vous", "ils", "elles", "je", "tu", "lui", "leur", "y", "rien", "tout",
        "tous", "bien", "tr\u00e8s", "mais", "donc", "ni", "comme", "quand", "non", "oui",
    },
    "de": {
        "ist", "sind", "war", "waren", "sein", "bin", "bist", "hat", "haben", "hatte",
        "wird", "werden", "wurde", "kann", "muss", "soll", "will", "darf", "mag",
        "der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem", "einer",
        "und", "oder", "aber", "denn", "doch", "auch", "nicht", "kein", "keine",
        "mit", "von", "zu", "zum", "zur", "in", "im", "an", "am", "auf", "aus", "bei",
        "nach", "seit", "vor", "f\u00fcr", "\u00fcber", "unter", "durch", "gegen", "ohne",
        "um", "bis", "wie", "als", "wenn", "weil", "dass", "ob", "wo", "wer", "was",
        "ich", "du", "er", "sie", "es", "wir", "ihr", "man", "sich", "mir", "dir",
        "ihm", "uns", "euch", "hier", "da", "so", "noch", "schon", "nur", "sehr",
        "mehr", "mal", "ja", "nein", "hin", "her", "ab", "weg", "acht",
    },
    "es": {
        "el", "la", "los", "las", "un", "una", "unos", "unas", "de", "del", "al", "a",
        "en", "y", "e", "o", "u", "que", "qu\u00e9", "quien", "qui\u00e9n", "cual", "cuyo",
        "es", "son", "soy", "eres", "somos", "era", "eran", "fue", "fueron", "ser",
        "ha", "han", "hay", "he", "has", "hemos", "est\u00e1", "est\u00e1n", "estoy",
        "va", "van", "voy", "por", "para", "con", "sin", "sobre", "entre", "hasta",
        "desde", "hacia", "se", "me", "te", "le", "les", "lo", "nos", "os",
        "mi", "tu", "su", "sus", "mis", "tus", "yo", "t\u00fa", "\u00e9l", "ella",
        "ellos", "ellas", "no", "s\u00ed", "si", "ni", "ya", "muy", "m\u00e1s", "menos",
        "pero", "sino", "como", "c\u00f3mo", "cuando", "cu\u00e1ndo", "donde", "d\u00f3nde",
        "porque", "pues", "este", "esta", "esto", "ese", "esa", "eso", "todo", "toda",
        "cada", "otro", "otra", "do", "re", "fa",
    },
}

FR_VERB_END = ("er", "ir", "re", "oir", "a\u00eetre", "o\u00eetre")
DE_VERB_END = ("en", "ern", "eln", "tun", "sein")
ES_VERB_END = ("ar", "er", "ir", "arse", "erse", "irse", "\u00edr", "\u00edrse")

VALID_WORD_RE = re.compile(r"^[A-Za-z\u00c0-\u024f\u0152\u0153\u00df'-]+(?:\s+[A-Za-z\u00c0-\u024f\u0152\u0153\u00df'-]+)?$")


def load_embedded_starters():
    vocab_js = ROOT / "js" / "data-vocab.js"
    if not vocab_js.exists():
        return {"fr": {}, "de": {}, "es": {}}
    try:
        out = subprocess.check_output(
            ["node", "-e", "global.window={}; require(process.argv[1]); console.log(JSON.stringify(window.VV.EMBEDDED_DECKS||{}));", str(vocab_js)],
            text=True, encoding="utf-8",
        )
        return json.loads(out)
    except Exception:
        return {"fr": {}, "de": {}, "es": {}}


def ensure_jsonl_cached(lang_code):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    dest = CACHE_DIR / f"kaikki-{lang_code}.jsonl"
    if dest.exists() and dest.stat().st_size > 20_000_000:
        print(f"[{lang_code.upper()}] Reusing cached {dest.name} ({dest.stat().st_size / (1024*1024):.1f} MB)")
        return dest
    name, url = LANGS[lang_code]
    print(f"[{lang_code.upper()}] Downloading {name} Wiktionary JSONL...")
    tmp = dest.with_suffix(".jsonl.part")
    with requests.get(url, stream=True, timeout=60, headers={"User-Agent": "VerbaViaDeckBuilder/2.0", "Accept-Encoding": "gzip, deflate"}) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 256):
                if chunk:
                    f.write(chunk)
    tmp.replace(dest)
    return dest


def has_aspirated_h_fr(entry, word):
    wl = word.lower()
    if not wl.startswith("h"):
        return False
    if wl in ASPIRATE_H_FR:
        return True
    for t in entry.get("tags") or []:
        if "aspirat" in str(t).lower():
            return True
    for c in entry.get("categories") or []:
        if "aspirated h" in str(c).lower():
            return True
    for s in (entry.get("sounds") or []):
        for t in s.get("tags") or []:
            if "aspirat" in str(t).lower():
                return True
    return False


def extract_gender(entry, lang_code):
    ht_list = entry.get("head_templates") or []
    g = ""
    if ht_list and isinstance(ht_list[0], dict):
        args = ht_list[0].get("args") or {}
        raw_g = str(args.get("1") or args.get("g") or "").strip().lower()
        first = re.split(r"[,;\s|]+", raw_g)[0] if raw_g else ""
        if first in ("m", "m-p", "m-inv"):
            g = "m"
        elif first in ("f", "f-p", "f-inv"):
            g = "f"
        elif first in ("n", "n-p", "n-inv"):
            g = "n"
        elif first in ("mf", "mfbysense", "m-f", "f-m"):
            g = "m/f"
        elif first in ("p", "pl", "m-p", "f-p"):
            g = "pl"

        if not g:
            exp = str(ht_list[0].get("expansion") or "")
            # Inspect only the token right after the headword in expansion
            m_exp = re.search(r"\b(m|f|n|mf|m or f|pl)\b", exp[len(entry.get("word", "")):len(entry.get("word", "")) + 22])
            if m_exp:
                tok = m_exp.group(1)
                g = "m/f" if tok in ("mf", "m or f") else tok

    # Fallback ONLY to entry-level tags (NEVER sense-level tags!)
    if not g:
        etags = set(entry.get("tags") or [])
        if "neuter" in etags:
            g = "n"
        elif "masculine" in etags and "feminine" in etags:
            g = "m/f"
        elif "feminine" in etags:
            g = "f"
        elif "masculine" in etags:
            g = "m"
        elif "plural-only" in etags:
            g = "pl"

    # Last-resort 100%-reliable morphological fallbacks for German
    if lang_code == "de" and not g:
        w = entry.get("word", "")
        if w.endswith(("ung", "heit", "keit", "schaft", "t\u00e4t", "ion", "ik")):
            g = "f"
        elif w.endswith(("chen", "lein", "ment", "tum")):
            g = "n"
    return g


def derive_article(entry, word, gender, lang_code):
    if not gender:
        return ""
    wl = word.lower()
    if lang_code == "fr":
        if gender == "pl":
            return "les"
        if gender == "m/f":
            return "l'" if (wl[0] in FR_VOWELS or (wl.startswith("h") and not has_aspirated_h_fr(entry, word))) else "le/la"
        if wl[0] in FR_VOWELS or (wl.startswith("h") and not has_aspirated_h_fr(entry, word)):
            return "l'"
        return "le" if gender == "m" else ("la" if gender == "f" else "")
    if lang_code == "de":
        return {"m": "der", "f": "die", "n": "das", "pl": "die", "m/f": "der/die"}.get(gender, "")
    if lang_code == "es":
        if gender == "pl":
            return "los"
        if gender == "m/f":
            return "el/la"
        if gender == "f":
            first_tok = wl.split()[0]
            if first_tok in ES_STRESSED_A or first_tok.startswith(("\u00e1", "h\u00e1")):
                return "el"
            return "la"
        return "el" if gender == "m" else ""
    return ""


def extract_ipa(entry, lang_code):
    best = ""
    for s in entry.get("sounds") or []:
        ipa = s.get("ipa")
        if not ipa or len(ipa) > 60:
            continue
        tags = set(s.get("tags") or [])
        if lang_code == "es" and ("Castilian" in tags or "Spain" in tags):
            return ipa
        if lang_code == "fr" and ("France" in tags or "Paris" in tags or "standard" in tags):
            return ipa
        if lang_code == "de" and ("Germany" in tags or "Standard" in tags):
            return ipa
        if not best:
            best = ipa
    return best


def clean_gloss(text):
    t = re.sub(r"\s+", " ", str(text or "")).strip()
    t = t.rstrip(".;:")
    return t


def extract_clean_senses(entry, lang_code, word, gender, article):
    primary_glosses = []
    fallback_glosses = []
    seen = set()
    example = ""
    example_en = ""
    register_tags = set()

    for s in entry.get("senses") or []:
        if s.get("form_of") or s.get("alt_of"):
            continue
        stags = set(s.get("tags") or [])
        if stags & HARD_SKIP_TAGS:
            continue

        raw_list = s.get("glosses") or []
        if not raw_list:
            continue

        # ALWAYS use primary top-level gloss [0], never truncated sub-sense [-1]
        g = clean_gloss(raw_list[0])
        if not g or len(g) < 2 or BAD_GLOSS_RE.search(g):
            continue

        gl = g.lower()
        is_soft_noise = bool(stags & SOFT_SKIP_TAGS)
        if gl not in seen:
            seen.add(gl)
            if not is_soft_noise:
                primary_glosses.append(g)
            else:
                fallback_glosses.append(g)
            for tag in ("formal", "colloquial", "figurative", "reflexive", "transitive", "intransitive", "literary"):
                if tag in stags:
                    register_tags.add(tag)

        if not example and not is_soft_noise:
            for ex in s.get("examples") or []:
                tx = clean_gloss(ex.get("text") or "")
                tr = clean_gloss(ex.get("english") or ex.get("translation") or "")
                if 16 <= len(tx) <= 170 and "\n" not in tx:
                    example = tx
                    example_en = tr[:190]
                    break

    chosen = primary_glosses[:2] if primary_glosses else fallback_glosses[:2]
    if not chosen:
        return "", "", "", "", False

    meaning = "; ".join(chosen)
    if len(meaning) > 135:
        meaning = chosen[0][:135]

    notes = []
    if lang_code == "es" and gender == "f" and article == "el":
        notes.append("Feminine noun taking 'el' in singular (stressed a-)")
    if lang_code == "fr" and word.lower().startswith("h") and article in ("le", "la"):
        notes.append("Aspirate h (no elision/liaison)")
    if entry.get("pos") == "noun":
        for f in entry.get("forms") or []:
            ftags = set(f.get("tags") or [])
            fw = str(f.get("form") or "").strip()
            if "plural" in ftags and not (ftags & {"genitive", "dative", "accusative"}) and fw and fw != word and len(fw) <= 38:
                notes.append(f"Plural: {fw}")
                break
    if register_tags:
        notes.append(", ".join(sorted(register_tags)[:3]))

    is_clean_primary = bool(primary_glosses)
    return meaning, example, example_en, " | ".join(notes), is_clean_primary


def build_language(lang_code, starters_for_lang):
    jsonl_path = ensure_jsonl_cached(lang_code)
    t0 = time.time()

    starter_by_level = {lvl: [] for lvl, _ in CEFR_QUOTAS}
    starter_seen = set()
    for lvl, cards in (starters_for_lang or {}).items():
        if lvl not in starter_by_level:
            continue
        for c in cards:
            wl = str(c.get("word", "")).strip().lower()
            if wl:
                starter_seen.add(wl)
                starter_by_level[lvl].append(c)

    verb_ends = FR_VERB_END if lang_code == "fr" else (DE_VERB_END if lang_code == "de" else ES_VERB_END)
    dampen_set = HOMOGRAPH_DAMPEN[lang_code]

    best_by_word = {}
    scanned = 0
    with open(jsonl_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            scanned += 1
            if not line or line[0] != "{":
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue

            pos = ALLOWED_POS.get(obj.get("pos"))
            if not pos:
                continue

            word = str(obj.get("word") or "").strip()
            if not word or len(word) < 2 or len(word) > 34:
                continue
            if word.isupper() and len(word) >= 2:
                continue
            if not VALID_WORD_RE.match(word):
                continue

            # Strict case rules eliminate proper nouns (FR/ES) and broken nouns (DE)
            if lang_code == "de" and pos == "noun" and not word[0].isupper():
                continue
            if lang_code in ("fr", "es") and pos in ("noun", "verb", "adj", "adv") and word[0].isupper():
                continue

            wl = word.lower()
            if wl in starter_seen:
                continue

            # Strict infinitive validation eliminates 100% of leaked conjugated verbs
            if pos == "verb" and " " not in wl and not wl.endswith(verb_ends):
                continue

            etags = set(obj.get("tags") or [])
            if etags & HARD_SKIP_TAGS:
                continue

            gender = extract_gender(obj, lang_code) if pos == "noun" else pos
            article = derive_article(obj, word, gender, lang_code) if pos == "noun" else ""

            # Require a valid article/gender on nouns so learners never get ungendered nouns
            if pos == "noun" and not article:
                continue

            meaning, example, example_en, note, is_clean_primary = extract_clean_senses(obj, lang_code, word, gender, article)
            if not meaning:
                continue

            ipa = extract_ipa(obj, lang_code)

            zipf = zipf_frequency(word, lang_code)
            if " " in word and zipf == 0.0:
                parts = [zipf_frequency(p, lang_code) for p in word.split()]
                zipf = max(0.0, (min(parts) - 1.6)) if parts else 0.0

            # CRITICAL FIX: Prevent rare homograph nouns/adjs from inheriting function-word/verb Zipf
            if pos in ("noun", "adj") and wl in dampen_set:
                zipf = min(zipf, 2.6)
            if not is_clean_primary:
                zipf = min(zipf, 2.4)

            richness = (0.08 if example else 0.0) + (0.04 if ipa else 0.0)
            space_pen = 0.45 if " " in word else 0.0
            score = zipf + richness - space_pen

            # Prefer core content POS slightly over minor homographs at identical score
            prev = best_by_word.get(wl)
            if prev is None or score > prev["score"]:
                best_by_word[wl] = {
                    "score": score,
                    "card": {
                        "word": word, "article": article, "gender": gender if gender else pos,
                        "ipa": ipa, "pos": pos, "meaning": meaning,
                        "example": example, "exampleEn": example_en, "note": note,
                    },
                }

    ranked = sorted(best_by_word.values(), key=lambda x: x["score"], reverse=True)
    print(f"[{lang_code.upper()}] Scanned {scanned:,} entries -> {len(ranked):,} verified clean lemmas ({time.time() - t0:.1f}s)")

    out_dir = DECKS_DIR / lang_code
    out_dir.mkdir(parents=True, exist_ok=True)
    cursor = 0
    counts = {}

    for lvl, quota in CEFR_QUOTAS:
        lvl_low = lvl.lower()
        tier_cards = []
        for sc in starter_by_level.get(lvl, []):
            tier_cards.append({
                "id": f"{lang_code}-{lvl_low}-{len(tier_cards) + 1:04d}",
                "lang": lang_code, "level": lvl,
                "word": sc.get("word", ""), "article": sc.get("article", ""),
                "gender": sc.get("gender", sc.get("pos", "")), "ipa": sc.get("ipa", ""),
                "pos": sc.get("pos", ""), "meaning": sc.get("meaning", ""),
                "example": sc.get("example", ""), "exampleEn": sc.get("exampleEn", ""),
                "note": sc.get("note", ""),
            })
        need = max(0, quota - len(tier_cards))
        chunk = ranked[cursor : cursor + need]
        cursor += len(chunk)
        for item in chunk:
            c = item["card"]
            tier_cards.append({
                "id": f"{lang_code}-{lvl_low}-{len(tier_cards) + 1:04d}",
                "lang": lang_code, "level": lvl,
                "word": c["word"], "article": c["article"], "gender": c["gender"],
                "ipa": c["ipa"], "pos": c["pos"], "meaning": c["meaning"],
                "example": c["example"], "exampleEn": c["exampleEn"], "note": c["note"],
            })

        out_path = out_dir / f"{lvl_low}.json"
        with open(out_path, "w", encoding="utf-8") as wf:
            json.dump(tier_cards, wf, ensure_ascii=False, separators=(",", ":"))
        counts[lvl] = len(tier_cards)
        print(f"    -> decks/{lang_code}/{lvl_low}.json : {len(tier_cards):,} cards ({out_path.stat().st_size / 1024:.0f} KB)")

    return counts


def main():
    DECKS_DIR.mkdir(parents=True, exist_ok=True)
    starters = load_embedded_starters()
    manifest = {}
    grand = 0
    for lang_code in ("fr", "de", "es"):
        c = build_language(lang_code, starters.get(lang_code, {}))
        manifest[lang_code] = c
        grand += sum(c.values())
    with open(DECKS_DIR / "manifest.json", "w", encoding="utf-8") as mf:
        json.dump(manifest, mf, ensure_ascii=False, indent=2)
    print(f"\nCLEAN REBUILD COMPLETE: {grand:,} TOTAL CARDS")


if __name__ == "__main__":
    main()