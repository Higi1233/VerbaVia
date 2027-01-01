#!/usr/bin/env python3
r"""
VerbaVia Batch 15C: Zero-Boilerplate German B2 Finish (39 remaining compounds)
- Repairs 31 valid German B2 compounds in-place with handcrafted examples & clean glosses.
- Replaces 8 niche/redundant German B2 slots in-place with curated B2/C1 German idioms.
- Asserts 0 remaining boilerplate across ALL 5,700 German A1-B2 cards, 0 ID shifts &
  0 cross-level duplicates across all 51,000 cards.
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
CACHE_TAG = "20261231b15c"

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


# ---------------------------------------------------------------------------
# 1. 31 VALID GERMAN B2 COMPOUNDS REPAIRED IN-PLACE
# Tuple: (meaning, example, exampleEn, explanation)
# ---------------------------------------------------------------------------
DE_FIXES = {
    "de-b2-0041": ("zero hour, fresh start (historical post-1945 & figurative)", "Nach dem Krieg sprachen viele Historiker von der Stunde Null als einem schwierigen Neuanfang.", "After the war many historians spoke of zero hour as a difficult fresh start.", "Feminine historical/figurative phrase (die Stunde Null)."),
    "de-b2-0053": ("principle of hope, hoping for the best (often without a solid plan)", "Bei einer seriösen Finanzplanung sollte man sich niemals allein auf das Prinzip Hoffnung verlassen.", "In serious financial planning one should never rely solely on hoping for the best.", "Neuter philosophical/journalistic phrase (das Prinzip Hoffnung, popularized by Ernst Bloch)."),
    "de-b2-0075": ("DVD player", "Auf dem Dachboden fanden wir noch unseren alten DVD-Spieler und dutzende Filmklassiker.", "In the attic we still found our old DVD player and dozens of classic movies.", "Masculine compound noun (der DVD-Spieler; plural: die DVD-Spieler)."),
    "de-b2-0098": ("me-time, personal downtime", "Nach einer intensiven Arbeitswoche plant sie am Sonntag bewusst zwei Stunden Me-Time zum Lesen ein.", "After an intense workweek she deliberately schedules two hours of me-time on Sunday to read.", "Feminine lifestyle loanword (die Me-Time)."),
    "de-b2-0238": ("internal capital I (gender-inclusive German spelling, e.g. LehrerInnen)", "In deutschsprachigen Texten wird das Binnen-I manchmal genutzt, um Frauen und Männer zugleich anzusprechen.", "In German-language texts the internal capital I is sometimes used to address women and men together.", "Neuter linguistic/media noun (das Binnen-I)."),
    "de-b2-0241": ("first-aid kit, first-aid case", "Im Auto muss der Erste-Hilfe-Koffer jederzeit vollständig und nicht abgelaufen sein.", "In a car the first-aid kit must always be complete and not expired.", "Masculine safety compound noun (der Erste-Hilfe-Koffer)."),
    "de-b2-0270": ("tea infuser, tea ball", "Sie füllt losen Kräutertee in das kleine Tee-Ei und gießt kochendes Wasser in die Tasse.", "She fills loose herbal tea into the small tea infuser and pours boiling water into the cup.", "Neuter kitchen noun (das Tee-Ei; plural: die Tee-Eier)."),
    "de-b2-0311": ("image problem, PR problem", "Nach der späten Rückrufaktion kämpft der Hersteller nun mit einem spürbaren Image-Problem.", "After the delayed recall the manufacturer is now struggling with a noticeable image problem.", "Neuter PR/business compound noun (das Image-Problem; plural: die Image-Probleme)."),
    "de-b2-0346": ("e-book", "Auf langen Zugfahrten lese ich gern ein E-Book, weil es kaum Platz im Rucksack einnimmt.", "On long train rides I like reading an e-book because it takes up hardly any space in a backpack.", "Neuter tech/publishing noun (das E-Book; plural: die E-Books)."),
    "de-b2-0425": ("n-gram (linguistics / NLP / data science)", "In der Computerlinguistik hilft jedes N-Gramm dabei, wahrscheinliche Wortfolgen statistisch vorherzusagen.", "In computational linguistics each n-gram helps statistically predict likely word sequences.", "Neuter technical/NLP noun (das N-Gramm; plural: die N-Gramme)."),
    "de-b2-0476": ("first-aid cabinet", "Im Labor hängt der Erste-Hilfe-Schrank gut sichtbar direkt neben dem Hauptausgang.", "In the laboratory the first-aid cabinet hangs clearly visible right next to the main exit.", "Masculine workplace-safety compound noun (der Erste-Hilfe-Schrank)."),
    "de-b2-0600": ("yo-yo (toy; also Jo-Jo-Effekt = yo-yo effect)", "Das Kind übte geduldig im Hof, bis das bunte Jo-Jo zuverlässig wieder nach oben sprang.", "The child practiced patiently in the yard until the colorful yo-yo reliably sprang back up.", "Neuter noun (das Jo-Jo; plural: die Jo-Jos)."),
    "de-b2-0731": ("one-night stand", "Im Roman betont die Protagonistin, dass sie eine ernste Partnerschaft und keinen flüchtigen One-Night-Stand sucht.", "In the novel the protagonist stresses that she seeks a serious partnership rather than a fleeting one-night stand.", "Masculine loanword (der One-Night-Stand; plural: die One-Night-Stands)."),
    "de-b2-0790": ("makeup, cosmetics", "Für das Theaterstück trugen die Schauspieler ein sehr ausdrucksstarkes Make-up auf.", "For the stage play the actors applied very expressive makeup.", "Neuter loanword (das Make-up; plural: die Make-ups)."),
    "de-b2-0860": ("playoff, knockout round (sports)", "Im entscheidenden Play-off sicherte sich die Mannschaft den Sieg erst in der Verlängerung.", "In the decisive playoff the team secured victory only in overtime.", "Neuter sports noun (das Play-off; usually plural: die Play-offs)."),
    "de-b2-0925": ("cloak-and-dagger operation, rushed secretive move", "Die überraschende Änderung des Vertrags wirkte auf die Belegschaft wie eine reine Nacht-und-Nebel-Aktion.", "The sudden contract change felt to the staff like a sheer cloak-and-dagger move.", "Feminine idiomatic compound noun (die Nacht-und-Nebel-Aktion)."),
    "de-b2-0956": ("content management system (CMS)", "Über das moderne Content-Management-System kann die Redaktion neue Artikel ohne Programmierkenntnisse veröffentlichen.", "Through the modern content management system the editorial team can publish new articles without coding skills.", "Neuter IT/web compound noun (das Content-Management-System)."),
    "de-b2-1101": ("orange juice (short for Orangensaft)", "Zum Sonntagsfrühstück gehört für ihn immer ein Glas frisch gepresster O-Saft.", "For him Sunday breakfast always includes a glass of freshly squeezed orange juice.", "Everyday colloquial masculine noun (der O-Saft)."),
    "de-b2-1184": ("long position (finance / investing)", "Der Fondsmanager eröffnete eine langfristige Long-Position, weil er mit steigenden Kursen rechnete.", "The fund manager opened a long-term long position because he expected rising prices.", "Feminine finance term (die Long-Position; opposite: die Short-Position)."),
    "de-b2-1217": ("collapse of the traffic-light coalition (German politics)", "Nach dem plötzlichen Ampel-Aus debattierte der Bundestag sofort über den Termin für Neuwahlen.", "After the sudden collapse of the traffic-light coalition the Bundestag immediately debated the date for snap elections.", "Neuter German political-press compound (das Ampel-Aus: SPD/FDP/Grüne)."),
    "de-b2-1316": ("EU Commissioner", "Der zuständige EU-Kommissar stellte in Brüssel die neuen Richtlinien für den Binnenmarkt vor.", "The responsible EU Commissioner presented the new single-market guidelines in Brussels.", "Masculine political noun (der EU-Kommissar; feminine: die EU-Kommissarin)."),
    "de-b2-1386": ("alpha version (early software build)", "Die erste Alpha-Version der App dient nur internen Tests und enthält noch bekannte Fehler.", "The first alpha version of the app is only for internal testing and still contains known bugs.", "Feminine software-engineering noun (die Alpha-Version)."),
    "de-b2-1533": ("IP address", "Jedes Gerät im Netzwerk erhält eine eindeutige IP-Adresse für die Datenübertragung.", "Every device on the network receives a unique IP address for data transmission.", "Feminine IT/networking noun (die IP-Adresse; plural: die IP-Adressen)."),
    "de-b2-1537": ("e-cigarette, vape", "In deutschen Fernzügen ist das Rauchen ebenso verboten wie die Nutzung einer E-Zigarette.", "On German long-distance trains smoking is prohibited just like using an e-cigarette.", "Feminine noun (die E-Zigarette; plural: die E-Zigaretten)."),
    "de-b2-1759": ("aha moment, sudden insight", "Als sie das Prinzip der Satzklammer endlich begriff, hatte sie ein echtes Aha-Erlebnis.", "When she finally grasped the verb-bracket principle, she had a true aha moment.", "Neuter everyday/psychology noun (das Aha-Erlebnis; plural: die Aha-Erlebnisse)."),
    "de-b2-1768": ("auto repair shop, car garage", "Vor der langen Urlaubsfahrt ließ er die Bremsen sicherheitshalber in einer Kfz-Werkstatt überprüfen.", "Before the long vacation drive he had the brakes checked at an auto repair shop to be safe.", "Feminine everyday noun (die Kfz-Werkstatt; Kfz = Kraftfahrzeug)."),
    "de-b2-1907": ("know-how, specialized expertise", "Für den Aufbau der neuen Produktionslinie brachte das Ingenieurteam entscheidendes technisches Know-how mit.", "For setting up the new production line the engineering team brought decisive technical know-how.", "Neuter uncountable business loanword (das Know-how)."),
    "de-b2-1915": ("electric scooter, e-scooter", "Für kurze Strecken vom Bahnhof ins Büro mieten viele Pendler einen elektrischen E-Roller.", "For short rides from the station to the office many commuters rent an electric e-scooter.", "Masculine urban-mobility noun (der E-Roller; plural: die E-Roller)."),
    "de-b2-1916": ("DNA virus (virology / biology)", "In der Vorlesung erklärte die Biologin den Aufbau eines klassischen DNA-Virus im Vergleich zu RNA-Viren.", "In the lecture the biologist explained the structure of a classic DNA virus compared with RNA viruses.", "Neuter/masculine science noun (das/der DNA-Virus; plural: die DNA-Viren)."),
    "de-b2-2056": ("jurisdiction to determine one's own jurisdiction (constitutional/EU law)", "Im Europarecht bezeichnet Kompetenz-Kompetenz die Befugnis, über die eigenen Zuständigkeiten selbst zu entscheiden.", "In European law Kompetenz-Kompetenz denotes the authority to decide on one's own legal competencies.", "Feminine legal term borrowed directly into international law (die Kompetenz-Kompetenz)."),
    "de-b2-2187": ("pole position (motorsport & figurative frontrunner spot)", "Nach der schnellsten Runde im Qualifying startet die Fahrerin morgen von der Pole-Position.", "After the fastest lap in qualifying the driver starts tomorrow from pole position.", "Feminine sports/business noun (die Pole-Position)."),
}

# ---------------------------------------------------------------------------
# 2. 8 NICHE / REDUNDANT GERMAN B2 SLOTS TO REPLACE IN-PLACE
# ---------------------------------------------------------------------------
DE_JUNK_IDS = [
    "de-b2-0029",  # Berliner Blau
    "de-b2-0031",  # Guter Heinrich
    "de-b2-0045",  # Schwarze Szene
    "de-b2-0475",  # Jagd-U-Boot
    "de-b2-0863",  # Bayer-Bezeichnung
    "de-b2-1037",  # T-Hemd
    "de-b2-1256",  # Set-Top-Box
    "de-b2-1394",  # Erste-Hilfe-Kiste (3rd duplicate of Erste-Hilfe-Koffer/Schrank)
]

# ---------------------------------------------------------------------------
# 3. 18 CURATED MULTI-WORD B2/C1 GERMAN IDIOMS (ample surplus, 0 collisions)
# ---------------------------------------------------------------------------
DE_REPLACEMENTS = [
    ("auf den Grund gehen", "verb", "verb", "", "/aʊ̯f deːn ɡʁʊnt ˈɡeːən/", "to get to the bottom of (+ Dat)", "Die Wirtschaftsprüfer wollen jeder Abweichung in der Bilanz genau auf den Grund gehen.", "The auditors want to get to the bottom of every discrepancy on the balance sheet.", "High-frequency B2/C1 analytical idiom taking Dative ('einer Sache auf den Grund gehen')."),
    ("sich zu Wort melden", "verb", "verb", "", "/zɪç tsuː vɔʁt ˈmɛldn̩/", "to speak up, to ask to speak, to chime in", "Wenn eine wichtige Frage offenbleibt, sollte man sich zu Wort melden.", "When an important question remains open, one should speak up.", "Essential meeting, seminar, and journalism reflexive idiom."),
    ("unter Dach und Fach", "adv", "adv", "", "/ˈʊntɐ dax ʊnt fax/", "signed and sealed, safely wrapped up", "Nach monatelangen Verhandlungen ist der neue Mietvertrag endlich unter Dach und Fach.", "After months of negotiations the new lease is finally signed and sealed.", "Classic German business and everyday idiom ('etwas unter Dach und Fach bringen')."),
    ("auf der Strecke bleiben", "verb", "verb", "", "/aʊ̯f deːɐ̯ ˈʃtʁɛkə ˈblaɪ̯bn̩/", "to fall by the wayside, to be left behind", "Bei zu schnellen Sparmaßnahmen darf die Qualität der Ausbildung nicht auf der Strecke bleiben.", "During overly rapid cost-cutting the quality of training must not fall by the wayside.", "Vivid German press and essay idiom."),
    ("den Rahmen sprengen", "verb", "verb", "", "/deːn ˈʁaːmən ˈʃpʁɛŋən/", "to go beyond the scope, to exceed all bounds", "Jede einzelne Ausnahmeregel im Detail zu erklären, würde heute den Rahmen sprengen.", "Explaining every single exception in detail would go beyond the scope today.", "Prime academic and presentation German idiom."),
    ("auf taube Ohren stoßen", "verb", "verb", "", "/aʊ̯f ˈtaʊ̯bə ˈoːʁən ˈʃtoːsn̩/", "to fall on deaf ears", "Leider sollten die frühen Warnungen der Ingenieure zunächst auf taube Ohren stoßen.", "Unfortunately the engineers' early warnings were initially to fall on deaf ears.", "Expressive B2/C1 journalistic idiom."),
    ("Hand in Hand gehen", "verb", "verb", "", "/hant ɪn hant ˈɡeːən/", "to go hand in hand", "Wirtschaftlicher Erfolg und ökologische Verantwortung können heute durchaus Hand in Hand gehen.", "Economic success and ecological responsibility can certainly go hand in hand today.", "Standard Goethe B2/C1 essay collocation."),
    ("ins Gespräch kommen", "verb", "verb", "", "/ɪns ɡəˈʃpʁɛːç ˈkɔmən/", "to strike up a conversation, to get talking", "Nach dem Vortrag kann man beim Kaffee ganz ungezwungen mit den Referenten ins Gespräch kommen.", "After the talk one can easily strike up a conversation with the speakers over coffee.", "Warm social and networking German idiom."),
    ("von Fall zu Fall", "adv", "adv", "", "/fɔn fal tsuː fal/", "from case to case, on a case-by-case basis", "Da jedes Projekt andere Risiken birgt, entscheidet das Komitee von Fall zu Fall.", "Since every project carries different risks, the committee decides on a case-by-case basis.", "Formal legal, business, and everyday adverbial phrase."),
    ("ohne Wenn und Aber", "adv", "adv", "", "/ˈoːnə vɛn ʊnt ˈaːbɐ/", "without ifs or buts, unconditionally", "Die Sicherheitsvorgaben im Flugverkehr gelten für alle Beteiligten ohne Wenn und Aber.", "Safety rules in aviation apply to everyone involved without ifs or buts.", "Emphatic B2/C1 spoken and press idiom."),
    ("kurz und bündig", "adv", "adv", "", "/kʊʁts ʊnt ˈbʏndɪç/", "short and sweet, brief and to the point", "Ihre Zusammenfassung war kurz und bündig und beantwortete sofort alle offenen Fragen.", "Her summary was brief and to the point and immediately answered all open questions.", "Polished binomial idiom for concise communication."),
    ("klipp und klar", "adv", "adv", "", "/klɪp ʊnt klaːɐ̯/", "plainly, loud and clear, unmistakably", "Die Projektleiterin sagte klipp und klar, welche Ziele bis Freitag stehen müssen.", "The project lead stated loud and clear which goals must be ready by Friday.", "Natural idiomatic adverbial pair."),
    ("rund um die Uhr", "adv", "adv", "", "/ʁʊnt ʊm diː uːɐ̯/", "around the clock, 24/7", "Der internationale Kundenservice ist für dringende Störungen rund um die Uhr erreichbar.", "International customer support is reachable around the clock for urgent outages.", "Everyday and workplace temporal idiom."),
    ("über kurz oder lang", "adv", "adv", "", "/ˈyːbɐ kʊʁts ˈoːdɐ laŋ/", "sooner or later", "Wer täglich zwanzig Minuten aktiv wiederholt, wird über kurz oder lang sicher sprechen.", "Anyone who reviews actively for twenty minutes daily will speak confidently sooner or later.", "Polished B2/C1 synonym of 'früher oder später'."),
    ("auf der sicheren Seite", "adv", "adv", "", "/aʊ̯f deːɐ̯ ˈzɪçəʁən ˈzaɪ̯tə/", "on the safe side", "Mit einer lokalen Sicherungskopie deiner Daten bist du immer auf der sicheren Seite.", "With a local backup copy of your data you are always on the safe side.", "Common everyday and professional idiom."),
    ("auf Schritt und Tritt", "adv", "adv", "", "/aʊ̯f ʃʁɪt ʊnt tʁɪt/", "at every turn, everywhere one goes", "In der Altstadt von Rom begegnet man auf Schritt und Tritt jahrtausendealter Geschichte.", "In the old town of Rome one encounters millennia-old history at every turn.", "Expressive B2/C1 literary and travel idiom."),
    ("im großen Stil", "adv", "adv", "", "/ɪm ˈɡʁoːsn̩ ʃtiːl/", "on a grand scale, on a massive scale", "Das Land investiert derzeit im großen Stil in den Ausbau moderner Bahnstrecken.", "The country is currently investing on a grand scale in expanding modern rail lines.", "High-frequency German press and economics phrase."),
    ("auf eigene Rechnung", "adv", "adv", "", "/aʊ̯f ˈaɪ̯ɡənə ˈʁɛçnʊŋ/", "on one's own account, at one's own expense", "Als selbstständiger Berater arbeitet er seit fünf Jahren vollständig auf eigene Rechnung.", "As an independent consultant he has worked entirely on his own account for five years.", "Business and finance adverbial phrase."),
]


def clean_de_b2_compounds():
    other_words = set()
    for lv in ("a1", "a2", "b1", "c1", "c2"):
        for c in json.loads((DECKS / "de" / f"{lv}.json").read_text(encoding="utf-8")):
            other_words.add(norm_w(c.get("word")))

    b2_path = DECKS / "de" / "b2.json"
    cards = json.loads(b2_path.read_text(encoding="utf-8"))
    assert len(cards) == 2400, f"de/b2 length != 2400 (got {len(cards)})"

    junk_set = set(DE_JUNK_IDS)
    assert not (junk_set & set(DE_FIXES.keys())), "Overlap between DE_JUNK_IDS and DE_FIXES!"

    used_words = set(other_words)
    for c in cards:
        if c["id"] not in junk_set:
            used_words.add(norm_w(c.get("word")))

    repl_queue = []
    for row in DE_REPLACEMENTS:
        if norm_w(row[0]) in used_words:
            continue
        repl_queue.append(row)
        used_words.add(norm_w(row[0]))

    if len(repl_queue) < len(junk_set):
        raise RuntimeError(f"Not enough unique DE B2 replacements: need {len(junk_set)}, have {len(repl_queue)}")

    fixed_cnt = 0
    replaced_cnt = 0
    r_idx = 0

    for idx, c in enumerate(cards):
        cid = c["id"]
        if cid in DE_FIXES:
            meaning, ex, ex_en, expl = DE_FIXES[cid]
            assert c["word"].lower() in ex.lower(), f"Target {c['word']!r} missing verbatim from {ex!r} ({cid})"
            assert not is_boiler(ex), f"Fix example matches boilerplate for {cid}"
            c["meaning"] = meaning
            c["example"] = ex
            c["exampleEn"] = ex_en
            c["explanation"] = expl
            if "note" in c:
                c["note"] = expl
            fixed_cnt += 1
        elif cid in junk_set:
            word, pos, gender, article, ipa, meaning, ex, ex_en, expl = repl_queue[r_idx]
            r_idx += 1
            assert word.lower() in ex.lower(), f"Replacement {word!r} missing verbatim from {ex!r}"
            cards[idx] = {
                "id": cid, "lang": "de", "level": "B2",
                "word": word, "pos": pos, "gender": gender, "article": article,
                "ipa": ipa, "meaning": meaning, "example": ex, "exampleEn": ex_en, "explanation": expl,
            }
            replaced_cnt += 1

    b2_path.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"[OK] Cleaned decks/de/b2.json: fixed_in_place={fixed_cnt}, replaced_junk={replaced_cnt} (surplus unique bank={len(repl_queue) - replaced_cnt})")


def bump_caches():
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", INDEX_HTML.read_text(encoding="utf-8"))
    INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")
    sw = SW_JS.read_text(encoding="utf-8")
    sw = re.sub(r"const\s+CACHE_VERSION\s*=\s*'[^']+';", lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';", sw)
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_JS.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Bumped cache version to verbavia-{CACHE_TAG}")


def audit_all():
    print("\n=== POST-15C INTEGRITY & GERMAN A1-B2 ZERO-BOILERPLATE AUDIT ===")
    for lang in ("fr", "de", "es"):
        seen = set()
        de_a1_b2_boiler = 0
        b2_boiler = 0
        for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
            cards = json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8"))
            if lang == "de" and lv in ("a1", "a2", "b1", "b2"):
                expected_n = {"a1": 800, "a2": 900, "b1": 1600, "b2": 2400}[lv]
                assert len(cards) == expected_n, f"de/{lv} length != {expected_n}"
                assert [c["id"] for c in cards] == [f"de-{lv}-{i:04d}" for i in range(1, expected_n + 1)], f"ID SHIFT in de/{lv}!"
                for c in cards:
                    if is_boiler(c.get("example", "")):
                        de_a1_b2_boiler += 1
            if lv == "b2":
                b2_boiler = sum(1 for c in cards if is_boiler(c.get("example", "")))
            for c in cards:
                nw = norm_w(c.get("word"))
                assert nw not in seen, f"CROSS-LEVEL DUPLICATE in {lang}/{lv}: {c['word']} ({c['id']})"
                seen.add(nw)
        if lang == "de":
            assert de_a1_b2_boiler == 0, f"German A1-B2 still has {de_a1_b2_boiler} boilerplate cards!"
            print(f"[PASS] DE A1-C2: 0 duplicates ({len(seen):,} cards) | DE A1-B2 (5,700 cards): 0 ID shifts, 0 boilerplate!")
        else:
            print(f"[PASS] {lang.upper()} A1-C2: 0 duplicates ({len(seen):,} cards) | B2 remaining compound boilerplate={b2_boiler}")

    de_b2 = json.loads((DECKS / "de" / "b2.json").read_text(encoding="utf-8"))
    assert "aha moment" in next(c for c in de_b2 if c["id"] == "de-b2-1759")["meaning"], "de Aha-Erlebnis fix failed"
    assert "jurisdiction" in next(c for c in de_b2 if c["id"] == "de-b2-2056")["meaning"], "de Kompetenz-Kompetenz fix failed"
    assert next(c for c in de_b2 if c["id"] == "de-b2-0031")["word"] != "Guter Heinrich", "de Guter Heinrich not replaced"
    assert next(c for c in de_b2 if c["id"] == "de-b2-0863")["word"] != "Bayer-Bezeichnung", "de Bayer-Bezeichnung not replaced"

    res = subprocess.run(["node", "--check", str(SW_JS)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(res.stderr)
    print(f"[PASS] node --check sw.js ({CACHE_TAG})")


def main():
    clean_de_b2_compounds()
    bump_caches()
    audit_all()
    print(f"\n=== BATCH 15C COMPLETE — GERMAN IS NOW 0 BOILERPLATE FROM A1 THROUGH B2 ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()