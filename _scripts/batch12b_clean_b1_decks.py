#!/usr/bin/env python3
r"""
VerbaVia Batch 12B: ID-Safe B1 Deck Quality Cleanup (FR / DE / ES)
- Repairs 126 confirmed B1 blunders, broken Wiktionary senses, stub explanations & valid-compound boilerplate.
- Replaces 41 confirmed junk/slang/proper-noun B1 slots in-place with curated CEFR B1 expressions (0 duplicates vs A1-C2).
- Harvests real sentences from decks/quiz-bank-{fr,de,es}.json for remaining boilerplate B1 cards.
- Guarantees 0 ID shifts across all 4,800 B1 cards and 0 duplicates across all 51,000 cards.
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
CACHE_TAG = "20261231b12b"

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

META_RE = re.compile(
    r"(pre-1990|post-1990|nominalization of|abbreviation of|syllabic abbreviation|alternative spelling|please add an english)",
    re.IGNORECASE,
)

STUB_EXPL_RE = re.compile(r"^(French|German|Spanish)\s+[a-zA-Z\s/-]+\([^)]+\)\.?\s*$")
TRUNC_GLOSS_RE = re.compile(r",\s+[^,;]+\b(of|to|for|with|from|in|on|at|by|as|or|and|the|a|an|various|opposed|distinguished|characterised)\s*$", re.I)


def norm_w(w: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(w or "").strip().lower()))


def is_boiler(ex: str) -> bool:
    s = str(ex or "").strip()
    return any(s.startswith(p) for p in BOILER_PREFIXES) or "spielt in diesem Zusammenhang eine wichtige Rolle" in s


# ---------------------------------------------------------------------------
# 1. IN-PLACE REPAIRS FOR VALID B1 CARDS (126 cards — exact ID & word preserved)
# ---------------------------------------------------------------------------
INPLACE_FIXES = {
    "fr": {
        "fr-b1-0348": {"pos": "num", "gender": "num", "article": "", "meaning": "two thousand (2,000)", "example": "Plus de deux-mille personnes ont assisté au concert en plein air.", "exampleEn": "More than two thousand people attended the outdoor concert.", "explanation": "Number 2,000 (1990 rectified spelling with hyphen; traditional: deux mille). 'Mille' is invariable."},
        "fr-b1-0496": {"pos": "num", "gender": "num", "article": "", "meaning": "thirty-one (31)", "example": "Le mois d'octobre compte trente-et-un jours.", "exampleEn": "The month of October has thirty-one days.", "explanation": "Number 31 (also written 'trente et un'); takes 'et' before 'un'."},
        "fr-b1-0627": {"pos": "adj", "gender": "adj", "article": "", "meaning": "ripe, mature (plural of mûr)", "example": "Ces fruits d'été sont bien murs et prêts à être récoltés.", "exampleEn": "These summer fruits are nicely ripe and ready to be harvested.", "explanation": "Plural adjective meaning ripe or mature (post-1990 spelling without circumflex; traditional: mûrs). Do not confuse with 'les murs' (walls)."},
        "fr-b1-0230": {"pos": "noun", "gender": "m", "article": "le", "meaning": "aircraft carrier", "example": "Le porte-avions a quitté le port militaire de Toulon à l'aube.", "exampleEn": "The aircraft carrier left the naval base of Toulon at dawn.", "explanation": "Masculine invariable noun (un porte-avions, des porte-avions)."},
        "fr-b1-0512": {"pos": "noun", "gender": "f", "article": "la", "meaning": "tradition, custom (also: baguette de tradition)", "example": "Dans cette région, le repas de famille du dimanche reste une tradition sacrée.", "exampleEn": "In this region, the Sunday family meal remains a cherished tradition.", "explanation": "Core feminine noun (la tradition); in French bakeries, 'une tradition' also informally refers to an artisanal baguette."},
        "fr-b1-0209": {"pos": "noun", "gender": "m", "article": "le", "meaning": "coaster (for drinks)", "example": "Pose ton verre sur un sous-verre pour protéger la table en bois.", "exampleEn": "Put your glass on a coaster to protect the wooden table.", "explanation": "Masculine invariable noun (un sous-verre, des sous-verres)."},
        "fr-b1-0237": {"pos": "noun", "gender": "m", "article": "le", "meaning": "low earner, modest breadwinner", "example": "Le roman décrit la vie quotidienne d'un gagne-petit dans le Paris du XIXe siècle.", "exampleEn": "The novel describes the daily life of a modest earner in 19th-century Paris.", "explanation": "Invariable noun (un/une gagne-petit) for someone earning a very small income."},
        "fr-b1-0868": {"pos": "noun", "gender": "m/f", "article": "le/la", "meaning": "partner (business, sports, romantic)", "example": "Nous cherchons un partenaire fiable pour développer nos activités en Europe.", "exampleEn": "We are looking for a reliable partner to expand our operations in Europe.", "explanation": "Epicene noun (un/une partenaire) used in business, sports, and relationships."},
        "fr-b1-0912": {"pos": "noun", "gender": "m/f", "article": "le/la", "meaning": "specialist, expert", "example": "Mon médecin m'a orienté vers une spécialiste en cardiologie.", "exampleEn": "My doctor referred me to a cardiology specialist.", "explanation": "Epicene noun (un/une spécialiste); takes 'en' or 'de' before the field."},
        "fr-b1-0186": {"pos": "noun", "gender": "m", "article": "le", "meaning": "witticism, clever remark, quip", "example": "L'orateur a détendu la salle avec un bon mot dès le début de son discours.", "exampleEn": "The speaker relaxed the room with a clever remark right at the start of his speech.", "explanation": "Masculine noun phrase (un bon mot, des bons mots); literally 'a good word', meaning a witty remark."},
        "fr-b1-0224": {"pos": "noun", "gender": "m", "article": "le", "meaning": "composure, cool-headedness, self-control", "example": "Il a gardé son sang-froid malgré la pression de la dernière minute.", "exampleEn": "He kept his composure despite the last-minute pressure.", "explanation": "Masculine invariable noun (le sang-froid); common idiom: 'garder son sang-froid' (to keep one's cool)."},
        "fr-b1-0261": {"pos": "noun", "gender": "f", "article": "l'", "meaning": "core idea, central concept, guiding idea", "example": "L'idée mère de ce projet est de réduire le gaspillage alimentaire localement.", "exampleEn": "The core idea of this project is to reduce food waste locally.", "explanation": "Feminine noun phrase (une idée mère) for the foundational idea of a plan or work."},
        "fr-b1-0269": {"pos": "noun", "gender": "m", "article": "le", "meaning": "dad, daddy, father", "example": "Salut papa, je t'appelle demain soir dès que j'arrive à Lyon.", "exampleEn": "Hi Dad, I'll call you tomorrow evening as soon as I arrive in Lyon.", "explanation": "Everyday masculine noun (papa / un papa); counterpart to 'maman'."},
        "fr-b1-0356": {"pos": "noun", "gender": "f", "article": "la", "meaning": "promotion, discount sale, graduating class", "example": "Elle a obtenu une promotion après trois ans de résultats remarquables.", "exampleEn": "She earned a promotion after three years of outstanding results.", "explanation": "Feminine noun (la promotion): career advancement, store sale ('en promotion'), or university graduating class ('promo')."},
        "fr-b1-0565": {"pos": "noun", "gender": "f", "article": "la", "meaning": "design, conception, outlook", "example": "La conception de ce bâtiment privilégie la lumière naturelle et l'isolation.", "exampleEn": "The design of this building prioritizes natural light and insulation.", "explanation": "Feminine noun (la conception) used widely for product/architectural design and personal outlook."},
        "fr-b1-0577": {"pos": "noun", "gender": "f", "article": "la", "meaning": "preparation, readiness", "example": "Une bonne préparation réduit nettement le stress avant un examen oral.", "exampleEn": "Good preparation clearly reduces stress before an oral exam.", "explanation": "Feminine noun (la préparation; plural: les préparations)."},
        "fr-b1-0751": {"pos": "adj", "gender": "f", "article": "", "meaning": "German (feminine of allemand)", "example": "Il travaille depuis deux ans pour une entreprise allemande à Munich.", "exampleEn": "He has been working for a German company in Munich for two years.", "explanation": "Feminine form of 'allemand' (lowercase as adjective; capitalized 'une Allemande' for a German woman)."},
        "fr-b1-0770": {"pos": "noun", "gender": "f", "article": "l'", "meaning": "interpretation, performance, interpreting", "example": "Son interprétation de cette sonate a ému tout le public.", "exampleEn": "Her performance of this sonata moved the entire audience.", "explanation": "Feminine noun (une interprétation) used for textual analysis, musical/acting performance, and simultaneous interpreting."},
        "fr-b1-1259": {"pos": "adv", "gender": "adv", "article": "", "meaning": "by the way; informed, up to speed (être au fait)", "example": "Au fait, as-tu reçu la confirmation pour ton entretien de mardi ?", "exampleEn": "By the way, did you receive the confirmation for your interview on Tuesday?", "explanation": "Dual-use expression: 'Au fait,...' = 'By the way,...'; 'être au fait de' = 'to be well-informed about'."},
        "fr-b1-1144": {"pos": "noun", "gender": "m", "article": "le", "meaning": "livelihood, main source of income", "example": "La pêche côtière constitue le principal gagne-pain de ce village.", "exampleEn": "Coastal fishing is the main livelihood of this village.", "explanation": "Masculine invariable noun (un gagne-pain), literally 'bread-winner'."},
        "fr-b1-1156": {"pos": "noun", "gender": "m", "article": "le", "meaning": "midterm (of a political or executive term)", "example": "Le bilan de mi-mandat souligne les progrès réalisés sur les transports.", "exampleEn": "The midterm review highlights the progress made on public transit.", "explanation": "Masculine noun (le mi-mandat; 'à mi-mandat' = halfway through a term)."},
        "fr-b1-1200": {"pos": "noun", "gender": "m", "article": "les", "meaning": "fine arts", "example": "Elle a étudié la sculpture à l'école des beaux-arts de Paris.", "exampleEn": "She studied sculpture at the Paris School of Fine Arts.", "explanation": "Masculine plural noun (les beaux-arts)."},
        "fr-b1-1203": {"pos": "noun", "gender": "m", "article": "le", "meaning": "freight elevator, service lift", "example": "Les déménageurs ont utilisé le monte-charge pour transporter les cartons.", "exampleEn": "The movers used the freight elevator to carry the boxes.", "explanation": "Masculine invariable noun (un monte-charge, des monte-charge)."},
        "fr-b1-1135": {"pos": "noun", "gender": "f", "article": "la", "meaning": "farmyard, barnyard, poultry", "example": "Les poules et les canards se promènent librement dans la basse-cour.", "exampleEn": "The hens and ducks wander freely in the farmyard.", "explanation": "Feminine noun (la basse-cour; plural: les basses-cours)."},
        "fr-b1-1142": {"pos": "noun", "gender": "m", "article": "le", "meaning": "non-commissioned officer (NCO)", "example": "Le sous-officier coordonne l'entraînement quotidien des nouvelles recrues.", "exampleEn": "The non-commissioned officer coordinates the daily training of new recruits.", "explanation": "Masculine noun (un sous-officier, des sous-officiers)."},
        "fr-b1-1089": {"pos": "noun", "gender": "m", "article": "le", "meaning": "reminder, sticky note, cheat sheet", "example": "J'ai collé un pense-bête sur mon écran pour ne pas oublier cet appel.", "exampleEn": "I stuck a reminder note on my monitor so I wouldn't forget that call.", "explanation": "Masculine invariable noun (un pense-bête, des pense-bête)."},
        "fr-b1-1093": {"pos": "noun", "gender": "f", "article": "la", "meaning": "French window, patio door", "example": "La porte-fenêtre du salon s'ouvre directement sur une terrasse ensoleillée.", "exampleEn": "The living-room patio door opens directly onto a sunny terrace.", "explanation": "Feminine noun (une porte-fenêtre, des portes-fenêtres)."},
        "fr-b1-1101": {"pos": "noun", "gender": "f", "article": "la", "meaning": "social democracy", "example": "L'historien analyse l'évolution de la social-démocratie en Europe du Nord.", "exampleEn": "The historian analyzes the evolution of social democracy in Northern Europe.", "explanation": "Feminine noun (la social-démocratie)."},
        "fr-b1-1018": {"pos": "noun", "gender": "f", "article": "les", "meaning": "literature, humanities (belles-lettres)", "example": "Ce lycée propose une classe préparatoire dédiée aux belles-lettres.", "exampleEn": "This high school offers a preparatory track dedicated to literature and humanities.", "explanation": "Feminine plural noun (les belles-lettres)."},
        "fr-b1-1030": {"pos": "noun", "gender": "f", "article": "la", "meaning": "wardrobe, closet; collection of clothes", "example": "Il a trié sa garde-robe avant le changement de saison.", "exampleEn": "He sorted through his wardrobe before the change of season.", "explanation": "Feminine noun (une garde-robe, des garde-robes)."},
        "fr-b1-1031": {"pos": "noun", "gender": "m/f", "article": "le/la", "meaning": "night owl", "example": "En vrai couche-tard, il préfère réviser ses cours après minuit.", "exampleEn": "As a true night owl, he prefers reviewing his lessons after midnight.", "explanation": "Invariable noun (un/une couche-tard); opposite of 'un lève-tôt' (early bird)."},
        "fr-b1-1032": {"pos": "noun", "gender": "m", "article": "le", "meaning": "serving hatch, pass-through window", "example": "Le cuisinier dépose les assiettes chaudes sur le passe-plat.", "exampleEn": "The cook sets the hot plates on the serving hatch.", "explanation": "Masculine invariable noun (un passe-plat, des passe-plats)."},
        "fr-b1-1034": {"pos": "noun", "gender": "m/f", "article": "le/la", "meaning": "carefree person", "example": "Même face aux imprévus, c'est un sans-souci qui garde toujours le sourire.", "exampleEn": "Even when facing setbacks, he is a carefree person who always keeps smiling.", "explanation": "Invariable noun (un/une sans-souci)."},
        "fr-b1-1035": {"pos": "noun", "gender": "f", "article": "la", "meaning": "half-moon, crescent shape", "example": "Les chaises étaient disposées en demi-lune face à l'estrade.", "exampleEn": "The chairs were arranged in a half-moon facing the stage.", "explanation": "Feminine noun (une demi-lune, des demi-lunes)."},
        "fr-b1-1037": {"pos": "noun", "gender": "f", "article": "la", "meaning": "underrepresentation", "example": "Le rapport dénonce la sous-représentation des régions rurales dans les médias.", "exampleEn": "The report highlights the underrepresentation of rural regions in the media.", "explanation": "Feminine noun (la sous-représentation)."},
        "fr-b1-1421": {"pos": "noun", "gender": "m", "article": "le", "meaning": "trifle, tiny detail, little nothing", "example": "Un petit rien suffit parfois à rendre une journée beaucoup plus agréable.", "exampleEn": "A tiny thing is sometimes enough to make a day much more pleasant.", "explanation": "Masculine noun phrase (un petit rien, des petits riens)."},
        "fr-b1-1449": {"pos": "noun", "gender": "f", "article": "la", "meaning": "purpose, reason for being (raison d'être)", "example": "Aider les étudiants à parler avec assurance est la raison d'être de cette école.", "exampleEn": "Helping students speak with confidence is this school's reason for being.", "explanation": "Feminine noun phrase (une raison d'être)."},
        "fr-b1-1464": {"pos": "noun", "gender": "m", "article": "le", "meaning": "daybreak, first light, dawn", "example": "Les randonneurs ont quitté le refuge au petit jour pour atteindre le sommet.", "exampleEn": "The hikers left the mountain hut at daybreak to reach the summit.", "explanation": "Masculine noun phrase most commonly used in 'au petit jour' (at dawn)."},
        "fr-b1-1482": {"pos": "noun", "gender": "m", "article": "le", "meaning": "fair price, fair value", "example": "Cette coopérative garantit aux producteurs un juste prix pour leurs récoltes.", "exampleEn": "This cooperative guarantees farmers a fair price for their harvests.", "explanation": "Masculine noun phrase (le juste prix)."},
        "fr-b1-1497": {"pos": "noun", "gender": "m", "article": "l'", "meaning": "statesman", "example": "Cet homme d'État a marqué l'histoire diplomatique de son pays.", "exampleEn": "This statesman left a mark on his country's diplomatic history.", "explanation": "Masculine noun phrase (un homme d'État; feminine: une femme d'État)."},
        "fr-b1-1506": {"pos": "noun", "gender": "f", "article": "la", "meaning": "planned town, new town", "example": "Cette ville nouvelle a été conçue autour d'un grand parc central et du RER.", "exampleEn": "This planned town was designed around a large central park and regional rail.", "explanation": "Feminine urban-planning term (une ville nouvelle, des villes nouvelles)."},
        "fr-b1-1514": {"pos": "noun", "gender": "m", "article": "le", "meaning": "good match, great catch (marriage)", "example": "Dans les romans classiques, les familles cherchent toujours un bon parti.", "exampleEn": "In classic novels, families are always looking for a good match.", "explanation": "Masculine noun phrase (un bon parti) referring to an eligible marriage prospect."},
        "fr-b1-1516": {"pos": "noun", "gender": "m", "article": "le", "meaning": "rough weather, stormy sea", "example": "Le ferry a maintenu sa traversée malgré le gros temps annoncé au large.", "exampleEn": "The ferry kept its crossing despite the rough weather forecast offshore.", "explanation": "Masculine nautical/weather term (le gros temps = stormy weather)."},
        "fr-b1-1518": {"pos": "noun", "gender": "m", "article": "le", "meaning": "feat, notable achievement, exploit", "example": "Traverser l'océan à la voile en solitaire demeure un haut fait sportif.", "exampleEn": "Sailing solo across the ocean remains a remarkable sporting feat.", "explanation": "Masculine noun phrase (un haut fait, des hauts faits)."},
        "fr-b1-1531": {"pos": "noun", "gender": "m", "article": "les", "meaning": "big money, big bucks", "example": "Ce transfert de joueur implique de gros sous et de longues négociations.", "exampleEn": "This player transfer involves big money and lengthy negotiations.", "explanation": "Colloquial masculine plural phrase (de gros sous = lots of money)."},
        "fr-b1-1537": {"pos": "noun", "gender": "m", "article": "le", "meaning": "large housing estate, residential complex", "example": "La mairie rénove les espaces verts de ce grand ensemble des années 1960.", "exampleEn": "City hall is renovating the green spaces of this 1960s housing estate.", "explanation": "Masculine urban term (un grand ensemble, des grands ensembles)."},
        "fr-b1-1545": {"pos": "noun", "gender": "m", "article": "le", "meaning": "coup, coup d'état", "example": "Le cours d'histoire moderne consacre un chapitre entier à ce coup d'État.", "exampleEn": "The modern history class devotes an entire chapter to this coup d'état.", "explanation": "Masculine noun phrase (un coup d'État, des coups d'État)."},
        "fr-b1-1551": {"pos": "noun", "gender": "m", "article": "le", "meaning": "highlight, key moment; strong beat", "example": "Le débat final a été le temps fort de cette conférence annuelle.", "exampleEn": "The final debate was the highlight of this annual conference.", "explanation": "Masculine noun phrase (un temps fort, des temps forts)."},
        "fr-b1-1554": {"pos": "noun", "gender": "m", "article": "le", "meaning": "forehand (tennis, ping-pong)", "example": "Son coup droit puissant lui a permis de remporter le dernier set.", "exampleEn": "Her powerful forehand enabled her to win the final set.", "explanation": "Masculine sports term (le coup droit; opposite: le revers = backhand)."},
        "fr-b1-0019": {"pos": "noun", "gender": "m", "article": "le", "meaning": "teamwork", "example": "La réussite de ce lancement repose avant tout sur un excellent travail d'équipe.", "exampleEn": "The success of this launch rests above all on great teamwork.", "explanation": "Masculine workplace phrase (le travail d'équipe)."},
        "fr-b1-0038": {"pos": "noun", "gender": "m", "article": "le", "meaning": "long term, long time horizon", "example": "La transition énergétique doit se penser dans le temps long.", "exampleEn": "The energy transition must be planned over the long time horizon.", "explanation": "Masculine analytical phrase (le temps long) common in economics and journalism."},
        "fr-b1-0047": {"pos": "noun", "gender": "m", "article": "le", "meaning": "waterway, stream, river", "example": "Un petit cours d'eau traverse la vallée juste derrière le village.", "exampleEn": "A small stream runs through the valley right behind the village.", "explanation": "Masculine invariable noun phrase (un cours d'eau, des cours d'eau)."},
    },
    "de": {
        "de-b1-0818": {"pos": "noun", "gender": "n", "article": "das", "meaning": "something old, old things", "example": "Auf dem Flohmarkt findet man oft etwas Altes mit viel Geschichte.", "exampleEn": "At the flea market you often find something old with a lot of history.", "explanation": "Neuter nominalized adjective commonly paired with 'etwas' or 'viel'."},
        "de-b1-0364": {"pos": "noun", "gender": "m", "article": "der", "meaning": "resident of Cologne, person from Cologne", "example": "Viele Kölner feiern den Karneval jedes Jahr mit großer Begeisterung.", "exampleEn": "Many Cologne residents celebrate Carnival every year with great enthusiasm.", "explanation": "Demonym noun (der Kölner / die Kölnerin) and invariable adjective ('Kölner Dom')."},
        "de-b1-0450": {"pos": "noun", "gender": "m", "article": "der", "meaning": "resident of Munich, person from Munich", "example": "Am Wochenende treffen sich viele Münchner gern im Englischen Garten.", "exampleEn": "On weekends many Munich residents like to meet in the English Garden.", "explanation": "Demonym noun (der Münchner / die Münchnerin) and invariable adjective ('Münchner U-Bahn')."},
        "de-b1-0565": {"pos": "noun", "gender": "m", "article": "der", "meaning": "cent (1/100 of a euro or dollar)", "example": "Das Brötchen kostet genau neunzig Cent in der Bäckerei nebenan.", "exampleEn": "The bread roll costs exactly ninety cents at the bakery next door.", "explanation": "Masculine currency noun (der Cent); stays singular after numbers ('50 Cent')."},
        "de-b1-0648": {"pos": "noun", "gender": "f", "article": "die", "meaning": "rose (flower)", "example": "Er schenkte seiner Mutter eine rote Rose zum Geburtstag.", "exampleEn": "He gave his mother a red rose for her birthday.", "explanation": "Core feminine noun (die Rose; plural: die Rosen)."},
        "de-b1-0871": {"pos": "noun", "gender": "f", "article": "die", "meaning": "second (unit of time)", "example": "Warte bitte eine Sekunde, ich suche kurz meine Schlüssel.", "exampleEn": "Please wait a second, I'm quickly looking for my keys.", "explanation": "Core feminine time noun (die Sekunde; plural: die Sekunden)."},
        "de-b1-0019": {"pos": "noun", "gender": "m", "article": "der", "meaning": "desire, mood (colloq.: Bock haben); buck, ram", "example": "Ich habe heute richtig Bock auf eine lange Radtour am Fluss.", "exampleEn": "Today I really feel like going on a long bike ride by the river.", "explanation": "Masculine noun (der Bock): in everyday speech 'Bock haben auf' = 'to feel like / be up for' (literal meaning: male goat/buck)."},
        "de-b1-0647": {"pos": "noun", "gender": "n", "article": "das", "meaning": "hanging mobile (kinetic art / crib toy)", "example": "Über dem Kinderbett dreht sich langsam ein buntes Mobile aus Holz.", "exampleEn": "Above the crib a colorful wooden mobile slowly turns.", "explanation": "Neuter noun (das Mobile; pronounced /ˈmoːbile/). Not 'mobile phone' (which is 'das Handy')."},
        "de-b1-0741": {"pos": "noun", "gender": "n", "article": "das", "meaning": "notebook, exercise book, magazine issue", "example": "Bitte schreibt die neuen Vokabeln sauber in euer Heft.", "exampleEn": "Please write the new vocabulary neatly in your notebook.", "explanation": "Essential neuter noun (das Heft; plural: die Hefte) for school notebooks and magazine issues."},
        "de-b1-0947": {"pos": "noun", "gender": "n", "article": "das", "meaning": "no-go, dealbreaker, unacceptable behavior", "example": "Zu spät ohne Nachricht zu erscheinen gilt im Vorstellungsgespräch als No-Go.", "exampleEn": "Showing up late without notice is considered a no-go in a job interview.", "explanation": "Neuter anglicism (das No-Go; plural: die No-Gos) widely used in modern German."},
        "de-b1-1369": {"pos": "adj", "gender": "adj", "article": "", "meaning": "Spanish", "example": "Sie spricht fließend spanisch und arbeitet oft mit Kunden aus Madrid.", "exampleEn": "She speaks fluent Spanish and often works with clients from Madrid.", "explanation": "Adjective ('spanisch'); 'Das kommt mir spanisch vor' is a famous idiom meaning 'That seems fishy/strange to me'."},
        "de-b1-1319": {"pos": "noun", "gender": "n", "article": "das", "meaning": "pop-up (window or temporary store)", "example": "Ein lästiges Pop-up verdeckte den gesamten Artikel auf meinem Bildschirm.", "exampleEn": "An annoying pop-up covered the entire article on my screen.", "explanation": "Neuter loanword (das Pop-up; plural: die Pop-ups)."},
        "de-b1-1172": {"pos": "noun", "gender": "m", "article": "der", "meaning": "wow factor, wow effect", "example": "Die neue Architektur sorgt schon beim Betreten der Halle für einen echten Wow-Effekt.", "exampleEn": "The new architecture creates a real wow effect as soon as you enter the hall.", "explanation": "Masculine compound noun (der Wow-Effekt)."},
        "de-b1-0774": {"pos": "noun", "gender": "n", "article": "das", "meaning": "electronic prescription (e-prescription)", "example": "In deutschen Apotheken kann man Medikamente jetzt bequem per E-Rezept abholen.", "exampleEn": "In German pharmacies you can now conveniently pick up medication using an e-prescription.", "explanation": "Neuter modern healthcare noun (das E-Rezept; plural: die E-Rezepte)."},
        "de-b1-0666": {"pos": "noun", "gender": "f", "article": "die", "meaning": "cost-benefit analysis", "example": "Vor jeder großen Investition erstellt das Team eine gründliche Kosten-Nutzen-Analyse.", "exampleEn": "Before any major investment the team prepares a thorough cost-benefit analysis.", "explanation": "Feminine business compound noun (die Kosten-Nutzen-Analyse)."},
        "de-b1-0253": {"pos": "noun", "gender": "n", "article": "das", "meaning": "startup (young tech/growth company)", "example": "Das junge Start-up aus Berlin entwickelt Software für erneuerbare Energien.", "exampleEn": "The young startup from Berlin develops software for renewable energy.", "explanation": "Neuter business noun (das Start-up; plural: die Start-ups)."},
        "de-b1-0157": {"pos": "noun", "gender": "n", "article": "das", "meaning": "submarine", "example": "Im Museum können Besucher ein echtes historisches U-Boot von innen besichtigen.", "exampleEn": "At the museum visitors can tour a real historic submarine from the inside.", "explanation": "Neuter noun (das U-Boot, short for Unterseeboot; plural: die U-Boote)."},
        "de-b1-0147": {"pos": "noun", "gender": "m", "article": "der", "meaning": "American, US citizen", "example": "Immer mehr US-Amerikaner studieren für ein Masterprogramm in Deutschland.", "exampleEn": "More and more Americans are studying for a master's program in Germany.", "explanation": "Masculine noun (der US-Amerikaner; feminine: die US-Amerikanerin)."},
        "de-b1-0038": {"pos": "noun", "gender": "m", "article": "der", "meaning": "co-author", "example": "Als Co-Autor war er für die statistische Auswertung der Studie zuständig.", "exampleEn": "As co-author he was responsible for the statistical analysis of the study.", "explanation": "Masculine noun (der Co-Autor; feminine: die Co-Autorin)."},
        "de-b1-0053": {"pos": "noun", "gender": "n", "article": "das", "meaning": "neck-and-neck race, close contest", "example": "Die beiden Favoriten lieferten sich bis zur Ziellinie ein spannendes Kopf-an-Kopf-Rennen.", "exampleEn": "The two favorites fought an exciting neck-and-neck race right to the finish line.", "explanation": "Neuter idiomatic compound noun (das Kopf-an-Kopf-Rennen)."},
        "de-b1-1578": {"pos": "noun", "gender": "f", "article": "die", "meaning": "the Old World (Europe, Asia, Africa)", "example": "Im Geschichtsunterricht vergleichen wir Handelsrouten zwischen der Neuen und der Alten Welt — die Alte Welt war das Zentrum.", "exampleEn": "In history class we compare trade routes between the New and Old World — the Old World was the center.", "explanation": "Feminine historical phrase (die Alte Welt)."},
        "de-b1-0330": {"pos": "noun", "gender": "f", "article": "die", "meaning": "design, layout, shaping, arrangement", "example": "Die klare Gestaltung der Präsentation half dem Publikum, alle Zahlen sofort zu verstehen.", "exampleEn": "The clear design of the presentation helped the audience grasp all figures immediately.", "explanation": "Feminine -ung noun (die Gestaltung) from 'gestalten' (to shape/design)."},
        "de-b1-0574": {"pos": "noun", "gender": "m", "article": "der", "meaning": "keel (of a ship); Kiel (German port city)", "example": "Der schwere Kiel stabilisiert das Segelboot selbst bei starkem Seitenwind.", "exampleEn": "The heavy keel stabilizes the sailboat even in strong crosswinds.", "explanation": "Masculine noun (der Kiel; plural: die Kiele); also the capital city of Schleswig-Holstein."},
        "de-b1-0416": {"pos": "noun", "gender": "n", "article": "das", "meaning": "event, organized occasion", "example": "Für das internationale Event im Oktober haben sich über fünfhundert Gäste angemeldet.", "exampleEn": "Over five hundred guests registered for the international event in October.", "explanation": "Neuter loanword (das Event; plural: die Events)."},
        "de-b1-0731": {"pos": "noun", "gender": "m", "article": "der", "meaning": "clue, basis, point of reference", "example": "Die alten Dokumente boten einen ersten Anhalt für die weitere Forschung.", "exampleEn": "The old documents offered an initial clue for further research.", "explanation": "Masculine noun (der Anhalt; more commonly 'der Anhaltspunkt')."},
        "de-b1-0751": {"pos": "noun", "gender": "f", "article": "die", "meaning": "expanse, distance, width", "example": "Vom Gipfel aus genossen wir die beeindruckende Weite der Berglandschaft.", "exampleEn": "From the summit we enjoyed the impressive expanse of the mountain landscape.", "explanation": "Feminine noun (die Weite; plural: die Weiten) from the adjective 'weit'."},
        "de-b1-0877": {"pos": "noun", "gender": "n", "article": "das", "meaning": "set, kit; film set", "example": "Das neue Werkzeug-Set oder Set enthält alle wichtigen Größen für Reparaturen.", "exampleEn": "The new set contains all the essential sizes for repairs.", "explanation": "Neuter loanword (das Set; plural: die Sets)."},
        "de-b1-0879": {"pos": "noun", "gender": "m", "article": "der", "meaning": "suction, pull, undertow, draw", "example": "Die Geschichte entwickelt schon ab dem ersten Kapitel einen starken Sog.", "exampleEn": "The story develops a strong pull right from the first chapter.", "explanation": "Masculine noun (der Sog) used both physically (undertow/suction) and figuratively (captivating pull)."},
        "de-b1-0937": {"pos": "noun", "gender": "f", "article": "die", "meaning": "arena, stadium", "example": "Die neue Arena fasst zwanzigtausend Zuschauer für Konzerte und Sportspiele.", "exampleEn": "The new arena holds twenty thousand spectators for concerts and sports games.", "explanation": "Feminine noun (die Arena; plural: die Arenen)."},
        "de-b1-1226": {"pos": "noun", "gender": "m", "article": "der", "meaning": "matchday, game day", "example": "Am letzten Spieltag der Saison fiel die Entscheidung erst in der Nachspielzeit.", "exampleEn": "On the final matchday of the season the decision came only in stoppage time.", "explanation": "Masculine sports noun (der Spieltag; plural: die Spieltage)."},
        "de-b1-1217": {"pos": "noun", "gender": "f", "article": "die", "meaning": "action (excitement, movie genre)", "example": "Der Thriller bietet viel Action, vergisst aber die ruhigen Charaktermomente nicht.", "exampleEn": "The thriller offers plenty of action without forgetting quiet character moments.", "explanation": "Feminine uncountable loanword (die Action)."},
        "de-b1-0880": {"pos": "noun", "gender": "m", "article": "der", "meaning": "sound, audio quality", "example": "Diese Kopfhörer überzeugen durch einen sehr klaren und ausgewogenen Sound.", "exampleEn": "These headphones stand out for a very clear and balanced sound.", "explanation": "Masculine loanword (der Sound; plural: die Sounds)."},
        "de-b1-1471": {"pos": "noun", "gender": "m", "article": "der", "meaning": "support, technical customer support", "example": "Der technische Support hat mein Anliegen innerhalb von zwanzig Minuten gelöst.", "exampleEn": "Technical support resolved my issue within twenty minutes.", "explanation": "Masculine loanword (der Support), standard in IT and customer service."},
    },
    "es": {
        "es-b1-0673": {"pos": "noun", "gender": "m/f", "article": "el/la", "meaning": "soldier", "example": "El joven soldado regresó a su pueblo después de cumplir el servicio.", "exampleEn": "The young soldier returned to his hometown after completing his service.", "explanation": "Common-gender noun (el/la soldado; plural: los/las soldados)."},
        "es-b1-0136": {"pos": "noun", "gender": "f", "article": "la", "meaning": "magic, charm", "example": "La magia de este teatro antiguo se siente desde que entras en la sala.", "exampleEn": "The magic of this old theater is felt as soon as you enter the hall.", "explanation": "Feminine noun (la magia); used literally and figuratively for charm/enchantment."},
        "es-b1-0159": {"pos": "noun", "gender": "f", "article": "la", "meaning": "release, liberation, freeing", "example": "El ejercicio regular estimula la liberación de endorfinas y mejora el ánimo.", "exampleEn": "Regular exercise stimulates the release of endorphins and improves mood.", "explanation": "Feminine noun (la liberación) covering both political liberation and scientific/chemical release."},
        "es-b1-0281": {"pos": "noun", "gender": "f", "article": "la", "meaning": "inspection, checkup, review, revision", "example": "Llevé el coche al taller para pasar la revisión anual antes del viaje.", "exampleEn": "I took the car to the garage for its annual inspection before the trip.", "explanation": "Feminine noun (la revisión): medical checkup, vehicle inspection, or text review."},
        "es-b1-0322": {"pos": "noun", "gender": "m", "article": "el", "meaning": "agency, official body, organization; living organism", "example": "Un organismo internacional supervisará la transparencia del proceso.", "exampleEn": "An international agency will oversee the transparency of the process.", "explanation": "Masculine noun (el organismo) used for both public institutions/bodies and biological organisms."},
        "es-b1-0481": {"pos": "noun", "gender": "m", "article": "el", "meaning": "mate (South American herbal tea); checkmate; matte finish", "example": "En Argentina y Uruguay es muy habitual compartir un mate entre amigos.", "exampleEn": "In Argentina and Uruguay it is very common to share a mate among friends.", "explanation": "Masculine noun (el mate): herbal infusion, chess 'jaque mate' (checkmate), or matte finish."},
        "es-b1-0573": {"pos": "noun", "gender": "f", "article": "la", "meaning": "integration, merging, inclusion", "example": "El curso de idioma facilita la integración de los recién llegados en la ciudad.", "exampleEn": "The language course facilitates the integration of newcomers into the city.", "explanation": "Feminine noun (la integración)."},
        "es-b1-0582": {"pos": "noun", "gender": "f", "article": "la", "meaning": "conception, notion, design, view", "example": "Su concepción de la arquitectura combina materiales tradicionales con eficiencia energética.", "exampleEn": "Her conception of architecture combines traditional materials with energy efficiency.", "explanation": "Feminine noun (la concepción) for a concept, design, or biological conception."},
        "es-b1-0620": {"pos": "noun", "gender": "m", "article": "el", "meaning": "pact, agreement, deal", "example": "Los socios firmaron un pacto claro para repartir las responsabilidades.", "exampleEn": "The partners signed a clear agreement to divide responsibilities.", "explanation": "Masculine noun (el pacto; plural: los pactos)."},
        "es-b1-0631": {"pos": "noun", "gender": "m", "article": "el", "meaning": "increase, rise, growth", "example": "El informe destaca un incremento notable en el uso del tren de cercanías.", "exampleEn": "The report highlights a notable increase in commuter train usage.", "explanation": "Masculine noun (el incremento); formal synonym of 'aumento'."},
        "es-b1-0634": {"pos": "noun", "gender": "f", "article": "la", "meaning": "execution, carrying out, fulfillment, film directing", "example": "La realización de este estudio llevó seis meses de entrevistas y análisis.", "exampleEn": "Carrying out this study took six months of interviews and analysis.", "explanation": "Feminine noun (la realización) from 'realizar' (to carry out/produce)."},
        "es-b1-0638": {"pos": "noun", "gender": "f", "article": "la", "meaning": "ID, identification", "example": "Por favor, muestre una identificación oficial en la entrada del edificio.", "exampleEn": "Please show an official ID at the building entrance.", "explanation": "Feminine noun (la identificación) used for ID documents and the act of identifying."},
        "es-b1-0639": {"pos": "noun", "gender": "f", "article": "la", "meaning": "playback (audio/video); reproduction, copy", "example": "Pulsa este botón para pausar la reproducción del vídeo durante la clase.", "exampleEn": "Press this button to pause video playback during class.", "explanation": "Feminine noun (la reproducción) used for media playback, art copies, and biology."},
        "es-b1-0643": {"pos": "noun", "gender": "f", "article": "la", "meaning": "assessment, evaluation, exam", "example": "La evaluación final incluye una prueba escrita y una entrevista breve.", "exampleEn": "The final assessment includes a written test and a brief interview.", "explanation": "Feminine noun (la evaluación; plural: las evaluaciones)."},
        "es-b1-0683": {"pos": "noun", "gender": "m", "article": "el", "meaning": "fuel (noun); flammable, combustible (adj.)", "example": "El precio del combustible influye directamente en el coste del transporte.", "exampleEn": "The price of fuel directly affects transportation costs.", "explanation": "Very common masculine noun (el combustible = fuel) and adjective ('combustible/flammable')."},
        "es-b1-0721": {"pos": "adj", "gender": "adj", "article": "", "meaning": "virtual, online", "example": "Asistimos a una reunión virtual con colegas de cuatro husos horarios distintos.", "exampleEn": "We attended a virtual meeting with colleagues from four different time zones.", "explanation": "Invariable adjective for gender (plural: virtuales)."},
        "es-b1-0802": {"pos": "adj", "gender": "adj", "article": "", "meaning": "happy, glad, pleased", "example": "Estoy muy contento con los resultados que logramos este trimestre.", "exampleEn": "I am very happy with the results we achieved this quarter.", "explanation": "Core emotion adjective paired with 'estar' ('estar contento/contenta con' = to be pleased with)."},
        "es-b1-0820": {"pos": "noun", "gender": "m", "article": "el", "meaning": "pattern, standard; boss, employer; skipper", "example": "Los analistas detectaron un patrón claro en las ventas de fin de semana.", "exampleEn": "Analysts detected a clear pattern in weekend sales.", "explanation": "Masculine noun (el patrón; plural: los patrones) — means pattern, boss/owner, or patron saint."},
        "es-b1-0825": {"pos": "noun", "gender": "f", "article": "la", "meaning": "guidance, counseling, direction, orientation", "example": "La universidad ofrece orientación profesional gratuita a todos sus graduados.", "exampleEn": "The university offers free career guidance to all its graduates.", "explanation": "Feminine noun (la orientación) used for guidance, career advice, and spatial direction."},
        "es-b1-0870": {"pos": "noun", "gender": "f", "article": "la", "meaning": "censorship; strong criticism", "example": "Los periodistas defendieron la libertad de prensa frente a cualquier forma de censura.", "exampleEn": "The journalists defended press freedom against any form of censorship.", "explanation": "Feminine noun (la censura)."},
        "es-b1-0923": {"pos": "noun", "gender": "m", "article": "el", "meaning": "criterion, standard; judgment, discretion", "example": "La transparencia fue el criterio principal para seleccionar al proveedor.", "exampleEn": "Transparency was the main criterion for selecting the supplier.", "explanation": "Masculine noun (el criterio; 'tener buen criterio' = to have good judgment)."},
        "es-b1-1021": {"pos": "adj", "gender": "adj", "article": "", "meaning": "youth, young, juvenile", "example": "El albergue juvenil del centro ofrece habitaciones limpias a buen precio.", "exampleEn": "The downtown youth hostel offers clean rooms at a good price.", "explanation": "Adjective invariable for gender (plural: juveniles); 'literatura juvenil' = young-adult fiction."},
        "es-b1-1023": {"pos": "noun", "gender": "f", "article": "la", "meaning": "demonstration, protest, rally; display", "example": "Miles de ciudadanos participaron en una manifestación pacífica por el clima.", "exampleEn": "Thousands of citizens took part in a peaceful climate demonstration.", "explanation": "Feminine noun (la manifestación): primarily a street protest/rally in daily news Spanish."},
        "es-b1-1301": {"pos": "noun", "gender": "f", "article": "la", "meaning": "well-to-do people, upper-class folks", "example": "En aquella novela costumbrista se retrata a la gente bien del siglo XIX.", "exampleEn": "That social novel portrays the well-to-do folks of the 19th century.", "explanation": "Feminine singular collective phrase (la gente bien)."},
        "es-b1-1343": {"pos": "noun", "gender": "f", "article": "la", "meaning": "the high life, the good life", "example": "Tras jubilarse en la costa, disfrutan de la gran vida sin prisas.", "exampleEn": "After retiring on the coast, they enjoy the good life without rushing.", "explanation": "Feminine idiom ('darse la gran vida' = to live the high life)."},
        "es-b1-1352": {"pos": "pron", "gender": "pron", "article": "", "meaning": "the same amount, likewise, the same thing", "example": "Yo ahorré doscientos euros este mes y mi hermana hizo otro tanto.", "exampleEn": "I saved two hundred euros this month and my sister did the same.", "explanation": "Idiomatic phrase ('hacer otro tanto' = to do likewise / the same amount)."},
        "es-b1-1380": {"pos": "noun", "gender": "f", "article": "la", "meaning": "city-state", "example": "Singapur es hoy una ciudad estado moderna con una economía muy abierta.", "exampleEn": "Singapore is today a modern city-state with a very open economy.", "explanation": "Feminine compound noun (una ciudad estado, ciudades estado)."},
        "es-b1-1404": {"pos": "noun", "gender": "m", "article": "el", "meaning": "developed world, First World", "example": "El debate comparó las infraestructuras sanitarias del primer mundo con otras regiones.", "exampleEn": "The debate compared healthcare infrastructure of the developed world with other regions.", "explanation": "Masculine noun phrase (el primer mundo)."},
        "es-b1-1407": {"pos": "pron", "gender": "pron", "article": "", "meaning": "half the world, everyone, tons of people", "example": "Con ese vídeo viral ya lo conoce medio mundo en internet.", "exampleEn": "With that viral video half the world already knows him online.", "explanation": "Idiomatic phrase taking a 3rd-person singular verb ('medio mundo lo sabe')."},
        "es-b1-1422": {"pos": "noun", "gender": "m", "article": "el", "meaning": "know-how, expertise, craftsmanship", "example": "El taller combina diseño contemporáneo con el saber hacer de los artesanos.", "exampleEn": "The workshop combines contemporary design with the craftsmen's know-how.", "explanation": "Masculine nominalized phrase (el saber hacer), equivalent to French 'savoir-faire'."},
        "es-b1-1507": {"pos": "noun", "gender": "f", "article": "la", "meaning": "royal household, royal family", "example": "La casa real publicó la agenda oficial de visitas para la próxima primavera.", "exampleEn": "The royal household published the official schedule of visits for next spring.", "explanation": "Feminine noun phrase (la casa real)."},
        "es-b1-1508": {"pos": "noun", "gender": "m", "article": "el", "meaning": "midpoint, middle ground, compromise", "example": "Después de negociar dos horas, encontramos un punto medio aceptable para ambos.", "exampleEn": "After negotiating for two hours, we found a middle ground acceptable to both.", "explanation": "Masculine noun phrase (un punto medio = middle ground / midpoint)."},
        "es-b1-1523": {"pos": "noun", "gender": "m", "article": "el", "meaning": "social group", "example": "La encuesta analizó los hábitos de lectura de cada grupo social.", "exampleEn": "The survey analyzed the reading habits of each social group.", "explanation": "Masculine noun phrase (un grupo social, grupos sociales)."},
        "es-b1-1524": {"pos": "noun", "gender": "m", "article": "el", "meaning": "general public, mainstream audience", "example": "El documental explica temas científicos complejos de forma clara para el gran público.", "exampleEn": "The documentary explains complex scientific topics clearly for the general public.", "explanation": "Masculine noun phrase (el gran público)."},
        "es-b1-1530": {"pos": "noun", "gender": "f", "article": "la", "meaning": "in-laws (spouse's family)", "example": "En Navidad solemos cenar primero con mis padres y luego con mi familia política.", "exampleEn": "At Christmas we usually dine first with my parents and then with my in-laws.", "explanation": "Feminine noun phrase (la familia política); 'político/a' marks in-law relatives in Spanish."},
        "es-b1-1543": {"pos": "noun", "gender": "f", "article": "la", "meaning": "national security", "example": "El comité parlamentario debatió nuevas medidas de ciberseguridad y seguridad nacional.", "exampleEn": "The parliamentary committee debated new cybersecurity and national security measures.", "explanation": "Feminine noun phrase (la seguridad nacional)."},
        "es-b1-1545": {"pos": "noun", "gender": "m", "article": "el", "meaning": "good money, a fair sum of money", "example": "Ese trabajo técnico exige experiencia, pero paga un buen dinero.", "exampleEn": "That technical job requires experience, but it pays good money.", "explanation": "Masculine everyday phrase (buen dinero = a substantial amount of money)."},
        "es-b1-1548": {"pos": "noun", "gender": "m", "article": "el", "meaning": "base year (economics / statistics)", "example": "Para calcular la inflación real, el índice toma 2020 como año base.", "exampleEn": "To calculate real inflation, the index uses 2020 as the base year.", "explanation": "Masculine economics/finance term (el año base)."},
        "es-b1-1561": {"pos": "noun", "gender": "m", "article": "el", "meaning": "general ledger (accounting)", "example": "El auditor revisó todos los asientos del libro mayor antes del cierre anual.", "exampleEn": "The auditor reviewed every entry in the general ledger before the annual close.", "explanation": "Masculine accounting term (el libro mayor)."},
        "es-b1-0039": {"pos": "noun", "gender": "f", "article": "la", "meaning": "average lifespan; half-life (physics)", "example": "La vida media de una batería depende en gran medida de cómo se carga.", "exampleEn": "The average lifespan of a battery depends largely on how it is charged.", "explanation": "Feminine technical/science phrase (la vida media)."},
        "es-b1-0040": {"pos": "noun", "gender": "f", "article": "la", "meaning": "registered company name, legal business name", "example": "Indique la razón social y el número fiscal de la empresa en la factura.", "exampleEn": "Include the legal business name and tax ID of the company on the invoice.", "explanation": "Feminine business/legal term (la razón social)."},
    },
}

# ---------------------------------------------------------------------------
# 2. CONFIRMED JUNK / SLANG / PROPER-NOUN B1 SLOTS TO REPLACE IN-PLACE (41 slots)
# ---------------------------------------------------------------------------
JUNK_IDS = {
    "fr": [
        "fr-b1-1130", "fr-b1-1151", "fr-b1-1155", "fr-b1-1083", "fr-b1-1090",
        "fr-b1-1103", "fr-b1-1029", "fr-b1-1033", "fr-b1-1036", "fr-b1-1485",
        "fr-b1-1540", "fr-b1-0077",
    ],
    "de": [
        "de-b1-1228", "de-b1-0994", "de-b1-0606", "de-b1-0558", "de-b1-0559",
        "de-b1-0686", "de-b1-0415", "de-b1-0418", "de-b1-0078", "de-b1-0298",
        "de-b1-0179", "de-b1-0082", "de-b1-1598", "de-b1-1587", "de-b1-1229",
        "de-b1-0507", "de-b1-0729", "de-b1-1020", "de-b1-1366", "de-b1-0557",
        "de-b1-1218",
    ],
    "es": [
        "es-b1-0288", "es-b1-0440", "es-b1-0704", "es-b1-1154",
        "es-b1-0339", "es-b1-0128", "es-b1-1463", "es-b1-1395",
    ],
}

# ---------------------------------------------------------------------------
# 3. CURATED CEFR B1 REPLACEMENT BANKS (generous surplus, verbatim target in example)
# ---------------------------------------------------------------------------
REPLACEMENT_BANKS = {
    "fr": [
        ("en revanche", "adv", "adv", "", "/ɑ̃ ʁə.vɑ̃ʃ/", "on the other hand, however", "Le vol est cher ; en revanche, il est direct et très ponctuel.", "The flight is expensive; on the other hand, it is direct and very punctual.", "Polite, formal contrast connector ideal for DELF B1/B2 essays and discussions."),
        ("malgré tout", "adv", "adv", "", "/mal.ɡʁe tu/", "despite everything, nevertheless", "La météo était incertaine ; malgré tout, nous avons maintenu la sortie.", "The weather was uncertain; despite everything, we kept the outing.", "Strong B1 concession marker meaning 'all the same'."),
        ("au fur et à mesure", "adv", "adv", "", "/o fyʁ e a mə.zyʁ/", "gradually, progressively, as things go", "Tes réflexes s'améliorent au fur et à mesure que tu pratiques.", "Your reflexes improve gradually as you practice.", "High-frequency B1-B2 idiom expressing steady progression."),
        ("à condition que", "conj", "conj", "", "/a kɔ̃.di.sjɔ̃ kə/", "provided that, on condition that", "Je peux t'aider ce soir à condition que tu prépares tes questions.", "I can help you tonight provided that you prepare your questions.", "Always triggers the subjunctive mood (à condition que + subjonctif)."),
        ("afin de", "prep", "prep", "", "/a.fɛ̃ də/", "in order to, so as to", "Elle relit chaque rapport afin de corriger les moindres erreurs.", "She proofreads every report in order to fix the slightest mistakes.", "Formal equivalent of 'pour + infinitive' when the subject is the same."),
        ("bien que", "conj", "conj", "", "/bjɛ̃ kə/", "although, even though", "Bien que le programme soit dense, il reste très motivant.", "Although the program is intensive, it remains very motivating.", "Core B1 concession conjunction — always followed by the subjunctive."),
        ("tandis que", "conj", "conj", "", "/tɑ̃.di kə/", "whereas, while", "Mon frère préfère le calme, tandis que j'aime l'animation des grandes villes.", "My brother prefers quiet, whereas I like the energy of big cities.", "Expresses either contrast ('whereas') or simultaneity ('while') with the indicative."),
        ("dès que", "conj", "conj", "", "/dɛ kə/", "as soon as", "Préviens-moi dès que tu reçois la réponse de l'université.", "Let me know as soon as you receive the university's reply.", "Takes the future tense in French when referring to future events."),
        ("en dépit de", "prep", "prep", "", "/ɑ̃ de.pi də/", "in spite of, despite", "En dépit de la concurrence, la petite librairie garde une clientèle fidèle.", "In spite of competition, the small bookstore keeps a loyal clientele.", "Formal synonym of 'malgré'."),
        ("quant à", "prep", "prep", "", "/kɑ̃.t‿a/", "as for, regarding", "Quant à la logistique, notre équipe s'en occupera dès lundi.", "As for logistics, our team will handle it starting Monday.", "Clean discourse pivot for introducing a new topic (contracts to 'quant au / aux')."),
        ("d'une part", "adv", "adv", "", "/d‿yn paʁ/", "on the one hand", "D'une part, le télétravail économise du temps de trajet chaque matin.", "On the one hand, remote work saves commuting time every morning.", "Paired with 'd'autre part' to structure balanced B1 arguments."),
        ("d'autre part", "adv", "adv", "", "/d‿otʁ paʁ/", "on the other hand, moreover", "D'autre part, le travail au bureau facilite les échanges spontanés.", "On the other hand, working at the office facilitates spontaneous exchanges.", "Counterpart to 'd'une part' in structured essays and speeches."),
        ("en ce qui concerne", "prep", "prep", "", "/ɑ̃ sə ki kɔ̃.sɛʁn/", "regarding, as far as ... is concerned", "En ce qui concerne le budget, toutes les dépenses restent maîtrisées.", "Regarding the budget, all expenses remain under control.", "Polished B1-B2 transitional phrase for reports and oral exams."),
        ("au cours de", "prep", "prep", "", "/o kuʁ də/", "during, in the course of", "Plusieurs pistes intéressantes ont émergé au cours de la discussion.", "Several interesting ideas emerged during the discussion.", "Formal alternative to 'pendant' (contracts to 'au cours du / des')."),
        ("à long terme", "adv", "adv", "", "/a lɔ̃ tɛʁm/", "in the long term, long-term", "Apprendre une seconde langue étrangère reste très rentable à long terme.", "Learning a second foreign language remains very rewarding in the long term.", "Key analytical phrase; opposite of 'à court terme'."),
        ("à court terme", "adv", "adv", "", "/a kuʁ tɛʁm/", "in the short term, short-term", "Cette solution dépanne à court terme, mais il faudra moderniser le système.", "This solution helps in the short term, but we will need to modernize the system.", "Analytical phrase contrasting with 'à long terme'."),
        ("en moyenne", "adv", "adv", "", "/ɑ̃ mwa.jɛn/", "on average", "Je lis en moyenne vingt pages de français chaque soir.", "I read on average twenty pages of French every evening.", "Essential statistical and everyday phrase."),
        ("à vrai dire", "adv", "adv", "", "/a vʁɛ diʁ/", "to tell the truth, actually", "À vrai dire, je ne m'attendais pas à une réponse aussi rapide.", "To tell the truth, I was not expecting such a quick reply.", "Natural conversational B1 discourse marker."),
        ("tout compte fait", "adv", "adv", "", "/tu kɔ̃t fɛ/", "all things considered, after all", "Tout compte fait, prendre le train de nuit était la meilleure option.", "All things considered, taking the night train was the best option.", "Idiomatic phrase for summing up a decision."),
        ("se rendre compte", "verb", "verb", "", "/sə ʁɑ̃dʁ kɔ̃t/", "to realize (se rendre compte de)", "En voyageant seul, on finit par se rendre compte de ses propres ressources.", "When traveling alone, one ends up realizing one's own resourcefulness.", "Essential B1 reflexive idiom ('je me suis rendu compte que...' — 'rendu' stays invariable)."),
        ("faire preuve de", "verb", "verb", "", "/fɛʁ pʁœv də/", "to show, to demonstrate (a quality)", "Pour négocier efficacement, il faut faire preuve de calme et d'écoute.", "To negotiate effectively, one must show calm and attentiveness.", "Followed by a bare noun without article (faire preuve de patience / courage)."),
        ("mettre en valeur", "verb", "verb", "", "/mɛtʁ ɑ̃ va.lœʁ/", "to highlight, to showcase, to enhance", "Un bon CV doit mettre en valeur vos résultats chiffrés.", "A good resume must highlight your quantified results.", "High-frequency professional and cultural idiom."),
        ("valoir la peine", "verb", "verb", "", "/va.lwaʁ la pɛn/", "to be worth it, to be worthwhile", "Ce détour par la côte va vraiment valoir la peine pour la vue.", "This detour along the coast is really going to be worth it for the view.", "Usually used impersonally: 'Ça vaut la peine' / 'Il vaut la peine de...'."),
        ("marché du travail", "noun", "m", "le", "/maʁ.ʃe dy tʁa.vaj/", "job market, labor market", "Le marché du travail évolue rapidement avec l'essor de l'analyse de données.", "The job market is evolving rapidly with the rise of data analytics.", "Masculine economics/career phrase (le marché du travail)."),
        ("pouvoir d'achat", "noun", "m", "le", "/pu.vwaʁ d‿a.ʃa/", "purchasing power", "L'inflation pèse directement sur le pouvoir d'achat des ménages.", "Inflation weighs directly on households' purchasing power.", "Masculine economic term constantly used in French news."),
        ("qualité de vie", "noun", "f", "la", "/ka.li.te də vi/", "quality of life", "Beaucoup de jeunes diplômés recherchent un meilleur équilibre et une vraie qualité de vie.", "Many young graduates look for better balance and real quality of life.", "Feminine noun phrase (la qualité de vie)."),
        ("développement durable", "noun", "m", "le", "/dev.lɔp.mɑ̃ dy.ʁabl/", "sustainable development", "L'entreprise intègre désormais le développement durable dans toute sa stratégie.", "The company now integrates sustainable development across its entire strategy.", "Masculine B1/B2 policy and business term."),
        ("bilan carbone", "noun", "m", "le", "/bi.lɑ̃ kaʁ.bɔn/", "carbon footprint, carbon assessment", "Voyager en train plutôt qu'en avion réduit fortement votre bilan carbone.", "Traveling by train rather than plane sharply reduces your carbon footprint.", "Masculine environmental term (un bilan carbone)."),
    ],
    "de": [
        ("im Gegensatz zu", "prep", "prep", "", "/ɪm ˈɡeːɡn̩ˌzats tsuː/", "in contrast to, unlike", "Im Gegensatz zu gestern ist der Himmel heute völlig klar.", "In contrast to yesterday, the sky is completely clear today.", "Always takes the Dative case; key B1-B2 comparison connector."),
        ("im Vergleich zu", "prep", "prep", "", "/ɪm fɛɐ̯ˈɡlaɪ̯ç tsuː/", "compared with, in comparison to", "Im Vergleich zu anderen Großstädten sind die Wege hier sehr kurz.", "Compared with other big cities, the distances here are very short.", "Takes the Dative case; essential for charts, reports, and essays."),
        ("im Laufe", "prep", "prep", "", "/ɪm ˈlaʊ̯fə/", "in the course of, over the course of", "Im Laufe der Woche erhalten alle Bewerber eine verbindliche Rückmeldung.", "Over the course of the week all applicants receive a definitive reply.", "Takes the Genitive case ('im Laufe des Jahres / der Zeit')."),
        ("in Bezug auf", "prep", "prep", "", "/ɪn bəˈtsuːk aʊ̯f/", "regarding, with respect to", "In Bezug auf die Kosten müssen wir noch zwei Angebote vergleichen.", "With respect to costs, we still have to compare two quotes.", "Takes the Accusative case; formal business and academic connector."),
        ("im Hinblick auf", "prep", "prep", "", "/ɪm ˈhɪnblɪk aʊ̯f/", "with regard to, in view of", "Im Hinblick auf die Prüfung üben wir täglich Hörverstehen und Schreiben.", "In view of the exam we practice listening and writing daily.", "Formal B1-B2 prepositional phrase taking the Accusative."),
        ("abgesehen von", "prep", "prep", "", "/ˈapɡəˌzeːən fɔn/", "apart from, aside from", "Abgesehen von einer kurzen Verspätung verlief die Reise reibungslos.", "Apart from a brief delay, the trip went smoothly.", "Takes the Dative case ('abgesehen davon' = apart from that)."),
        ("auf der einen Seite", "adv", "adv", "", "/aʊ̯f deːɐ̯ ˈaɪ̯nən ˈzaɪ̯tə/", "on the one hand", "Auf der einen Seite spart Homeoffice viel Zeit im Berufsverkehr.", "On the one hand, remote work saves a lot of time in rush-hour traffic.", "Paired with 'auf der anderen Seite' for balanced arguments."),
        ("auf der anderen Seite", "adv", "adv", "", "/aʊ̯f deːɐ̯ ˈandəʁən ˈzaɪ̯tə/", "on the other hand", "Auf der anderen Seite fehlt manchen Mitarbeitern der persönliche Austausch.", "On the other hand, some employees miss face-to-face interaction.", "Counterpart to 'auf der einen Seite'."),
        ("meiner Meinung nach", "adv", "adv", "", "/ˈmaɪ̯nɐ ˈmaɪ̯nʊŋ naːx/", "in my opinion", "Meiner Meinung nach lernt man Vokabeln am besten im echten Kontext.", "In my opinion one learns vocabulary best in real context.", "Postposition 'nach' with dative; occupies Position 1 before the conjugated verb."),
        ("zum einen", "adv", "adv", "", "/tsʊm ˈaɪ̯nən/", "for one thing, on the one hand", "Dieses Buch hilft zum einen beim Wortschatz und zum anderen bei der Grammatik.", "This book helps on the one hand with vocabulary and on the other with grammar.", "Concise formal pair: 'zum einen ... zum anderen'."),
        ("zum anderen", "adv", "adv", "", "/tsʊm ˈandəʁən/", "for another thing, on the other hand", "Der Kurs ist flexibel und zum anderen preislich sehr fair.", "The course is flexible and on the other hand very fairly priced.", "Pairs with 'zum einen'."),
        ("nach wie vor", "adv", "adv", "", "/naːx viː foːɐ̯/", "still, as before, unchanged", "Trotz digitaler Bücher sind gedruckte Romane nach wie vor sehr beliebt.", "Despite digital books, printed novels are still very popular.", "High-frequency B1-B2 adverbial idiom."),
        ("mehr oder weniger", "adv", "adv", "", "/meːɐ̯ ˈoːdɐ ˈveːnɪɡɐ/", "more or less", "Das Projekt ist mehr oder weniger abgeschlossen; es fehlen nur noch Details.", "The project is more or less finished; only a few details are missing.", "Everyday moderating expression."),
        ("früher oder später", "adv", "adv", "", "/ˈfʁyːɐ ˈoːdɐ ˈʃpɛːtɐ/", "sooner or later", "Früher oder später zahlt sich tägliche Disziplin immer aus.", "Sooner or later daily discipline always pays off.", "Common idiomatic time phrase."),
        ("hin und wieder", "adv", "adv", "", "/hɪn ʊnt ˈviːdɐ/", "every now and then, occasionally", "Hin und wieder gönne ich mir am Sonntag einen langen Spaziergang am See.", "Every now and then I treat myself to a long walk by the lake on Sunday.", "Natural synonym of 'ab und zu'."),
        ("in erster Linie", "adv", "adv", "", "/ɪn ˈeːɐ̯stɐ ˈliːni̯ə/", "primarily, first and foremost", "Bei der Wahl der Universität achtete er in erster Linie auf die Praxisnähe.", "When choosing the university he focused primarily on practical relevance.", "Polished B1-B2 discourse phrase."),
        ("im Großen und Ganzen", "adv", "adv", "", "/ɪm ˈɡʁoːsn̩ ʊnt ˈɡantsn̩/", "on the whole, by and large", "Im Großen und Ganzen bin ich mit dem Ergebnis sehr zufrieden.", "On the whole I am very satisfied with the result.", "Essential summarizing idiom."),
        ("eine Entscheidung treffen", "verb", "verb", "", "/ˈaɪ̯nə ɛntˈʃaɪ̯dʊŋ ˈtʁɛfn̩/", "to make a decision", "Nach sorgfältiger Prüfung müssen wir heute eine Entscheidung treffen.", "After careful review we have to make a decision today.", "Core German verb-noun collocation (treffen, NOT machen)."),
        ("Rücksicht nehmen", "verb", "verb", "", "/ˈʁʏkzɪçt ˈneːmən/", "to be considerate of (Rücksicht nehmen auf)", "Im Straßenverkehr muss jeder auf schwächere Teilnehmer Rücksicht nehmen.", "In traffic everyone must be considerate of more vulnerable road users.", "Pairs with 'auf + Accusative'."),
        ("in Frage kommen", "verb", "verb", "", "/ɪn ˈfʁaːɡə ˈkɔmən/", "to be an option, to come into question", "Für diese Position werden nur Bewerber mit Praxiserfahrung in Frage kommen.", "Only applicants with practical experience will be considered for this position.", "Also spelled 'infrage kommen'."),
        ("in Kauf nehmen", "verb", "verb", "", "/ɪn kaʊ̯f ˈneːmən/", "to accept, to put up with (a trade-off)", "Wer im Zentrum wohnen will, muss oft höhere Mieten in Kauf nehmen.", "Anyone who wants to live downtown often has to accept higher rents.", "Idiomatic B1-B2 collocation for accepting a downside."),
        ("zur Sprache bringen", "verb", "verb", "", "/tsuːɐ̯ ˈʃpʁaːxə ˈbʁɪŋən/", "to bring up, to raise (a topic)", "Im nächsten Meeting möchte ich die Arbeitsbelastung offen zur Sprache bringen.", "In the next meeting I would like to openly raise the workload issue.", "Formal workplace and discussion idiom."),
        ("Wert legen", "verb", "verb", "", "/veːɐ̯t ˈleːɡn̩/", "to attach importance to (Wert legen auf)", "Viele Kunden werden künftig noch stärker Wert legen auf Nachhaltigkeit.", "Many customers will in future attach even greater importance to sustainability.", "Always paired with 'auf + Accusative'."),
        ("Kritik üben", "verb", "verb", "", "/kʁiˈtiːk ˈyːbn̩/", "to criticize, to voice criticism (an + Dat.)", "Statt pauschal Kritik üben zu wollen, brachte er konstruktive Vorschläge ein.", "Instead of wanting to issue blanket criticism, he offered constructive suggestions.", "Formal Funktionsverbgefüge taking 'an + Dative'."),
        ("Maßnahmen ergreifen", "verb", "verb", "", "/ˈmaːsnaːmən ɛɐ̯ˈɡʁaɪ̯fn̩/", "to take measures, to take action", "Die Stadt muss rechtzeitig Maßnahmen ergreifen, um die Luftqualität zu verbessern.", "The city must take measures in time to improve air quality.", "Standard news and policy collocation."),
        ("Verantwortung übernehmen", "verb", "verb", "", "/fɛɐ̯ˈʔantvɔʁtʊŋ ˈyːbɐˌneːmən/", "to take responsibility", "Gute Führungskräfte sind bereit, auch in schwierigen Phasen Verantwortung übernehmen zu können.", "Good leaders are willing to take responsibility even during difficult phases.", "High-frequency workplace and civic collocation."),
        ("einen Beitrag leisten", "verb", "verb", "", "/ˈaɪ̯nən ˈbaɪ̯tʁaːk ˈlaɪ̯stn̩/", "to make a contribution", "Jeder Einzelne kann im Alltag einen Beitrag leisten zum Klimaschutz.", "Every individual can make a contribution to climate protection in daily life.", "Standard B1-B2 verb-noun collocation (leisten + Beitrag)."),
        ("in der Lage sein", "verb", "verb", "", "/ɪn deːɐ̯ ˈlaːɡə zaɪ̯n/", "to be able to, to be in a position to", "Mit einem klaren Plan wirst du bald in der Lage sein, frei zu sprechen.", "With a clear plan you will soon be able to speak freely.", "Formal alternative to 'können' (+ zu + infinitive)."),
        ("auf dem Laufenden", "adv", "adv", "", "/aʊ̯f deːm ˈlaʊ̯fn̩dn̩/", "up to date, informed", "Ich halte dich per E-Mail über alle neuen Entwicklungen auf dem Laufenden.", "I will keep you up to date on all new developments by email.", "Common workplace idiom ('jemanden auf dem Laufenden halten')."),
        ("zu Ende gehen", "verb", "verb", "", "/tsuː ˈɛndə ˈɡeːən/", "to come to an end", "Ein ereignisreiches Jahr wird bald zu Ende gehen.", "An eventful year will soon come to an end.", "Everyday idiomatic verbal phrase."),
        ("sowohl als auch", "conj", "conj", "", "/zoˈvoːl als aʊ̯x/", "both ... and", "Die Formel 'sowohl als auch' verbindet zwei gleichwertige Punkte — sie spricht sowohl Deutsch als auch Englisch.", "The connector 'both ... and' links two equal points — she speaks both German and English.", "Two-part coordinating conjunction (sowohl X als auch Y)."),
        ("Lebensqualität", "noun", "f", "die", "/ˈleːbn̩skvaliˌtɛːt/", "quality of life", "Kurze Wege und viele Parks erhöhen die Lebensqualität in einer Stadt deutlich.", "Short commutes and plenty of parks noticeably raise the quality of life in a city.", "Feminine compound noun (die Lebensqualität)."),
        ("Arbeitsmarkt", "noun", "m", "der", "/ˈaʁbaɪ̯tsˌmaʁkt/", "job market, labor market", "Auf dem aktuellen Arbeitsmarkt sind Fachkräfte mit Datenkenntnissen sehr gefragt.", "In the current job market, specialists with data skills are in high demand.", "Masculine compound noun (der Arbeitsmarkt)."),
    ],
    "es": [
        ("a pesar de", "prep", "prep", "", "/a peˈsaɾ de/", "despite, in spite of", "A pesar de la lluvia intensa, el concierto se celebró con éxito.", "Despite the heavy rain, the concert took place successfully.", "Core B1 concession preposition ('a pesar de que' + clause)."),
        ("en cuanto a", "prep", "prep", "", "/eŋ ˈkwanto a/", "as for, regarding, concerning", "En cuanto a los gastos de viaje, la empresa cubre el billete y el hotel.", "As for travel expenses, the company covers the ticket and hotel.", "Clean B1-B2 topic-shifting connector."),
        ("con respecto a", "prep", "prep", "", "/kon resˈpekto a/", "with respect to, regarding", "Con respecto a tu propuesta, el comité dará una respuesta el viernes.", "With respect to your proposal, the committee will give an answer Friday.", "Formal equivalent of 'sobre' / 'acerca de'."),
        ("a medida que", "conj", "conj", "", "/a meˈðiða ke/", "as, to the extent that", "A medida que practicas cada día, tu comprensión auditiva mejora sin esfuerzo.", "As you practice every day, your listening comprehension improves effortlessly.", "Expresses parallel progression (equivalent to French 'au fur et à mesure que')."),
        ("mientras tanto", "adv", "adv", "", "/ˈmjentɾas ˈtanto/", "meanwhile, in the meantime", "Prepara los documentos; mientras tanto, yo reservo la sala de reuniones.", "Prepare the documents; meanwhile, I'll book the meeting room.", "Essential narrative and workflow transition."),
        ("no obstante", "adv", "adv", "", "/no oβsˈtante/", "nevertheless, however", "El calendario es ajustado; no obstante, confiamos en entregar el trabajo a tiempo.", "The schedule is tight; nevertheless, we are confident we'll deliver on time.", "Formal B1-B2 contrast connector (synonym of 'sin embargo')."),
        ("por consiguiente", "adv", "adv", "", "/poɾ konsiˈɣjente/", "consequently, therefore", "Los datos no coincidían; por consiguiente, repetimos la auditoría completa.", "The figures did not match; consequently, we repeated the entire audit.", "Formal logical consequence connector."),
        ("en definitiva", "adv", "adv", "", "/en definiˈtiβa/", "ultimately, in short, all in all", "En definitiva, la constancia diaria vale más que estudiar diez horas un solo día.", "Ultimately, daily consistency is worth more than studying ten hours on a single day.", "Polished concluding marker for DELE B1/B2 speaking and writing."),
        ("hoy en día", "adv", "adv", "", "/oj en ˈdia/", "nowadays, these days", "Hoy en día es muy fácil practicar idiomas con pódcasts y prensa digital.", "Nowadays it is very easy to practice languages with podcasts and digital press.", "High-frequency temporal phrase for opinion essays."),
        ("a largo plazo", "adv", "adv", "", "/a ˈlaɾɣo ˈplaθo/", "in the long term, long-term", "Invertir en formación continua ofrece grandes beneficios a largo plazo.", "Investing in continuous training offers major benefits in the long term.", "Core analytical phrase; opposite of 'a corto plazo'."),
        ("a corto plazo", "adv", "adv", "", "/a ˈkoɾto ˈplaθo/", "in the short term, short-term", "Esta medida alivia el problema a corto plazo, pero necesita reformas profundas.", "This measure eases the problem in the short term, but needs deep reforms.", "Analytical phrase contrasting with 'a largo plazo'."),
        ("en promedio", "adv", "adv", "", "/em pɾoˈmeðjo/", "on average", "Cada sesión de repaso dura en promedio quince minutos al día.", "Each review session lasts on average fifteen minutes per day.", "Standard statistical phrase (also 'de media' in Spain)."),
        ("tomar una decisión", "verb", "verb", "", "/toˈmaɾ ˈuna ðeθiˈsjon/", "to make a decision", "Antes de tomar una decisión definitiva, conviene escuchar todas las opiniones.", "Before making a final decision, it is wise to hear all opinions.", "Spanish uses 'tomar' (not 'hacer') with 'una decisión'."),
        ("ponerse en marcha", "verb", "verb", "", "/poˈneɾse em ˈmaɾtʃa/", "to get underway, to set off, to launch", "El nuevo servicio ferroviario va a ponerse en marcha a comienzos de junio.", "The new rail service is going to get underway at the beginning of June.", "Idiomatic B1 reflexive verbal phrase."),
        ("valer la pena", "verb", "verb", "", "/baˈleɾ la ˈpena/", "to be worth it, to be worthwhile", "Subir a pie hasta el mirador va a valer la pena por el paisaje.", "Walking up to the viewpoint is going to be worth it for the scenery.", "High-frequency idiom ('Merece la pena' is an equally common synonym)."),
        ("mercado laboral", "noun", "m", "el", "/meɾˈkaðo laβoˈɾal/", "job market, labor market", "Hablar dos idiomas extranjeros abre muchas puertas en el mercado laboral.", "Speaking two foreign languages opens many doors in the job market.", "Masculine career and economics term (el mercado laboral)."),
        ("calidad de vida", "noun", "f", "la", "/kaliˈðað de ˈβiða/", "quality of life", "El transporte eficiente y las zonas verdes mejoran la calidad de vida urbana.", "Efficient transit and green spaces improve urban quality of life.", "Feminine noun phrase (la calidad de vida)."),
    ],
}


def build_quiz_bank_index(lang: str):
    qb_path = DECKS / f"quiz-bank-{lang}.json"
    if not qb_path.exists():
        return {}
    qb = json.loads(qb_path.read_text(encoding="utf-8"))
    tok_to_sent = {}
    for entries in qb.values():
        if not isinstance(entries, list):
            continue
        for pair in entries:
            if not (isinstance(pair, (list, tuple)) and len(pair) >= 2):
                continue
            tx = str(pair[0] or "").strip()
            en = str(pair[1] or "").strip()
            if not tx or not en or is_boiler(tx) or len(tx) > 125 or len(tx) < 12 or tx[0].islower():
                continue
            if "please add" in en.lower() or "{{" in tx or "{{" in en:
                continue
            for tok in set(re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿŒœß-]+", tx.lower())):
                if tok not in tok_to_sent:
                    tok_to_sent[tok] = (tx, en)
    return tok_to_sent


def clean_b1_decks():
    for lang in ("fr", "de", "es"):
        other_words = set()
        for lv in ("a1", "a2", "b2", "c1", "c2"):
            fp = DECKS / lang / f"{lv}.json"
            if fp.exists():
                for c in json.loads(fp.read_text(encoding="utf-8")):
                    other_words.add(norm_w(c.get("word")))

        b1_path = DECKS / lang / "b1.json"
        cards = json.loads(b1_path.read_text(encoding="utf-8"))
        assert len(cards) == 1600, f"Expected 1600 cards in {lang}/b1.json, got {len(cards)}"

        junk_set = set(JUNK_IDS[lang])
        fixes = INPLACE_FIXES[lang]
        assert not (junk_set & set(fixes.keys())), f"Overlap between JUNK_IDS and INPLACE_FIXES in {lang}!"

        used_words = set(other_words)
        for c in cards:
            if c["id"] not in junk_set:
                used_words.add(norm_w(c.get("word")))

        repl_queue = []
        for row in REPLACEMENT_BANKS[lang]:
            if norm_w(row[0]) in used_words:
                continue
            repl_queue.append(row)
            used_words.add(norm_w(row[0]))

        if len(repl_queue) < len(junk_set):
            raise RuntimeError(f"Not enough unique replacements for {lang}/b1: need {len(junk_set)}, have {len(repl_queue)}")

        qb_index = build_quiz_bank_index(lang)

        fixed_cnt = 0
        replaced_cnt = 0
        harvested_cnt = 0
        gloss_cleaned = 0
        r_idx = 0

        for idx, c in enumerate(cards):
            cid = c["id"]
            if cid in fixes:
                patch = fixes[cid]
                assert c["word"].lower() in patch["example"].lower(), f"Word {c['word']!r} missing verbatim from fix example: {patch['example']!r}"
                for k, v in patch.items():
                    c[k] = v
                if "note" in c and "explanation" in patch:
                    c["note"] = patch["explanation"]
                fixed_cnt += 1
            elif cid in junk_set:
                word, pos, gender, article, ipa, meaning, ex, ex_en, expl = repl_queue[r_idx]
                r_idx += 1
                assert word.lower() in ex.lower(), f"Replacement {word!r} missing verbatim from example: {ex!r}"
                cards[idx] = {
                    "id": cid,
                    "lang": lang,
                    "level": "B1",
                    "word": word,
                    "pos": pos,
                    "gender": gender,
                    "article": article,
                    "ipa": ipa,
                    "meaning": meaning,
                    "example": ex,
                    "exampleEn": ex_en,
                    "explanation": expl,
                }
                replaced_cnt += 1
            else:
                # 1. Harvest clean real sentence from quiz-bank if still boilerplate
                if is_boiler(c.get("example", "")):
                    wl = str(c.get("word") or "").strip().lower()
                    hit = qb_index.get(wl)
                    if hit:
                        c["example"], c["exampleEn"] = hit
                        harvested_cnt += 1

                # 2. Clean duplicate comma-separated glosses & trailing truncated prepositions
                m = str(c.get("meaning") or "").strip()
                orig_m = m
                parts = [p.strip() for p in m.split(",") if p.strip()]
                dedup = []
                seen_p = set()
                for p_tok in parts:
                    pl = p_tok.lower()
                    if pl not in seen_p:
                        seen_p.add(pl)
                        dedup.append(p_tok)
                m = ", ".join(dedup)
                if len(dedup) >= 2 and TRUNC_GLOSS_RE.search(m):
                    m = TRUNC_GLOSS_RE.sub("", m).strip().rstrip(",")
                if m and m != orig_m:
                    c["meaning"] = m
                    gloss_cleaned += 1

        b1_path.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(
            f"[OK] Cleaned decks/{lang}/b1.json: fixed_in_place={fixed_cnt}, "
            f"replaced_junk={replaced_cnt}, qb_harvested={harvested_cnt}, gloss_cleaned={gloss_cleaned}"
        )


def bump_caches():
    html = INDEX_HTML.read_text(encoding="utf-8")
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_JS.read_text(encoding="utf-8")
    sw = re.sub(r"const\s+CACHE_VERSION\s*=\s*'[^']+';", lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';", sw)
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_JS.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Bumped cache version to verbavia-{CACHE_TAG} (evicts stale cached B1 deck JSONs)")


def audit_all_decks():
    print("\n=== POST-12B INTEGRITY & REMAINING STATUS ===")
    for lang in ("fr", "de", "es"):
        seen = set()
        rem_boiler_b1 = 0
        wiki_leaks = []
        for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
            cards = json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8"))
            if lv == "b1":
                assert len(cards) == 1600, f"{lang}/b1 length != 1600"
                assert [c["id"] for c in cards] == [f"{lang}-b1-{i:04d}" for i in range(1, 1601)], f"ID SHIFT in {lang}/b1!"
                for c in cards:
                    assert not META_RE.search(str(c.get("meaning", ""))), f"Meta def survived in {c['id']}: {c['meaning']}"
                    assert not STUB_EXPL_RE.match(str(c.get("explanation", ""))), f"Stub expl survived in {c['id']}: {c['explanation']}"
                    if is_boiler(c.get("example", "")):
                        rem_boiler_b1 += 1
            if lv in ("a1", "a2", "b1"):
                for c in cards:
                    blob = f"{c.get('meaning','')} {c.get('example','')} {c.get('exampleEn','')}"
                    if re.search(r"(please add an english|rfquote|\{\{)", blob, re.I):
                        wiki_leaks.append((c["id"], c["word"], blob[:70]))
            for c in cards:
                nw = norm_w(c.get("word"))
                assert nw not in seen, f"CROSS-LEVEL DUPLICATE in {lang}/{lv}: {c['word']} ({c['id']})"
                seen.add(nw)
        print(
            f"[PASS] {lang.upper()} A1-C2: 0 duplicates across {len(seen):,} cards, 0 B1 ID shifts, "
            f"0 B1 meta/stub defs | B1 boilerplate left={rem_boiler_b1} | A1-B1 wiki leaks={len(wiki_leaks)}"
        )
        for wl in wiki_leaks[:10]:
            print(f"    [WIKI-LEAK] {wl[0]} {wl[1]}: {wl[2]}")


E2E_12B_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 12B QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/b1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;
global.addEventListener = () => {};
global.removeEventListener = () => {};
global.speechSynthesis = { cancel: () => {}, getVoices: () => [], addEventListener: () => {} };
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  body: { contains: () => true },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {}, querySelector: () => null, querySelectorAll: () => [],
  getElementById: () => ({ innerHTML: '', textContent: '', dataset: {}, style: {}, classList: { contains: () => true, toggle: () => {}, add: () => {}, remove: () => {} }, appendChild: () => {}, removeChild: () => {} })
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/verb-conjugator.js');
require('C:/VerbaVia/js/cloze-traps.js');
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;

const frB1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/b1.json', 'utf8'));
const deB1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/de/b1.json', 'utf8'));
const esB1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/es/b1.json', 'utf8'));

assert(frB1.find(c => c.id === 'fr-b1-0512').meaning.includes('custom'), 'fr tradition fix failed');
assert(frB1.find(c => c.id === 'fr-b1-0751').meaning.includes('German'), 'fr allemande fix failed');
assert(frB1.find(c => c.id === 'fr-b1-1540').word !== 's long', 'fr s long not replaced');
assert(deB1.find(c => c.id === 'de-b1-0741').meaning.includes('notebook'), 'de Heft fix failed');
assert(!deB1.find(c => c.id === 'de-b1-0647').exampleEn.toLowerCase().includes('please add'), 'de Mobile wiki leak survived');
assert(deB1.find(c => c.id === 'de-b1-0507').word !== 'Bernd', 'de Bernd anon leak not replaced');
assert(deB1.find(c => c.id === 'de-b1-0648').meaning === 'rose (flower)', 'de Rose heraldry leak survived');
assert(esB1.find(c => c.id === 'es-b1-1023').meaning.includes('protest'), 'es manifestación fix failed');
assert(esB1.find(c => c.id === 'es-b1-0802').meaning.includes('happy'), 'es contento fix failed');
assert(esB1.find(c => c.id === 'es-b1-0288').word !== 'cristina', 'es cristina leak not replaced');
assert(esB1.find(c => c.id === 'es-b1-0339').word !== 'saca-tu-real', 'es saca-tu-real leak not replaced');

// Verify multi-word Cloze blanking on a replaced B1 expression
const mw = frB1.find(c => c.id === 'fr-b1-1130');
const hit = VV.checkpointApp.findTargetHitInSentence(mw.example, mw);
assert(hit && hit.toLowerCase() === mw.word.toLowerCase(), `B1 multi-word hit failed for ${mw.word}: got ${hit}`);

console.log(`[PASS] Batch 12B E2E PASSED: FR/DE/ES B1 blunders repaired, junk replaced & Cloze verified (${mw.id} -> "${mw.word}")!`);
process.exit(0);
'''


def verify_all():
    audit_all_decks()
    res = subprocess.run(["node", "--check", str(SW_JS)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Syntax FAIL in sw.js:\n{res.stderr}")
    print("[PASS] node --check sw.js")

    ut = subprocess.run(["node", "-e", E2E_12B_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 12B E2E failed:\n{ut.stderr}")


def main():
    clean_b1_decks()
    bump_caches()
    verify_all()
    print(f"\n=== BATCH 12B COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()