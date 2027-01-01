#!/usr/bin/env python3
r"""
VerbaVia Batch 14B: Complete German & Spanish A1-C2 Grammar Curricula
- Writes js/grammar-data-de.js (16 Goethe A1-C2 lessons, 166 scrolling rules, 48 traps, 32 checks)
- Writes js/grammar-data-es.js (16 DELE A1-C2 lessons, 166 scrolling rules, 48 traps, 32 checks)
- Precaches both files in sw.js while keeping index.html 100% lazy-loaded, then runs 48-lesson E2E QA.
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
GRAM_DE_JS = ROOT / "js" / "grammar-data-de.js"
GRAM_ES_JS = ROOT / "js" / "grammar-data-es.js"
INDEX_HTML = ROOT / "index.html"
SW_JS = ROOT / "sw.js"
CACHE_TAG = "20261231b14b"


GRAMMAR_DE_DATA_CODE = r'''/* VerbaVia Batch 14B: Complete German Structural Grammar Curriculum (16 Lessons · Goethe A1 – GDS C2) */
(function () {
  const VV = (window.VV = window.VV || {});
  VV.GRAMMAR_PRO_DATA = VV.GRAMMAR_PRO_DATA || {};

  VV.GRAMMAR_PRO_DATA.de = {
    title: "German Structural Grammar Reference (Goethe A1 – GDS C2)",
    lessons: [
      {
        id: "de-gender-cases",
        level: "A1",
        category: "Nouns & Cases",
        title: "1. Articles, Gender Endings & the 4-Case System",
        summary: "Predict der/die/das from reliable endings, master Nominative, Accusative, Dative, and Genitive roles, and avoid nicht vs. kein errors.",
        rules: [
          { tag: "Fem Endings", rule: "Nouns ending in -ung, -heit, -keit, -schaft, -tät, -ion, -ik, -ei, -anz, -enz are ALWAYS feminine (die).", ex: "die Übung, die Freiheit, die Möglichkeit, die Wirtschaft", en: "the exercise, freedom, possibility, economy" },
          { tag: "Neut Endings", rule: "Nouns ending in -chen, -lein, -ment, -um, -tum, plus nominalized infinitives (das Lesen) are ALWAYS neuter (das).", ex: "das Mädchen, das Dokument, das Zentrum, das Lernen", en: "the girl, document, center, learning" },
          { tag: "Masc Endings", rule: "Days, months, seasons, weather, car brands, and nouns in -ling, -ismus, -ig, -or, -ant are masculine (der).", ex: "der Montag, der Sommer, der Regen, der Motor", en: "Monday, summer, rain, engine" },
          { tag: "Compound Rule", rule: "In compound nouns, the LAST word determines both gender and plural form.", ex: "die Arbeit + der Platz → der Arbeitsplatz", en: "work + place → the workplace" },
          { tag: "Nominative", rule: "Subject of the sentence AND predicate noun after sein, werden, and bleiben (never Accusative after sein!).", ex: "Mein Bruder ist ein guter Arzt geworden.", en: "My brother became a good doctor." },
          { tag: "Accusative Shift", rule: "Only MASCULINE singular changes from Nominative to Accusative (der→den, ein→einen, kein→keinen); die, das & plural stay identical.", ex: "Ich kaufe einen neuen Stuhl und eine Lampe.", en: "I am buying a new chair and a lamp." },
          { tag: "Es gibt + Akk", rule: "'Es gibt' (there is / there are) ALWAYS governs the Accusative case.", ex: "Hier in der Nähe gibt es einen guten Bäcker.", en: "There is a good bakery nearby here." },
          { tag: "Dative Markers", rule: "Indirect object ('to/for whom'): dem (m/n), der (f), den + -n on plural nouns (unless plural already ends in -n or -s).", ex: "Ich gebe dem Kind den Ball und helfe den Freunden.", en: "I give the child the ball and help the friends." },
          { tag: "Genitive Markers", rule: "Possession ('of'): des (m/n) + -(e)s on the noun; der (f/pl). One-syllable m/n nouns prefer -es (des Tages).", ex: "Das Büro des Direktors liegt am Ende der Straße.", en: "The director's office is at the end of the street." },
          { tag: "Kein vs Nicht", rule: "Negate indefinite (ein) or bare nouns with kein-; negate verbs, adjectives, adverbs, and definite/possessive nouns with nicht.", ex: "Ich habe keine Zeit, aber ich vergesse den Termin nicht.", en: "I have no time, but I won't forget the appointment." },
          { tag: "Plural Tip", rule: "All feminine -e nouns take -n (die Lampe → die Lampen); all foreign -s words keep -s; memorize plurals with every noun.", ex: "die Stunde → die Stunden; das Auto → die Autos", en: "the hour(s); the car(s)" }
        ],
        headers: ["Case", "Masculine", "Feminine", "Neuter", "Plural"],
        rows: [
          ["Nominative (Subject)", "der / ein", "die / eine", "das / ein", "die / (keine)"],
          ["Accusative (Direct Obj.)", "den / einen", "die / eine", "das / ein", "die / (keine)"],
          ["Dative (Indirect Obj.)", "dem / einem", "der / einer", "dem / einem", "den + -n / keinen + -n"],
          ["Genitive (Possession)", "des +(e)s / eines", "der / einer", "des +(e)s / eines", "der / keiner"]
        ],
        traps: [
          "Never use Accusative after 'sein' or 'werden': say 'Er ist mein bester Freund', NOT 'meinen besten Freund'.",
          "Never forget the extra '-n' on Dative plural nouns: 'mit den Kindern', 'aus den Häusern' (skip if plural ends in -n or -s: 'mit den Autos').",
          "Never say 'Ich habe nicht Zeit' — bare nouns require 'kein': 'Ich habe keine Zeit'."
        ],
        checks: [
          { q: "Complete: 'In dieser Stadt gibt es ___ großen Park.'", opts: ["ein", "einen", "einem"], ans: "einen", why: "'Es gibt' always takes the Accusative case (masculine: einen)." },
          { q: "Complete: 'Wir fahren morgen mit den ___ ans Meer.'", opts: ["Kinder", "Kindern", "Kindes"], ans: "Kindern", why: "'Mit' governs Dative, and Dative plural adds '-n' to Kinder → Kindern." }
        ]
      },
      {
        id: "de-word-order",
        level: "A1",
        category: "Syntax",
        title: "2. V2 Word Order, Satzklammer & TeKaMoLo",
        summary: "Lock the conjugated verb into Position 2, master the German verb bracket (Satzklammer), and order middle-field adverbs naturally.",
        rules: [
          { tag: "V2 Rule", rule: "In every main declarative clause, the conjugated verb MUST sit in Position 2 — strictly ONE constituent precedes it.", ex: "Heute Nachmittag besuche ich meine Großeltern.", en: "This afternoon I am visiting my grandparents." },
          { tag: "Subject Inversion", rule: "Whenever a time, place, or object opens Position 1, the subject moves immediately to Position 3 right after the verb.", ex: "Diesen Artikel lese ich heute Abend noch einmal.", en: "I will read this article once more this evening." },
          { tag: "Position 0", rule: "Coordinating conjunctions 'und, oder, aber, denn, sondern' occupy Position 0 and NEVER change V2 word order.", ex: "Ich bleibe zu Hause, denn ich muss noch lernen.", en: "I am staying home because I still have to study." },
          { tag: "Position 1 Adverbs", rule: "Adverbial connectors (deshalb, trotzdem, dann, danach, sonst, außerdem) occupy Position 1 and trigger verb-subject inversion!", ex: "Es regnet stark; trotzdem gehen wir spazieren.", en: "It is raining heavily; nevertheless we are going for a walk." },
          { tag: "Satzklammer", rule: "Modal verbs, Perfekt auxiliaries, Futur 'werden', and separable verbs form a bracket: finite verb at Pos. 2, rest at the VERY END.", ex: "Ich möchte morgen früh mein neues Projekt vorstellen.", en: "I would like to present my new project tomorrow morning." },
          { tag: "TeKaMoLo", rule: "Neutral middle-field adverb order: Temporal (when) → Kausal (why) → Modal (how) → Lokal (where).", ex: "Er fährt heute (T) wegen des Streiks (K) schnell (M) mit dem Rad ins Büro (L).", en: "Today due to the strike he rides quickly by bike to the office." },
          { tag: "Yes/No Questions", rule: "Start yes/no questions directly with the conjugated verb in Position 1.", ex: "Hast du die E-Mail schon beantwortet?", en: "Have you already answered the email?" },
          { tag: "W-Questions", rule: "Question word (Wer, Was, Wann, Wo, Warum, Wie) sits in Position 1, conjugated verb in Position 2.", ex: "Wann fährt der nächste Zug nach München ab?", en: "When does the next train to Munich depart?" },
          { tag: "Nicht Placement", rule: "Negating the whole sentence: 'nicht' goes near the end — BEFORE infinitives, participles, separable prefixes, adjectives, and directional phrases.", ex: "Ich fahre heute nicht nach Berlin. / Ich komme morgen nicht mit.", en: "I am not going to Berlin today. / I am not coming along tomorrow." },
          { tag: "Sondern vs Aber", rule: "Use 'sondern' ('but rather') ONLY after a negation that directly replaces the negated item; otherwise use 'aber'.", ex: "Er wohnt nicht in Bonn, sondern in Köln.", en: "He does not live in Bonn, but rather in Cologne." }
        ],
        headers: ["Position", "Function", "Example 1 (Standard)", "Example 2 (Time First)"],
        rows: [
          ["Pos. 0", "und / aber / denn / oder / sondern", "Denn", "Und"],
          ["Pos. 1 (Vorfeld)", "Exactly ONE element (subject/time/clause)", "ich", "morgen früh"],
          ["Pos. 2 (Verb 1)", "Conjugated finite verb", "muss", "fahre"],
          ["Mittelfeld", "Subject (if inverted) + Objects + TeKaMoLo", "heute pünktlich im Büro", "ich mit dem Zug nach Wien"],
          ["End (Verb 2)", "Infinitive / Participle / Separable prefix", "ankommen.", "ab."]
        ],
        traps: [
          "Never put TWO elements before the verb like English ('Heute ich gehe...' is ALWAYS wrong — say 'Heute gehe ich...').",
          "Distinguish 'denn' (Pos. 0: 'denn ich habe Zeit') from 'weil' (verb-final: 'weil ich Zeit habe') and 'deshalb' (Pos. 1: 'deshalb habe ich Zeit').",
          "Never place 'nicht' after a directional prepositional phrase ('Ich gehe ins Kino nicht' is wrong → 'Ich gehe nicht ins Kino')."
        ],
        checks: [
          { q: "Choose the correct V2 sentence:", opts: ["Am Montag ich beginne meinen Kurs.", "Am Montag beginne ich meinen Kurs.", "Am Montag beginne meinen Kurs ich."], ans: "Am Montag beginne ich meinen Kurs.", why: "With 'Am Montag' in Position 1, the verb stays in Position 2 and the subject moves to Position 3." },
          { q: "Complete: 'Es war kalt, ___ sind wir gewandert.'", opts: ["aber", "trotzdem", "obwohl"], ans: "trotzdem", why: "Verb-subject inversion ('sind wir') requires a Position-1 adverbial connector like 'trotzdem'." }
        ]
      },
      {
        id: "de-present-separable",
        level: "A1",
        category: "Verbs & Tenses",
        title: "3. Present Tense, Modals & Separable/Inseparable Prefixes",
        summary: "Conjugate regular and stem-changing German verbs, use all 6 modal verbs without false-friend traps, and recognize separable vs. inseparable prefixes.",
        rules: [
          { tag: "Regular Endings", rule: "Drop -en and add -e, -st, -t, -en, -t, -en (insert -e- after -t/-d stems like arbeiten: du arbeitest, er arbeitet).", ex: "Ich lerne, du arbeitest, er wohnt, wir spielen.", en: "I learn, you work, he lives, we play." },
          { tag: "Stem Changers", rule: "Strong verbs shift vowels ONLY in du and er/sie/es: e→i (sprechen→spricht), e→ie (lesen→liest), a→ä (fahren→fährt), au→äu (laufen→läuft).", ex: "Du sprichst sehr gut und er liest jeden Tag.", en: "You speak very well and he reads every day." },
          { tag: "6 Modal Verbs", rule: "können, müssen, dürfen, sollen, wollen, mögen (and möchten) have IDENTICAL 1st & 3rd person singular (no -e/-t!) and send the main infinitive to the end.", ex: "Ich kann gut schwimmen; er will heute früher gehen.", en: "I can swim well; he wants to leave earlier today." },
          { tag: "Muss nicht Trap", rule: "'Ich muss nicht' means 'I DON'T HAVE TO'; 'I must not / am not allowed to' is ALWAYS 'Ich darf nicht'!", ex: "Du musst nicht kommen, aber hier darf man nicht parken.", en: "You don't have to come, but one must not park here." },
          { tag: "Separable Prefixes", rule: "Stressed prefixes (ab-, an-, auf-, aus-, ein-, mit-, nach-, vor-, weg-, zu-, zurück-) detach to the VERY END in main clauses.", ex: "Der Zug kommt pünktlich an und wir steigen sofort um.", en: "The train arrives on time and we transfer immediately." },
          { tag: "Separable Stay Joined", rule: "Separable verbs stay ONE word after modals, in Futur, and at the end of subordinate clauses (weil er ankommt).", ex: "Ich muss noch einkaufen, bevor der Laden zumacht.", en: "I still have to shop before the store closes." },
          { tag: "Inseparable Prefixes", rule: "Unstressed prefixes 'be-, emp-, ent-, er-, ge-, miss-, ver-, zer-' NEVER detach and NEVER take 'ge-' in Partizip II!", ex: "Ich verstehe die Regel und habe die Rechnung bezahlt.", en: "I understand the rule and have paid the bill." },
          { tag: "Dual Prefixes", rule: "durch-, über-, unter-, um-, wieder- are separable when stressed/literal (umsteigen) and inseparable when unstressed/figurative (übersetzen = translate).", ex: "Ich übersetze den Text (insep.) vs. Die Fähre setzt über (sep.).", en: "I translate the text vs. The ferry crosses over." },
          { tag: "Wissen vs Kennen", rule: "Wissen (ich weiß, er weiß) = knowing facts or clauses (dass/wo); Kennen = being acquainted with people, places, or works.", ex: "Ich kenne Berlin gut, aber ich weiß nicht, wo das Museum ist.", en: "I know Berlin well, but I don't know where the museum is." },
          { tag: "Present = Future", rule: "German routinely uses Present tense + a future time word (morgen, nächste Woche) instead of 'werden'.", ex: "Nächsten Freitag fliegen wir nach Wien.", en: "Next Friday we are flying to Vienna." }
        ],
        headers: ["Modal", "ich / er / sie / es", "du", "wir / sie", "Core Meaning"],
        rows: [
          ["können", "kann", "kannst", "können", "can / to be able to"],
          ["müssen", "muss", "musst", "müssen", "must / to have to (neg: don't have to)"],
          ["dürfen", "darf", "darfst", "dürfen", "may / allowed to (neg: must not!)"],
          ["wollen", "will", "willst", "wollen", "to want to (strong intent)"],
          ["sollen", "soll", "sollst", "sollen", "should / supposed to (external duty)"],
          ["mögen / möchten", "mag / möchte", "magst / möchtest", "mögen / möchten", "to like / would like to"]
        ],
        traps: [
          "Never say 'Ich muss nicht hier rauchen' for a prohibition — always use 'Ich darf hier nicht rauchen'.",
          "Never add 'ge-' to inseparable verbs ('Ich habe geverstanden' is WRONG → 'Ich habe verstanden').",
          "Stem vowel changes NEVER happen in 'ihr': say 'ihr fahrt / ihr lest / ihr sprecht' (NOT 'ihr fährt')."
        ],
        checks: [
          { q: "Translate accurately: 'You must not enter this room.'", opts: ["Du musst dieses Zimmer nicht betreten.", "Du darfst dieses Zimmer nicht betreten.", "Du sollst dieses Zimmer nicht betreten."], ans: "Du darfst dieses Zimmer nicht betreten.", why: "Prohibition ('must not') is always expressed with 'nicht dürfen'." },
          { q: "Choose the correct Partizip II of 'empfehlen' (to recommend):", opts: ["geempfohlen", "empfohlen", "empfiehlt"], ans: "empfohlen", why: "'emp-' is an inseparable prefix and never takes 'ge-'." }
        ]
      },
      {
        id: "de-prepositions",
        level: "A2",
        category: "Prepositions",
        title: "4. Accusative, Dative, Two-Way & Genitive Prepositions",
        summary: "Never guess a prepositional case again by grouping German's four preposition families and mastering Wo (Dative) vs. Wohin (Accusative).",
        rules: [
          { tag: "Accusative Only", rule: "DOGFU + bis/entlang: 'durch, für, gegen, ohne, um, bis' ALWAYS govern the Accusative.", ex: "Wir gehen durch den Park ohne einen Regenschirm.", en: "We walk through the park without an umbrella." },
          { tag: "Dative Only", rule: "'aus, außer, bei, gegenüber, mit, nach, seit, von, zu' ALWAYS govern the Dative.", ex: "Nach dem Frühstück fahre ich mit der U-Bahn zur Arbeit.", en: "After breakfast I take the subway to work." },
          { tag: "Two-Way (Wechsel)", rule: "'an, auf, hinter, in, neben, über, unter, vor, zwischen' take DATIVE for static position (Wo?) and ACCUSATIVE for directional movement (Wohin?).", ex: "Ich stelle das Buch auf den Tisch (Akk) → Das Buch liegt auf dem Tisch (Dat).", en: "I put the book onto the table → The book lies on the table." },
          { tag: "Positional Pairs", rule: "Action + Akk vs. State + Dat: stellen/stehen, legen/liegen, setzen/sitzen, hängen (reg.)/hängen (irreg.), stecken/stecken.", ex: "Sie hängt das Bild an die Wand; jetzt hängt es an der Wand.", en: "She hangs the picture on the wall; now it hangs on the wall." },
          { tag: "Motion Still Wo?", rule: "If movement stays INSIDE one area (no boundary crossed), use DATIVE!", ex: "Die Kinder spielen im (in dem) Garten; wir laufen im Park.", en: "The children play in the garden; we run in the park." },
          { tag: "Nach vs Zu vs In", rule: "Going to cities/countries without article → nach (nach Berlin, nach Hause); to people/places/shops → zu (zum Arzt, zur Bank); into enclosed spaces or countries with article → in (ins Kino, in die Schweiz).", ex: "Ich fliege nach Spanien, fahre in die Schweiz und gehe zum Zahnarzt.", en: "I fly to Spain, travel to Switzerland, and go to the dentist." },
          { tag: "Time Preps", rule: "am + days/parts of day (am Montag), im + months/seasons (im Mai), um + clock time (um 8 Uhr), seit + Dat (ongoing since), vor + Dat (ago).", ex: "Am Freitag um neun Uhr treffen wir uns; ich wohne seit zwei Jahren hier.", en: "On Friday at 9 we meet; I have lived here for two years." },
          { tag: "Genitive Preps", rule: "'trotz, während, wegen, (an)statt, innerhalb, außerhalb, aufgrund' govern the Genitive in standard written German.", ex: "Wegen des starken Regens blieben wir während des Nachmittags drinnen.", en: "Because of the heavy rain we stayed inside during the afternoon." },
          { tag: "Contractions", rule: "Standard mandatory/common contractions: an dem→am, in dem→im, zu dem→zum, zu der→zur, bei dem→beim, von dem→vom, in das→ins, an das→ans.", ex: "Wir treffen uns beim Bäcker am Bahnhof.", en: "We meet at the bakery by the station." },
          { tag: "Gegenüber Position", rule: "With pronouns, 'gegenüber' follows the pronoun (mir gegenüber); with nouns it can precede or follow (gegenüber dem Bahnhof).", ex: "Das Hotel liegt dem Bahnhof direkt gegenüber.", en: "The hotel is directly across from the train station." }
        ],
        headers: ["Family", "Prepositions", "Case Trigger"],
        rows: [
          ["Accusative", "durch, für, gegen, ohne, um, bis", "Always Accusative (den / einen)"],
          ["Dative", "aus, außer, bei, gegenüber, mit, nach, seit, von, zu", "Always Dative (dem / der / den + -n)"],
          ["Two-Way (Wechsel)", "an, auf, hinter, in, neben, über, unter, vor, zwischen", "Wo? → Dative | Wohin? → Accusative"],
          ["Genitive", "trotz, während, wegen, (an)statt, aufgrund, innerhalb", "Genitive (des +(e)s / der)"]
        ],
        traps: [
          "Never say 'Ich gehe zu Hause' — static 'at home' is 'zu Hause', motion 'homeward' is 'nach Hause'!",
          "Countries with an article (die Schweiz, die Türkei, die USA) NEVER take 'nach': say 'in die Schweiz', 'in den USA'.",
          "Abstract/figurative uses of 'über' and 'auf' almost always take Accusative ('warten auf den Bus', 'sprechen über das Projekt')."
        ],
        checks: [
          { q: "Complete: 'Sie legt das Handy auf ___ Tisch, und jetzt liegt es auf ___ Tisch.'", opts: ["dem / den", "den / dem", "den / den"], ans: "den / dem", why: "'Legen' is directional (Wohin? → Akk: den); 'liegen' is static (Wo? → Dat: dem)." },
          { q: "Complete: 'Wir machen im Juli Urlaub in ___ Schweiz.'", opts: ["die", "der", "den"], ans: "der", why: "Static location (Wo? → Dative) with feminine 'die Schweiz' → 'in der Schweiz'." }
        ]
      },
      {
        id: "de-past-tenses",
        level: "A2",
        category: "Past Tenses",
        title: "5. Perfekt, Präteritum & Plusquamperfekt",
        summary: "Speak naturally with Perfekt, read and narrate cleanly with Präteritum, and sequence earlier past events with Plusquamperfekt.",
        rules: [
          { tag: "Spoken vs Written", rule: "In spoken German, Perfekt is the default past tense; Präteritum dominates novels, journalism, and formal reports.", ex: "Gestern habe ich meinen alten Freund getroffen (spoken).", en: "Yesterday I met my old friend." },
          { tag: "Always Präteritum", rule: "Even in everyday speech, use Präteritum for sein (war), haben (hatte), werden (wurde), es gab, and all 6 modals (konnte, musste, wollte, durfte, sollte).", ex: "Ich war müde und musste gestern länger arbeiten.", en: "I was tired and had to work longer yesterday." },
          { tag: "Perfekt mit Sein", rule: "Use 'sein' as auxiliary for (1) change of location (gehen, fahren, fliegen), (2) change of state (aufwachen, einschlafen, sterben, wachsen), plus sein, bleiben, werden, passieren.", ex: "Er ist früh aufgestanden und mit dem Zug nach Hamburg gefahren.", en: "He got up early and went to Hamburg by train." },
          { tag: "Partizip II Patterns", rule: "Regular: ge- + stem + -t (gemacht); Irregular: ge- + (shifted stem) + -en (gesprochen); Mixed: ge- + shifted stem + -t (gebracht, gedacht, gewusst).", ex: "Sie hat das Buch gelesen und mir sofort Bescheid gesagt.", en: "She read the book and let me know right away." },
          { tag: "No ge- Rule", rule: "Drop 'ge-' on (1) inseparable prefixes (be-, ver-, er-, ent-, emp-, ge-, miss-, zer-) and (2) ALL verbs ending in -ieren (studiert, telefoniert, reserviert).", ex: "Wir haben das Hotel online reserviert und schon bezahlt.", en: "We booked the hotel online and already paid." },
          { tag: "Separable Participle", rule: "Insert -ge- BETWEEN the separable prefix and the verb stem (eingekauft, angefangen, aufgestanden).", ex: "Der Kurs hat schon vor zwei Wochen angefangen.", en: "The course already started two weeks ago." },
          { tag: "Präteritum Regular", rule: "Stem + -te, -test, -te, -ten, -tet, -ten (insert -e- after -t/-d: arbeitete). Note 1st & 3rd singular are identical!", ex: "Er arbeitete drei Jahre in Wien und lernte viele Leute kennen.", en: "He worked three years in Vienna and met many people." },
          { tag: "Präteritum Strong", rule: "Vowel-shifted stem + (nothing), -st, (nothing), -en, -t, -en (ich ging, er ging; ich sprach, er sprach).", ex: "Sie nahm ihre Tasche, ging hinaus und schrieb später eine Nachricht.", en: "She took her bag, went out, and wrote a message later." },
          { tag: "Plusquamperfekt", rule: "hatte / war + Partizip II expresses an action completed BEFORE another past event ('had done').", ex: "Als wir am Bahnhof ankamen, war der Zug bereits abgefahren.", en: "When we arrived at the station, the train had already departed." },
          { tag: "Nachdem Sequence", rule: "'Nachdem' requires a strict one-step tense gap: Perfekt → Präsens; Plusquamperfekt → Präteritum/Perfekt.", ex: "Nachdem er die Prüfung bestanden hatte, feierte er mit Freunden.", en: "After he had passed the exam, he celebrated with friends." }
        ],
        headers: ["Infinitive", "Präteritum (er/sie)", "Perfekt (er/sie)", "Category"],
        rows: [
          ["machen / arbeiten", "machte / arbeitete", "hat gemacht / gearbeitet", "Regular (-t)"],
          ["studieren / erklären", "studierte / erklärte", "hat studiert / erklärt", "No ge- (-ieren / insep.)"],
          ["einkaufen / ankommen", "kaufte ein / kam an", "hat eingekauft / ist angekommen", "Separable (-ge- inside)"],
          ["sprechen / nehmen", "sprach / nahm", "hat gesprochen / genommen", "Strong (-en)"],
          ["bringen / denken / wissen", "brachte / dachte / wusste", "hat gebracht / gedacht / gewusst", "Mixed (vowel + -t)"],
          ["sein / bleiben / werden", "war / blieb / wurde", "ist gewesen / geblieben / geworden", "Sein auxiliary"]
        ],
        traps: [
          "Never add 'ge-' to '-ieren' verbs ('Ich habe gestudiert' is WRONG → 'Ich habe studiert').",
          "Remember 'bleiben' takes 'sein' even though nothing moves: 'Wir sind zu Hause geblieben' (NOT 'haben geblieben').",
          "With a direct object, 'fahren' and 'fliegen' can switch to 'haben': 'Ich habe das neue Auto gefahren'."
        ],
        checks: [
          { q: "Complete: 'Am Wochenende ___ wir wegen des Regens zu Hause ___.'", opts: ["haben / geblieben", "sind / geblieben", "sind / gebleibt"], ans: "sind / geblieben", why: "'Bleiben' always takes the auxiliary 'sein' and irregular participle 'geblieben'." },
          { q: "Complete: 'Nachdem sie das Buch gelesen ___, empfahl sie es mir.'", opts: ["hat", "hatte", "war"], ans: "hatte", why: "'Nachdem' + Präteritum main clause requires Plusquamperfekt ('hatte gelesen')." }
        ]
      },
      {
        id: "de-subordinate-clauses",
        level: "A2",
        category: "Clauses & Syntax",
        title: "6. Subordinate Clauses, Verb-Final Order & Als vs. Wenn",
        summary: "Master Nebensatz verb-final placement, verb-comma-verb inversion, and the exact distinction between als, wenn, wann, ob, and dass.",
        rules: [
          { tag: "Verb-Final Rule", rule: "Subordinating conjunctions (weil, dass, ob, wenn, als, obwohl, damit, bevor, nachdem, während, seitdem, bis, sobald) send the conjugated verb to the VERY END.", ex: "Ich lerne Deutsch, weil ich in Europa studieren möchte.", en: "I am learning German because I want to study in Europe." },
          { tag: "Verb-Comma-Verb", rule: "When a subordinate clause opens Position 1, the main clause starts IMMEDIATELY with its conjugated verb (Verb, Verb!).", ex: "Obwohl der Weg weit war, sind wir zu Fuß gegangen.", en: "Although the way was far, we went on foot." },
          { tag: "Mandatory Comma", rule: "German ALWAYS separates main and subordinate clauses with a comma — no exceptions.", ex: "Er sagt, dass er morgen pünktlich kommt.", en: "He says that he will come on time tomorrow." },
          { tag: "Separable Rejoin", rule: "In subordinate clauses, separable prefixes stay firmly attached at the end (weil der Zug um acht Uhr abfährt).", ex: "Sag mir Bescheid, sobald du in Frankfurt ankommst.", en: "Let me know as soon as you arrive in Frankfurt." },
          { tag: "Als vs Wenn", rule: "Use 'als' ONLY for a SINGLE completed event or phase in the past; use 'wenn' for present/future ('when/if') AND repeated past habits ('immer wenn').", ex: "Als ich zwölf war, zog meine Familie um; immer wenn es schneite, gingen wir raus.", en: "When I was twelve my family moved; whenever it snowed we went outside." },
          { tag: "Wann vs Wenn", rule: "'Wann' is strictly for questions (direct or indirect: 'Ich weiß nicht, wann er kommt'); never use 'wann' for 'when/if' conditions!", ex: "Kannst du mir sagen, wann die Bibliothek öffnet?", en: "Can you tell me when the library opens?" },
          { tag: "Ob (Whether)", rule: "Use 'ob' for indirect YES/NO questions — never use 'wenn' for 'if/whether'!", ex: "Ich bin nicht sicher, ob der Laden heute geöffnet ist.", en: "I am not sure whether the store is open today." },
          { tag: "Dass vs Das", rule: "'dass' (conjunction: 'that') introduces a verb-final clause and cannot be replaced by 'dieses/welches'; 'das' is an article or pronoun.", ex: "Ich glaube, dass das Buch, das du empfohlen hast, großartig ist.", en: "I believe that the book that you recommended is great." },
          { tag: "Modal Double Inf.", rule: "In a subordinate clause with Perfekt + modal (double infinitive), the auxiliary moves BEFORE the two infinitives!", ex: "...weil ich das Ticket nicht habe buchen können.", en: "...because I wasn't able to book the ticket." },
          { tag: "Indem (By -ing)", rule: "'Indem' introduces the method or means ('by doing X') with verb-final order.", ex: "Man verbessert sein Hörverstehen, indem man täglich Podcasts hört.", en: "One improves listening comprehension by listening to podcasts daily." }
        ],
        headers: ["Conjunction", "Meaning", "Grammar Trap to Avoid"],
        rows: [
          ["weil / da", "because / since", "Conjugated verb goes to the end (unlike 'denn')."],
          ["obwohl", "although", "Takes a clause + verb at end (unlike 'trotz' + Genitive noun)."],
          ["als", "when (ONE past event)", "Never use for present, future, or repeated past habits."],
          ["wenn", "if / when / whenever", "Never use for indirect yes/no questions (use 'ob')."],
          ["ob", "whether / if (indirect Q)", "Always verb-final: 'Ich frage mich, ob er Zeit hat.'"],
          ["indem", "by (+ -ing)", "Expresses means/method; never translate with 'bei'."]
        ],
        traps: [
          "Never say 'Ich weiß nicht, wenn er kommt' for 'whether he is coming' — always use 'ob' ('ob er kommt').",
          "Never drop 'dass' and keep verb-final order: either 'Er sagt, dass er krank ist' OR 'Er sagt, er ist krank' (V2).",
          "In 'Verb-Comma-Verb', never put the subject before the verb after a front subordinate clause ('Weil es regnet, wir bleiben' is WRONG → 'bleiben wir')."
        ],
        checks: [
          { q: "Complete: '___ ich letztes Jahr in Wien war, habe ich das Museum besucht.'", opts: ["Wenn", "Als", "Wann"], ans: "Als", why: "A single completed event in the past always takes 'als'." },
          { q: "Complete: 'Ich möchte wissen, ___ der Zug pünktlich ___.'", opts: ["wenn / ankommt", "ob / ankommt", "ob / kommt an"], ans: "ob / ankommt", why: "Indirect yes/no questions take 'ob', and separable verbs stay joined at the end." }
        ]
      },
      {
        id: "de-adjective-declension",
        level: "B1",
        category: "Modifiers",
        title: "7. Adjective Endings (Weak, Mixed & Strong) & Comparisons",
        summary: "Decode German's entire adjective-ending system in 3 simple principles, plus comparatives, superlatives, and nominalized adjectives.",
        rules: [
          { tag: "Predicate = Zero", rule: "Adjectives AFTER sein, werden, bleiben (not directly before a noun) take NO ending at all!", ex: "Die Aufgabe ist einfach und die Ergebnisse bleiben stabil.", en: "The task is simple and the results stay stable." },
          { tag: "Weak (After der-words)", rule: "After der/die/das/dieser/jeder/welcher, endings are ONLY -e (Nom sg + Akk fem/neut) or -en (everything else — Akk masc, all Dat, all Gen, all Plural!).", ex: "Der neue Kollege kennt den alten Plan der großen Firma.", en: "The new colleague knows the old plan of the big company." },
          { tag: "Mixed (After ein-words)", rule: "After ein/kein/mein/dein/unser, use -e/-en JUST like Weak, EXCEPT where ein- lacks a gender marker: Nom masc (-er), Nom/Akk neut (-es).", ex: "Ein guter Freund hat ein kleines Büro in einer ruhigen Straße.", en: "A good friend has a small office on a quiet street." },
          { tag: "Strong (No Article)", rule: "With NO article (bare uncountables, plurals, after numbers), the adjective itself carries the der-word ending (-er, -e, -es, -en, -em) — only Gen m/n uses -en!", ex: "Frischer Kaffee, kaltes Wasser und gute Ideen helfen immer.", en: "Fresh coffee, cold water, and good ideas always help." },
          { tag: "Golden Signal Rule", rule: "Every noun phrase needs ONE clear gender/case signal: if the article shows it, the adjective relaxes to -e/-en; if not, the adjective shows it!", ex: "mit kaltem Wasser (Dat n) vs. mit dem kalten Wasser.", en: "with cold water vs. with the cold water." },
          { tag: "Stem Tweaks", rule: "Drop -e- in dunk(e)l / teu(e)r (ein teures Auto); hoch drops 'c' before endings (ein hohes Gebäude).", ex: "Wir arbeiten in einem hohen Gebäude mit einer dunklen Fassade.", en: "We work in a tall building with a dark facade." },
          { tag: "Comparatives", rule: "Add -er (short a/o/u vowels often take Umlaut: alt→älter, groß→größer, kalt→kälter); compare inequality with 'als' and equality with 'so ... wie'.", ex: "Mein Laptop ist schneller als deiner, aber genauso leicht wie ihr Tablet.", en: "My laptop is faster than yours, yet just as light as her tablet." },
          { tag: "Irregular Comp.", rule: "Memorize the 5 irregulars: gut→besser→am besten; viel→mehr→am meisten; gern→lieber→am liebsten; hoch→höher→am höchsten; nah→näher→am nächsten.", ex: "Ich trinke gern Tee, aber morgens trinke ich lieber Kaffee.", en: "I like drinking tea, but in the morning I prefer coffee." },
          { tag: "Superlative Forms", rule: "Predicate/adverb: 'am + adj + -(e)sten' (am schnellsten); before a noun: 'der/die/das + adj + -(e)st- + case ending'.", ex: "Das ist die beste Lösung, und sie funktioniert am schnellsten.", en: "That is the best solution, and it works fastest." },
          { tag: "Nominalized Adj.", rule: "Capitalized adjectives (der Deutsche, ein Bekannter, etwas Gutes, nichts Neues) STILL take exact adjective endings!", ex: "Ein Bekannter hat mir etwas sehr Interessantes erzählt.", en: "An acquaintance told me something very interesting." }
        ],
        headers: ["Case", "Weak (der...)", "Mixed (ein...)", "Strong (no article)"],
        rows: [
          ["Nom (m / f / n / pl)", "-e / -e / -e / -en", "-er / -e / -es / -en", "-er / -e / -es / -e"],
          ["Akk (m / f / n / pl)", "-en / -e / -e / -en", "-en / -e / -es / -en", "-en / -e / -es / -e"],
          ["Dat (all genders & pl)", "-en / -en / -en / -en", "-en / -en / -en / -en", "-em / -er / -em / -en"],
          ["Gen (all genders & pl)", "-en / -en / -en / -en", "-en / -en / -en / -en", "-en / -er / -en / -er"]
        ],
        traps: [
          "Never confuse 'als' and 'wie': use 'als' for unequal comparatives ('größer als'), and 'wie' for equality ('so groß wie').",
          "After 'etwas, viel, wenig, nichts, alles', neuter nominalized adjectives take strong endings: 'etwas Schönes', 'nichts Neues'.",
          "Watch 'hoch': without an ending it is 'hoch', with any ending it drops the 'c': 'ein hoher Berg', 'höher'."
        ],
        checks: [
          { q: "Complete: 'Wir trinken morgens gern ___ Kaffee mit ___ Milch.'", opts: ["frischen / kalter", "frischer / kalte", "frischen / kalten"], ans: "frischen / kalter", why: "No articles → Strong endings: Akk masc (-en: frischen) and Dat fem after mit (-er: kalter)." },
          { q: "Complete: 'Dieses Buch ist viel spannender ___ der Film.'", opts: ["wie", "als", "denn"], ans: "als", why: "Comparative inequality always uses 'als' in standard German." }
        ]
      },
      {
        id: "de-pronouns-reflexives",
        level: "B1",
        category: "Pronouns & Verbs",
        title: "8. Pronoun Order, Dative Verbs, Reflexives & Da-/Wo- Compounds",
        summary: "Order double objects automatically, master mandatory Dative verbs, handle Accusative vs. Dative reflexives, and build da-/wo- prepositional compounds.",
        rules: [
          { tag: "2 Nouns: Dat→Akk", rule: "When BOTH objects are nouns, Dative (person) comes BEFORE Accusative (thing).", ex: "Ich schenke meinem Vater (Dat) eine Uhr (Akk).", en: "I give my father a watch." },
          { tag: "1 Pronoun First", rule: "When ONE object is a pronoun and one is a noun, the PRONOUN always comes first!", ex: "Ich schenke sie (Akk) meinem Vater. / Ich schenke ihm (Dat) eine Uhr.", en: "I give it to my father. / I give him a watch." },
          { tag: "2 Pronouns: Akk→Dat", rule: "When BOTH objects are pronouns, ACCUSATIVE comes BEFORE Dative (opposite of two nouns!).", ex: "Ich gebe es (Akk) ihm (Dat) morgen zurück.", en: "I will give it back to him tomorrow." },
          { tag: "Core Dative Verbs", rule: "These verbs ALWAYS take a Dative object (no Accusative!): helfen, danken, gefallen, gehören, glauben, folgen, gratulieren, passen, schmecken, vertrauen, antworten, wehtun.", ex: "Kannst du mir helfen? Dieses Hemd gefällt mir sehr gut.", en: "Can you help me? I really like this shirt." },
          { tag: "Reflexive Default", rule: "Most reflexive pronouns are Accusative (mich, dich, sich, uns, euch, sich).", ex: "Ich freue mich auf das Wochenende und beeile mich.", en: "I look forward to the weekend and hurry up." },
          { tag: "Dative Reflexive", rule: "If the verb ALSO has a separate Accusative direct object (like a body part or item), ich/du shift to Dative: mir / dir!", ex: "Ich wasche mir die Hände; du merkst dir das Wort.", en: "I wash my hands; you memorize the word." },
          { tag: "Da- Compounds", rule: "Refer to THINGS or whole clauses after prepositions with da- + prep (dar- before vowels: darauf, daran, darüber, damit, dafür) — NEVER 'auf es'!", ex: "Wartest du auf den Bus? — Ja, ich warte schon lange darauf.", en: "Are you waiting for the bus? — Yes, I've been waiting for it a long time." },
          { tag: "People ≠ Da-", rule: "NEVER use da- or wo- compounds for PEOPLE — always use preposition + personal/interrogative pronoun (auf ihn, mit wem)!", ex: "Auf wen wartest du? — Ich warte auf ihn.", en: "Whom are you waiting for? — I am waiting for him." },
          { tag: "Wo- Questions", rule: "Ask about THINGS after prepositional verbs with wo(r)- + prep (Worüber sprecht ihr? Wofür interessierst du dich?).", ex: "Woran denkst du gerade? — Ich denke an die Prüfung.", en: "What are you thinking about right now? — I am thinking about the exam." },
          { tag: "Da- + dass Bridge", rule: "Use a da- compound in the main clause to anticipate an upcoming dass- or zu-infinitive clause.", ex: "Ich freue mich darauf, dich bald wiederzusehen.", en: "I am looking forward to seeing you again soon." }
        ],
        headers: ["Prepositional Verb", "For Things (Wo-/Da-)", "For People (Prep + Pron.)"],
        rows: [
          ["warten auf (+ Akk)", "Worauf? → darauf", "Auf wen? → auf ihn / sie"],
          ["sich freuen auf (+ Akk)", "Worauf? → darauf (future)", "Auf wen? → auf dich"],
          ["sich freuen über (+ Akk)", "Worüber? → darüber (present/past)", "Über wen? → über ihn"],
          ["denken an (+ Akk)", "Woran? → daran", "An wen? → an sie"],
          ["sprechen mit (+ Dat)", "—", "Mit wem? → mit ihm / ihr"],
          ["sich interessieren für (+ Akk)", "Wofür? → dafür", "Für wen? → für sie"]
        ],
        traps: [
          "Never say 'Ich warte auf es' or 'Ich freue mich auf es' — inanimate things REQUIRE 'darauf'.",
          "Distinguish 'sich freuen auf' (future anticipation) from 'sich freuen über' (joy about something happening now or already received).",
          "Never say 'Ich wasche mich die Hände' — because 'die Hände' is Accusative, the reflexive pronoun becomes Dative 'mir'."
        ],
        checks: [
          { q: "Replace both objects in 'Ich zeige dem Kunden den Vertrag':", opts: ["Ich zeige ihm ihn.", "Ich zeige ihn ihm.", "Ich zeige es ihm."], ans: "Ich zeige ihn ihm.", why: "When both objects are pronouns, Accusative ('ihn' for der Vertrag) precedes Dative ('ihm')." },
          { q: "Complete: 'Hast du dich schon ___ die neue Wohnung gefreut?' — 'Ja, ich freue mich sehr ___!'", opts: ["über / darüber", "auf / auf es", "über / über es"], ans: "über / darüber", why: "Use 'über' for something already obtained and 'darüber' (never 'über es') for things." }
        ]
      },
      {
        id: "de-infinitives-purpose",
        level: "B1",
        category: "Clauses & Verbs",
        title: "9. Zu-Infinitive Clauses, Um...zu vs. Damit & Ohne/Anstatt",
        summary: "Construct crisp infinitive clauses, know exactly when to omit 'zu', and choose between um...zu and damit cleanly.",
        rules: [
          { tag: "Basic zu + Inf.", rule: "Place 'zu' right before the final infinitive after verbs of planning, trying, hoping, forgetting, and impersonal 'Es ist + adj.' phrases.", ex: "Ich versuche, jeden Abend zwanzig Minuten zu lesen.", en: "I try to read twenty minutes every evening." },
          { tag: "Separable + zu", rule: "In separable verbs, 'zu' wedges INSIDE between prefix and stem as ONE word (einzukaufen, anzufangen, aufzuräumen).", ex: "Vergiss nicht, das Fenster vor der Abreise zuzumachen!", en: "Don't forget to close the window before leaving!" },
          { tag: "Zero zu Verbs", rule: "NEVER use 'zu' after: (1) all 6 modal verbs, (2) gehen/fahren/kommen, (3) sehen/hören/fühlen, (4) lassen, bleiben, lernen, helfen.", ex: "Ich gehe einkaufen, höre ihn singen und lasse mein Rad reparieren.", en: "I go shopping, hear him singing, and have my bike repaired." },
          { tag: "Um...zu (Same Subj.)", rule: "Express purpose ('in order to') with 'um ... zu + Inf.' ONLY when main and purpose clauses share the EXACT SAME subject.", ex: "Sie lernt Französisch, um in Paris zu arbeiten.", en: "She is learning French in order to work in Paris." },
          { tag: "Damit (Diff. Subj.)", rule: "When the two clauses have DIFFERENT subjects, you MUST use 'damit' (verb-final) instead of um...zu!", ex: "Ich spreche langsam, damit alle Teilnehmer mich verstehen.", en: "I speak slowly so that all participants understand me." },
          { tag: "Ohne...zu / Ohne dass", rule: "'Ohne ... zu + Inf.' (same subject: 'without doing') vs. 'ohne dass' (different subjects).", ex: "Er verließ den Raum, ohne ein einziges Wort zu sagen.", en: "He left the room without saying a single word." },
          { tag: "(An)statt...zu", rule: "'(An)statt ... zu + Inf.' (same subject: 'instead of doing') vs. '(an)statt dass' (different subjects).", ex: "Anstatt lange zu warten, nahmen wir einfach die Straßenbahn.", en: "Instead of waiting long, we simply took the tram." },
          { tag: "Brauchen + nicht + zu", rule: "Negative 'nicht/nur brauchen' acts like 'nicht müssen' and ALWAYS takes 'zu + Inf.' in standard German.", ex: "Du brauchst heute nicht früh aufzustehen.", en: "You don't need to get up early today." },
          { tag: "Haben / Sein + zu", rule: "'haben + zu + Inf.' = active obligation ('must do'); 'sein + zu + Inf.' = passive possibility/obligation ('can/must be done').", ex: "Diese Regel ist leicht zu verstehen; wir haben noch viel zu tun.", en: "This rule is easy to understand; we still have much to do." },
          { tag: "Scheinen + zu", rule: "'Scheinen + zu + Inf.' translates 'seems to' cleanly without a clunky dass-clause.", ex: "Die neue Methode scheint hervorragend zu funktionieren.", en: "The new method seems to work brilliantly." }
        ],
        headers: ["Meaning", "Same Subject (Infinitive)", "Different Subjects (Subordinate Clause)"],
        rows: [
          ["in order to / so that", "um ... zu + Inf.", "damit ... + finite verb"],
          ["without doing / without X doing", "ohne ... zu + Inf.", "ohne dass ... + finite verb"],
          ["instead of doing / instead of X doing", "(an)statt ... zu + Inf.", "(an)statt dass ... + finite verb"],
          ["that (hope/plan/promise)", "..., ... zu + Inf.", "..., dass ... + finite verb"]
        ],
        traps: [
          "Never use 'um...zu' when subjects differ ('Ich erkläre es, um du es zu verstehen' is WRONG → 'damit du es verstehst').",
          "Never write 'zu einkaufen' or 'einkaufen zu' — separable verbs always fuse as 'einzukaufen'.",
          "Do not insert 'zu' after 'gehen' or 'lassen': say 'Ich gehe schwimmen' and 'Ich lasse ihn warten'."
        ],
        checks: [
          { q: "Complete: 'Ich habe vor, morgen früh mit dem Training ___.'", opts: ["zu anfangen", "anzufangen", "anfangen zu"], ans: "anzufangen", why: "'Anfangen' is separable, so 'zu' wedges inside as one word: 'anzufangen'." },
          { q: "Complete: 'Sie schickt mir die Notizen, ___ ich mich gut vorbereiten kann.'", opts: ["um", "damit", "für"], ans: "damit", why: "The subjects differ ('sie' vs. 'ich'), so 'damit' is mandatory." }
        ]
      },
      {
        id: "de-relatives-ndecl",
        level: "B1",
        category: "Clauses & Nouns",
        title: "10. Relative Clauses & N-Declension (Weak Masculine Nouns)",
        summary: "Connect clauses with exact relative pronouns (including Dative plural denen and Genitive dessen/deren) and spot N-declension nouns before exams penalize them.",
        rules: [
          { tag: "2-Step Relative Rule", rule: "A relative pronoun gets its GENDER & NUMBER from the noun it refers to, and its CASE from its grammatical job inside the relative clause!", ex: "Das ist der Kollege (m sg), dem (Dat inside clause) ich geholfen habe.", en: "That is the colleague whom I helped." },
          { tag: "Verb-Final & Commas", rule: "Every relative clause is enclosed in commas and pushes its conjugated verb to the very end.", ex: "Das Buch, das auf dem Tisch liegt, gehört meiner Schwester.", en: "The book lying on the table belongs to my sister." },
          { tag: "5 Special Forms", rule: "Relative pronouns match der/die/das EXCEPT 5 forms: Dat pl = denen; Gen m/n = dessen; Gen f/pl = deren!", ex: "Die Freunde, denen ich vertraue, und die Autorin, deren Buch ich lese.", en: "The friends whom I trust, and the author whose book I read." },
          { tag: "Dessen / Deren", rule: "'dessen' (masc/neut antecedent) and 'deren' (fem/plural antecedent) mean 'whose' — the noun immediately following drops its article!", ex: "Der Nachbar, dessen Hund oft bellt, ist sehr freundlich.", en: "The neighbor whose dog often barks is very friendly." },
          { tag: "Prep + Relative", rule: "When the relative clause verb takes a preposition, place that preposition directly BEFORE the relative pronoun (never strand it at the end!).", ex: "Die Stadt, in der ich studiert habe, liegt am Rhein.", en: "The city in which I studied lies on the Rhine." },
          { tag: "Was as Relative", rule: "Use 'was' (never 'das') after: alles, nichts, etwas, viel, wenig, neuter superlatives (das Beste), or when referring to an ENTIRE preceding clause.", ex: "Er kam pünktlich, was mich sehr gefreut hat. Alles, was du sagst, stimmt.", en: "He arrived on time, which pleased me greatly. Everything you say is true." },
          { tag: "Wo as Relative", rule: "Use 'wo' for cities, countries without articles, and adverbs of place (dort, überall).", ex: "Wien, wo ich drei Monate gewohnt habe, ist eine tolle Stadt.", en: "Vienna, where I lived for three months, is a great city." },
          { tag: "N-Declension Core", rule: "Weak masculine nouns add -(e)n in ALL singular cases EXCEPT Nominative (Akk, Dat, Gen = -(e)n!).", ex: "Ich sehe den Studenten (Akk), spreche mit dem Kunden (Dat) und kenne den Namen (Akk).", en: "I see the student, speak with the client, and know the name." },
          { tag: "N-Declension Clues", rule: "Spot them by endings: masc. -e people/animals (der Junge, der Kollege, der Kunde, der Franzose, der Löwe) + -ent, -ant, -ist, -oge, -at (Student, Praktikant, Journalist, Biologe) + der Mensch, der Herr, der Nachbar.", ex: "Wir danken dem Journalisten und dem Kollegen für ihren Bericht.", en: "We thank the journalist and the colleague for their report." },
          { tag: "Genitive -ns Group", rule: "6 nouns add -n in Akk/Dat and -ns in Genitive: der Name (des Namens), der Gedanke, der Glaube, der Wille, der Buchstabe, plus neuter das Herz (des Herzens).", ex: "Trotz des guten Willens blieb das Problem des Namens ungelöst.", en: "Despite good will, the problem of the name remained unsolved." }
        ],
        headers: ["Case", "Masculine", "Feminine", "Neuter", "Plural"],
        rows: [
          ["Nominative", "der", "die", "das", "die"],
          ["Accusative", "den", "die", "das", "die"],
          ["Dative", "dem", "der", "dem", "denen (! )"],
          ["Genitive ('whose')", "dessen (! )", "deren (! )", "dessen (! )", "deren (! )"]
        ],
        traps: [
          "Never write 'Die Leute, mit den ich arbeite' — Dative plural relative pronoun is ALWAYS 'denen' ('mit denen').",
          "Never use 'das' after 'alles / nichts / das Beste': say 'Das Beste, was mir passiert ist' (NOT 'das mir passiert ist').",
          "Watch 'der Herr': singular adds only '-n' (den/dem/des Herrn), while plural adds '-en' (die Herren)."
        ],
        checks: [
          { q: "Complete: 'Das ist die Firma, ___ Produkte weltweit bekannt sind.'", opts: ["dessen", "deren", "der"], ans: "deren", why: "Feminine antecedent ('die Firma') + Genitive ('whose') requires 'deren'." },
          { q: "Complete: 'Ich spreche gerade mit dem neuen ___ aus Frankreich.'", opts: ["Kollege", "Kollegen", "Kolleges"], ans: "Kollegen", why: "'Der Kollege' is an N-declension masculine noun and takes '-n' in Dative singular." }
        ]
      },
      {
        id: "de-konjunktiv2",
        level: "B2",
        category: "Hypotheticals",
        title: "11. Konjunktiv II (Unreal Present, Past & Polite Speech)",
        summary: "Express polite requests, advice, wishes, counterfactual conditions, and 'as if' comparisons cleanly with real Konjunktiv II stems and würde + Infinitiv.",
        rules: [
          { tag: "Core Real Stems", rule: "ALWAYS prefer the compact real Konjunktiv II forms (NOT würde!) for: wäre (sein), hätte (haben), würde (werden), könnte, müsste, dürfte, sollte, wollte, möchte, wüsste, gäbe.", ex: "Wenn ich mehr Zeit hätte, wäre ich jetzt schon in den Bergen.", en: "If I had more time, I would already be in the mountains." },
          { tag: "Würde + Infinitiv", rule: "For regular verbs and archaic strong stems, use 'würde + Infinitiv' at the end (it sounds far more natural in modern German).", ex: "An deiner Stelle würde ich das Angebot sofort annehmen.", en: "In your place I would accept the offer immediately." },
          { tag: "Polite Softeners", rule: "Könnten Sie...?, Hätten Sie...?, Wären Sie so freundlich...?, Ich hätte gern... are the gold standard of German politeness.", ex: "Könnten Sie mir bitte den Bericht bis Freitag zusenden?", en: "Could you please send me the report by Friday?" },
          { tag: "Past Unreal (Counterfactual)", rule: "hätte / wäre + Partizip II expresses counterfactual past events ('would have done / had done').", ex: "Wenn wir früher losgefahren wären, hätten wir den Zug erreicht.", en: "If we had left earlier, we would have caught the train." },
          { tag: "Past Modal Unreal", rule: "hätte + Infinitive + Modal Infinitive ('could have / should have'): 'Du hättest mich anrufen können!'", ex: "Wir hätten das Problem viel schneller lösen können.", en: "We could have solved the problem much faster." },
          { tag: "Omit Wenn (Inversion)", rule: "Drop 'wenn' and put the Konjunktiv II verb in Position 1 for concise, elevated B2/C1 style!", ex: "Hätte ich das gewusst, wäre ich sofort gekommen.", en: "Had I known that, I would have come immediately." },
          { tag: "Wishes (doch / nur)", rule: "Unreal wishes add 'doch / nur / bloß' with either 'Wenn ... doch ...!' or verb-first 'Wäre es doch schon Sommer!'.", ex: "Wenn ich doch bloß mehr Geduld hätte!", en: "If only I just had more patience!" },
          { tag: "Als ob / Als wenn", rule: "'als ob' and 'als wenn' ('as if') send Konjunktiv II to the end; bare 'als' triggers immediate verb inversion!", ex: "Er tut so, als ob er alles wüsste (= als wüsste er alles).", en: "He acts as if he knew everything." },
          { tag: "Fast / Beinahe", rule: "'fast / beinahe + Past Konjunktiv II' translates 'almost did (something that didn't happen)'.", ex: "Ich hätte meinen Schlüssel beinahe im Café vergessen!", en: "I almost forgot my key at the café!" },
          { tag: "Sollte (Advice)", rule: "'Du solltest...' = 'You should...' (present advice); 'Du hättest ... sollen' = 'You should have...' (past reproach).", ex: "Du solltest heute früh schlafen gehen.", en: "You should go to sleep early today." }
        ],
        headers: ["Infinitive", "ich / er / sie / es", "du", "wir / sie", "Past Unreal Example"],
        rows: [
          ["sein / haben", "wäre / hätte", "wär(e)st / hättest", "wären / hätten", "wäre gewesen / hätte gehabt"],
          ["können / müssen", "könnte / müsste", "könntest / müsstest", "könnten / müssten", "hätte ... können / müssen"],
          ["dürfen / sollen", "dürfte / sollte", "dürftest / solltest", "dürften / sollten", "hätte ... dürfen / sollen"],
          ["wissen / geben", "wüsste / gäbe", "wüsstest / gäbest", "wüssten / gäben", "hätte gewusst / gegeben"],
          ["regular verbs", "würde + Inf.", "würdest + Inf.", "würden + Inf.", "hätte / wäre + Partizip II"]
        ],
        traps: [
          "Never say 'Wenn ich Zeit haben würde' — avoid 'würde' with haben, sein, and modals; use 'Wenn ich Zeit hätte'.",
          "Remember 'sollte' and 'wollte' take NO Umlaut in Konjunktiv II (unlike könnte, müsste, dürfte, möchte).",
          "In a subordinate clause with a past unreal modal, 'hätte' goes BEFORE the double infinitive: '...wenn ich es hätte wissen können'."
        ],
        checks: [
          { q: "Complete: '___ ich gestern Zeit gehabt, wäre ich zur Feier gekommen.'", opts: ["Wenn", "Hätte", "Würde"], ans: "Hätte", why: "Omitting 'wenn' puts the Konjunktiv II auxiliary ('Hätte') in Position 1." },
          { q: "Complete: 'Sie spricht, als ___ sie das Land seit Jahren.'", opts: ["ob kennt", "kennte", "würde kennen"], ans: "kennte", why: "Bare 'als' (without 'ob') triggers immediate Konjunktiv II verb inversion ('als kennte sie...')." }
        ]
      },
      {
        id: "de-passive-alternatives",
        level: "B2",
        category: "Voice & Style",
        title: "12. Vorgangspassiv, Zustandspassiv & Passive Alternatives",
        summary: "Distinguish process passive (werden) from state passive (sein), mark agents accurately with von vs. durch, and deploy sleek active substitutes.",
        rules: [
          { tag: "Vorgangspassiv", rule: "werden (conjugated) + Partizip II describes an ACTION/PROCESS being performed.", ex: "Die neue Brücke wird gerade gebaut und nächstes Jahr eröffnet.", en: "The new bridge is currently being built and will be opened next year." },
          { tag: "Perfekt Passive", rule: "Use 'ist/sind + Partizip II + worden' — DROP the 'ge-' on 'geworden' in passive voice!", ex: "Der Vertrag ist gestern von beiden Seiten unterschrieben worden.", en: "The contract was signed yesterday by both sides." },
          { tag: "Modal Passive", rule: "Modal verb (Pos. 2) + Partizip II + werden (at the end).", ex: "Alle Rechnungen müssen bis Ende des Monats geprüft werden.", en: "All invoices must be reviewed by the end of the month." },
          { tag: "Zustandspassiv", rule: "sein (conjugated) + Partizip II describes the RESULTING STATE after an action is complete.", ex: "Das Museum ist montags geschlossen; die Tür ist wieder geöffnet.", en: "The museum is closed on Mondays; the door is open again." },
          { tag: "Von vs Durch", rule: "Use 'von + Dat' for the direct agent/person or natural force; use 'durch + Akk' for the means, instrument, or intermediary cause.", ex: "Die Studie wurde von Experten durch neue Messdaten bestätigt.", en: "The study was confirmed by experts through new measurement data." },
          { tag: "Dative Stays Dative", rule: "A Dative object NEVER becomes Nominative in German passive — keep it in Dative with a 3rd-person singular verb!", ex: "Mir wird sofort geholfen. / Dem Kunden wurde freundlich geantwortet.", en: "I am being helped right away. / The client was answered politely." },
          { tag: "Subjectless Passive", rule: "Intransitive verbs form impersonal passives with dummy 'es' in Position 1 (which disappears if anything else takes Pos. 1!).", ex: "Es wird hier nicht geraucht → Hier wird nicht geraucht.", en: "No smoking here." },
          { tag: "Sich lassen + Inf.", rule: "Active passive-substitute for 'can be done' (können + Passiv).", ex: "Dieses Problem lässt sich leicht lösen (= kann leicht gelöst werden).", en: "This problem can easily be solved." },
          { tag: "Sein + zu + Inf.", rule: "Active passive-substitute for 'must / can be done'.", ex: "Die Anweisungen sind genau zu befolgen (= müssen befolgt werden).", en: "The instructions must be followed precisely." },
          { tag: "-bar / -lich Adj.", rule: "Suffixes -bar and -lich convert transitive verbs into passive possibility adjectives (machbar, lesbar, erklärlich).", ex: "Die Lösung ist gut nachvollziehbar und technisch machbar.", en: "The solution is easy to follow and technically feasible." }
        ],
        headers: ["Tense", "Vorgangspassiv (Action)", "Zustandspassiv (Resulting State)"],
        rows: [
          ["Präsens", "Die Tür wird geöffnet.", "Die Tür ist geöffnet."],
          ["Präteritum", "Die Tür wurde geöffnet.", "Die Tür war geöffnet."],
          ["Perfekt", "Die Tür ist geöffnet worden (!)", "Die Tür ist geöffnet gewesen."],
          ["Futur I", "Die Tür wird geöffnet werden.", "Die Tür wird geöffnet sein."],
          ["With Modal", "Die Tür muss geöffnet werden.", "Die Tür muss geöffnet sein."]
        ],
        traps: [
          "Never write 'ist gebaut geworden' in passive Perfekt — always drop 'ge-': 'ist gebaut worden'.",
          "Never say 'Ich werde geholfen' — 'helfen' takes Dative, so say 'Mir wird geholfen' or 'Es wird mir geholfen'.",
          "Never keep dummy 'es' after Pos. 1: say 'Am Sonntag wird getanzt', NOT 'Am Sonntag wird es getanzt'."
        ],
        checks: [
          { q: "Choose the correct Perfekt passive: 'The error was quickly fixed.'", opts: ["Der Fehler ist schnell behoben geworden.", "Der Fehler ist schnell behoben worden.", "Der Fehler hat schnell behoben worden."], ans: "Der Fehler ist schnell behoben worden.", why: "Passive Perfekt always uses 'sein + Partizip II + worden' (without 'ge-')." },
          { q: "Choose the correct passive of 'Man hilft den neuen Studenten':", opts: ["Die neuen Studenten werden geholfen.", "Den neuen Studenten wird geholfen.", "Den neuen Studenten werden geholfen."], ans: "Den neuen Studenten wird geholfen.", why: "Dative objects remain Dative, and the passive verb defaults to 3rd-person singular ('wird')." }
        ]
      },
      {
        id: "de-double-connectors",
        level: "B2",
        category: "Discourse & Logic",
        title: "13. Double Connectors & Argumentation Syntax",
        summary: "Elevate Goethe B2/C1 essays and presentations using two-part connectors with exact verb-position discipline.",
        rules: [
          { tag: "Je...desto / umso", rule: "'je + comparative ... (verb-final), desto/umso + comparative + VERB + subject!'", ex: "Je regelmäßiger man übt, desto schneller reagiert das Gedächtnis.", en: "The more regularly one practices, the faster memory reacts." },
          { tag: "Sowohl...als auch", rule: "'Both ... and' — joins two equal positive elements; when joining two subjects, the verb is normally plural.", ex: "Sie beherrscht sowohl analytische Methoden als auch drei Fremdsprachen.", en: "She masters both analytical methods and three foreign languages." },
          { tag: "Weder...noch", rule: "'Neither ... nor' — inherently negative (NEVER add 'nicht' or 'kein'!).", ex: "Er trinkt weder Kaffee noch schwarzen Tee am Abend.", en: "He drinks neither coffee nor black tea in the evening." },
          { tag: "Entweder...oder", rule: "'Either ... or' — when 'entweder' opens Position 1 of a clause, it may take Pos. 0 or Pos. 1 (both accepted; Pos. 0 is standard).", ex: "Entweder fahren wir mit dem Zug, oder wir verschieben die Reise.", en: "Either we take the train, or we postpone the trip." },
          { tag: "Nicht nur...sondern auch", rule: "'Not only ... but also' — builds strong persuasive emphasis; 'sondern' stays in Pos. 0.", ex: "Der Kurs erweitert nicht nur den Wortschatz, sondern stärkt auch die Aussprache.", en: "The course not only expands vocabulary, but also strengthens pronunciation." },
          { tag: "Zwar...aber", rule: "'Admittedly / It is true that ..., but ...' — the #1 B2/C1 concession frame for balanced essays.", ex: "Die Wohnung ist zwar klein, aber sie liegt direkt am Park.", en: "Admittedly the apartment is small, but it is right next to the park." },
          { tag: "Einerseits...andererseits", rule: "'On the one hand ..., on the other hand ...' — both occupy Position 1 and trigger immediate verb inversion!", ex: "Einerseits spart Homeoffice Zeit, andererseits fehlt der direkte Kontakt.", en: "On the one hand remote work saves time; on the other hand direct contact is missing." },
          { tag: "Mal...mal / Teils...teils", rule: "'Sometimes ... sometimes' (mal...mal) and 'partly ... partly' (teils...teils) add crisp stylistic rhythm.", ex: "Das Wetter im April ist mal sonnig, mal regnerisch.", en: "April weather is sometimes sunny, sometimes rainy." },
          { tag: "Je nachdem", rule: "'Depending on' — followed by a W-word or 'ob' with verb-final order.", ex: "Wir essen draußen oder drinnen, je nachdem, wie das Wetter wird.", en: "We'll eat outside or inside, depending on how the weather turns out." },
          { tag: "Wohingegen / Während", rule: "'Während' and formal 'wohingegen' ('whereas') contrast two clauses with verb-final syntax.", ex: "In Großstädten steigen die Mieten, wohingegen manche Regionen günstiger bleiben.", en: "In big cities rents rise, whereas some regions remain more affordable." }
        ],
        headers: ["Double Connector", "Meaning", "Word-Order Note"],
        rows: [
          ["je + comp. ..., desto + comp. ...", "the more ..., the more ...", "je-clause = verb-final; desto-clause = comp. + Verb + Subj."],
          ["sowohl ... als auch ...", "both ... and ...", "Joins parallel nouns, verbs, or phrases."],
          ["nicht nur ..., sondern auch ...", "not only ..., but also ...", "'sondern' is Pos. 0 (no inversion)."],
          ["weder ... noch ...", "neither ... nor ...", "No extra 'nicht' or 'kein'!"],
          ["zwar ..., aber / jedoch ...", "admittedly ..., yet ...", "'aber' is Pos. 0; 'jedoch' can be Pos. 0 or Pos. 1."],
          ["einerseits ..., andererseits ...", "on the one hand ..., on the other ...", "Both trigger V2 inversion when opening a clause."]
        ],
        traps: [
          "In 'je...desto', NEVER leave the verb at the end of the 'desto' clause ('desto besser du sprichst' is WRONG → 'desto besser sprichst du').",
          "Never double-negate with 'weder...noch' ('Ich habe weder Zeit noch kein Geld' is WRONG → 'weder Zeit noch Geld').",
          "Avoid putting 'aber' immediately before the verb after 'zwar': say 'Er ist zwar müde, aber er arbeitet weiter' (or '...jedoch arbeitet er weiter')."
        ],
        checks: [
          { q: "Complete: 'Je mehr ich lese, ___ mein Wortschatz.'", opts: ["desto größer wird", "desto wird größer", "desto größer mein Wortschatz wird"], ans: "desto größer wird", why: "In the 'desto' clause, the conjugated verb immediately follows 'desto + comparative'." },
          { q: "Choose the correct sentence:", opts: ["Einerseits ich mag die Stadt, andererseits ist sie teuer.", "Einerseits mag ich die Stadt, andererseits ist sie teuer.", "Einerseits mag ich die Stadt, andererseits sie ist teuer."], ans: "Einerseits mag ich die Stadt, andererseits ist sie teuer.", why: "Both 'einerseits' and 'andererseits' occupy Position 1 and trigger verb-subject inversion." }
        ]
      },
      {
        id: "de-participles-nominal",
        level: "C1",
        category: "Academic Style",
        title: "14. Extended Participial Attributes & Academic Nominalstil",
        summary: "Read dense German news and university papers effortlessly by unpacking left-branching participial modifiers and converting Verbalstil to Nominalstil.",
        rules: [
          { tag: "Partizip I (Active)", rule: "Infinitive + -d (lesend, wachsend, laufend) + adjective ending = active, ongoing action ('who/which is doing').", ex: "der schnell wachsende Markt (= der Markt, der schnell wächst)", en: "the rapidly growing market" },
          { tag: "Partizip II (Passive)", rule: "Partizip II + adjective ending = passive completed state (transitive verbs) or active completed motion (sein-verbs like angekommen).", ex: "der gestern unterschriebene Vertrag (= der Vertrag, der gestern unterschrieben wurde)", en: "the contract signed yesterday" },
          { tag: "Extended Left Stack", rule: "German packs time, place, and agent BETWEEN the article and the participle — decode from right to left (noun → participle → modifiers)!", ex: "die [von dem Team gestern sorgfältig geprüften] Daten", en: "the data carefully reviewed yesterday by the team" },
          { tag: "Gerundiv (zu + Part. I)", rule: "'zu + Partizip I + adj. ending' compresses a passive modal clause ('that must/can be done') into one phrase!", ex: "eine dringend zu lösende Aufgabe (= eine Aufgabe, die dringend gelöst werden muss)", en: "a task that urgently must be solved" },
          { tag: "Nominalstil Cause", rule: "Convert 'weil / da + clause' into 'wegen / aufgrund / infolge + Genitive noun'.", ex: "Weil die Energiepreise stiegen → Aufgrund der steigenden Energiepreise", en: "Because energy prices rose → Due to rising energy prices" },
          { tag: "Nominalstil Concession", rule: "Convert 'obwohl + clause' into 'trotz / ungeachtet + Genitive noun'.", ex: "Obwohl es starke Kritik gab → Trotz starker Kritik", en: "Although there was strong criticism → Despite strong criticism" },
          { tag: "Nominalstil Time", rule: "Convert 'bevor / während / nachdem / als' into 'vor / während / nach / bei + noun'.", ex: "Nachdem der Bericht veröffentlicht wurde → Nach Veröffentlichung des Berichts", en: "After the report was published → Following publication of the report" },
          { tag: "Nominalstil Purpose", rule: "Convert 'um ... zu / damit' into 'zur / zum + nominalized verb (-ung / Infinitive)'.", ex: "Um die Qualität zu sichern → Zur Sicherung der Qualität", en: "In order to ensure quality → For the assurance of quality" },
          { tag: "Nominalstil Condition", rule: "Convert 'wenn + clause' into 'bei + Dat' or 'im Falle + Gen'.", ex: "Wenn Fragen auftreten → Bei auftretenden Fragen / Im Falle von Fragen", en: "If questions arise → In the event of questions" },
          { tag: "Balanced Register", rule: "In TestDaF / Goethe C1 writing, combine 1–2 crisp nominal phrases per paragraph with clear Verbalstil so prose stays readable rather than bloated.", ex: "Zur Senkung der Kosten prüft das Unternehmen neue Lieferwege.", en: "To reduce costs, the company is reviewing new supply routes." }
        ],
        headers: ["Subordinate Clause (Verbalstil)", "Nominal Phrase (Nominalstil)", "Case Governed"],
        rows: [
          ["weil die Nachfrage sinkt", "aufgrund / wegen der sinkenden Nachfrage", "Genitive"],
          ["obwohl die Kosten hoch sind", "trotz der hohen Kosten", "Genitive"],
          ["während der Film läuft", "während des laufenden Films", "Genitive"],
          ["bevor wir abreisen", "vor unserer Abreise", "Dative"],
          ["um die Effizienz zu steigern", "zur Steigerung der Effizienz", "Dative + Genitive"],
          ["wenn ein Fehler auftritt", "bei Auftreten eines Fehlers", "Dative + Genitive"]
        ],
        traps: [
          "Never use Partizip I for a passive meaning: 'das bauende Haus' means the house is building something! Say 'das im Bau befindliche / gebaute Haus'.",
          "Remember the Gerundiv ('die zu prüfenden Zahlen') ONLY works with transitive verbs that can form a passive.",
          "Don't forget adjective endings on participles used before nouns: 'ein laufendes Projekt', 'die getroffenen Maßnahmen'."
        ],
        checks: [
          { q: "Choose the correct extended participial phrase for 'the letter written yesterday':", opts: ["der gestern schreibende Brief", "der gestern geschriebene Brief", "der gestern zu schreibende Brief"], ans: "der gestern geschriebene Brief", why: "Passive completed action uses Partizip II ('geschrieben') + weak Nom masc ending '-e'." },
          { q: "What does 'ein nicht zu unterschätzendes Risiko' mean?", opts: ["a risk that was not underestimated", "a risk that must not be underestimated", "a risk that underestimates nothing"], ans: "a risk that must not be underestimated", why: "'zu + Partizip I' (Gerundiv) carries passive modal meaning ('must/can be ...')." }
        ]
      },
      {
        id: "de-konjunktiv1-modals",
        level: "C1",
        category: "Journalism & Nuance",
        title: "15. Konjunktiv I (Indirect Speech) & Subjective Modal Verbs",
        summary: "Report statements neutrally in press and academic German using Konjunktiv I + the replacement cascade, and express certainty vs. hearsay with subjective modals.",
        rules: [
          { tag: "Konj. I Purpose", rule: "Used in news, academic papers, and legal summaries to signal 'this is someone else's claim, not necessarily my own fact'.", ex: "Die Ministerin erklärte, das Projekt liege voll im Zeitplan.", en: "The minister stated that the project is completely on schedule." },
          { tag: "Konj. I Formation", rule: "Take the infinitive stem + -e, -est, -e, -en, -et, -en (er habe, er komme, er wolle, er könne) — NO vowel changes! 'sein' drops -e in 1st/3rd sg: ich/er sei, wir seien.", ex: "Er betonte, er sei bereit und könne sofort beginnen.", en: "He emphasized that he is ready and can start immediately." },
          { tag: "Replacement Cascade", rule: "CRITICAL: Whenever Konjunktiv I looks IDENTICAL to Present Indicative (e.g., sie haben, ich gehe), switch to Konjunktiv II (sie hätten, ich ginge); if that also matches Präteritum, use 'würde + Inf.'!", ex: "Sie sagten, sie hätten keine Zeit (NOT 'sie haben', which looks indicative).", en: "They said they had no time." },
          { tag: "Past Indirect Speech", rule: "Konjunktiv I has ONLY ONE past form: 'habe / sei + Partizip II' (covers Perfekt, Präteritum & Plusquamperfekt alike!).", ex: "Der Zeuge gab an, er habe das Fahrzeug gegen acht Uhr gesehen.", en: "The witness stated that he saw / had seen the vehicle around eight." },
          { tag: "Commands in Indirect", rule: "Convert direct imperatives using 'sollen' (order/advice) or 'mögen' (polite request) in Konjunktiv I.", ex: "Der Arzt sagte ihm, er solle mehr Wasser trinken.", en: "The doctor told him he should drink more water." },
          { tag: "Muss (~95% Certain)", rule: "Subjective 'müssen' expresses near-certain logical deduction ('must be / must have').", ex: "Das Licht brennt noch — sie muss noch im Büro sein.", en: "The light is still on — she must still be in the office." },
          { tag: "Dürfte (~75% Likely)", rule: "Subjective 'dürfte' (always Konj. II!) expresses strong probability ('is probably / should be').", ex: "Der Zug dürfte wegen des Schnees etwa zehn Minuten Verspätung haben.", en: "The train is probably about ten minutes delayed due to snow." },
          { tag: "Kann / Mag (~50%)", rule: "Subjective 'kann / könnte / mag' expresses open possibility ('may / might').", ex: "Er könnte den Termin vergessen haben.", en: "He might have forgotten the appointment." },
          { tag: "Sollen (Hearsay)", rule: "Subjective 'sollen' reports a third-party rumor or claim ('is said to / supposedly').", ex: "Dieses neue Restaurant soll hervorragend sein.", en: "This new restaurant is said to be outstanding." },
          { tag: "Wollen (Self-Claim)", rule: "Subjective 'wollen' reports a skeptical self-claim by the subject ('claims to have...').", ex: "Er will das ganze Buch an einem einzigen Tag gelesen haben.", en: "He claims to have read the entire book in a single day." }
        ],
        headers: ["Subjective Modal", "Speaker's Stance", "Present Example", "Past Example (+ Part. II + haben/sein)"],
        rows: [
          ["müssen", "~95% logical certainty", "Er muss krank sein.", "Er muss krank gewesen sein."],
          ["dürfte (Konj. II)", "~75% probable", "Sie dürfte schon da sein.", "Sie dürfte angekommen sein."],
          ["könnte / mag", "~50% possible", "Das könnte stimmen.", "Er könnte es vergessen haben."],
          ["kann nicht", "~0% impossible", "Das kann nicht wahr sein.", "Sie kann es nicht gewusst haben."],
          ["sollen", "Hearsay ('is said to')", "Die Stadt soll sicher sein.", "Er soll dort gelebt haben."],
          ["wollen", "Skeptical self-claim", "Er will Experte sein.", "Sie will nichts gehört haben."]
        ],
        traps: [
          "Never confuse subjective 'wollen' ('Er will es gesehen haben' = he CLAIMS to have seen it) with objective 'want to'!",
          "In Konjunktiv I, never shift 'er sei' to 'er wäre' — 'er sei' is crystal-clear Konj. I and is preferred in formal German.",
          "Remember subjective past modals put 'haben/sein' at the VERY END: 'Er muss den Bus verpasst haben' (NOT 'hat verpassen müssen')."
        ],
        checks: [
          { q: "Convert to formal press indirect speech: Die Zeugen sagten: 'Wir haben nichts gehört.'", opts: ["..., sie haben nichts gehört.", "..., sie hätten nichts gehört.", "..., sie hatten nichts gehört."], ans: "..., sie hätten nichts gehört.", why: "3rd-plural Konj. I ('sie haben') matches Indicative, so the cascade switches to Konj. II ('sie hätten')." },
          { q: "What does 'Der Verdächtige will zur Tatzeit zu Hause gewesen sein' mean?", opts: ["He wanted to be at home.", "He claims to have been at home.", "He is supposed to be at home."], ans: "He claims to have been at home.", why: "Subjective 'wollen' + past infinitive expresses a skeptical self-claim by the subject." }
        ]
      },
      {
        id: "de-fvg-particles",
        level: "C2",
        category: "Idioms & Pragmatics",
        title: "16. Funktionsverbgefüge, Modal Particles & C2 Pragmatics",
        summary: "Master formal German noun-verb collocations (FVG) for executive/academic writing and decode unstressed modal particles that drive real German conversation.",
        rules: [
          { tag: "What is FVG?", rule: "A Funktionsverbgefüge pairs a fixed abstract noun (carrying the meaning) with a bleached verb (carrying tense/voice): 'eine Entscheidung treffen' (= entscheiden).", ex: "Der Vorstand hat gestern eine weitreichende Entscheidung getroffen.", en: "Yesterday the board made a far-reaching decision." },
          { tag: "Active vs Passive FVG", rule: "Many FVGs come in active/passive pairs: 'zur Verfügung stellen' (provide) vs. 'zur Verfügung stehen' (be available); 'in Betrieb nehmen' vs. 'in Betrieb sein'.", ex: "Wir stellen die Daten zur Verfügung; sie stehen sofort zur Verfügung.", en: "We provide the data; they are immediately available." },
          { tag: "Core Business FVGs", rule: "Master: eine Frage stellen, einen Beitrag leisten, Kritik üben an (+Dat), Maßnahmen ergreifen, Verantwortung übernehmen, in Kauf nehmen, zur Sprache bringen, in Betracht ziehen.", ex: "Wir müssen diesen Risikofaktor unbedingt in Betracht ziehen.", en: "We absolutely must take this risk factor into consideration." },
          { tag: "FVG Negation", rule: "Negate FVG nouns with 'kein' (keine Entscheidung treffen, keine Rolle spielen), and prepositional FVGs with 'nicht' (nicht in Frage kommen).", ex: "Diese Option kommt für uns leider nicht in Frage.", en: "Unfortunately this option is out of the question for us." },
          { tag: "Doch (Particle)", rule: "Unstressed 'doch' appeals to shared knowledge ('as you know'), softens imperatives ('Komm doch rein!'), or voices mild surprise.", ex: "Das weißt du doch! / Setz dich doch erst einmal hin.", en: "You already know that! / Come on, sit down first." },
          { tag: "Mal (Particle)", rule: "'mal' (short for einmal) makes requests and imperatives sound casual, friendly, and low-pressure.", ex: "Kannst du mir mal kurz das Fenster aufmachen?", en: "Could you just quickly open the window for me?" },
          { tag: "Ja (Particle)", rule: "Mid-clause unstressed 'ja' signals pleasant surprise or obvious shared consensus ('why, ...' / 'after all').", ex: "Du sprichst ja schon fließend Deutsch!", en: "Why, you already speak fluent German!" },
          { tag: "Halt / Eben", rule: "'halt' (warmer/southern) and 'eben' (crisper) express pragmatic acceptance ('that's just how it is').", ex: "Sprachenlernen braucht eben tägliche Geduld.", en: "Learning languages simply takes daily patience." },
          { tag: "Wohl / Schon", rule: "'wohl' signals cautious assumption ('probably / I suppose'); 'schon' reassures ('Das wird schon klappen!' = it'll work out fine).", ex: "Er hat wohl den Zug verpasst, aber es wird schon gut gehen.", en: "He probably missed the train, but it will turn out fine." },
          { tag: "Particle Stacking", rule: "German stacks modal particles in fixed middle-field order (right after pronouns, before 'nicht') — NEVER put a modal particle in Position 1!", ex: "Das kannst du doch wohl nicht ernst meinen!", en: "You surely can't be serious about that!" }
        ],
        headers: ["Funktionsverbgefüge", "Simple Verb Equivalent", "Example"],
        rows: [
          ["eine Entscheidung treffen", "entscheiden", "Wir treffen heute eine klare Entscheidung."],
          ["zur Verfügung stehen / stellen", "verfügbar sein / bereitstellen", "Ich stehe Ihnen jederzeit zur Verfügung."],
          ["Kritik üben an (+ Dat)", "kritisieren", "Der Bericht übt scharfe Kritik an dem Entwurf."],
          ["in Betracht ziehen", "erwägen", "Die Jury zieht drei Bewerber in Betracht."],
          ["in Kauf nehmen", "akzeptieren (Nachteil)", "Er nimmt längere Wege für die Ruhe in Kauf."],
          ["Maßnahmen ergreifen", "handeln / vorgehen", "Die Stadt ergreift sofortige Maßnahmen."]
        ],
        traps: [
          "Never swap the verb in an FVG: you 'treffen' (not machen) eine Entscheidung, 'üben' (not machen) Kritik, and 'stellen' (not fragen) eine Frage.",
          "Modal particles are ALWAYS unstressed; stressing 'DOCH' or 'JA' completely changes the meaning (e.g., stressed 'ja' = strict warning: 'Mach das JA nicht!').",
          "Never place a modal particle in Position 1 before the verb — they strictly live inside the Mittelfeld."
        ],
        checks: [
          { q: "Complete the formal collocation: 'Vor der Abstimmung sollten wir alle Risiken in ___ ziehen.'", opts: ["Frage", "Betracht", "Kauf"], ans: "Betracht", why: "'Etwas in Betracht ziehen' means 'to take something into consideration'." },
          { q: "Which particle makes 'Komm ___ bitte kurz vorbei!' sound warm and friendly?", opts: ["halt", "mal", "wohl"], ans: "mal", why: "'Mal' softens requests and imperatives into friendly everyday German." }
        ]
      }
    ]
  };
})();
'''


GRAMMAR_ES_DATA_CODE = r'''/* VerbaVia Batch 14B: Complete Spanish Structural Grammar Curriculum (16 Lessons · DELE A1 – C2) */
(function () {
  const VV = (window.VV = window.VV || {});
  VV.GRAMMAR_PRO_DATA = VV.GRAMMAR_PRO_DATA || {};

  VV.GRAMMAR_PRO_DATA.es = {
    title: "Spanish Structural Grammar Reference (DELE A1 – C2)",
    lessons: [
      {
        id: "es-gender-articles",
        level: "A1",
        category: "Nouns & Determiners",
        title: "1. Gender Rules, Stressed A-, Contractions & Apocopation",
        summary: "Predict Spanish noun gender beyond -o/-a, avoid Greek -ma and stressed a- traps, and master contractions and shortened adjectives.",
        rules: [
          { tag: "Core Pattern", rule: "Nouns ending in -o, -or, -aje, -án, days, rivers, and oceans are mostly masculine (el); -a, -ción, -sión, -dad, -tad, -tud, -umbre, -ez are feminine (la).", ex: "el viaje, el lunes, la ciudad, la decisión, la costumbre", en: "the trip, Monday, the city, the decision, the custom" },
          { tag: "Greek -ma Trap", rule: "Greek-origin words ending in -ma, -pa, -ta are MASCULINE: el problema, el sistema, el tema, el programa, el idioma, el clima, el mapa, el planeta.", ex: "Este idioma tiene un sistema muy lógico y ningún problema grave.", en: "This language has a very logical system and no serious problem." },
          { tag: "Key Exceptions", rule: "High-frequency reversals: la mano, la foto, la moto, la radio (fem.); el día, el sofá, el tranvía (masc.).", ex: "Hoy hace un día precioso; saca una foto con la mano firme.", en: "Today is a lovely day; take a photo with a steady hand." },
          { tag: "Stressed A- Rule", rule: "Feminine singular nouns starting with stressed a-/ha- take 'el/un' to avoid hiatus, yet REMAIN FEMININE for adjectives and plurals!", ex: "el agua fría, el águila blanca, el área metropolitana → las aguas frías", en: "cold water, the white eagle, the metro area → cold waters" },
          { tag: "Gender = Meaning", rule: "Several nouns change meaning by gender: el capital (money) vs. la capital (city); el orden (neatness) vs. la orden (command); el frente (front) vs. la frente (forehead); el coma vs. la coma.", ex: "El banco busca capital nuevo en la capital del país.", en: "The bank seeks new capital in the country's capital." },
          { tag: "2 Contractions", rule: "Spanish has ONLY two mandatory contractions: a + el → al, de + el → del (never contract if 'El' is part of a proper name like El Salvador).", ex: "Voy al mercado y vuelvo del parque a las seis.", en: "I go to the market and return from the park at six." },
          { tag: "Apocopation (-o)", rule: "bueno, malo, alguno, ninguno, primero, tercero drop -o before MASCULINE SINGULAR nouns (buen, mal, algún, ningún, primer, tercer).", ex: "Es un buen momento para dar el primer paso sin ningún miedo.", en: "It is a good moment to take the first step without any fear." },
          { tag: "Gran / Cien / Cualquier", rule: "'grande → gran' before ANY singular noun (m/f); 'ciento → cien' before any noun; 'cualquiera → cualquier' before any singular noun.", ex: "Es una gran oportunidad para cualquier estudiante.", en: "It is a great opportunity for any student." },
          { tag: "Plural Rules", rule: "Vowel → +s (casas); consonant → +es (ciudades); -z → -ces (lápiz→lápices); drop accent when syllable stress stays regular (avión→aviones, joven→jóvenes adds accent!).", ex: "Los aviones salen puntuales y los jóvenes leen en la sala.", en: "The planes depart on time and the young people read in the lounge." },
          { tag: "Article Omission", rule: "Omit un/una before unmodified professions, nationalities, and religions after 'ser' (add un/una ONLY when modified by an adjective!).", ex: "Mi hermana es arquitecta — es una arquitecta muy creativa.", en: "My sister is an architect — she is a very creative architect." }
        ],
        headers: ["Trap Word", "Article & Gender", "Agreement Example"],
        rows: [
          ["problema / sistema / idioma", "el (Masculine — Greek -ma)", "un problema complejo"],
          ["agua / área / aula / hambre", "el sg. / las pl. (Feminine!)", "el agua fría / las aulas llenas"],
          ["mano / foto / moto / radio", "la (Feminine despite -o)", "la mano derecha / la foto antigua"],
          ["día / mapa / planeta / sofá", "el (Masculine despite -a)", "todo el día / el mapa europeo"],
          ["bueno / primero / grande", "buen / primer (m sg) · gran (m/f sg)", "un buen libro / una gran ciudad"]
        ],
        traps: [
          "Never say 'el agua frío' — 'agua' is feminine even though it uses 'el', so always write 'el agua fría' and 'mucha agua'.",
          "Never say 'la problema' or 'una idioma' — Greek -ma nouns are masculine ('el problema', 'un idioma').",
          "Remember accent marks on 'algún' and 'ningún' when they shorten before a masculine singular noun."
        ],
        checks: [
          { q: "Complete: 'En verano siempre llevo ___ botella con ___ agua ___.'", opts: ["una / el / frío", "una / el / fría", "una / la / fría"], ans: "una / el / fría", why: "Stressed 'a-' takes 'el' in singular, but the noun remains feminine ('fría')." },
          { q: "Complete: 'Mi primo es ___ médico y vive en ___ gran piso.'", opts: ["un / un", "(no article) / un", "un / una"], ans: "(no article) / un", why: "Omit 'un' before an unmodified profession after 'ser'; 'grande' shortens to 'gran' before singular nouns." }
        ]
      },
      {
        id: "es-ser-estar-hay",
        level: "A1",
        category: "Core Verbs",
        title: "2. Ser vs. Estar vs. Hay & Meaning-Shifting Adjectives",
        summary: "Separate identity and events (ser) from states and locations (estar) and unspecified existence (hay), plus master high-yield adjective shifts.",
        rules: [
          { tag: "SER (Identity)", rule: "Use SER for permanent/defining traits, nationality, profession, material (de madera), possession (es de Ana), dates, and clock time.", ex: "Son las tres; mi colega es ingeniera y es de Valencia.", en: "It is three o'clock; my colleague is an engineer and is from Valencia." },
          { tag: "SER (Events!)", rule: "CRITICAL TRAP: Use SER (not estar!) for the LOCATION and time of scheduled EVENTS (concerts, meetings, weddings, classes).", ex: "La reunión es en la sala cuatro y el concierto es en el parque.", en: "The meeting is in room four and the concert is in the park." },
          { tag: "ESTAR (Location)", rule: "Use ESTAR for the physical location of ALL people, buildings, cities, and objects — even permanent ones like mountains or capitals!", ex: "Madrid está en el centro de España y el museo está cerca del metro.", en: "Madrid is in the center of Spain and the museum is near the metro." },
          { tag: "ESTAR (States)", rule: "Use ESTAR for emotions, health, temporary conditions, marital status, results of actions (está roto/cerrado), and the progressive (estoy leyendo).", ex: "Hoy estoy muy contento, aunque la oficina está cerrada.", en: "Today I am very happy, although the office is closed." },
          { tag: "Estar Muerto", rule: "Even though death is permanent, Spanish treats 'muerto' (and 'vivo') as a state resulting from change → ALWAYS 'estar muerto / vivo'!", ex: "El personaje está vivo al final de la novela.", en: "The character is alive at the end of the novel." },
          { tag: "Adjective Shifts", rule: "Key meaning shifts: ser listo (clever) vs. estar listo (ready); ser aburrido (boring) vs. estar aburrido (bored); ser rico (wealthy) vs. estar rico (delicious).", ex: "El libro es aburrido, así que estoy aburrido; pero la sopa está muy rica.", en: "The book is boring so I'm bored; yet the soup is delicious." },
          { tag: "More Shifts", rule: "ser seguro (safe/certain) vs. estar seguro (to be sure); ser verde (green) vs. estar verde (unripe/inexperienced); ser malo (wicked/bad) vs. estar malo (sick/spoiled).", ex: "Este barrio es seguro y estoy seguro de que te gustará.", en: "This neighborhood is safe and I'm sure you'll like it." },
          { tag: "HAY (Existence)", rule: "'Hay' (invariable for singular & plural!) introduces UNSPECIFIED existence with un/una, numbers, mucho, pocos, or bare plural nouns.", ex: "Hay un café excelente y hay muchas librerías en esta calle.", en: "There is an excellent café and there are many bookstores on this street." },
          { tag: "ESTÁ (Specific)", rule: "NEVER follow 'hay' with el/la/los/las or possessives (mi/tu) — switch to está / están!", ex: "¿Dónde está la estación? — Está enfrente del hotel.", en: "Where is the station? — It is across from the hotel." },
          { tag: "Impersonal Ser", rule: "General judgments always take 'Es + adj.' (Es importante, Es fácil, Es necesario).", ex: "Es fundamental practicar todos los días en voz alta.", en: "It is essential to practice out loud every day." }
        ],
        headers: ["Adjective", "With SER (Trait / Essence)", "With ESTAR (State / Impression)"],
        rows: [
          ["listo / lista", "clever, smart", "ready, finished"],
          ["aburrido / a", "boring", "bored"],
          ["rico / a", "wealthy, rich", "tasty, delicious"],
          ["seguro / a", "safe, reliable", "sure, certain (estar seguro de)"],
          ["malo / a", "bad, wicked, poor quality", "ill, sick, spoiled (food)"],
          ["atento / a", "polite, thoughtful", "paying attention, alert"]
        ],
        traps: [
          "Never say 'La fiesta está en mi casa' — events take SER: 'La fiesta es en mi casa' (the house itself 'está en la calle Mayor').",
          "Never say 'Hay mi teléfono en la mesa' — definite/possessive nouns require 'está': 'Mi teléfono está en la mesa'.",
          "Never say 'Barcelona es en España' — even permanent geographical locations take ESTAR: 'Barcelona está en España'."
        ],
        checks: [
          { q: "Complete: 'La conferencia ___ en el auditorio, que ___ junto a la biblioteca.'", opts: ["está / es", "es / está", "está / está"], ans: "es / está", why: "An event's venue uses SER ('es'); a physical building's location uses ESTAR ('está')." },
          { q: "Translate: 'The pasta is delicious and I am ready to order.'", opts: ["La pasta es rica y soy listo.", "La pasta está rica y estoy listo.", "La pasta está rica y soy listo."], ans: "La pasta está rica y estoy listo.", why: "Food taste uses 'estar rico' and being ready uses 'estar listo'." }
        ]
      },
      {
        id: "es-present-gustar",
        level: "A1",
        category: "Verbs & Objects",
        title: "3. Present Tense, Stem-Changers, Gustar-Verbs & Personal A",
        summary: "Conjugate regular, boot stem-changing, and -go verbs, build backward gustar-constructions smoothly, and apply the personal 'a' accurately.",
        rules: [
          { tag: "3 Conjugations", rule: "-ar (-o, -as, -a, -amos, -áis, -an); -er (-o, -es, -e, -emos, -éis, -en); -ir (-o, -es, -e, -imos, -ís, -en).", ex: "Hablo español, como fruta y vivo cerca del centro.", en: "I speak Spanish, eat fruit, and live near downtown." },
          { tag: "Boot Stem-Changers", rule: "Stressed stems shift in yo/tú/él/ellos (NOT nosotros/vosotros): e→ie (pensar→pienso), o→ue (poder→puedo), e→i (pedir→pido), u→ue (jugar→juego).", ex: "Yo puedo ir hoy, pero nosotros podemos quedar mañana.", en: "I can go today, but we can meet tomorrow." },
          { tag: "Yo -go Verbs", rule: "Key verbs add -g- ONLY in the yo form: tener (tengo), venir (vengo), poner (pongo), salir (salgo), hacer (hago), decir (digo), traer (traigo), oír (oigo).", ex: "Salgo de casa a las ocho y pongo la radio en el coche.", en: "I leave home at eight and turn on the radio in the car." },
          { tag: "Tener Idioms", rule: "Spanish uses 'tener' (not estar/ser) for age, hunger, thirst, cold, heat, sleepiness, fear, hurry, luck, and being right.", ex: "Tengo veintidós años, tengo hambre y tienes toda la razón.", en: "I am 22 years old, I am hungry, and you are completely right." },
          { tag: "Gustar Logic", rule: "With gustar, encantar, interesar, importar, doler, faltar, parecer, the THING liked is the grammatical SUBJECT — match singular (gusta) vs. plural (gustan)!", ex: "Me gusta el café, pero me gustan mucho más los libros de historia.", en: "I like coffee, yet I like history books much more." },
          { tag: "Gustar + Infinitives", rule: "One or MORE infinitives after gustar ALWAYS keep the singular 3rd-person verb (gusta, NEVER gustan)!", ex: "Nos gusta viajar, leer y cocinar los fines de semana.", en: "We like traveling, reading, and cooking on weekends." },
          { tag: "A mí me / A ella le", rule: "Optional emphasis/clarifier 'a + person' NEVER replaces the mandatory indirect pronoun (me, te, le, nos, os, les).", ex: "A Ana le encanta la música clásica, y a nosotros nos interesa el cine.", en: "Ana loves classical music, and cinema interests us." },
          { tag: "Personal A", rule: "ALWAYS insert 'a' directly before a specific human (or beloved pet) direct object.", ex: "Llamo a mi madre cada domingo y conozco a todos mis vecinos.", en: "I call my mother every Sunday and know all my neighbors." },
          { tag: "No Personal A", rule: "OMIT personal 'a' after 'tener' (Tengo dos hermanos) and before unspecified/hypothetical people (Busco un traductor = any translator).", ex: "Tengo un primo en Bilbao; busco un médico bilingüe.", en: "I have a cousin in Bilbao; I'm looking for a bilingual doctor." },
          { tag: "Saber vs Conocer", rule: "Saber (sé) = facts, clauses, and learned skills (+ infinitive); Conocer (conozco) = people (+ personal a), places, and familiarity with things.", ex: "Sé hablar francés y conozco bien a tu profesor.", en: "I know how to speak French and I know your teacher well." }
        ],
        headers: ["Gustar-Type Verb", "Singular / Infinitive", "Plural Subject", "Meaning"],
        rows: [
          ["gustar / encantar", "Me gusta viajar.", "Me encantan las montañas.", "to like / to love"],
          ["doler (o→ue)", "Me duele la cabeza.", "Me duelen los pies.", "to hurt / ache"],
          ["importar / interesar", "No me importa esperar.", "Me interesan los datos.", "to matter / to interest"],
          ["faltar / hacer falta", "Nos falta tiempo.", "Me hacen falta dos libros.", "to lack / to need"],
          ["quedar", "Solo queda un billete.", "Nos quedan tres días.", "to remain / be left"],
          ["parecer", "Me parece una buena idea.", "Me parecen precios justos.", "to seem / think"]
        ],
        traps: [
          "Never say 'Yo gusto el café' or 'Me gustan leer y escribir' — say 'Me gusta el café' and 'Me gusta leer y escribir'.",
          "Never drop the indirect pronoun when using 'A mí': say 'A mí me interesa', NEVER 'A mí interesa'.",
          "Never add personal 'a' after 'tener': say 'Tengo dos hermanas', NOT 'Tengo a dos hermanas'."
        ],
        checks: [
          { q: "Complete: 'A mis amigos ___ nadar y correr por la mañana.'", opts: ["les gustan", "les gusta", "se gusta"], ans: "les gusta", why: "Even multiple infinitives take the singular 3rd-person form ('gusta')." },
          { q: "Choose the correct sentence:", opts: ["Visito mi abuela cada sábado.", "Visito a mi abuela cada sábado.", "Tengo a dos hermanos mayores."], ans: "Visito a mi abuela cada sábado.", why: "A specific person as direct object requires personal 'a' (except after 'tener')." }
        ]
      },
      {
        id: "es-pronouns-negation",
        level: "A2",
        category: "Pronouns & Negation",
        title: "4. Object Pronouns (RID, Le→Se, Attachment) & Double Negation",
        summary: "Combine reflexive, indirect, and direct object pronouns cleanly, attach them in the right positions, and build natural Spanish negatives.",
        rules: [
          { tag: "Direct Objects", rule: "me, te, lo/la, nos, os, los/las replace direct objects (what/whom directly receives the verb).", ex: "¿Compraste el pan? — Sí, lo compré en la esquina.", en: "Did you buy the bread? — Yes, I bought it on the corner." },
          { tag: "Indirect Objects", rule: "me, te, le, nos, os, les replace 'to/for whom' — frequently doubled even when the person is named!", ex: "Le envié el informe a la directora esta mañana.", en: "I sent the report to the director this morning." },
          { tag: "RID Order", rule: "When stacking two pronouns, ALWAYS follow Reflexive → Indirect → Direct (RID).", ex: "Me lo explicó dos veces; te las devuelvo mañana.", en: "He explained it to me twice; I'll return them to you tomorrow." },
          { tag: "Le / Les → Se", rule: "GOLDEN RULE: Whenever 'le' or 'les' meets 'lo/la/los/las', change le/les to 'se' (clarify with 'a él/ella/ellos' if ambiguous).", ex: "Se lo di a ellos ayer (NEVER 'le lo' or 'les lo'!).", en: "I gave it to them yesterday." },
          { tag: "Pre-Verb Placement", rule: "Place pronouns directly BEFORE any conjugated verb (including negative commands!).", ex: "No me lo digas todavía; ya te lo contaré luego.", en: "Don't tell me yet; I'll tell you later." },
          { tag: "Attachment & Accents", rule: "Attach pronouns to the END of affirmative commands (MANDATORY), infinitives, and gerunds (optional) — add a written accent if stress falls 3+ syllables from the end!", ex: "¡Dímelo ahora! / Estoy leyéndolo (= Lo estoy leyendo).", en: "Tell me it now! / I am reading it." },
          { tag: "Conmigo / Contigo", rule: "After prepositions use mí, ti, él, ella, sí — and ALWAYS fuse con + mí → conmigo, con + ti → contigo, con + sí → consigo!", ex: "¿Quieres venir conmigo al concierto? Para ti tengo una sorpresa.", en: "Do you want to come with me to the concert? For you I have a surprise." },
          { tag: "Double Negation", rule: "When a negative word (nada, nadie, nunca, jamás, tampoco, ningún) follows the verb, you MUST put 'no' before the verb!", ex: "No veo a nadie y no tengo nada pendiente hoy.", en: "I don't see anyone and I have nothing pending today." },
          { tag: "Pre-Verb Negative", rule: "When the negative word sits BEFORE the verb, OMIT 'no'!", ex: "Nadie llamó ayer y nunca llego tarde a clase.", en: "Nobody called yesterday and I never arrive late to class." },
          { tag: "Tampoco vs También", rule: "Translate 'me neither / not either' with 'tampoco' (never 'no también'!).", ex: "No me gusta el ruido. — A mí tampoco.", en: "I don't like noise. — Me neither." }
        ],
        headers: ["Person", "Direct (COD)", "Indirect (COI)", "Reflexive", "After Prep."],
        rows: [
          ["yo", "me", "me", "me", "mí (conmigo)"],
          ["tú", "te", "te", "te", "ti (contigo)"],
          ["él / ella / usted", "lo / la", "le (→ se)", "se", "él / ella / usted"],
          ["nosotros / as", "nos", "nos", "nos", "nosotros / as"],
          ["vosotros / as", "os", "os", "os", "vosotros / as"],
          ["ellos / ellas / ustedes", "los / las", "les (→ se)", "se", "ellos / ellas / ustedes"]
        ],
        traps: [
          "Never write 'le lo', 'les la', 'le los', or 'les las' — ALWAYS transform the indirect pronoun to 'se' ('se lo', 'se las').",
          "Never attach a pronoun to a NEGATIVE command ('No dímelo' is WRONG → 'No me lo digas').",
          "Never say 'con mí' or 'con ti' — always use 'conmigo' and 'contigo'."
        ],
        checks: [
          { q: "Replace both objects in 'Entregué las llaves a mis padres':", opts: ["Les las entregué.", "Se las entregué.", "Las les entregué."], ans: "Se las entregué.", why: "'Les' before 'las' always changes to 'se' → 'Se las entregué'." },
          { q: "Choose the correct negative sentence:", opts: ["No nunca como tarde.", "No veo nada en la pantalla.", "Veo nada en la pantalla."], ans: "No veo nada en la pantalla.", why: "A post-verbal negative ('nada') requires 'no' before the verb." }
        ]
      },
      {
        id: "es-past-contrast",
        level: "A2",
        category: "Past Tenses",
        title: "5. Pretérito Indefinido vs. Imperfecto",
        summary: "Narrate past stories cleanly by contrasting completed plot actions (Indefinido) with background descriptions and habits (Imperfecto), plus irregular preterite stems.",
        rules: [
          { tag: "Indefinido Regular", rule: "-ar: -é, -aste, -ó, -amos, -asteis, -aron; -er/-ir: -í, -iste, -ió, -imos, -isteis, -ieron (note accent on yo & él!).", ex: "Ayer hablé con Sara, comimos juntos y salí a las tres.", en: "Yesterday I spoke with Sara, we ate together, and I left at three." },
          { tag: "Imperfecto (Only 3 Irreg!)", rule: "-ar: -aba/-abas/-aba/-ábamos/-abais/-aban; -er/-ir: -ía/-ías/-ía/-íamos/-íais/-ían. ONLY 3 irregulars in all of Spanish: ser (era), ir (iba), ver (veía)!", ex: "De niño vivía cerca del mar e iba a la playa cada tarde.", en: "As a child I lived near the sea and used to go to the beach every afternoon." },
          { tag: "Plot vs Backdrop", rule: "Indefinido drives sequential, completed, bounded events; Imperfecto paints scenery, clock time, age, weather, emotions, and ongoing habits.", ex: "Eran las nueve, llovía fuerte y yo leía cuando sonó el timbre.", en: "It was nine, it was raining hard, and I was reading when the bell rang." },
          { tag: "No-Accent U/I/J Stems", rule: "Irregular preterites (tuv-, estuv-, pud-, pus-, sup-, hic-, vin-, quis-, dij-, traj-, conduj-) take -e, -iste, -o, -imos, -isteis, -ieron (-eron after j) with ZERO accents!", ex: "Tuve una reunión, hice el resumen y le dije la verdad.", en: "I had a meeting, made the summary, and told him the truth." },
          { tag: "Ser = Ir in Preterite", rule: "Ser and Ir share the exact same preterite: fui, fuiste, fue, fuimos, fuisteis, fueron — context tells them apart.", ex: "El viaje a Granada fue increíble; fuimos en tren de alta velocidad.", en: "The trip to Granada was incredible; we went by high-speed train." },
          { tag: "-CAR / -GAR / -ZAR", rule: "Spelling shift in YO preterite only: buscar→busqué, llegar→llegué, empezar→empecé.", ex: "Llegué temprano, busqué una mesa y empecé a estudiar.", en: "I arrived early, looked for a table, and began to study." },
          { tag: "Sandal Verbs (-ir)", rule: "-ir stem-changers shift e→i or o→u ONLY in 3rd person (él/ellos) preterite: pidió/pidieron, durmió/durmieron, sintió/sintieron.", ex: "Él pidió un té y ellos durmieron ocho horas seguidas.", en: "He ordered a tea and they slept eight hours straight." },
          { tag: "Meaning Shifts", rule: "Key verbs shift meaning by aspect: supe (found out) vs. sabía (knew); conocí (met) vs. conocía (knew); pude (managed to) vs. podía (was able); no quise (refused) vs. no quería (didn't want).", ex: "Ayer conocí a tu jefe y supe que habla alemán.", en: "Yesterday I met your boss and found out he speaks German." },
          { tag: "Bounded Spans", rule: "Even long time spans take Indefinido when viewed as a completed block (Viví en Doha veinte años).", ex: "Estudié piano durante cuatro años y luego cambié a la guitarra.", en: "I studied piano for four years and then switched to guitar." },
          { tag: "Iba a + Inf.", rule: "Imperfecto of ir + a + inf. expresses 'was going to do (unfulfilled past intention)'.", ex: "Iba a llamarte anoche, pero me quedé sin batería.", en: "I was going to call you last night, but my battery died." }
        ],
        headers: ["Aspect", "Pretérito Indefinido", "Pretérito Imperfecto"],
        rows: [
          ["Core role", "Completed actions, changes, plot sequence", "Background, age, time, weather, habits"],
          ["Time triggers", "ayer, anoche, el lunes, en 2024, de repente", "siempre, a menudo, antes, mientras, todos los días"],
          ["saber / conocer", "supe (found out) / conocí (met)", "sabía (knew) / conocía (was familiar with)"],
          ["poder / querer", "pude (managed) / no quise (refused)", "podía (was able) / no quería (didn't want)"],
          ["3rd-person -ir shift", "pidió/pidieron · durmió/durmieron", "pedía/pedían · dormía/dormían"]
        ],
        traps: [
          "Never put written accents on irregular preterite yo/él forms: write 'tuve / tuvo / hice / hizo / dije / dijo / fue' (NOT 'tuvé' or 'fué').",
          "After j-stems (decir, traer, conducir), drop the 'i' in 3rd plural: 'dijeron, trajeron, condujeron' (NEVER 'dijieron').",
          "Clock time and age in the past almost always take Imperfecto: 'Eran las diez y yo tenía veinte años'."
        ],
        checks: [
          { q: "Complete: 'Mientras nosotros ___ la cena, ___ la luz en todo el edificio.'", opts: ["preparamos / se iba", "preparábamos / se fue", "preparábamos / se iba"], ans: "preparábamos / se fue", why: "Ongoing background action (Imperfecto: preparábamos) interrupted by a sudden event (Indefinido: se fue)." },
          { q: "What does 'No quiso firmar el contrato' mean?", opts: ["He didn't want to (in general).", "He refused to sign the contract.", "He couldn't sign the contract."], ans: "He refused to sign the contract.", why: "Negative 'querer' in the Indefinido means 'refused to'." }
        ]
      },
      {
        id: "es-por-para",
        level: "A2",
        category: "Prepositions & Time",
        title: "6. Por vs. Para & Spanish Time Formulas",
        summary: "End por vs. para hesitation permanently with clear semantic rules and master hacer, desde hace, and llevar + gerundio time structures.",
        rules: [
          { tag: "PARA (Purpose)", rule: "PARA + infinitive = 'in order to' (goal/purpose).", ex: "Estudio español cada día para aprobar el DELE B2.", en: "I study Spanish every day in order to pass DELE B2." },
          { tag: "PARA (Recipient/Dest.)", rule: "Use PARA for the recipient of a gift/action, a final destination, or an employer ('work for').", ex: "Este paquete es para Marta; el tren sale para Sevilla.", en: "This package is for Marta; the train leaves for Seville." },
          { tag: "PARA (Deadline/Opin.)", rule: "Use PARA for strict deadlines ('by Friday'), personal opinions ('Para mí...'), and surprising comparisons ('Para ser niño...').", ex: "Necesito el borrador para el jueves; para mí, es la mejor opción.", en: "I need the draft by Thursday; in my opinion, it is the best option." },
          { tag: "POR (Cause/Reason)", rule: "Use POR for cause, motive, or reason ('because of / on account of / thanks for').", ex: "Gracias por tu ayuda; el vuelo se retrasó por la tormenta.", en: "Thanks for your help; the flight was delayed because of the storm." },
          { tag: "POR (Exchange/Means)", rule: "Use POR for prices/exchanges, communication/transport channels, and doing something on someone's behalf.", ex: "Pagué veinte euros por el libro y te lo mando por correo.", en: "I paid twenty euros for the book and am sending it by mail." },
          { tag: "POR (Through/Duration)", rule: "Use POR for movement through/along/around a place, approximate time/duration, and parts of the day (por la mañana).", ex: "Caminamos por el parque por dos horas por la tarde.", en: "We walked through the park for two hours in the afternoon." },
          { tag: "POR (Passive Agent)", rule: "In passive sentences, 'by + agent' is ALWAYS 'por' (never para!).", ex: "El puente fue diseñado por una arquitecta española.", en: "The bridge was designed by a Spanish architect." },
          { tag: "Hace + Time + Que", rule: "Ongoing duration: 'Hace + time + que + Present' (= Present + 'desde hace' + time). With Preterite = 'ago'!", ex: "Hace dos años que vivo aquí. / Llegué hace dos horas.", en: "I have lived here for two years. / I arrived two hours ago." },
          { tag: "Llevar + Gerundio", rule: "Native favorite for ongoing duration: 'Llevar + time + gerundio' (negation: 'llevar + time + sin + inf.').", ex: "Llevo seis meses estudiando alemán y llevo dos semanas sin faltar.", en: "I have been studying German for six months and haven't missed a day in two weeks." },
          { tag: "Por Idioms", rule: "Core fixed phrases: por fin, por supuesto, por favor, por ejemplo, por lo menos, por lo tanto, por si acaso, por suerte.", ex: "Por fin terminamos el informe; por suerte llegó a tiempo.", en: "At last we finished the report; luckily it arrived on time." }
        ],
        headers: ["Dimension", "Use POR", "Use PARA"],
        rows: [
          ["Cause vs Goal", "Reason / Motive (por la lluvia)", "Purpose (+ inf.: para aprender)"],
          ["Space", "Through / along / around (por el centro)", "Final destination (salir para Madrid)"],
          ["Time", "Duration / parts of day (por la noche)", "Deadline (para mañana a las cinco)"],
          ["People", "On behalf of / passive agent (por Ana)", "Recipient / employer (un regalo para Ana)"],
          ["Transaction", "Price / exchange (por diez euros)", "Comparison / opinion (para mí)"]
        ],
        traps: [
          "Never say 'Gracias para tu ayuda' — gratitude always refers to a cause/exchange, so ALWAYS 'Gracias por...'.",
          "Never mix 'desde hace' inside 'llevar': say 'Llevo tres años aquí', NOT 'Llevo desde hace tres años aquí'.",
          "Distinguish 'trabajo para una empresa' (employer) from 'trabajo por mi compañero' (covering his shift on his behalf)."
        ],
        checks: [
          { q: "Complete: 'El informe debe estar listo ___ el lunes, y gracias ___ revisarlo.'", opts: ["por / para", "para / por", "para / para"], ans: "para / por", why: "Deadlines take 'para'; gratitude/reason always takes 'por'." },
          { q: "Choose the natural Spanish way to say 'I have been living in Madrid for three years':", opts: ["Vivo en Madrid para tres años.", "Llevo tres años viviendo en Madrid.", "Estoy viviendo en Madrid por tres años."], ans: "Llevo tres años viviendo en Madrid.", why: "'Llevar + time + gerundio' (or 'Vivo... desde hace tres años') expresses ongoing duration." }
        ]
      },
      {
        id: "es-future-cond-imp",
        level: "B1",
        category: "Verbs & Moods",
        title: "7. Future, Conditional (Including Conjecture) & Imperatives",
        summary: "Master the 12 shared irregular Future/Conditional stems, use both tenses for native probability, and build all affirmative and negative commands.",
        rules: [
          { tag: "Future Regular", rule: "Attach -é, -ás, -á, -emos, -éis, -án directly to the ENTIRE infinitive (same endings for -ar, -er, -ir!).", ex: "Mañana hablaré con el cliente y terminaremos el plan.", en: "Tomorrow I will speak with the client and we will finish the plan." },
          { tag: "Conditional Regular", rule: "Attach -ía, -ías, -ía, -íamos, -íais, -ían to the ENTIRE infinitive.", ex: "Me gustaría vivir un año en Barcelona y aprender catalán.", en: "I would like to live a year in Barcelona and learn Catalan." },
          { tag: "12 Shared Irregulars", rule: "Future & Conditional share the EXACT SAME 12 irregular stems: cabr-, habr-, podr-, querr-, sabr-, pondr-, saldr-, tendr-, valdr-, vendr-, dir-, har-.", ex: "Tendremos tiempo, saldremos temprano y te diré todo.", en: "We will have time, leave early, and I'll tell you everything." },
          { tag: "Future Conjecture", rule: "Spanish uses Future Simple to wonder/guess about the PRESENT ('I wonder where... / must be...').", ex: "¿Dónde estará Luis ahora? Estará todavía en la oficina.", en: "Where could Luis be right now? He must still be at the office." },
          { tag: "Conditional Conjecture", rule: "Spanish uses Conditional to estimate or guess about the PAST ('it was probably / must have been').", ex: "Serían las diez de la noche cuando terminó el partido.", en: "It must have been around ten at night when the match ended." },
          { tag: "Tú Affirmative", rule: "Use the 3rd-person singular present (habla, come, escribe) — plus 8 iconic irregulars: ven, di, sal, haz, ten, ve, pon, sé!", ex: "Ven aquí, haz la maleta y pon el pasaporte encima.", en: "Come here, pack the suitcase, and put the passport on top." },
          { tag: "ALL Negative Commands", rule: "EVERY negative command (tú, usted, nosotros, vosotros, ustedes) uses the PRESENT SUBJUNCTIVE — pronouns stay BEFORE the verb!", ex: "No vengas tarde, no digas nada y no te preocupes.", en: "Don't come late, don't say anything, and don't worry." },
          { tag: "Usted / Ustedes Imp.", rule: "Both affirmative and negative Usted/Ustedes commands use the Present Subjunctive (Hable, Coma, Vaya, Diga).", ex: "Firme aquí, por favor, y no olvide su copia.", en: "Sign here, please, and don't forget your copy." },
          { tag: "Nosotros ('Let's')", rule: "Use 1st-plural Present Subjunctive (Hablemos, Empecemos) — EXCEPT affirmative 'ir': '¡Vamos!' (drop -s before -nos: '¡Sentémonos!').", ex: "Empecemos puntuales y sentémonos cerca de la ventana.", en: "Let's start on time and let's sit near the window." },
          { tag: "Vosotros Aff.", rule: "Replace the final -r of ANY infinitive with -d (hablad, comed, id) — zero irregulars! Drop -d before -os: '¡Sentaos!' (except '¡Idos!').", ex: "Escuchad con atención y abrid el libro en la página diez.", en: "Listen carefully and open the book to page ten." }
        ],
        headers: ["Infinitive", "Future / Cond. Stem", "Tú Aff. Imp.", "Tú Neg. Imp.", "Usted Imp."],
        rows: [
          ["hablar / comer", "hablar- / comer-", "habla / come", "no hables / no comas", "hable / coma"],
          ["hacer / decir", "har- / dir-", "haz / di", "no hagas / no digas", "haga / diga"],
          ["tener / venir", "tendr- / vendr-", "ten / ven", "no tengas / no vengas", "tenga / venga"],
          ["poner / salir", "pondr- / saldr-", "pon / sal", "no pongas / no salgas", "ponga / salga"],
          ["ir / ser", "ir- / ser-", "ve / sé", "no vayas / no seas", "vaya / sea"],
          ["poder / saber", "podr- / sabr-", "— / sabe", "— / no sepas", "— / sepa"]
        ],
        traps: [
          "Never use the affirmative tú form for a negative command ('No haz eso' or 'No ven' is ALWAYS wrong → 'No hagas eso', 'No vengas').",
          "Remember affirmative 'ir' for nosotros is '¡Vamos!', while negative is '¡No vayamos!'.",
          "When attaching pronouns to affirmative commands, add an accent mark: 'dime' (2 syl., no accent) → 'dímelo' (3 syl., accent on í)."
        ],
        checks: [
          { q: "Choose the correct negative tú command for 'Don't leave yet!':", opts: ["No sal todavía.", "No sales todavía.", "No salgas todavía."], ans: "No salgas todavía.", why: "All negative commands use the Present Subjunctive ('salgas')." },
          { q: "What does '¿Qué hora será?' naturally mean?", opts: ["What time will it be tomorrow?", "I wonder what time it is right now.", "What time was it yesterday?"], ans: "I wonder what time it is right now.", why: "Future Simple frequently expresses present conjecture or wondering in Spanish." }
        ]
      },
      {
        id: "es-subjunctive-basics",
        level: "B1",
        category: "Subjunctive Mood",
        title: "8. Present Subjunctive: Formation (DISHES) & Noun Clauses",
        summary: "Form the Present Subjunctive reliably from the yo-present stem, memorize the 6 DISHES irregulars, and master every WEIRDO noun-clause trigger.",
        rules: [
          { tag: "3-Step Formation", rule: "Take YO present indicative → drop -o → add OPPOSITE endings: -ar gets -e/-es/-e/-emos/-éis/-en; -er/-ir gets -a/-as/-a/-amos/-áis/-an!", ex: "tengo → tenga; hablo → hable; conozco → conozca; pido → pida.", en: "All yo-irregulars carry straight into all 6 subjunctive forms!" },
          { tag: "6 DISHES Irregulars", rule: "Only 6 verbs don't follow the yo-stem rule: Dar (dé), Ir (vaya), Ser (sea), Haber (haya), Estar (esté), Saber (sepa).", ex: "Espero que haya tiempo, que estés bien y que todo sea un éxito.", en: "I hope there is time, that you are well, and that everything is a success." },
          { tag: "Spell & Stem Shifts", rule: "-car/-gar/-zar shift in ALL 6 forms (busque, llegue, empiece); -ir stem-changers also shift in nosotros/vosotros (durmamos, sintamos, pidamos).", ex: "Es importante que lleguemos temprano y que durmamos bien.", en: "It is important that we arrive early and sleep well." },
          { tag: "2-Subject Requirement", rule: "Subjunctive noun clauses need TWO DIFFERENT subjects + 'que'. Same subject? Drop 'que' and use an INFINITIVE!", ex: "Quiero venir (same) vs. Quiero que vengas (different subjects).", en: "I want to come vs. I want you to come." },
          { tag: "Wishes & Advice", rule: "querer, esperar, preferir, desear, pedir, recomendar, aconsejar, sugerir, prohibir, exigir + que → ALWAYS Subjunctive.", ex: "Te recomiendo que escuches la radio española diez minutos al día.", en: "I recommend that you listen to Spanish radio ten minutes a day." },
          { tag: "Emotion & Reaction", rule: "alegrarse de, temer, sentir, lamentar, sorprender, encantar, molestar, dar miedo + que → Subjunctive (even for real facts!).", ex: "Me alegro mucho de que hayas conseguido esa beca.", en: "I am very glad that you got that scholarship." },
          { tag: "Impersonal Judgment", rule: "Es importante / necesario / posible / probable / mejor / una lástima / raro + que → Subjunctive (vs. Es verdad/cierto/evidente/obvio que → Indicative!).", ex: "Es evidente que trabaja duro, pero es posible que necesite ayuda.", en: "It is obvious he works hard, yet it is possible he needs help." },
          { tag: "Doubt vs Belief", rule: "dudar que, negar que, no creer que, no pensar que → Subjunctive; creer que, pensar que, estar seguro de que, no dudar que → Indicative!", ex: "Creo que tiene razón, pero no creo que venga hoy.", en: "I think he is right, but I don't think he's coming today." },
          { tag: "Ojalá (que)", rule: "'Ojalá (que)' ('hopefully / I wish') ALWAYS triggers the Subjunctive (Present for possible future, Imperfect for unlikely/contrary wishes).", ex: "¡Ojalá haga buen tiempo el sábado para la excursión!", en: "Hopefully the weather is nice on Saturday for the trip!" },
          { tag: "Quizás / Tal vez", rule: "Before the verb, 'quizás / tal vez / acaso' can take Subjunctive (more doubt) or Indicative; 'a lo mejor' ALWAYS takes Indicative!", ex: "Quizás lleguen tarde, pero a lo mejor llegan puntuales.", en: "Perhaps they'll arrive late, yet maybe they'll arrive on time." }
        ],
        headers: ["Trigger Category", "Triggers Subjunctive", "Keeps Indicative"],
        rows: [
          ["Will & Influence", "querer que, pedir que, recomendar que", "Same subject → Infinitive (Quiero ir)"],
          ["Emotion", "alegrarse de que, sentir que, temer que", "— (Emotion + que always takes Subj.)"],
          ["Certainty vs Doubt", "dudar que, no creer que, no pensar que", "creer que, pensar que, no dudar que"],
          ["Impersonal", "es posible / probable / necesario / mejor que", "es verdad / cierto / obvio / evidente que"],
          ["Probability Adverbs", "quizás, tal vez, puede que (always Subj.)", "a lo mejor, seguramente (always Ind.)"]
        ],
        traps: [
          "Unlike French ('espérer que' = Ind.), Spanish 'esperar que' ALWAYS takes the Subjunctive: 'Espero que tengas buen viaje'.",
          "'No dudar que' expresses certainty, so it takes Indicative: 'No dudo que es verdad'.",
          "'A lo mejor' NEVER takes Subjunctive ('A lo mejor venga' is WRONG → 'A lo mejor viene')."
        ],
        checks: [
          { q: "Complete: 'Es evidente que él ___ mucho, pero no creo que ___ hoy.'", opts: ["sabe / venga", "sepa / viene", "sabe / viene"], ans: "sabe / venga", why: "'Es evidente que' (certainty) takes Indicative ('sabe'); 'no creo que' (doubt) takes Subjunctive ('venga')." },
          { q: "Complete: 'Ojalá que todos ___ descansar bien este fin de semana.'", opts: ["pueden", "puedan", "podamos"], ans: "puedan", why: "'Ojalá' always triggers the Subjunctive; 'todos' takes 3rd-person plural 'puedan'." }
        ]
      },
      {
        id: "es-subjunctive-adv-rel",
        level: "B1",
        category: "Subjunctive Mood",
        title: "9. Subjunctive in Time, Adverbial (ESCAPA) & Relative Clauses",
        summary: "Know instantly when cuando, hasta que, para que, sin que, and relative 'que' clauses flip between Indicative (known/habitual) and Subjunctive (future/unknown).",
        rules: [
          { tag: "ESCAPA (Always Subj.)", rule: "ALWAYS Subjunctive after: En caso de que, Sin que, Con tal de que, Antes de que, Para que, A menos que (different subjects).", ex: "Te lo explico despacio para que no tengas dudas antes de que empiece el examen.", en: "I'm explaining slowly so you have no doubts before the exam begins." },
          { tag: "Same-Subject Drop", rule: "With same subject, drop 'que' and use infinitive after: para, sin, antes de, en caso de, con tal de!", ex: "Salió sin decir nada antes de terminar la reunión.", en: "He left without saying anything before finishing the meeting." },
          { tag: "Future Time = Subj.", rule: "CRITICAL RULE: 'cuando, hasta que, en cuanto, tan pronto como, así que, después de que' take SUBJUNCTIVE when referring to a FUTURE/pending action!", ex: "Llámame en cuanto llegues al aeropuerto y hablamos cuando tengas tiempo.", en: "Call me as soon as you arrive at the airport and we'll talk when you have time." },
          { tag: "Past/Habit Time = Ind.", rule: "Those EXACT SAME time conjunctions take INDICATIVE for completed past events or regular present habits!", ex: "Cuando llego a casa, preparo té. / Cuando llegué ayer, ya era tarde.", en: "When I get home, I make tea. / When I arrived yesterday, it was already late." },
          { tag: "Known Antecedent = Ind.", rule: "In relative clauses, use INDICATIVE when referring to a specific, known person or thing that definitely exists.", ex: "Conozco a un abogado que habla cuatro idiomas.", en: "I know a lawyer who speaks four languages." },
          { tag: "Unknown Antecedent = Subj.", rule: "Use SUBJUNCTIVE when seeking a hypothetical, unspecified, or wished-for noun ('any ... who').", ex: "Busco un piso que tenga buena luz y esté cerca del metro.", en: "I'm looking for an apartment that has good light and is near the metro." },
          { tag: "Negated Antecedent", rule: "Relative clauses after 'no hay nadie que, no conozco ningún... que, no hay nada que' ALWAYS take Subjunctive!", ex: "No hay ningún libro que explique este tema con tanta claridad.", en: "There is no book that explains this topic so clearly." },
          { tag: "Personal A Clue", rule: "Watch the double clue: 'Busco a un médico que habla inglés' (specific known doctor) vs. 'Busco un médico que hable inglés' (any English-speaking doctor).", ex: "Necesitamos un candidato que domine Excel y sepa francés.", en: "We need a candidate who masters Excel and knows French." },
          { tag: "Donde / Como / Quien", rule: "Known place/manner → Indicative; unspecified/future ('wherever/however/whoever') → Subjunctive.", ex: "Iremos adonde tú quieras y lo haremos como prefieras.", en: "We will go wherever you want and do it however you prefer." },
          { tag: "Aunque Split", rule: "'Aunque + Indicative' concedes a known fact; 'aunque + Subjunctive' introduces a hypothetical ('even if') or dismissed fact.", ex: "Aunque hace frío, salgo (fact) vs. Aunque haga frío mañana, saldré (hypothetical).", en: "Although it's cold I'm going out vs. Even if it's cold tomorrow I'll go out." }
        ],
        headers: ["Clause Type", "Indicative (Real / Known / Habit)", "Subjunctive (Future / Unknown / ESCAPA)"],
        rows: [
          ["Time (cuando / en cuanto / hasta que)", "Cuando tengo tiempo, leo. (habit)", "Cuando tenga tiempo, leeré. (future!)"],
          ["ESCAPA (para que / sin que / antes de que)", "— (Never Indicative)", "Habla claro para que te entiendan."],
          ["Relative (Specific vs Seeking)", "Tengo un coche que gasta poco.", "Busco un coche que gaste poco."],
          ["Negated Relative", "— (Never Indicative)", "No hay nadie aquí que sepa la clave."],
          ["Concession (aunque)", "Aunque llueve, caminamos.", "Aunque llueva mañana, caminaremos."]
        ],
        traps: [
          "Never use Future Simple after 'cuando' for future actions ('Cuando llegaré' is WRONG — Spanish uses Present Subjunctive: 'Cuando llegue', unlike French!).",
          "Always include 'que' when connecting two clauses with para/antes de/sin ('antes de que llegues', NOT 'antes que llegues' in formal exams).",
          "After 'no hay nadie que / nada que', always use Subjunctive ('No hay nada que podamos hacer')."
        ],
        checks: [
          { q: "Complete: 'Te enviaré el archivo en cuanto ___ la revisión.'", opts: ["termino", "terminaré", "termine"], ans: "termine", why: "Pending future actions after 'en cuanto' always require Present Subjunctive." },
          { q: "Complete: 'No conocemos ningún restaurante por aquí que ___ después de medianoche.'", opts: ["abre", "abra", "abrirá"], ans: "abra", why: "A negated antecedent ('ningún restaurante') always triggers Subjunctive." }
        ]
      },
      {
        id: "es-perfect-periphrasis",
        level: "B1",
        category: "Aspect & Periphrasis",
        title: "10. Compound Tenses & High-Yield Verbal Periphrases",
        summary: "Master Pretérito Perfecto, Pluscuamperfecto, and the 12 verbal periphrases (acabar de, volver a, dejar de, ponerse a, seguir + gerundio) that make Spanish sound genuinely native.",
        rules: [
          { tag: "Haber Only!", rule: "Unlike French and German, Spanish forms ALL compound tenses exclusively with 'haber' + invariable masculine singular past participle!", ex: "Ellas han llegado temprano y hemos visto toda la exposición.", en: "They arrived early and we saw the whole exhibition." },
          { tag: "11 Irregular Participles", rule: "Memorize: abierto, cubierto, dicho, escrito, hecho, muerto, puesto, resuelto, roto, visto, vuelto (and compounds: devuelto, descubierto, propuesto).", ex: "Hemos resuelto el error y te he devuelto el cuaderno.", en: "We have solved the error and I have returned the notebook to you." },
          { tag: "Perfecto vs Indefinido", rule: "In Spain, Pretérito Perfecto pairs with unfinished time frames (hoy, esta semana, este año, ya, todavía no); Indefinido pairs with finished past (ayer, anoche, en 2024).", ex: "Esta semana he entrenado tres veces; ayer corrí diez kilómetros.", en: "This week I have trained three times; yesterday I ran ten kilometers." },
          { tag: "Pluscuamperfecto", rule: "había + past participle = 'had already done' before another past moment.", ex: "Cuando llegué a la oficina, el equipo ya había cerrado la presentación.", en: "When I reached the office, the team had already finalized the presentation." },
          { tag: "Acabar de + Inf.", rule: "Present: 'have just done'; Imperfect ('acababa de'): 'had just done'.", ex: "Acabo de enviar la solicitud y acababa de recibir tu correo.", en: "I have just sent the application and had just received your email." },
          { tag: "Volver a + Inf.", rule: "The natural Spanish way to say 'to do something AGAIN' (far more idiomatic than 'otra vez'!).", ex: "Si no lo entiendes a la primera, vuelve a escuchar el audio.", en: "If you don't understand it the first time, listen to the audio again." },
          { tag: "Dejar de + Inf.", rule: "Means 'to stop / quit doing something' (compare: 'parar de' for brief pauses like rain).", ex: "Dejó de fumar hace cinco años y nunca volvió a empezar.", en: "He quit smoking five years ago and never started again." },
          { tag: "Ponerse a / Echarse a", rule: "'Ponerse a + inf.' = to start doing (deliberately); 'echarse a + inf.' = to burst out (reír, llorar, correr).", ex: "Nos pusimos a trabajar en silencio y al final se echó a reír.", en: "We got down to work in silence and at the end she burst out laughing." },
          { tag: "Seguir / Continuar + Ger.", rule: "Expresses 'to keep on / still be doing' (negation: 'seguir sin + inf.' = still haven't done).", ex: "Sigo practicando francés a diario, pero sigo sin visitar Lyon.", en: "I keep practicing French daily, yet I still haven't visited Lyon." },
          { tag: "Soler + Inf.", rule: "'Soler (o→ue) + inf.' expresses 'usually / tend to' (Present) or 'used to' (Imperfecto: solía).", ex: "Suelo levantarme a las seis y antes solía nadar los martes.", en: "I usually get up at six and previously used to swim on Tuesdays." }
        ],
        headers: ["Periphrasis", "Meaning", "Natural Example"],
        rows: [
          ["acabar de + inf.", "to have just done", "Acabamos de terminar la auditoría."],
          ["volver a + inf.", "to do again", "Volvió a leer el contrato con calma."],
          ["dejar de + inf.", "to quit / stop doing", "Nunca dejes de hacer preguntas."],
          ["ponerse a + inf.", "to begin / get down to", "Se puso a llover al salir del metro."],
          ["seguir + gerundio", "to keep on / still be doing", "Seguimos mejorando la plataforma."],
          ["llegar a + inf.", "to manage to / end up", "Llegó a hablar cuatro idiomas con soltura."]
        ],
        traps: [
          "Never agree the past participle after 'haber' ('Las cartas que he escritas' is ALWAYS wrong → 'Las cartas que he escrito').",
          "Never insert words between 'haber' and the participle ('He ya comido' is WRONG → 'Ya he comido').",
          "Never use 'acabar de' in the Preterite for 'just did' — use Present ('acabo de') for now and Imperfect ('acababa de') for 'had just'."
        ],
        checks: [
          { q: "Translate idiomatically: 'Read the paragraph again before answering.'", opts: ["Lee de nuevo otra vez el párrafo.", "Vuelve a leer el párrafo antes de responder.", "Regresa a leer el párrafo antes de responder."], ans: "Vuelve a leer el párrafo antes de responder.", why: "'Volver a + infinitive' is the standard idiomatic way to express repeating an action." },
          { q: "Complete: '¿Ya ___ las facturas que te envié?'", opts: ["has revisadas", "has revisado", "estás revisado"], ans: "has revisado", why: "Compound tenses always use 'haber' + invariable masculine singular participle." }
        ]
      },
      {
        id: "es-se-uses",
        level: "B2",
        category: "Pronouns & Voice",
        title: "11. Mastering All 7 Uses of 'Se' in Spanish",
        summary: "Decode every appearance of 'se' — from reflexive, reciprocal, and le→se to passive se, impersonal se, accidental se me, and aspectual consumption verbs.",
        rules: [
          { tag: "1. Reflexive Se", rule: "Subject performs the action on itself (lavarse, levantarse, ducharse, vestirse).", ex: "Elena se levanta a las seis y se prepara rápidamente.", en: "Elena gets up at six and gets ready quickly." },
          { tag: "2. Reciprocal Se", rule: "Plural subjects act on 'each other' (nos vemos, se abrazan, se escriben — add 'mutuamente / el uno al otro' if needed).", ex: "Nos conocemos desde la universidad y nos ayudamos siempre.", en: "We have known each other since university and always help one another." },
          { tag: "3. Spurious Se (le→se)", rule: "Replaces 'le/les' before 'lo/la/los/las' to prevent awkward double-L sounds.", ex: "¿Le diste el mensaje a Juan? — Sí, ya se lo di.", en: "Did you give Juan the message? — Yes, I already gave it to him." },
          { tag: "4. Pasiva Refleja", rule: "'Se + 3rd-person verb' AGREES in number with the passive noun subject (singular vs. plural!) — the #1 way Spanish avoids clunky passives.", ex: "Aquí se habla español. / En esta tienda se venden libros usados.", en: "Spanish is spoken here. / Used books are sold in this shop." },
          { tag: "5. Impersonal Se", rule: "'Se + 3rd-person SINGULAR verb ONLY' when there is no noun subject or with a human direct object preceded by 'a'!", ex: "Se vive muy bien en esta ciudad. / Se busca a los testigos.", en: "One lives very well in this city. / Witnesses are being sought." },
          { tag: "6. Accidental Se", rule: "'Se + IOP (me/te/le/nos/os/les) + verb' (verb agrees with the OBJECT!) frames accidents as unplanned ('escaped me').", ex: "Se me olvidaron las llaves y se le cayó el vaso.", en: "I forgot my keys (they slipped my mind) and he dropped the glass." },
          { tag: "7. Aspectual / Meaning", rule: "Adding 'se' shifts nuance to completion/consumption (comerse toda la pizza, beberse un café) or changes meaning (ir=go vs. irse=leave; dormir=sleep vs. dormirse=fall asleep; llevar=carry vs. llevarse=take away).", ex: "Se comió toda la tarta, se durmió en el sofá y luego se fue temprano.", en: "He ate up the whole cake, fell asleep on the couch, and then left early." },
          { tag: "Pronominal Emotions", rule: "Many change-of-emotion verbs are pronominal: alegrarse, preocuparse, enfadarse, aburrirse, ponerse nervioso, darse cuenta de.", ex: "No te preocupes si cometes un error; enseguida te darás cuenta.", en: "Don't worry if you make a mistake; you'll realize right away." },
          { tag: "Passive Se Agreement", rule: "Quick test: if you can ask 'WHAT is sold/spoken/built?', match the verb to that noun (se construyó un puente / se construyeron dos puentes).", ex: "Se necesitan voluntarios con experiencia para el festival.", en: "Volunteers with experience are needed for the festival." },
          { tag: "No Agent in Pasiva Ref.", rule: "In standard Spanish, avoid adding 'por + agent' to pasiva refleja — if you must name who did it, use active voice or 'ser + participle'.", ex: "El informe se publicó ayer (no agent) vs. El banco publicó el informe ayer.", en: "The report was published yesterday vs. The bank published the report yesterday." }
        ],
        headers: ["Type of 'Se'", "Verb Agreement", "Example"],
        rows: [
          ["Pasiva refleja", "Agrees with thing (sg/pl)", "Se alquila piso / Se alquilan pisos."],
          ["Impersonal se", "ALWAYS 3rd-person singular", "Aquí se trabaja con tranquilidad."],
          ["Accidental se + IOP", "Agrees with item dropped/forgotten", "Se me olvidó la cita / Se me olvidaron las gafas."],
          ["Spurious se (le→se)", "Agrees with speaker/subject", "Se lo expliqué ayer por teléfono."],
          ["Meaning shift", "Matches subject", "Dormir (sleep) vs. Dormirse (fall asleep); Ir vs. Irse."]
        ],
        traps: [
          "In Accidental Se, NEVER conjugate the verb for 'yo': say 'Se me olvidaron las llaves' (plural agrees with 'las llaves'), NOT 'Se me olvidé'.",
          "Distinguish 'Se venden coches' (pasiva refleja, plural noun) from 'Se ayuda a los estudiantes' (impersonal + personal 'a' → ALWAYS singular 'ayuda'!).",
          "Never say 'Me comí' with no quantity — aspectual 'comerse' needs a specific/bounded amount ('Me comí dos manzanas')."
        ],
        checks: [
          { q: "Translate idiomatically: 'I accidentally broke my glasses.'", opts: ["Rompí a mí las gafas.", "Se me rompieron las gafas.", "Se me rompió las gafas."], ans: "Se me rompieron las gafas.", why: "Accidental 'se me' conjugates the verb to agree with plural 'las gafas' ('rompieron')." },
          { q: "Choose the grammatically correct sign:", opts: ["Se vende frutas frescas.", "Se venden frutas frescas.", "Se venden a los turistas."], ans: "Se venden frutas frescas.", why: "Pasiva refleja agrees in number with its plural noun subject ('frutas frescas')." }
        ]
      },
      {
        id: "es-imp-subj-si",
        level: "B2",
        category: "Hypotheticals",
        title: "12. Imperfect & Pluperfect Subjunctive, Si-Clauses & Como Si",
        summary: "Form Imperfect and Pluperfect Subjunctive with zero exceptions, deploy all three si-clause patterns, and master 'como si' and polite 'quisiera'.",
        rules: [
          { tag: "Zero-Exception Stem", rule: "Take 3rd-person PLURAL preterite (hablaron, tuvieron, fueron, dijeron) → drop -ron → add -ra/-ras/-ra/-ramos/-rais/-ran (or -se/-ses/-se/-semos/-seis/-sen)!", ex: "tuvieron → tuviera; fueron → fuera; pidieron → pidiera; dijeron → dijera.", en: "Works on 100% of Spanish verbs with ZERO irregulars!" },
          { tag: "Nosotros Accent", rule: "ALWAYS put a written accent on the vowel right before -ramos / -semos (habláramos, tuviéramos, fuéramos, pidiéramos).", ex: "Ojalá tuviéramos más días libres para visitar el norte.", en: "I wish we had more free days to visit the north." },
          { tag: "Si Type 1 (Likely)", rule: "Si + Present Indicative → Present, Future, or Imperative (NEVER Present Subjunctive after 'si'!).", ex: "Si terminas pronto esta tarde, iremos juntos al cine.", en: "If you finish early this afternoon, we'll go to the movies together." },
          { tag: "Si Type 2 (Unreal Now)", rule: "Si + Imperfect Subjunctive → Conditional Simple (hypothetical/contrary-to-fact present or future).", ex: "Si viviera en Madrid, iría al Museo del Prado cada mes.", en: "If I lived in Madrid, I would go to the Prado Museum every month." },
          { tag: "Si Type 3 (Unreal Past)", rule: "Si + Pluperfect Subjunctive (hubiera + p.p.) → Conditional Perfect (habría + p.p.) or Pluperfect Subjunctive.", ex: "Si hubiéramos reservado antes, habríamos pagado la mitad.", en: "If we had booked earlier, we would have paid half." },
          { tag: "Mixed Si-Clause", rule: "Past cause with present result: Si + Pluperfect Subjunctive → Conditional Simple.", ex: "Si hubieras dormido mejor anoche, hoy no estarías tan cansado.", en: "If you had slept better last night, you wouldn't be so tired today." },
          { tag: "Como Si (Always Past Subj.)", rule: "'Como si' ('as if') ALWAYS governs Imperfect or Pluperfect Subjunctive — even when the main clause is Present!", ex: "Habla de finanzas como si llevara veinte años en el sector.", en: "He talks about finance as if he had twenty years in the industry." },
          { tag: "Past Trigger Sequence", rule: "When a WEIRDO trigger sits in the past (quería, pedí, dudaba, era importante) or Conditional (me gustaría), the subordinate clause shifts to Imperfect Subjunctive!", ex: "Me gustaría que vinieras; el jefe nos pidió que revisáramos los datos.", en: "I would like you to come; the boss asked us to review the data." },
          { tag: "Polite Softeners", rule: "Use 'quisiera' (I would like), 'pudiera' (could), and 'debiera' (ought to) for extra-polite formal requests.", ex: "Quisiera reservar una mesa tranquila para dos personas a las nueve.", en: "I would like to reserve a quiet table for two at nine." },
          { tag: "Ojalá + Past Subj.", rule: "'Ojalá + Imperfect Subj.' = present unlikely wish; 'Ojalá + Pluperfect Subj.' = past regret ('If only I had...').", ex: "¡Ojalá hubiera empezado a estudiar idiomas antes!", en: "If only I had started studying languages earlier!" }
        ],
        headers: ["Si-Clause Type", "Si-Clause", "Main Clause", "Example"],
        rows: [
          ["Type 1 (Real)", "Present Indicative", "Future / Present / Imp.", "Si estudias, aprobarás."],
          ["Type 2 (Unreal Now)", "Imperfect Subjunctive", "Conditional Simple", "Si tuviera tiempo, viajaría más."],
          ["Type 3 (Unreal Past)", "Pluperfect Subjunctive", "Cond. Perfect / Plup. Subj.", "Si hubiera ido, lo habría visto."],
          ["Mixed (Past → Now)", "Pluperfect Subjunctive", "Conditional Simple", "Si lo hubieras sabido, estarías aquí."],
          ["Como si (As if)", "como si + Imp. / Plup. Subj.", "Any tense", "Actúa como si no pasara nada."]
        ],
        traps: [
          "ABSOLUTE RULE: Never put Present Subjunctive or Conditional directly after hypothetical 'si' ('Si tenga tiempo' and 'Si tendría tiempo' are ALWAYS wrong!).",
          "Never forget the accent on the nosotros Imperfect Subjunctive form: 'habláramos', 'supiéramos', 'estuviéramos'.",
          "Never use Present Indicative after 'como si': say 'Me mira como si no me conociera' (NOT 'como si no me conoce')."
        ],
        checks: [
          { q: "Complete: 'Si yo ___ su número, la ___ ahora mismo.'", opts: ["tendría / llamara", "tuviera / llamaría", "tenga / llamaré"], ans: "tuviera / llamaría", why: "Type 2 hypothetical si-clauses take Imperfect Subjunctive ('tuviera') + Conditional ('llamaría')." },
          { q: "Complete: 'Gasta dinero como si ___ millonario.'", opts: ["es", "sea", "fuera"], ans: "fuera", why: "'Como si' always governs the Imperfect or Pluperfect Subjunctive ('fuera')." }
        ]
      },
      {
        id: "es-relatives-neuter-lo",
        level: "B2",
        category: "Clauses & Precision",
        title: "13. Relative Pronouns (Que, Quien, El Cual, Cuyo) & Neuter Lo",
        summary: "Link complex clauses precisely with prepositional relatives and possessive cuyo, and unlock Spanish's uniquely expressive neuter 'lo' phrases.",
        rules: [
          { tag: "Que (Default)", rule: "Workhorse relative for people and things as subject or object — NEVER omitted in Spanish!", ex: "El informe que redactamos ayer ya está en manos del comité.", en: "The report (that) we drafted yesterday is already in the committee's hands." },
          { tag: "Prep + El/La Que", rule: "After prepositions (en, con, de, a, para, sin, sobre), use 'el/la/los/las que' (or formal 'el/la cual') matching the noun's gender & number!", ex: "La ciudad en la que crecí y los proyectos con los que colaboro.", en: "The city in which I grew up and the projects with which I collaborate." },
          { tag: "Quien / Quienes", rule: "Use 'quien(es)' ONLY for people: (1) after prepositions (la colega con quien trabajo), (2) non-restrictive clauses between commas, or (3) 'he/she who' with no antecedent.", ex: "Quien practica todos los días nota el progreso en pocas semanas.", en: "Whoever practices every day notices progress in a few weeks." },
          { tag: "El / La Cual", rule: "Mandatory/preferred after multi-syllable or compound prepositions (durante, mediante, según, cerca de, a través de) and to disambiguate distant antecedents.", ex: "El puente cerca del cual vivimos fue restaurado el año pasado.", en: "The bridge near which we live was restored last year." },
          { tag: "Cuyo ('Whose')", rule: "'cuyo / cuya / cuyos / cuyas' agrees in gender & number with the OWNED noun right after it — NEVER with the owner!", ex: "La escritora cuyos libros leo y el autor cuya novela ganó el premio.", en: "The female writer whose books I read and the male author whose novel won the prize." },
          { tag: "Lo Que / Lo Cual", rule: "'Lo que' = 'what / that which' (no noun antecedent); 'lo cual' (or 'lo que' after comma) refers back to an ENTIRE preceding clause.", ex: "Lo que más valoro es la claridad. Llegaron puntuales, lo cual me sorprendió.", en: "What I value most is clarity. They arrived on time, which surprised me." },
          { tag: "Lo + Masc. Sg. Adj.", rule: "'lo + masculine singular adjective' turns qualities into abstract nouns ('the important thing', 'the best part').", ex: "Lo difícil no es empezar, sino mantener la constancia.", en: "The hard part isn't starting, but keeping consistency." },
          { tag: "Lo + Adj./Adv. + Que", rule: "Expresses degree ('how + adj./adv.'); the adjective MUST agree with the noun it describes!", ex: "No imaginas lo rápida que fue la respuesta y lo bien que salió todo.", en: "You can't imagine how fast the reply was and how well everything went." },
          { tag: "Lo de + Noun/Inf.", rule: "Versatile conversational shorthand meaning 'the matter / story / business about...'.", ex: "Ya hemos resuelto lo de la factura y lo de los billetes.", en: "We have already sorted out the invoice matter and the ticket issue." },
          { tag: "Donde / Adonde", rule: "Use 'donde' for static places ('where') and 'adonde / a donde' for movement toward a destination.", ex: "El pueblo adonde vamos este verano está rodeado de montañas.", en: "The village where we're going this summer is surrounded by mountains." }
        ],
        headers: ["Relative", "Refers To", "Key Grammar Rule", "Example"],
        rows: [
          ["que", "People & things", "Never omitted; default after short preps for things", "El libro que buscas está aquí."],
          ["quien / quienes", "People ONLY", "After preps, in comma clauses, or 'whoever'", "La persona con quien hablé."],
          ["el / la / los / las que", "People & things", "Agrees with antecedent; standard after preps", "La sala en la que estudiamos."],
          ["el / la / los / las cual(es)", "People & things", "Formal; required after compound preps (cerca de)", "El parque cerca del cual vivo."],
          ["cuyo / a / os / as", "Possession ('whose')", "Agrees with the FOLLOWING possessed noun", "Un país cuya cultura admiro."],
          ["lo que / lo cual", "Whole idea / clause", "Neuter (no gender); 'what / which'", "No escuchó, lo cual complicó todo."]
        ],
        traps: [
          "Never say 'la autora cuya libro' — 'cuyo' agrees with 'libro' (masculine singular): 'la autora cuyo libro'.",
          "Never say 'la mujer que hablé con' — Spanish NEVER strands prepositions at the end! Say 'la mujer con quien / con la que hablé'.",
          "In 'lo + adj. + que', remember agreement: 'Me sorprende lo caras que están las viviendas' (NOT 'lo caro')."
        ],
        checks: [
          { q: "Complete: 'Entrevistamos al director ___ películas han ganado tres premios.'", opts: ["cuyo", "cuyas", "de quien"], ans: "cuyas", why: "'Cuyo' agrees with the possessed noun right after it ('películas' = feminine plural → 'cuyas')." },
          { q: "Complete: 'Me impresiona ___ ___ que aprendes idiomas nuevos.'", opts: ["lo / rápido", "el / rápido", "lo / rápidas"], ans: "lo / rápido", why: "'Lo + adverb + que' expresses degree ('how fast'); adverbs stay invariable ('rápido')." }
        ]
      },
      {
        id: "es-passive-participles",
        level: "B2",
        category: "Voice & Participles",
        title: "14. Ser vs. Estar + Participle, Quedar States & Absolute Clauses",
        summary: "Separate action passives (ser) from resulting states (estar/quedar/resultar) and build concise B2/C1 participle clauses.",
        rules: [
          { tag: "Action Passive (Ser)", rule: "'Ser (any tense) + past participle (agrees in gender & number!) + por + agent' describes the ACTION happening.", ex: "Las propuestas fueron evaluadas por un jurado independiente.", en: "The proposals were evaluated by an independent jury." },
          { tag: "State Result (Estar)", rule: "'Estar + past participle (agrees!)' describes the RESULTING STATE after an action has already taken place (no 'por + agent'!).", ex: "El contrato ya está firmado y todas las puertas están cerradas.", en: "The contract is already signed and all the doors are closed." },
          { tag: "Key Contrast", rule: "'La ventana fue rota por el viento' (action of breaking) vs. 'La ventana está rota' (currently broken state).", ex: "La biblioteca fue inaugurada en 1995 y hoy está abierta hasta las diez.", en: "The library was inaugurated in 1995 and today is open until ten." },
          { tag: "Native Preference", rule: "In everyday Spanish, prefer Pasiva Refleja ('Se firmó el acuerdo') or 3rd-plural active ('Me robaron la bici') over heavy 'ser' passives.", ex: "En esta fábrica se producen componentes solares de alta eficiencia.", en: "High-efficiency solar components are produced in this factory." },
          { tag: "Quedar + Participle", rule: "'Quedar(se) + participle' highlights the lasting end-state resulting from an action or event.", ex: "Tras la reunión quedaron resueltas todas las dudas técnicas.", en: "After the meeting all technical doubts were left resolved." },
          { tag: "Resultar + Participle", rule: "'Resultar + participle' is formal press Spanish for 'to turn out / end up being' (often with injuries or outcomes).", ex: "Nadie resultó herido y la campaña resultó premiada.", en: "Nobody was injured and the campaign ended up winning an award." },
          { tag: "Llevar + Participle", rule: "'Llevar + participle (agrees with direct object!)' expresses accumulated completed progress so far.", ex: "Ya llevo leídos cuatro capítulos y llevo estudiadas cien tarjetas.", en: "I already have four chapters read and a hundred cards studied so far." },
          { tag: "Tener + Participle", rule: "'Tener + participle (agrees with object!)' emphasizes a completed, prepared state in hand.", ex: "Ya tengo preparadas todas las diapositivas para el lunes.", en: "I already have all the slides prepared for Monday." },
          { tag: "Absolute Participle", rule: "Start a formal B2/C1 sentence with 'Participle (agrees!) + Noun' meaning 'Once X was done...'.", ex: "Terminada la auditoría, el equipo presentó sus conclusiones.", en: "Once the audit was finished, the team presented its conclusions." },
          { tag: "Dual Participles", rule: "A few verbs have regular participles for 'haber' and irregular adjectival ones: freír (he freído / patatas fritas), imprimir (impreso), proveer (provisto), despertar (despierto).", ex: "El documento está impreso y el niño ya está despierto.", en: "The document is printed and the child is already awake." }
        ],
        headers: ["Auxiliary + Participle", "Agreement?", "Exact Nuance", "Example"],
        rows: [
          ["haber + p.p.", "NO (invariable -o)", "Active compound tense", "Hemos cerrado las cuentas."],
          ["ser + p.p. (+ por)", "YES (gender/number)", "Action passive (event)", "Las cuentas fueron cerradas por el equipo."],
          ["estar + p.p.", "YES (gender/number)", "Resulting state (now)", "Las cuentas ya están cerradas."],
          ["quedar + p.p.", "YES (gender/number)", "End-state outcome", "Las dudas quedaron aclaradas."],
          ["llevar + p.p.", "YES (with object)", "Accumulated progress", "Llevo hechas treinta páginas."]
        ],
        traps: [
          "Never confuse 'haber' (invariable participle) with 'tener/llevar' (participle AGREES with the object: 'Llevo escritas diez cartas').",
          "Never use 'estar + participle' with 'por + agent' for an event ('La novela está escrita por Cervantes en 1605' is WRONG → 'fue escrita').",
          "Remember 'abrir → abierto' and 'escribir → escrito' agree in gender/number as adjectives: 'las ventanas abiertas'."
        ],
        checks: [
          { q: "Complete: 'El museo ___ construido en 1997, pero hoy ___ cerrado por reformas.'", opts: ["estuvo / es", "fue / está", "fue / es"], ans: "fue / está", why: "The historical action takes 'ser' ('fue'); the current state takes 'estar' ('está')." },
          { q: "Complete: 'Esta semana ya llevo ___ más de doscientas palabras nuevas.'", opts: ["repasado", "repasadas", "repasados"], ans: "repasadas", why: "'Llevar + participle' agrees with the feminine plural direct object ('palabras')." }
        ]
      },
      {
        id: "es-discourse-concession",
        level: "C1",
        category: "Discourse & Logic",
        title: "15. C1 Discourse Connectors, Sino vs. Pero & Strong Concession",
        summary: "Write persuasive DELE B2/C1/C2 essays with exact contrast, cause, consequence, and concession markers that command indicative vs. subjunctive cleanly.",
        rules: [
          { tag: "Pero vs Sino", rule: "Use 'pero' to add contrast; use 'sino' ('but rather') AFTER a negation to directly replace the negated element — add 'que' before a conjugated verb ('sino que')!", ex: "No vive en Lima, sino en Cuzco. No solo trabaja, sino que también investiga.", en: "He doesn't live in Lima, but rather in Cusco. He not only works, but also does research." },
          { tag: "Cause Connectors", rule: "porque (neutral), ya que / puesto que (known/formal cause), dado que (given that), como (ALWAYS opens the sentence!), debido a / a causa de (+ noun).", ex: "Como los datos eran concluyentes, aprobamos la inversión de inmediato.", en: "Since the data was conclusive, we approved the investment immediately." },
          { tag: "Consequence", rule: "por lo tanto, por consiguiente, así que, de modo que, en consecuencia, de ahí que (+ SUBJUNCTIVE!).", ex: "La demanda creció con fuerza; de ahí que hayamos ampliado la planta.", en: "Demand grew strongly; hence we expanded the plant." },
          { tag: "Contrast / Counter", rule: "sin embargo, no obstante, en cambio (direct comparison), por el contrario, mientras que (whereas), ahora bien (now then / however).", ex: "El coche resulta cómodo; en cambio, el tren ahorra tiempo y emisiones.", en: "The car is comfortable; on the other hand, the train saves time and emissions." },
          { tag: "A pesar de (que)", rule: "'a pesar de + noun/infinitive' OR 'a pesar de que + Indicative (fact) / Subjunctive (hypothetical)'.", ex: "A pesar de los obstáculos, cumplió el plazo; a pesar de que llueva, saldremos.", en: "Despite the obstacles he met the deadline; even if it rains we'll go out." },
          { tag: "Por más / mucho que", rule: "'Por más / mucho que + Subjunctive' (future/hypothetical) or Indicative (repeated fact) = 'no matter how much'.", ex: "Por mucho que insistas, no cambiaré los criterios de evaluación.", en: "No matter how much you insist, I won't change the grading criteria." },
          { tag: "Por + Adj. + Que", rule: "'Por + adjective/adverb + que + SUBJUNCTIVE' = 'however + adj.' ('Por difícil que parezca...').", ex: "Por compleja que sea la norma, un buen ejemplo la aclara al instante.", en: "However complex the rule may be, a good example clarifies it instantly." },
          { tag: "Aun Cuando / Si Bien", rule: "'Si bien + Indicative' ('while it is true that...') is prime C1 academic prose; 'aun cuando' behaves like formal 'aunque'.", ex: "Si bien el presupuesto es limitado, el impacto social será notable.", en: "While it is true that the budget is limited, the social impact will be notable." },
          { tag: "Structuring Essay", rule: "Opening: en primer lugar, ante todo; Adding: asimismo, además, es más; Clarifying: es decir, conviene señalar que; Closing: en definitiva, en síntesis.", ex: "Asimismo, conviene señalar que la medida reduce los costes operativos.", en: "Likewise, it is worth pointing out that the measure lowers operating costs." },
          { tag: "No Sea Que", rule: "'No sea que + Subjunctive' = 'lest / just in case something bad happens' (C1/C2 idiomatic polish).", ex: "Guarda una copia en la nube, no sea que falle el disco duro.", en: "Save a copy in the cloud, lest the hard drive fail." }
        ],
        headers: ["Logic", "+ Noun / Infinitive", "+ Indicative Clause", "+ Subjunctive Clause"],
        rows: [
          ["Cause", "debido a, a causa de, gracias a", "porque, ya que, puesto que, como", "no porque (not because)"],
          ["Consequence", "—", "por lo tanto, por consiguiente, así que", "de ahí que (always Subj.!)"],
          ["Concession", "a pesar de, pese a", "si bien, aunque (fact), a pesar de que (fact)", "aunque (hyp.), por + adj. + que, aun cuando"],
          ["Contrast", "a diferencia de, frente a", "sin embargo, no obstante, en cambio, sino que", "—"],
          ["Condition", "de + inf. (De saberlo...)", "si + pres., siempre y cuando (no -> Subj.)", "con tal de que, siempre que, a menos que"]
        ],
        traps: [
          "Never forget 'que' when 'sino' precedes a conjugated verb: 'No solo lee, sino que escribe' (NOT 'sino escribe').",
          "'De ahí que' ALWAYS triggers the Subjunctive ('de ahí que sea necesario', NOT 'de ahí que es necesario').",
          "'Si bien' ALWAYS takes the Indicative, even though it expresses concession ('Si bien es caro, dura décadas')."
        ],
        checks: [
          { q: "Complete: 'El candidato no solo habla inglés, ___ domina el alemán y el francés.'", opts: ["pero", "sino", "sino que"], ans: "sino que", why: "Before a conjugated verb ('domina'), 'sino' must expand to 'sino que'." },
          { q: "Complete: 'Los datos eran incompletos; de ahí que ___ repetir la prueba.'", opts: ["debemos", "debamos", "deberemos"], ans: "debamos", why: "'De ahí que' always governs the Subjunctive mood." }
        ]
      },
      {
        id: "es-c2-mastery",
        level: "C2",
        category: "Style & Mastery",
        title: "16. Estilo Indirecto, Reduplicatives, Deber (de) & Dequeísmo",
        summary: "Perfect DELE C2 precision: tense backshifting in reported speech, reduplicative subjunctives, subtle modal contrasts, and error-free que vs. de que.",
        rules: [
          { tag: "Backshift Map", rule: "After a past reporting verb (dijo, explicó, preguntó que...): Present → Imperfecto; Indefinido/Perfecto → Pluscuamperfecto; Future → Conditional; Pres. Subj. → Imp. Subj.", ex: "Me aseguró que enviaría el informe y que ya había hablado con el equipo.", en: "He assured me he would send the report and had already spoken with the team." },
          { tag: "Indirect Commands", rule: "Direct imperatives convert to 'que + Imperfect Subjunctive' in past reported speech!", ex: "«Llévalo mañana» → Me dijo que lo llevara al día siguiente.", en: "'Bring it tomorrow' → He told me to bring it the next day." },
          { tag: "No Backshift", rule: "After Present/Perfect reporting verbs (Dice que... / Ha dicho que...), keep original tenses unchanged; universal truths may also stay Present.", ex: "Ha dicho que vendrá mañana en cuanto termine la clase.", en: "She has said she will come tomorrow as soon as she finishes class." },
          { tag: "Reduplicative Subj.", rule: "Subjunctive + lo que + Subjunctive expresses absolute concession ('no matter what / whatever'): pase lo que pase, diga lo que diga, cueste lo que cueste, sea como sea.", ex: "Pase lo que pase, entregaremos el proyecto con la máxima calidad.", en: "Come what may, we will deliver the project at top quality." },
          { tag: "Deber vs Deber de", rule: "'Deber + infinitive' = obligation ('must / ought to'); 'deber de + infinitive' = strong deduction/probability ('must be / probably').", ex: "Debes descansar hoy; además, debe de haber mucho tráfico a esta hora.", en: "You must rest today; besides, there must be heavy traffic at this hour." },
          { tag: "Dequeísmo Error", rule: "NEVER insert an ungrammatical 'de' before 'que' after verbs that take a direct object: pensar que, creer que, decir que, opinar que, resultar que, parecer que!", ex: "Creo que es una gran idea (NEVER 'Creo de que...').", en: "I think it is a great idea." },
          { tag: "Queísmo Error", rule: "DO NOT drop a required 'de' before 'que' when the verb/noun/adj. genuinely governs 'de': darse cuenta de que, acordarse de que, estar seguro de que, a pesar de que, el hecho de que!", ex: "Me di cuenta de que faltaba una firma y estoy seguro de que llegará hoy.", en: "I realized a signature was missing and I am sure it will arrive today." },
          { tag: "The 'ESO' Test", rule: "Instant test for de que vs. que: replace the whole clause with 'ESO'! If you say 'Creo ESO' → use 'que'; if you say 'Me alegro DE ESO' → use 'de que'!", ex: "Estoy convencido DE ESO → Estoy convencido de que funcionará.", en: "I am convinced OF THAT → I am convinced that it will work." },
          { tag: "Cleft Emphasis", rule: "Highlight focus with 'ser + lo que / quien / donde / cuando' (matching tense of main verb!).", ex: "Fue en Salamanca donde aprendió a redactar con tanta precisión.", en: "It was in Salamanca where he learned to write with such precision." },
          { tag: "El Hecho de Que", rule: "'El hecho de que' ('the fact that') opens C2 analytical sentences — takes Subjunctive when evaluating/foregrounding, Indicative when strictly asserting new info.", ex: "El hecho de que domines tres lenguas te diferencia de inmediato.", en: "The fact that you master three languages sets you apart immediately." }
        ],
        headers: ["Structure / Test", "Correct C2 Usage", "Common Error to Eliminate"],
        rows: [
          ["Estilo indirecto (Imp.)", "Me pidió que revisara los números.", "Me pidió que reviso los números."],
          ["Deber vs Deber de", "Debe de estar lloviendo (probability).", "Confusing obligation with deduction."],
          ["Dequeísmo (ESO test)", "Pienso que vendrá (Pienso ESO).", "Pienso de que vendrá."],
          ["Queísmo (DE ESO test)", "Se dio cuenta de que era tarde.", "Se dio cuenta que era tarde."],
          ["Reduplicative Subj.", "Digan lo que digan, seguiremos.", "Dicen lo que dicen, seguiremos."]
        ],
        traps: [
          "Use the 'ESO' test every time you hesitate between 'que' and 'de que': 'Me alegro DE ESO' → 'de que'; 'Opino ESO' → 'que'.",
          "Remember 'entonces' and time shifts in past reported speech: hoy→ese día, ayer→el día anterior, mañana→al día siguiente.",
          "In reduplicatives, BOTH verbs must be in the Subjunctive: 'vaya adonde vaya', 'haga lo que haga', 'sea quien sea'."
        ],
        checks: [
          { q: "Apply the 'ESO' test and pick the strictly correct C2 sentence:", opts: ["Opino de que debemos ampliar el plazo.", "Estoy seguro que aprobarás sin problemas.", "Me di cuenta de que el total no cuadraba."], ans: "Me di cuenta de que el total no cuadraba.", why: "'Darse cuenta de algo' requires 'de que'; 'opinar' rejects 'de', and 'estar seguro de' requires 'de'." },
          { q: "Convert to past reported speech: Ana me dijo: «Tráeme el informe mañana».", opts: ["Ana me dijo que le traiga el informe mañana.", "Ana me dijo que le trajera el informe al día siguiente.", "Ana me dijo que le trajo el informe al día siguiente."], ans: "Ana me dijo que le trajera el informe al día siguiente.", why: "Imperatives backshift to Imperfect Subjunctive ('trajera'), and 'mañana' becomes 'al día siguiente'." }
        ]
      }
    ]
  };
})();
'''


def write_files():
    GRAM_DE_JS.write_text(GRAMMAR_DE_DATA_CODE.lstrip(), encoding="utf-8", newline="\n")
    GRAM_ES_JS.write_text(GRAMMAR_ES_DATA_CODE.lstrip(), encoding="utf-8", newline="\n")
    print(f"[OK] Wrote js/grammar-data-de.js ({GRAM_DE_JS.stat().st_size / 1024:.1f} KB)")
    print(f"[OK] Wrote js/grammar-data-es.js ({GRAM_ES_JS.stat().st_size / 1024:.1f} KB)")


def update_index_and_sw():
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", INDEX_HTML.read_text(encoding="utf-8"))
    INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_JS.read_text(encoding="utf-8")
    for rel in ("/js/grammar-data-de.js", "/js/grammar-data-es.js"):
        if rel not in sw:
            sw = sw.replace(
                "'/js/grammar-data-fr.js",
                f"'{rel}?v={CACHE_TAG}',\n  '/js/grammar-data-fr.js",
                1,
            )
    sw = re.sub(r"const\s+CACHE_VERSION\s*=\s*'[^']+';", lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';", sw)
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_JS.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Updated index.html & sw.js precache with DE/ES grammar data ({CACHE_TAG})")


E2E_14B_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 14B QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/german/grammar', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;
global.addEventListener = () => {};
global.removeEventListener = () => {};
global.matchMedia = () => ({ matches: false, addEventListener: () => {}, removeEventListener: () => {} });
global.scrollTo = () => {};
global.requestAnimationFrame = () => 1;
global.cancelAnimationFrame = () => {};
global.speechSynthesis = { cancel: () => {}, getVoices: () => [], addEventListener: () => {} };

const elems = {};
const getEl = (id) => {
  if (!elems[id]) {
    elems[id] = {
      id, innerHTML: '', textContent: '', dataset: {}, style: {}, scrollTop: 0,
      classList: { contains: () => true, toggle: () => {}, add: () => {}, remove: () => {} },
      appendChild: () => {}, removeChild: () => {}, querySelectorAll: () => [], addEventListener: () => {}
    };
  }
  return elems[id];
};

global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  body: { contains: () => true }, head: { appendChild: () => {} },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  createElement: (tag) => ({ tagName: tag.toUpperCase(), style: {}, classList: { add: () => {}, remove: () => {}, toggle: () => {} } }),
  querySelector: (sel) => sel && sel.includes('lazy-loader.js') ? { getAttribute: () => '/js/lazy-loader.js?v=20261231b14b' } : null,
  querySelectorAll: () => [],
  getElementById: getEl
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/id-migration-v7d.js');
require('C:/VerbaVia/js/retention-engine.js');
require('C:/VerbaVia/js/data-vocab.js');
require('C:/VerbaVia/js/data-verbs.js');
require('C:/VerbaVia/js/lazy-loader.js');
require('C:/VerbaVia/js/shadowing-coach.js');
require('C:/VerbaVia/js/cloze-traps.js');
require('C:/VerbaVia/js/app-core.js');

const VV = global.VV;
VV.lazy._loadScriptImpl = async (basePath) => {
  require('C:/VerbaVia' + basePath);
};

(async () => {
  await VV.lazy.load(['grammar', 'grammar_fr', 'grammar_de', 'grammar_es']);

  let grandLessons = 0, grandRules = 0, grandTraps = 0, grandChecks = 0;

  for (const lang of ['fr', 'de', 'es']) {
    const lessons = VV.grammarPro.getLessons(lang);
    assert(lessons.length === 16, `[${lang}] Expected 16 lessons, got ${lessons.length}`);
    const seenIds = new Set();
    let lRules = 0, lTraps = 0, lChecks = 0;

    lessons.forEach((l) => {
      assert(l.id && !seenIds.has(l.id), `[${lang}] Duplicate/missing lesson id: ${l.id}`);
      seenIds.add(l.id);
      assert(l.level && l.title && l.summary, `[${lang}] Missing metadata on ${l.id}`);
      assert(Array.isArray(l.rules) && l.rules.length >= 10, `[${lang}] ${l.id} has <10 rules (${l.rules && l.rules.length})`);
      l.rules.forEach((r, ri) => {
        assert(r.tag && r.rule && r.ex && r.en, `[${lang}] ${l.id} rule #${ri+1} missing tag/rule/ex/en`);
      });
      assert(Array.isArray(l.headers) && l.headers.length >= 3 && Array.isArray(l.rows) && l.rows.length >= 2,
        `[${lang}] ${l.id} missing/empty reference table`);
      l.rows.forEach((row, ri) => {
        assert(row.length === l.headers.length, `[${lang}] ${l.id} table row #${ri+1} col count ${row.length} != headers ${l.headers.length}`);
      });
      assert(Array.isArray(l.traps) && l.traps.length >= 3, `[${lang}] ${l.id} has <3 exam traps`);
      assert(Array.isArray(l.checks) && l.checks.length === 2, `[${lang}] ${l.id} must have 2 self-checks`);
      l.checks.forEach((ck, ci) => {
        assert(ck.q && Array.isArray(ck.opts) && ck.opts.includes(ck.ans) && ck.why,
          `[${lang}] ${l.id} check #${ci+1} ans "${ck.ans}" not found in opts ${JSON.stringify(ck.opts)}`);
      });
      lRules += l.rules.length;
      lTraps += l.traps.length;
      lChecks += l.checks.length;
    });

    grandLessons += lessons.length;
    grandRules += lRules;
    grandTraps += lTraps;
    grandChecks += lChecks;
    console.log(`[PASS] ${lang.toUpperCase()} Grammar Studio: 16 lessons, ${lRules} scrolling rules, ${lTraps} traps, ${lChecks} self-checks`);
  }

  // Live render tests for DE & ES + search isolation
  VV.currentView = 'grammar';
  VV.state.lang = 'de';
  VV.grammarPro.levelFilter = 'ALL';
  VV.grammarPro.query = '';
  VV.grammarApp.render();
  assert(elems['view-grammar'].innerHTML.includes('data-gram-scroll="de-konjunktiv2"') && elems['view-grammar'].innerHTML.includes('Funktionsverbgefüge'),
    'DE Grammar Pro render missing expected lessons');

  VV.grammarPro.query = 'Konjunktiv';
  VV.grammarPro.render();
  assert(elems['view-grammar'].innerHTML.includes('de-konjunktiv2') && elems['view-grammar'].innerHTML.includes('de-konjunktiv1-modals') && !elems['view-grammar'].innerHTML.includes('gram-lesson-de-gender-cases'),
    'DE Konjunktiv search filter failed');

  VV.state.lang = 'es';
  VV.grammarPro.query = '';
  VV.grammarApp.render();
  assert(elems['view-grammar'].innerHTML.includes('data-gram-scroll="es-se-uses"') && elems['view-grammar'].innerHTML.includes('Dequeísmo'),
    'ES Grammar Pro render missing expected lessons');

  VV.grammarPro.levelFilter = 'C1-C2';
  VV.grammarPro.render();
  assert(elems['view-grammar'].innerHTML.includes('es-c2-mastery') && !elems['view-grammar'].innerHTML.includes('gram-lesson-es-gender-articles'),
    'ES C1-C2 level filter failed');

  // Verify index.html stays lean & sw.js precaches all 4 grammar modules
  const idxHtml = fs.readFileSync('C:/VerbaVia/index.html', 'utf8');
  assert(!idxHtml.includes('grammar-data-de.js') && !idxHtml.includes('grammar-data-es.js'), 'DE/ES grammar files must remain lazy-loaded!');
  const swTxt = fs.readFileSync('C:/VerbaVia/sw.js', 'utf8');
  for (const rel of ['/js/grammar-pro.js', '/js/grammar-data-fr.js', '/js/grammar-data-de.js', '/js/grammar-data-es.js']) {
    assert(swTxt.includes(`${rel}?v=20261231b14b`), `sw.js missing precache entry for ${rel}`);
  }

  console.log(`[PASS] Batch 14B QA PASSED: Grand Total = ${grandLessons} A1-C2 lessons, ${grandRules} scrolling rules, ${grandTraps} exam traps, ${grandChecks} verified self-checks across FR, DE & ES!`);
  process.exit(0);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
'''


def verify_all():
    for rel in ("sw.js", "js/grammar-data-de.js", "js/grammar-data-es.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_14B_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 14B E2E failed:\n{ut.stderr}")


def main():
    write_files()
    update_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 14B COMPLETE — ALL 48 FR/DE/ES GRAMMAR LESSONS LIVE & VERIFIED ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()