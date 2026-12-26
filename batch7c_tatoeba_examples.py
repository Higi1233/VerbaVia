#!/usr/bin/env python3
r"""
VerbaVia Batch 7C: Tatoeba Concrete Human Examples + 5 A1 Meaning Fixes (100% ID-Safe)
- Preserves all 51,000 card IDs and words verbatim (Supabase sync & mastery safe).
- Fixes 5 A1 quirks spotted in Batch 7B (m', sein, Ihr, immer, con).
- Downloads & caches official Tatoeba EN/FR/DE/ES sentences + links.tar.bz2 in _cache\tatoeba\.
- Streams ~1M human-translated pairs to replace generic Tier-3 frames & weak examples,
  verified against each card's English meaning stems and ranked away from "Tom/Mary" clichés.
"""
import bz2
import json
import re
import subprocess
import sys
import tarfile
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
DECKS_DIR = ROOT / "decks"
CACHE_DIR = ROOT / "_cache" / "tatoeba"
VOCAB_JS = ROOT / "js" / "data-vocab.js"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261226b7c"

TATOEBA_FILES = {
    "eng_sentences.tsv.bz2": "https://downloads.tatoeba.org/exports/per_language/eng/eng_sentences.tsv.bz2",
    "fra_sentences.tsv.bz2": "https://downloads.tatoeba.org/exports/per_language/fra/fra_sentences.tsv.bz2",
    "deu_sentences.tsv.bz2": "https://downloads.tatoeba.org/exports/per_language/deu/deu_sentences.tsv.bz2",
    "spa_sentences.tsv.bz2": "https://downloads.tatoeba.org/exports/per_language/spa/spa_sentences.tsv.bz2",
    "links.tar.bz2": "https://downloads.tatoeba.org/exports/links.tar.bz2",
}

TOKEN_RE = re.compile(r"[A-Za-z\u00c0-\u024f\u0152\u0153\u00df]+")
SENTENCE_END_RE = re.compile(r"[.!?]$")
CLICHE_NAME_RE = re.compile(r"\b(?:Tom|Mary|Sami|Layla|Dan|Yanni|Skura)\b")

EN_STOP = {
    "the", "and", "for", "with", "from", "that", "this", "into", "onto", "about",
    "have", "has", "had", "was", "were", "are", "not", "one", "someone", "something",
    "make", "made", "used", "very", "more", "most", "out", "off", "over", "under",
    "being", "become", "thing", "person", "form", "type", "kind", "also", "just",
}

TIER3_RE = re.compile(
    r"(?:"
    r"pendant la r\u00e9union\.|d\u00e8s le premier paragraphe\.|dans son analyse\.|"
    r"dans la presse r\u00e9cente\.|avant la fin de la journ\u00e9e\.|avec prudence dans cette situation\.|"
    r"avec un peu de pratique\.|sans perdre de temps\.|ce point semble particuli\u00e8rement|"
    r"au premier abord\.|qui reste vraiment|dans la pratique\.|face \u00e0 la situation\.|"
    r"On retrouve souvent l'expression|"
    r"in diesem Zusammenhang eine wichtige Rolle\.|ausf\u00fchrlich erw\u00e4hnt\.|besonders wichtig\.|"
    r"klar im Mittelpunkt\.|In dieser Situation kann man gut|heute noch rechtzeitig|"
    r"in diesem Fall genau|morgen fr\u00fch|in dem Kontext besonders|auf den ersten Blick sehr|"
    r"bleibt weiterhin|Die Entscheidung wurde|Im Alltag passiert das|kommt im Deutschen sehr h\u00e4ufig vor\.|"
    r"un papel fundamental\.|desde el principio\.|antes de decidir\.|con bastante frecuencia\.|"
    r"hay que .+ con calma\.|antes de tomar una decisi\u00f3n\.|con atenci\u00f3n en estos casos\.|"
    r"Siempre resulta \u00fatil|resulta especialmente .+ en el an\u00e1lisis\.|parece muy .+ a primera vista\.|"
    r"bastante .+ en este contexto\.|durante la reuni\u00f3n\.|En la pr\u00e1ctica, esto funciona|"
    r"se utiliza mucho en espa\u00f1ol\."
    r")"
)

# Direct fixes for the 5 A1 quirks spotted in Batch 7B
FIVE_A1_FIXES = {
    "fr-a1-0059": {
        "meaning": "me, to me, myself",
        "senses": ["elided form of me"],
        "explanation": "Elided form of the object/reflexive pronoun 'me' before a vowel or mute h (Il m'aime, je m'appelle).",
        "example": "Il m'a envoy\u00e9 un message juste avant le d\u00e9part du train.",
        "exampleEn": "He sent me a message right before the train departed.",
    },
    "de-a1-0059": {
        "meaning": "to be",
        "senses": ["auxiliary verb for past tense (motion/change)"],
        "explanation": "Core irregular verb (ich bin, du bist, er ist, wir sind; war, gewesen). Auxiliary in Perfekt for movement/state changes.",
        "example": "Meine Schwester ist \u00c4rztin und arbeitet seit Jahren in Hamburg.",
        "exampleEn": "My sister is a doctor and has worked in Hamburg for years.",
    },
    "de-a1-0066": {
        "meaning": "your (formal)",
        "senses": ["her, their (lowercase ihr)"],
        "explanation": "Capitalized 'Ihr / Ihre' is the formal possessive determiner (Ist das Ihr Gep\u00e4ck?). Lowercase 'ihr' means 'her', 'their', or 'you (pl.)'.",
        "example": "Entschuldigung, ist das Ihr Regenschirm auf dem Stuhl?",
        "exampleEn": "Excuse me, is that your umbrella on the chair?",
    },
    "de-a1-0068": {
        "meaning": "always, ever",
        "senses": ["increasingly (immer + comparative)"],
        "explanation": "High-frequency adverb. Paired with a comparative means 'more and more' (immer besser = better and better).",
        "example": "Er kommt immer p\u00fcnktlich zu unseren Besprechungen.",
        "exampleEn": "He always arrives on time for our meetings.",
    },
    "es-a1-0022": {
        "meaning": "with",
        "senses": ["by, using"],
        "explanation": "Core preposition of accompaniment and instrument. Contracts with m\u00ed -> conmigo and ti -> contigo.",
        "example": "Prefiero tomar el caf\u00e9 con un poco de leche caliente.",
        "exampleEn": "I prefer to drink coffee with a little warm milk.",
    },
}

LOCKED_EXAMPLE_IDS = {
    "fr-a1-0059", "fr-a1-0075", "fr-a1-0116", "fr-a1-0315", "fr-a2-0121", "fr-a2-0728", "fr-b2-1361", "fr-c2-0532",
    "de-a1-0050", "de-a1-0059", "de-a1-0066", "de-a1-0068", "de-a1-0111", "de-a1-0114", "de-a2-0081", "de-c1-1003",
    "es-a1-0022", "es-a1-0048", "es-a1-0074", "es-a1-0470", "es-a1-0745", "es-a2-0559",
    "es-b1-0610", "es-b2-0411", "es-b2-0831", "es-b2-1493", "es-b2-2133", "es-b2-2175", "es-c1-1268",
}


def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def stems(txt: str) -> set:
    out = set()
    for tok in re.findall(r"[a-z]{3,}", str(txt or "").lower()):
        if tok in EN_STOP:
            continue
        out.add(tok[:4] if len(tok) >= 5 else tok)
    return out


def download_if_needed(filename: str, url: str) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    dest = CACHE_DIR / filename
    if dest.exists() and dest.stat().st_size > 100_000:
        print(f"  [CACHE] {filename} ({dest.stat().st_size / (1024*1024):.1f} MB)")
        return dest

    tmp = CACHE_DIR / (filename + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "VerbaVia-CorpusBuilder/1.0 (+https://verbavia.pages.dev)"})
    t0 = time.time()
    print(f"  [DL] Downloading {filename} ...")
    with urllib.request.urlopen(req, timeout=90) as resp, open(tmp, "wb") as out:
        total = int(resp.headers.get("Content-Length") or 0)
        done = 0
        while True:
            chunk = resp.read(256 * 1024)
            if not chunk:
                break
            out.write(chunk)
            done += len(chunk)
        mb = done / (1024 * 1024)
        exp_str = f" / {total / (1024*1024):.1f} MB" if total else ""
        print(f"       Saved {filename} ({mb:.1f} MB{exp_str} in {time.time() - t0:.1f}s)")
    tmp.replace(dest)
    return dest


def load_starter_ids() -> set:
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
    out = set()
    for lang, levels in emb.items():
        for lvl, cards in (levels or {}).items():
            for idx in range(1, len(cards) + 1):
                out.add(f"{lang}-{lvl.lower()}-{idx:04d}")
    return out


def is_clean_tatoeba_target(tx: str) -> bool:
    if not (18 <= len(tx) <= 130):
        return False
    if len(tx.split()) < 4:
        return False
    if "(" in tx or ")" in tx or "[" in tx or "]" in tx or '"' in tx or "\t" in tx:
        return False
    if not (tx[0].isupper() or tx[0] in ("\u00bf", "\u00a1")):
        return False
    if not SENTENCE_END_RE.search(tx):
        return False
    return True


def is_clean_tatoeba_en(en: str) -> bool:
    if not (10 <= len(en) <= 165):
        return False
    if "(" in en or ")" in en or "[" in en or "]" in en or "\t" in en:
        return False
    if not SENTENCE_END_RE.search(en):
        return False
    return True


def load_tatoeba_sentences(bz2_path: Path, is_en: bool) -> dict:
    t0 = time.time()
    m = {}
    with bz2.open(bz2_path, "rt", encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            try:
                sid = int(parts[0])
            except ValueError:
                continue
            txt = norm_ws(parts[2])
            if (is_clean_tatoeba_en(txt) if is_en else is_clean_tatoeba_target(txt)):
                m[sid] = txt
    print(f"  [LOAD] {bz2_path.name}: {len(m):,} clean sentences ({time.time() - t0:.1f}s)")
    return m


def generate_surface_forms(lang: str, word: str, pos: str) -> list:
    """
    Returns list of (form_string, is_exact_bool) for fast Tatoeba token matching.
    German nouns stay capitalized; others are lowercased.
    """
    w = word.strip()
    wl = w.lower()
    if " " in wl:
        return []

    if lang == "de" and pos == "noun":
        forms = [(w, True)]
        if len(w) >= 4:
            for suf in ("e", "en", "n", "s", "es", "er"):
                forms.append((w + suf, False))
        return forms

    forms = [(wl, True)]
    if len(wl) < 4:
        return forms

    if pos in ("noun", "adj"):
        if lang == "fr":
            if wl.endswith("al"):
                forms.append((wl[:-2] + "aux", False))
            elif wl.endswith("eau"):
                forms.append((wl + "x", False))
            else:
                forms.extend([(wl + "s", False), (wl + "e", False), (wl + "es", False)])
        elif lang == "es":
            if wl.endswith("o"):
                forms.extend([(wl + "s", False), (wl[:-1] + "a", False), (wl[:-1] + "as", False)])
            elif wl.endswith("a"):
                forms.append((wl + "s", False))
            elif wl.endswith("z"):
                forms.append((wl[:-1] + "ces", False))
            else:
                forms.extend([(wl + "s", False), (wl + "es", False)])
        elif lang == "de":
            forms.extend([(wl + "e", False), (wl + "en", False), (wl + "er", False), (wl + "es", False)])
    elif pos == "verb":
        if lang == "fr" and wl.endswith("er") and len(wl) >= 5:
            st = wl[:-2]
            for suf in ("e", "es", "ons", "ez", "ent", "\u00e9", "\u00e9e", "\u00e9s", "ait", "aient", "era"):
                forms.append((st + suf, False))
        elif lang == "es" and wl.endswith("ar") and len(wl) >= 5:
            st = wl[:-2]
            for suf in ("o", "as", "a", "amos", "an", "ado", "\u00e9", "\u00f3", "aba", "ando"):
                forms.append((st + suf, False))
        elif lang == "es" and wl.endswith(("er", "ir")) and len(wl) >= 5:
            st = wl[:-2]
            for suf in ("o", "es", "e", "en", "ido", "i\u00f3", "\u00eda", "iendo"):
                forms.append((st + suf, False))
        elif lang == "de" and wl.endswith("en") and len(wl) >= 5:
            st = wl[:-2]
            for suf in ("e", "st", "t", "te", "ten"):
                forms.append((st + suf, False))
            if not wl.startswith(("be", "emp", "ent", "er", "ge", "miss", "ver", "zer")):
                forms.append(("ge" + st + "t", False))
    return forms


def build_target_indexes(decks_by_lang: dict, starter_ids: set):
    """
    Indexes every card that needs a concrete Tatoeba example (Tier-3 generic OR meaning-mismatch).
    Returns:
      need_ids[lang]          : set of card IDs eligible for upgrade
      exact_de_nouns          : ExactCapWord -> [(cid, is_exact, m_stems, need_tier)]
      lower_index[lang]       : lower_form   -> [(cid, is_exact, pos, m_stems, need_tier)]
      phrase_index[lang]      : first_tok    -> [(phrase_lower, cid, m_stems, need_tier)]
    """
    need_ids = {"fr": set(), "de": set(), "es": set()}
    de_noun_index = defaultdict(list)
    lower_index = {"fr": defaultdict(list), "de": defaultdict(list), "es": defaultdict(list)}
    phrase_index = {"fr": defaultdict(list), "de": defaultdict(list), "es": defaultdict(list)}

    for lang in ("fr", "de", "es"):
        for lvl, cards in decks_by_lang[lang].items():
            for c in cards:
                cid = str(c.get("id") or "")
                if cid in starter_ids or cid in LOCKED_EXAMPLE_IDS:
                    continue

                ex = str(c.get("example") or "")
                ex_en = str(c.get("exampleEn") or "")
                w = str(c.get("word") or "").strip()
                wl = w.lower()
                pos = str(c.get("pos") or "").strip().lower()
                m_st = stems(str(c.get("meaning") or "") + " " + " ".join(c.get("senses") or []))

                is_t3 = bool(TIER3_RE.search(ex))
                # Also upgrade existing concrete examples that clearly drift from card meaning (only content words)
                is_drift = False
                if not is_t3 and pos in ("noun", "verb", "adj") and len(m_st) > 0:
                    e_st = stems(ex_en)
                    if e_st and not (m_st & e_st):
                        is_drift = True

                if not is_t3 and not is_drift:
                    continue

                # need_tier: 2 = generic Tier-3 (always upgrade on any verified match), 1 = drift (upgrade only with strong semantic match)
                need_tier = 2 if is_t3 else 1
                need_ids[lang].add(cid)

                if " " in wl:
                    toks = TOKEN_RE.findall(wl)
                    if toks and len(wl) >= 5:
                        phrase_index[lang][toks[0]].append((wl, cid, m_st, need_tier))
                else:
                    for form, is_exact in generate_surface_forms(lang, w, pos):
                        if lang == "de" and pos == "noun":
                            de_noun_index[form].append((cid, is_exact, m_st, need_tier))
                        else:
                            lower_index[lang][form].append((cid, is_exact, pos, m_st, need_tier))

    return need_ids, de_noun_index, lower_index, phrase_index


def score_tatoeba_pair(tx: str, en: str, is_exact: bool, overlap: int, is_phrase: bool) -> float:
    sc = 40.0 if is_exact else 20.0
    if is_phrase:
        sc += 25.0
    if overlap > 0:
        sc += 55.0 + min(20.0, overlap * 7.0)
    ln = len(tx)
    if 28 <= ln <= 90:
        sc += 20.0
    elif 20 <= ln <= 115:
        sc += 10.0
    if CLICHE_NAME_RE.search(tx) or CLICHE_NAME_RE.search(en):
        sc -= 14.0
    if not re.search(r"\d", tx):
        sc += 4.0
    return sc


def mine_tatoeba(decks_by_lang: dict, starter_ids: set):
    print("\n=== STEP 1: DOWNLOADING / LOADING TATOEBA PARALLEL CORPORA ===")
    paths = {fn: download_if_needed(fn, url) for fn, url in TATOEBA_FILES.items()}

    eng_map = load_tatoeba_sentences(paths["eng_sentences.tsv.bz2"], is_en=True)
    lang_maps = {
        "fr": load_tatoeba_sentences(paths["fra_sentences.tsv.bz2"], is_en=False),
        "de": load_tatoeba_sentences(paths["deu_sentences.tsv.bz2"], is_en=False),
        "es": load_tatoeba_sentences(paths["spa_sentences.tsv.bz2"], is_en=False),
    }

    need_ids, de_noun_index, lower_index, phrase_index = build_target_indexes(decks_by_lang, starter_ids)
    print(
        f"  Target cards to upgrade: FR={len(need_ids['fr']):,} | DE={len(need_ids['de']):,} | ES={len(need_ids['es']):,}"
    )

    print("\n=== STEP 2: STREAMING TATOEBA LINKS & MATCHING SENTENCES ===")
    t0 = time.time()
    best_by_cid = {}  # cid -> (score, tx, en)
    seen_pairs = set()
    pair_counts = Counter()

    def process_pair(lang: str, tx: str, en: str):
        pair_counts[lang] += 1
        tokens = TOKEN_RE.findall(tx)
        if not tokens:
            return
        en_st = None
        tx_low = None
        l_idx = lower_index[lang]
        p_idx = phrase_index[lang]

        seen_toks = set()
        for tok in tokens:
            # 1. German capitalized nouns
            if lang == "de" and tok[0].isupper() and tok in de_noun_index:
                if en_st is None:
                    en_st = stems(en)
                for cid, is_exact, m_st, need_tier in de_noun_index[tok]:
                    ov = len(m_st & en_st)
                    # Require semantic overlap for inflected forms, short nouns, or drift replacements
                    if (not is_exact or len(tok) <= 5 or need_tier == 1) and ov == 0:
                        continue
                    sc = score_tatoeba_pair(tx, en, is_exact, ov, False)
                    prev = best_by_cid.get(cid)
                    if prev is None or sc > prev[0]:
                        best_by_cid[cid] = (sc, tx, en)

            tl = tok.lower()
            if tl in seen_toks:
                continue
            seen_toks.add(tl)

            # 2. Single-word lowercase index
            if tl in l_idx:
                # For German non-nouns, avoid matching capitalized noun homographs mid-sentence
                if lang == "de" and tok[0].isupper() and tok != tokens[0]:
                    pass
                else:
                    if en_st is None:
                        en_st = stems(en)
                    for cid, is_exact, pos, m_st, need_tier in l_idx[tl]:
                        ov = len(m_st & en_st)
                        if (not is_exact or len(tl) <= 5 or need_tier == 1) and ov == 0:
                            continue
                        sc = score_tatoeba_pair(tx, en, is_exact, ov, False)
                        prev = best_by_cid.get(cid)
                        if prev is None or sc > prev[0]:
                            best_by_cid[cid] = (sc, tx, en)

            # 3. Multi-word phrase index triggered by first token
            if tl in p_idx:
                if tx_low is None:
                    tx_low = " " + " ".join(t.lower() for t in tokens) + " "
                if en_st is None:
                    en_st = stems(en)
                for phrase_l, cid, m_st, need_tier in p_idx[tl]:
                    if f" {phrase_l} " in tx_low:
                        ov = len(m_st & en_st)
                        if need_tier == 1 and ov == 0:
                            continue
                        sc = score_tatoeba_pair(tx, en, True, ov, True)
                        prev = best_by_cid.get(cid)
                        if prev is None or sc > prev[0]:
                            best_by_cid[cid] = (sc, tx, en)

    with tarfile.open(paths["links.tar.bz2"], "r:bz2") as tf:
        member = next((m for m in tf.getmembers() if m.name.endswith("links.csv")), None)
        if member is None:
            raise RuntimeError("links.csv not found inside links.tar.bz2")
        f = tf.extractfile(member)
        for raw_line in f:
            parts = raw_line.decode("ascii", errors="ignore").strip().split("\t")
            if len(parts) != 2:
                continue
            try:
                a = int(parts[0])
                b = int(parts[1])
            except ValueError:
                continue

            # Check (target -> eng) and (eng -> target)
            if b in eng_map:
                for lang, lm in lang_maps.items():
                    if a in lm:
                        key = (lang, a, b)
                        if key not in seen_pairs:
                            seen_pairs.add(key)
                            process_pair(lang, lm[a], eng_map[b])
            elif a in eng_map:
                for lang, lm in lang_maps.items():
                    if b in lm:
                        key = (lang, b, a)
                        if key not in seen_pairs:
                            seen_pairs.add(key)
                            process_pair(lang, lm[b], eng_map[a])

    print(
        f"  Matched across {sum(pair_counts.values()):,} translated pairs "
        f"(FR={pair_counts['fr']:,}, DE={pair_counts['de']:,}, ES={pair_counts['es']:,}) in {time.time() - t0:.1f}s "
        f"-> Upgraded {len(best_by_cid):,} cards!"
    )
    return best_by_cid


def main():
    t_all = time.time()
    starter_ids = load_starter_ids()

    decks_by_lang = {}
    snapshots = {}
    for lang in ("fr", "de", "es"):
        decks_by_lang[lang] = {}
        for lvl in ("a1", "a2", "b1", "b2", "c1", "c2"):
            fp = DECKS_DIR / lang / f"{lvl}.json"
            cards = json.loads(fp.read_text(encoding="utf-8"))
            decks_by_lang[lang][lvl] = cards
            snapshots[(lang, lvl)] = [(c.get("id"), c.get("word")) for c in cards]

            # Apply the 5 A1 meaning fixes right away so Tatoeba matching & QA see updated meanings
            for c in cards:
                cid = str(c.get("id") or "")
                if cid in FIVE_A1_FIXES:
                    fx = FIVE_A1_FIXES[cid]
                    c["meaning"] = fx["meaning"]
                    c["senses"] = fx["senses"]
                    c["explanation"] = fx["explanation"]
                    c["note"] = fx["explanation"]
                    c["example"] = fx["example"]
                    c["exampleEn"] = fx["exampleEn"]

    best_by_cid = mine_tatoeba(decks_by_lang, starter_ids)

    print("\n=== STEP 3: APPLYING CONCRETE TATOEBA EXAMPLES & VERIFYING INTEGRITY ===")
    grand = Counter()
    samples = {"fr": [], "de": [], "es": []}

    for lang in ("fr", "de", "es"):
        lc = Counter()
        lvl_lines = []
        for lvl in ("a1", "a2", "b1", "b2", "c1", "c2"):
            cards = decks_by_lang[lang][lvl]
            lv_c = Counter()
            for c in cards:
                lv_c["total"] += 1
                cid = str(c.get("id") or "")
                was_t3 = bool(TIER3_RE.search(str(c.get("example") or "")))
                hit = best_by_cid.get(cid)
                if hit:
                    c["example"] = hit[1]
                    c["exampleEn"] = hit[2]
                    lv_c["tatoeba_upgraded"] += 1
                    if was_t3:
                        lv_c["t3_replaced"] += 1
                    else:
                        lv_c["drift_upgraded"] += 1
                    if lvl in ("a1", "a2", "b1") and len(samples[lang]) < 5:
                        samples[lang].append(f"[{cid}] {c['word']} ({c['meaning'][:30]}) => {hit[1]} | {hit[2]}")

                if TIER3_RE.search(str(c.get("example") or "")):
                    lv_c["remaining_t3"] += 1
                else:
                    lv_c["concrete_now"] += 1

                if not c.get("meaning") or not c.get("example") or not c.get("exampleEn"):
                    raise RuntimeError(f"BLANK FIELD ERROR in {cid}")

            # Strict ID/word lock check
            if [(c.get("id"), c.get("word")) for c in cards] != snapshots[(lang, lvl)]:
                raise RuntimeError(f"INTEGRITY ERROR: ID/word shifted in {lang}/{lvl}.json")

            fp = DECKS_DIR / lang / f"{lvl}.json"
            fp.write_text(json.dumps(cards, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            lc.update(lv_c)
            lvl_lines.append(
                f"    {lvl.upper()} ({lv_c['total']:>4}): concrete={lv_c['concrete_now']:>4} ({100*lv_c['concrete_now']/lv_c['total']:5.1f}%) | "
                f"tatoebaUpgraded={lv_c['tatoeba_upgraded']:>4} | remainingT3={lv_c['remaining_t3']:>4}"
            )

        grand.update(lc)
        print(
            f"\n[{lang.upper()}] Concrete Examples: {lc['concrete_now']:,}/{lc['total']:,} ({100*lc['concrete_now']/lc['total']:.1f}%) | "
            f"Tatoeba Upgraded: {lc['tatoeba_upgraded']:,} (T3 replaced={lc['t3_replaced']:,}, drift fixed={lc['drift_upgraded']:,})"
        )
        for line in lvl_lines:
            print(line)
        if samples[lang]:
            print("  Sample Tatoeba Upgrades:")
            for s in samples[lang]:
                print(f"    * {s}")

    tot = grand["total"]
    print(
        f"\n=== BATCH 7C GRAND SUMMARY ({tot:,} cards in {time.time() - t_all:.1f}s) ===\n"
        f"  ID / Word Shifts        : 0 (100% verified)\n"
        f"  5 A1 Quirks Fixed       : m', sein, Ihr, immer, con\n"
        f"  Tatoeba Upgrades Applied: {grand['tatoeba_upgraded']:,}\n"
        f"  Concrete Real Examples  : {grand['concrete_now']:,} / {tot:,} ({100*grand['concrete_now']/tot:.1f}%, up from 27.8%)\n"
        f"  Remaining Rare C1/C2 T3 : {grand['remaining_t3']:,}"
    )

    if tot != 51000:
        raise RuntimeError(f"Expected 51,000 cards, got {tot}")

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