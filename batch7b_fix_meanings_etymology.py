#!/usr/bin/env python3
r"""
VerbaVia Batch 7B: Etymology-Ranked Meaning, Gender & POS Hijack Repair (100% ID-Safe)
- Preserves all 51,000 card IDs and words verbatim (0 mastery/sync shifts).
- Ranks multi-etymology Kaikki entries by modern non-rare sense count + examples,
  fixing collisions like FR 'vie' (way -> life), DE 'Tor' (der Tor fool -> das Tor gate/goal),
  and DE 'haben' (auxiliary -> to have).
- Repairs verified cross-POS hijacks (devoir, vif, non, gerade, franco, verso, ejemplar, marcador, al revés, etc.).
- Refreshes mismatched examples when an etymology or POS switches; protects curated starters & function words.
"""
import json
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
DECKS_DIR = ROOT / "decks"
CACHE_DIR = ROOT / "_cache"
VOCAB_JS = ROOT / "js" / "data-vocab.js"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261226b7b"

WORD_FAST_RE = re.compile(r'"word"\s*:\s*"([^"\\]+)"')
SENTENCE_END_RE = re.compile(r"[.!?…»\"']$")

POS_NORM = {
    "adverb": "adv", "conjunction": "conj", "adjective": "adj",
    "preposition": "prep", "pronoun": "pron", "determiner": "det",
    "interjection": "intj", "interj": "intj", "numeral": "num",
}

HARD_SKIP_TAGS = {
    "obsolete", "archaic", "misspelling", "letter", "symbol",
    "nonstandard", "form-of", "alt-of", "abbreviation", "initialism",
    "acronym", "clipping", "surname", "given-name", "proper-noun",
}
SOFT_SKIP_TAGS = {"dated", "rare", "dialectal", "regional", "vulgar", "slang", "offensive", "derogatory", "historical", "literary", "poetic"}
DOMAIN_TAGS = {
    "heraldry", "botany", "zoology", "entomology", "mycology", "mineralogy",
    "nautical", "astronomy", "geology", "linguistics", "grammar", "chemistry",
    "mathematics", "physics", "anatomy", "medicine", "law", "computing", "cooking",
}
REGISTER_TAGS = {"formal", "colloquial", "figurative", "literary", "informal", "reflexive", "transitive", "intransitive"}

AUX_META_RE = re.compile(
    r"^(?:forms?\s+the\b|used\s+(?:with|to\s+form|as\s+an?\s+auxiliary)\b|auxiliary\b|indicates\s+the\b)",
    re.I,
)
META_REJECT_RE = re.compile(
    r"(?:used\s+other\s+than\s+figuratively|"
    r"^(?:first|second|third|1st|2nd|3rd|singular|plural|masculine|feminine|neuter|"
    r"nominative|accusative|dative|genitive|present|past|simple past|imperfect|"
    r"preterite|future|conditional|subjunctive|indicative|imperative|participle|"
    r"gerund|comparative|superlative|diminutive|augmentative|inflection|conjugation|"
    r"declension|alternative|obsolete|archaic|dated|superseded|misspelling|ellipsis|"
    r"clipping|abbreviation|initialism|short form|synonym|antonym)\b[^.;]{0,55}\bof\b|"
    r"^(?:the\s+)?(?:name\s+of\s+the\s+)?(?:latin[- ]script\s+)?letter\b|"
    r"^(?:the\s+)?musical\s+note\b|"
    r"^see\s+(?:also|usage|\w+))",
    re.I,
)
INLINE_META_RES = [
    re.compile(r"\s*[,;]?\s*(?:also\s+)?see\s+usage\s+notes?(?:\s+below|\s+above)?", re.I),
    re.compile(r"\s*[,;]?\s*see\s+also\b[^);.]*", re.I),
    re.compile(r"\s*used\s+other\s+than\s+figuratively[^.;]*", re.I),
]

# Protect curated Batch 2/3 function-word & meta fixes from regression
LOCKED_FUNCTION_WORDS = {
    "fr": {("le","pron"),("la","pron"),("les","pron"),("de","prep"),("en","prep"),("en","pron"),("y","pron"),("pas","adv"),("plus","adv"),("ne","adv"),("mon","det"),("ton","det"),("son","det"),("ce","det"),("se","pron"),("on","pron"),("que","conj"),("que","pron"),("qui","pron"),("à la","prep"),("à les","prep"),("de un","adv"),("que de","adv"),("pas de","prep"),("au","prep"),("aux","prep"),("du","det"),("des","det"),("pendant","prep")},
    "de": {("der","det"),("der","pron"),("die","det"),("die","pron"),("das","det"),("das","pron"),("den","det"),("den","pron"),("dem","det"),("und","conj"),("in","prep"),("auf","prep"),("für","prep"),("mit","prep"),("von","prep"),("zu","prep"),("sie","pron"),("nicht","adv"),("als dass","conj"),("wenn nicht","conj"),("was für","det"),("zu haben","adj"),("noch nicht","adv"),("ihn","pron")},
    "es": {("de","prep"),("el","det"),("la","det"),("que","conj"),("que","pron"),("en","prep"),("se","pron"),("por","prep"),("para","prep"),("ya","adv"),("bien","adv"),("lo","pron"),("de que","conj"),("el que","conj"),("a la","prep"),("para que","conj"),("una de","adj"),("bajo","prep")},
}
LOCKED_META_IDS = {"fr-a1-0315","fr-c2-0532","de-a1-0111","de-c1-1003","es-a1-0048","es-a1-0470","es-a1-0745","es-a2-0559","es-b2-0411","es-b2-0831"}

# Direct high-precision curated fixes for verified A1-C1 meaning & POS errors from Batch 7A
CURATED_CARD_FIXES = {
    "fr-a1-0075": {
        "pos": "adv", "gender": "adv", "article": "",
        "meaning": "no, not",
        "senses": ["nope"],
        "explanation": "Primary French word for 'no'. In formal writing, contrasts two phrases (non seulement... mais aussi).",
        "example": "Non, merci, je ne prends pas de sucre dans mon café.",
        "exampleEn": "No, thank you, I do not take sugar in my coffee.",
    },
    "fr-a1-0116": {
        "pos": "noun", "gender": "f", "article": "la",
        "meaning": "life, lifetime",
        "senses": ["existence, living", "livelihood"],
        "explanation": "Core feminine noun (la vie). Used in everyday idioms like 'la vie quotidienne' (daily life) and 'gagner sa vie' (to earn a living).",
        "example": "La vie dans cette petite ville est calme et agréable.",
        "exampleEn": "Life in this small town is calm and pleasant.",
    },
    "fr-a2-0121": {
        "pos": "verb", "gender": "verb", "article": "",
        "meaning": "must, to have to, should",
        "senses": ["to owe (money, gratitude)"],
        "explanation": "Core modal verb (je dois, tu dois, il doit, nous devons; past participle: dû). As a masculine noun (le devoir): duty or homework.",
        "example": "Je dois terminer ce dossier avant la réunion de midi.",
        "exampleEn": "I have to finish this file before the noon meeting.",
    },
    "fr-a2-0728": {
        "pos": "adj", "gender": "adj", "article": "",
        "meaning": "blue",
        "senses": ["rare (steak)", "bruise (le bleu, noun)"],
        "explanation": "Color adjective (bleu / bleue / bleus / bleues). As a masculine noun (le bleu): the color blue or a bruise.",
        "example": "Le ciel est complètement bleu ce matin après la pluie.",
        "exampleEn": "The sky is completely blue this morning after the rain.",
    },
    "fr-b2-1361": {
        "pos": "adj", "gender": "adj", "article": "",
        "meaning": "lively, bright, sharp, alive",
        "senses": ["vivid, keen, brisk"],
        "explanation": "Feminine form changes -f to -ve (vif / vive). Common in 'de vive voix' (in person) and 'un esprit vif' (a sharp mind).",
        "example": "Elle a un esprit très vif et répond toujours avec précision.",
        "exampleEn": "She has a very sharp mind and always answers with precision.",
    },
    "de-a1-0050": {
        "pos": "verb", "gender": "verb", "article": "",
        "meaning": "to have, to own, to possess",
        "senses": ["auxiliary verb for past tense (Perfekt)"],
        "explanation": "Core irregular verb (ich habe, du hast, er hat; hatte, gehabt). Also serves as the primary auxiliary for German Perfekt.",
        "example": "Wir haben am Freitag leider keine Zeit für ein Treffen.",
        "exampleEn": "Unfortunately, we do not have time for a meeting on Friday.",
    },
    "de-a1-0114": {
        "pos": "adv", "gender": "adv", "article": "",
        "meaning": "right now, just, currently",
        "senses": ["straight (adj)", "even number (adj)"],
        "explanation": "Everyday adverb marking an action happening right now or just completed (Ich bin gerade angekommen). As an adjective: straight or even.",
        "example": "Ich lese gerade einen sehr interessanten Artikel über Europa.",
        "exampleEn": "I am currently reading a very interesting article about Europe.",
    },
    "de-a2-0081": {
        "pos": "noun", "gender": "n", "article": "das",
        "meaning": "gate, goal (sports)",
        "senses": ["portal, archway"],
        "explanation": "Neuter noun (das Tor, plural: die Tore) = gate or sports goal. Note: archaic masculine 'der Tor' meant 'fool'.",
        "example": "Unsere Mannschaft hat kurz vor Schluss das entscheidende Tor geschossen.",
        "exampleEn": "Our team scored the decisive goal shortly before the end.",
    },
    "es-a1-0074": {
        "pos": "adj", "gender": "adj", "article": "",
        "meaning": "alone, lonely, single",
        "senses": ["only, just (adv)"],
        "explanation": "Agrees in gender and number as an adjective (solo / sola = alone). Invariable as an adverb meaning 'only / just'.",
        "example": "Prefiero estudiar solo en la biblioteca por la mañana.",
        "exampleEn": "I prefer to study alone in the library in the morning.",
    },
    "es-b1-0610": {
        "pos": "adj", "gender": "adj", "article": "",
        "meaning": "frank, candid, straightforward",
        "senses": ["open, honest", "franc (currency, noun)"],
        "explanation": "Agrees in gender and number (franco / franca). Frequent in 'para ser franco' (to be frank).",
        "example": "Para ser franco, creo que debemos revisar todo el presupuesto.",
        "exampleEn": "To be frank, I think we should review the entire budget.",
    },
    "es-b2-1493": {
        "pos": "noun", "gender": "m", "article": "el",
        "meaning": "copy (book/issue), specimen, example",
        "senses": ["exemplary, model (adj)"],
        "explanation": "Masculine noun (el ejemplar, plural: los ejemplares) for a copy of a book or magazine. Also an adjective meaning 'exemplary'.",
        "example": "Solo queda un ejemplar de esa novela en la librería.",
        "exampleEn": "There is only one copy of that novel left in the bookstore.",
    },
    "es-b2-2133": {
        "pos": "noun", "gender": "m", "article": "el",
        "meaning": "scoreboard, marker, bookmark",
        "senses": ["highlighter pen"],
        "explanation": "Masculine noun (el marcador) used for sports scoreboards, browser bookmarks, and marker pens.",
        "example": "El marcador mostraba un empate al final del primer tiempo.",
        "exampleEn": "The scoreboard showed a tie at the end of the first half.",
    },
    "es-b2-2175": {
        "pos": "noun", "gender": "m", "article": "el",
        "meaning": "verse, line of poetry",
        "senses": ["poetry"],
        "explanation": "Masculine noun (el verso, plural: los versos). Contrast with 'prosa' (prose).",
        "example": "El poema termina con un verso muy fácil de recordar.",
        "exampleEn": "The poem ends with a line of poetry that is very easy to remember.",
    },
    "es-c1-1268": {
        "pos": "adv", "gender": "adv", "article": "",
        "meaning": "backwards, upside down, inside out",
        "senses": ["the other way around, vice versa"],
        "explanation": "High-frequency Spanish adverbial idiom (Te pusiste la camiseta al revés = You put your shirt on inside out).",
        "example": "Creo que pusiste el mapa al revés.",
        "exampleEn": "I think you put the map upside down.",
    },
}


def norm_pos(p: str) -> str:
    pl = str(p or "").strip().lower()
    return POS_NORM.get(pl, pl)


def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def ensure_punct(s: str) -> str:
    t = norm_ws(s)
    if t and not SENTENCE_END_RE.search(t):
        t += "."
    return t


def extract_parens_and_clean(raw: str):
    s = norm_ws(raw)
    if not s:
        return "", []
    for pat in INLINE_META_RES:
        s = pat.sub("", s)
    clars = []

    def take_br(m):
        inner = norm_ws(m.group(1))
        if inner and len(inner) <= 65 and not re.search(r"see\s+usage|see\s+also", inner, re.I):
            clars.append(inner)
        return " "

    s = re.sub(r"\[([^\[\]]{2,80})\]", take_br, s)
    for _ in range(2):
        def take_p(m):
            inner = norm_ws(m.group(1))
            if 5 <= len(inner) <= 85 and not re.search(r"see\s+usage|see\s+also|e\.g\.|i\.e\.", inner, re.I):
                clars.append(inner)
            return " "
        s_next = re.sub(r"\(([^()]*)\)", take_p, s)
        if s_next == s:
            break
        s = s_next

    s = re.sub(r"\([^)]*$", "", s)
    s = re.sub(r"^[^(]*\)", "", s)
    s = re.sub(r"[()\[\]]", "", s)
    s = re.sub(r"\s+([,;:!?])", r"\1", s)
    s = re.sub(r"([,;:])\s*([,;:])+", r"\1 ", s)
    s = re.sub(r"\s+", " ", s).strip(" ,;:-.")
    if not s and clars:
        s = re.sub(r"[()\[\]]", "", clars[0]).strip(" ,;:-.")
    return s, clars


def smart_trim(text: str, max_len: int = 58) -> str:
    s = norm_ws(text).strip(" ,;:-.")
    if len(s) <= max_len:
        return s
    for sep in (";", ","):
        cut = s.rfind(sep, 0, max_len + 1)
        if cut >= 14:
            return s[:cut].strip(" ,;:-.")
    cut = s.rfind(" ", 0, max_len + 1)
    if cut >= 12:
        cand = re.sub(r"\b(?:a|an|the|of|to|in|on|for|with|or|and|by|at|as|from|that|which|who)$", "", s[:cut].strip(" ,;:-."), flags=re.I).strip(" ,;:-.")
        if len(cand) >= 8:
            return cand
    return s[:max_len].strip(" ,;:-.")


def build_meaning_and_senses(ranked_glosses):
    """
    ranked_glosses: list of (tier, raw_gloss) already sorted best-first (tier 0 = modern everyday).
    Returns (primary_meaning, senses_list, clarifications_list).
    """
    segments = []
    seen = set()
    clars = []
    seen_cl = set()

    for tier, raw in ranked_glosses:
        if not raw or META_REJECT_RE.search(raw):
            continue
        core, c_list = extract_parens_and_clean(raw)
        for cl in c_list:
            cll = cl.lower()
            if cll not in seen_cl:
                seen_cl.add(cll)
                clars.append(cl)
        if not core or META_REJECT_RE.search(core):
            continue
        for part in core.split(";"):
            p = norm_ws(part).strip(" ,;:-.")
            if len(p) < 2 or META_REJECT_RE.search(p):
                continue
            pl = p.lower()
            if pl not in seen:
                seen.add(pl)
                segments.append((tier, p))

    if not segments:
        return "", [], clars

    first_tier, first_raw = segments[0]
    primary = smart_trim(first_raw, 58)
    used = 1

    # Only combine a second gloss into primary if BOTH are tier-0 everyday senses and compact
    if len(segments) > 1 and first_tier == 0 and segments[1][0] == 0 and len(primary) <= 18 and "," not in primary:
        sec = smart_trim(segments[1][1], 24)
        if sec and "," not in sec and sec.lower() != primary.lower() and (len(primary) + len(sec) + 2) <= 44:
            primary = f"{primary}, {sec}"
            used = 2

    senses = []
    prim_tokens = {t.strip().lower() for t in primary.split(",")}
    for _t, seg in segments[used:]:
        tr = smart_trim(seg, 54)
        if not tr or tr.lower() in prim_tokens or tr.lower() == primary.lower():
            continue
        if any(tr.lower() == x.lower() for x in senses):
            continue
        senses.append(tr)
        if len(senses) >= 3:
            break

    primary = re.sub(r"[()\[\]]", "", primary).strip(" ,;:-.")
    return primary, senses, clars


def extract_noun_gender_article(obj: dict, lang: str, word: str):
    """Extracts (gender, article) for a Kaikki noun entry when unambiguous."""
    tags = set(obj.get("tags") or [])
    for ht in obj.get("head_templates") or []:
        exp = str(ht.get("expansion") or "")
        # Look for Wiktionary gender markers in head expansion
        if re.search(r"\b(?:m|masc)\b", exp):
            tags.add("masculine")
        if re.search(r"\b(?:f|fem)\b", exp):
            tags.add("feminine")
        if re.search(r"\b(?:n|neut)\b", exp):
            tags.add("neuter")
        args = ht.get("args") or {}
        g_arg = str(args.get("1") or args.get("g") or "").lower()
        if g_arg in ("m", "m-s"):
            tags.add("masculine")
        elif g_arg in ("f", "f-s"):
            tags.add("feminine")
        elif g_arg in ("n", "n-s"):
            tags.add("neuter")
        elif g_arg in ("p", "pl", "m-p", "f-p"):
            tags.add("plural")
    for s in (obj.get("senses") or [])[:3]:
        for t in s.get("tags") or []:
            if t in ("masculine", "feminine", "neuter", "plural"):
                tags.add(t)

    is_m = "masculine" in tags
    is_f = "feminine" in tags
    is_n = "neuter" in tags
    is_pl = "plural" in tags and not (is_m or is_f or is_n)

    wl = word.lower()
    if lang == "de":
        if is_n and not (is_m or is_f):
            return "n", "das"
        if is_f and not (is_m or is_n):
            return "f", "die"
        if is_m and not (is_f or is_n):
            return "m", "der"
        if is_pl:
            return "pl", "die"
    elif lang == "fr":
        vowel = wl[:1] in "aeiouyh\u00e0\u00e2\u00e9\u00e8\u00ea\u00ee\u00f4\u00f9\u00fb\u0153"
        if is_f and not is_m:
            return "f", ("l'" if vowel else "la")
        if is_m and not is_f:
            return "m", ("l'" if vowel else "le")
        if is_pl:
            return "pl", "les"
    elif lang == "es":
        if is_f and not is_m:
            return "f", "la"
        if is_m and not is_f:
            return "m", "el"
        if is_pl:
            return "pl", "los"
    return None, None


def extract_clean_example(obj: dict):
    """Returns (tx, en) from the cleanest non-rare translated example on this Kaikki entry."""
    best = None
    for s in obj.get("senses") or []:
        stags = set(s.get("tags") or [])
        if stags & (HARD_SKIP_TAGS | SOFT_SKIP_TAGS):
            continue
        for ex in s.get("examples") or []:
            if ex.get("ref"):
                continue
            tx = norm_ws(ex.get("text") or "")
            en = norm_ws(ex.get("english") or ex.get("translation") or "")
            if not tx or not en or "\n" in tx or "\n" in en:
                continue
            if "(" in tx or ")" in tx or "[" in tx or "]" in tx:
                continue
            if not (18 <= len(tx) <= 135 and 8 <= len(en) <= 170 and len(tx.split()) >= 4):
                continue
            sc = (10 if 28 <= len(tx) <= 95 else 0) + (5 if SENTENCE_END_RE.search(tx) else 0)
            if best is None or sc > best[0]:
                best = (sc, ensure_punct(tx), ensure_punct(en))
    return (best[1], best[2]) if best else ("", "")


def mine_ranked_kaikki(lang: str, target_words: set):
    """
    Streams kaikki-{lang}.jsonl once and picks the BEST modern etymology per (word_lower, pos)
    ranked by everyday non-rare sense count + examples.
    """
    jsonl = CACHE_DIR / f"kaikki-{lang}.jsonl"
    if not jsonl.exists():
        raise FileNotFoundError(f"Missing {jsonl}")

    t0 = time.time()
    # by_word[wl][pos] = best_entry_dict
    by_word = defaultdict(dict)

    with open(jsonl, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if not line or line[0] != "{":
                continue
            m = WORD_FAST_RE.search(line)
            if m and m.group(1).lower() not in target_words:
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue

            w = str(obj.get("word") or "").strip()
            wl = w.lower()
            if wl not in target_words:
                continue
            pos = norm_pos(obj.get("pos") or "")
            if not pos or pos in ("name", "proper-noun", "character", "symbol", "prefix", "suffix", "affix", "punct"):
                continue

            ranked_glosses = []
            tier0_count = 0
            tier1_count = 0
            tier0_ex = 0
            first_raw_tier = None
            reg_tags = set()

            for idx, s in enumerate(obj.get("senses") or []):
                if s.get("form_of") or s.get("alt_of"):
                    continue
                stags = set(s.get("tags") or []) | set(s.get("topics") or [])
                if stags & HARD_SKIP_TAGS:
                    continue
                glist = s.get("glosses") or []
                if not glist:
                    continue
                g0 = norm_ws(glist[0])
                if not g0 or META_REJECT_RE.search(g0):
                    continue

                is_soft = bool(stags & SOFT_SKIP_TAGS)
                is_dom = bool(stags & DOMAIN_TAGS)
                is_aux = bool(AUX_META_RE.search(g0))
                if is_soft:
                    tier = 2
                elif is_dom or is_aux:
                    tier = 1
                    tier1_count += 1
                else:
                    tier = 0
                    tier0_count += 1
                    tier0_ex += len(s.get("examples") or [])

                if first_raw_tier is None:
                    first_raw_tier = tier
                for rt in (stags & REGISTER_TAGS):
                    reg_tags.add(rt)
                ranked_glosses.append((tier, idx, g0))

            if not ranked_glosses:
                continue

            ranked_glosses.sort(key=lambda x: (x[0], x[1]))
            gloss_pairs = [(t, g) for t, _i, g in ranked_glosses[:8]]
            primary, senses, clars = build_meaning_and_senses(gloss_pairs)
            if not primary:
                continue

            # IPA
            ipa = ""
            for snd in obj.get("sounds") or []:
                val = snd.get("ipa")
                if val and len(val) <= 60:
                    ipa = val
                    stags = set(snd.get("tags") or [])
                    if (lang == "fr" and ("France" in stags or "Paris" in stags)) or \
                       (lang == "es" and ("Castilian" in stags or "Spain" in stags)) or \
                       (lang == "de" and ("Germany" in stags or "Standard" in stags)):
                        break

            # Plural
            plural = ""
            if pos == "noun":
                for fm in obj.get("forms") or []:
                    ftags = set(fm.get("tags") or [])
                    fw = norm_ws(fm.get("form") or "")
                    if "plural" in ftags and not (ftags & {"genitive", "dative", "accusative"}) and fw and fw != w and len(fw) <= 38:
                        plural = fw
                        break

            g_val, art_val = extract_noun_gender_article(obj, lang, w) if pos == "noun" else (None, None)
            ex_tx, ex_en = extract_clean_example(obj)

            # Etymology quality score: strongly rewards modern everyday senses + examples
            case_bonus = 0
            if lang == "de" and pos == "noun" and w[:1].isupper():
                case_bonus = 15
            elif lang != "de" and w == wl:
                case_bonus = 5
            dated_pen = 22 if first_raw_tier == 2 else (6 if first_raw_tier == 1 else 0)
            score = tier0_count * 10 + min(tier0_ex, 15) * 4 + tier1_count * 2 + (2 if ipa else 0) + (1 if plural else 0) + case_bonus - dated_pen

            rec = {
                "word": w,
                "pos": pos,
                "score": score,
                "tier0_count": tier0_count,
                "tier0_ex": tier0_ex,
                "primary": primary,
                "senses": senses,
                "clars": clars,
                "ipa": ipa,
                "plural": plural,
                "reg_tags": sorted(reg_tags)[:3],
                "gender": g_val,
                "article": art_val,
                "ex_tx": ex_tx,
                "ex_en": ex_en,
            }
            prev = by_word[wl].get(pos)
            if prev is None or rec["score"] > prev["score"]:
                by_word[wl][pos] = rec

    print(f"[{lang.upper()}] Ranked modern Kaikki etymologies for {len(by_word):,} words ({time.time() - t0:.1f}s)")
    return by_word


def load_starter_ids():
    raw = subprocess.check_output(
        [
            "node", "-e",
            "global.window={}; require(process.argv[1]); console.log(JSON.stringify(window.VV.EMBEDDED_DECKS||{}));",
            str(VOCAB_JS),
        ],
        text=True,
        encoding="utf-8",
    )
    emb = json.loads(raw)
    starters = set()
    for lang, levels in emb.items():
        for lvl, cards in (levels or {}).items():
            for idx in range(1, len(cards) + 1):
                starters.add(f"{lang}-{lvl.lower()}-{idx:04d}")
    return starters


def process_language(lang: str, starter_ids: set):
    deck_files = []
    target_words = set()
    for lvl in ("a1", "a2", "b1", "b2", "c1", "c2"):
        fp = DECKS_DIR / lang / f"{lvl}.json"
        cards = json.loads(fp.read_text(encoding="utf-8"))
        deck_files.append((lvl, fp, cards))
        for c in cards:
            wl = str(c.get("word") or "").strip().lower()
            if wl:
                target_words.add(wl)

    ranked = mine_ranked_kaikki(lang, target_words)
    locked_fw = LOCKED_FUNCTION_WORDS.get(lang, set())
    stats = Counter()
    changed_samples = []

    for lvl, fp, cards in deck_files:
        snap = [(c.get("id"), c.get("word")) for c in cards]

        for c in cards:
            stats["total"] += 1
            cid = str(c.get("id") or "")
            w = str(c.get("word") or "").strip()
            wl = w.lower()
            cur_pos = norm_pos(c.get("pos") or "")
            old_m = str(c.get("meaning") or "").strip()

            # 1. Direct curated high-precision fixes
            if cid in CURATED_CARD_FIXES:
                fx = CURATED_CARD_FIXES[cid]
                c["pos"] = fx["pos"]
                c["gender"] = fx["gender"]
                c["article"] = fx["article"]
                c["meaning"] = fx["meaning"]
                if fx.get("senses"):
                    c["senses"] = fx["senses"]
                else:
                    c.pop("senses", None)
                c["explanation"] = fx["explanation"]
                c["note"] = fx["explanation"]
                if fx.get("example") and fx.get("exampleEn"):
                    c["example"] = fx["example"]
                    c["exampleEn"] = fx["exampleEn"]
                stats["curated_fixed"] += 1
                changed_samples.append(f"[{cid}] {w}: ({cur_pos}) '{old_m}' --> ({c['pos']}) '{c['meaning']}'")
                continue

            # 2. Protect hand-crafted starters & locked function-word/meta cards
            if cid in starter_ids or cid in LOCKED_META_IDS or (wl, cur_pos) in locked_fw:
                stats["protected"] += 1
                continue

            w_map = ranked.get(wl)
            if not w_map:
                continue

            cur_rec = w_map.get(cur_pos)
            chosen = cur_rec
            switched_pos = False

            # 3. Check for high-confidence cross-POS hijack (protect capitalized DE nouns & function words)
            is_de_cap_noun = (lang == "de" and cur_pos == "noun" and w[:1].isupper())
            if cur_pos not in ("prep", "conj", "pron", "det", "num") and not is_de_cap_noun and len(w_map) >= 2:
                cur_t0 = cur_rec["tier0_count"] if cur_rec else 0
                cur_sc = cur_rec["score"] if cur_rec else -999
                best_alt = None
                for apos, arec in w_map.items():
                    if apos == cur_pos or apos not in ("noun", "verb", "adj", "adv", "intj"):
                        continue
                    # Never switch lowercase DE word to a capitalized DE noun
                    if lang == "de" and apos == "noun" and not w[:1].isupper():
                        continue
                    if best_alt is None or arec["score"] > best_alt["score"]:
                        best_alt = arec

                if best_alt and (
                    (cur_t0 == 0 and best_alt["tier0_count"] >= 2)
                    or (best_alt["tier0_count"] >= 4 and best_alt["score"] >= max(36, cur_sc * 3.0))
                ):
                    chosen = best_alt
                    switched_pos = True

            if not chosen:
                continue

            new_m = chosen["primary"]
            meaning_changed = (new_m.lower() != old_m.lower())

            if switched_pos or meaning_changed:
                c["meaning"] = new_m
                if chosen["senses"]:
                    c["senses"] = chosen["senses"]
                else:
                    c.pop("senses", None)

                if switched_pos:
                    stats["pos_repaired"] += 1
                    old_pos = cur_pos
                    c["pos"] = chosen["pos"]
                    if chosen["pos"] == "noun" and chosen["gender"] and chosen["article"]:
                        c["gender"] = chosen["gender"]
                        c["article"] = chosen["article"]
                    else:
                        c["gender"] = chosen["pos"]
                        c["article"] = ""
                    # Preserve secondary POS meaning in explanation
                    expl_base = f"Secondary ({old_pos}): {old_m[:55]}" if old_m else ""
                    if chosen["plural"]:
                        expl_base = f"Plural: {chosen['plural']}" + (f" · {expl_base}" if expl_base else "")
                    if chosen["clars"]:
                        cl0 = chosen["clars"][0]
                        expl_base = (expl_base + " · " if expl_base else "") + cl0[0].upper() + cl0[1:]
                    if expl_base:
                        c["explanation"] = smart_trim(expl_base, 162)
                        c["note"] = c["explanation"]
                else:
                    stats["etymology_repaired"] += 1
                    # If same-POS noun switched etymology and gender changed (like der Tor -> das Tor), fix gender/article
                    if cur_pos == "noun" and chosen["gender"] and chosen["article"] and chosen["gender"] != c.get("gender"):
                        c["gender"] = chosen["gender"]
                        c["article"] = chosen["article"]
                        stats["gender_fixed"] += 1

                if not c.get("ipa") and chosen["ipa"]:
                    c["ipa"] = chosen["ipa"]
                if chosen["ex_tx"] and chosen["ex_en"]:
                    c["example"] = chosen["ex_tx"]
                    c["exampleEn"] = chosen["ex_en"]

                if len(changed_samples) < 12 and lvl in ("a1", "a2", "b1", "b2"):
                    changed_samples.append(
                        f"[{cid}] {w}: ({cur_pos}) '{old_m[:35]}' --> ({c['pos']}) '{new_m[:38]}'"
                    )

        # Strict integrity verification
        if [(c.get("id"), c.get("word")) for c in cards] != snap:
            raise RuntimeError(f"INTEGRITY ERROR: ID/word shifted in {fp}")
        for c in cards:
            m = str(c.get("meaning") or "").strip()
            if not m or len(m) > 65 or m.count("(") != m.count(")"):
                raise RuntimeError(f"MEANING QA FAIL in {c.get('id')}: {m}")

        fp.write_text(json.dumps(cards, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    return stats, changed_samples


def main():
    t0 = time.time()
    starter_ids = load_starter_ids()
    grand = Counter()

    for lang in ("fr", "de", "es"):
        st, samples = process_language(lang, starter_ids)
        grand.update(st)
        print(
            f"  [{lang.upper()} DONE] curated={st['curated_fixed']} | etymologyFixed={st['etymology_repaired']:,} | "
            f"posHijackFixed={st['pos_repaired']:,} | genderFixed={st['gender_fixed']}"
        )
        for s in samples[:8]:
            print(f"    * {s}")

    print(
        f"\n=== BATCH 7B GRAND SUMMARY ({grand['total']:,} cards in {time.time() - t0:.1f}s) ===\n"
        f"  ID / Word Shifts       : 0 (100% verified)\n"
        f"  Curated A1-C1 Fixes    : {grand['curated_fixed']}\n"
        f"  Etymology/Gloss Fixed  : {grand['etymology_repaired']:,}\n"
        f"  POS Hijacks Repaired   : {grand['pos_repaired']:,}\n"
        f"  Noun Genders Corrected : {grand['gender_fixed']}"
    )

    if SW_PATH.exists():
        sw = SW_PATH.read_text(encoding="utf-8")
        sw = re.sub(
            r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
            lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
            sw,
        )
        SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
        print(f"\n[OK] Bumped sw.js cache version to verbavia-{CACHE_TAG}")


if __name__ == "__main__":
    main()