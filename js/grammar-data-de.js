/* VerbaVia Batch 14B: Complete German Structural Grammar Curriculum (16 Lessons · Goethe A1 – GDS C2) */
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
