#!/usr/bin/env python3
r"""
VerbaVia Batch 15E: Eliminate Remaining A1-B2 (10) & Known C1-C2 (38) Bibliographic Citation Leaks
- Brings A1-B2 across FR, DE & ES to 0 strict bibliographic citation leaks.
- Replaces archaic de-a1-0670 (rechten) & vulgar fr-c2-2449 / de-c1-4060 in-place (0 ID shifts, 0 dups).
- Prints any remaining unprinted DE C1-C2 citation leak (#26) + read-only Batch 16 C1-C2 blunder audit.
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
CACHE_TAG = "20261231b15e"


def norm_w(w: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(w or "").strip().lower()))


# 1. In-place replacements for archaic A1 collision + 2 vulgar C1/C2 slots
REPL_SLOTS = {
    ("de", "a1", "de-a1-0670"): [
        ("auf Wiedersehen", "intj", "intj", "", "/aʊ̯f ˈviːdɐˌzeːən/", "goodbye (formal/standard)", "Vielen Dank für das freundliche Gespräch, und auf Wiedersehen!", "Many thanks for the friendly conversation, and goodbye!", "Standard polite German farewell."),
        ("gern geschehen", "intj", "intj", "", "/ɡɛʁn ɡəˈʃeːən/", "you're welcome, gladly", "Vielen Dank für deine schnelle Hilfe! — Gern geschehen!", "Many thanks for your quick help! — You're welcome!", "Warm everyday response to 'danke'."),
        ("bis bald", "intj", "intj", "", "/bɪs balt/", "see you soon", "Ich rufe dich nächste Woche wieder an — bis bald!", "I'll call you again next week — see you soon!", "Common friendly farewell."),
        ("alles klar", "intj", "intj", "", "/ˈaləs klaːɐ̯/", "all right, got it, understood", "Wir treffen uns um acht am Bahnhof. — Alles klar!", "We're meeting at eight at the station. — Got it!", "Ubiquitous everyday confirmation phrase."),
        ("kein Problem", "intj", "intj", "", "/kaɪ̯n pʁoˈbleːm/", "no problem", "Entschuldigung für die kleine Verspätung! — Kein Problem, wir fangen gerade erst an.", "Sorry for the slight delay! — No problem, we're just starting.", "Everyday reassuring reply."),
        ("gute Nacht", "intj", "intj", "", "/ˈɡuːtə naxt/", "good night", "Es ist schon spät; schlaf gut und gute Nacht!", "It's already late; sleep well and good night!", "Essential evening farewell."),
        ("bis morgen", "intj", "intj", "", "/bɪs ˈmɔʁɡn̩/", "see you tomorrow", "Schönen Feierabend und bis morgen früh im Büro!", "Have a great evening and see you tomorrow morning at the office!", "Everyday workplace and social farewell."),
        ("tut mir leid", "intj", "intj", "", "/tuːt miːɐ̯ laɪ̯t/", "I'm sorry", "Es tut mir leid, dass ich gestern nicht anrufen konnte.", "I'm sorry that I couldn't call yesterday.", "Core A1 apology expression."),
        ("vielen Dank", "intj", "intj", "", "/ˈfiːlən daŋk/", "many thanks, thank you very much", "Vielen Dank für die schnelle Antwort und die hilfreichen Tipps!", "Many thanks for the quick reply and helpful tips!", "Standard polite expression of gratitude."),
    ],
    ("fr", "c2", "fr-c2-2449"): [
        ("à bon escient", "adv", "adv", "", "/a bɔ̃.n‿ɛs.jɑ̃/", "wisely, judiciously, advisedly", "Utiliser ces données statistiques à bon escient renforce considérablement la démonstration.", "Using this statistical data wisely strengthens the proof considerably.", "Refined C2 adverbial idiom ('à bon escient')."),
        ("de but en blanc", "adv", "adv", "", "/də by.t‿ɑ̃ blɑ̃/", "point-blank, abruptly, out of the blue", "Il lui a annoncé sa démission de but en blanc dès le début de l'entretien.", "He announced his resignation point-blank right at the start of the meeting.", "Idiomatic C2 expression."),
        ("sans coup férir", "adv", "adv", "", "/sɑ̃ ku fe.ʁiʁ/", "effortlessly, without striking a blow", "L'équipe a remporté les trois premières manches sans coup férir.", "The team won the first three rounds effortlessly.", "Elevated literary/press C2 idiom."),
        ("à brûle-pourpoint", "adv", "adv", "", "/a bʁyl.puʁ.pwɛ̃/", "point-blank, unexpectedly", "Le journaliste lui a posé une question très directe à brûle-pourpoint.", "The journalist asked him a very direct question point-blank.", "Classic C2 figurative adverbial phrase."),
        ("au prorata", "adv", "adv", "", "/o pʁɔ.ʁa.ta/", "pro rata, proportionally", "Les charges communes sont réparties équitablement au prorata de la surface occupée.", "Shared costs are allocated fairly pro rata according to occupied floor area.", "Formal finance and legal expression."),
        ("à corps perdu", "adv", "adv", "", "/a kɔʁ pɛʁ.dy/", "headlong, wholeheartedly, with total abandon", "Elle s'est lancée à corps perdu dans la rédaction de sa thèse doctorale.", "She threw herself wholeheartedly into writing her doctoral thesis.", "Expressive C2 literary adverbial phrase."),
    ],
    ("de", "c1", "de-c1-4060"): [
        ("den Ausschlag geben", "verb", "verb", "", "/deːn ˈaʊ̯sʃlaːk ˈɡeːbn̩/", "to be the decisive factor, to tip the scales", "Am Ende dürfte die praktische Projekterfahrung bei der Auswahl den Ausschlag geben.", "In the end practical project experience should be the decisive factor in the selection.", "Polished C1 German business and debate idiom."),
        ("zu Buche schlagen", "verb", "verb", "", "/tsuː ˈbuːxə ˈʃlaːɡn̩/", "to make itself felt financially, to carry weight on the books", "Die gestiegenen Energiekosten werden im Jahresabschluss deutlich zu Buche schlagen.", "The higher energy costs will show up markedly in the annual financial statements.", "Signature German finance/economics FVG."),
        ("im Einklang stehen", "verb", "verb", "", "/ɪm ˈaɪ̯nklaŋ ˈʃteːən/", "to be in harmony / in line with (mit + Dat)", "Wirtschaftliches Wachstum sollte langfristig mit ökologischen Zielen im Einklang stehen.", "Economic growth should be in harmony with ecological goals in the long run.", "Elevated Goethe C1 essay FVG."),
        ("auf dem Prüfstand stehen", "verb", "verb", "", "/aʊ̯f deːm ˈpʁyːfʃtant ˈʃteːən/", "to be under scrutiny, to be put to the test", "Nach dem neuen Gutachten werden die bisherigen Sicherheitsstandards erneut auf dem Prüfstand stehen.", "Following the new report existing safety standards will once again be under scrutiny.", "High-frequency German press and policy idiom."),
        ("ad absurdum führen", "verb", "verb", "", "/at apˈzʊʁdʊm ˈfyːʁən/", "to reduce to absurdity, to refute completely", "Ein einziges klares Gegenbeispiel kann eine fehlerhafte Hypothese sofort ad absurdum führen.", "A single clear counterexample can immediately reduce a flawed hypothesis to absurdity.", "Academic and rhetorical C1/C2 expression."),
        ("auf tönernen Füßen stehen", "verb", "verb", "", "/aʊ̯f ˈtøːnɐnən ˈfyːsn̩ ˈʃteːən/", "to stand on shaky ground (lit. feet of clay)", "Ohne verlässliche Datenbasis wird jede strategische Prognose auf tönernen Füßen stehen.", "Without a reliable data foundation any strategic forecast will stand on shaky ground.", "Classic C1/C2 journalistic metaphor."),
    ],
}

# 2. In-place repairs for 45 confirmed citation leaks (9 A1-B2 + 36 C1-C2)
PATCHES = {
    # --- A1-B2 (9 remaining + de-a1-0670 above = 10/10) ---
    ("fr", "b1", "fr-b1-1418"): {
        "example": "Dans le secteur de la finance européenne, tout ce petit monde finit toujours par se croiser.",
        "exampleEn": "In the European finance sector, everyone in that small world always ends up crossing paths.",
    },
    ("de", "b1", "de-b1-1006"): {
        "meaning": "to cause, to give (Freude/Probleme bereiten); to prepare",
        "example": "Die gründliche Vorbereitung sollte den Kandidaten keine großen Probleme bereiten.",
        "exampleEn": "The thorough preparation should not cause the candidates any major problems.",
    },
    ("de", "b1", "de-b1-1174"): {
        "meaning": "drained, weak, exhausted; matte, dull; checkmate (chess)",
        "example": "Nach dem langen Flug fühlte er sich etwas matt und trank zuerst ein großes Glas Wasser.",
        "exampleEn": "After the long flight he felt a bit drained and first drank a large glass of water.",
    },
    ("de", "b1", "de-b1-1413"): {
        "meaning": "young talent, next generation, offspring, new baby",
        "example": "Der Verein investiert gezielt in seinen jungen Nachwuchs und stellt erfahrene Trainer ein.",
        "exampleEn": "The club invests specifically in its young talent and hires experienced coaches.",
        "explanation": "Masculine collective noun (der Nachwuchs; no plural), used for both rising talent and children/offspring.",
    },
    ("de", "b2", "de-b2-0284"): {
        "example": "Viele halten dieses umständliche Papierverfahren heute für völlig überlebt.",
        "exampleEn": "Many consider this cumbersome paper procedure completely outdated today.",
    },
    ("de", "b2", "de-b2-0737"): {
        "meaning": "steed, horse (literary/elevated; idiom: auf hohem Ross sitzen)",
        "example": "Im historischen Roman ritt der Bote auf einem schnellen Ross bis zur nächsten Burg.",
        "exampleEn": "In the historical novel the messenger rode on a fast steed to the next castle.",
    },
    ("de", "b2", "de-b2-1622"): {
        "example": "Die Allgemeine Erklärung der Menschenrechte verbietet jede Form von Folter weltweit ohne Ausnahme.",
        "exampleEn": "The Universal Declaration of Human Rights prohibits every form of torture worldwide without exception.",
    },
    ("de", "b2", "de-b2-2067"): {
        "example": "Die frische Bergluft nach der Wanderung weckt sofort einen gesunden Appetit.",
        "exampleEn": "The fresh mountain air after the hike immediately awakens a healthy appetite.",
    },
    ("de", "b2", "de-b2-2277"): {
        "example": "Vor dem wichtigen Meeting prüfte die Projektleiterin noch einmal sämtliche Kennzahlen.",
        "exampleEn": "Before the important meeting the project lead checked all key metrics one more time.",
    },

    # --- FR C1-C2 (9 repairs + fr-c2-2449 above = 10/10) ---
    ("fr", "c1", "fr-c1-0448"): {
        "example": "Il ne faut pas céder à la mauvaise honte lorsqu'on ose pratiquer une langue étrangère.",
        "exampleEn": "One must not give in to false modesty when daring to practice a foreign language.",
    },
    ("fr", "c1", "fr-c1-0923"): {
        "example": "Le dimanche après-midi, ils aiment promener leur chien le long du canal.",
        "exampleEn": "On Sunday afternoons they like to walk their dog along the canal.",
    },
    ("fr", "c1", "fr-c1-2317"): {
        "example": "Un barème transparent évite toute décision arbitraire lors de l'évaluation.",
        "exampleEn": "A transparent rubric avoids any arbitrary decision during grading.",
    },
    ("fr", "c2", "fr-c2-1002"): {
        "example": "L'imprimeur a soigneusement vérifié les couleurs avant de lancer le tirage final.",
        "exampleEn": "The printer carefully checked the colors before starting the final print run.",
    },
    ("fr", "c2", "fr-c2-3541"): {
        "example": "L'étude sociologique analyse l'évolution du célibat dans les grandes métropoles européennes.",
        "exampleEn": "The sociological study analyzes the evolution of single life across major European cities.",
    },
    ("fr", "c2", "fr-c2-3998"): {
        "pos": "noun",
        "gender": "f",
        "article": "la",
        "meaning": "quail (small game bird)",
        "example": "En automne, cette petite caille migratrice traverse la Méditerranée vers le sud.",
        "exampleEn": "In autumn this small migratory quail crosses the Mediterranean toward the south.",
        "explanation": "Feminine bird noun (la caille; plural: les cailles).",
    },
    ("fr", "c2", "fr-c2-4000"): {
        "example": "Sur la plage rocheuse, un petit bernard-l'ermite s'est rapidement glissé dans une coquille vide.",
        "exampleEn": "On the rocky beach a small hermit crab quickly slipped into an empty shell.",
    },
    ("fr", "c2", "fr-c2-4223"): {
        "example": "Les penseurs des Lumières ont consacré leurs écrits à combattre le fanatisme et l'intolérance.",
        "exampleEn": "Enlightenment thinkers devoted their writings to fighting fanaticism and intolerance.",
    },
    ("fr", "c2", "fr-c2-5139"): {
        "example": "Tout déchet radioactif exige un confinement rigoureux et un suivi scientifique à très long terme.",
        "exampleEn": "Any radioactive waste requires strict containment and very long-term scientific monitoring.",
    },

    # --- DE C1-C2 (24 repairs + de-c1-4060 above = 25/26 printed) ---
    ("de", "c1", "de-c1-0044"): {
        "example": "Wenn das Küchenmesser stumpf ist, sollte man es rechtzeitig schärfen.",
        "exampleEn": "When the kitchen knife is dull, one should sharpen it in time.",
    },
    ("de", "c1", "de-c1-0642"): {
        "example": "Die erfolgreiche Realisierung des neuen Verkehrsprojekts erfordert enge Abstimmung zwischen allen Behörden.",
        "exampleEn": "The successful implementation of the new transit project requires close coordination among all authorities.",
    },
    ("de", "c1", "de-c1-0805"): {
        "example": "Auf dem ruhigen Heimweg durch den Park ordnete sie ihre Gedanken nach dem langen Arbeitstag.",
        "exampleEn": "On the quiet way home through the park she gathered her thoughts after the long workday.",
    },
    ("de", "c1", "de-c1-1741"): {
        "example": "Nach der jahrelangen Restaurierung erstrahlt der historische Konzertsaal wieder in seiner alten Pracht.",
        "exampleEn": "After years of restoration the historic concert hall shines once again in its former splendor.",
    },
    ("de", "c1", "de-c1-1911"): {
        "example": "Die Auszahlung des Stipendiums erfolgt jeweils am ersten Werktag des Monats.",
        "exampleEn": "The scholarship disbursement takes place on the first business day of each month.",
    },
    ("de", "c1", "de-c1-2481"): {
        "example": "Die plötzliche Stille in dem sonst belebten Viertel wirkte am Sonntagmorgen fast ungewohnt.",
        "exampleEn": "The sudden quiet in the otherwise lively neighborhood felt almost unusual on Sunday morning.",
    },
    ("de", "c1", "de-c1-2720"): {
        "example": "Im Konzertsaal schlossen viele Zuhörer die Augen, um den feinen Violinenklängen aufmerksam zu lauschen.",
        "exampleEn": "In the concert hall many listeners closed their eyes to listen intently to the delicate violin tones.",
    },
    ("de", "c1", "de-c1-2921"): {
        "example": "Das Grundgesetz schützt das Recht jedes Einzelnen auf die freie Entfaltung seiner Persönlichkeit.",
        "exampleEn": "The Basic Law protects every individual's right to the free development of their personality.",
    },
    ("de", "c1", "de-c1-3556"): {
        "example": "Gute Beratung muss über reine Theorie hinausgehen und konkret umsetzbare Schritte liefern.",
        "exampleEn": "Good consulting must go beyond pure theory and deliver concretely actionable steps.",
    },
    ("de", "c1", "de-c1-3731"): {
        "example": "Ein gepflegtes Äußeres hinterlässt im Vorstellungsgespräch oft einen ruhigen ersten Eindruck.",
        "exampleEn": "A neat outward appearance often leaves a composed first impression in a job interview.",
    },
    ("de", "c1", "de-c1-3884"): {
        "example": "Die schrittweise Implementierung des neuen Buchhaltungssystems verlief ohne Datenverlust.",
        "exampleEn": "The phased implementation of the new accounting system proceeded without data loss.",
    },
    ("de", "c1", "de-c1-3999"): {
        "example": "Die Europäische Union ist ein historisch einzigartiges politisches und wirtschaftliches Gebilde.",
        "exampleEn": "The European Union is a historically unique political and economic entity.",
    },
    ("de", "c1", "de-c1-4158"): {
        "example": "Durch offene Gespräche gelang es beiden Seiten, ihre tiefen Meinungsverschiedenheiten zu überbrücken.",
        "exampleEn": "Through open talks both sides managed to bridge their deep differences of opinion.",
    },
    ("de", "c2", "de-c2-0163"): {
        "example": "Im Mittelalter diente der Pranger auf dem Marktplatz zur öffentlichen Bloßstellung Verurteilter.",
        "exampleEn": "In the Middle Ages the pillory on the market square served to publicly shame convicted people.",
    },
    ("de", "c2", "de-c2-0386"): {
        "example": "Die neue Forschungsabteilung will die Entwicklung leistungsfähiger Speicherbatterien gezielt vorantreiben.",
        "exampleEn": "The new research division aims to push forward the development of high-capacity storage batteries.",
    },
    ("de", "c2", "de-c2-1080"): {
        "example": "Viele Menschen halten Neugier für eine Haltung, die man lebenslänglich pflegen sollte.",
        "exampleEn": "Many people consider curiosity an attitude one should cultivate for life.",
    },
    ("de", "c2", "de-c2-1392"): {
        "example": "Schon von weitem weist der spitze Kirchturm den Wanderern den Weg ins Tal.",
        "exampleEn": "Already from afar the pointed steeple shows hikers the way into the valley.",
    },
    ("de", "c2", "de-c2-1450"): {
        "example": "Nach dem schweren Sturm lag der alte Obstgarten völlig wüst und voller abgebrochener Äste da.",
        "exampleEn": "After the severe storm the old orchard lay completely desolate and strewn with broken branches.",
    },
    ("de", "c2", "de-c2-1733"): {
        "example": "Das Recht auf Leben und körperliche Unversehrtheit gehört zu den zentralen Grundrechten.",
        "exampleEn": "The right to life and physical integrity belongs to the core fundamental rights.",
    },
    ("de", "c2", "de-c2-2381"): {
        "example": "Guten Morgen allerseits, ich freue mich, Sie alle pünktlich zur Tagung zu begrüßen!",
        "exampleEn": "Good morning everyone, I am pleased to welcome you all punctually to the conference!",
    },
    ("de", "c2", "de-c2-2548"): {
        "example": "Die Würde des Menschen ist unantastbar und steht im Zentrum demokratischer Rechtsstaaten.",
        "exampleEn": "Human dignity is inviolable and stands at the center of democratic constitutional states.",
    },
    ("de", "c2", "de-c2-3215"): {
        "example": "Während der tropischen Regenzeit füllen sich die Flüsse der Region innerhalb weniger Tage.",
        "exampleEn": "During the tropical rainy season the region's rivers fill up within just a few days.",
    },
    ("de", "c2", "de-c2-3486"): {
        "example": "In der klaren Winternacht funkeln tausende Sterne über den verschneiten Gipfeln.",
        "exampleEn": "On the clear winter night thousands of stars sparkle above the snow-covered peaks.",
    },
    ("de", "c2", "de-c2-4098"): {
        "example": "Es wäre unvernünftig, eine so langfristige Investition ohne gründliche Risikoanalyse einzugehen.",
        "exampleEn": "It would be unreasonable to enter such a long-term investment without thorough risk analysis.",
    },

    # --- ES C1-C2 (3/3) ---
    ("es", "c1", "es-c1-0373"): {
        "meaning": "folder, binder, file (physical or digital)",
        "example": "Guarda todas las facturas escaneadas en una misma carpeta compartida antes del cierre mensual.",
        "exampleEn": "Save all scanned invoices in the same shared folder before monthly closing.",
    },
    ("es", "c1", "es-c1-3401"): {
        "example": "El actor se distinguía fácilmente por su mirada intensa y su característica barba partida.",
        "exampleEn": "The actor was easily recognizable by his intense gaze and characteristic cleft chin.",
    },
    ("es", "c1", "es-c1-3910"): {
        "example": "Los solicitantes deben rellenar el formulario oficial en línea antes del quince de mayo.",
        "exampleEn": "Applicants must fill out the official online form before May 15.",
    },
}

# Pre-collect existing words per language for zero-duplicate replacement picking
used_by_lang = {}
for lang in ("fr", "de", "es"):
    s = set()
    for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
        for c in json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8")):
            if (lang, lv, c["id"]) not in REPL_SLOTS:
                s.add(norm_w(c.get("word")))
    used_by_lang[lang] = s

chosen_repl = {}
for (lang, lv, cid), bank in REPL_SLOTS.items():
    pick = next((r for r in bank if norm_w(r[0]) not in used_by_lang[lang]), None)
    assert pick is not None, f"No unique replacement found for {cid}!"
    used_by_lang[lang].add(norm_w(pick[0]))
    chosen_repl[(lang, lv, cid)] = pick

# Group work by (lang, lv)
decks_to_touch = sorted(set((l, lv) for (l, lv, _) in list(PATCHES.keys()) + list(REPL_SLOTS.keys())))
for lang, lv in decks_to_touch:
    fp = DECKS / lang / f"{lv}.json"
    cards = json.loads(fp.read_text(encoding="utf-8"))
    orig_ids = [c["id"] for c in cards]
    changed = 0
    for idx, c in enumerate(cards):
        key = (lang, lv, c["id"])
        if key in chosen_repl:
            w, pos, gender, art, ipa, meaning, ex, ex_en, expl = chosen_repl[key]
            assert w.lower() in ex.lower(), f"Replacement {w!r} missing verbatim from {ex!r}"
            cards[idx] = {
                "id": c["id"], "lang": lang, "level": lv.upper(),
                "word": w, "pos": pos, "gender": gender, "article": art,
                "ipa": ipa, "meaning": meaning, "example": ex, "exampleEn": ex_en, "explanation": expl,
            }
            print(f"[OK] Replaced {c['id']} ({c['word']!r} -> {w!r})")
            changed += 1
        elif key in PATCHES:
            upd = PATCHES[key]
            assert c["word"].lower() in upd["example"].lower(), f"Target {c['word']!r} missing from {upd['example']!r} ({c['id']})"
            for k, v in upd.items():
                c[k] = v
            if "note" in c and "explanation" in upd:
                c["note"] = upd["explanation"]
            changed += 1
    assert [c["id"] for c in cards] == orig_ids, f"ID SHIFT in {lang}/{lv}!"
    fp.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"[OK] Saved decks/{lang}/{lv}.json ({changed} card(s) updated, 0 ID shifts)")

# Bump caches
html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", INDEX_HTML.read_text(encoding="utf-8"))
INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")
sw = SW_JS.read_text(encoding="utf-8")
sw = re.sub(r"const\s+CACHE_VERSION\s*=\s*'[^']+';", lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';", sw)
sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
SW_JS.write_text(sw, encoding="utf-8", newline="\n")

# Verify 0 duplicates across all 51,000 cards & 0 A1-B2 strict citation leaks
STRICT_CITE_RE = re.compile(
    r"(^(?:1[5-9]\d{2}|20[0-2]\d)\s*[,:]"
    r"|,\s*(?:1[5-9]\d{2}|20[0-2]\d)\s*\.?\s*$"
    r"|\b(?:pp?\.\s*\d+|page\s+\d+|vol(?:ume)?\.?\s*\d+|col\.\s*\d+|ISBN|trans\.,|17ᵗʰ Century|Gospel of|Éditions?\s+[A-Z]|Verlag des\b)"
    r")",
    re.UNICODE,
)

for lang in ("fr", "de", "es"):
    seen = set()
    a1_b2_cites = 0
    for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
        for c in json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8")):
            nw = norm_w(c.get("word"))
            assert nw not in seen, f"CROSS-LEVEL DUPLICATE in {lang}/{lv}: {c['word']} ({c['id']})"
            seen.add(nw)
            if lv in ("a1", "a2", "b1", "b2"):
                ex = str(c.get("example") or "").strip()
                ex_en = str(c.get("exampleEn") or "").strip()
                if STRICT_CITE_RE.search(ex) or (re.search(r",\s*(?:1[7-9]\d{2}|20[0-2]\d)\b", ex) and not re.search(r"\b(?:1[7-9]\d{2}|20[0-2]\d)\b", ex_en)):
                    a1_b2_cites += 1
    assert a1_b2_cites == 0, f"{lang.upper()} A1-B2 still has {a1_b2_cites} strict citation leaks!"
    print(f"[PASS] {lang.upper()} A1-C2: 0 duplicates ({len(seen):,} cards) | A1-B2 strict citation leaks = 0!")

res = subprocess.run(["node", "--check", str(SW_JS)], capture_output=True, text=True)
if res.returncode != 0:
    raise RuntimeError(res.stderr)
print(f"[PASS] node --check sw.js ({CACHE_TAG})")

# Read-only Batch 16 Step 1: C1-C2 Blunder Audit (Wiki leaks, Meta defs, Vulgar glosses, Stub expls & remaining citation #26)
WIKI_LEAK_RE = re.compile(r"(please add an english|rfquote|\{\{|\}\}|\[\[|\]\]|https?://)", re.I)
META_RE = re.compile(r"(pre-1990|post-1990|nominalization of|abbreviation of|syllabic abbreviation|alternative spelling|alternative form|former spelling|misspelling|dated form|clipping of|initialism of|acronym of)", re.I)
VULGAR_RE = re.compile(r"\b(tit fuck|titwank|titjob|the fuck|fuck|cunt|whore|slut|prostitute|fellatio|cunnilingus|penis|vagina|cock|pussy|dick|shit|bastard)\b", re.I)
STUB_EXPL_RE = re.compile(r"^(French|German|Spanish)\s+[a-zA-Z\s/-]+\([^)]+\)\.?\s*$")

print("\n=== BATCH 16 PREVIEW: READ-ONLY C1-C2 BLUNDER AUDIT (33,900 CARDS) ===")
for lang in ("fr", "de", "es"):
    wiki_h, meta_h, vulg_h, stub_h, cite_h = [], [], [], [], []
    for lv in ("c1", "c2"):
        for c in json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8")):
            m = str(c.get("meaning") or "")
            ex = str(c.get("example") or "")
            ex_en = str(c.get("exampleEn") or "")
            expl = str(c.get("explanation") or "")
            if WIKI_LEAK_RE.search(f"{m} {ex} {ex_en}"):
                wiki_h.append(c)
            if META_RE.search(m):
                meta_h.append(c)
            if VULGAR_RE.search(m):
                vulg_h.append(c)
            if not expl.strip() or STUB_EXPL_RE.match(expl.strip()):
                stub_h.append(c)
            if STRICT_CITE_RE.search(ex) or (re.search(r",\s*(?:1[7-9]\d{2}|20[0-2]\d)\b", ex) and not re.search(r"\b(?:1[7-9]\d{2}|20[0-2]\d)\b", ex_en)):
                cite_h.append(c)
    print(f"  [{lang.upper()} C1-C2] StrictCite={len(cite_h)} | WikiLeaks={len(wiki_h)} | MetaDefs={len(meta_h)} | Vulgar/Explicit={len(vulg_h)} | StubExpl={len(stub_h)}")
    for c in cite_h:
        print(f"    [REM CITE] {c['id']} {c['word']:<20} = {str(c.get('meaning',''))[:30]} | ex={str(c.get('example',''))[:55]!r}")