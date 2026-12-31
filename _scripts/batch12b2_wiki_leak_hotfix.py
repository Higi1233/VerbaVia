#!/usr/bin/env python3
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
CACHE_TAG = "20261231b12b2"

BOILER_PREFIXES = (
    "Cet article mentionne ",
    "L'auteur fait référence ",
    "Nous avons discuté ",
    "On parle souvent ",
    "Für das Verständnis des Textes ",
    "Im Artikel steht ",
    "In diesem Bericht wird ",
    "En el informe aparece ",
    "En este contexto, ",
    "El artículo menciona ",
    "Conviene analizar bien ",
)

def norm_w(w: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(w or "").strip().lower()))

def is_boiler(ex: str) -> bool:
    s = str(ex or "").strip()
    return any(s.startswith(p) for p in BOILER_PREFIXES) or "spielt in diesem Zusammenhang eine wichtige Rolle" in s

# 1. Repair es-a1-0481 (cualquiera) in-place
es_a1_path = DECKS / "es" / "a1.json"
es_a1 = json.loads(es_a1_path.read_text(encoding="utf-8"))
for c in es_a1:
    if c["id"] == "es-a1-0481":
        c.update({
            "pos": "pron",
            "gender": "pron",
            "article": "",
            "meaning": "anyone, anybody; any, whichever",
            "example": "Cualquiera puede aprender un idioma nuevo si practica todos los días.",
            "exampleEn": "Anyone can learn a new language if they practice every day.",
            "explanation": "Pronoun ('anyone') and determiner (shortens to 'cualquier' before a singular noun, e.g., 'cualquier día' = any day).",
        })
        if "note" in c:
            c["note"] = c["explanation"]
        break
assert [c["id"] for c in es_a1] == [f"es-a1-{i:04d}" for i in range(1, 801)], "ID shift in es/a1!"
es_a1_path.write_text(json.dumps(es_a1, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
print("[OK] Repaired es-a1-0481 (cualquiera -> anyone, anybody; any, whichever)")

# 2. Repair de-a2-0826 (Zweiter) in-place
de_a2_path = DECKS / "de" / "a2.json"
de_a2 = json.loads(de_a2_path.read_text(encoding="utf-8"))
for c in de_a2:
    if c["id"] == "de-a2-0826":
        c.update({
            "pos": "noun",
            "gender": "m",
            "article": "der",
            "meaning": "second place, runner-up; second one (masc.)",
            "example": "Nach einem spannenden Finale wurde er Zweiter und gewann die Silbermedaille.",
            "exampleEn": "After an exciting final he finished second and won the silver medal.",
            "explanation": "Nominalized ordinal adjective (der Zweite / ein Zweiter; feminine: Zweite) for second place or a runner-up.",
        })
        if "note" in c:
            c["note"] = c["explanation"]
        break
assert [c["id"] for c in de_a2] == [f"de-a2-{i:04d}" for i in range(1, 901)], "ID shift in de/a2!"
de_a2_path.write_text(json.dumps(de_a2, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
print("[OK] Repaired de-a2-0826 (Zweiter -> second place, runner-up)")

# 3. Replace de-b1-0458 (Mercedes brand leak) in-place with a unique B1 German expression
de_words = set()
for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
    for c in json.loads((DECKS / "de" / f"{lv}.json").read_text(encoding="utf-8")):
        if c["id"] != "de-b1-0458":
            de_words.add(norm_w(c.get("word")))

DE_CANDIDATES = [
    ("im Prinzip", "adv", "adv", "", "/ɪm pʁɪnˈtsiːp/", "in principle, basically", "Im Prinzip stimme ich deinem Vorschlag zu, aber wir sollten die Details noch prüfen.", "In principle I agree with your proposal, but we should still check the details.", "High-frequency B1-B2 discourse phrase for qualified agreement."),
    ("unter Umständen", "adv", "adv", "", "/ˈʊntɐ ˈʊmʃtɛndn̩/", "possibly, under certain circumstances", "Unter Umständen müssen wir den Termin auf nächste Woche verschieben.", "Under certain circumstances we may have to move the appointment to next week.", "Formal hedging phrase taking Dative plural ('Umstände')."),
    ("im Grunde genommen", "adv", "adv", "", "/ɪm ˈɡʁʊndə ɡəˈnɔmən/", "basically, fundamentally, essentially", "Im Grunde genommen meinen wir beide genau dasselbe.", "Basically we both mean the exact same thing.", "Natural B1-B2 spoken and written clarifier."),
]
chosen = next((row for row in DE_CANDIDATES if norm_w(row[0]) not in de_words), None)
assert chosen is not None, "No unique DE B1 replacement available!"

de_b1_path = DECKS / "de" / "b1.json"
de_b1 = json.loads(de_b1_path.read_text(encoding="utf-8"))
for idx, c in enumerate(de_b1):
    if c["id"] == "de-b1-0458":
        w, pos, gender, art, ipa, meaning, ex, ex_en, expl = chosen
        assert w.lower() in ex.lower()
        de_b1[idx] = {
            "id": "de-b1-0458", "lang": "de", "level": "B1",
            "word": w, "pos": pos, "gender": gender, "article": art,
            "ipa": ipa, "meaning": meaning, "example": ex, "exampleEn": ex_en, "explanation": expl,
        }
        print(f"[OK] Replaced de-b1-0458 (Mercedes -> {w!r})")
        break
assert [c["id"] for c in de_b1] == [f"de-b1-{i:04d}" for i in range(1, 1601)], "ID shift in de/b1!"
de_b1_path.write_text(json.dumps(de_b1, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

# 4. Bump caches
html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", INDEX_HTML.read_text(encoding="utf-8"))
INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")
sw = SW_JS.read_text(encoding="utf-8")
sw = re.sub(r"const\s+CACHE_VERSION\s*=\s*'[^']+';", lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';", sw)
sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
SW_JS.write_text(sw, encoding="utf-8", newline="\n")

# 5. Strict 51,000-card QA + A1-B1 0-wiki-leak verification
for lang in ("fr", "de", "es"):
    seen = set()
    for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
        cards = json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8"))
        for c in cards:
            nw = norm_w(c.get("word"))
            assert nw not in seen, f"Duplicate in {lang}/{lv}: {c['word']}"
            seen.add(nw)
            if lv in ("a1", "a2", "b1"):
                blob = f"{c.get('meaning','')} {c.get('example','')} {c.get('exampleEn','')}"
                assert not re.search(r"(please add an english|rfquote|\{\{)", blob, re.I), f"Wiki leak survived: {c['id']}"
    print(f"[PASS] {lang.upper()} A1-C2: 0 duplicates ({len(seen):,} cards), 0 A1-B1 wiki leaks")

res = subprocess.run(["node", "--check", str(SW_JS)], capture_output=True, text=True)
if res.returncode != 0:
    raise RuntimeError(res.stderr)
print(f"[PASS] node --check sw.js ({CACHE_TAG})")

# 6. Inspect remaining B1 boilerplate breakdown
print("\n=== REMAINING B1 BOILERPLATE BREAKDOWN ===")
for lang in ("de", "fr", "es"):
    cards = json.loads((DECKS / lang / "b1.json").read_text(encoding="utf-8"))
    rem = [c for c in cards if is_boiler(c.get("example", ""))]
    hyph = [c for c in rem if "-" in str(c.get("word", ""))]
    multi = [c for c in rem if "-" not in str(c.get("word", "")) and " " in str(c.get("word", ""))]
    single = [c for c in rem if "-" not in str(c.get("word", "")) and " " not in str(c.get("word", ""))]
    print(f"  [{lang.upper()} B1] total={len(rem)} (hyphen={len(hyph)}, multiword={len(multi)}, single={len(single)})")
    if lang == "de":
        for c in rem:
            print(f"    {c['id']} {c['word']:<24} ({c.get('pos','')}) = {str(c.get('meaning',''))[:48]}")
    else:
        for grp_lbl, arr in (("single", single), ("multi", multi[:8]), ("hyph", hyph[:8])):
            if arr:
                sample = " | ".join(f"{c['id']}:{c['word']}" for c in arr[:8])
                print(f"    {grp_lbl:<6} ({len(arr):>3}): {sample}")