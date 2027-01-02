#!/usr/bin/env python3
r"""
VerbaVia Batch 15D: Replace fr-a1-0791 (claude) & Repair Confirmed A1-B2 Citation Leaks
- Replaces fr-a1-0791 (claude -> archaic/proper-name collision) in-place with a core A1 French phrase.
- Repairs 15 confirmed A1-B2 bibliographic-citation leaks across FR, DE & ES in-place.
- Fixes fr-b1-0850 (baiser -> safe noun 'kiss' + modern-slang verb warning) & es-b2-1386 (futura -> future).
- Runs a precision zero-false-positive scan for any remaining citation leaks across A1-C2.
"""
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
DECKS = ROOT / "decks"
INDEX_HTML = ROOT / "index.html"
SW_JS = ROOT / "sw.js"
CACHE_TAG = "20261231b15d"


def norm_w(w: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(w or "").strip().lower()))


FR_A1_REPLACEMENTS = [
    ("à bientôt", "intj", "intj", "", "/a bjɛ̃.to/", "see you soon", "Merci pour ton aide aujourd'hui, et à bientôt !", "Thanks for your help today, and see you soon!", "Essential everyday French farewell expression."),
    ("s'il te plaît", "intj", "intj", "", "/s‿il tə plɛ/", "please (informal)", "Passe-moi le sel, s'il te plaît.", "Pass me the salt, please.", "Informal counterpart to 's'il vous plaît' (used with friends and family)."),
    ("de rien", "intj", "intj", "", "/də ʁjɛ̃/", "you're welcome, don't mention it", "Merci beaucoup pour le café ! — De rien, avec plaisir.", "Thank you very much for the coffee! — You're welcome, my pleasure.", "Standard everyday reply to 'merci'."),
    ("à tout à l'heure", "intj", "intj", "", "/a tu.t‿a l‿œʁ/", "see you later (same day)", "Je passe à la banque et je reviens ; à tout à l'heure !", "I'm stopping by the bank and coming right back; see you later!", "Everyday farewell when meeting again later the same day."),
    ("bonne journée", "intj", "intj", "", "/bɔn ʒuʁ.ne/", "have a nice day", "Au revoir madame, je vous souhaite une très bonne journée !", "Goodbye ma'am, have a very nice day!", "Ubiquitous polite daytime farewell in France."),
    ("bon appétit", "intj", "intj", "", "/bɔ̃.n‿a.pe.ti/", "enjoy your meal", "Le déjeuner est servi ; bon appétit à tous !", "Lunch is served; enjoy your meal everyone!", "Classic French greeting before starting a meal."),
    ("avec plaisir", "adv", "adv", "", "/a.vɛk plɛ.ziʁ/", "with pleasure, gladly", "Tu peux m'aider cinq minutes ? — Oui, avec plaisir !", "Can you help me for five minutes? — Yes, gladly!", "Warm, polite everyday response."),
    ("bien sûr", "adv", "adv", "", "/bjɛ̃ syʁ/", "of course, certainly", "Est-ce que tu parles français ? — Oui, bien sûr !", "Do you speak French? — Yes, of course!", "Core A1 affirmative adverbial phrase."),
    ("tout de suite", "adv", "adv", "", "/tu də sɥit/", "right away, immediately", "Je termine cet appel et j'arrive tout de suite.", "I'm finishing this call and coming right away.", "High-frequency A1 temporal expression."),
    ("pas de problème", "intj", "intj", "", "/pɑ də pʁɔ.blɛm/", "no problem", "Désolé pour le petit retard ! — Pas de problème, on commence maintenant.", "Sorry for the slight delay! — No problem, let's start now.", "Natural everyday reassuring expression."),
]

# Confirmed A1-B2 bibliographic citation leaks -> clean in-place patches
PATCHES = {
    ("fr", "a1", "fr-a1-0099"): {
        "example": "Il pleut fort ce matin, donc nous prenons le métro pour aller au travail.",
        "exampleEn": "It is raining hard this morning, so we are taking the metro to go to work.",
    },
    ("fr", "a2", "fr-a2-0279"): {
        "example": "Le guide nous a fait un signe de la main pour indiquer l'entrée du musée.",
        "exampleEn": "The guide made a hand gesture to show us the museum entrance.",
    },
    ("fr", "b1", "fr-b1-0056"): {
        "meaning": "ready-to-wear clothing",
        "example": "Cette maison parisienne présente sa nouvelle collection de prêt-à-porter dès l'automne.",
        "exampleEn": "This Parisian fashion house is presenting its new ready-to-wear collection starting in autumn.",
        "explanation": "Masculine invariable fashion noun (le prêt-à-porter), contrasting with 'haute couture'.",
    },
    ("fr", "b1", "fr-b1-0850"): {
        "pos": "noun",
        "gender": "m",
        "article": "le",
        "meaning": "kiss (noun — NOTE: verb 'baiser' is vulgar slang in modern French; use 'embrasser' to kiss)",
        "example": "Elle a déposé un tendre baiser sur le front de son enfant avant de partir.",
        "exampleEn": "She placed a tender kiss on her child's forehead before leaving.",
        "explanation": "Masculine noun (un baiser = a kiss). Important register trap: NEVER use 'baiser' as a verb for 'to kiss' in modern French (it is vulgar); use 'embrasser'.",
    },
    ("de", "a1", "de-a1-0098"): {
        "example": "Die Würde des Menschen ist unantastbar — so beginnt der erste Artikel des Grundgesetzes.",
        "exampleEn": "Human dignity is inviolable — that is how the first article of the Basic Law begins.",
    },
    ("de", "a1", "de-a1-0117"): {
        "example": "Der ältere Mann auf der Bank liest jeden Morgen in Ruhe die Tageszeitung.",
        "exampleEn": "The older man on the bench quietly reads the daily newspaper every morning.",
    },
    ("de", "a1", "de-a1-0541"): {
        "example": "In dieser milden Küstenregion schneit es im Winter nur sehr selten.",
        "exampleEn": "In this mild coastal region it snows only very rarely in winter.",
    },
    ("de", "a2", "de-a2-0195"): {
        "example": "Meine Großeltern leben in einem ruhigen Dorf mit weniger als tausend Einwohnern.",
        "exampleEn": "My grandparents live in a quiet village with fewer than a thousand inhabitants.",
    },
    ("de", "a2", "de-a2-0236"): {
        "example": "Die Bibliothek öffnet von Montag bis Samstag pünktlich um neun Uhr.",
        "exampleEn": "The library opens punctually at nine o'clock from Monday to Saturday.",
    },
    ("de", "a2", "de-a2-0757"): {
        "meaning": "star",
        "example": "In einer klaren Sommernacht leuchtet jeder einzelne Stern über den Bergen.",
        "exampleEn": "On a clear summer night every single star shines above the mountains.",
    },
    ("de", "b1", "de-b1-0749"): {
        "example": "Das Ministerium für Bildung veröffentlichte heute die neuen Richtlinien für Stipendien.",
        "exampleEn": "The Ministry of Education published the new guidelines for scholarships today.",
    },
    ("es", "a2", "es-a2-0564"): {
        "example": "La periodista entrevistó a tres economistas antes de redactar su reportaje semanal.",
        "exampleEn": "The journalist interviewed three economists before writing her weekly feature.",
    },
    ("es", "b1", "es-b1-0332"): {
        "example": "Esta mañana recibimos buenas noticias: la beca fue aprobada para todo el curso.",
        "exampleEn": "This morning we received good news: the scholarship was approved for the whole academic year.",
    },
    ("es", "b2", "es-b2-1218"): {
        "example": "Es lamentable que el puente histórico permanezca cerrado por falta de mantenimiento.",
        "exampleEn": "It is regrettable that the historic bridge remains closed due to lack of maintenance.",
    },
    ("es", "b2", "es-b2-1386"): {
        "pos": "adj",
        "gender": "f",
        "article": "",
        "meaning": "future, upcoming (feminine of futuro)",
        "example": "La futura estación central conectará cuatro líneas de tren de alta velocidad.",
        "exampleEn": "The future central station will connect four high-speed rail lines.",
        "explanation": "Feminine form of adjective 'futuro' (futuro/futura).",
    },
}

# 1. Pick unique replacement for fr-a1-0791 (claude)
fr_used = set()
for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
    for c in json.loads((DECKS / "fr" / f"{lv}.json").read_text(encoding="utf-8")):
        if c["id"] != "fr-a1-0791":
            fr_used.add(norm_w(c.get("word")))

chosen_a1 = next((row for row in FR_A1_REPLACEMENTS if norm_w(row[0]) not in fr_used), None)
assert chosen_a1 is not None, "No unique FR A1 replacement available for fr-a1-0791!"

# 2. Apply patches grouped by (lang, lv)
by_deck = {("fr", "a1"): {}}
for (lang, lv, cid), upd in PATCHES.items():
    by_deck.setdefault((lang, lv), {})[cid] = upd

expected_lens = {"a1": 800, "a2": 900, "b1": 1600, "b2": 2400}
modified_files = []

for (lang, lv), items in sorted(by_deck.items()):
    fp = DECKS / lang / f"{lv}.json"
    cards = json.loads(fp.read_text(encoding="utf-8"))
    exp_n = expected_lens[lv]
    assert len(cards) == exp_n, f"{lang}/{lv} length != {exp_n}"
    changed = 0
    for idx, c in enumerate(cards):
        cid = c["id"]
        if cid == "fr-a1-0791":
            w, pos, gender, art, ipa, meaning, ex, ex_en, expl = chosen_a1
            assert w.lower() in ex.lower()
            cards[idx] = {
                "id": cid, "lang": "fr", "level": "A1",
                "word": w, "pos": pos, "gender": gender, "article": art,
                "ipa": ipa, "meaning": meaning, "example": ex, "exampleEn": ex_en, "explanation": expl,
            }
            print(f"[OK] Replaced fr-a1-0791 ('claude' -> {w!r})")
            changed += 1
        elif cid in items:
            upd = items[cid]
            assert c["word"].lower() in upd["example"].lower(), f"Target {c['word']!r} missing from {upd['example']!r} ({cid})"
            for k, v in upd.items():
                c[k] = v
            if "note" in c and "explanation" in upd:
                c["note"] = upd["explanation"]
            changed += 1
    assert [c["id"] for c in cards] == [f"{lang}-{lv}-{i:04d}" for i in range(1, exp_n + 1)], f"ID shift in {lang}/{lv}!"
    fp.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    modified_files.append(f"decks/{lang}/{lv}.json")
    print(f"[OK] Saved decks/{lang}/{lv}.json ({changed} card(s) updated, 0 ID shifts)")

# 3. Bump caches
html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", INDEX_HTML.read_text(encoding="utf-8"))
INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")
sw = SW_JS.read_text(encoding="utf-8")
sw = re.sub(r"const\s+CACHE_VERSION\s*=\s*'[^']+';", lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';", sw)
sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
SW_JS.write_text(sw, encoding="utf-8", newline="\n")

# 4. Full 51,000-card duplicate & integrity check
for lang in ("fr", "de", "es"):
    seen = set()
    for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
        for c in json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8")):
            nw = norm_w(c.get("word"))
            assert nw not in seen, f"CROSS-LEVEL DUPLICATE in {lang}/{lv}: {c['word']} ({c['id']})"
            seen.add(nw)
    print(f"[PASS] {lang.upper()} A1-C2: 0 duplicates across {len(seen):,} cards")

res = subprocess.run(["node", "--check", str(SW_JS)], capture_output=True, text=True)
if res.returncode != 0:
    raise RuntimeError(res.stderr)
print(f"[PASS] node --check sw.js ({CACHE_TAG})")

# 5. High-precision scan for ANY remaining TRUE bibliographic citations across A1-C2
STRICT_CITE_RE = re.compile(
    r"(^(?:1[5-9]\d{2}|20[0-2]\d)\s*[,:]"
    r"|,\s*(?:1[5-9]\d{2}|20[0-2]\d)\s*\.?\s*$"
    r"|\b(?:pp?\.\s*\d+|page\s+\d+|vol(?:ume)?\.?\s*\d+|col\.\s*\d+|ISBN|trans\.,|17ᵗʰ Century|Gospel of|Éditions?\s+[A-Z]|Verlag des\b)"
    r")",
    re.UNICODE,
)

print("\n=== PRECISION REMAINING CITATION-LEAK SCAN ===")
for grp, lvs in (("A1–B2", ("a1", "a2", "b1", "b2")), ("C1–C2", ("c1", "c2"))):
    print(f"\n--- {grp} ---")
    for lang in ("fr", "de", "es"):
        hits = []
        for lv in lvs:
            for c in json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8")):
                ex = str(c.get("example") or "").strip()
                ex_en = str(c.get("exampleEn") or "").strip()
                if STRICT_CITE_RE.search(ex):
                    hits.append(c)
                elif re.search(r",\s*(?:1[7-9]\d{2}|20[0-2]\d)\b", ex) and not re.search(r"\b(?:1[7-9]\d{2}|20[0-2]\d)\b", ex_en):
                    hits.append(c)
        print(f"  [{lang.upper()} {grp}] strict citation leaks: {len(hits)}")
        for c in hits[:25]:
            print(f"    {c['id']} {c['word']:<20} = {str(c.get('meaning',''))[:28]:<28} | ex={str(c.get('example',''))[:58]!r}")