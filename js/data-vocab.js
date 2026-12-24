/* VerbaVia v3.0 - Phase 3: 144 CEFR Cards, Rule Ticker, Phonetics & Grammar */
(function (global) {
  'use strict';

  const VV = (global.VV = global.VV || {});
  VV.EMBEDDED_DECKS = { fr: {}, de: {}, es: {} };

  function mk(lang, level, rows) {
    const lvl = level.toLowerCase();
    return rows.map((r, i) => ({
      id: `${lang}-${lvl}-${String(i + 1).padStart(3, '0')}`,
      lang,
      level,
      word: r[0],
      article: r[1],
      gender: r[2],
      ipa: r[3],
      pos: r[4],
      meaning: r[5],
      example: r[6],
      exampleEn: r[7],
      note: r[8]
    }));
  }

  /* ========================================================================
   * FRENCH DECKS (A1 - C1: 60 cards)
   * ======================================================================== */
  VV.EMBEDDED_DECKS.fr.A1 = mk('fr', 'A1', [
    ["matin", "le", "m", "/ma.t\u025b\u0303/", "noun", "morning",
      "Le matin, je bois un caf\u00e9 sans sucre.",
      "In the morning, I drink coffee without sugar.",
      "Habitual time uses 'le matin' without a preposition."],
    ["maison", "la", "f", "/m\u025b.z\u0254\u0303/", "noun", "house, home",
      "Ma maison se trouve pr\u00e8s de la gare.",
      "My house is located near the train station.",
      "Use '\u00e0 la maison' for 'at home'."],
    ["eau", "l'", "f", "/o/", "noun", "water",
      "Je voudrais une carafe d'eau, s'il vous pla\u00eet.",
      "I would like a jug of water, please.",
      "Feminine despite elided article l' (une eau claire)."],
    ["gare", "la", "f", "/\u0261a\u0281/", "noun", "train station",
      "Le train part de la gare du Nord \u00e0 huit heures.",
      "The train leaves Gare du Nord at eight o'clock.",
      "Do not confuse with 'arr\u00eat de bus' (bus stop)."],
    ["billet", "le", "m", "/bi.j\u025b/", "noun", "ticket, banknote",
      "J'ai r\u00e9serv\u00e9 un billet aller-retour pour Lyon.",
      "I booked a round-trip ticket to Lyon.",
      "Final -t is silent; -ill- is pronounced /j/."],
    ["pain", "le", "m", "/p\u025b\u0303/", "noun", "bread",
      "Nous achetons du pain frais \u00e0 la boulangerie.",
      "We buy fresh bread at the bakery.",
      "Partitive article: 'du pain' (some bread)."],
    ["temps", "le", "m", "/t\u0251\u0303/", "noun", "time, weather",
      "Quel temps fait-il aujourd'hui \u00e0 Marseille ?",
      "What is the weather like today in Marseille?",
      "Both final p and s are silent; singular and plural match."],
    ["travail", "le", "m", "/t\u0281a.vaj/", "noun", "work, job",
      "Il commence son travail \u00e0 neuf heures pr\u00e9cises.",
      "He starts his work at nine o'clock sharp.",
      "Irregular plural: 'les travaux' (construction/works)."],
    ["voisin", "le", "m", "/vwa.z\u025b\u0303/", "noun", "neighbor",
      "Notre voisin parle fran\u00e7ais et espagnol.",
      "Our neighbor speaks French and Spanish.",
      "Feminine form: 'la voisine' /vwa.zin/."],
    ["choisir", "", "verb", "/\u0283wa.zi\u0281/", "verb", "to choose",
      "Tu dois choisir un plat sur le menu.",
      "You must choose a dish from the menu.",
      "Regular -ir verb with -iss- stem in plural (nous choisissons)."],
    ["arriver", "", "verb", "/a.\u0281i.ve/", "verb", "to arrive, to happen",
      "Le bus arrive toujours en retard le lundi.",
      "The bus always arrives late on Mondays.",
      "Takes auxiliary '\u00eatre' in pass\u00e9 compos\u00e9 (elle est arriv\u00e9e)."],
    ["souvent", "", "adv", "/su.v\u0251\u0303/", "adverb", "often",
      "Nous allons souvent au cin\u00e9ma le samedi.",
      "We often go to the cinema on Saturdays.",
      "Placed right after the conjugated verb in simple tenses."]
  ]);

  VV.EMBEDDED_DECKS.fr.A2 = mk('fr', 'A2', [
    ["conseil", "le", "m", "/k\u0254\u0303.s\u025bj/", "noun", "advice, council",
      "Merci pour tes conseils tr\u00e8s utiles.",
      "Thanks for your very useful advice.",
      "Countable in French: 'un conseil' (a piece of advice)."],
    ["loyer", "le", "m", "/lwa.je/", "noun", "rent",
      "Le loyer augmente chaque ann\u00e9e dans ce quartier.",
      "The rent increases every year in this neighborhood.",
      "False-friend alert: 'louer' means both to rent and to rent out."],
    ["rendez-vous", "le", "m", "/\u0281\u0251\u0303.de.vu/", "noun", "appointment, meeting",
      "J'ai pris rendez-vous chez le dentiste mardi.",
      "I made an appointment at the dentist on Tuesday.",
      "Collocation: 'prendre rendez-vous' (make an appointment)."],
    ["quartier", "le", "m", "/ka\u0281.tje/", "noun", "district, neighborhood",
      "C'est un quartier calme avec beaucoup de parcs.",
      "It is a quiet neighborhood with many parks.",
      "All -ier nouns referring to places/trees are masculine."],
    ["erreur", "l'", "f", "/\u025b.\u0281\u0153\u0281/", "noun", "mistake, error",
      "J'ai fait une petite erreur dans mon calcul.",
      "I made a small mistake in my calculation.",
      "Feminine noun ('une erreur') despite -eur ending."],
    ["habitude", "l'", "f", "/a.bi.tyd/", "noun", "habit, routine",
      "D'habitude, je r\u00e9vise mes cartes avant de dormir.",
      "Usually, I review my cards before sleeping.",
      "Key DELF A2 connector: 'd'habitude' (usually)."],
    ["bagage", "le", "m", "/ba.\u0261a\u0292/", "noun", "luggage, baggage",
      "Vos bagages doivent peser moins de vingt kilos.",
      "Your luggage must weigh less than twenty kilos.",
      "Almost always used in the plural ('les bagages')."],
    ["retard", "le", "m", "/\u0281\u0259.ta\u0281/", "noun", "delay, lateness",
      "Le vol a trente minutes de retard.",
      "The flight is thirty minutes delayed.",
      "Compare '\u00eatre en retard' (be late) vs 'avoir du retard'."],
    ["emprunter", "", "verb", "/\u0251\u0303.p\u0281\u0153\u0303.te/", "verb", "to borrow, to take (a route)",
      "Puis-je emprunter ce livre \u00e0 la biblioth\u00e8que ?",
      "May I borrow this book from the library?",
      "Classic DELF trap: 'emprunter' (borrow) vs 'pr\u00eater' (lend)."],
    ["pr\u00eater", "", "verb", "/p\u0281\u025b.te/", "verb", "to lend",
      "Elle m'a pr\u00eat\u00e9 son parapluie sous la pluie.",
      "She lent me her umbrella in the rain.",
      "Takes indirect object '\u00e0 quelqu'un' (pr\u00eater \u00e0)."],
    ["d\u00e9m\u00e9nager", "", "verb", "/de.me.na.\u0292e/", "verb", "to move house",
      "Nous d\u00e9m\u00e9nageons \u00e0 Bordeaux le mois prochain.",
      "We are moving to Bordeaux next month.",
      "Keep 'e' before 'o/a': nous d\u00e9m\u00e9nageons."],
    ["pourtant", "", "adv", "/pu\u0281.t\u0251\u0303/", "adverb", "yet, however, nevertheless",
      "Il \u00e9tait fatigu\u00e9, pourtant il a fini le dossier.",
      "He was tired, yet he finished the file.",
      "High-value contrast marker for DELF A2/B1 writing."]
  ]);

  VV.EMBEDDED_DECKS.fr.B1 = mk('fr', 'B1', [
    ["d\u00e9marche", "la", "f", "/de.ma\u0281\u0283/", "noun", "procedure, approach, step",
      "Les d\u00e9marches administratives prennent plusieurs semaines.",
      "Administrative procedures take several weeks.",
      "Frequent in DELF B1 reading on bureaucracy and projects."],
    ["comp\u00e9tence", "la", "f", "/k\u0254\u0303.pe.t\u0251\u0303s/", "noun", "skill, competence",
      "Ce poste exige de solides comp\u00e9tences analytiques.",
      "This role requires solid analytical skills.",
      "Plural 'les comp\u00e9tences' = resume skills."],
    ["\u00e9quilibre", "l'", "m", "/e.ki.lib\u0281/", "noun", "balance, equilibrium",
      "Trouver un \u00e9quilibre entre vie pro et vie perso est essentiel.",
      "Finding a balance between work and personal life is essential.",
      "Masculine noun even though it ends in -e."],
    ["t\u00e9moignage", "le", "m", "/te.mwa.\u0272a\u0292/", "noun", "testimony, personal account",
      "Son t\u00e9moignage a profond\u00e9ment marqu\u00e9 le public.",
      "His personal account deeply moved the audience.",
      "-age nouns are masculine (exceptions: page, plage, image, cage)."],
    ["consommation", "la", "f", "/k\u0254\u0303.s\u0254.ma.sj\u0254\u0303/", "noun", "consumption",
      "La consommation d'\u00e9nergie baisse gr\u00e2ce \u00e0 l'isolation.",
      "Energy consumption drops thanks to insulation.",
      "All -tion nouns in French are feminine."],
    ["r\u00e9seau", "le", "m", "/\u0281e.zo/", "noun", "network",
      "Le r\u00e9seau ferroviaire relie toutes les grandes villes.",
      "The rail network connects all major cities.",
      "Plural adds -x: 'les r\u00e9seaux sociaux'."],
    ["environnement", "l'", "m", "/\u0251\u0303.vi.\u0281\u0254n.m\u0251\u0303/", "noun", "environment, surroundings",
      "Prot\u00e9ger l'environnement demande des mesures concr\u00e8tes.",
      "Protecting the environment requires concrete measures.",
      "All -ment nouns are masculine (except 'la jument')."],
    ["contrainte", "la", "f", "/k\u0254\u0303.t\u0281\u025b\u0303t/", "noun", "constraint, restriction",
      "Malgr\u00e9 les contraintes budg\u00e9taires, le projet avance.",
      "Despite budget constraints, the project is moving forward.",
      "Pair with 'malgr\u00e9' (never 'malgr\u00e9 que' in formal French)."],
    ["parvenir", "", "verb", "/pa\u0281.v\u0259.ni\u0281/", "verb", "to manage to, to succeed in",
      "Elle est parvenue \u00e0 convaincre le jury.",
      "She managed to convince the panel.",
      "Takes '\u00eatre' in compound tenses + preposition '\u00e0'."],
    ["convaincre", "", "verb", "/k\u0254\u0303.v\u025b\u0303k\u0281/", "verb", "to convince",
      "Cet argument ne suffit pas \u00e0 convaincre les sceptiques.",
      "This argument is not enough to convince skeptics.",
      "Present 3rd sg has no -t: 'il convainc'."],
    ["n\u00e9anmoins", "", "adv", "/ne.\u0251\u0303.mw\u025b\u0303/", "adverb", "nevertheless, nonetheless",
      "Le plan est ambitieux ; n\u00e9anmoins, il reste r\u00e9alisable.",
      "The plan is ambitious; nevertheless, it remains achievable.",
      "Elevated DELF B1/B2 substitute for 'mais'."],
    ["quoique", "", "conj", "/kwa.k\u0259/", "conjunction", "although, even though",
      "Quoiqu'il soit tard, nous poursuivons la r\u00e9union.",
      "Although it is late, we are continuing the meeting.",
      "Always triggers Subjonctif. Distinct from 'quoi que' (whatever)."]
  ]);

  VV.EMBEDDED_DECKS.fr.B2 = mk('fr', 'B2', [
    ["enjeu", "l'", "m", "/\u0251\u0303.\u0292\u00f8/", "noun", "stake, key challenge",
      "L'enjeu majeur de cette r\u00e9forme reste le financement durable.",
      "The major challenge of this reform remains sustainable funding.",
      "Plural: 'les enjeux'. Staple noun for DELF B2 essays."],
    ["biais", "le", "m", "/bj\u025b/", "noun", "bias, means, angle",
      "Le comit\u00e9 a analys\u00e9 le probl\u00e8me par le biais d'un audit.",
      "The committee analyzed the issue by means of an audit.",
      "Idiom: 'par le biais de' (by means of / through)."],
    ["pr\u00e9carit\u00e9", "la", "f", "/p\u0281e.ka.\u0281i.te/", "noun", "precariousness, insecurity",
      "La pr\u00e9carit\u00e9 \u00e9tudiante s'aggrave dans les m\u00e9tropoles.",
      "Student financial insecurity is worsening in major cities.",
      "Nouns ending in -t\u00e9 are feminine (exceptions: c\u00f4t\u00e9, \u00e9t\u00e9, comit\u00e9)."],
    ["sobri\u00e9t\u00e9", "la", "f", "/s\u0254.b\u0281i.je.te/", "noun", "restraint, energy sobriety",
      "La sobri\u00e9t\u00e9 num\u00e9rique r\u00e9duit l'empreinte carbone.",
      "Digital restraint reduces the carbon footprint.",
      "Frequently tested in French ecological policy texts."],
    ["levier", "le", "m", "/l\u0259.vje/", "noun", "lever, catalyst",
      "L'\u00e9ducation demeure un puissant levier d'ascension sociale.",
      "Education remains a powerful lever of social mobility.",
      "Strong business/policy metaphor for B2/C1 argumentation."],
    ["clivage", "le", "m", "/kli.va\u0292/", "noun", "divide, rift, cleavage",
      "Le t\u00e9l\u00e9travail accentue parfois le clivage territorial.",
      "Remote work sometimes accentuates the territorial divide.",
      "Masculine -age noun; collocates with 'accentuer / r\u00e9duire'."],
    ["p\u00e9rennit\u00e9", "la", "f", "/pe.\u0281\u025b.ni.te/", "noun", "long-term viability, sustainability",
      "Sans investissement, la p\u00e9rennit\u00e9 du mod\u00e8le est menac\u00e9e.",
      "Without investment, the model's long-term viability is threatened.",
      "Adjective form: 'p\u00e9renne' (lasting, viable)."],
    ["constat", "le", "m", "/k\u0254\u0303s.ta/", "noun", "observation, finding, assessment",
      "Ce rapport dresse un constat lucide de la situation.",
      "This report presents a clear-eyed assessment of the situation.",
      "Collocation: 'dresser un constat' / 'faire le constat que'."],
    ["remettre en question", "", "verb", "/\u0281\u0259.m\u025bt\u0281 \u0251\u0303 k\u025bs.tj\u0254\u0303/", "verb", "to question, to challenge",
      "Ces donn\u00e9es remettent en question nos hypoth\u00e8ses initiales.",
      "These data challenge our initial assumptions.",
      "Essential analytical phrase for B2 synthesis and essays."],
    ["pr\u00f4ner", "", "verb", "/p\u0281o.ne/", "verb", "to advocate, to champion",
      "L'auteur pr\u00f4ne une r\u00e9gulation plus stricte des algorithmes.",
      "The author advocates stricter regulation of algorithms.",
      "Direct transitive verb (no preposition before the object)."],
    ["\u00e0 l'encontre de", "", "expr", "/a l\u0251\u0303.k\u0254\u0303t\u0281 d\u0259/", "preposition", "contrary to, against",
      "Cette d\u00e9cision va \u00e0 l'encontre des engagements pris.",
      "This decision goes against the commitments made.",
      "High-register replacement for 'contre'."],
    ["faute de", "", "expr", "/fot d\u0259/", "preposition", "for lack of, failing",
      "Faute de consensus, le vote a \u00e9t\u00e9 report\u00e9.",
      "For lack of consensus, the vote was postponed.",
      "Followed directly by a noun without an article or by an infinitive."]
  ]);

  VV.EMBEDDED_DECKS.fr.C1 = mk('fr', 'C1', [
    ["aporie", "l'", "f", "/a.p\u0254.\u0281i/", "noun", "aporia, logical impasse",
      "Le d\u00e9bat aboutit \u00e0 une aporie sur la libert\u00e9 absolue.",
      "The debate leads to a logical impasse regarding absolute freedom.",
      "DALF C1 Humanities staple; signals irreconcilable tension."],
    ["paradigme", "le", "m", "/pa.\u0281a.di\u0261m/", "noun", "paradigm, conceptual framework",
      "L'intelligence artificielle impose un changement de paradigme.",
      "Artificial intelligence imposes a paradigm shift.",
      "Masculine noun; collocates with 'changement / rupture de'."],
    ["dichotomie", "la", "f", "/di.k\u0254.t\u0254.mi/", "noun", "dichotomy, binary split",
      "Il convient de d\u00e9passer la dichotomie entre croissance et \u00e9cologie.",
      "We should move beyond the dichotomy between growth and ecology.",
      "Pronounced with /k/, never /\u0283/."],
    ["r\u00e9silience", "la", "f", "/\u0281e.zi.lj\u0251\u0303s/", "noun", "resilience",
      "La r\u00e9silience des cha\u00eenes d'approvisionnement est mise \u00e0 l'\u00e9preuve.",
      "The resilience of supply chains is being put to the test.",
      "All -ence/-ance nouns are feminine (except 'le silence')."],
    ["corroborer", "", "verb", "/k\u0254.\u0281\u0254.b\u0254.\u0281e/", "verb", "to corroborate, to substantiate",
      "Les archives r\u00e9centes corroborent l'analyse de l'historienne.",
      "Recent archives corroborate the historian's analysis.",
      "Ideal verb for DALF C1 synth\u00e8se comparing two texts."],
    ["\u00e9luder", "", "verb", "/e.ly.de/", "verb", "to evade, to sidestep",
      "Le porte-parole a habilement \u00e9lud\u00e9 la question du budget.",
      "The spokesperson skillfully sidestepped the budget question.",
      "Precise C1 verb for critiquing evasive rhetoric."],
    ["s'affranchir", "", "verb", "/sa.f\u0281\u0251\u0303.\u0283i\u0281/", "verb", "to free oneself from, to break away",
      "L'artiste s'affranchit des codes acad\u00e9miques classiques.",
      "The artist breaks free from classical academic conventions.",
      "Always followed by 'de' (s'affranchir de quelque chose)."],
    ["intrins\u00e8que", "", "adj", "/\u025b\u0303.t\u0281\u025b\u0303.s\u025bk/", "adjective", "intrinsic, inherent",
      "La valeur intrins\u00e8que du texte d\u00e9passe son contexte imm\u00e9diat.",
      "The intrinsic value of the text transcends its immediate context.",
      "Antonym: 'extrins\u00e8que'."],
    ["\u00e0 l'aune de", "", "expr", "/a lon d\u0259/", "preposition", "by the yardstick of, in light of",
      "On ne peut juger ce si\u00e8cle \u00e0 l'aune de nos normes actuelles.",
      "One cannot judge that century by the yardstick of our current norms.",
      "Signature C1/C2 evaluative idiom."],
    ["sous-tendre", "", "verb", "/su.t\u0251\u0303d\u0281/", "verb", "to underlie, to underpin",
      "Une logique comptable sous-tend l'ensemble de la r\u00e9forme.",
      "An accounting logic underpins the entire reform.",
      "Conjugates like 'tendre' (il sous-tend, ils sous-tendent)."],
    ["vell\u00e9it\u00e9", "la", "f", "/v\u025b.le.i.te/", "noun", "half-hearted impulse, vague urge",
      "Ses vell\u00e9it\u00e9s de r\u00e9forme se sont vite heurt\u00e9es aux usages.",
      "His half-hearted reform urges quickly clashed with custom.",
      "Carries a subtle nuance of weak follow-through."],
    ["en filigrane", "", "expr", "/\u0251\u0303 fi.li.\u0261\u0281an/", "adverb", "implicitly, between the lines",
      "Une critique acerbe appara\u00eet en filigrane dans l'\u00e9ditorial.",
      "A sharp critique appears between the lines in the editorial.",
      "Literally 'in watermark'; top-tier DALF C1 reading phrase."]
  ]);

  /* ========================================================================
   * GERMAN DECKS (A1 - B2: 48 cards)
   * ======================================================================== */
  VV.EMBEDDED_DECKS.de.A1 = mk('de', 'A1', [
    ["Bahnhof", "der", "m", "/\u02c8ba\u02d0n.ho\u02d0f/", "noun", "train station",
      "Der Zug f\u00e4hrt in zehn Minuten vom Bahnhof ab.",
      "The train departs from the station in ten minutes.",
      "Plural: 'die Bahnh\u00f6fe'. Compound gender follows last noun (der Hof)."],
    ["Rechnung", "die", "f", "/\u02c8\u0281\u025b\u00e7.n\u028a\u014b/", "noun", "bill, invoice",
      "K\u00f6nnten wir bitte die Rechnung bekommen?",
      "Could we please get the bill?",
      "All nouns ending in -ung are 100% feminine (die)."],
    ["Schl\u00fcssel", "der", "m", "/\u02c8\u0283l\u028f.s\u0259l/", "noun", "key",
      "Wo habe ich meinen Schl\u00fcssel hingelegt?",
      "Where did I put my key?",
      "Plural is identical: 'die Schl\u00fcssel'."],
    ["Termin", "der", "m", "/t\u025b\u0281.\u02c8mi\u02d0n/", "noun", "appointment, deadline",
      "Ich habe morgen um zehn Uhr einen Termin beim Arzt.",
      "I have an appointment with the doctor tomorrow at ten.",
      "Stress falls on the second syllable (-min)."],
    ["Woche", "die", "f", "/\u02c8v\u0254.x\u0259/", "noun", "week",
      "N\u00e4chste Woche beginne ich einen Deutschkurs.",
      "Next week I am starting a German course.",
      "Accusative time phrase: 'n\u00e4chste Woche' (no preposition)."],
    ["Wohnung", "die", "f", "/\u02c8vo\u02d0.n\u028a\u014b/", "noun", "apartment, flat",
      "Die Wohnung hat zwei Zimmer und einen Balkon.",
      "The apartment has two rooms and a balcony.",
      "Feminine (-ung). Plural: 'die Wohnungen'."],
    ["Frage", "die", "f", "/\u02c8f\u0281a\u02d0.\u0261\u0259/", "noun", "question",
      "Darf ich Ihnen eine kurze Frage stellen?",
      "May I ask you a brief question?",
      "Collocation: 'eine Frage stellen' (never 'fragen eine Frage')."],
    ["Zeit", "die", "f", "/tsa\u026at/", "noun", "time",
      "Leider habe ich heute Abend keine Zeit.",
      "Unfortunately I have no time this evening.",
      "German 'z' is always pronounced /ts/."],
    ["nehmen", "", "verb", "/\u02c8ne\u02d0.m\u0259n/", "verb", "to take",
      "Er nimmt jeden Morgen die S-Bahn zur Arbeit.",
      "He takes the commuter train to work every morning.",
      "Stem vowel shift: du nimmst, er nimmt; Perfekt: hat genommen."],
    ["verstehen", "", "verb", "/f\u025b\u0281.\u02c8\u0283te\u02d0.\u0259n/", "verb", "to understand",
      "Entschuldigung, ich habe den Satz nicht verstanden.",
      "Excuse me, I did not understand the sentence.",
      "Inseparable prefix ver- takes no ge- in Partizip II (verstanden)."],
    ["sofort", "", "adv", "/zo.\u02c8f\u0254\u0281t/", "adverb", "immediately, right away",
      "Bitte rufen Sie sofort im B\u00fcro an.",
      "Please call the office immediately.",
      "If placed in Position 1, the verb still holds Position 2 (V2)."],
    ["leider", "", "adv", "/\u02c8la\u026a.d\u0250/", "adverb", "unfortunately",
      "Leider kann ich am Freitag nicht teilnehmen.",
      "Unfortunately I cannot attend on Friday.",
      "Inversion trap: 'Leider kann ich...' (NOT 'Leider ich kann')."]
  ]);

  VV.EMBEDDED_DECKS.de.A2 = mk('de', 'A2', [
    ["Erfahrung", "die", "f", "/\u025b\u0281.\u02c8fa\u02d0.\u0281\u028a\u014b/", "noun", "experience",
      "Sie hat bereits viel Erfahrung im Projektmanagement.",
      "She already has a lot of experience in project management.",
      "Collocation: 'Erfahrungen sammeln' (to gain experience)."],
    ["Entscheidung", "die", "f", "/\u025bnt.\u02c8\u0283a\u026a.d\u028a\u014b/", "noun", "decision",
      "Wir m\u00fcssen bis Freitag eine klare Entscheidung treffen.",
      "We must make a clear decision by Friday.",
      "Collocation: 'eine Entscheidung treffen' (not 'machen')."],
    ["Umgebung", "die", "f", "/\u028am.\u02c8\u0261e\u02d0.b\u028a\u014b/", "noun", "surroundings, vicinity",
      "In der Umgebung gibt es mehrere sch\u00f6ne Seen.",
      "In the vicinity there are several beautiful lakes.",
      "Compare 'Umgebung' (area) vs 'Umwelt' (natural environment)."],
    ["Vorschlag", "der", "m", "/\u02c8fo\u02d0\u0250.\u0283la\u02d0k/", "noun", "suggestion, proposal",
      "Dein Vorschlag klingt vern\u00fcnftig und machbar.",
      "Your suggestion sounds reasonable and feasible.",
      "Plural with umlaut: 'die Vorschl\u00e4ge'."],
    ["Gesundheit", "die", "f", "/\u0261\u0259.\u02c8z\u028ant.ha\u026at/", "noun", "health",
      "Ausreichend Schlaf ist entscheidend f\u00fcr die Gesundheit.",
      "Sufficient sleep is crucial for health.",
      "All -heit and -keit nouns are 100% feminine (die)."],
    ["Verkehr", "der", "m", "/f\u025b\u0281.\u02c8ke\u02d0\u0250/", "noun", "traffic, transport",
      "Im Berufsverkehr stehen viele Autos im Stau.",
      "During rush-hour traffic, many cars are stuck in jams.",
      "No plural in the traffic sense; '\u00f6ffentlicher Nahverkehr' = public transit."],
    ["Gelegenheit", "die", "f", "/\u0261\u0259.\u02c8le\u02d0.\u0261\u0259n.ha\u026at/", "noun", "opportunity, occasion",
      "Bei Gelegenheit m\u00f6chte ich M\u00fcnchen besuchen.",
      "Given the opportunity, I would like to visit Munich.",
      "Idiom: 'die Gelegenheit nutzen' (seize the opportunity)."],
    ["Unterschied", "der", "m", "/\u02c8\u028an.t\u0250.\u0283i\u02d0t/", "noun", "difference",
      "Worin liegt der Unterschied zwischen beiden Tarifen?",
      "Wherein lies the difference between both plans?",
      "Takes 'zwischen + Dativ' (zwischen beiden Tarifen)."],
    ["empfehlen", "", "verb", "/\u025bm.\u02c8pfe\u02d0.l\u0259n/", "verb", "to recommend",
      "Welches Lehrbuch kannst du mir f\u00fcr B1 empfehlen?",
      "Which textbook can you recommend to me for B1?",
      "Takes Dativ person + Akkusativ thing; er empfiehlt, empfohlen."],
    ["vereinbaren", "", "verb", "/f\u025b\u0281.\u02c8\u0294a\u026an.ba\u02d0.\u0281\u0259n/", "verb", "to arrange, to agree upon",
      "Lassen Sie uns einen neuen Gespr\u00e4chstermin vereinbaren.",
      "Let us arrange a new meeting appointment.",
      "Inseparable prefix ver-; Partizip II: 'vereinbart'."],
    ["obwohl", "", "conj", "/\u0254p.\u02c8vo\u02d0l/", "conjunction", "although, even though",
      "Wir gingen spazieren, obwohl es stark regnete.",
      "We went for a walk even though it rained heavily.",
      "Subordinating conjunction: pushes conjugated verb to the end."],
    ["deshalb", "", "adv", "/\u02c8d\u025bs.halp/", "adverb", "therefore, for that reason",
      "Der Zug fiel aus, deshalb nahm ich den Bus.",
      "The train was canceled, therefore I took the bus.",
      "Adverb (NOT a zero-position conjunction): triggers V2 inversion."]
  ]);

  VV.EMBEDDED_DECKS.de.B1 = mk('de', 'B1', [
    ["Voraussetzung", "die", "f", "/fo.\u02c8\u0281a\u028as.z\u025b.ts\u028a\u014b/", "noun", "prerequisite, requirement",
      "Gute Sprachkenntnisse sind eine Voraussetzung f\u00fcr das Praktikum.",
      "Good language skills are a prerequisite for the internship.",
      "High-frequency Goethe B1 Reading noun."],
    ["Verantwortung", "die", "f", "/f\u025b\u0281.\u02c8\u0294ant.v\u0254\u0281.t\u028a\u014b/", "noun", "responsibility",
      "Unternehmen tragen Verantwortung f\u00fcr faire Lieferketten.",
      "Companies bear responsibility for fair supply chains.",
      "Collocation: 'Verantwortung \u00fcbernehmen / tragen f\u00fcr + Akk'."],
    ["Zusammenhang", "der", "m", "/tsu.\u02c8za.m\u0259n.ha\u014b/", "noun", "context, connection",
      "In diesem Zusammenhang m\u00f6chte ich ein Beispiel nennen.",
      "In this context I would like to mention an example.",
      "Strong Goethe B1/B2 essay transition: 'In diesem Zusammenhang...'."],
    ["Auswirkung", "die", "f", "/\u02c8a\u028as.v\u026a\u0281.k\u028a\u014b/", "noun", "impact, effect, consequence",
      "Die Reform hat direkte Auswirkungen auf den Arbeitsmarkt.",
      "The reform has direct effects on the labor market.",
      "Takes preposition 'auf + Akkusativ'."],
    ["Ma\u00dfnahme", "die", "f", "/\u02c8ma\u02d0s.na\u02d0.m\u0259/", "noun", "measure, action taken",
      "Die Stadt ergreift wirksame Ma\u00dfnahmen gegen L\u00e4rm.",
      "The city is taking effective measures against noise.",
      "Collocation: 'Ma\u00dfnahmen ergreifen' (to take measures)."],
    ["Wettbewerb", "der", "m", "/\u02c8v\u025bt.b\u0259.v\u025b\u0281p/", "noun", "competition, contest",
      "Der globale Wettbewerb zwingt Betriebe zur Innovation.",
      "Global competition forces businesses to innovate.",
      "Distinct from 'Konkurrenz' (rivals/competitors)."],
    ["\u00dcberzeugung", "die", "f", "/y\u02d0.b\u0250.\u02c8ts\u0254\u028f.\u0261\u028a\u014b/", "noun", "conviction, firm belief",
      "Ich bin der \u00dcberzeugung, dass Pr\u00e4vention g\u00fcnstiger ist.",
      "I am of the conviction that prevention is cheaper.",
      "Genitive idiom: 'der \u00dcberzeugung sein, dass...'."],
    ["Fortschritt", "der", "m", "/\u02c8f\u0254\u0281t.\u0283\u0281\u026at/", "noun", "progress, advancement",
      "Durch t\u00e4gliches \u00dcben macht man schnelle Fortschritte.",
      "Through daily practice one makes rapid progress.",
      "Collocation: 'Fortschritte machen' (plural)."],
    ["ber\u00fccksichtigen", "", "verb", "/b\u0259.\u02c8\u0281\u028fk.z\u026a\u00e7.t\u026a.\u0261\u0259n/", "verb", "to take into account, to consider",
      "Wir m\u00fcssen alle Kostenpunkte realistisch ber\u00fccksichtigen.",
      "We must realistically take all cost items into account.",
      "Inseparable be-; Partizip II: 'ber\u00fccksichtigt'."],
    ["vermeiden", "", "verb", "/f\u025b\u0281.\u02c8ma\u026a.d\u0259n/", "verb", "to avoid",
      "Durch klare Regeln lassen sich Missverst\u00e4ndnisse vermeiden.",
      "Clear rules allow misunderstandings to be avoided.",
      "Strong verb: vermied, hat vermieden."],
    ["allerdings", "", "adv", "/\u02c8a.l\u0250.d\u026a\u014bs/", "adverb", "however, admittedly, though",
      "Das Konzept \u00fcberzeugt; allerdings fehlt noch die Finanzierung.",
      "The concept is convincing; however, funding is still missing.",
      "Nuanced contrast adverb — top-tier for Goethe B1/B2."],
    ["w\u00e4hrend", "", "conj", "/\u02c8v\u025b\u02d0.\u0281\u0259nt/", "conjunction", "while, whereas, during",
      "W\u00e4hrend die Kosten steigen, bleiben die L\u00f6hne konstant.",
      "Whereas costs rise, wages remain constant.",
      "As preposition takes Genitiv ('w\u00e4hrend des Studiums'); as conjunction sends verb to end."]
  ]);

  VV.EMBEDDED_DECKS.de.B2 = mk('de', 'B2', [
    ["Nachhaltigkeit", "die", "f", "/\u02c8na\u02d0x.hal.t\u026a\u00e7.ka\u026at/", "noun", "sustainability",
      "Nachhaltigkeit darf kein blo\u00dfes Werbeschlagwort bleiben.",
      "Sustainability must not remain a mere marketing buzzword.",
      "Cornerstone vocabulary of Goethe-Zertifikat B2 Reading & Writing."],
    ["Widerspruch", "der", "m", "/\u02c8vi\u02d0.d\u0250.\u0283p\u0281\u028ax/", "noun", "contradiction, objection",
      "Diese Aussage steht im Widerspruch zu den offiziellen Zahlen.",
      "This statement stands in contradiction to the official figures.",
      "Collocation: 'im Widerspruch stehen zu + Dativ'."],
    ["Fachkr\u00e4ftemangel", "der", "m", "/\u02c8fax.k\u0281\u025bf.t\u0259.ma\u014b.\u0259l/", "noun", "skilled labor shortage",
      "Der Fachkr\u00e4ftemangel bremst das Wachstum vieler Branchen.",
      "The skilled labor shortage slows the growth of many industries.",
      "Compound: Fachkr\u00e4fte + der Mangel -> masculine."],
    ["Rahmenbedingung", "die", "f", "/\u02c8\u0281a\u02d0.m\u0259n.b\u0259.d\u026a.\u014b\u028a\u014b/", "noun", "framework condition, underlying parameter",
      "Ohne verl\u00e4ssliche Rahmenbedingungen scheitern Reformen.",
      "Without reliable framework conditions, reforms fail.",
      "Usually plural ('die Rahmenbedingungen')."],
    ["Anspruch", "der", "m", "/\u02c8an.\u0283p\u0281\u028ax/", "noun", "claim, entitlement, demand",
      "Dieses Projekt nimmt viel Vorbereitungszeit in Anspruch.",
      "This project takes up a lot of preparation time.",
      "Funktionsverbgef\u00fcge: 'in Anspruch nehmen' (to require / claim)."],
    ["Gew\u00e4hrleistung", "die", "f", "/\u0261\u0259.\u02c8v\u025b\u02d0\u0250.la\u026a.st\u028a\u014b/", "noun", "guarantee, statutory warranty",
      "Die Gew\u00e4hrleistung des Datenschutzes hat h\u00f6chste Priorit\u00e4t.",
      "Guaranteeing data protection has the highest priority.",
      "Verb form: 'gew\u00e4hrleisten' (inseparable)."],
    ["Stellungnahme", "die", "f", "/\u02c8\u0283t\u025b.l\u028a\u014b.na\u02d0.m\u0259/", "noun", "official statement, position paper",
      "Der Vorstand ver\u00f6ffentlichte eine schriftliche Stellungnahme.",
      "The executive board published a written statement.",
      "Verb idiom: 'Stellung nehmen zu + Dativ'."],
    ["Zugest\u00e4ndnis", "das", "n", "/\u02c8tsu\u02d0.\u0261\u0259.\u0283t\u025bnt.n\u026as/", "noun", "concession, compromise",
      "Beide Seiten mussten schmerzhafte Zugest\u00e4ndnisse machen.",
      "Both sides had to make painful concessions.",
      "Neuter (-nis abstract/result noun); plural adds -se."],
    ["beeintr\u00e4chtigen", "", "verb", "/b\u0259.\u02c8\u0294a\u026an.t\u0281\u025b\u00e7.t\u026a.\u0261\u0259n/", "verb", "to impair, to adversely affect",
      "Dauerhafter L\u00e4rm beeintr\u00e4chtigt die Konzentrationsf\u00e4higkeit.",
      "Persistent noise impairs the ability to concentrate.",
      "Strong B2/C1 substitute for 'schlecht sein f\u00fcr'."],
    ["hinterfragen", "", "verb", "/h\u026an.t\u0250.\u02c8f\u0281a\u02d0.\u0261\u0259n/", "verb", "to critically question",
      "Man sollte statistische Schlagzeilen stets kritisch hinterfragen.",
      "One should always critically question statistical headlines.",
      "Inseparable when stress is on -fra-: 'hat hinterfragt'."],
    ["insofern", "", "adv", "/\u026an.\u02c8zo\u02d0.f\u025b\u0281n/", "adverb", "insofar, in that respect",
      "Die Kritik ist insofern berechtigt, als Belege fehlen.",
      "The criticism is justified insofar as evidence is lacking.",
      "Correlative pair: 'insofern ..., als ...'."],
    ["demzufolge", "", "adv", "/de\u02d0m.tsu.\u02c8f\u0254l.\u0261\u0259/", "adverb", "consequently, accordingly",
      "Die Nachfrage sank; demzufolge passte die Firma den Plan an.",
      "Demand fell; consequently the company adjusted the plan.",
      "Formal B2/C1 consequence connector (Position 1 -> verb Position 2)."]
  ]);

  /* ========================================================================
   * SPANISH DECKS (A1 - B1: 36 cards)
   * ======================================================================== */
  VV.EMBEDDED_DECKS.es.A1 = mk('es', 'A1', [
    ["calle", "la", "f", "/\u02c8ka.\u028ee/", "noun", "street",
      "La farmacia est\u00e1 al final de esta calle.",
      "The pharmacy is at the end of this street.",
      "Feminine noun ending in -e; memorize with article 'la calle'."],
    ["desayuno", "el", "m", "/de.sa.\u02c8ju.no/", "noun", "breakfast",
      "El desayuno est\u00e1 incluido en el precio del hotel.",
      "Breakfast is included in the hotel price.",
      "Verb form: 'desayunar' (to have breakfast)."],
    ["tienda", "la", "f", "/\u02c8tjen.da/", "noun", "shop, store",
      "Esta tienda abre de lunes a s\u00e1bado hasta las ocho.",
      "This shop opens Monday to Saturday until eight.",
      "Also means 'tent' ('tienda de campa\u00f1a')."],
    ["billete", "el", "m", "/bi.\u02c8\u028ee.te/", "noun", "ticket, banknote",
      "Compr\u00e9 un billete de ida y vuelta a Sevilla.",
      "I bought a round-trip ticket to Seville.",
      "Spain uses 'billete'; Latin America often uses 'boleto'."],
    ["ventana", "la", "f", "/ben.\u02c8ta.na/", "noun", "window",
      "\u00bfPuedes abrir la ventana? Hace calor aqu\u00ed.",
      "Can you open the window? It is warm here.",
      "In Spanish, initial b and v sound identical (/b/)."],
    ["pueblo", "el", "m", "/\u02c8pwe.\u03b2lo/", "noun", "town, village, people",
      "Mis abuelos viven en un pueblo tranquilo de Galicia.",
      "My grandparents live in a quiet village in Galicia.",
      "False nuance: means both 'small town' and 'a nation/people'."],
    ["precio", "el", "m", "/\u02c8p\u027ee.\u03b8jo/", "noun", "price",
      "El precio de la fruta ha subido este mes.",
      "The price of fruit has gone up this month.",
      "Castilian c before e/i is pronounced /\u03b8/ (seseo /s/ in LatAm)."],
    ["horario", "el", "m", "/o.\u02c8\u027ea.\u027ejo/", "noun", "schedule, timetable",
      "Consulta el horario de trenes antes de salir.",
      "Check the train timetable before leaving.",
      "Initial 'h' is always silent in Spanish."],
    ["buscar", "", "verb", "/bus.\u02c8ka\u027e/", "verb", "to look for, to search",
      "Busco un piso luminoso cerca del metro.",
      "I am looking for a bright apartment near the metro.",
      "Do NOT add 'por/para': 'buscar' already includes 'for'."],
    ["llegar", "", "verb", "/\u028ee.\u02c8\u0263a\u027e/", "verb", "to arrive",
      "El vuelo llega a Madrid a medianoche.",
      "The flight arrives in Madrid at midnight.",
      "Preterite 1st sg spelling change: 'llegu\u00e9' (keeps hard /g/)."],
    ["siempre", "", "adv", "/\u02c8sjem.p\u027ee/", "adverb", "always",
      "Siempre llevo un cuaderno peque\u00f1o en el bolsillo.",
      "I always carry a small notebook in my pocket.",
      "Pair with 'nunca' (never) and 'a veces' (sometimes)."],
    ["todav\u00eda", "", "adv", "/to.\u00f0a.\u02c8\u03b2i.a/", "adverb", "still, yet",
      "Todav\u00eda no he terminado el ejercicio.",
      "I have not finished the exercise yet.",
      "Synonym: 'a\u00fan' (with accent) = still/yet."]
  ]);

  VV.EMBEDDED_DECKS.es.A2 = mk('es', 'A2', [
    ["costumbre", "la", "f", "/kos.\u02c8tum.b\u027ee/", "noun", "custom, habit",
      "En Espa\u00f1a es costumbre cenar m\u00e1s tarde.",
      "In Spain it is customary to eat dinner later.",
      "Nouns ending in -umbre (costumbre, legumbre) are feminine."],
    ["consejo", "el", "m", "/kon.\u02c8se.xo/", "noun", "piece of advice, council",
      "Te doy un consejo: lee las preguntas primero.",
      "I will give you a piece of advice: read the questions first.",
      "Countable in Spanish ('un consejo', 'unos consejos')."],
    ["alquiler", "el", "m", "/al.ki.\u02c8le\u027e/", "noun", "rent, rental",
      "El alquiler en el centro resulta demasiado caro.",
      "Rent in the city center turns out to be too expensive.",
      "Verb: 'alquilar' (to rent)."],
    ["ruido", "el", "m", "/\u02c8rwi.\u00f0o/", "noun", "noise",
      "El ruido de las obras no nos dej\u00f3 estudiar.",
      "The noise from the roadworks did not let us study.",
      "Initial 'r' is always trilled /r/."],
    ["pareja", "la", "f", "/pa.\u02c8\u027ee.xa/", "noun", "partner, couple",
      "Trabajamos en pareja para preparar el di\u00e1logo.",
      "We work in pairs to prepare the dialogue.",
      "Grammatically feminine even when referring to a male partner."],
    ["ventaja", "la", "f", "/ben.\u02c8ta.xa/", "noun", "advantage",
      "La mayor ventaja del tren es la puntualidad.",
      "The biggest advantage of the train is punctuality.",
      "Antonym: 'la desventaja' / 'el inconveniente'."],
    ["queja", "la", "f", "/\u02c8ke.xa/", "noun", "complaint",
      "El cliente present\u00f3 una queja formal por escrito.",
      "The customer filed a formal written complaint.",
      "Reflexive verb: 'quejarse de' (to complain about)."],
    ["sueldo", "el", "m", "/\u02c8swel.do/", "noun", "salary, wages",
      "El nuevo puesto ofrece un sueldo m\u00e1s competitivo.",
      "The new position offers a more competitive salary.",
      "Synonym: 'el salario'."],
    ["lograr", "", "verb", "/lo.\u02c8\u0263\u027ea\u027e/", "verb", "to achieve, to manage to",
      "Tras meses de pr\u00e1ctica, logr\u00f3 aprobar el examen.",
      "After months of practice, he managed to pass the exam.",
      "Followed directly by an infinitive (no preposition)."],
    ["aprovechar", "", "verb", "/a.p\u027eo.\u03b2e.\u02c8t\u0283a\u027e/", "verb", "to take advantage of, make the most of",
      "Debemos aprovechar el fin de semana para descansar.",
      "We should make the most of the weekend to rest.",
      "Reflexive 'aprovecharse de' carries a negative nuance (exploit)."],
    ["aunque", "", "conj", "/\u02c8a\u028a\u014b.ke/", "conjunction", "although, even if",
      "Saldremos a correr aunque haga fr\u00edo ma\u00f1ana.",
      "We will go for a run even if it is cold tomorrow.",
      "DELE trap: Indicativo = known fact; Subjuntivo = hypothetical."],
    ["mientras", "", "conj", "/\u02c8mjen.t\u027eas/", "conjunction", "while, as long as",
      "Escucho podcasts en espa\u00f1ol mientras cocino.",
      "I listen to Spanish podcasts while I cook.",
      "'Mientras tanto' = meanwhile."]
  ]);

  VV.EMBEDDED_DECKS.es.B1 = mk('es', 'B1', [
    ["reto", "el", "m", "/\u02c8re.to/", "noun", "challenge",
      "Reducir los residuos pl\u00e1sticos supone un gran reto.",
      "Reducing plastic waste poses a major challenge.",
      "Synonym: 'el desaf\u00edo'. Frequent in DELE B1 Reading."],
    ["desarrollo", "el", "m", "/de.sa.\u02c8ro.\u028eo/", "noun", "development, growth",
      "El desarrollo sostenible exige inversi\u00f3n a largo plazo.",
      "Sustainable development requires long-term investment.",
      "Collocation: 'en v\u00edas de desarrollo' (developing)."],
    ["entorno", "el", "m", "/en.\u02c8to\u027e.no/", "noun", "environment, setting",
      "Un entorno laboral saludable mejora la productividad.",
      "A healthy work environment improves productivity.",
      "Distinct from 'en torno a' (around / roughly)."],
    ["consumo", "el", "m", "/kon.\u02c8su.mo/", "noun", "consumption",
      "El consumo responsable gana terreno entre los j\u00f3venes.",
      "Responsible consumption is gaining ground among young people.",
      "Related: 'consumidor' (consumer), 'consumir' (to consume)."],
    ["propuesta", "la", "f", "/p\u027eo.\u02c8pwes.ta/", "noun", "proposal",
      "La asociaci\u00f3n present\u00f3 una propuesta muy detallada.",
      "The association submitted a very detailed proposal.",
      "Derived from irregular participle of 'proponer' (propuesto)."],
    ["desequilibrio", "el", "m", "/de.se.ki.\u02c8li.\u03b2\u027ejo/", "noun", "imbalance",
      "Existe un fuerte desequilibrio entre oferta y demanda.",
      "There is a sharp imbalance between supply and demand.",
      "Antonym: 'el equilibrio'."],
    ["compromiso", "el", "m", "/kom.p\u027eo.\u02c8mi.so/", "noun", "commitment, engagement",
      "Cumplir este objetivo requiere un compromiso real.",
      "Meeting this goal requires real commitment.",
      "False friend: usually 'commitment/obligation', not just 'compromise'."],
    ["alcance", "el", "m", "/al.\u02c8kan.\u03b8e/", "noun", "scope, reach",
      "Debemos evaluar el alcance econ\u00f3mico de la medida.",
      "We must evaluate the economic scope of the measure.",
      "Idiom: 'al alcance de todos' (within everyone's reach)."],
    ["fomentar", "", "verb", "/fo.men.\u02c8ta\u027e/", "verb", "to foster, to promote",
      "El ayuntamiento fomenta el uso de la bicicleta.",
      "The city council promotes bicycle use.",
      "High-scoring DELE B1/B2 verb for essays and formal letters."],
    ["plantear", "", "verb", "/plan.te.\u02c8a\u027e/", "verb", "to raise (an issue), to pose",
      "El art\u00edculo plantea varias dudas sobre la automatizaci\u00f3n.",
      "The article raises several doubts about automation.",
      "Reflexive 'plantearse' = to consider / contemplate doing."],
    ["sin embargo", "", "adv", "/sin em.\u02c8ba\u027e.\u0263o/", "adverb", "however, nevertheless",
      "El plan es costoso; sin embargo, ahorrar\u00e1 energ\u00eda.",
      "The plan is costly; however, it will save energy.",
      "Always set off by commas or semicolon in formal writing."],
    ["a pesar de", "", "expr", "/a pe.\u02c8sa\u027e de/", "preposition", "despite, in spite of",
      "A pesar de las dificultades, el equipo cumpli\u00f3 el plazo.",
      "Despite the difficulties, the team met the deadline.",
      "Takes noun/infinitive; 'a pesar de que' takes a full clause."]
  ]);

  /* ========================================================================
   * GRAMMAR & TRAP RULE TICKER (Auto-Scrolling Header Bar)
   * ======================================================================== */
  VV.RULE_TICKER = {
    fr: [
      "FR TRAP: 'actuellement' means CURRENTLY, never 'actually' (en fait).",
      "DELF B2/C1: 'bien que' & 'quoique' ALWAYS take Subjonctif; 'malgr\u00e9' takes a NOUN.",
      "FR GENDER: -tion, -sion, -t\u00e9, -ure -> FEMININE; -ment, -age, -isme, -eau -> MASCULINE.",
      "FR TRAP: 'le probl\u00e8me', 'le syst\u00e8me', 'le th\u00e8me' are MASCULINE despite ending in -e.",
      "FR PRONOUNS: me/te/se -> le/la/les -> lui/leur -> y -> en before the conjugated verb.",
      "DELF RULE: 'des' becomes 'de' before a plural adjective (de bons conseils, NOT des bons)."
    ],
    de: [
      "DE TRAP: 'bekommen' means TO RECEIVE, never 'to become' (werden).",
      "GOETHE RULE: 'weil', 'dass', 'obwohl', 'wenn' kick the conjugated verb to the VERY END.",
      "DE DATIV: aus, au\u00dfer, bei, mit, nach, seit, von, zu ALWAYS require Dativ.",
      "DE GENDER: -ung, -heit, -keit, -schaft, -t\u00e4t -> DIE; -chen, -lein -> DAS.",
      "DE TIME TRAP: 'als' = single past event; 'wenn' = repeated past, present, or future.",
      "GOETHE B2: 'trotz', 'wegen', 'w\u00e4hrend', 'statt' govern GENITIV in formal writing."
    ],
    es: [
      "ES TRAP: 'embarazada' = PREGNANT; 'avergonzado/a' = embarrassed.",
      "DELE GENDER: Greek -ma nouns are MASCULINE: el problema, el tema, el sistema, el idioma.",
      "ES SER vs ESTAR: SER = identity, origin, time, profession; ESTAR = state, location, action.",
      "ES POR vs PARA: POR = cause, duration, exchange, route; PARA = goal, recipient, deadline.",
      "DELE B1: 'cuando' + future time triggers SUBJUNTIVO (Cuando llegues, ll\u00e1mame).",
      "ES TRAP: 'pedir' = ask FOR / order; 'preguntar' = ask a question."
    ]
  };

  /* ========================================================================
   * PHONETICS SOUND BOARD (Clickable IPA + Minimal Pairs + TTS)
   * ======================================================================== */
  VV.PHONETICS_DATA = {
    fr: [
      {
        ipa: "/y/ vs /u/",
        label: "Front Rounded U vs Back OU",
        tip: "Say /i/ ('ee') and tightly round your lips without moving your tongue back.",
        pairs: [
          { word: "tu", ipa: "/ty/", en: "you (sg.)" },
          { word: "tout", ipa: "/tu/", en: "all" },
          { word: "dessus", ipa: "/d\u0259.sy/", en: "above" },
          { word: "dessous", ipa: "/d\u0259.su/", en: "below" }
        ]
      },
      {
        ipa: "/\u025b\u0303/ vs /\u0251\u0303/ vs /\u0254\u0303/",
        label: "Three Nasal Vowels",
        tip: "Never close the tongue to pronounce a final /n/ or /m/; let air resonate through the nose.",
        pairs: [
          { word: "vin", ipa: "/v\u025b\u0303/", en: "wine" },
          { word: "vent", ipa: "/v\u0251\u0303/", en: "wind" },
          { word: "vont", ipa: "/v\u0254\u0303/", en: "they go" }
        ]
      },
      {
        ipa: "/\u0281/",
        label: "Uvular R",
        tip: "Light friction at the back of the throat; keep the tip of the tongue anchored behind lower teeth.",
        pairs: [
          { word: "rue", ipa: "/\u0281y/", en: "street" },
          { word: "parler", ipa: "/pa\u0281.le/", en: "to speak" },
          { word: "retard", ipa: "/\u0281\u0259.ta\u0281/", en: "delay" }
        ]
      },
      {
        ipa: "/\u00f8/ vs /\u0153/",
        label: "Closed EU vs Open EU",
        tip: "Closed /\u00f8/ occurs in open syllables (peu); open /\u0153/ occurs before pronounced consonants (peur).",
        pairs: [
          { word: "peu", ipa: "/p\u00f8/", en: "little" },
          { word: "peur", ipa: "/p\u0153\u0281/", en: "fear" },
          { word: "jeune", ipa: "/\u0292\u0153n/", en: "young" }
        ]
      },
      {
        ipa: "/e/ vs /\u025b/",
        label: "Closed \u00e9 vs Open \u00e8",
        tip: "Distinguishes Pass\u00e9 Compos\u00e9 / Futur ('j'ai parl\u00e9') from Imparfait / Conditionnel ('je parlais').",
        pairs: [
          { word: "parl\u00e9", ipa: "/pa\u0281.le/", en: "spoken" },
          { word: "parlais", ipa: "/pa\u0281.l\u025b/", en: "was speaking" },
          { word: "th\u00e9", ipa: "/te/", en: "tea" }
        ]
      },
      {
        ipa: "Liaison /z/ /n/ /t/",
        label: "Mandatory Liaison",
        tip: "Link final silent s/x -> /z/, n -> /n/, d/t -> /t/ between determiner + noun or pronoun + verb.",
        pairs: [
          { word: "les enjeux", ipa: "/le.z\u0251\u0303.\u0292\u00f8/", en: "the stakes" },
          { word: "un ami", ipa: "/\u0153\u0303.na.mi/", en: "a friend" },
          { word: "petit enfant", ipa: "/p\u0259.ti.t\u0251\u0303.f\u0251\u0303/", en: "small child" }
        ]
      }
    ],
    de: [
      {
        ipa: "/\u00e7/",
        label: "Ich-Laut (Palatal CH)",
        tip: "Used after front vowels (i, e, \u00e4, \u00f6, \u00fc, ei, eu) and consonants (l, n, r). Like a whispered 'hue'.",
        pairs: [
          { word: "ich", ipa: "/\u026a\u00e7/", en: "I" },
          { word: "nicht", ipa: "/n\u026a\u00e7t/", en: "not" },
          { word: "M\u00f6glichkeit", ipa: "/\u02c8m\u00f8\u02d0.kl\u026a\u00e7.ka\u026at/", en: "possibility" }
        ]
      },
      {
        ipa: "/x/",
        label: "Ach-Laut (Velar CH)",
        tip: "Used only after back vowels (a, o, u, au). Soft back-of-throat friction.",
        pairs: [
          { word: "Buch", ipa: "/bu\u02d0x/", en: "book" },
          { word: "Woche", ipa: "/\u02c8v\u0254.x\u0259/", en: "week" },
          { word: "Nachhaltigkeit", ipa: "/\u02c8na\u02d0x.hal.t\u026a\u00e7.ka\u026at/", en: "sustainability" }
        ]
      },
      {
        ipa: "/y\u02d0/ vs /u\u02d0/",
        label: "Umlaut \u00dc vs U",
        tip: "Keep lips tightly rounded while fronting the tongue to /i/.",
        pairs: [
          { word: "m\u00fcde", ipa: "/\u02c8my\u02d0.d\u0259/", en: "tired" },
          { word: "Mut", ipa: "/mu\u02d0t/", en: "courage" },
          { word: "f\u00fcr", ipa: "/fy\u02d0\u0250/", en: "for" }
        ]
      },
      {
        ipa: "/\u00f8\u02d0/ vs /o\u02d0/",
        label: "Umlaut \u00d6 vs O",
        tip: "Say /e/ ('eh') with rounded lips; often marks German plurals or Konjunktiv II.",
        pairs: [
          { word: "sch\u00f6n", ipa: "/\u0283\u00f8\u02d0n/", en: "beautiful" },
          { word: "schon", ipa: "/\u0283o\u02d0n/", en: "already" },
          { word: "L\u00f6sung", ipa: "/\u02c8l\u00f8\u02d0.z\u028a\u014b/", en: "solution" }
        ]
      },
      {
        ipa: "/ts/",
        label: "German Z & TZ",
        tip: "Always crisp /ts/ (like 'cats'), never voiced English /z/.",
        pairs: [
          { word: "Zeit", ipa: "/tsa\u026at/", en: "time" },
          { word: "Zug", ipa: "/tsu\u02d0k/", en: "train" },
          { word: "Zusammenhang", ipa: "/tsu.\u02c8za.m\u0259n.ha\u014b/", en: "context" }
        ]
      },
      {
        ipa: "/\u0283p/ & /\u0283t/",
        label: "Initial SP / ST",
        tip: "At the start of a word or stem, sp- and st- are pronounced 'shp-' and 'sht-'.",
        pairs: [
          { word: "Sprache", ipa: "/\u02c8\u0283p\u0281a\u02d0.x\u0259/", en: "language" },
          { word: "Stadt", ipa: "/\u0283tat/", en: "city" },
          { word: "Stellungnahme", ipa: "/\u02c8\u0283t\u025b.l\u028a\u014b.na\u02d0.m\u0259/", en: "statement" }
        ]
      }
    ],
    es: [
      {
        ipa: "/r/ vs /\u027e/",
        label: "Trilled RR vs Single Tap R",
        tip: "Double -rr- and word-initial r- trill strongly; single -r- between vowels is a quick tap.",
        pairs: [
          { word: "perro", ipa: "/\u02c8pe.ro/", en: "dog" },
          { word: "pero", ipa: "/\u02c8pe.\u027eo/", en: "but" },
          { word: "reto", ipa: "/\u02c8re.to/", en: "challenge" }
        ]
      },
      {
        ipa: "/\u0272/",
        label: "Palatal Nasal \u00d1",
        tip: "Single palatal consonant (similar to 'canyon'); changing n to \u00f1 changes meaning completely.",
        pairs: [
          { word: "a\u00f1o", ipa: "/\u02c8a.\u0272o/", en: "year" },
          { word: "Espa\u00f1a", ipa: "/es.\u02c8pa.\u0272a/", en: "Spain" },
          { word: "ma\u00f1ana", ipa: "/ma.\u02c8\u0272a.na/", en: "tomorrow" }
        ]
      },
      {
        ipa: "/x/",
        label: "J & G before E/I",
        tip: "Raspy velar /x/ in Spain (softer /h/ in parts of Latin America).",
        pairs: [
          { word: "queja", ipa: "/\u02c8ke.xa/", en: "complaint" },
          { word: "gente", ipa: "/\u02c8xen.te/", en: "people" },
          { word: "consejo", ipa: "/kon.\u02c8se.xo/", en: "advice" }
        ]
      },
      {
        ipa: "/\u03b8/ (Castilian)",
        label: "Z & C before E/I",
        tip: "In peninsular Spain (DELE standard), z and ce/ci sound like English 'th' in 'think'.",
        pairs: [
          { word: "precio", ipa: "/\u02c8p\u027ee.\u03b8jo/", en: "price" },
          { word: "alcance", ipa: "/al.\u02c8kan.\u03b8e/", en: "scope" },
          { word: "ciudad", ipa: "/\u03b8ju.\u02c8\u00f0a\u00f0/", en: "city" }
        ]
      },
      {
        ipa: "/b/ & /\u03b2/",
        label: "Merged B / V",
        tip: "Spanish makes no distinction between b and v; both soften to /\u03b2/ between vowels.",
        pairs: [
          { word: "ventaja", ipa: "/ben.\u02c8ta.xa/", en: "advantage" },
          { word: "beber", ipa: "/be.\u02c8\u03b2e\u027e/", en: "to drink" },
          { word: "pueblo", ipa: "/\u02c8pwe.\u03b2lo/", en: "town" }
        ]
      },
      {
        ipa: "Silent H & Stress",
        label: "Silent H & Written Accent",
        tip: "H is always silent. Written tildes (\u00e1\u00e9\u00ed\u00f3\u00fa) override default stress or mark question words.",
        pairs: [
          { word: "horario", ipa: "/o.\u02c8\u027ea.\u027ejo/", en: "schedule" },
          { word: "todav\u00eda", ipa: "/to.\u00f0a.\u02c8\u03b2i.a/", en: "still / yet" },
          { word: "habl\u00f3", ipa: "/a.\u02c8\u03b2lo/", en: "he/she spoke" }
        ]
      }
    ]
  };

  /* ========================================================================
   * INTERACTIVE GRAMMAR LAB MATRICES
   * ======================================================================== */
  VV.GRAMMAR_DATA = {
    fr: {
      title: "French Structural Grammar Lab (DELF A1 \u2013 DALF C1)",
      modules: [
        {
          id: "fr-pronouns",
          title: "Object Pronoun Order (Before the Verb)",
          summary: "When stacking two pronouns in French, strictly follow Slots 1 -> 5.",
          headers: ["Slot 1 (Reflex/IO)", "Slot 2 (DO)", "Slot 3 (IO 3rd)", "Slot 4 (Place/\u00e0)", "Slot 5 (de/qty)"],
          rows: [
            ["me, te, se, nous, vous", "le, la, les", "lui, leur", "y", "en"],
            ["Je te le donne.", "Elle la lui pr\u00eate.", "Nous leur en parlons.", "Il m'y attend.", "Il y en a trois."]
          ]
        },
        {
          id: "fr-negation",
          title: "Negation & Restriction Patterns",
          summary: "In compound tenses, most negative markers wrap the auxiliary (except 'personne', 'aucun', 'nulle part').",
          headers: ["Pattern", "Meaning", "Simple Tense", "Pass\u00e9 Compos\u00e9"],
          rows: [
            ["ne ... pas", "not", "Je ne comprends pas.", "Je n'ai pas compris."],
            ["ne ... jamais", "never", "Il ne ment jamais.", "Il n'a jamais menti."],
            ["ne ... plus", "no longer", "Elle ne fume plus.", "Elle n'a plus fum\u00e9."],
            ["ne ... personne", "nobody", "Je ne vois personne.", "Je n'ai vu personne."],
            ["ne ... que", "only (restriction)", "Il n'a que dix euros.", "Elle n'a lu que deux pages."]
          ]
        },
        {
          id: "fr-gender",
          title: "French Noun Gender Suffix Cheat Sheet",
          summary: "Reliable ~85-95% suffix heuristics plus high-frequency DELF traps.",
          headers: ["Gender", "High-Confidence Endings", "Examples", "Exam Trap Exceptions"],
          rows: [
            ["Masculine (le)", "-age, -ment, -isme, -eau, -oir, -phone", "le t\u00e9moignage, le r\u00e9seau, le levier", "la page, la plage, l'image, la peau, l'eau"],
            ["Feminine (la)", "-tion, -sion, -t\u00e9, -ure, -ance, -ence", "la consommation, la p\u00e9rennit\u00e9, la r\u00e9silience", "le c\u00f4t\u00e9, l'\u00e9t\u00e9, le comit\u00e9, le silence"],
            ["Trap -e Masc", "Greek -me / -scope / -gramme", "le probl\u00e8me, le paradigme, le syst\u00e8me", "la forme, la norme, la r\u00e9forme"]
          ]
        },
        {
          id: "fr-subjonctif",
          title: "Subjonctif vs Indicatif Triggers (B1\u2013C1)",
          summary: "Conjunctions and verbs of necessity, doubt, emotion, or concession require the Subjonctif.",
          headers: ["Trigger", "Mood", "Example", "Trap Note"],
          rows: [
            ["bien que / quoique", "Subjonctif", "Bien qu'il soit tard, nous continuons.", "Never use Indicatif after 'bien que'."],
            ["pour que / afin que", "Subjonctif", "J'explique afin que tu comprennes.", "Same subject uses 'afin de + infinitif'."],
            ["avant que / sans que", "Subjonctif", "Pars avant qu'il ne pleuve.", "Expletive 'ne' is optional & not negative."],
            ["apr\u00e8s que", "Indicatif", "Apr\u00e8s qu'il est parti, j'ai appel\u00e9.", "Classic C1 trap: fact already happened -> Indicatif."],
            ["esp\u00e9rer que", "Indicatif", "J'esp\u00e8re que tu r\u00e9ussiras.", "Affirmative 'esp\u00e9rer' takes Indicatif."]
          ]
        }
      ]
    },
    de: {
      title: "German Structural Grammar Lab (Goethe A1 \u2013 B2)",
      modules: [
        {
          id: "de-cases",
          title: "German 4-Case Article Matrix (Definite / Indefinite)",
          summary: "Master the 'RESE NESE MRMN SRSR' ending rhythm across all four cases.",
          headers: ["Case", "Masculine (der)", "Feminine (die)", "Neuter (das)", "Plural (die)"],
          rows: [
            ["Nominativ (Subject)", "der / ein", "die / eine", "das / ein", "die / keine"],
            ["Akkusativ (Direct Obj)", "den / einen", "die / eine", "das / ein", "die / keine"],
            ["Dativ (Indirect Obj)", "dem / einem", "der / einer", "dem / einem", "den (+n on noun) / keinen"],
            ["Genitiv (Possession)", "des (+s/es) / eines", "der / einer", "des (+s/es) / eines", "der / keiner"]
          ]
        },
        {
          id: "de-preps",
          title: "Preposition Case Triggers",
          summary: "Wechselpr\u00e4positionen take Akkusativ for motion toward (wohin?) and Dativ for static location (wo?).",
          headers: ["Case Governed", "Prepositions", "Example"],
          rows: [
            ["Akkusativ (always)", "durch, f\u00fcr, gegen, ohne, um", "Ma\u00dfnahmen gegen den L\u00e4rm."],
            ["Dativ (always)", "aus, au\u00dfer, bei, mit, nach, seit, von, zu", "Seit einem Jahr lerne ich Deutsch."],
            ["Wechsel (Akk / Dat)", "an, auf, hinter, in, neben, \u00fcber, unter, vor, zwischen", "Ich gehe in die Stadt (Akk) / Ich bin in der Stadt (Dat)."],
            ["Genitiv (B2 formal)", "w\u00e4hrend, wegen, trotz, statt, innerhalb, au\u00dferhalb", "Trotz des Regens fand das Fest statt."]
          ]
        },
        {
          id: "de-gender",
          title: "German Noun Gender Suffix Cheat Sheet",
          summary: "Compound nouns ALWAYS inherit the gender of their final component (der Fachkr\u00e4fte + der Mangel).",
          headers: ["Article", "100% / High-Confidence Suffixes", "Examples"],
          rows: [
            ["der (Masc)", "-ig, -ling, -or, -ismus, -ist, days/months/seasons", "der Fortschritt, der Optimismus, der Montag"],
            ["die (Fem)", "-ung, -heit, -keit, -schaft, -t\u00e4t, -ion, -ik, -ei", "die Nachhaltigkeit, die Entscheidung, die Gew\u00e4hrleistung"],
            ["das (Neut)", "-chen, -lein, -ment, -um, -tum, nominalized verbs", "das Zugest\u00e4ndnis, das Studium, das Lesen"]
          ]
        },
        {
          id: "de-wordorder",
          title: "German Clause Architecture (V2, Verbletzt & TeKaMoLo)",
          summary: "Verbs anchor German sentences; adverbs inside the middle field follow Temporal -> Kausal -> Modal -> Lokal.",
          headers: ["Clause Type", "Verb Position", "Example"],
          rows: [
            ["Main Clause (Hauptsatz)", "Conjugated verb strictly Position 2", "Leider muss ich morgen arbeiten."],
            ["ADUSO (aber, denn, und, sondern, oder)", "Position 0 (does NOT invert)", "Er lernt viel, denn er will B2 bestehen."],
            ["Subordinate (weil, dass, obwohl, w\u00e4hrend)", "Conjugated verb kicked to final slot", "...weil die Kosten stark gestiegen sind."],
            ["Adverb Order (TeKaMoLo)", "When -> Why -> How -> Where", "Ich fahre heute (Te) wegen der Arbeit (Ka) schnell (Mo) nach Berlin (Lo)."]
          ]
        }
      ]
    },
    es: {
      title: "Spanish Structural Grammar Lab (DELE A1 \u2013 B1)",
      modules: [
        {
          id: "es-ser-estar",
          title: "Ser vs Estar (DOCTOR vs PLACE)",
          summary: "Some adjectives shift meaning entirely: 'ser listo' (smart) vs 'estar listo' (ready).",
          headers: ["Verb", "Core Uses", "Examples"],
          rows: [
            ["SER", "Description, Occupation, Characteristics, Time, Origin, Relationship", "Soy de India. Es ingeniero. La reuni\u00f3n es a las diez."],
            ["ESTAR", "Position, Location, Action (-ndo), Condition, Emotion", "El hotel est\u00e1 cerca. Estoy cansado. Estamos estudiando."],
            ["Event Location Trap", "Physical objects use ESTAR; EVENTS take place with SER", "El museo est\u00e1 en el centro. / El concierto ES en el teatro."]
          ]
        },
        {
          id: "es-por-para",
          title: "Por vs Para Contrast Matrix",
          summary: "Think of POR as the cause/path behind an action and PARA as the arrow pointing to its goal.",
          headers: ["Preposition", "Key Functions", "Examples"],
          rows: [
            ["POR", "Cause/Reason, Duration, Exchange/Price, Route/Through, Means", "Gracias por tu consejo. Pagu\u00e9 20 euros por el billete. Camino por el parque."],
            ["PARA", "Purpose (+infinitive), Recipient, Deadline, Destination, Opinion", "Estudio para aprobar el DELE. Es para ti. Para el lunes. Para m\u00ed, es justo."]
          ]
        },
        {
          id: "es-gender",
          title: "Spanish Gender Rules & DELE Traps",
          summary: "Feminine nouns starting with stressed 'a-' use 'el' in singular ('el agua fr\u00eda') but stay feminine ('las aguas').",
          headers: ["Category", "Rule / Pattern", "Examples"],
          rows: [
            ["Standard Masc (el)", "-o, -or, -aje, days of week, rivers", "el consejo, el entorno, el lunes"],
            ["Standard Fem (la)", "-a, -ci\u00f3n, -si\u00f3n, -dad, -tad, -umbre", "la propuesta, la costumbre, la ciudad"],
            ["Greek -ma Trap (Masc)", "Ends in -ma / -pa / -ta but is MASCULINE", "el problema, el tema, el sistema, el mapa, el planeta"],
            ["Stressed 'a-' Trap", "el + stressed a- (sg), feminine adjectives & plural", "el agua fr\u00eda / las aguas fr\u00edas; el \u00e1rea urbana"]
          ]
        },
        {
          id: "es-subjuntivo",
          title: "Presente de Subjuntivo Triggers (DELE B1)",
          summary: "Form from 'yo' present stem + opposite vowel endings (-ar -> -e, -er/-ir -> -a).",
          headers: ["Category", "Trigger Expression", "Example"],
          rows: [
            ["Wish / Recommendation", "esperar que, querer que, recomendar que, ojal\u00e1", "Te recomiendo que leas el texto dos veces."],
            ["Impersonal Evaluation", "es importante que, es necesario que, es mejor que", "Es fundamental que fomentemos el ahorro."],
            ["Future Time Clause", "cuando, en cuanto, hasta que (referring to future)", "Cuando llegues a Madrid, env\u00edame un mensaje."],
            ["Hypothetical Concession", "aunque + unknown/future, para que, antes de que", "Saldremos aunque llueva ma\u00f1ana."]
          ]
        }
      ]
    }
  };
})(window);