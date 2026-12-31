#!/usr/bin/env python3
import json
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
DECKS = ROOT / "decks"
INDEX_HTML = ROOT / "index.html"
SW_JS = ROOT / "sw.js"
CACHE_TAG = "20261231b11d2"

PATCHES = {
    ("es", "a2", "es-a2-0522"): {
        "meaning": "slope, hill, incline",
        "example": "El coche subió la cuesta con mucha dificultad bajo la lluvia.",
        "exampleEn": "The car went up the slope with great difficulty in the rain.",
        "explanation": "Feminine noun (la cuesta) meaning slope or hill ('cuesta arriba' = uphill). Do not confuse with 'cuesta' (it costs, from costar).",
    },
    ("es", "a2", "es-a2-0258"): {
        "meaning": "fiscal, tax-related; prosecutor (el/la fiscal)",
        "example": "El año fiscal termina en diciembre para la mayoría de las empresas.",
        "exampleEn": "The fiscal year ends in December for most companies.",
        "explanation": "Invariable adjective ('fiscal, tax-related'); as a noun, 'el/la fiscal' means public prosecutor.",
    },
    ("de", "a2", "de-a2-0721"): {
        "meaning": "warm; including heating/utilities (rent)",
        "example": "Im Sommer ist es hier angenehm warm, und meine Wohnung kostet 800 Euro warm.",
        "exampleEn": "In summer it is pleasantly warm here, and my apartment costs 800 euros including utilities.",
        "explanation": "Core adjective ('warm'); in German housing ads, 'warm' (Warmmiete) means rent including heating and utilities (contrast: 'kalt').",
    },
    ("fr", "a2", "fr-a2-0343"): {
        "meaning": "via, through, by way of",
        "example": "Nous avons envoyé le dossier complet via la plateforme en ligne.",
        "exampleEn": "We sent the complete file via the online platform.",
        "explanation": "Invariable preposition borrowed from Latin meaning 'by way of' or 'through'.",
    },
}

by_deck = {}
for (lang, lv, cid), upd in PATCHES.items():
    by_deck.setdefault((lang, lv), {})[cid] = upd

for (lang, lv), items in by_deck.items():
    fp = DECKS / lang / f"{lv}.json"
    cards = json.loads(fp.read_text(encoding="utf-8"))
    assert len(cards) == 900, f"{lang}/{lv} length != 900"
    patched = 0
    for c in cards:
        cid = c["id"]
        if cid in items:
            upd = items[cid]
            assert c["word"].lower() in upd["example"].lower(), f"Word {c['word']} missing from new example"
            for k, v in upd.items():
                c[k] = v
            if "note" in c and "explanation" in upd:
                c["note"] = upd["explanation"]
            patched += 1
    assert patched == len(items), f"Expected {len(items)} patches in {lang}/{lv}, applied {patched}"
    assert [c["id"] for c in cards] == [f"{lang}-{lv}-{i:04d}" for i in range(1, 901)], f"ID shift in {lang}/{lv}!"
    fp.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"[OK] Patched {patched} card(s) in decks/{lang}/{lv}.json (0 ID shifts)")

html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", INDEX_HTML.read_text(encoding="utf-8"))
INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")

sw = SW_JS.read_text(encoding="utf-8")
sw = re.sub(r"const\s+CACHE_VERSION\s*=\s*'[^']+';", lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';", sw)
sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
SW_JS.write_text(sw, encoding="utf-8", newline="\n")

res = subprocess.run(["node", "--check", str(SW_JS)], capture_output=True, text=True)
if res.returncode != 0:
    raise RuntimeError(res.stderr)
print(f"[PASS] Hotfix verified & bumped to verbavia-{CACHE_TAG}")