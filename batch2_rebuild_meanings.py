#!/usr/bin/env python3
r"""
VerbaVia Batch 2: Meaning, Structured Senses, Explanation & IPA Overhaul (100% ID-Safe)
- Preserves all 51,000 card IDs and words verbatim (Supabase sync & mastery safe).
- Splits raw Wiktionary glosses into clean `meaning`, `senses[]`, and `explanation` (mirrored to `note`).
- Applies curated overrides to high-frequency A1/A2 function words & multi-word traps.
- Backfills missing IPA from local C:\VerbaVia\_cache\kaikki-*.jsonl.
"""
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
CACHE_TAG = "20261225b2"

WORD_FAST_RE = re.compile(r'"word"\s*:\s*"([^"\\]+)"')

HARD_SKIP_TAGS = {
    "obsolete", "archaic", "misspelling", "letter", "symbol",
    "nonstandard", "form-of", "alt-of", "abbreviation", "initialism",
    "acronym", "clipping", "surname", "given-name", "proper-noun",
}
SOFT_SKIP_TAGS = {"dated", "rare", "dialectal", "regional", "vulgar", "slang", "offensive", "derogatory", "historical"}
REGISTER_TAGS = {"formal", "colloquial", "figurative", "literary", "informal", "reflexive", "transitive", "intransitive"}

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

# Curated A1/A2 function words & multi-word expressions whose Wiktionary glosses are overly academic or broken
CURATED_OVERRIDES = {
    "fr": {
        ("le", "pron"): ("him, her, it", ["so (replacing a clause or adjective)"], "Direct object pronoun placed before the verb (le/la/les). With être, replaces an adjective or phrase."),
        ("la", "pron"): ("her, it (feminine)", [], "Feminine singular direct object pronoun placed before the conjugated verb."),
        ("les", "pron"): ("them", [], "Plural direct object pronoun (masculine or feminine), placed before the verb."),
        ("de", "prep"): ("of, from", ["about, by", "some (partitive)"], "Core preposition of possession, origin, and material. Contracts with le -> du and les -> des."),
        ("en", "prep"): ("in, into, to", ["by (transport)", "made of"], "Used with feminine countries (en France), months/seasons, materials, and transport (en train)."),
        ("en", "pron"): ("some, of it, of them", ["from there"], "Replaces de + noun or quantities (J'en veux = I want some). Placed before the verb."),
        ("y", "pron"): ("there, about it", ["to it, in it"], "Replaces à + thing/place (J'y vais = I'm going there). Never used for people."),
        ("pas", "adv"): ("not", ["no (with pas de)"], "Standard French negation paired with ne (ne ... pas). Spoken French often drops ne."),
        ("plus", "adv"): ("more, -er", ["no longer, anymore (ne ... plus)", "most (le plus)"], "Forms comparatives (plus grand) and superlatives. With ne, means 'no more / no longer'."),
        ("ne", "adv"): ("not (first part of negation)", [], "Paired with pas, jamais, rien, or plus around the conjugated verb (ne ... pas)."),
        ("mon", "det"): ("my (masculine / vowel-initial)", [], "Possessive determiner for masculine singular nouns AND feminine singular nouns starting with a vowel/mute h (mon amie)."),
        ("ton", "det"): ("your (informal, masc. / vowel)", [], "Singular informal possessive for masculine nouns and vowel-initial feminine nouns (ton école)."),
        ("son", "det"): ("his, her, its (masc. / vowel)", [], "Agrees with the possessed noun, not the owner: son livre = his or her book."),
        ("ce", "det"): ("this, that", ["cet (before vowel/mute h)"], "Masculine singular demonstrative determiner. Becomes cet before a vowel or mute h (cet homme)."),
        ("se", "pron"): ("oneself, each other", ["himself, herself, themselves"], "3rd-person reflexive/reciprocal pronoun (se laver = to wash oneself). Contracts to s' before a vowel."),
        ("on", "pron"): ("we (informal), one, people", [], "Takes 3rd-person singular verb endings (on parle). Very common everyday replacement for nous."),
        ("que", "conj"): ("that", ["than (in comparisons)"], "Introduces subordinate clauses (je sais que...) and comparisons (plus grand que). Becomes qu' before a vowel."),
        ("que", "pron"): ("whom, which, that, what", [], "Direct object relative pronoun (le livre que je lis) or interrogative 'what?'."),
        ("qui", "pron"): ("who, which, that", [], "Subject relative pronoun (la personne qui parle) or interrogative 'who?'."),
        ("à la", "prep"): ("to the, at the (feminine)", ["in the style of"], "Preposition à + feminine definite article la (à la maison = at home)."),
        ("à les", "prep"): ("to them (before infinitive)", ["contraction rule: à + les = aux"], "As a preposition + article, à + les ALWAYS contracts to aux. Only appears as à + pronoun les before an infinitive."),
        ("de un", "adv"): ("first of all, firstly", ["for one thing"], "Spoken discourse marker introducing the first point in an argument (followed by de deux)."),
        ("que de", "adv"): ("what a lot of, so many", ["how much (exclamatory)"], "Literary/expressive exclamation before a noun (Que de monde ! = What a crowd!). B2/C1 register."),
        ("pas de", "prep"): ("no, without any", ["not any"], "Replaces un/une/du/de la/des after negation (Je n'ai pas de temps = I have no time)."),
        ("au", "prep"): ("to the, at the, in the (masc.)", [], "Mandatory contraction of à + le before masculine singular consonant-initial nouns (au travail)."),
        ("aux", "prep"): ("to the, at the (plural)", [], "Mandatory contraction of à + les before all plural nouns (aux États-Unis)."),
        ("du", "det"): ("some, of the, from the (masc.)", [], "Mandatory contraction of de + le (partitive 'some' or 'of the' before masculine singular nouns)."),
        ("des", "det"): ("some, of the (plural)", [], "Plural indefinite article ('some') or mandatory contraction of de + les."),
    },
    "de": {
        ("der", "det"): ("the (masculine nom.)", ["the (fem. dat./gen.; plural gen.)"], "Definite article: masculine nominative (der Mann), feminine dative/genitive, or plural genitive."),
        ("der", "pron"): ("who, which, that (masculine)", ["he, that one"], "Masculine relative/demonstrative pronoun (ein Mann, der das kann)."),
        ("die", "det"): ("the (feminine / plural)", [], "Definite article for feminine singular (nom./acc.) and ALL plural nouns (nom./acc.)."),
        ("die", "pron"): ("who, which, that (fem./plural)", ["she, they, those"], "Feminine singular or plural relative/demonstrative pronoun."),
        ("das", "det"): ("the (neuter)", [], "Definite article for neuter singular nouns in nominative and accusative (das Haus)."),
        ("das", "pron"): ("that, which, this (neuter)", [], "Neuter demonstrative or relative pronoun (Das ist gut = That is good)."),
        ("den", "det"): ("the (masc. acc. / plural dat.)", [], "Definite article for masculine accusative (den Mann) and plural dative (den Kindern)."),
        ("den", "pron"): ("whom, which, that (masc. acc.)", [], "Masculine accusative relative or demonstrative pronoun (der Mann, den ich kenne)."),
        ("dem", "det"): ("the (masc./neut. dative)", [], "Definite article for masculine and neuter singular nouns in the dative case (mit dem Zug)."),
        ("und", "conj"): ("and", [], "Coordinating conjunction (Position 0): does NOT change normal German word order."),
        ("in", "prep"): ("in, into, inside", [], "Two-way preposition (Wechselpräposition): Dative = static location (im Haus); Accusative = movement into (ins Haus)."),
        ("auf", "prep"): ("on, onto, upon", ["at, for (in fixed verbs)"], "Two-way preposition: Dative = resting on a surface (auf dem Tisch); Accusative = motion onto (auf den Tisch)."),
        ("für", "prep"): ("for", ["in favor of, in exchange for"], "Always takes the Accusative case (für dich, für den Freund). Contracts with das -> fürs."),
        ("mit", "prep"): ("with, by (means of)", [], "Always takes the Dative case (mit dem Bus, mit meiner Familie)."),
        ("von", "prep"): ("from, of, by", [], "Always takes the Dative case. Contracts with dem -> vom. Marks agent in passive voice."),
        ("zu", "prep"): ("to, at, too", [], "Always takes the Dative case (zum Bahnhof, zur Schule). Before adjectives means 'too' (zu kalt)."),
        ("sie", "pron"): ("she, her, they, them", ["Sie (capitalized) = formal you"], "Lowercase sie = 'she' (sg.) or 'they' (pl.); capitalized Sie = formal 'you' (takes plural verb)."),
        ("nicht", "adv"): ("not", [], "Negates verbs, adjectives, adverbs, and definite nouns (use kein for indefinite nouns)."),
        ("als dass", "conj"): ("rather than, for ... to", ["too ... to (zu + adj + als dass)"], "Triggers verb-final word order and typically Konjunktiv II (Es ist zu spät, als dass wir gehen könnten)."),
        ("wenn nicht", "conj"): ("if not, unless", [], "Conditional negation introducing an exception clause."),
        ("was für", "det"): ("what kind of, what a", [], "Usually followed by ein/eine (Was für ein Buch? = What kind of book?). Case depends on the noun's role."),
        ("zu haben", "adj"): ("available, to be had", [], "Predicative expression (zu + haben): Diese Karten sind noch zu haben = These tickets are still available."),
        ("noch nicht", "adv"): ("not yet", [], "Standard A1 time negation (Ich bin noch nicht fertig = I am not ready yet)."),
    },
    "es": {
        ("de", "prep"): ("of, from", ["about, made of"], "Core preposition of possession, origin, and material. Contracts with el -> del."),
        ("el", "det"): ("the (masculine singular)", ["also before fem. stressed a-"], "Masculine singular definite article. Also used before feminine nouns starting with stressed a-/ha- (el agua)."),
        ("la", "det"): ("the (feminine singular)", [], "Feminine singular definite article (la casa, la ciudad)."),
        ("que", "conj"): ("that, than", [], "Introduces subordinate clauses (dice que...) and comparisons (más grande que). Accent qué = question/exclamation."),
        ("que", "pron"): ("that, which, who", [], "Most common relative pronoun for both people and things."),
        ("en", "prep"): ("in, on, at", ["by (transport: en tren)"], "Covers English 'in', 'on', and 'at' for location, plus transport (en metro)."),
        ("se", "pron"): ("oneself, each other", ["impersonal / passive 'se'"], "Reflexive/reciprocal pronoun, passive/impersonal marker (se habla español), or le/les replacement before lo/la."),
        ("por", "prep"): ("by, through, for, because of", ["per, during, in exchange for"], "Expresses cause, route/motion through, duration, price/exchange, and passive agent. Contrast with para."),
        ("para", "prep"): ("for, in order to, toward", ["by (deadline)"], "Expresses purpose/goal, recipient, destination, and deadlines (para mañana). Contrast with por."),
        ("ya", "adv"): ("already, now", ["anymore (ya no)"], "Indicates completion ('already') or immediacy ('now'). With no (ya no), means 'no longer / anymore'."),
        ("bien", "adv"): ("well, fine, very", [], "Adverb corresponding to bueno. Never confuse bien (adverb) with bueno (adjective)."),
        ("lo", "pron"): ("it, him (direct object)", ["the + adj (lo bueno = the good part)"], "Masculine/neuter direct object pronoun; as neuter article before adjectives forms abstract nouns (lo importante)."),
        ("de que", "conj"): ("that (after verbs/nouns taking de)", [], "Required when the verb or noun governs 'de' (estar seguro de que, la idea de que). Avoid dequeísmo."),
        ("el que", "conj"): ("the one who/that, that", [], "Compound relative pronoun (el que / la que / los que) or nominalizer for clauses."),
        ("a la", "prep"): ("to the, at the (feminine)", ["in the style of (a la española)"], "Preposition a + feminine article la (a la izquierda = on the left)."),
        ("para que", "conj"): ("so that, in order that", [], "ALWAYS triggers the Subjunctive mood when the two clauses have different subjects."),
        ("una de", "adj"): ("a great deal of, loads of", ["one of (fem.)"], "Colloquial intensifier (¡Hay una de gente! = There are so many people!) or literal 'one of'."),
    },
}

DE_SEP_PREFIXES = ("ab", "an", "auf", "aus", "bei", "ein", "fern", "fest", "fort", "her", "hin", "los", "mit", "nach", "statt", "teil", "vor", "weg", "weiter", "zu", "zur\u00fcck", "zusammen")
DE_INSEP_PREFIXES = ("be", "emp", "ent", "er", "ge", "miss", "ver", "zer")


def normalize_ws(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def extract_parens_and_clean(raw: str):
    """
    Separates parenthetical/bracketed clarifications from the core English gloss.
    Returns (clean_core, clarifications_list).
    """
    s = normalize_ws(raw)
    if not s:
        return "", []

    # Drop Wiktionary meta-text first
    for pat in INLINE_META_RES:
        s = pat.sub("", s)

    clarifications = []

    # Extract [bracketed] grammar cues like [with dative], [with accusative]
    def take_bracket(m):
        inner = normalize_ws(m.group(1))
        if inner and len(inner) <= 65 and not re.search(r"see\s+usage|see\s+also", inner, re.I):
            clarifications.append(inner)
        return " "

    s = re.sub(r"\[([^\[\]]{2,80})\]", take_bracket, s)

    # Extract balanced (...) parentheticals cleanly (iterate twice for nested parens)
    for _ in range(2):
        def take_paren(m):
            inner = normalize_ws(m.group(1))
            if not inner:
                return " "
            # Keep tiny optional-word parens like "(up)" only if short? Better: strip all parens from core headline for crisp formatting
            if len(inner) >= 5 and len(inner) <= 85 and not re.search(r"see\s+usage|see\s+also|e\.g\.|i\.e\.", inner, re.I):
                clarifications.append(inner)
            return " "

        s_next = re.sub(r"\(([^()]*)\)", take_paren, s)
        if s_next == s:
            break
        s = s_next

    # Remove any stray unbalanced '(' or ')' or '[' or ']' left by upstream truncation
    s = re.sub(r"\([^)]*$", "", s)
    s = re.sub(r"^[^(]*\)", "", s)
    s = s.replace("(", "").replace(")", "").replace("[", "").replace("]", "")

    # Clean punctuation artifacts
    s = re.sub(r"\s+([,;:!?])", r"\1", s)
    s = re.sub(r"([,;:])\s*([,;:])+", r"\1 ", s)
    s = re.sub(r"\s+", " ", s).strip(" ,;:-.")
    if not s and clarifications:
        s = re.sub(r"[()\[\]]", "", clarifications[0]).strip(" ,;:-.")
    return s, clarifications


def smart_trim(text: str, max_len: int = 58) -> str:
    """Trims cleanly at semicolon, comma, or word boundary. Never cuts mid-word."""
    s = normalize_ws(text).strip(" ,;:-.")
    if len(s) <= max_len:
        return s

    # 1. Try cutting at the last semicolon within limit
    cut = s.rfind(";", 0, max_len + 1)
    if cut >= 14:
        return s[:cut].strip(" ,;:-.")

    # 2. Try cutting at the last comma within limit
    cut = s.rfind(",", 0, max_len + 1)
    if cut >= 14:
        return s[:cut].strip(" ,;:-.")

    # 3. Cut at last space within limit
    cut = s.rfind(" ", 0, max_len + 1)
    if cut >= 12:
        cand = s[:cut].strip(" ,;:-.")
        # Avoid dangling prepositions/articles/conjunctions at the end
        cand = re.sub(r"\b(?:a|an|the|of|to|in|on|for|with|or|and|by|at|as|from|that|which|who)$", "", cand, flags=re.I).strip(" ,;:-.")
        if len(cand) >= 8:
            return cand
    return s[:max_len].strip(" ,;:-.")


def split_gloss_candidates(raw_glosses):
    """
    Takes a list of raw top-level gloss strings and returns:
      (primary_meaning, secondary_senses_list, clarifications_list)
    """
    segments = []
    seen = set()
    clarifications = []
    seen_clar = set()

    for raw in raw_glosses:
        if not raw or META_REJECT_RE.search(raw):
            continue
        core, clars = extract_parens_and_clean(raw)
        for cl in clars:
            cl_low = cl.lower()
            if cl_low not in seen_clar:
                seen_clar.add(cl_low)
                clarifications.append(cl)

        if not core or META_REJECT_RE.search(core):
            continue

        # Split semicolon-delimited meanings into individual candidate phrases
        for part in core.split(";"):
            p = normalize_ws(part).strip(" ,;:-.")
            if len(p) < 2 or META_REJECT_RE.search(p):
                continue
            pl = p.lower()
            if pl not in seen:
                seen.add(pl)
                segments.append(p)

    if not segments:
        # Fallback: salvage from first raw string even if short
        for raw in raw_glosses:
            core, _ = extract_parens_and_clean(raw)
            if core and len(core) >= 2:
                segments.append(core)
                break

    if not segments:
        return "", [], clarifications

    # Build crisp primary meaning (<= 58 chars)
    first = smart_trim(segments[0], 58)
    used_idx = 1
    # If first is a short single word and second is also short, pair them cleanly: e.g. "stake, key challenge"
    if len(segments) > 1 and len(first) <= 22 and "," not in first:
        second = smart_trim(segments[1], 32)
        if second and second.lower() != first.lower() and (len(first) + len(second) + 2) <= 50:
            first = f"{first}, {second}"
            used_idx = 2

    # Build up to 3 distinct secondary senses
    senses = []
    first_tokens = {t.strip().lower() for t in first.split(",")}
    for seg in segments[used_idx:]:
        trimmed = smart_trim(seg, 54)
        if not trimmed or trimmed.lower() in first_tokens or trimmed.lower() == first.lower():
            continue
        if any(trimmed.lower() == x.lower() for x in senses):
            continue
        senses.append(trimmed)
        if len(senses) >= 3:
            break

    return first, senses, clarifications


def morphological_explanation(lang: str, word: str, pos: str, gender: str, article: str) -> str:
    """Generates an accurate, concrete grammar note when Wiktionary provides none."""
    wl = word.lower()

    if pos == "noun":
        if lang == "fr":
            if wl.startswith("h") and article in ("le", "la"):
                return f"Aspirate-h {'masculine' if gender == 'm' else 'feminine'} noun ({article} {word}): no elision or liaison."
            if article == "l'":
                g_lbl = "Masculine" if gender == "m" else ("Feminine" if gender == "f" else "Masc./Fem.")
                return f"{g_lbl} noun eliding to l' before a vowel or mute h; check adjective agreement."
            if gender == "f":
                if wl.endswith(("tion", "sion", "t\u00e9", "ure", "ance", "ence", "ette", "ie")):
                    return f"Feminine noun ({article}) — follows the standard feminine suffix pattern."
                return f"Feminine noun ({article} {word}); adjectives and past participles agree in feminine."
            if gender == "m":
                if wl.endswith(("ment", "age", "isme", "eau", "oir", "eur")):
                    return f"Masculine noun ({article}) — follows a high-reliability masculine suffix pattern."
                if wl.endswith("e"):
                    return f"Masculine noun ({article} {word}) despite ending in -e — memorize with its article."
                return f"Masculine noun ({article} {word}); pair with un / le in active recall."
            return f"French noun ({article} {word})."

        if lang == "de":
            if gender == "f":
                if wl.endswith(("ung", "heit", "keit", "schaft", "t\u00e4t", "ion", "ik", "ei")):
                    return f"Feminine noun (die) — this suffix is 100% feminine in German."
                return f"Feminine noun (die {word}); shifts to der in dative and genitive singular."
            if gender == "n":
                if wl.endswith(("chen", "lein", "ment", "tum", "um")):
                    return f"Neuter noun (das) — follows a standard neuter noun suffix pattern."
                return f"Neuter noun (das {word}); takes dem in dative and des -(e)s in genitive."
            if gender == "m":
                if wl.endswith(("er", "ling", "ismus", "or", "ant", "ist")):
                    return f"Masculine noun (der) — follows a high-frequency masculine suffix pattern."
                return f"Masculine noun (der {word}); shifts to den in accusative and dem in dative."
            return f"German noun ({article} {word}); always capitalized in writing."

        if lang == "es":
            if gender == "f" and article == "el":
                return f"Feminine noun taking 'el' in singular (stressed initial a-); plural uses 'las'."
            if gender == "f":
                if wl.endswith(("ci\u00f3n", "si\u00f3n", "dad", "tad", "tud", "umbre")):
                    return f"Feminine noun (la) — follows a 100% feminine Spanish suffix pattern."
                if wl.endswith("o"):
                    return f"Feminine noun (la {word}) despite ending in -o — high-value gender exception."
                return f"Feminine noun (la {word}); adjectives take feminine agreement."
            if gender == "m":
                if wl.endswith(("ma", "pa", "ta")) and len(wl) > 4:
                    return f"Masculine noun (el {word}) despite ending in -a — memorize with its article."
                return f"Masculine noun (el {word}); adjectives take masculine agreement."
            return f"Spanish noun ({article} {word})."

    if pos == "verb":
        if lang == "fr":
            if wl.endswith("er"):
                return "First-group French verb (-er); check stem-change or spelling shifts in present tense."
            if wl.endswith("ir"):
                return "French -ir verb; check whether it conjugates like finir (-iss-) or irregular partir/venir."
            if wl.endswith("re") or wl.endswith("oir"):
                return "Third-group French verb (-re/-oir); review its irregular stem and past participle."
            return "French verb infinitive; drill its core present, passé composé, and future stems."
        if lang == "de":
            if any(wl.startswith(p) and len(wl) > len(p) + 3 for p in DE_SEP_PREFIXES):
                return "Often separable-prefix German verb: prefix moves to the end in main clauses (Präsens)."
            if any(wl.startswith(p) and len(wl) > len(p) + 3 for p in DE_INSEP_PREFIXES):
                return "Inseparable-prefix German verb: prefix stays attached and Partizip II takes NO ge-."
            return "German verb infinitive (-en); check Perfekt auxiliary (haben vs. sein) and vowel shift."
        if lang == "es":
            if wl.endswith(("arse", "erse", "irse", "\u00edrse")):
                return "Pronominal/reflexive Spanish verb (-se); conjugate with me/te/se/nos/os/se."
            if wl.endswith("ar"):
                return "First-conjugation Spanish verb (-ar); check for e->ie / o->ue stem changes."
            if wl.endswith("er"):
                return "Second-conjugation Spanish verb (-er); check irregular yo and preterite stems."
            if wl.endswith(("ir", "\u00edr")):
                return "Third-conjugation Spanish verb (-ir); watch for stem changes in preterite and subjunctive."
            return "Spanish verb infinitive."

    if pos == "adj":
        if lang == "fr":
            return "French adjective; agrees in gender (-e) and number (-s) with the noun it modifies."
        if lang == "de":
            return "German adjective; uninflected after sein/werden, takes case endings before a noun."
        if lang == "es":
            return "Spanish adjective; agrees in gender and number and usually follows the noun."
    if pos == "adv":
        return "Invariable adverb modifying verbs, adjectives, or whole clauses."
    if pos == "prep":
        if lang == "de":
            return "German preposition; memorize which grammatical case (Accusative, Dative, or Genitive) it governs."
        return "Preposition linking nouns, pronouns, or phrases in time, space, or logic."
    if pos == "conj":
        if lang == "de":
            return "German conjunction; verify whether it keeps normal word order or sends the verb to the end."
        return "Conjunction connecting clauses or ideas; check whether it triggers the subjunctive."
    if pos in ("pron", "det"):
        return "Function word; agrees with the role, gender, and number of its reference noun."
    if pos == "num":
        return "Numeral expressing quantity or order."
    return "Core vocabulary item; learn in context with collocations."


def mine_kaikki_for_lang(lang: str, target_words_lower: set):
    r"""
    Single streaming pass over C:\VerbaVia\_cache\kaikki-{lang}.jsonl.
    Extracts structured glosses, clarifications, plural forms, register tags, and IPA
    for all target words present in our decks.
    """
    jsonl = CACHE_DIR / f"kaikki-{lang}.jsonl"
    if not jsonl.exists():
        print(f"  [WARN] Missing {jsonl} - will clean existing deck fields only.")
        return {}

    t0 = time.time()
    # Map (word_lower, pos) -> best mined dict
    mined = {}
    scanned = 0
    matched = 0

    with open(jsonl, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            scanned += 1
            if not line or line[0] != "{":
                continue

            # Fast pre-filter before json.loads (lossless: backslash strings fall through)
            m_fast = WORD_FAST_RE.search(line)
            if m_fast:
                if m_fast.group(1).lower() not in target_words_lower:
                    continue

            try:
                obj = json.loads(line)
            except Exception:
                continue

            w = str(obj.get("word") or "").strip()
            wl = w.lower()
            if wl not in target_words_lower:
                continue

            pos = str(obj.get("pos") or "").strip().lower()
            if not pos:
                continue

            # Gather top-level senses
            primary_raw = []
            fallback_raw = []
            reg_tags = set()
            for s in obj.get("senses") or []:
                if s.get("form_of") or s.get("alt_of"):
                    continue
                stags = set(s.get("tags") or [])
                if stags & HARD_SKIP_TAGS:
                    continue
                glist = s.get("glosses") or []
                if not glist:
                    continue
                g0 = normalize_ws(glist[0])
                if not g0 or META_REJECT_RE.search(g0):
                    continue
                for rt in (stags & REGISTER_TAGS):
                    reg_tags.add(rt)
                if stags & SOFT_SKIP_TAGS:
                    fallback_raw.append(g0)
                else:
                    primary_raw.append(g0)

            chosen_raw = primary_raw if primary_raw else fallback_raw
            if not chosen_raw:
                continue

            # Extract IPA
            ipa = ""
            for snd in obj.get("sounds") or []:
                val = snd.get("ipa")
                if not val or len(val) > 60:
                    continue
                stags = set(snd.get("tags") or [])
                if not ipa:
                    ipa = val
                if (lang == "fr" and ("France" in stags or "Paris" in stags or "standard" in stags)) or \
                   (lang == "es" and ("Castilian" in stags or "Spain" in stags)) or \
                   (lang == "de" and ("Germany" in stags or "Standard" in stags)):
                    ipa = val
                    break

            # Extract plural form for nouns
            plural = ""
            if pos == "noun":
                for fm in obj.get("forms") or []:
                    ftags = set(fm.get("tags") or [])
                    fw = normalize_ws(fm.get("form") or "")
                    if "plural" in ftags and not (ftags & {"genitive", "dative", "accusative"}) and fw and fw != w and len(fw) <= 38:
                        plural = fw
                        break

            # Extract concise usage note if present
            usage = ""
            for s in obj.get("senses") or []:
                if s.get("note"):
                    u = normalize_ws(s.get("note"))
                    if 10 <= len(u) <= 130:
                        usage = u
                        break

            matched += 1
            key = (wl, pos)
            rec = {
                "word": w,
                "raw_glosses": chosen_raw[:6],
                "ipa": ipa,
                "plural": plural,
                "reg_tags": sorted(reg_tags)[:3],
                "usage": usage,
                "is_primary": bool(primary_raw),
            }
            prev = mined.get(key)
            if prev is None:
                mined[key] = rec
            else:
                # Prefer exact case match for DE nouns (capitalized) / FR+ES lowercase, and richer entries
                prev_score = (2 if prev["is_primary"] else 0) + (1 if prev["ipa"] else 0) + (1 if prev["plural"] else 0) + (2 if (lang == "de" and pos == "noun" and prev["word"][:1].isupper()) or (lang != "de" and prev["word"] == wl) else 0)
                new_score = (2 if rec["is_primary"] else 0) + (1 if rec["ipa"] else 0) + (1 if rec["plural"] else 0) + (2 if (lang == "de" and pos == "noun" and rec["word"][:1].isupper()) or (lang != "de" and rec["word"] == wl) else 0)
                if new_score > prev_score:
                    mined[key] = rec

    print(f"[{lang.upper()}] Mined {len(mined):,} (word, pos) entries from {scanned:,} Kaikki lines ({time.time() - t0:.1f}s)")
    return mined


def load_starter_ids():
    """Returns dict of canonical ID -> starter card from js/data-vocab.js so hand-crafted cards are protected."""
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
                cid = f"{lang}-{lvl.lower()}-{idx:04d}"
                starters[cid] = c
    return starters


def build_explanation(lang, word, pos, gender, article, existing_note, clarifications, plural, reg_tags, usage):
    parts = []
    seen_low = set()

    def add_part(txt):
        t = normalize_ws(txt).strip(" |;:")
        if not t or len(t) < 3:
            return
        # Skip noisy meta references
        if re.search(r"see\s+usage|see\s+also|used\s+other\s+than", t, re.I):
            return
        tl = t.lower()
        if tl in seen_low:
            return
        seen_low.add(tl)
        parts.append(t)

    # Preserve meaningful existing notes (like Secondary (adj): ... or Feminine noun taking 'el')
    if existing_note:
        for seg in str(existing_note).split("|"):
            s = normalize_ws(seg)
            if s and not s.lower().startswith("plural:"):
                add_part(s)

    if plural:
        add_part(f"Plural: {plural}")

    if usage:
        add_part(usage)

    for cl in clarifications[:2]:
        if len(cl) >= 6:
            # Capitalize first letter cleanly
            add_part(cl[0].upper() + cl[1:])

    if reg_tags:
        add_part("Register: " + ", ".join(reg_tags))

    # If still empty or only has a tiny register/plural tag, append crisp grammar rule
    if not parts or (len(parts) == 1 and len(parts[0]) < 24):
        add_part(morphological_explanation(lang, word, pos, gender, article))

    joined = " · ".join(parts)
    if len(joined) > 165:
        joined = smart_trim(joined, 162)
    return joined


def process_language(lang: str, starters: dict):
    # 1. Gather all unique lowercase words in this language's 6 decks
    target_words = set()
    deck_files = []
    for lvl in ("a1", "a2", "b1", "b2", "c1", "c2"):
        fp = DECKS_DIR / lang / f"{lvl}.json"
        cards = json.loads(fp.read_text(encoding="utf-8"))
        deck_files.append((lvl, fp, cards))
        for c in cards:
            w = str(c.get("word") or "").strip().lower()
            if w:
                target_words.add(w)

    # 2. Stream Kaikki JSONL once for this language
    mined = mine_kaikki_for_lang(lang, target_words)
    overrides = CURATED_OVERRIDES.get(lang, {})

    stats = Counter()

    # 3. Upgrade every card in-place, preserving exact id & word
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

            # A. Protect hand-crafted starter cards from js/data-vocab.js
            if cid in starters and starters[cid].get("word", "").strip().lower() == wl:
                st_card = starters[cid]
                c["meaning"] = normalize_ws(st_card.get("meaning") or c.get("meaning") or "")
                expl = normalize_ws(st_card.get("note") or c.get("note") or "")
                if not expl:
                    expl = morphological_explanation(lang, w, pos_norm, gender, article)
                c["explanation"] = expl
                c["note"] = expl
                c.pop("senses", None)
                stats["starter_protected"] += 1
                continue

            # B. Apply curated high-frequency A1/A2 overrides where applicable
            if (wl, pos_norm) in overrides:
                ov_m, ov_senses, ov_expl = overrides[(wl, pos_norm)]
                c["meaning"] = ov_m
                if ov_senses:
                    c["senses"] = ov_senses
                else:
                    c.pop("senses", None)
                c["explanation"] = ov_expl
                c["note"] = ov_expl
                # Backfill IPA if missing
                if not c.get("ipa"):
                    m_rec = mined.get((wl, pos_norm))
                    if m_rec and m_rec["ipa"]:
                        c["ipa"] = m_rec["ipa"]
                        stats["ipa_backfilled"] += 1
                stats["curated_override"] += 1
                continue

            # C. Re-mine structured meaning + senses + explanation from Kaikki
            m_rec = mined.get((wl, pos_norm))
            raw_list = list(m_rec["raw_glosses"]) if m_rec else []
            cur_m = str(c.get("meaning") or "").strip()
            if not raw_list and cur_m:
                raw_list = [cur_m]

            primary, senses, clarifications = split_gloss_candidates(raw_list)
            if not primary:
                fallback_core, fallback_clars = extract_parens_and_clean(cur_m)
                salvaged = fallback_core or re.sub(r"[()\[\]]", "", cur_m)
                primary = smart_trim(salvaged, 58)
                clarifications.extend(fallback_clars)
            primary = re.sub(r"[()\[\]]", "", primary).strip(" ,;:-.")

            c["meaning"] = primary
            if senses:
                c["senses"] = senses
                stats["with_senses"] += 1
            else:
                c.pop("senses", None)

            if not c.get("ipa") and m_rec and m_rec["ipa"]:
                c["ipa"] = m_rec["ipa"]
                stats["ipa_backfilled"] += 1

            expl = build_explanation(
                lang=lang,
                word=w,
                pos=pos_norm,
                gender=gender,
                article=article,
                existing_note=c.get("note") or "",
                clarifications=clarifications,
                plural=(m_rec["plural"] if m_rec else ""),
                reg_tags=(m_rec["reg_tags"] if m_rec else []),
                usage=(m_rec["usage"] if m_rec else ""),
            )
            c["explanation"] = expl
            c["note"] = expl

            # Track post-clean quality metrics
            if len(c["meaning"]) > 65:
                stats["long_gt65"] += 1
            if "(" in c["meaning"] or ")" in c["meaning"]:
                stats["parens_left"] += 1
            if META_REJECT_RE.search(c["meaning"]):
                stats["meta_left"] += 1
                print(f"    [META] {cid} | {w} ({pos_norm}) -> {c['meaning']}")
            if not c["meaning"]:
                stats["empty_meaning"] += 1
            if not c["explanation"]:
                stats["empty_expl"] += 1

        # Strict integrity assertion: zero ID or word shifts allowed
        after_snapshot = [(c.get("id"), c.get("word")) for c in cards]
        if orig_snapshot != after_snapshot:
            raise RuntimeError(f"INTEGRITY ERROR: ID or word shifted in {fp}")

        fp.write_text(json.dumps(cards, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    return stats


def print_spot_checks():
    print("\n=== BATCH 2 SPOT CHECKS (Previously Messy A1 Cards) ===")
    checks = [
        ("fr", "a1", "fr-a1-0015"),
        ("fr", "a1", "fr-a1-0017"),
        ("fr", "a1", "fr-a1-0020"),
        ("fr", "a1", "fr-a1-0039"),
        ("fr", "a1", "fr-a1-0040"),
        ("fr", "a1", "fr-a1-0061"),
        ("de", "a1", "de-a1-0014"),
        ("de", "a1", "de-a1-0022"),
        ("de", "a1", "de-a1-0024"),
        ("de", "a1", "de-a1-0025"),
        ("es", "a1", "es-a1-0013"),
        ("es", "a1", "es-a1-0019"),
        ("es", "a1", "es-a1-0023"),
        ("es", "a1", "es-a1-0040"),
    ]
    loaded = {}
    for lang, lvl, cid in checks:
        key = (lang, lvl)
        if key not in loaded:
            arr = json.loads((DECKS_DIR / lang / f"{lvl}.json").read_text(encoding="utf-8"))
            loaded[key] = {x["id"]: x for x in arr}
        c = loaded[key].get(cid)
        if c:
            s_str = f" | senses={c['senses']}" if c.get("senses") else ""
            print(f"  [{cid}] {c['word']} ({c['pos']}) => {c['meaning']}{s_str}")
            print(f"       Expl: {c.get('explanation', '')}")


def main():
    t_all = time.time()
    starters = load_starter_ids()
    print(f"Loaded {len(starters)} protected hand-crafted starter cards from js/data-vocab.js")

    grand = Counter()
    for lang in ("fr", "de", "es"):
        st = process_language(lang, starters)
        grand.update(st)
        print(
            f"  [{lang.upper()} DONE] total={st['total']:,} | withSenses={st['with_senses']:,} | "
            f"ipaAdded={st['ipa_backfilled']:,} | overrides={st['curated_override']} | "
            f"long>65={st['long_gt65']} | parens={st['parens_left']} | meta={st['meta_left']} | "
            f"emptyM={st['empty_meaning']} | emptyExpl={st['empty_expl']}"
        )

    print(
        f"\n=== BATCH 2 GRAND SUMMARY ({grand['total']:,} cards in {time.time() - t_all:.1f}s) ===\n"
        f"  ID / Word Shifts      : 0 (100% verified)\n"
        f"  Long Meanings (>65)   : {grand['long_gt65']:,} (down from 6,060)\n"
        f"  Parens in Meaning     : {grand['parens_left']:,} (down from 12,420)\n"
        f"  Meta/Inflection Gloss : {grand['meta_left']:,} (down from 64)\n"
        f"  Empty Meanings        : {grand['empty_meaning']:,}\n"
        f"  Empty Explanations    : {grand['empty_expl']:,} (down from 19,916)\n"
        f"  Cards with Senses[]   : {grand['with_senses']:,}\n"
        f"  Missing IPA Backfilled: {grand['ipa_backfilled']:,}"
    )

    if grand["total"] != 51000 or grand["empty_meaning"] > 0 or grand["empty_expl"] > 0 or grand["parens_left"] > 0:
        raise RuntimeError("Batch 2 post-build quality assertion failed!")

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