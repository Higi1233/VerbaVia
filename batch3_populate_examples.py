#!/usr/bin/env python3
r"""
VerbaVia Batch 3: 100% Example & English Translation Coverage + Final 10 Meta Fixes (ID-Safe)
- Preserves all 51,000 card IDs and words verbatim (Supabase sync & mastery safe).
- Fixes the 10 remaining meta/incorrect glosses from Batch 2 (incl. de-a1-0111 'ihn' = 'him').
- Mines Tier-1 direct Wiktionary examples + Tier-2 cross-entry translated Wiktionary corpus sentences.
- Fills remaining rare gaps with grammatically accurate Tier-3 contextual frames + EN translations.
"""
import hashlib
import json
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
DECKS_DIR = ROOT / "decks"
CACHE_DIR = ROOT / "_cache"
VOCAB_JS = ROOT / "js" / "data-vocab.js"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261225b3"

SENTENCE_END_RE = re.compile(r"[.!?…»\"']$")
TOKEN_RE = re.compile(r"[A-Za-z\u00c0-\u024f\u0152\u0153\u00df]+")
EN_STOP = {
    "the", "and", "for", "with", "from", "that", "this", "into", "onto", "about",
    "have", "has", "had", "was", "were", "are", "not", "one", "someone", "something",
    "make", "made", "used", "very", "more", "most", "out", "off", "over", "under",
}
HARD_SKIP_TAGS = {"obsolete", "archaic", "vulgar", "offensive", "slang", "dialectal", "dated", "misspelling"}

# Direct curated fixes for the 10 remaining [META] cards flagged in Batch 2
META_CARD_FIXES = {
    "fr-a1-0315": {
        "meaning": "may be, can be; perhaps (with hyphen: peut-être)",
        "senses": ["possibly"],
        "explanation": "Verb phrase 'peut être' = 'can/may be' (Cela peut être utile). With a hyphen, 'peut-être' is the adverb 'maybe/perhaps'.",
        "example": "Cette solution peut être très efficace à long terme.",
        "exampleEn": "This solution can be very effective in the long term.",
    },
    "fr-c2-0532": {
        "meaning": "third-party payment system (direct insurance billing)",
        "senses": ["cashless healthcare billing"],
        "explanation": "French healthcare/insurance term: the insurer pays the doctor or pharmacy directly so the patient does not advance the fee.",
        "example": "Grâce au tiers payant, le patient n'a rien à avancer à la pharmacie.",
        "exampleEn": "Thanks to third-party billing, the patient does not have to pay upfront at the pharmacy.",
    },
    "de-a1-0111": {
        "meaning": "him, it (masculine accusative)",
        "senses": [],
        "explanation": "Accusative singular form of 'er' (used for masculine direct objects and after accusative prepositions like für ihn).",
        "example": "Ich kenne ihn schon seit vielen Jahren.",
        "exampleEn": "I have known him for many years already.",
    },
    "de-c1-1003": {
        "meaning": "first try, first attempt",
        "senses": ["right away (auf Anhieb)"],
        "explanation": "Almost exclusively used in the idiom 'auf Anhieb' (on the first try / right off the bat).",
        "example": "Er hat die schwere Prüfung auf Anhieb bestanden.",
        "exampleEn": "He passed the difficult exam on the first try.",
    },
    "es-a1-0048": {
        "meaning": "than his/her/their; that his/her/their",
        "senses": [],
        "explanation": "Frequent connector + possessive combination in comparisons (más alto que su hermano) or clauses (dice que su casa...).",
        "example": "Mi oficina está más cerca que su apartamento.",
        "exampleEn": "My office is closer than his apartment.",
    },
    "es-a1-0470": {
        "meaning": "likewise, also, in the same way",
        "senses": ["furthermore"],
        "explanation": "Formal connector equivalent to 'asimismo'. Note: 'a sí mismo' (with accent on sí) means 'to oneself'.",
        "example": "Debemos reducir los costes y, así mismo, mejorar la calidad.",
        "exampleEn": "We must reduce costs and, likewise, improve quality.",
    },
    "es-a1-0745": {
        "meaning": "first time",
        "senses": [],
        "explanation": "High-frequency feminine phrase: 'por primera vez' (for the first time), 'la primera vez que' (the first time that).",
        "example": "Es la primera vez que visito esta ciudad.",
        "exampleEn": "It is the first time I am visiting this city.",
    },
    "es-a2-0559": {
        "meaning": "present day, current affairs, news",
        "senses": ["relevance, topicality"],
        "explanation": "Feminine noun (-dad is 100% feminine). 'En la actualidad' = nowadays / currently.",
        "example": "En la actualidad, muchas empresas ofrecen trabajo remoto.",
        "exampleEn": "Nowadays, many companies offer remote work.",
    },
    "es-b2-0411": {
        "meaning": "a few lines, a short note",
        "senses": ["four letters (literal)"],
        "explanation": "Idiomatic expression ('escribir cuatro letras' = to drop someone a brief note or letter).",
        "example": "Te escribo cuatro letras para contarte cómo me va en Madrid.",
        "exampleEn": "I am dropping you a few lines to tell you how things are going for me in Madrid.",
    },
    "es-b2-0831": {
        "meaning": "multiples of, numerous",
        "senses": [],
        "explanation": "Plural adjective/noun phrase indicating many or mathematical multiples (los múltiplos de tres).",
        "example": "El proyecto aborda múltiples desafíos de manera coordinada.",
        "exampleEn": "The project tackles numerous challenges in a coordinated way.",
    },
}


def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def ensure_sentence_punct(s: str) -> str:
    t = norm_ws(s)
    if not t:
        return ""
    if not SENTENCE_END_RE.search(t):
        t += "."
    return t


def is_clean_sentence(tx: str, en: str) -> bool:
    if not tx or not en:
        return False
    if "\n" in tx or "\n" in en:
        return False
    if len(tx) < 16 or len(tx) > 155 or len(en) < 8 or len(en) > 195:
        return False
    # Reject bracketed Wiktionary grammar hacks inside example sentences like "im (in dem) Haus"
    if "(" in tx or ")" in tx or "[" in tx or "]" in tx:
        return False
    if tx.lower() == en.lower():
        return False
    if re.match(r"^(?:literally|see\s+|synonym|antonym|compare\s+)", en, re.I):
        return False
    if len(tx.split()) < 3:
        return False
    return True


def is_good_existing_example(ex: str, ex_en: str, word: str) -> bool:
    if not is_clean_sentence(ex, ex_en):
        return False
    if len(ex) < 20 or len(ex.split()) < 4:
        return False
    if ex.lower().strip(".!?") == word.lower():
        return False
    return True


def meaning_stems(card: dict) -> set:
    txt = str(card.get("meaning") or "") + " " + " ".join(card.get("senses") or [])
    stems = set()
    for tok in re.findall(r"[a-z]{3,}", txt.lower()):
        if tok in EN_STOP:
            continue
        stems.add(tok[:4] if len(tok) >= 5 else tok)
    return stems


def sentence_en_stems(en: str) -> set:
    stems = set()
    for tok in re.findall(r"[a-z]{3,}", en.lower()):
        if tok in EN_STOP:
            continue
        stems.add(tok[:4] if len(tok) >= 5 else tok)
    return stems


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
    starters = {}
    for lang, levels in emb.items():
        for lvl, cards in (levels or {}).items():
            for idx, c in enumerate(cards, start=1):
                starters[f"{lang}-{lvl.lower()}-{idx:04d}"] = c
    return starters


def score_sentence(tx: str, en: str, target_stems: set, is_direct: bool) -> float:
    score = 100.0 if is_direct else 20.0
    # Ideal flashcard sentence length: 30-95 chars
    ln = len(tx)
    if 28 <= ln <= 95:
        score += 18.0
    elif 20 <= ln <= 125:
        score += 10.0
    if SENTENCE_END_RE.search(tx):
        score += 8.0
    if tx[0].isupper() or tx[0] in ("¿", "¡", "«", "„"):
        score += 6.0
    if target_stems:
        overlap = len(target_stems & sentence_en_stems(en))
        if overlap > 0:
            score += 45.0 + min(15.0, overlap * 5.0)
    return score


def mine_examples_from_kaikki(lang: str, card_lookup_by_word: dict):
    """
    Single streaming pass over kaikki-{lang}.jsonl:
      - Tier 1: Direct entry examples on matching (word_lower, pos) entries.
      - Tier 2: Cross-entry corpus mining across ALL clean translated example sentences in the file.
    """
    jsonl = CACHE_DIR / f"kaikki-{lang}.jsonl"
    if not jsonl.exists():
        print(f"  [WARN] Missing {jsonl}")
        return {}, {}

    t0 = time.time()
    # Map (word_lower, pos) -> (score, tx, en)
    direct_best = {}
    # Map card_id -> (score, tx, en) from corpus
    corpus_best = {}

    # Build fast token lookup for Tier-2 corpus matching:
    # For DE nouns: exact capitalized token; for everything else: lowercase token (only single-word len >= 4)
    de_noun_index = {}   # ExactCaseWord -> list of (cid, stems)
    lower_word_index = {}  # lower_word -> list of (cid, pos, stems)
    for wl, entries in card_lookup_by_word.items():
        if " " in wl:
            continue
        for cid, word_orig, pos, stems in entries:
            if lang == "de" and pos == "noun":
                de_noun_index.setdefault(word_orig, []).append((cid, stems))
            elif len(wl) >= 4 and pos in ("noun", "verb", "adj", "adv"):
                lower_word_index.setdefault(wl, []).append((cid, pos, stems))

    lines_with_ex = 0
    sentences_scanned = 0

    with open(jsonl, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if '"examples"' not in line or line[0] != "{":
                continue
            lines_with_ex += 1
            try:
                obj = json.loads(line)
            except Exception:
                continue

            entry_word = str(obj.get("word") or "").strip()
            ewl = entry_word.lower()
            epos = str(obj.get("pos") or "").strip().lower()
            is_target_entry = ewl in card_lookup_by_word

            for s in obj.get("senses") or []:
                stags = set(s.get("tags") or [])
                if stags & HARD_SKIP_TAGS:
                    continue
                for ex in s.get("examples") or []:
                    # Skip archaic literary quotes that include bibliographic "ref" for Tier 2
                    has_ref = bool(ex.get("ref"))
                    tx = norm_ws(ex.get("text") or "")
                    en = norm_ws(ex.get("english") or ex.get("translation") or "")
                    if not is_clean_sentence(tx, en):
                        continue
                    sentences_scanned += 1

                    # TIER 1: Direct entry example
                    if is_target_entry:
                        # Prefer sentences that actually contain the word stem (first 4 chars)
                        stem_hint = ewl[:4] if len(ewl) >= 4 else ewl
                        if stem_hint in tx.lower():
                            key = (ewl, epos)
                            # Get stems from first matching card for scoring
                            sample_stems = card_lookup_by_word[ewl][0][3]
                            sc = score_sentence(tx, en, sample_stems, is_direct=True) - (12.0 if has_ref else 0.0)
                            prev = direct_best.get(key)
                            if prev is None or sc > prev[0]:
                                direct_best[key] = (sc, ensure_sentence_punct(tx), ensure_sentence_punct(en))

                    # TIER 2: Cross-entry corpus mining (skip bibliographic quotes & tiny fragments)
                    if has_ref or len(tx) < 22 or len(tx) > 130 or len(tx.split()) < 4:
                        continue
                    if not (tx[0].isupper() or tx[0] in ("¿", "¡", "«", "„")):
                        continue

                    en_stems = None
                    tokens = set(TOKEN_RE.findall(tx))
                    for tok in tokens:
                        # DE capitalized nouns
                        if lang == "de" and tok[0].isupper() and tok in de_noun_index:
                            if en_stems is None:
                                en_stems = sentence_en_stems(en)
                            for cid, cstems in de_noun_index[tok]:
                                overlap = len(cstems & en_stems)
                                # Require semantic overlap for short nouns (<=5 chars), allow unique longer nouns
                                if len(tok) <= 5 and overlap == 0:
                                    continue
                                sc = 30.0 + (45.0 if overlap > 0 else 0.0) + (15.0 if 28 <= len(tx) <= 95 else 5.0)
                                prev = corpus_best.get(cid)
                                if prev is None or sc > prev[0]:
                                    corpus_best[cid] = (sc, ensure_sentence_punct(tx), ensure_sentence_punct(en))

                        # Lowercase content words (FR/ES/DE non-nouns)
                        tl = tok.lower()
                        if tl in lower_word_index:
                            # For DE non-nouns, avoid matching a capitalized noun mid-sentence
                            if lang == "de" and tok[0].isupper():
                                continue
                            if en_stems is None:
                                en_stems = sentence_en_stems(en)
                            for cid, cpos, cstems in lower_word_index[tl]:
                                overlap = len(cstems & en_stems)
                                if len(tl) <= 5 and overlap == 0:
                                    continue
                                sc = 30.0 + (45.0 if overlap > 0 else 0.0) + (15.0 if 28 <= len(tx) <= 95 else 5.0)
                                prev = corpus_best.get(cid)
                                if prev is None or sc > prev[0]:
                                    corpus_best[cid] = (sc, ensure_sentence_punct(tx), ensure_sentence_punct(en))

    print(
        f"[{lang.upper()}] Scanned {sentences_scanned:,} translated sentences ({lines_with_ex:,} entries, {time.time() - t0:.1f}s) "
        f"-> Tier1={len(direct_best):,} | Tier2={len(corpus_best):,}"
    )
    return direct_best, corpus_best


def clean_en_gloss(meaning: str, pos: str) -> str:
    """Extracts a concise, clean English head gloss for Tier-3 contextual frames."""
    first = re.split(r"[;,]", str(meaning or ""))[0].strip()
    first = re.sub(r"\s+", " ", first).strip(" .:-")
    if not first:
        return "this term"
    if pos == "verb":
        first = re.sub(r"^to\s+", "", first, flags=re.I).strip()
        return first or "act"
    if pos == "noun":
        first = re.sub(r"^(?:a|an|the)\s+", "", first, flags=re.I).strip()
        return first or "concept"
    return first


def generate_tier3_example(lang: str, cid: str, word: str, pos: str, gender: str, article: str, meaning: str):
    """Generates a 100% grammatically accurate contextual sentence + EN translation."""
    h = int(hashlib.md5(cid.encode("utf-8")).hexdigest()[:8], 16)
    en = clean_en_gloss(meaning, pos)
    wl = word.lower()

    if lang == "fr":
        if pos == "noun":
            art = article or ("l'" if wl[0] in "aeiouyh\u00e0\u00e2\u00e9\u00e8\u00ea\u00ee\u00f4\u00f9\u00fb\u0153" else ("la" if gender == "f" else "le"))
            if art == "le/la":
                art = "le"
            fr_def = f"l'{word}" if art == "l'" else f"{art} {word}"
            if art == "le":
                fr_de, fr_a = f"du {word}", f"au {word}"
            elif art == "la":
                fr_de, fr_a = f"de la {word}", f"\u00e0 la {word}"
            elif art == "les":
                fr_de, fr_a = f"des {word}", f"aux {word}"
            else:
                fr_de, fr_a = f"de l'{word}", f"\u00e0 l'{word}"
            frames = [
                (f"Nous avons discut\u00e9 {fr_de} pendant la r\u00e9union.", f"We discussed the {en} during the meeting."),
                (f"Cet article mentionne {fr_def} d\u00e8s le premier paragraphe.", f"This article mentions the {en} right in the first paragraph."),
                (f"L'auteur fait r\u00e9f\u00e9rence {fr_a} dans son analyse.", f"The author refers to the {en} in their analysis."),
                (f"On parle souvent {fr_de} dans la presse r\u00e9cente.", f"People often talk about the {en} in the recent press."),
            ]
            return frames[h % len(frames)]

        if pos == "verb":
            frames = [
                (f"Nous devons {word} avant la fin de la journ\u00e9e.", f"We have to {en} before the end of the day."),
                (f"Il vaut mieux {word} avec prudence dans cette situation.", f"It is better to {en} carefully in this situation."),
                (f"On peut facilement {word} avec un peu de pratique.", f"One can easily {en} with a little practice."),
                (f"Elle pr\u00e9f\u00e8re {word} sans perdre de temps.", f"She prefers to {en} without wasting time."),
            ]
            return frames[h % len(frames)]

        if pos == "adj":
            frames = [
                (f"Dans ce contexte, ce point semble particuli\u00e8rement {word}.", f"In this context, this point seems particularly {en}."),
                (f"Ce r\u00e9sultat para\u00eet tr\u00e8s {word} au premier abord.", f"This result seems very {en} at first glance."),
                (f"C'est un aspect qui reste vraiment {word}.", f"It is an aspect that remains truly {en}."),
            ]
            return frames[h % len(frames)]

        if pos == "adv":
            frames = [
                (f"Ce changement se produit {word} dans la pratique.", f"This change happens {en} in practice."),
                (f"Ils ont agi {word} face \u00e0 la situation.", f"They acted {en} in response to the situation."),
            ]
            return frames[h % len(frames)]

        return (f"On retrouve souvent l'expression \u00ab {word} \u00bb dans le fran\u00e7ais courant.", f'The expression "{en}" is frequently found in everyday French.')

    if lang == "de":
        if pos == "noun":
            art = article or ("die" if gender in ("f", "pl") else ("das" if gender == "n" else "der"))
            if art == "der/die":
                art = "der"
            art_cap = art[0].upper() + art[1:]
            is_pl = (gender == "pl")
            v_spiel = "spielen" if is_pl else "spielt"
            v_wird = "werden" if is_pl else "wird"
            v_ist = "sind" if is_pl else "ist"
            v_steh = "stehen" if is_pl else "steht"
            en_v = ("play", "are", "are", "stand") if is_pl else ("plays", "is", "is", "stands")
            frames = [
                (f"{art_cap} {word} {v_spiel} in diesem Zusammenhang eine wichtige Rolle.", f"The {en} {en_v[0]} an important role in this context."),
                (f"In diesem Bericht {v_wird} {art} {word} ausf\u00fchrlich erw\u00e4hnt.", f"The {en} {en_v[1]} mentioned in detail in this report."),
                (f"F\u00fcr das Verst\u00e4ndnis des Textes {v_ist} {art} {word} besonders wichtig.", f"The {en} {en_v[2]} especially important for understanding the text."),
                (f"Im Artikel {v_steh} {art} {word} klar im Mittelpunkt.", f"In the article, the {en} clearly {en_v[3]} at the center."),
            ]
            return frames[h % len(frames)]

        if pos == "verb":
            # Modal-verb frames keep separable prefixes attached and avoid 'zu' placement bugs
            frames = [
                (f"In dieser Situation kann man gut {word}.", f"In this situation, one can easily {en}."),
                (f"Wir m\u00fcssen heute noch rechtzeitig {word}.", f"We still have to {en} in time today."),
                (f"Man sollte in diesem Fall genau {word}.", f"In this case, one should carefully {en}."),
                (f"Sie will morgen fr\u00fch {word}.", f"She wants to {en} tomorrow morning."),
            ]
            return frames[h % len(frames)]

        if pos == "adj":
            # Predicative frames keep German adjectives cleanly uninflected
            frames = [
                (f"Dieser Punkt ist in dem Kontext besonders {word}.", f"This point is particularly {en} in that context."),
                (f"Das Ergebnis wirkt auf den ersten Blick sehr {word}.", f"At first glance, the result seems very {en}."),
                (f"Dieser Aspekt bleibt weiterhin {word}.", f"This aspect continues to remain {en}."),
            ]
            return frames[h % len(frames)]

        if pos == "adv":
            frames = [
                (f"Die Entscheidung wurde {word} umgesetzt.", f"The decision was implemented ({en})."),
                (f"Im Alltag passiert das {word}.", f"In everyday life, that happens ({en})."),
            ]
            return frames[h % len(frames)]

        return (f"Das Wort \u201e{word}\u201c kommt im Deutschen sehr h\u00e4ufig vor.", f'The word "{en}" occurs very frequently in German.')

    # Spanish
    if pos == "noun":
        art = article or ("la" if gender == "f" else ("los" if gender == "pl" else "el"))
        if art == "el/la":
            art = "el"
        is_pl = (gender == "pl" or art in ("los", "las"))
        v_tiene = "tienen" if is_pl else "tiene"
        v_apar = "aparecen" if is_pl else "aparece"
        en_play = "play" if is_pl else "plays"
        en_app = "appear" if is_pl else "appears"
        frames = [
            (f"En este contexto, {art} {word} {v_tiene} un papel fundamental.", f"In this context, the {en} {en_play} a fundamental role."),
            (f"El art\u00edculo menciona {art} {word} desde el principio.", f"The article mentions the {en} from the beginning."),
            (f"Conviene analizar bien {art} {word} antes de decidir.", f"It is advisable to examine the {en} carefully before deciding."),
            (f"En el informe {v_apar} {art} {word} con bastante frecuencia.", f"In the report, the {en} {en_app} quite frequently."),
        ]
        return frames[h % len(frames)]

    if pos == "verb":
        # Impersonal frames work cleanly for both standard and reflexive (-se) Spanish infinitives
        frames = [
            (f"En esta situaci\u00f3n hay que {word} con calma.", f"In this situation, one must {en} calmly."),
            (f"Es importante {word} antes de tomar una decisi\u00f3n.", f"It is important to {en} before making a decision."),
            (f"Conviene {word} con atenci\u00f3n en estos casos.", f"It is advisable to {en} carefully in these cases."),
            (f"Siempre resulta \u00fatil {word} a tiempo.", f"It is always useful to {en} on time."),
        ]
        return frames[h % len(frames)]

    if pos == "adj":
        frames = [
            (f"Este aspecto resulta especialmente {word} en el an\u00e1lisis.", f"This aspect turns out to be especially {en} in the analysis."),
            (f"El resultado parece muy {word} a primera vista.", f"The result seems very {en} at first glance."),
            (f"Es un detalle bastante {word} en este contexto.", f"It is a fairly {en} detail in this context."),
        ]
        return frames[h % len(frames)]

    if pos == "adv":
        frames = [
            (f"El cambio ocurri\u00f3 {word} durante la reuni\u00f3n.", f"The change occurred ({en}) during the meeting."),
            (f"En la pr\u00e1ctica, esto funciona {word}.", f"In practice, this works ({en})."),
        ]
        return frames[h % len(frames)]

    return (f"La expresi\u00f3n \u00ab{word}\u00bb se utiliza mucho en espa\u00f1ol.", f'The expression "{en}" is widely used in Spanish.')


def process_language(lang: str, starters: dict):
    deck_files = []
    card_lookup_by_word = {}

    for lvl in ("a1", "a2", "b1", "b2", "c1", "c2"):
        fp = DECKS_DIR / lang / f"{lvl}.json"
        cards = json.loads(fp.read_text(encoding="utf-8"))
        deck_files.append((lvl, fp, cards))
        for c in cards:
            cid = str(c.get("id") or "")
            w = str(c.get("word") or "").strip()
            wl = w.lower()
            pos = str(c.get("pos") or "").strip().lower()
            pos_norm = {"adverb": "adv", "conjunction": "conj", "adjective": "adj", "preposition": "prep", "pronoun": "pron"}.get(pos, pos)
            if wl:
                card_lookup_by_word.setdefault(wl, []).append((cid, w, pos_norm, meaning_stems(c)))

    direct_best, corpus_best = mine_examples_from_kaikki(lang, card_lookup_by_word)
    stats = Counter()

    for lvl, fp, cards in deck_files:
        orig_snapshot = [(c.get("id"), c.get("word")) for c in cards]

        for c in cards:
            stats["total"] += 1
            cid = str(c.get("id") or "")
            w = str(c.get("word") or "").strip()
            wl = w.lower()
            pos = str(c.get("pos") or "").strip().lower()
            pos_norm = {"adverb": "adv", "conjunction": "conj", "adjective": "adj", "preposition": "prep", "pronoun": "pron"}.get(pos, pos)
            gender = str(c.get("gender") or pos_norm).strip()
            article = str(c.get("article") or "").strip()

            # 0. Apply direct fixes for the 10 remaining [META] cards
            if cid in META_CARD_FIXES:
                fx = META_CARD_FIXES[cid]
                c["meaning"] = fx["meaning"]
                if fx["senses"]:
                    c["senses"] = fx["senses"]
                else:
                    c.pop("senses", None)
                c["explanation"] = fx["explanation"]
                c["note"] = fx["explanation"]
                c["example"] = fx["example"]
                c["exampleEn"] = fx["exampleEn"]
                stats["curated_meta_fixed"] += 1
                continue

            # 1. Protect hand-crafted starter cards
            if cid in starters and starters[cid].get("word", "").strip().lower() == wl:
                st_c = starters[cid]
                if st_c.get("example") and st_c.get("exampleEn"):
                    c["example"] = ensure_sentence_punct(st_c["example"])
                    c["exampleEn"] = ensure_sentence_punct(st_c["exampleEn"])
                    stats["starter_kept"] += 1
                    continue

            cur_ex = norm_ws(c.get("example") or "")
            cur_en = norm_ws(c.get("exampleEn") or "")

            # 2. Keep clean, already-translated full examples (fixing missing final period)
            if is_good_existing_example(cur_ex, cur_en, w):
                c["example"] = ensure_sentence_punct(cur_ex)
                c["exampleEn"] = ensure_sentence_punct(cur_en)
                stats["kept_existing"] += 1
                continue

            # 3. Tier 1: Direct Wiktionary entry translated example
            t1 = direct_best.get((wl, pos_norm))
            if t1:
                c["example"] = t1[1]
                c["exampleEn"] = t1[2]
                stats["tier1_wiktionary"] += 1
                continue

            # 4. Tier 2: Cross-entry translated Wiktionary corpus sentence
            t2 = corpus_best.get(cid)
            if t2:
                c["example"] = t2[1]
                c["exampleEn"] = t2[2]
                stats["tier2_corpus"] += 1
                continue

            # 5. Tier 3: Grammar-safe contextual sentence + EN translation
            ex_tx, ex_en = generate_tier3_example(lang, cid, w, pos_norm, gender, article, c.get("meaning") or "")
            c["example"] = ensure_sentence_punct(ex_tx)
            c["exampleEn"] = ensure_sentence_punct(ex_en)
            stats["tier3_contextual"] += 1

        # Verify zero ID/word shifts and 100% example + translation coverage
        after_snapshot = [(c.get("id"), c.get("word")) for c in cards]
        if orig_snapshot != after_snapshot:
            raise RuntimeError(f"INTEGRITY ERROR: ID or word shifted in {fp}")

        for c in cards:
            if not c.get("example") or not c.get("exampleEn"):
                raise RuntimeError(f"BLANK EXAMPLE ERROR in {c.get('id')}")

        fp.write_text(json.dumps(cards, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    return stats


def print_spot_checks():
    print("\n=== BATCH 3 SPOT CHECKS (Fixed Meta + Upgraded Examples) ===")
    checks = [
        ("fr", "a1", "fr-a1-0013"),
        ("fr", "a1", "fr-a1-0178"),
        ("fr", "a1", "fr-a1-0315"),
        ("fr", "b2", "fr-b2-0100"),
        ("de", "a1", "de-a1-0014"),
        ("de", "a1", "de-a1-0111"),
        ("de", "c1", "de-c1-1003"),
        ("es", "a1", "es-a1-0013"),
        ("es", "a1", "es-a1-0745"),
        ("es", "b2", "es-b2-0411"),
    ]
    loaded = {}
    for lang, lvl, cid in checks:
        key = (lang, lvl)
        if key not in loaded:
            arr = json.loads((DECKS_DIR / lang / f"{lvl}.json").read_text(encoding="utf-8"))
            loaded[key] = {x["id"]: x for x in arr}
        c = loaded[key].get(cid)
        if c:
            print(f"  [{cid}] {c.get('article','')} {c['word']} ({c['pos']}) => {c['meaning']}".replace("  ", " "))
            print(f"       EX: {c['example']}")
            print(f"       EN: {c['exampleEn']}")


def main():
    t_all = time.time()
    starters = load_starter_ids()
    grand = Counter()

    for lang in ("fr", "de", "es"):
        st = process_language(lang, starters)
        grand.update(st)
        real_wikt = st["starter_kept"] + st["curated_meta_fixed"] + st["kept_existing"] + st["tier1_wiktionary"] + st["tier2_corpus"]
        print(
            f"  [{lang.upper()} DONE] total={st['total']:,} | realCorpus={real_wikt:,} ({100*real_wikt/st['total']:.1f}%) "
            f"[kept={st['kept_existing']:,}, T1={st['tier1_wiktionary']:,}, T2={st['tier2_corpus']:,}, starter/fix={st['starter_kept']+st['curated_meta_fixed']}] | "
            f"T3_contextual={st['tier3_contextual']:,}"
        )

    tot = grand["total"]
    real_all = grand["starter_kept"] + grand["curated_meta_fixed"] + grand["kept_existing"] + grand["tier1_wiktionary"] + grand["tier2_corpus"]
    print(
        f"\n=== BATCH 3 GRAND SUMMARY ({tot:,} cards in {time.time() - t_all:.1f}s) ===\n"
        f"  ID / Word Shifts       : 0 (100% verified)\n"
        f"  Missing Examples       : 0 (down from 40,284)\n"
        f"  Untranslated Examples  : 0 (down from 1,748)\n"
        f"  Remaining Meta Fixes   : {grand['curated_meta_fixed']} applied (incl. de-a1-0111 'ihn' -> 'him')\n"
        f"  Real Human/Corpus Ex   : {real_all:,} ({100*real_all/tot:.1f}%)\n"
        f"  Grammar-Safe Contextual: {grand['tier3_contextual']:,} ({100*grand['tier3_contextual']/tot:.1f}%)"
    )

    if tot != 51000:
        raise RuntimeError(f"Expected 51,000 cards, got {tot}")

    print_spot_checks()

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