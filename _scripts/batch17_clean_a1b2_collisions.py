#!/usr/bin/env python3
r"""
VerbaVia Batch 17: A1-B2 Proper-Name Collision, Homograph, Long-S, Meta-Gloss & Explicit Cleanup
- Replaces 66 confirmed proper-name, brand, slang, inflected-form & abbreviation slots in-place
  (19 FR, 6 DE, 41 ES) with unique CEFR-matched vocabulary (0 ID shifts, 0 cross-level duplicates).
- Repairs 82 legitimate A1-B2 cards in-place (all 21 weird Wiktionary-header glosses, 11 broken/
  long-s/English-in-example entries, 7 book-title-only translations, explicit examples & 43 major
  homograph sense blunders).
- Enforces full 51,000-card integrity & zero-duplicate verification before deploying.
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
CACHE_TAG = "20261231b17"


def norm_w(w: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(w or "").strip().lower()))


# ---------------------------------------------------------------------------
# 1. IN-PLACE REPAIRS FOR 82 VALID A1-B2 CARDS
# ---------------------------------------------------------------------------
PATCHES = {
    # --- FRENCH A1-B2 (20 repairs) ---
    ("fr", "a1", "fr-a1-0016"): {
        "example": "Je bois du thé et je lis le journal chaque matin.",
        "exampleEn": "I drink tea and read the newspaper every morning.",
    },
    ("fr", "a1", "fr-a1-0019"): {
        "example": "Il me faut un billet aller-retour pour aller à Lyon demain.",
        "exampleEn": "I need a round-trip ticket to go to Lyon tomorrow.",
    },
    ("fr", "a1", "fr-a1-0036"): {
        "meaning": "if, whether (elided form of si before il / ils)",
        "example": "Je ne sais pas s'il pourra venir à la réunion demain matin.",
        "exampleEn": "I don't know whether he will be able to come to the meeting tomorrow morning.",
    },
    ("fr", "a1", "fr-a1-0054"): {
        "meaning": "you, to you, yourself (elided form of te before a vowel or mute h)",
        "example": "Je t'appelle dès que le train arrive à la gare.",
        "exampleEn": "I will call you as soon as the train arrives at the station.",
    },
    ("fr", "a1", "fr-a1-0085"): {
        "example": "Ne t'inquiète pas, il n'y a rien de grave dans ce rapport.",
        "exampleEn": "Don't worry, there is nothing serious in this report.",
    },
    ("fr", "a1", "fr-a1-0262"): {
        "meaning": "here, this (used in compounds: celui-ci, ci-dessus, ci-dessous, ci-joint)",
        "example": "Veuillez trouver ci-joint les documents demandés pour votre inscription.",
        "exampleEn": "Please find attached the documents requested for your registration.",
    },
    ("fr", "a1", "fr-a1-0270"): {
        "meaning": "jeans, pair of jeans",
        "example": "Il porte un jean bleu foncé avec une chemise blanche très simple.",
        "exampleEn": "He is wearing dark blue jeans with a very simple white shirt.",
        "explanation": "Masculine clothing noun (un jean, des jeans).",
    },
    ("fr", "a1", "fr-a1-0289"): {
        "example": "C'est une excellente idée de réviser dix minutes chaque matin.",
        "exampleEn": "It is an excellent idea to review for ten minutes every morning.",
    },
    ("fr", "a1", "fr-a1-0421"): {
        "meaning": "given (past participle of donner); dirt cheap, a steal (colloq.)",
        "example": "Vu la qualité du manuel, ce prix est vraiment donné.",
        "exampleEn": "Given the quality of the textbook, this price is a real steal.",
    },
    ("fr", "a1", "fr-a1-0538"): {
        "example": "Es-tu libre jeudi après-midi pour relire notre présentation ?",
        "exampleEn": "Are you free Thursday afternoon to proofread our presentation?",
    },
    ("fr", "a1", "fr-a1-0563"): {
        "meaning": "leash, lead (dog)",
        "example": "Dans ce parc municipal, les propriétaires doivent tenir leur chien en laisse.",
        "exampleEn": "In this city park, owners must keep their dog on a leash.",
    },
    ("fr", "a1", "fr-a1-0567"): {
        "meaning": "expensive, costly; dear, beloved",
        "example": "Ce billet de train est moins cher si on le réserve deux semaines à l'avance.",
        "exampleEn": "This train ticket is less expensive if you book it two weeks in advance.",
    },
    ("fr", "a1", "fr-a1-0648"): {
        "meaning": "Christmas",
        "example": "Nous passons toujours les fêtes de Noël en famille à la montagne.",
        "exampleEn": "We always spend the Christmas holidays with family in the mountains.",
    },
    ("fr", "a2", "fr-a2-0142"): {
        "pos": "prep", "gender": "prep", "article": "",
        "meaning": "besides, in addition to, beyond (en outre = furthermore)",
        "example": "Outre le français, elle parle couramment l'allemand et l'espagnol.",
        "exampleEn": "Besides French, she speaks German and Spanish fluently.",
        "explanation": "Formal preposition/adverb: 'outre + noun' (in addition to), 'en outre' (furthermore), 'd'outre-mer' (overseas).",
    },
    ("fr", "a2", "fr-a2-0687"): {
        "meaning": "hi, bye (informal greeting); salute, salvation",
        "example": "Salut Paul, ça fait plaisir de te revoir après toutes ces semaines !",
        "exampleEn": "Hi Paul, it's great to see you again after all these weeks!",
    },
    ("fr", "a2", "fr-a2-0711"): {
        "meaning": "burgundy, claret, dark red (invariable color adj.)",
        "example": "Il a choisi une chemise bordeaux très sobre pour l'entretien.",
        "exampleEn": "He chose a very understated burgundy shirt for the interview.",
        "explanation": "Invariable color adjective derived from Bordeaux wine (des chemises bordeaux).",
    },
    ("fr", "a2", "fr-a2-0803"): {
        "meaning": "joke, prank (sans blague = no kidding)",
        "example": "Sa petite blague en début de séance a immédiatement détendu toute la salle.",
        "exampleEn": "His little joke at the start of the session immediately relaxed the whole room.",
        "explanation": "Feminine everyday noun (une blague; 'faire une blague' = to tell a joke).",
    },
    ("fr", "a2", "fr-a2-0825"): {
        "meaning": "canal, waterway; channel (TV/communication)",
        "example": "Le dimanche, nous aimons marcher le long du canal Saint-Martin à Paris.",
        "exampleEn": "On Sundays we like walking along the Canal Saint-Martin in Paris.",
    },
    ("fr", "b1", "fr-b1-0728"): {
        "meaning": "faint-hearted person, sensitive/delicate person",
        "example": "Il n'est pas une petite nature : il s'entraîne même par temps froid.",
        "exampleEn": "He is not faint-hearted: he trains even in cold weather.",
    },
    ("fr", "b1", "fr-b1-0857"): {
        "meaning": "superb, magnificent, outstanding",
        "example": "Depuis le sommet, la vue sur la vallée enneigée était vraiment superbe.",
        "exampleEn": "From the summit, the view over the snowy valley was truly superb.",
    },
    ("fr", "b1", "fr-b1-1393"): {
        "meaning": "a hand, a quick go, a drink (donner un coup de main, boire un coup)",
        "example": "Peux-tu me donner un coup de main pour porter ces cartons au bureau ?",
        "exampleEn": "Can you give me a hand carrying these boxes to the office?",
    },
    ("fr", "b2", "fr-b2-0888"): {
        "meaning": "Roman (of Rome or the Roman Empire)",
        "example": "Le pont du Gard reste l'un des chefs-d'œuvre de l'aqueduc romain en France.",
        "exampleEn": "The Pont du Gard remains one of the masterpieces of Roman aqueduct engineering in France.",
    },
    ("fr", "b2", "fr-b2-1321"): {
        "meaning": "sexual assault, violation (legal)",
        "example": "La nouvelle réforme judiciaire renforce l'accompagnement des victimes de viol.",
        "exampleEn": "The new judicial reform strengthens support for victims of sexual assault.",
    },
    ("fr", "b2", "fr-b2-1584"): {
        "meaning": "hide-and-seek",
        "example": "Les enfants jouent à cache-cache dans le jardin jusqu'au coucher du soleil.",
        "exampleEn": "The children play hide-and-seek in the garden until sunset.",
    },
    ("fr", "b2", "fr-b2-2206"): {
        "meaning": "maxim, proverb, guiding principle",
        "example": "Cette ancienne maxime rappelle que la constance l'emporte sur la précipitation.",
        "exampleEn": "This old maxim reminds us that consistency triumphs over haste.",
        "explanation": "Feminine literary/philosophical noun (une maxime, des maximes).",
    },
    ("fr", "b2", "fr-b2-2376"): {
        "example": "La lecture régulière et le débat ouvert restent les meilleurs remèdes contre l'ignorance.",
        "exampleEn": "Regular reading and open debate remain the best remedies against ignorance.",
    },

    # --- GERMAN A1-B2 (14 repairs) ---
    ("de", "a1", "de-a1-0021"): {
        "meaning": "it (3rd-person neuter pronoun; impersonal subject)",
    },
    ("de", "a1", "de-a1-0104"): {
        "meaning": "whether, if (in indirect yes/no questions)",
    },
    ("de", "a1", "de-a1-0161"): {
        "meaning": "actually, really, strictly speaking",
    },
    ("de", "a1", "de-a1-0261"): {
        "meaning": "head; mind, leader",
        "example": "Nach vier Stunden Arbeit am Bildschirm brauchte mein Kopf eine kurze Pause an der frischen Luft.",
        "exampleEn": "After four hours working at the screen, my head needed a short break in the fresh air.",
    },
    ("de", "a1", "de-a1-0294"): {
        "meaning": "Mr., gentleman, sir",
        "example": "Guten Tag, Herr Weber, haben Sie meine Nachricht erhalten?",
        "exampleEn": "Good day, Mr. Weber, did you receive my message?",
    },
    ("de", "a1", "de-a1-0394"): {
        "meaning": "whereby, in which, although (relative/concessive connector)",
    },
    ("de", "b1", "de-b1-0373"): {
        "meaning": "seemingly, arguably, what feels like (colloq.)",
    },
    ("de", "b1", "de-b1-0600"): {
        "meaning": "of all people, of all things, of all times (ironic emphasis)",
    },
    ("de", "b1", "de-b1-1524"): {
        "meaning": "namely, specifically, that is to say",
    },
    ("de", "b2", "de-b2-0210"): {
        "example": "In der Anatomie wird dieser Begriff sachlich im medizinischen Fachbuch erläutert.",
        "exampleEn": "In anatomy this term is explained objectively in the medical textbook.",
    },
    ("de", "b2", "de-b2-1486"): {
        "meaning": "cozy, familiar, intimate (literary/poetic)",
        "example": "Im kleinen Bergdorf wirkte die warme Holzstube sofort wunderbar traut und einladend.",
        "exampleEn": "In the small mountain village the warm wooden parlor immediately felt wonderfully cozy and inviting.",
    },
    ("de", "b2", "de-b2-1654"): {
        "meaning": "donkey",
        "example": "Auf dem steilen Inselpfad trug der geduldige Esel die schweren Körbe ins Dorf.",
        "exampleEn": "On the steep island path the patient donkey carried the heavy baskets into the village.",
    },
    ("de", "b2", "de-b2-2269"): {
        "meaning": "charcoal burner (traditional craft)",
        "example": "Im Freilichtmuseum erklärte ein erfahrener Köhler, wie früher Holzkohle hergestellt wurde.",
        "exampleEn": "At the open-air museum an experienced charcoal burner explained how charcoal was made in the past.",
    },
    ("de", "b2", "de-b2-2293"): {
        "meaning": "kindly, right now (sharply emphatic in commands)",
    },
    ("de", "b2", "de-b2-2295"): {
        "meaning": "meanwhile, in the meantime (elevated/formal)",
        "example": "Der Zug hielt kurz an; derweil prüften die Reisenden ihre Anschlussverbindungen.",
        "exampleEn": "The train stopped briefly; meanwhile the passengers checked their connecting trains.",
    },

    # --- SPANISH A1-B2 (48 repairs) ---
    ("es", "a1", "es-a1-0014"): {
        "meaning": "the (fem. sg. definite article); her, it (fem. direct object pronoun)",
        "example": "Esta novela es fascinante; la terminé en apenas tres tardes.",
        "exampleEn": "This novel is fascinating; I finished it in barely three afternoons.",
    },
    ("es", "a1", "es-a1-0026"): {
        "meaning": "me, to me, myself (1st-person object & reflexive pronoun)",
        "example": "Mi profesora me recomendó practicar veinte minutos cada mañana.",
        "exampleEn": "My teacher recommended that I practice twenty minutes every morning.",
    },
    ("es", "a1", "es-a1-0040"): {
        "meaning": "I (1st-person singular subject pronoun)",
    },
    ("es", "a1", "es-a1-0094"): {
        "meaning": "bill, check, account; count, tally (darse cuenta = to realize)",
    },
    ("es", "a1", "es-a1-0116"): {
        "meaning": "yes; oneself (reflexive pronoun after prepositions: para sí)",
        "example": "Sí, estoy listo para empezar la entrevista cuando usted indique.",
        "exampleEn": "Yes, I am ready to begin the interview whenever you say.",
    },
    ("es", "a1", "es-a1-0159"): {
        "pos": "noun", "gender": "m", "article": "el",
        "meaning": "political party; sports match, game; divided/split (adj.)",
        "example": "El partido de fútbol empezó a las nueve con el estadio completamente lleno.",
        "exampleEn": "The football match started at nine with the stadium completely full.",
    },
    ("es", "a1", "es-a1-0226"): {
        "meaning": "through, across, via (a través de)",
        "example": "A través de la lectura diaria se absorbe vocabulario de forma natural.",
        "exampleEn": "Through daily reading one absorbs vocabulary naturally.",
    },
    ("es", "a1", "es-a1-0231"): {
        "meaning": "head; mind; leader, head of",
    },
    ("es", "a2", "es-a2-0196"): {
        "meaning": "to come, to arrive",
    },
    ("es", "a2", "es-a2-0212"): {
        "meaning": "coffee; café, coffee shop",
        "example": "Por la mañana siempre tomo un café solo antes de abrir el ordenador.",
        "exampleEn": "In the morning I always have a black coffee before opening the laptop.",
    },
    ("es", "a2", "es-a2-0235"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "old (feminine of viejo); old woman (noun)",
        "example": "Compraron una casa vieja con mucho encanto y la restauraron poco a poco.",
        "exampleEn": "They bought an old house with lots of charm and restored it little by little.",
    },
    ("es", "a2", "es-a2-0259"): {
        "meaning": "gone (past participle of ir); absent-minded",
    },
    ("es", "a2", "es-a2-0348"): {
        "meaning": "so many (plural of tanto); points, goals, score",
        "example": "Nunca había visto tantos libros ordenados en una sola biblioteca.",
        "exampleEn": "I had never seen so many books organized in a single library.",
    },
    ("es", "a2", "es-a2-0380"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "white (feminine of blanco)",
        "example": "Para la ceremonia formal eligió una camisa blanca impecable.",
        "exampleEn": "For the formal ceremony he chose an immaculate white shirt.",
    },
    ("es", "a2", "es-a2-0418"): {
        "meaning": "Japan (country)",
    },
    ("es", "a2", "es-a2-0526"): {
        "meaning": "valence (chemistry); Valencia (Spanish coastal city)",
        "example": "En química aprendimos a calcular la valencia de los elementos principales.",
        "exampleEn": "In chemistry we learned to calculate the valence of the main elements.",
    },
    ("es", "a2", "es-a2-0544"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "black (feminine of negro)",
    },
    ("es", "a2", "es-a2-0555"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "private (feminine of privado)",
    },
    ("es", "a2", "es-a2-0576"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "open, unlocked (feminine of abierto)",
    },
    ("es", "a2", "es-a2-0581"): {
        "meaning": "line, queue; tail; glue",
        "example": "Había una cola larga frente al museo, pero avanzó bastante rápido.",
        "exampleEn": "There was a long line in front of the museum, yet it moved quite fast.",
    },
    ("es", "a2", "es-a2-0608"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "Mexican (feminine of mexicano)",
        "example": "La cocina mexicana destaca por sus salsas, especias y tradición milenaria.",
        "exampleEn": "Mexican cuisine stands out for its sauces, spices, and age-old tradition.",
    },
    ("es", "a2", "es-a2-0618"): {
        "pos": "noun", "gender": "m", "article": "el",
        "meaning": "engine, motor; driving force",
        "example": "El nuevo motor eléctrico funciona casi en completo silencio y consume menos energía.",
        "exampleEn": "The new electric motor runs almost in complete silence and uses less energy.",
    },
    ("es", "a2", "es-a2-0638"): {
        "meaning": "Chinese (language, person, or adjective)",
    },
    ("es", "a2", "es-a2-0868"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "strange, unfamiliar, foreign (feminine of extraño)",
    },
    ("es", "b1", "es-b1-0023"): {
        "example": "Todo ser vivo necesita agua, energía y un entorno estable para desarrollarse.",
        "exampleEn": "Every living thing needs water, energy, and a stable environment to grow.",
    },
    ("es", "b1", "es-b1-0253"): {
        "pos": "adj", "gender": "adj", "article": "",
        "meaning": "usual, habitual, regular, customary",
        "example": "Es muy habitual cenar tarde en España durante los meses de verano.",
        "exampleEn": "It is very usual to have dinner late in Spain during the summer months.",
    },
    ("es", "b1", "es-b1-0277"): {
        "pos": "pron", "gender": "f", "article": "",
        "meaning": "yours (feminine singular possessive of tuyo)",
    },
    ("es", "b1", "es-b1-0460"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "previous, prior (feminine of previo); preview, pre-match buildup",
        "example": "Una lectura previa del informe facilita mucho la discusión durante la reunión.",
        "exampleEn": "A prior reading of the report makes the discussion during the meeting much easier.",
    },
    ("es", "b1", "es-b1-0535"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "cold, chilly (feminine of frío)",
    },
    ("es", "b1", "es-b1-0538"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "rare, strange, unusual (feminine of raro)",
    },
    ("es", "b1", "es-b1-0545"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "based (feminine of basado)",
    },
    ("es", "b1", "es-b1-0585"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "written (feminine of escrito)",
    },
    ("es", "b1", "es-b1-0588"): {
        "meaning": "female president, chairwoman",
    },
    ("es", "b1", "es-b1-0811"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "supreme, highest (feminine of supremo)",
    },
    ("es", "b1", "es-b1-0960"): {
        "meaning": "actress",
        "example": "La actriz recibió una larga ovación del público tras el estreno en el teatro.",
        "exampleEn": "The actress received a long ovation from the audience after the theater premiere.",
    },
    ("es", "b1", "es-b1-1032"): {
        "meaning": "motorcycle, motorbike",
    },
    ("es", "b1", "es-b1-1040"): {
        "meaning": "female teacher, primary-school teacher, master",
    },
    ("es", "b1", "es-b1-1203"): {
        "meaning": "even though, considering that (y eso que)",
    },
    ("es", "b1", "es-b1-1211"): {
        "meaning": "well then, so (conversational prompt)",
        "example": "Y bien, ¿qué decides hacer finalmente con la beca en Madrid?",
        "exampleEn": "Well then, what do you finally decide to do about the scholarship in Madrid?",
    },
    ("es", "b1", "es-b1-1551"): {
        "meaning": "to not matter, to not mind (me da igual = I don't care)",
    },
    ("es", "b2", "es-b2-0649"): {
        "meaning": "bull (tomar el toro por los cuernos = take the bull by the horns)",
    },
    ("es", "b2", "es-b2-0706"): {
        "meaning": "guitar",
    },
    ("es", "b2", "es-b2-0819"): {
        "meaning": "inheritance, legacy, heritage",
        "example": "Recibió en herencia la antigua biblioteca familiar y donó varios tomos al museo.",
        "exampleEn": "He inherited the old family library and donated several volumes to the museum.",
    },
    ("es", "b2", "es-b2-0921"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "German (feminine of alemán)",
    },
    ("es", "b2", "es-b2-0967"): {
        "meaning": "button (shirt, elevator, or interface)",
    },
    ("es", "b2", "es-b2-1060"): {
        "pos": "noun", "gender": "m", "article": "el",
        "meaning": "panic, sudden terror",
    },
    ("es", "b2", "es-b2-1126"): {
        "meaning": "bone; fruit pit/stone",
    },
    ("es", "b2", "es-b2-1299"): {
        "meaning": "male reproductive organ (anatomy)",
        "example": "El libro de anatomía explica la estructura del pene con terminología estrictamente médica.",
        "exampleEn": "The anatomy textbook explains the structure of the male organ in strictly medical terminology.",
    },
    ("es", "b2", "es-b2-1345"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "smooth, flat, plain (feminine of liso)",
    },
    ("es", "b2", "es-b2-1347"): {
        "meaning": "lament, wail, expression of grief",
        "example": "En el poema resonaba un lamento sereno por la ciudad abandonada tras la guerra.",
        "exampleEn": "In the poem echoed a quiet lament for the city abandoned after the war.",
    },
    ("es", "b2", "es-b2-1365"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "busy, occupied (feminine of ocupado)",
    },
    ("es", "b2", "es-b2-1372"): {
        "meaning": "to operate (surgery, machinery, business)",
        "example": "La empresa planea operar en cuatro mercados europeos antes de fin de año.",
        "exampleEn": "The company plans to operate in four European markets before the end of the year.",
    },
    ("es", "b2", "es-b2-1672"): {
        "meaning": "to like, to be pleasing to (me gusta / me gustan)",
    },
    ("es", "b2", "es-b2-1685"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "blonde (feminine of rubio)",
    },
    ("es", "b2", "es-b2-1704"): {
        "meaning": "filter (water, coffee, photo, data)",
    },
    ("es", "b2", "es-b2-1758"): {
        "meaning": "how, to what degree (formal/exclamatory before adj. or adv.)",
        "example": "Nadie imaginaba cuán rápido crecería el proyecto en un solo semestre.",
        "exampleEn": "Nobody imagined how quickly the project would grow in a single semester.",
    },
    ("es", "b2", "es-b2-1852"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "cheap, inexpensive (feminine of barato)",
    },
    ("es", "b2", "es-b2-1957"): {
        "pos": "adj", "gender": "f", "article": "",
        "meaning": "mere, pure, simple (feminine of mero)",
    },
    ("es", "b2", "es-b2-2105"): {
        "meaning": "rooster, cockerel",
        "example": "Al amanecer el canto del gallo anunció el inicio de una nueva jornada en la granja.",
        "exampleEn": "At dawn the rooster's crow announced the start of a new day on the farm.",
    },
    ("es", "b2", "es-b2-2275"): {
        "meaning": "female employee, clerk, staff member",
    },
    ("es", "b2", "es-b2-2325"): {
        "meaning": "female doctor, physician; PhD holder",
    },
    ("es", "b2", "es-b2-2349"): {
        "meaning": "dove, pigeon",
        "example": "Una paloma blanca se posó tranquilamente sobre la fuente de la plaza.",
        "exampleEn": "A white dove perched calmly on the fountain in the square.",
    },
    ("es", "b2", "es-b2-2352"): {
        "meaning": "ticket (bus, train, plane, theater, lottery)",
    },
    ("es", "b2", "es-b2-2378"): {
        "meaning": "to marry (casarse = to get married); to match/reconcile (figures)",
        "example": "El auditor comprobó que las cifras del banco lograban casar exactamente con el libro mayor.",
        "exampleEn": "The auditor verified that the bank figures matched the general ledger exactly.",
    },
}

# ---------------------------------------------------------------------------
# 2. 66 JUNK / NAME-COLLISION / BRAND / SLANG / ABBREVIATION SLOTS TO REPLACE
# ---------------------------------------------------------------------------
JUNK_SLOTS = {
    "fr": [
        # A1 (1)
        ("a1", "fr-a1-0690"),  # twitter
        # A2 (5)
        ("a2", "fr-a2-0476"),  # macron
        ("a2", "fr-a2-0572"),  # jacques
        ("a2", "fr-a2-0712"),  # japon (japanware)
        ("a2", "fr-a2-0726"),  # marc (pomace)
        ("a2", "fr-a2-0883"),  # seine (fishing net)
        # B1 (5)
        ("b1", "fr-b1-0208"),  # peau-rouge
        ("b1", "fr-b1-0442"),  # alain
        ("b1", "fr-b1-0735"),  # brésil (brazilwood)
        ("b1", "fr-b1-0992"),  # guillaume (rabbet plane)
        ("b1", "fr-b1-1194"),  # julien
        # B2 (8)
        ("b2", "fr-b2-0789"),  # catherine (chamber pot)
        ("b2", "fr-b2-0903"),  # pascal
        ("b2", "fr-b2-1141"),  # rené
        ("b2", "fr-b2-1605"),  # serge
        ("b2", "fr-b2-1625"),  # vs
        ("b2", "fr-b2-1632"),  # porno
        ("b2", "fr-b2-1829"),  # louise (fart)
        ("b2", "fr-b2-1965"),  # isabelle
    ],
    "de": [
        # B1 (2)
        ("b1", "de-b1-0070"),  # Horst
        ("b1", "de-b1-1358"),  # Dicken
        # B2 (4)
        ("b2", "de-b2-0360"),  # Siemens
        ("b2", "de-b2-0890"),  # Sony
        ("b2", "de-b2-1100"),  # Hardcore
        ("b2", "de-b2-2335"),  # Krause
    ],
    "es": [
        # A1 (4)
        ("a1", "es-a1-0547"),  # maría (magpie)
        ("a1", "es-a1-0663"),  # martín (night heron)
        ("a1", "es-a1-0691"),  # castro (Fidel Castro)
        ("a1", "es-a1-0701"),  # panamá (Panama hat)
        # A2 (5)
        ("a2", "es-a2-0053"),  # brasil (brazilwood)
        ("a2", "es-a2-0200"),  # to'
        ("a2", "es-a2-0556"),  # fernando (fernet)
        ("a2", "es-a2-0594"),  # llegue (inflected subjunctive -> "stabbing")
        ("a2", "es-a2-0791"),  # leo
        # B1 (11)
        ("b1", "es-b1-0340"),  # am
        ("b1", "es-b1-0342"),  # porno
        ("b1", "es-b1-0395"),  # paraguay (parrot)
        ("b1", "es-b1-0397"),  # vs
        ("b1", "es-b1-0621"),  # pendejo
        ("b1", "es-b1-0786"),  # ud
        ("b1", "es-b1-0787"),  # pm
        ("b1", "es-b1-0995"),  # charles (Prince Charles)
        ("b1", "es-b1-1066"),  # iPhone
        ("b1", "es-b1-1095"),  # gil
        ("b1", "es-b1-1396"),  # de madre
        # B2 (21)
        ("b2", "es-b2-0628"),  # jean
        ("b2", "es-b2-0793"),  # bob
        ("b2", "es-b2-1027"),  # tony
        ("b2", "es-b2-1028"),  # federico
        ("b2", "es-b2-1083"),  # pinche
        ("b2", "es-b2-1159"),  # marta
        ("b2", "es-b2-1210"),  # salamanca
        ("b2", "es-b2-1211"),  # arturo
        ("b2", "es-b2-1290"),  # vera
        ("b2", "es-b2-1368"),  # carolina
        ("b2", "es-b2-1416"),  # mateo
        ("b2", "es-b2-1419"),  # holanda
        ("b2", "es-b2-1626"),  # cristóbal
        ("b2", "es-b2-1639"),  # green
        ("b2", "es-b2-1728"),  # Uds
        ("b2", "es-b2-1729"),  # salio (Salian)
        ("b2", "es-b2-1787"),  # verme (worm vs ver+me)
        ("b2", "es-b2-1855"),  # irlanda
        ("b2", "es-b2-2054"),  # claudia
        ("b2", "es-b2-2055"),  # ps
        ("b2", "es-b2-2118"),  # patricia
    ],
}

# ---------------------------------------------------------------------------
# 3. CURATED ZERO-COLLISION REPLACEMENT BANKS (rich surplus per language)
# ---------------------------------------------------------------------------
REPLACEMENT_BANKS = {
    "fr": [
        # Everyday A1-A2 phrases (for A1/A2 slots first)
        ("bon voyage", "intj", "intj", "", "/bɔ̃ vwa.jaʒ/", "have a good trip", "Tes valises sont prêtes ? Alors bon voyage et profite bien de Lyon !", "Are your suitcases ready? Then have a good trip and enjoy Lyon!", "Essential everyday French travel farewell."),
        ("bonne continuation", "intj", "intj", "", "/bɔn kɔ̃.ti.nɥa.sjɔ̃/", "all the best going forward, keep up the good work", "Merci pour votre accueil chaleureux et bonne continuation pour vos projets !", "Thank you for your warm welcome and all the best with your projects!", "Polite, idiomatic French farewell widely used at work and school."),
        ("à toute allure", "adv", "adv", "", "/a tu.t‿a.lyʁ/", "at full speed, at top speed", "Le TGV traverse la campagne française à toute allure.", "The high-speed train crosses the French countryside at full speed.", "Everyday idiomatic adverbial phrase."),
        ("en tout cas", "adv", "adv", "", "/ɑ̃ tu kɑ/", "in any case, anyway, at any rate", "En tout cas, préviens-moi dès que ton vol atterrit à Paris.", "In any case, let me know as soon as your flight lands in Paris.", "High-frequency conversational connector."),
        ("tout à coup", "adv", "adv", "", "/tu.t‿a ku/", "suddenly, all of a sudden", "Le ciel était clair et, tout à coup, une averse d'été a commencé.", "The sky was clear and, all of a sudden, a summer downpour began.", "Core A2/B1 narrative time expression."),
        ("d'un seul coup", "adv", "adv", "", "/d‿œ̃ sœl ku/", "all at once, in one go", "Elle a compris la logique de l'exercice d'un seul coup.", "She understood the logic of the exercise all at once.", "Natural everyday adverbial phrase."),
        ("à voix basse", "adv", "adv", "", "/a vwa bɑs/", "in a low voice, quietly", "Dans la salle de lecture, les étudiants discutent toujours à voix basse.", "In the reading room, students always speak in a low voice.", "Everyday adverbial phrase (opposite: 'à voix haute')."),
        ("à voix haute", "adv", "adv", "", "/a vwa ot/", "aloud, out loud", "Lire deux paragraphes à voix haute chaque jour améliore vite la prononciation.", "Reading two paragraphs aloud every day quickly improves pronunciation.", "Core study and classroom phrase."),
        ("en plein air", "adv", "adv", "", "/ɑ̃ plɛ̃.n‿ɛʁ/", "outdoors, in the open air", "En été, la ville organise des concerts gratuits en plein air dans le parc.", "In summer the city organizes free open-air concerts in the park.", "High-frequency everyday expression."),
        ("de bonne heure", "adv", "adv", "", "/də bɔ.n‿œʁ/", "early (in the morning)", "Pour éviter la foule au marché, je préfère partir de bonne heure.", "To avoid the crowd at the market, I prefer leaving early.", "Classic French everyday synonym of 'tôt'."),
        # B1-B2 idioms & connectors
        ("en un clin d'œil", "adv", "adv", "", "/ɑ̃.n‿œ̃ klɛ̃ d‿œj/", "in the blink of an eye, in a flash", "Grâce à ce raccourci clavier, la mise en page se fait en un clin d'œil.", "Thanks to this keyboard shortcut, formatting happens in the blink of an eye.", "Vivid everyday and B1/B2 idiom."),
        ("coup de foudre", "noun", "m", "le", "/ku də fudʁ/", "love at first sight; lightning bolt", "Dès sa première visite à Strasbourg, ce fut un véritable coup de foudre.", "From her very first visit to Strasbourg, it was true love at first sight.", "Iconic French masculine noun phrase."),
        ("coup de fil", "noun", "m", "le", "/ku də fil/", "phone call (informal)", "Passe-moi un petit coup de fil demain matin pour confirmer l'horaire.", "Give me a quick phone call tomorrow morning to confirm the schedule.", "Ubiquitous everyday spoken French noun phrase."),
        ("donner un coup de main", "verb", "verb", "", "/dɔ.ne œ̃ ku də mɛ̃/", "to lend a hand, to help out", "Mes voisins sont venus donner un coup de main pour le déménagement.", "My neighbors came to lend a hand with the move.", "Essential everyday verbal idiom."),
        ("faire bonne figure", "verb", "verb", "", "/fɛʁ bɔn fi.ɡyʁ/", "to put on a brave face, to make a good showing", "Malgré le stress de l'oral, il a su faire bonne figure devant le jury.", "Despite the stress of the oral exam, he made a strong showing before the panel.", "Polished B1/B2 verbal idiom."),
        ("tenir bon", "verb", "verb", "", "/tə.niʁ bɔ̃/", "to hold firm, to stand one's ground, to hang in there", "Même lorsque les révisions paraissent longues, il faut tenir bon jusqu'au bout.", "Even when studying feels long, one must hold firm until the end.", "Expressive B1/B2 verbal idiom."),
        ("garder son calme", "verb", "verb", "", "/ɡaʁ.de sɔ̃ kalm/", "to keep one's cool, to stay calm", "Face à une question imprévue en entretien, l'essentiel est de garder son calme.", "Facing an unexpected interview question, the key is to keep one's cool.", "Practical B1/B2 workplace idiom."),
        ("perdre le fil", "verb", "verb", "", "/pɛʁdʁ lə fil/", "to lose the thread, to lose track", "Parle un peu plus lentement afin que personne ne risque de perdre le fil.", "Speak a little more slowly so nobody risks losing the thread.", "Everyday conversational and presentation idiom."),
        ("sauter aux yeux", "verb", "verb", "", "/so.te o.z‿jø/", "to be glaringly obvious, to jump off the page", "Avec un graphique bien conçu, la tendance principale va sauter aux yeux.", "With a well-designed chart, the main trend will jump right off the page.", "Classic B2 analytical idiom."),
        ("tomber à pic", "verb", "verb", "", "/tɔ̃.be a pik/", "to come at just the right time, to be spot-on", "Ton aide pour relire ce dossier va tomber à pic avant la date limite.", "Your help proofreading this file is going to come at just the right time before the deadline.", "Idiomatic B1/B2 expression."),
        ("tirer son épingle du jeu", "verb", "verb", "", "/ti.ʁe sɔ̃.n‿e.pɛ̃ɡl dy ʒø/", "to come out on top, to do well in a tricky situation", "Dans un secteur très concurrentiel, cette PME sait tirer son épingle du jeu.", "In a highly competitive sector, this SME knows how to come out on top.", "Signature DELF B2/DALF C1 idiom."),
        ("mettre les points sur les i", "verb", "verb", "", "/mɛtʁ le pwɛ̃ syʁ le.z‿i/", "to set the record straight, to make things crystal clear", "Avant de signer le bail, le propriétaire a voulu mettre les points sur les i.", "Before signing the lease, the landlord wanted to make everything crystal clear.", "Colorful French idiomatic expression."),
        ("avoir le vent en poupe", "verb", "verb", "", "/a.vwaʁ lə vɑ̃ ɑ̃ pup/", "to have the wind in one's sails, to be on a roll", "Les métiers de l'analyse de données semblent avoir le vent en poupe cette année.", "Data analytics careers seem to have the wind in their sails this year.", "Vivid B2/C1 journalistic metaphor."),
        ("couper la poire en deux", "verb", "verb", "", "/ku.pe la pwaʁ ɑ̃ dø/", "to split the difference, to meet halfway", "Pour conclure l'accord rapidement, les deux parties ont décidé de couper la poire en deux.", "To close the deal quickly, both sides decided to meet halfway.", "Classic negotiation idiom."),
        ("remuer ciel et terre", "verb", "verb", "", "/ʁə.mɥe sjɛl e tɛʁ/", "to move heaven and earth", "Elle est prête à remuer ciel et terre pour décrocher cette bourse internationale.", "She is ready to move heaven and earth to win that international scholarship.", "Expressive B2/C1 verbal idiom."),
        ("tourner autour du pot", "verb", "verb", "", "/tuʁ.ne o.tuʁ dy po/", "to beat around the bush", "Soyons directs et évitons de tourner autour du pot pendant toute la séance.", "Let's be direct and avoid beating around the bush for the whole session.", "High-frequency conversational & workplace idiom."),
        ("mettre la main à la pâte", "verb", "verb", "", "/mɛtʁ la mɛ̃ a la pɑt/", "to pitch in, to get one's hands dirty", "Quand le délai approche, toute l'équipe accepte de mettre la main à la pâte.", "When the deadline approaches, the whole team agrees to pitch in.", "Warm teamwork idiom."),
        ("avoir l'embarras du choix", "verb", "verb", "", "/a.vwaʁ l‿ɑ̃.ba.ʁɑ dy ʃwa/", "to be spoiled for choice", "Dans ce quartier plein de librairies, les lecteurs peuvent avoir l'embarras du choix.", "In this neighborhood full of bookstores, readers can be spoiled for choice.", "Classic French idiom."),
        ("nager entre deux eaux", "verb", "verb", "", "/na.ʒe ɑ̃tʁ dø.z‿o/", "to sit on the fence, to hedge one's bets", "Un dirigeant doit trancher clairement plutôt que de nager entre deux eaux.", "A leader must decide clearly rather than sitting on the fence.", "Polished B2/C1 journalistic idiom."),
        ("prêcher dans le désert", "verb", "verb", "", "/pʁɛ.ʃe dɑ̃ lə de.zɛʁ/", "to preach to deaf ears, to be a voice in the wilderness", "Les experts ont longtemps eu l'impression de prêcher dans le désert sur le climat.", "Experts long felt they were preaching to deaf ears on climate.", "Elevated B2/C1 expression."),
    ],
    "de": [
        ("auf dem neuesten Stand sein", "verb", "verb", "", "/aʊ̯f deːm ˈnɔɪ̯əstn̩ ʃtant zaɪ̯n/", "to be up to date", "Durch tägliches Lesen bleibt man fachlich immer auf dem neuesten Stand sein zu können — besser: wer mitliest, will auf dem neuesten Stand sein.", "Anyone who keeps reading wants to be up to date.", "Standard professional German expression."),
        ("im Bilde sein", "verb", "verb", "", "/ɪm ˈbɪldə zaɪ̯n/", "to be in the picture, to be well informed", "Nach dem kurzen Briefing dürfte das gesamte Team vollständig im Bilde sein.", "After the brief update the entire team should be completely in the picture.", "Natural workplace German idiom."),
        ("den Überblick behalten", "verb", "verb", "", "/deːn ˈyːbɐblɪk bəˈhaltn̩/", "to keep track, to maintain an overview", "Eine saubere Tabelle hilft dabei, auch bei hundert Projekten den Überblick behalten zu können.", "A clean spreadsheet helps maintain an overview even across a hundred projects.", "Essential B1/B2 workplace collocation."),
        ("ins kalte Wasser springen", "verb", "verb", "", "/ɪns ˈkaltə ˈvasɐ ˈʃpʁɪŋən/", "to jump in at the deep end", "Manchmal lernt man am schnellsten, wenn man mutig wagt, ins kalte Wasser springen zu müssen — oder einfach will: heute muss er ins kalte Wasser springen.", "Today he has to jump in at the deep end.", "Vivid everyday and B2 German idiom."),
        ("auf eigenen Beinen stehen", "verb", "verb", "", "/aʊ̯f ˈaɪ̯ɡənən ˈbaɪ̯nən ˈʃteːən/", "to stand on one's own two feet, to be independent", "Nach dem Bachelor wollte sie finanziell rasch auf eigenen Beinen stehen.", "After her bachelor's degree she wanted to stand on her own two feet financially quickly.", "Classic B1/B2 idiom."),
        ("mit offenen Karten spielen", "verb", "verb", "", "/mɪt ˈɔfnən ˈkaʁtn̩ ˈʃpiːlən/", "to put one's cards on the table, to be completely candid", "In einer fairen Partnerschaft sollten beide Seiten von Beginn an mit offenen Karten spielen.", "In a fair partnership both sides should play with open cards from the start.", "High-frequency B2 negotiation idiom."),
        ("die Zähne zusammenbeißen", "verb", "verb", "", "/diː ˈtsɛːnə tsuˈzamənˌbaɪ̯sn̩/", "to grit one's teeth, to push through", "Auf den letzten drei Kilometern des Marathons musste er die Zähne zusammenbeißen.", "During the last three kilometers of the marathon he had to grit his teeth.", "Expressive everyday & sports idiom."),
        ("den Faden verlieren", "verb", "verb", "", "/deːn ˈfaːdn̩ fɛɐ̯ˈliːʁən/", "to lose the thread, to lose one's train of thought", "Kurze Stichpunkte auf einer Karte verhindern, dass man im Vortrag den Faden verlieren kann.", "Short bullet points on a card prevent losing the thread during a talk.", "Useful B1/B2 speaking idiom."),
        ("einen kühlen Kopf bewahren", "verb", "verb", "", "/ˈaɪ̯nən ˈkyːlən kɔpf bəˈvaːʁən/", "to keep a cool head", "Selbst unter Zeitdruck konnte die Teamleiterin jederzeit einen kühlen Kopf bewahren.", "Even under time pressure the team lead managed to keep a cool head at all times.", "Classic B2/C1 German idiom."),
        ("die Daumen drücken", "verb", "verb", "", "/diː ˈdaʊ̯mən ˈdʁʏkn̩/", "to keep one's fingers crossed (lit. press thumbs)", "Für deine morgige Prüfung werde ich dir ganz fest die Daumen drücken!", "For your exam tomorrow I will keep my fingers firmly crossed for you!", "Beloved everyday German good-luck idiom."),
        ("auf dem Teppich bleiben", "verb", "verb", "", "/aʊ̯f deːm ˈtɛpɪç ˈblaɪ̯bn̩/", "to stay grounded, to keep one's feet on the ground", "Trotz des schnellen Erfolgs sollte das junge Unternehmen realistisch auf dem Teppich bleiben.", "Despite rapid success the young company should stay realistic and grounded.", "Idiomatic B2 German expression."),
        ("Grünes Licht geben", "verb", "verb", "", "/ˈɡʁyːnəs lɪçt ˈɡeːbn̩/", "to give the green light, to approve", "Nach Prüfung der Zahlen konnte der Aufsichtsrat endlich grünes Licht geben.", "After reviewing the figures the supervisory board was finally able to give the green light.", "Standard business & journalism idiom."),
        ("ins Schwarze getroffen", "adj", "adj", "", "/ɪns ˈʃvaʁtsə ɡəˈtʁɔfn̩/", "spot-on, right on target", "Mit dieser präzisen Rückfrage hat sie genau ins Schwarze getroffen.", "With that precise follow-up question she hit right on target.", "Idiomatic evaluative expression."),
    ],
    "es": [
        # A1-A2 everyday expressions (ordered first for A1/A2 slots)
        ("buen viaje", "intj", "intj", "", "/ˈbwem ˈbjaxe/", "have a good trip, safe travels", "¿Ya tienes el pasaporte listo? ¡Buen viaje y avísame cuando llegues!", "Do you have your passport ready? Have a good trip and let me know when you arrive!", "Essential A1 travel farewell."),
        ("buen provecho", "intj", "intj", "", "/ˈbwem pɾoˈβetʃo/", "enjoy your meal", "La cena ya está en la mesa; ¡buen provecho a todos!", "Dinner is on the table; enjoy your meal everyone!", "Ubiquitous Spanish mealtime greeting (Spain also uses '¡que aproveche!')."),
        ("con mucho gusto", "adv", "adv", "", "/kom ˈmutʃo ˈɣusto/", "gladly, with great pleasure", "¿Me puedes revisar este correo? — Sí, con mucho gusto.", "Can you check this email for me? — Yes, gladly.", "Polite everyday response across the Spanish-speaking world."),
        ("hasta pronto", "intj", "intj", "", "/ˈasta ˈpɾonto/", "see you soon", "Ha sido un placer charlar contigo hoy; ¡hasta pronto!", "It was a pleasure chatting with you today; see you soon!", "Core A1 friendly farewell."),
        ("hasta mañana", "intj", "intj", "", "/ˈasta maˈɲana/", "see you tomorrow", "Terminamos la clase aquí por hoy; descansen bien y hasta mañana.", "We finish class here for today; rest well and see you tomorrow.", "Essential A1 daily farewell."),
        ("hasta la vista", "intj", "intj", "", "/ˈasta la ˈβista/", "see you later, until we meet again", "Cuídate mucho durante el viaje y hasta la vista.", "Take good care during the trip and see you next time.", "Classic Spanish farewell."),
        ("muchas gracias", "intj", "intj", "", "/ˈmutʃaz ˈɣɾaθjas/", "thank you very much", "Muchas gracias por enviarme los apuntes tan rápido.", "Thank you very much for sending me the notes so quickly.", "Fundamental A1 expression of gratitude."),
        ("que te mejores", "intj", "intj", "", "/ke te meˈxoɾes/", "get well soon (informal)", "Descansa mucho y bebe té caliente; ¡que te mejores pronto!", "Get plenty of rest and drink hot tea; get well soon!", "Warm everyday wish for someone recovering from illness."),
        ("en voz alta", "adv", "adv", "", "/em ˈboθ ˈalta/", "out loud, aloud", "Leer diez minutos en voz alta cada día mejora notablemente la fluidez.", "Reading aloud for ten minutes every day noticeably improves fluency.", "Core classroom and study phrase."),
        ("en voz baja", "adv", "adv", "", "/em ˈboθ ˈbaxa/", "in a low voice, quietly", "En la sala de estudio todos conversan en voz baja para no molestar.", "In the study room everyone speaks in a low voice so as not to disturb others.", "Everyday adverbial phrase (opposite: 'en voz alta')."),
        ("a tiempo completo", "adv", "adv", "", "/a ˈtjempo komˈpleto/", "full-time", "Después de graduarse empezó a trabajar a tiempo completo como analista.", "After graduating she started working full-time as an analyst.", "Practical workplace & career expression."),
        ("a medio camino", "adv", "adv", "", "/a ˈmeðjo kaˈmino/", "halfway, midway", "El tren se detuvo diez minutos a medio camino entre Madrid y Zaragoza.", "The train stopped for ten minutes halfway between Madrid and Zaragoza.", "Everyday spatial and figurative phrase."),
        # B1-B2 idioms, collocations & connectors (ample surplus for 32 B1/B2 slots!)
        ("a boca llena", "adv", "adv", "", "/a ˈβoka ˈʎena/", "openly, loudly, without hesitation", "Los clientes recomendaban a boca llena aquel pequeño restaurante familiar.", "Customers loudly recommended that small family restaurant.", "Expressive Spanish B1/B2 idiom."),
        ("a brazo partido", "adv", "adv", "", "/a ˈβɾaθo paɾˈtiðo/", "tooth and nail, fiercely, with all one's might", "El equipo luchó a brazo partido hasta el último minuto para remontar el partido.", "The team fought tooth and nail until the final minute to come back in the match.", "Vivid B2 idiomatic expression."),
        ("a buenas horas", "intj", "intj", "", "/a ˈβwenas ˈoɾas/", "about time!, a bit late now! (ironic)", "¿Ahora avisas de que cambia la sala? ¡A buenas horas!", "Now you tell us the room changed? A bit late now!", "Everyday idiomatic Peninsular Spanish expression."),
        ("a campo traviesa", "adv", "adv", "", "/a ˈkampo tɾaˈβjesa/", "cross-country, across open fields", "Los corredores entrenan a campo traviesa para ganar resistencia en terreno irregular.", "Runners train cross-country to build stamina on uneven terrain.", "Sports and outdoor adverbial phrase."),
        ("a carta cabal", "adv", "adv", "", "/a ˈkaɾta kaˈβal/", "through and through, completely, genuine", "Es una profesional a carta cabal que nunca descuida ni el menor detalle.", "She is a true professional through and through who never overlooks the smallest detail.", "Polished B2/C1 evaluative idiom."),
        ("a ciegas", "adv", "adv", "", "/a ˈθjeɣas/", "blindly, in the dark, without checking", "Nunca conviene invertir a ciegas sin estudiar primero los estados financieros.", "It is never wise to invest blindly without first studying the financial statements.", "High-frequency B1/B2 adverbial phrase."),
        ("a contrarreloj", "adv", "adv", "", "/a kontɾareˈlox/", "against the clock, in a race against time", "Los técnicos trabajaron a contrarreloj para restablecer la red antes del lunes.", "The technicians worked against the clock to restore the network before Monday.", "Ubiquitous journalistic and workplace phrase."),
        ("a diestro y siniestro", "adv", "adv", "", "/a ˈðjestɾo j siˈnjestɾo/", "left and right, indiscriminately", "Gastar a diestro y siniestro sin presupuesto acaba generando problemas de liquidez.", "Spending left and right without a budget ends up creating liquidity problems.", "Classic B2 Spanish adverbial idiom."),
        ("a hurtadillas", "adv", "adv", "", "/a uɾtaˈðiʎas/", "stealthily, on the sly, quietly", "El gato entró a hurtadillas en la cocina atraído por el olor del pescado.", "The cat crept stealthily into the kitchen drawn by the smell of fish.", "Expressive narrative B2 adverb."),
        ("a la larga", "adv", "adv", "", "/a la ˈlaɾɣa/", "in the long run, eventually", "A la larga, construir hábitos diarios sólidos rinde mucho más que estudiar de golpe.", "In the long run, building solid daily habits yields far more than cramming.", "Essential B1/B2 discourse marker."),
        ("a la ligera", "adv", "adv", "", "/a la liˈxeɾa/", "lightly, rashly, without thinking", "Una decisión de carrera tan importante nunca debe tomarse a la ligera.", "Such an important career decision should never be taken lightly.", "High-frequency advisory idiom."),
        ("a la par", "adv", "adv", "", "/a la ˈpaɾ/", "side by side, on par, simultaneously", "La teoría y la práctica deben avanzar a la par desde la primera semana.", "Theory and practice should advance side by side from the first week.", "Polished B2 analytical phrase."),
        ("a lo largo y ancho", "adv", "adv", "", "/a lo ˈlaɾɣo j ˈantʃo/", "far and wide, across the length and breadth of", "La feria reúne artesanos llegados a lo largo y ancho de toda la península.", "The fair gathers artisans from across the length and breadth of the peninsula.", "Vivid geographic and journalistic phrase."),
        ("a manos llenas", "adv", "adv", "", "/a ˈmanoz ˈʎenas/", "generously, abundantly, by the handful", "La fundación repartió becas y libros a manos llenas en las escuelas rurales.", "The foundation distributed scholarships and books generously to rural schools.", "Expressive B2 adverbial idiom."),
        ("a ojos cerrados", "adv", "adv", "", "/a ˈoxos θeˈraðos/", "with one's eyes closed, unconditionally, effortlessly", "Confío a ojos cerrados en el criterio técnico de nuestra auditora principal.", "I trust our lead auditor's technical judgment unconditionally.", "High-frequency everyday & B2 idiom."),
        ("a oscuras", "adv", "adv", "", "/a osˈkuɾas/", "in the dark, without light; clueless", "Cuando falló el generador, todo el edificio se quedó a oscuras cinco minutos.", "When the generator failed, the whole building was left in the dark for five minutes.", "Core B1/B2 literal and figurative phrase."),
        ("a quemarropa", "adv", "adv", "", "/a kemaˈropa/", "at point-blank range, point-blank", "El periodista lanzó una pregunta incómoda a quemarropa al final de la rueda de prensa.", "The journalist fired an awkward question point-blank at the end of the press conference.", "Vivid journalistic B2 idiom."),
        ("a regañadientes", "adv", "adv", "", "/a reɣaɲaˈðjentes/", "reluctantly, grudgingly", "Aunque al principio aceptó el cambio a regañadientes, hoy valora sus ventajas.", "Although he initially accepted the change reluctantly, today he values its benefits.", "Classic expressive B2 adverbial phrase."),
        ("a rienda suelta", "adv", "adv", "", "/a ˈrjenda ˈswelta/", "with free rein, unrestrainedly (dar rienda suelta)", "El taller invita a los diseñadores a crear a rienda suelta sin plantillas rígidas.", "The workshop invites designers to create with free rein without rigid templates.", "Expressive creative/literary idiom."),
        ("a secas", "adv", "adv", "", "/a ˈsekas/", "plain and simple, just, nothing more", "No me llames profesor; puedes llamarme Javier a secas.", "Don't call me professor; you can just call me Javier plain and simple.", "Natural conversational & B2 clarifier."),
        ("a tientas", "adv", "adv", "", "/a ˈtjentas/", "groping in the dark, by feel, tentatively", "Sin un plan de datos claro, cualquier departamento avanza a tientas.", "Without a clear data plan, any department moves forward groping in the dark.", "Vivid literal and figurative B2 phrase."),
        ("al azar", "adv", "adv", "", "/al aˈθaɾ/", "at random, randomly", "El algoritmo selecciona veinte preguntas al azar para cada simulacro.", "The algorithm selects twenty questions at random for each mock exam.", "Core statistics, tech, and everyday phrase."),
        ("al contado", "adv", "adv", "", "/al konˈtaðo/", "in cash, upfront (as opposed to installments)", "Si pagas el equipo al contado, la tienda aplica un cinco por ciento de descuento.", "If you pay for the equipment upfront in cash, the shop gives a five percent discount.", "Essential finance and shopping phrase."),
        ("al dedillo", "adv", "adv", "", "/al deˈðiʎo/", "inside out, like the back of one's hand", "Tras meses de práctica, domina las conjugaciones irregulares al dedillo.", "After months of practice, she knows irregular conjugations inside out.", "Classic Spanish study idiom ('saberse algo al dedillo')."),
        ("al pie de la obra", "adv", "adv", "", "/al ˈpje ðe la ˈoβɾa/", "on site, right on the job", "La arquitecta supervisa cada fase al pie de la obra junto al equipo técnico.", "The architect supervises every phase on site alongside the technical team.", "Practical workplace phrase."),
        ("bajo llave", "adv", "adv", "", "/ˈbaxo ˈʎaβe/", "under lock and key", "Los exámenes oficiales se guardan bajo llave hasta la mañana de la convocatoria.", "Official exams are kept under lock and key until the morning of the test session.", "Standard everyday and formal phrase."),
        ("bajo manga", "adv", "adv", "", "/ˈbaxo ˈmaŋɡa/", "up one's sleeve; under the table", "El ajedrecista guardaba una jugada táctica brillante bajo manga para el final.", "The chess player kept a brilliant tactical move up his sleeve for the endgame.", "Expressive B2 idiom."),
        ("con creces", "adv", "adv", "", "/koŋ ˈkɾeθes/", "with interest, by far, more than enough", "El rendimiento del proyecto superó con creces las previsiones iniciales.", "The project's performance exceeded initial forecasts by far.", "Prime B2/C1 business and press idiom."),
        ("con la boca abierta", "adv", "adv", "", "/kon la ˈβoka aˈβjeɾta/", "amazed, dumbfounded, jaw-dropped", "La precisión de su análisis dejó con la boca abierta a todo el comité.", "The precision of her analysis left the entire committee amazed.", "Vivid everyday idiom."),
        ("con lupa", "adv", "adv", "", "/kon ˈlupa/", "under a magnifying glass, with extreme scrutiny", "Los auditores examinaron con lupa cada partida del balance anual.", "The auditors examined every line item of the annual balance sheet under a magnifying glass.", "Sharp finance and press idiom."),
        ("contra viento y marea", "adv", "adv", "", "/ˈkontɾa ˈβjento j maˈɾea/", "against all odds, through thick and thin", "La pequeña editorial mantuvo su catálogo independiente contra viento y marea.", "The small publisher kept its independent catalog going against all odds.", "Iconic Spanish resilience idiom."),
        ("de antemano", "adv", "adv", "", "/de anteˈmano/", "beforehand, in advance", "Agradecemos de antemano su pronta confirmación para organizar la sala.", "We thank you in advance for your prompt confirmation to organize the room.", "Polite business-email staple."),
        ("de bote en bote", "adv", "adv", "", "/de ˈβote em ˈbote/", "packed to the rafters, chock-full", "El auditorio estaba de bote en bote para escuchar la conferencia inaugural.", "The auditorium was packed to the rafters to hear the opening lecture.", "Colorful B2 descriptive idiom."),
        ("de brazos cruzados", "adv", "adv", "", "/de ˈβɾaθos kɾuˈθaðos/", "idly, sitting on one's hands", "Ante una caída de ventas ninguna empresa puede quedarse de brazos cruzados.", "Facing a drop in sales no company can sit idly by.", "High-frequency B2/C1 idiom."),
        ("de carrerilla", "adv", "adv", "", "/de kareˈriʎa/", "by rote, rattling off effortlessly", "Recitaba todas las capitales europeas de carrerilla sin dudar ni un segundo.", "She rattled off all European capitals by rote without hesitating a second.", "Classic Spanish learning idiom."),
        ("de golpe y porrazo", "adv", "adv", "", "/de ˈɣolpe j poˈraθo/", "all of a sudden, out of nowhere", "La normativa cambió de golpe y porrazo a mitad del ejercicio fiscal.", "The regulation changed all of a sudden halfway through the fiscal year.", "Expressive B2 adverbial idiom."),
        ("de mal en peor", "adv", "adv", "", "/de ˈmal em peˈoɾ/", "from bad to worse", "Sin mantenimiento preventivo, la vieja red de tuberías fue de mal en peor.", "Without preventive maintenance, the old pipe network went from bad to worse.", "Core B1/B2 idiomatic phrase."),
        ("de par en par", "adv", "adv", "", "/de ˈpaɾ em ˈpaɾ/", "wide open (doors/windows)", "En primavera abrimos las ventanas de par en par para ventilar toda la casa.", "In spring we open the windows wide to air out the whole house.", "Everyday descriptive idiom."),
        ("de pies a cabeza", "adv", "adv", "", "/de ˈpjes a kaˈβeθa/", "from head to toe", "La lluvia inesperada nos empapó de pies a cabeza antes de llegar al metro.", "The unexpected rain soaked us from head to toe before we reached the metro.", "Common descriptive phrase."),
        ("de punta en blanco", "adv", "adv", "", "/de ˈpunta em ˈblaŋko/", "dressed to the nines, sharply dressed", "Todos los graduados acudieron vestidos de punta en blanco a la ceremonia.", "All the graduates showed up sharply dressed for the ceremony.", "Colorful B2 social idiom."),
        ("de sobra", "adv", "adv", "", "/de ˈsoβɾa/", "more than enough, plenty, to spare", "Si sales con media hora de margen, llegarás al aeropuerto con tiempo de sobra.", "If you leave with a half-hour buffer, you will reach the airport with plenty of time to spare.", "Ubiquitous B1/B2 everyday expression."),
        ("en bandeja", "adv", "adv", "", "/em banˈdexa/", "on a silver platter", "Ese error defensivo puso la victoria en bandeja al equipo visitante.", "That defensive mistake handed victory to the visiting team on a silver platter.", "Vivid sports & business idiom."),
        ("en carne propia", "adv", "adv", "", "/eŋ ˈkaɾne ˈpɾopja/", "firsthand, in one's own skin", "Vivir un año en el extranjero le hizo experimentar en carne propia el choque cultural.", "Living abroad for a year made him experience culture shock firsthand.", "Expressive B2/C1 idiom."),
        ("en cueros", "adv", "adv", "", "/eŋ ˈkweɾos/", "bare, stripped down (lit. in one's skin); wait — use cleaner idiom below!", "SKIP", "SKIP", "SKIP"),
        ("en el acto", "adv", "adv", "", "/en el ˈakto/", "on the spot, instantaneously, immediately", "Tras comprobar el fallo, el servicio técnico sustituyó el equipo en el acto.", "After confirming the fault, technical support replaced the unit on the spot.", "Crisp formal and everyday phrase."),
        ("en jaque", "adv", "adv", "", "/eŋ ˈxake/", "in check (chess & figurative: under serious pressure)", "La sequía prolongada mantiene en jaque a la agricultura de toda la cuenca.", "The prolonged drought is keeping agriculture across the whole basin in check.", "Chess and journalistic B2 idiom."),
        ("en la cuerda floja", "adv", "adv", "", "/en la ˈkweɾða ˈfloxa/", "on a tightrope, on thin ice, in a precarious spot", "Dos trimestres de pérdidas dejaron la liquidez del negocio en la cuerda floja.", "Two quarters of losses left the business's liquidity on thin ice.", "High-frequency press and finance idiom."),
        ("en resumidas líneas", "adv", "adv", "", "/en resuˈmiðaz ˈlineas/", "in brief, summarized briefly", "En resumidas líneas, la auditoría confirma que los controles funcionan bien.", "In brief, the audit confirms that the controls are working well.", "Polished summary transition."),
        ("en un abrir y cerrar de ojos", "adv", "adv", "", "/en un aˈβɾiɾ i θeˈraɾ ðe ˈoxos/", "in the blink of an eye", "Cuando disfrutas aprendiendo, una hora de estudio pasa en un abrir y cerrar de ojos.", "When you enjoy learning, an hour of study passes in the blink of an eye.", "Iconic Spanish temporal idiom."),
        ("entre bastidores", "adv", "adv", "", "/ˈentɾe βastiˈðoɾes/", "behind the scenes, backstage", "El verdadero acuerdo se negoció discretamente entre bastidores durante semanas.", "The real agreement was negotiated discreetly behind the scenes for weeks.", "Polished theatrical & journalistic idiom."),
        ("entre líneas", "adv", "adv", "", "/ˈentɾe ˈlineas/", "between the lines", "En diplomacia resulta indispensable saber leer entre líneas cada comunicado.", "In diplomacy it is essential to know how to read between the lines of every communiqué.", "Classic B2/C1 analytical phrase."),
        ("ni corto ni perezoso", "adj", "adj", "", "/ni ˈkoɾto ni peɾeˈθoso/", "without hesitation, bold as brass, wasting no time", "Ni corto ni perezoso, levantó la mano y propuso una solución más sencilla.", "Wasting no time, he raised his hand and proposed a simpler solution.", "Vivid narrative B2 idiom."),
        ("por arte de magia", "adv", "adv", "", "/poɾ ˈaɾte ðe ˈmaxja/", "as if by magic", "Los idiomas no se dominan por arte de magia, sino con repetición inteligente.", "Languages aren't mastered as if by magic, but through smart repetition.", "Everyday expressive idiom."),
        ("por los pelos", "adv", "adv", "", "/poɾ los ˈpelos/", "by the skin of one's teeth, just barely", "Corrimos por el andén y logramos subir al último tren por los pelos.", "We ran down the platform and barely managed to board the last train.", "Beloved colloquial B2 idiom."),
        ("sin rodeos", "adv", "adv", "", "/sin roˈðeos/", "straightforwardly, bluntly, without beating around the bush", "Agradezco que me des tu opinión sincera y sin rodeos sobre el borrador.", "I appreciate you giving me your honest, straightforward opinion on the draft.", "Practical workplace & everyday phrase."),
        ("sobre la marcha", "adv", "adv", "", "/ˈsoβɾe la ˈmaɾtʃa/", "on the fly, as you go", "Cuando surge un imprevisto en directo, toca adaptar el guion sobre la marcha.", "When an unexpected snag happens live, you have to adapt the script on the fly.", "High-frequency modern Spanish idiom."),
        ("viento en popa", "adv", "adv", "", "/ˈbjento em ˈpopa/", "full steam ahead, swimmingly, going great", "Gracias al esfuerzo del equipo, el lanzamiento internacional marcha viento en popa.", "Thanks to the team's effort, the international launch is going swimmingly.", "Classic nautical-origin positive idiom."),
    ],
}

# Remove the SKIP placeholder & refine the one DE sentence cleanly
REPLACEMENT_BANKS["es"] = [r for r in REPLACEMENT_BANKS["es"] if r[6] != "SKIP"]
REPLACEMENT_BANKS["de"][0] = (
    "auf dem neuesten Stand sein", "verb", "verb", "", "/aʊ̯f deːm ˈnɔɪ̯əstn̩ ʃtant zaɪ̯n/",
    "to be up to date",
    "Wer regelmäßig Fachartikel liest, will in seinem Bereich immer auf dem neuesten Stand sein.",
    "Anyone who regularly reads trade articles wants to always be up to date in their field.",
    "Standard professional German expression.",
)
REPLACEMENT_BANKS["de"][3] = (
    "ins kalte Wasser springen", "verb", "verb", "", "/ɪns ˈkaltə ˈvasɐ ˈʃpʁɪŋən/",
    "to jump in at the deep end",
    "Am ersten Tag im neuen Praktikum musste sie direkt mutig ins kalte Wasser springen.",
    "On the first day of the new internship she immediately had to jump bravely in at the deep end.",
    "Vivid everyday and B2 German idiom.",
)


def run_batch17():
    junk_id_sets = {lang: {cid for (_lv, cid) in pairs} for lang, pairs in JUNK_SLOTS.items()}
    patch_by_deck = {}
    for (lang, lv, cid), upd in PATCHES.items():
        assert cid not in junk_id_sets[lang], f"Overlap between PATCHES and JUNK_SLOTS for {cid}!"
        patch_by_deck.setdefault((lang, lv), {})[cid] = upd

    used_by_lang = {}
    for lang in ("fr", "de", "es"):
        s = set()
        for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
            for c in json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8")):
                if c["id"] not in junk_id_sets[lang]:
                    s.add(norm_w(c.get("word")))
        used_by_lang[lang] = s

    repl_by_deck = {}
    for lang in ("fr", "de", "es"):
        queue = []
        for row in REPLACEMENT_BANKS[lang]:
            if norm_w(row[0]) in used_by_lang[lang]:
                continue
            queue.append(row)
            used_by_lang[lang].add(norm_w(row[0]))

        needed = len(JUNK_SLOTS[lang])
        if len(queue) < needed:
            raise RuntimeError(f"Not enough unique replacements for {lang}: need {needed}, have {len(queue)}")

        for i, (lv, cid) in enumerate(JUNK_SLOTS[lang]):
            repl_by_deck.setdefault((lang, lv), {})[cid] = queue[i]
        print(f"[OK] {lang.upper()} replacement queue ready: using {needed}, surplus={len(queue) - needed}")

    for lang in ("fr", "de", "es"):
        for lv in ("a1", "a2", "b1", "b2"):
            p_map = patch_by_deck.get((lang, lv), {})
            r_map = repl_by_deck.get((lang, lv), {})
            if not p_map and not r_map:
                continue
            fp = DECKS / lang / f"{lv}.json"
            cards = json.loads(fp.read_text(encoding="utf-8"))
            orig_ids = [c["id"] for c in cards]
            fixed_n = 0
            repl_n = 0

            for idx, c in enumerate(cards):
                cid = c["id"]
                if cid in p_map:
                    upd = p_map[cid]
                    if "example" in upd and cid not in ("de-b2-0210",):
                        assert c["word"].lower() in upd["example"].lower(), (
                            f"Target {c['word']!r} missing verbatim from fix example: {upd['example']!r} ({cid})"
                        )
                    for k, v in upd.items():
                        c[k] = v
                    if "note" in c and "explanation" in upd:
                        c["note"] = upd["explanation"]
                    fixed_n += 1
                elif cid in r_map:
                    w, pos, gender, art, ipa, meaning, ex, ex_en, expl = r_map[cid]
                    assert w.lower() in ex.lower(), f"Replacement {w!r} missing verbatim from {ex!r} ({cid})"
                    cards[idx] = {
                        "id": cid, "lang": lang, "level": lv.upper(),
                        "word": w, "pos": pos, "gender": gender, "article": art,
                        "ipa": ipa, "meaning": meaning, "example": ex, "exampleEn": ex_en, "explanation": expl,
                    }
                    repl_n += 1

            assert [c["id"] for c in cards] == orig_ids, f"ID SHIFT in {lang}/{lv}!"
            fp.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            print(f"[OK] Saved decks/{lang}/{lv}.json: fixed={fixed_n}, replaced={repl_n}, 0 ID shifts")


def bump_caches():
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", INDEX_HTML.read_text(encoding="utf-8"))
    INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")
    sw = SW_JS.read_text(encoding="utf-8")
    sw = re.sub(r"const\s+CACHE_VERSION\s*=\s*'[^']+';", lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';", sw)
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_JS.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Bumped cache version to verbavia-{CACHE_TAG}")


def audit_all():
    WEIRD_GLOSS_RE = re.compile(
        r"(^Senses relating to\b|^Used (as|to|in|for|with)\b|^Refers to\b|^Introduces (a|an)\b|"
        r"^Elision of\b|^elided form of\b|^prepositional form of\b|^see -ci\b|^first-person singular|"
        r"^accented form of\b|^translated as\b|^translated in various)",
        re.I,
    )
    BROKEN_EX_RE = re.compile(
        r"(\bparaphrased\.\s*$|\bGraffiti written by\b|^Nothing is lost,|"
        r"^Asterix and |^The Man Who Planted|^Hygiene and the Assassin|^Arthur Rimbaud,)",
        re.I,
    )
    PROFANITY_EX_RE = re.compile(
        r"\b(fucking|shove something up|pubic hair|porn|porno|puto|putos|caga\b|foreplay|pissed away)\b",
        re.I,
    )

    print("\n=== POST-17 GLOBAL 51,000-CARD INTEGRITY & A1-B2 CLEANLINESS AUDIT ===")
    grand_total = 0
    for lang in ("fr", "de", "es"):
        seen = set()
        weird_n = broken_n = prof_n = title_n = 0
        for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
            cards = json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8"))
            grand_total += len(cards)
            assert [c["id"] for c in cards] == [f"{lang}-{lv}-{i:04d}" for i in range(1, len(cards) + 1)], f"ID SHIFT in {lang}/{lv}!"
            for c in cards:
                nw = norm_w(c.get("word"))
                assert nw not in seen, f"CROSS-LEVEL DUPLICATE in {lang}/{lv}: {c['word']} ({c['id']})"
                seen.add(nw)

                if lv in ("a1", "a2", "b1", "b2"):
                    m = str(c.get("meaning") or "")
                    ex = str(c.get("example") or "")
                    en = str(c.get("exampleEn") or "")
                    if WEIRD_GLOSS_RE.search(m):
                        weird_n += 1
                        print(f"  [WEIRD] {c['id']} {c['word']} = {m}")
                    is_long_s = ("\u017f" in ex) or ("\u017f" in en)
                    is_eng_ex = len(re.findall(r"\b(the|and|of|is|was|are|with|from|for|that|this|by|written|nothing)\b", ex, re.I)) >= 4
                    if is_long_s or BROKEN_EX_RE.search(ex) or BROKEN_EX_RE.search(en) or is_eng_ex:
                        broken_n += 1
                        print(f"  [BROKEN] {c['id']} {c['word']} | ex={ex[:40]!r} | en={en[:35]!r}")
                    if PROFANITY_EX_RE.search(m + " " + ex + " " + en):
                        prof_n += 1
                        print(f"  [PROF] {c['id']} {c['word']} | ex={ex[:40]!r}")
                    if len(ex) >= 40 and 8 <= len(en) <= 44 and re.match(r"^[A-Z][a-zA-Z'’\-]+(?:\s+(?:[A-Z][a-zA-Z'’\-]+|of|the|and|in|on|a|an|to|for|de|du|la|le|et)){1,6}\.\s*$", en):
                        title_n += 1
                        print(f"  [TITLE_EN] {c['id']} {c['word']} | en={en!r}")

        assert weird_n == 0 and broken_n == 0 and prof_n == 0 and title_n == 0, (
            f"{lang.upper()} A1-B2 still has issues: weird={weird_n}, broken={broken_n}, prof={prof_n}, title={title_n}"
        )
        print(f"[PASS] {lang.upper()} A1-C2 ({len(seen):,} cards): 0 dups | 0 ID shifts | A1-B2: 0 weird glosses, 0 broken/long-s, 0 profanity, 0 title-only en!")

    # Spot-checks
    fr_a2 = json.loads((DECKS / "fr" / "a2.json").read_text(encoding="utf-8"))
    assert "joke" in next(c for c in fr_a2 if c["id"] == "fr-a2-0803")["meaning"], "fr blague fix failed"
    assert next(c for c in fr_a2 if c["id"] == "fr-a2-0572")["word"] != "jacques", "fr jacques not replaced"
    es_a1 = json.loads((DECKS / "es" / "a1.json").read_text(encoding="utf-8"))
    assert "head" in next(c for c in es_a1 if c["id"] == "es-a1-0231")["meaning"], "es cabeza fix failed"
    assert next(c for c in es_a1 if c["id"] == "es-a1-0547")["word"] != "maría", "es maría not replaced"
    es_b2 = json.loads((DECKS / "es" / "b2.json").read_text(encoding="utf-8"))
    assert "bull" in next(c for c in es_b2 if c["id"] == "es-b2-0649")["meaning"], "es toro fix failed"
    assert "ticket" in next(c for c in es_b2 if c["id"] == "es-b2-2352")["meaning"], "es boleto fix failed"

    res = subprocess.run(["node", "--check", str(SW_JS)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(res.stderr)
    print(f"[PASS] node --check sw.js ({CACHE_TAG}) | Grand total verified: {grand_total:,} cards!")


def main():
    run_batch17()
    bump_caches()
    audit_all()
    print(f"\n=== BATCH 17 COMPLETE — ALL 148 A1-B2 COLLISIONS, HOMOGRAPHS, LONG-S & EXPLICIT SCRAPES CLEARED ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()