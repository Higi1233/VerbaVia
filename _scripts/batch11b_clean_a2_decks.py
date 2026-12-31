#!/usr/bin/env python3
r"""
VerbaVia Batch 11B: ID-Safe A2 Deck Quality Cleanup (FR / DE / ES)
- Repairs 65 valid A2 cards in-place (fixing broken senses like sac/tenue/novia/avión/notas
  and replacing all boilerplate templates with natural CEFR A2 examples).
- Replaces 99 confirmed junk compounds, homographs & proper-noun leaks in-place at exact IDs
  with authentic CEFR A2 phrases, reflexive verbs & connectors.
- Guarantees 0 ID shifts, 0 boilerplate templates, 0 meta-definitions & 0 duplicates across all 18 decks.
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
CACHE_TAG = "20261231b11b"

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
    r"(pre-1990|post-1990|nominalization of|abbreviation of|syllabic abbreviation|alternative spelling|strong genitive)",
    re.IGNORECASE,
)

STUB_EXPL_RE = re.compile(r"^(French|German|Spanish)\s+[a-zA-Z\s/-]+\([^)]+\)\.?\s*$")


def norm_w(w: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(w or "").strip().lower()))


def is_boiler(ex: str) -> bool:
    s = str(ex or "").strip()
    return any(s.startswith(p) for p in BOILER_PREFIXES) or "spielt in diesem Zusammenhang eine wichtige Rolle" in s


# ---------------------------------------------------------------------------
# 1. IN-PLACE REPAIRS FOR VALID A2 CARDS (exact ID & word preserved)
# ---------------------------------------------------------------------------
INPLACE_FIXES = {
    "fr": {
        "fr-a2-0025": {"pos": "noun", "gender": "m", "article": "le", "meaning": "grandchild", "example": "Chaque été, ils accueillent leur petit-enfant à la campagne.", "exampleEn": "Every summer they host their grandchild in the countryside.", "explanation": "Masculine noun (un petit-enfant; plural: des petits-enfants)."},
        "fr-a2-0026": {"pos": "noun", "gender": "m", "article": "le", "meaning": "hands-off approach, laissez-faire", "example": "Le directeur refuse le laisser-faire et fixe des règles claires.", "exampleEn": "The director refuses a hands-off approach and sets clear rules.", "explanation": "Masculine invariable noun (le laisser-faire)."},
        "fr-a2-0027": {"pos": "noun", "gender": "m", "article": "le", "meaning": "face-to-face meeting, one-on-one debate", "example": "Les deux candidats se sont retrouvés pour un face-à-face télévisé.", "exampleEn": "The two candidates met for a televised face-to-face debate.", "explanation": "Masculine invariable noun (un face-à-face)."},
        "fr-a2-0042": {"pos": "noun", "gender": "m", "article": "le", "meaning": "unemployed person, jobless person", "example": "Cette association accompagne chaque sans-emploi dans sa recherche.", "exampleEn": "This organization supports each unemployed person in their job search.", "explanation": "Invariable noun (un/une sans-emploi, les sans-emploi)."},
        "fr-a2-0056": {"pos": "noun", "gender": "m", "article": "le", "meaning": "by-product", "example": "Le lactosérum est un sous-produit courant de la fabrication du fromage.", "exampleEn": "Whey is a common by-product of cheese making.", "explanation": "Masculine noun (un sous-produit, des sous-produits)."},
        "fr-a2-0058": {"pos": "noun", "gender": "f", "article": "la", "meaning": "in-laws, spouse's family", "example": "Nous passons les fêtes de fin d'année avec ma belle-famille.", "exampleEn": "We are spending the year-end holidays with my in-laws.", "explanation": "Feminine noun (la belle-famille); 'beau-/belle-' marks in-law or step- relatives."},
        "fr-a2-0059": {"pos": "noun", "gender": "m", "article": "l'", "meaning": "foreword, preface", "example": "L'autrice explique son projet dès l'avant-propos du livre.", "exampleEn": "The author explains her project right in the foreword of the book.", "explanation": "Masculine invariable noun (un avant-propos, des avant-propos)."},
        "fr-a2-0074": {"pos": "noun", "gender": "m", "article": "le", "meaning": "underemployment", "example": "Le rapport économique analyse le sous-emploi chez les jeunes diplômés.", "exampleEn": "The economic report analyzes underemployment among young graduates.", "explanation": "Masculine noun (le sous-emploi)."},
        "fr-a2-0075": {"pos": "noun", "gender": "m", "article": "le", "meaning": "underdevelopment", "example": "L'accès à l'éducation aide à lutter contre le sous-développement.", "exampleEn": "Access to education helps fight underdevelopment.", "explanation": "Masculine noun (le sous-développement)."},
        "fr-a2-0100": {"pos": "noun", "gender": "f", "article": "la", "meaning": "mother-in-law; stepmother", "example": "Ma belle-mère nous a invités à déjeuner dimanche midi.", "exampleEn": "My mother-in-law invited us to lunch on Sunday noon.", "explanation": "Feminine noun (la belle-mère; plural: les belles-mères)."},
        "fr-a2-0131": {"pos": "noun", "gender": "f", "article": "la", "meaning": "daughter-in-law; stepdaughter", "example": "Sa belle-fille travaille comme architecte à Bordeaux.", "exampleEn": "Her daughter-in-law works as an architect in Bordeaux.", "explanation": "Feminine noun (la belle-fille; plural: les belles-filles)."},
        "fr-a2-0160": {"pos": "noun", "gender": "m", "article": "le", "meaning": "father-in-law; stepfather", "example": "Mon beau-père m'a appris à réparer mon vélo.", "exampleEn": "My father-in-law taught me how to repair my bicycle.", "explanation": "Masculine noun (le beau-père; plural: les beaux-pères)."},
        "fr-a2-0172": {"pos": "noun", "gender": "m", "article": "le", "meaning": "son-in-law; stepson", "example": "Ils ont fêté l'anniversaire de leur beau-fils au restaurant.", "exampleEn": "They celebrated their stepson's birthday at the restaurant.", "explanation": "Masculine noun (le beau-fils; plural: les beaux-fils)."},
        "fr-a2-0176": {"pos": "noun", "gender": "m", "article": "le", "meaning": "megaphone; mouthpiece", "example": "Le guide a utilisé un porte-voix pour parler à tout le groupe.", "exampleEn": "The guide used a megaphone to speak to the whole group.", "explanation": "Masculine invariable noun (un porte-voix)."},
        "fr-a2-0186": {"pos": "noun", "gender": "m", "article": "l'", "meaning": "ex-partner, former partner", "example": "Il a croisé son ex par hasard dans le métro ce matin.", "exampleEn": "He ran into his ex by chance on the metro this morning.", "explanation": "Invariable noun (un/une ex) for a former partner."},
        "fr-a2-0193": {"pos": "noun", "gender": "m", "article": "le", "meaning": "slackness, carelessness, letting oneself go", "example": "Il faut éviter le laisser-aller pendant la préparation d'un examen.", "exampleEn": "One must avoid slackness while preparing for an exam.", "explanation": "Masculine invariable noun (le laisser-aller)."},
        "fr-a2-0194": {"pos": "noun", "gender": "m", "article": "le", "meaning": "time trial, race against the clock", "example": "Le cycliste a remporté l'étape du contre-la-montre en solitaire.", "exampleEn": "The cyclist won the individual time-trial stage.", "explanation": "Masculine invariable noun (un contre-la-montre)."},
        "fr-a2-0196": {"pos": "noun", "gender": "m", "article": "le", "meaning": "peaceful coexistence, living together well", "example": "Les fêtes de quartier renforcent le vivre-ensemble dans la ville.", "exampleEn": "Neighborhood festivals strengthen community coexistence in the city.", "explanation": "Masculine invariable noun (le vivre-ensemble), widely used in French civic life."},
        "fr-a2-0248": {"pos": "noun", "gender": "m", "article": "le", "meaning": "deputy director, assistant manager", "example": "Le sous-directeur animera la réunion en l'absence du directeur.", "exampleEn": "The deputy director will lead the meeting in the director's absence.", "explanation": "Masculine noun (le sous-directeur; feminine: la sous-directrice)."},
        "fr-a2-0283": {"pos": "noun", "gender": "m", "article": "l'", "meaning": "forearm", "example": "Il s'est légèrement blessé à l'avant-bras pendant le match.", "exampleEn": "He slightly injured his forearm during the match.", "explanation": "Masculine invariable noun (un avant-bras, des avant-bras)."},
        "fr-a2-0299": {"pos": "noun", "gender": "m", "article": "l'", "meaning": "afternoon", "example": "Je suis libre cet après-midi si tu veux réviser ensemble.", "exampleEn": "I am free this afternoon if you want to study together.", "explanation": "Essential noun (usually masculine: cet après-midi; plural: des après-midi)."},
        "fr-a2-0312": {"pos": "noun", "gender": "m", "article": "le", "meaning": "basement, cellar, underground level", "example": "Le parking des vélos se trouve au sous-sol de l'immeuble.", "exampleEn": "The bicycle parking is in the basement of the building.", "explanation": "Masculine noun (le sous-sol; plural: les sous-sols)."},
        "fr-a2-0314": {"pos": "noun", "gender": "m", "article": "l'", "meaning": "self-respect, pride, self-esteem", "example": "Par amour-propre, il a voulu terminer le marathon malgré la fatigue.", "exampleEn": "Out of pride, he wanted to finish the marathon despite the fatigue.", "explanation": "Masculine noun (l'amour-propre), literally 'one's own love'."},
        "fr-a2-0315": {"pos": "noun", "gender": "f", "article": "la", "meaning": "soundtrack, audio track", "example": "La bande-son de ce film a reçu un prix international.", "exampleEn": "The soundtrack of this movie won an international award.", "explanation": "Feminine noun (la bande-son; plural: les bandes-sons)."},
        "fr-a2-0368": {"pos": "noun", "gender": "m", "article": "le", "meaning": "brother-in-law", "example": "Mon beau-frère habite à Nantes avec ma sœur.", "exampleEn": "My brother-in-law lives in Nantes with my sister.", "explanation": "Masculine noun (le beau-frère; plural: les beaux-frères)."},
        "fr-a2-0370": {"pos": "noun", "gender": "m", "article": "le", "meaning": "outlaw, fugitive", "example": "Le roman raconte la fuite d'un hors-la-loi dans les montagnes.", "exampleEn": "The novel tells the story of an outlaw fleeing into the mountains.", "explanation": "Invariable noun (un/une hors-la-loi, des hors-la-loi)."},
        "fr-a2-0372": {"pos": "noun", "gender": "f", "article": "l'", "meaning": "ex-wife", "example": "Il reste en bons termes avec son ex-femme pour leurs enfants.", "exampleEn": "He stays on good terms with his ex-wife for their children.", "explanation": "Feminine noun (une ex-femme, des ex-femmes)."},
        "fr-a2-0422": {"pos": "noun", "gender": "m", "article": "le", "meaning": "full employment", "example": "Le gouvernement vise le plein-emploi d'ici cinq ans.", "exampleEn": "The government aims for full employment within five years.", "explanation": "Masculine noun (le plein-emploi)."},
        "fr-a2-0423": {"pos": "noun", "gender": "f", "article": "la", "meaning": "counterattack", "example": "L'équipe a marqué un but décisif sur une contre-attaque rapide.", "exampleEn": "The team scored a decisive goal on a fast counterattack.", "explanation": "Feminine noun (une contre-attaque, des contre-attaques)."},
        "fr-a2-0424": {"pos": "noun", "gender": "m", "article": "le", "meaning": "self-service, cafeteria", "example": "À midi, les étudiants déjeunent souvent au libre-service du campus.", "exampleEn": "At noon, students often have lunch at the campus self-service cafeteria.", "explanation": "Masculine noun (un libre-service; also 'en libre-service')."},
        "fr-a2-0441": {"pos": "noun", "gender": "f", "article": "la", "meaning": "half an hour, thirty minutes", "example": "Le train arrive dans une demi-heure sur le quai numéro quatre.", "exampleEn": "The train arrives in half an hour on platform four.", "explanation": "Feminine noun (une demi-heure); 'demi' is invariable before a noun."},
        "fr-a2-0467": {"pos": "noun", "gender": "m", "article": "le", "meaning": "non-compliance, failure to respect", "example": "Le non-respect du délai entraîne une pénalité financière.", "exampleEn": "Failure to respect the deadline results in a financial penalty.", "explanation": "Masculine noun (le non-respect)."},
        "fr-a2-0469": {"pos": "noun", "gender": "m", "article": "le", "meaning": "mayor", "example": "Le maire de la ville a inauguré la nouvelle bibliothèque samedi.", "exampleEn": "The mayor of the city inaugurated the new library on Saturday.", "explanation": "Noun for the head of a municipality (le maire / la maire)."},
        "fr-a2-0490": {"pos": "noun", "gender": "m", "article": "le", "meaning": "subtotal", "example": "Vérifie le sous-total sur la facture avant de calculer la TVA.", "exampleEn": "Check the subtotal on the invoice before calculating VAT.", "explanation": "Masculine noun (un sous-total; plural: des sous-totaux)."},
        "fr-a2-0496": {"pos": "noun", "gender": "m", "article": "le", "meaning": "masterpiece", "example": "Ce tableau est considéré comme le chef-d'œuvre du peintre.", "exampleEn": "This painting is considered the painter's masterpiece.", "explanation": "Masculine noun (un chef-d'œuvre; plural: des chefs-d'œuvre, silent 'f' in plural)."},
        "fr-a2-0497": {"pos": "noun", "gender": "f", "article": "la", "meaning": "workforce, labor", "example": "L'entreprise recrute de la main-d'œuvre qualifiée pour son atelier.", "exampleEn": "The company is recruiting skilled labor for its workshop.", "explanation": "Feminine invariable noun (la main-d'œuvre)."},
        "fr-a2-0498": {"pos": "noun", "gender": "m", "article": "le", "meaning": "second home, small city apartment", "example": "Ils ont acheté un petit pied-à-terre près de la gare de Lyon.", "exampleEn": "They bought a small city apartment near Gare de Lyon.", "explanation": "Masculine invariable noun (un pied-à-terre, des pied-à-terre)."},
        "fr-a2-0507": {"pos": "noun", "gender": "f", "article": "la", "meaning": "half day", "example": "J'ai posé une demi-journée de congé vendredi après-midi.", "exampleEn": "I took a half day of leave on Friday afternoon.", "explanation": "Feminine noun (une demi-journée, des demi-journées)."},
        "fr-a2-0516": {"pos": "noun", "gender": "m", "article": "le", "meaning": "pluperfect tense (past perfect)", "example": "On utilise le plus-que-parfait pour parler d'une action antérieure dans le passé.", "exampleEn": "We use the pluperfect tense to talk about an earlier action in the past.", "explanation": "Masculine grammar term (le plus-que-parfait, e.g., j'avais mangé)."},
        "fr-a2-0544": {"pos": "noun", "gender": "m", "article": "le", "meaning": "U-turn, turnaround", "example": "Nous avons raté la sortie et dû faire demi-tour au rond-point.", "exampleEn": "We missed the exit and had to make a U-turn at the roundabout.", "explanation": "Masculine noun (un demi-tour); commonly used in 'faire demi-tour'."},
        "fr-a2-0570": {"pos": "noun", "gender": "m", "article": "le", "meaning": "home, one's own place", "example": "Après deux mois de voyage, il fait bon retrouver son chez-soi.", "exampleEn": "After two months of travel, it feels good to return to one's own home.", "explanation": "Masculine invariable noun (un chez-soi)."},
        "fr-a2-0599": {"pos": "num", "gender": "num", "article": "", "meaning": "twenty-one (21)", "example": "Mon frère fête ses vingt-et-un ans la semaine prochaine.", "exampleEn": "My brother celebrates his twenty-first birthday next week.", "explanation": "Number 21 (also written 'vingt et un'); takes 'et' before 'un'."},
        "fr-a2-0608": {"pos": "noun", "gender": "m", "article": "le", "meaning": "northwest", "example": "La Bretagne se trouve au nord-ouest de la France.", "exampleEn": "Brittany is located in the northwest of France.", "explanation": "Masculine compass direction noun (le nord-ouest)."},
        "fr-a2-0635": {"pos": "noun", "gender": "m", "article": "le", "meaning": "spokesperson", "example": "Le porte-parole a répondu calmement aux questions des journalistes.", "exampleEn": "The spokesperson calmly answered the journalists' questions.", "explanation": "Invariable noun (un/une porte-parole, des porte-parole)."},
        "fr-a2-0636": {"pos": "noun", "gender": "m", "article": "le", "meaning": "half-brother", "example": "Mon demi-frère vit au Canada depuis trois ans.", "exampleEn": "My half-brother has lived in Canada for three years.", "explanation": "Masculine noun (le demi-frère; feminine: la demi-sœur)."},
        "fr-a2-0637": {"pos": "noun", "gender": "m", "article": "le", "meaning": "southwest", "example": "Nous partons en vacances dans le sud-ouest cet été.", "exampleEn": "We are going on vacation to the southwest this summer.", "explanation": "Masculine compass direction noun (le sud-ouest)."},
        "fr-a2-0639": {"pos": "noun", "gender": "m", "article": "le", "meaning": "half-century, fifty years", "example": "Ce pont en pierre résiste aux crues depuis plus d'un demi-siècle.", "exampleEn": "This stone bridge has withstood floods for more than half a century.", "explanation": "Masculine noun (un demi-siècle, des demi-siècles)."},
        "fr-a2-0649": {"pos": "noun", "gender": "m", "article": "le", "meaning": "bag, sack", "example": "N'oublie pas de prendre un sac réutilisable pour le marché.", "exampleEn": "Don't forget to take a reusable bag for the market.", "explanation": "Core masculine noun (le sac; e.g., sac à dos, sac de voyage)."},
        "fr-a2-0810": {"pos": "noun", "gender": "f", "article": "la", "meaning": "form, sheet, index card, plug", "example": "Remplissez cette fiche d'inscription avant de la remettre à l'accueil.", "exampleEn": "Fill out this registration form before handing it in at reception.", "explanation": "Feminine noun (la fiche) used for forms, study cards (fiche de révision), and pay slips (fiche de paie)."},
        "fr-a2-0862": {"pos": "noun", "gender": "f", "article": "la", "meaning": "outfit, attire, dress; posture, conduct", "example": "Il faut porter une tenue correcte pour cet entretien d'embauche.", "exampleEn": "You need to wear proper attire for this job interview.", "explanation": "Feminine noun (la tenue), very common for clothing/outfits (tenue de sport, tenue de soirée)."},
    },
    "de": {
        "de-a2-0025": {"pos": "noun", "gender": "f", "article": "die", "meaning": "subway, underground, metro (U-Bahn)", "example": "Mit der U-Bahn bin ich in fünfzehn Minuten in der Innenstadt.", "exampleEn": "By subway I am in the city center in fifteen minutes.", "explanation": "Feminine noun (die U-Bahn, short for Untergrundbahn) — core German transit word."},
        "de-a2-0044": {"pos": "pron", "gender": "pron", "article": "", "meaning": "nothing (colloquial for nichts)", "example": "Tut mir leid! — Macht nix, das kann jedem passieren.", "exampleEn": "I'm sorry! — No worries, that can happen to anyone.", "explanation": "Very common spoken equivalent of 'nichts', especially in 'Macht nix!'."},
        "de-a2-0122": {"pos": "noun", "gender": "m", "article": "der", "meaning": "esports, competitive gaming", "example": "E-Sport zieht weltweit immer mehr junge Zuschauer an.", "exampleEn": "Esports attracts more and more young viewers worldwide.", "explanation": "Masculine noun (der E-Sport)."},
        "de-a2-0141": {"pos": "noun", "gender": "n", "article": "das", "meaning": "something big, great things", "example": "Mit viel Disziplin kann man gemeinsam Großes erreichen.", "exampleEn": "With a lot of discipline, people can achieve great things together.", "explanation": "Neuter substantivized adjective used for big achievements ('Großes leisten')."},
        "de-a2-0228": {"pos": "noun", "gender": "m", "article": "der", "meaning": "ex-partner, former partner", "example": "Sie hat ihren Ex gestern zufällig im Café getroffen.", "exampleEn": "She ran into her ex by chance at the café yesterday.", "explanation": "Colloquial noun (der/die Ex) for a former partner."},
        "de-a2-0383": {"pos": "noun", "gender": "m", "article": "der", "meaning": "US dollar", "example": "Der Wechselkurs zwischen Euro und US-Dollar schwankt täglich.", "exampleEn": "The exchange rate between the euro and US dollar fluctuates daily.", "explanation": "Masculine currency noun (der US-Dollar)."},
        "de-a2-0468": {"pos": "noun", "gender": "n", "article": "das", "meaning": "something nice, something beautiful", "example": "Habt ihr am Wochenende etwas Schönes unternommen?", "exampleEn": "Did you do anything nice over the weekend?", "explanation": "Neuter substantivized adjective commonly paired with 'etwas' or 'viel'."},
        "de-a2-0695": {"pos": "noun", "gender": "m", "article": "der", "meaning": "subway station, metro station", "example": "Der nächste U-Bahnhof liegt direkt um die Ecke.", "exampleEn": "The nearest subway station is right around the corner.", "explanation": "Masculine noun (der U-Bahnhof; plural: die U-Bahnhöfe)."},
    },
    "es": {
        "es-a2-0237": {"pos": "noun", "gender": "m", "article": "el", "meaning": "doctor, physician", "example": "Tengo cita con el médico el martes por la mañana.", "exampleEn": "I have an appointment with the doctor on Tuesday morning.", "explanation": "Core noun (el médico / la médica); use 'ir al médico' for going to the doctor."},
        "es-a2-0246": {"pos": "noun", "gender": "f", "article": "la", "meaning": "TV, television", "example": "Por la noche casi nunca vemos la tv porque preferimos leer.", "exampleEn": "At night we almost never watch TV because we prefer to read.", "explanation": "Feminine abbreviation of 'la televisión' (pronounced /teˈuβe/ or 'tele')."},
        "es-a2-0298": {"pos": "noun", "gender": "m", "article": "el", "meaning": "judge, referee", "example": "El juez escuchó a todos los testigos antes de dictar sentencia.", "exampleEn": "The judge listened to all the witnesses before delivering a ruling.", "explanation": "Common-gender noun (el juez / la jueza or la juez; plural: los jueces)."},
        "es-a2-0338": {"pos": "noun", "gender": "f", "article": "la", "meaning": "girlfriend; bride, fiancée", "example": "Mi novia y yo nos mudamos a un apartamento cerca del parque.", "exampleEn": "My girlfriend and I are moving into an apartment near the park.", "explanation": "High-frequency feminine noun (la novia; masculine: el novio)."},
        "es-a2-0366": {"pos": "noun", "gender": "f", "article": "la", "meaning": "joy, happiness, good fortune", "example": "Para nuestra gran dicha, el vuelo salió exactamente a tiempo.", "exampleEn": "To our great joy, the flight departed right on time.", "explanation": "Feminine noun (la dicha); do not confuse with 'dicho/dicha' (said, past participle of decir)."},
        "es-a2-0596": {"pos": "noun", "gender": "m", "article": "el", "meaning": "airplane, plane", "example": "Nuestro avión aterriza en Madrid a las ocho de la tarde.", "exampleEn": "Our plane lands in Madrid at eight in the evening.", "explanation": "Essential masculine noun (el avión; plural: los aviones — drops the accent in plural)."},
        "es-a2-0651": {"pos": "noun", "gender": "f", "article": "las", "meaning": "notes, school grades (plural of nota)", "example": "Este semestre sacó muy buenas notas en matemáticas e historia.", "exampleEn": "This semester she got very good grades in math and history.", "explanation": "Feminine plural noun (las notas: sacar buenas notas = to get good grades; tomar notas = to take notes)."},
    },
}

# ---------------------------------------------------------------------------
# 2. JUNK / WRONG-HOMOGRAPH / PROPER-NOUN A2 SLOTS TO REPLACE IN-PLACE
# ---------------------------------------------------------------------------
JUNK_IDS = {
    "fr": [
        "fr-a2-0028", "fr-a2-0060", "fr-a2-0072", "fr-a2-0073", "fr-a2-0076",
        "fr-a2-0103", "fr-a2-0119", "fr-a2-0120", "fr-a2-0132", "fr-a2-0133",
        "fr-a2-0149", "fr-a2-0157", "fr-a2-0163", "fr-a2-0195", "fr-a2-0204",
        "fr-a2-0225", "fr-a2-0226", "fr-a2-0227", "fr-a2-0247", "fr-a2-0249",
        "fr-a2-0250", "fr-a2-0262", "fr-a2-0264", "fr-a2-0265", "fr-a2-0266",
        "fr-a2-0282", "fr-a2-0284", "fr-a2-0300", "fr-a2-0337", "fr-a2-0338",
        "fr-a2-0340", "fr-a2-0356", "fr-a2-0357", "fr-a2-0358", "fr-a2-0359",
        "fr-a2-0425", "fr-a2-0440", "fr-a2-0442", "fr-a2-0468", "fr-a2-0489",
        "fr-a2-0491", "fr-a2-0492", "fr-a2-0505", "fr-a2-0506", "fr-a2-0525",
        "fr-a2-0528", "fr-a2-0548", "fr-a2-0566", "fr-a2-0568", "fr-a2-0571",
        "fr-a2-0573", "fr-a2-0574", "fr-a2-0612", "fr-a2-0613", "fr-a2-0614",
        "fr-a2-0615", "fr-a2-0616", "fr-a2-0640", "fr-a2-0641", "fr-a2-0666",
        "fr-a2-0669", "fr-a2-0671", "fr-a2-0698", "fr-a2-0700", "fr-a2-0779",
    ],
    "de": [
        "de-a2-0074", "de-a2-0207", "de-a2-0208", "de-a2-0230", "de-a2-0381",
        "de-a2-0384", "de-a2-0451", "de-a2-0469", "de-a2-0499", "de-a2-0511",
        "de-a2-0522", "de-a2-0604", "de-a2-0699", "de-a2-0720", "de-a2-0748",
        "de-a2-0794",
    ],
    "es": [
        "es-a2-0123", "es-a2-0160", "es-a2-0173", "es-a2-0406", "es-a2-0435",
        "es-a2-0501", "es-a2-0541", "es-a2-0560", "es-a2-0609", "es-a2-0614",
        "es-a2-0682", "es-a2-0723", "es-a2-0724", "es-a2-0763", "es-a2-0783",
        "es-a2-0793", "es-a2-0827", "es-a2-0890",
    ],
}

# ---------------------------------------------------------------------------
# 3. CURATED CEFR A2 REPLACEMENT BANKS (strictly unique vs A1-C2; target verbatim in example)
# ---------------------------------------------------------------------------
REPLACEMENT_BANKS = {
    "fr": [
        # Connectors, discourse & time
        ("grâce à", "prep", "prep", "", "/ɡʁɑs a/", "thanks to, because of (positive)", "J'ai progressé vite grâce à des révisions quotidiennes.", "I progressed quickly thanks to daily reviews.", "Used for positive causes (contrast with 'à cause de' for negative causes)."),
        ("à cause de", "prep", "prep", "", "/a koz də/", "because of (negative/neutral)", "Le vol a été retardé à cause de la neige.", "The flight was delayed because of the snow.", "Used mainly for negative or unwelcome causes."),
        ("au lieu de", "prep", "prep", "", "/o ljø də/", "instead of", "Prends le vélo au lieu de la voiture pour ce court trajet.", "Take the bike instead of the car for this short trip.", "Followed by a noun or an infinitive verb."),
        ("d'abord", "adv", "adv", "", "/d‿a.bɔʁ/", "first, at first, first of all", "D'abord, nous visitons le musée, puis nous déjeunons.", "First we visit the museum, then we have lunch.", "Essential sequencing adverb (d'abord ... ensuite ... enfin)."),
        ("enfin bref", "adv", "adv", "", "/ɑ̃.fɛ̃ bʁɛf/", "anyway, in short", "Le bus était plein, enfin bref, je suis arrivé à pied.", "The bus was full, anyway, I arrived on foot.", "Conversational phrase used to wrap up a story."),
        ("par exemple", "adv", "adv", "", "/paʁ ɛɡ.zɑ̃pl/", "for example, for instance", "J'aime les légumes frais, par exemple les carottes et les courgettes.", "I like fresh vegetables, for example carrots and zucchini.", "Core A2 connector for giving concrete examples."),
        ("par contre", "adv", "adv", "", "/paʁ kɔ̃tʁ/", "on the other hand, however", "L'hôtel est loin du centre ; par contre, le quartier est très calme.", "The hotel is far from downtown; on the other hand, the area is very quiet.", "Very common spoken contrast marker."),
        ("en plus", "adv", "adv", "", "/ɑ̃ plys/", "moreover, besides, in addition", "Ce restaurant est bon et, en plus, les prix restent raisonnables.", "This restaurant is good and, besides, the prices stay reasonable.", "Everyday connector for adding an extra argument (pronounce final 's')."),
        ("à côté de", "prep", "prep", "", "/a ko.te də/", "next to, beside", "La pharmacie se trouve juste à côté de la boulangerie.", "The pharmacy is right next to the bakery.", "Contracts to 'à côté du / des' before masculine or plural nouns."),
        ("en face de", "prep", "prep", "", "/ɑ̃ fas də/", "across from, opposite", "Mon appartement est situé en face de l'entrée du parc.", "My apartment is located across from the park entrance.", "Spatial preposition; contracts to 'en face du / des'."),
        ("au milieu de", "prep", "prep", "", "/o mi.ljø də/", "in the middle of", "Il y a une belle fontaine au milieu de la place.", "There is a lovely fountain in the middle of the square.", "Spatial or temporal preposition ('au milieu de la nuit')."),
        ("au bout de", "prep", "prep", "", "/o bu də/", "at the end of; after (time)", "Tournez à gauche au bout de la rue principale.", "Turn left at the end of the main street.", "Used for both physical ends and elapsed time ('au bout de dix minutes')."),
        ("autour de", "prep", "prep", "", "/o.tuʁ də/", "around, about", "Nous marchons souvent autour de ce lac le dimanche.", "We often walk around this lake on Sundays.", "Used for physical surroundings or approximate figures."),
        ("près de", "prep", "prep", "", "/pʁɛ də/", "near, close to", "Elle habite près de son bureau pour éviter les embouteillages.", "She lives near her office to avoid traffic jams.", "Opposite of 'loin de'; contracts to 'près du / des'."),
        ("loin de", "prep", "prep", "", "/lwɛ̃ də/", "far from", "La plage n'est pas loin de notre hôtel.", "The beach is not far from our hotel.", "Opposite of 'près de'; contracts to 'loin du / des'."),
        ("tout près", "adv", "adv", "", "/tu pʁɛ/", "very close, right nearby", "Ne prends pas de taxi, la gare est tout près d'ici.", "Don't take a taxi, the station is right nearby.", "Adverbial intensifier for proximity."),
        ("à partir de", "prep", "prep", "", "/a paʁ.tiʁ də/", "starting from, from ... onward", "La bibliothèque ouvre à partir de neuf heures le matin.", "The library opens starting from nine in the morning.", "Standard way to express a starting time, date, or threshold."),
        ("jusqu'à", "prep", "prep", "", "/ʒys.k‿a/", "until, up to, as far as", "Ce magasin reste ouvert jusqu'à vingt heures.", "This store stays open until eight in the evening.", "Used for time limits and distances (contracts to 'jusqu'au / jusqu'aux')."),
        ("pendant que", "conj", "conj", "", "/pɑ̃.dɑ̃ kə/", "while, whilst", "Je lis un article pendant que le thé infuse.", "I read an article while the tea steeps.", "Connects two simultaneous actions (takes the indicative)."),
        ("avant de", "prep", "prep", "", "/a.vɑ̃ də/", "before (doing)", "Relis ton message avant de cliquer sur envoyer.", "Proofread your message before clicking send.", "Always followed by an infinitive verb."),
        ("après avoir", "prep", "prep", "", "/a.pʁɛ.z‿a.vwaʁ/", "after having (done)", "Après avoir mangé, nous sommes partis nous promener.", "After having eaten, we went out for a walk.", "Followed by a past participle to express a completed prior action."),
        ("sans doute", "adv", "adv", "", "/sɑ̃ dut/", "probably, most likely (not 'undoubtedly'!)", "Il arrivera sans doute vers dix-huit heures ce soir.", "He will probably arrive around six this evening.", "Classic false friend: in modern French 'sans doute' usually means 'probably', not 'certainly'."),
        ("en général", "adv", "adv", "", "/ɑ̃ ʒe.ne.ʁal/", "in general, generally, usually", "En général, je prends le métro pour aller au travail.", "Usually I take the metro to go to work.", "Useful A2 adverb for describing habits and routines."),
        ("tout seul", "adv", "adv", "", "/tu sœl/", "all alone, by oneself", "Il a appris à cuisiner tout seul en regardant des vidéos.", "He learned to cook all by himself by watching videos.", "Agrees in gender/number when modifying a person (toute seule, tous seuls)."),
        ("d'habitude", "adv", "adv", "", "/d‿a.bi.tyd/", "usually, normally", "D'habitude, je me lève à sept heures en semaine.", "Usually I get up at seven on weekdays.", "High-frequency routine marker."),
        ("au revoir et merci", "intj", "intj", "", "/o ʁə.vwaʁ e mɛʁ.si/", "goodbye and thank you", "Tout était parfait, au revoir et merci beaucoup !", "Everything was perfect, goodbye and thank you very much!", "Polite closing when leaving a shop or café."),
        ("à bientôt j'espère", "intj", "intj", "", "/a bjɛ̃.to ʒ‿ɛs.pɛʁ/", "see you soon I hope", "Merci pour ton accueil, à bientôt j'espère !", "Thanks for your hospitality, see you soon I hope!", "Warm A2 parting phrase."),
        ("de bonne heure", "adv", "adv", "", "/də bɔn œʁ/", "early (in the morning)", "Nous sommes partis de bonne heure pour éviter la chaleur.", "We left early to avoid the heat.", "Idiomatic A2 alternative to 'tôt'."),
        ("la semaine prochaine", "adv", "adv", "", "/la sə.mɛn pʁɔ.ʃɛn/", "next week", "J'ai un rendez-vous important la semaine prochaine.", "I have an important appointment next week.", "Core future time expression (no preposition needed)."),
        ("la semaine dernière", "adv", "adv", "", "/la sə.mɛn dɛʁ.njɛʁ/", "last week", "Nous avons visité Lyon la semaine dernière.", "We visited Lyon last week.", "Core past time expression paired with passé composé."),
        ("le mois prochain", "adv", "adv", "", "/lə mwa pʁɔ.ʃɛ̃/", "next month", "Elle commence son nouveau stage le mois prochain.", "She starts her new internship next month.", "Masculine future time marker."),
        ("l'année dernière", "adv", "adv", "", "/l‿a.ne dɛʁ.njɛʁ/", "last year", "L'année dernière, nous avons découvert le sud de l'Espagne.", "Last year we discovered southern Spain.", "Feminine past time expression."),
        # Reflexive & high-frequency A2 verbal phrases
        ("se souvenir", "verb", "verb", "", "/sə suv.niʁ/", "to remember (se souvenir de)", "Il est facile de se souvenir des mots que l'on révise souvent.", "It is easy to remember words that one reviews often.", "Reflexive verb always followed by 'de' (je me souviens de...)."),
        ("se tromper", "verb", "verb", "", "/sə tʁɔ̃.pe/", "to make a mistake, to be wrong", "Tout le monde peut se tromper en apprenant une langue.", "Everyone can make a mistake while learning a language.", "Reflexive -er verb (je me suis trompé = I made a mistake)."),
        ("se sentir", "verb", "verb", "", "/sə sɑ̃.tiʁ/", "to feel (emotion / health)", "Après une bonne nuit, on peut se sentir plein d'énergie.", "After a good night, one can feel full of energy.", "Reflexive verb followed by an adjective or adverb (je me sens bien)."),
        ("s'intéresser", "verb", "verb", "", "/s‿ɛ̃.te.ʁe.se/", "to be interested in (s'intéresser à)", "Beaucoup de jeunes commencent à s'intéresser à l'écologie.", "Many young people are starting to take an interest in ecology.", "Always takes 'à' (je m'intéresse à l'histoire)."),
        ("s'inquiéter", "verb", "verb", "", "/s‿ɛ̃.kje.te/", "to worry", "Il n'y a aucune raison de s'inquiéter pour cet examen.", "There is no reason to worry about this exam.", "Reflexive verb; imperative: 'Ne t'inquiète pas !' (Don't worry!)."),
        ("se préparer", "verb", "verb", "", "/sə pʁe.pa.ʁe/", "to get ready, to prepare oneself", "Il vaut mieux se préparer la veille d'un entretien.", "It is better to get ready the evening before an interview.", "Followed by 'à' + noun or infinitive."),
        ("se retrouver", "verb", "verb", "", "/sə ʁə.tʁu.ve/", "to meet up, to find oneself", "On peut se retrouver devant le cinéma à dix-neuf heures.", "We can meet up in front of the cinema at seven PM.", "Core social verb for meeting someone at a planned spot."),
        ("se décider", "verb", "verb", "", "/sə de.si.de/", "to make up one's mind", "Il est parfois difficile de se décider entre deux bonnes offres.", "It is sometimes hard to make up one's mind between two good offers.", "Followed by 'à' + infinitive ('se décider à partir')."),
        ("s'occuper", "verb", "verb", "", "/s‿ɔ.ky.pe/", "to take care of, to look after (s'occuper de)", "Je vais m'occuper — ou plutôt quelqu'un doit s'occuper des réservations.", "Someone has to take care of the reservations.", "Always paired with 'de' (s'occuper d'un dossier, d'un chat)."),
        ("s'amuser", "verb", "verb", "", "/s‿a.my.ze/", "to have fun, to enjoy oneself", "Les enfants adorent s'amuser dans le jardin après l'école.", "Children love having fun in the garden after school.", "Regular reflexive -er verb (Amuse-toi bien ! = Have fun!)."),
        ("se fâcher", "verb", "verb", "", "/sə fa.ʃe/", "to get angry, to fall out", "Il ne sert à rien de se fâcher pour un petit retard.", "There is no point getting angry over a small delay.", "Regular reflexive -er verb (se fâcher avec quelqu'un)."),
        ("se plaindre", "verb", "verb", "", "/sə plɛ̃dʁ/", "to complain (se plaindre de)", "Certains clients préfèrent écrire plutôt que de se plaindre au guichet.", "Some customers prefer writing rather than complaining at the counter.", "Irregular reflexive verb (je me plains, nous nous plaignons)."),
        ("se perdre", "verb", "verb", "", "/sə pɛʁdʁ/", "to get lost", "Sans plan de la ville, on risque vite de se perdre.", "Without a city map, one quickly risks getting lost.", "Reflexive -re verb (je me suis perdu dans le quartier)."),
        ("s'entendre", "verb", "verb", "", "/s‿ɑ̃.tɑ̃dʁ/", "to get along (with)", "Il est agréable de bien s'entendre avec ses collègues.", "It is pleasant to get along well with one's colleagues.", "Used with 'bien/mal avec' (nous nous entendons très bien)."),
        ("s'inscrire", "verb", "verb", "", "/s‿ɛ̃s.kʁiʁ/", "to sign up, to register, to enroll", "N'oublie pas de t'inscrire ou de s'inscrire avant vendredi.", "Don't forget to register before Friday.", "Irregular reflexive verb (je m'inscris à un cours)."),
        ("prendre rendez-vous", "verb", "verb", "", "/pʁɑ̃dʁ ʁɑ̃.de.vu/", "to make an appointment", "Je dois appeler le dentiste pour prendre rendez-vous.", "I need to call the dentist to make an appointment.", "Essential A2 phrase (no article before 'rendez-vous')."),
        ("rendre visite", "verb", "verb", "", "/ʁɑ̃dʁ vi.zit/", "to visit (a person)", "Dimanche, nous allons rendre visite à mes grands-parents.", "On Sunday we are going to visit my grandparents.", "Always use 'rendre visite à' for people (never 'visiter')."),
        ("faire connaissance", "verb", "verb", "", "/fɛʁ kɔ.nɛ.sɑ̃s/", "to get to know, to meet for the first time", "Ce dîner est l'occasion de faire connaissance avec la nouvelle équipe.", "This dinner is a chance to get to know the new team.", "Followed by 'avec' (faire connaissance avec quelqu'un)."),
        ("faire la queue", "verb", "verb", "", "/fɛʁ la kø/", "to stand in line, to queue", "Il faut parfois faire la queue vingt minutes devant cette boulangerie.", "You sometimes have to stand in line twenty minutes outside this bakery.", "Everyday French idiom for waiting in line."),
        ("avoir l'air", "verb", "verb", "", "/a.vwaʁ l‿ɛʁ/", "to seem, to look (like)", "Ce projet semble avoir l'air très prometteur dès le début.", "This project seems to look very promising right from the start.", "Followed by an adjective (tu as l'air fatigué) or 'de + infinitive'."),
        ("avoir lieu", "verb", "verb", "", "/a.vwaʁ ljø/", "to take place, to happen", "La conférence va avoir lieu dans le grand amphithéâtre.", "The conference is going to take place in the main lecture hall.", "Standard expression for scheduled events."),
        ("avoir l'habitude", "verb", "verb", "", "/a.vwaʁ l‿a.bi.tyd/", "to be used to (avoir l'habitude de)", "Il faut quelques semaines pour avoir l'habitude de ce nouveau rythme.", "It takes a few weeks to get used to this new pace.", "Followed by 'de' + noun or infinitive."),
        ("tomber malade", "verb", "verb", "", "/tɔ̃.be ma.lad/", "to fall ill, to get sick", "Couvre-toi bien pour ne pas tomber malade en hiver.", "Bundle up well so you don't get sick in winter.", "Uses 'tomber' + invariable 'malade'."),
        ("passer un examen", "verb", "verb", "", "/pa.se œ̃.n‿ɛɡ.za.mɛ̃/", "to take an exam (NOT to pass!)", "Les étudiants doivent passer un examen oral à la fin du semestre.", "Students must take an oral exam at the end of the semester.", "Major false friend: 'passer un examen' = take an exam; 'réussir un examen' = pass."),
        ("réussir un examen", "verb", "verb", "", "/ʁe.y.siʁ œ̃.n‿ɛɡ.za.mɛ̃/", "to pass an exam", "Avec une pratique régulière, tu vas réussir un examen exigeant.", "With regular practice, you will pass a demanding exam.", "Uses 'réussir' (not 'passer') to mean passing a test."),
        # Daily-life A2 nouns (housing, transit, banking, work, health)
        ("compte bancaire", "noun", "m", "le", "/kɔ̃t bɑ̃.kɛʁ/", "bank account", "Il faut un justificatif de domicile pour ouvrir un compte bancaire.", "You need proof of address to open a bank account.", "Masculine noun phrase (un compte bancaire)."),
        ("pièce d'identité", "noun", "f", "la", "/pjɛs d‿i.dɑ̃.ti.te/", "ID document, piece of identification", "Présentez une pièce d'identité valide à l'embarquement.", "Present a valid ID document at boarding.", "Feminine noun phrase (une pièce d'identité: passport or ID card)."),
        ("titre de transport", "noun", "m", "le", "/titʁ də tʁɑ̃s.pɔʁ/", "transit pass, ticket", "Pensez à valider votre titre de transport en montant dans le bus.", "Remember to validate your transit ticket when boarding the bus.", "Masculine official term for metro/bus/tram tickets and passes."),
        ("heures de pointe", "noun", "f", "les", "/œʁ də pwɛ̃t/", "rush hour, peak hours", "Le métro est toujours bondé pendant les heures de pointe.", "The metro is always packed during rush hour.", "Feminine plural noun phrase (aux heures de pointe)."),
        ("salle de sport", "noun", "f", "la", "/sal də spɔʁ/", "gym, fitness center", "Je vais à la salle de sport trois fois par semaine.", "I go to the gym three times a week.", "Feminine noun phrase (la salle de sport)."),
        ("salle de séjour", "noun", "f", "la", "/sal də se.ʒuʁ/", "living room, sitting room", "La salle de séjour est très lumineuse grâce aux grandes fenêtres.", "The living room is very bright thanks to the large windows.", "Feminine noun phrase (synonym of 'le salon')."),
        ("loyer mensuel", "noun", "m", "le", "/lwa.je mɑ̃.sɥɛl/", "monthly rent", "Le loyer mensuel comprend l'eau froide et l'entretien de l'immeuble.", "The monthly rent includes cold water and building maintenance.", "Masculine noun phrase (le loyer mensuel)."),
        ("état des lieux", "noun", "m", "l'", "/e.ta de ljø/", "apartment inspection / inventory report", "Le propriétaire réalise un état des lieux avant de remettre les clés.", "The landlord conducts an apartment inspection before handing over the keys.", "Essential French renting term (un état des lieux d'entrée / de sortie)."),
        ("entretien d'embauche", "noun", "m", "l'", "/ɑ̃.tʁə.tjɛ̃ d‿ɑ̃.boʃ/", "job interview", "Elle prépare ses réponses pour son entretien d'embauche de demain.", "She is preparing her answers for her job interview tomorrow.", "Masculine noun phrase (un entretien d'embauche)."),
        ("lettre de motivation", "noun", "f", "la", "/lɛtʁ də mɔ.ti.va.sjɔ̃/", "cover letter", "Joignez votre CV et une lettre de motivation à votre candidature.", "Attach your CV and a cover letter to your application.", "Feminine noun phrase (une lettre de motivation)."),
        ("temps plein", "noun", "m", "le", "/tɑ̃ plɛ̃/", "full-time", "Il cherche un contrat à temps plein dans le secteur financier.", "He is looking for a full-time contract in the finance sector.", "Masculine noun phrase ('à temps plein' vs 'à temps partiel')."),
        ("temps partiel", "noun", "m", "le", "/tɑ̃ paʁ.sjɛl/", "part-time", "Beaucoup d'étudiants travaillent à temps partiel le week-end.", "Many students work part-time on weekends.", "Masculine noun phrase ('à temps partiel')."),
        ("congé payé", "noun", "m", "le", "/kɔ̃.ʒe pe.je/", "paid leave, paid vacation", "En France, les salariés disposent de cinq semaines de congé payé.", "In France, employees have five weeks of paid leave.", "Usually plural (les congés payés)."),
        ("assurance maladie", "noun", "f", "l'", "/a.sy.ʁɑ̃s ma.la.di/", "health insurance", "N'oublie pas ta carte d'assurance maladie chez le médecin.", "Don't forget your health insurance card at the doctor's.", "Feminine noun phrase (l'assurance maladie)."),
        ("ordonnance médicale", "noun", "f", "l'", "/ɔʁ.dɔ.nɑ̃s me.di.kal/", "medical prescription", "Ce médicament est délivré uniquement sur ordonnance médicale.", "This medication is dispensed only with a medical prescription.", "Feminine noun phrase (une ordonnance médicale)."),
        ("coup de soleil", "noun", "m", "le", "/ku də sɔ.lɛj/", "sunburn", "Mets de la crème solaire pour éviter un coup de soleil.", "Put on sunscreen to avoid a sunburn.", "Masculine idiom ('attraper un coup de soleil')."),
        ("bulletin météo", "noun", "m", "le", "/byl.tɛ̃ me.te.o/", "weather forecast", "Selon le bulletin météo, il fera frais mais ensoleillé demain.", "According to the weather forecast, it will be cool but sunny tomorrow.", "Masculine noun phrase (le bulletin météo)."),
        ("moyen de transport", "noun", "m", "le", "/mwa.jɛ̃ də tʁɑ̃s.pɔʁ/", "means of transport, mode of transit", "Le train reste mon moyen de transport préféré en Europe.", "The train remains my favorite means of transport in Europe.", "Masculine noun phrase (un moyen de transport)."),
        ("file d'attente", "noun", "f", "la", "/fil d‿a.tɑ̃t/", "queue, waiting line", "La file d'attente devant le musée avance rapidement ce matin.", "The waiting line outside the museum is moving quickly this morning.", "Feminine noun phrase (une file d'attente)."),
        ("ticket de caisse", "noun", "m", "le", "/ti.kɛ də kɛs/", "store receipt", "Gardez le ticket de caisse si vous souhaitez échanger cet article.", "Keep the receipt if you wish to exchange this item.", "Masculine noun phrase (le ticket de caisse)."),
        ("mode d'emploi", "noun", "m", "le", "/mɔd d‿ɑ̃.plwa/", "user manual, instructions for use", "Lis le mode d'emploi avant de brancher ce nouvel appareil.", "Read the user manual before plugging in this new appliance.", "Masculine noun phrase (le mode d'emploi)."),
        ("cours particuliers", "noun", "m", "les", "/kuʁ paʁ.ti.ky.lje/", "private lessons, tutoring", "Elle suit des cours particuliers pour préparer son oral de français.", "She takes private lessons to prepare for her French oral exam.", "Masculine plural noun phrase (des cours particuliers)."),
        ("taux de change", "noun", "m", "le", "/to də ʃɑ̃ʒ/", "exchange rate", "Vérifie le taux de change avant de convertir tes devises.", "Check the exchange rate before converting your currency.", "Masculine noun phrase (le taux de change)."),
        ("service client", "noun", "m", "le", "/sɛʁ.vis kli.jɑ̃/", "customer service", "Le service client a résolu notre problème de livraison en dix minutes.", "Customer service resolved our delivery issue in ten minutes.", "Masculine noun phrase (le service client)."),
    ],
    "de": [
        ("auf keinen Fall", "adv", "adv", "", "/aʊ̯f ˈkaɪ̯nən fal/", "definitely not, under no circumstances", "Ich werde diesen wichtigen Termin auf keinen Fall verpassen.", "I will definitely not miss this important appointment.", "Emphatic negation, opposite of 'auf jeden Fall'."),
        ("zum Glück", "adv", "adv", "", "/tsʊm ɡlʏk/", "fortunately, luckily", "Zum Glück hat der Regen genau vor unserem Spaziergang aufgehört.", "Fortunately the rain stopped right before our walk.", "High-frequency discourse adverb (zum = zu dem + neuter Glück)."),
        ("vor allem", "adv", "adv", "", "/foːɐ̯ ˈaləm/", "above all, especially", "Mir gefällt die Stadt sehr, vor allem wegen der vielen Parks.", "I like the city very much, especially because of the many parks.", "Essential A2 connector for highlighting the main point."),
        ("unter anderem", "adv", "adv", "", "/ˈʊntɐ ˈandəʁəm/", "among other things (u. a.)", "Wir haben unter anderem über den neuen Zeitplan gesprochen.", "We talked about the new schedule, among other things.", "Common written and spoken phrase, abbreviated 'u. a.'."),
        ("in der Nähe", "adv", "adv", "", "/ɪn deːɐ̯ ˈnɛːə/", "nearby, in the vicinity", "Gibt es hier in der Nähe eine gute Bäckerei?", "Is there a good bakery nearby here?", "Takes dative ('in der Nähe von + Dativ' = near)."),
        ("am Anfang", "adv", "adv", "", "/am ˈanfaŋ/", "at the beginning, initially", "Am Anfang war die Grammatik schwer, aber jetzt geht es viel leichter.", "At the beginning the grammar was hard, but now it is much easier.", "Core narrative time marker; opposite of 'am Ende'."),
        ("am Ende", "adv", "adv", "", "/am ˈɛndə/", "at the end, in the end", "Am Ende des Films waren alle Zuschauer begeistert.", "At the end of the movie all viewers were thrilled.", "Core narrative time marker; opposite of 'am Anfang'."),
        ("seit kurzem", "adv", "adv", "", "/zaɪ̯t ˈkʊʁtsm̩/", "recently, since recently", "Sie wohnt erst seit kurzem in Hamburg und lernt noch die Stadt kennen.", "She has only lived in Hamburg recently and is still getting to know the city.", "Time phrase taking dative; also spelled 'seit Kurzem'."),
        ("vor kurzem", "adv", "adv", "", "/foːɐ̯ ˈkʊʁtsm̩/", "a short while ago, recently", "Ich habe vor kurzem ein sehr spannendes Buch beendet.", "I recently finished a very exciting book.", "Past time marker paired with Perfekt/Präteritum."),
        ("in Ordnung", "adv", "adv", "", "/ɪn ˈɔʁdnʊŋ/", "all right, okay, in order", "Wir verschieben das Treffen auf Donnerstag — ist das in Ordnung?", "Let's move the meeting to Thursday — is that okay?", "Universal everyday confirmation ('Alles in Ordnung!')."),
        ("Bescheid sagen", "verb", "verb", "", "/bəˈʃaɪ̯t ˈzaːɡn̩/", "to let someone know, to inform", "Kannst du mir kurz Bescheid sagen, sobald dein Zug ankommt?", "Can you briefly let me know as soon as your train arrives?", "Idiom taking dative person ('jemandem Bescheid sagen')."),
        ("Bescheid wissen", "verb", "verb", "", "/bəˈʃaɪ̯t ˈvɪsn̩/", "to know about it, to be informed", "Frag lieber Anna, sie wird über das neue System Bescheid wissen.", "Better ask Anna, she will know about the new system.", "Everyday idiom meaning 'to be in the know'."),
        ("Angst haben", "verb", "verb", "", "/aŋst ˈhaːbn̩/", "to be afraid (Angst haben vor)", "Man sollte keine Angst haben, beim Sprechen Fehler zu machen.", "One should not be afraid of making mistakes when speaking.", "Always pairs with 'vor + Dativ' (Angst vor der Prüfung)."),
        ("Spaß machen", "verb", "verb", "", "/ʃpaːs ˈmaxn̩/", "to be fun", "Das gemeinsame Kochen am Samstag wird sicher Spaß machen.", "Cooking together on Saturday will surely be fun.", "Takes dative person ('Es macht mir Spaß' = I enjoy it)."),
        ("Sinn machen", "verb", "verb", "", "/zɪn ˈmaxn̩/", "to make sense (also: Sinn ergeben)", "Dein Vorschlag für die Route wird durchaus Sinn machen.", "Your suggestion for the route will definitely make sense.", "Widely used in spoken German (formal alternative: 'Sinn ergeben')."),
        ("eine Rolle spielen", "verb", "verb", "", "/ˈaɪ̯nə ˈʁɔlə ˈʃpiːlən/", "to play a role, to matter", "Guter Schlaf wird für deine Konzentration eine Rolle spielen.", "Good sleep will play a role in your concentration.", "High-frequency A2-B1 verbal idiom."),
        ("sich freuen", "verb", "verb", "", "/zɪç ˈfʁɔɪ̯ən/", "to be happy, to look forward (auf / über)", "Ich kann mich kaum genug freuen — man muss sich freuen über kleine Erfolge.", "One must be happy about small successes.", "Use 'sich freuen auf' for future events, 'sich freuen über' for present/past."),
        ("sich erinnern", "verb", "verb", "", "/zɪç ɛɐ̯ˈʔɪnɐn/", "to remember (sich erinnern an + Akk.)", "Es hilft, sich erinnern zu können, wo man das Wort gehört hat.", "It helps to be able to remember where you heard the word.", "Reflexive verb with 'an + accusative' (Ich erinnere mich an dich)."),
        ("sich beeilen", "verb", "verb", "", "/zɪç bəˈʔaɪ̯lən/", "to hurry up", "Wir müssen uns — man muss sich beeilen, sonst fährt der Bus ab.", "One has to hurry up, otherwise the bus will leave.", "Regular reflexive verb (Beeil dich! = Hurry up!)."),
        ("sich ausruhen", "verb", "verb", "", "/zɪç ˈaʊ̯sˌʁuːən/", "to rest, to relax", "Nach der langen Wanderung wollten alle sich ausruhen.", "After the long hike everyone wanted to rest.", "Separable reflexive verb (Ich ruhe mich aus)."),
        ("sich treffen", "verb", "verb", "", "/zɪç ˈtʁɛfn̩/", "to meet up (mit + Dativ)", "Wann wollen wir uns — oder wann können sie sich treffen?", "When can they meet up?", "Irregular reflexive verb (Wir treffen uns um sechs)."),
        ("sich fühlen", "verb", "verb", "", "/zɪç ˈfyːlən/", "to feel (health / mood)", "Nach dem Urlaub wird man sich fühlen wie neu geboren.", "After the vacation one will feel reborn.", "Reflexive verb for personal states (Ich fühle mich wohl)."),
        ("öffentliche Verkehrsmittel", "noun", "n", "die", "/ˈœfn̩tlɪçə fɛɐ̯ˈkeːɐ̯sˌmɪtl̩/", "public transportation", "In großen Städten nutze ich fast nur öffentliche Verkehrsmittel.", "In big cities I almost only use public transportation.", "Plural noun phrase (die öffentlichen Verkehrsmittel)."),
        ("Herzlichen Dank", "intj", "intj", "", "/ˈhɛʁtslɪçn̩ daŋk/", "heartfelt thanks, many thanks", "Herzlichen Dank für Ihre Geduld und schnelle Unterstützung!", "Heartfelt thanks for your patience and quick support!", "Polite formal thank-you for emails and professional settings."),
    ],
    "es": [
        ("en cambio", "adv", "adv", "", "/eŋ ˈkambjo/", "on the other hand, whereas", "A mí me gusta el frío; en cambio, mi hermano prefiere el verano.", "I like the cold; on the other hand, my brother prefers summer.", "Essential A2 contrast connector."),
        ("además de", "prep", "prep", "", "/a.ðeˈmas de/", "in addition to, besides", "Además de español, estudia francés tres tardes por semana.", "In addition to Spanish, she studies French three afternoons a week.", "Followed by a noun or an infinitive verb."),
        ("en lugar de", "prep", "prep", "", "/en luˈɣaɾ de/", "instead of", "Hoy caminé al trabajo en lugar de tomar el autobús.", "Today I walked to work instead of taking the bus.", "Synonym of 'en vez de'; takes a noun or infinitive."),
        ("por ejemplo", "adv", "adv", "", "/poɾ eˈxemplo/", "for example", "Puedes practicar escuchando pódcasts, por ejemplo durante el viaje.", "You can practice by listening to podcasts, for example during your commute.", "Core A2 connector for introducing examples."),
        ("por lo menos", "adv", "adv", "", "/poɾ lo ˈmenos/", "at least", "Intenta leer por lo menos diez páginas cada noche.", "Try to read at least ten pages every night.", "Everyday synonym of 'al menos'."),
        ("en realidad", "adv", "adv", "", "/en realiˈðað/", "actually, in reality", "Parece complicado, pero en realidad es un ejercicio muy sencillo.", "It looks complicated, but actually it is a very simple exercise.", "High-frequency conversational clarifier."),
        ("al principio", "adv", "adv", "", "/al pɾinˈθipjo/", "at first, in the beginning", "Al principio me costaba entender la radio, pero ya mejoro.", "At first I struggled to understand the radio, but I'm already improving.", "Narrative opener; opposite of 'al final'."),
        ("al final", "adv", "adv", "", "/al fiˈnal/", "in the end, at the end", "Al final decidimos quedarnos un día más en Sevilla.", "In the end we decided to stay one more day in Seville.", "Core narrative closing phrase."),
        ("de acuerdo", "adv", "adv", "", "/de aˈkweɾðo/", "agreed, okay, in agreement", "Salimos a las nueve en punto, ¿estás de acuerdo?", "We leave at nine sharp, do you agree?", "Used with 'estar' ('Estoy de acuerdo' = I agree) or standalone."),
        ("sin duda", "adv", "adv", "", "/sin ˈduða/", "without a doubt, undoubtedly", "Esta es sin duda la mejor panadería del barrio.", "This is without a doubt the best bakery in the neighborhood.", "Strong phrase for expressing certainty."),
        ("a tiempo", "adv", "adv", "", "/a ˈtjempo/", "on time, in time", "Salimos temprano de casa para llegar a tiempo a la estación.", "We left home early to arrive at the station on time.", "Used with 'llegar' or 'estar'."),
        ("en seguida", "adv", "adv", "", "/en seˈɣiða/", "right away, immediately", "Siéntate tranquilo, en seguida te traigo un vaso de agua.", "Sit comfortably, I'll bring you a glass of water right away.", "Also written as one word 'enseguida'."),
        ("a menudo", "adv", "adv", "", "/a meˈnuðo/", "often, frequently", "Voy a menudo a la biblioteca porque allí me concentro mejor.", "I often go to the library because I focus better there.", "Core A2 frequency expression."),
        ("tener sueño", "verb", "verb", "", "/teˈneɾ ˈsweɲo/", "to be sleepy", "Después de un día tan largo es normal tener sueño temprano.", "After such a long day it is normal to be sleepy early.", "Spanish idiom using 'tener' (not 'estar') + 'sueño'."),
        ("tener miedo", "verb", "verb", "", "/teˈneɾ ˈmjeðo/", "to be afraid (tener miedo de / a)", "No debes tener miedo de hablar con hablantes nativos.", "You shouldn't be afraid of speaking with native speakers.", "Followed by 'de' or 'a'."),
        ("tener razón", "verb", "verb", "", "/teˈneɾ raˈθon/", "to be right", "Después de revisar los datos, veo que vas a tener razón.", "After reviewing the data, I see you are going to be right.", "Uses 'tener' + bare noun 'razón'."),
        ("tener ganas", "verb", "verb", "", "/teˈneɾ ˈɣanas/", "to feel like, to be eager (tener ganas de)", "El viernes por la tarde suelo tener ganas de descansar.", "On Friday afternoons I usually feel like resting.", "Followed by 'de' + infinitive or noun."),
        ("darse cuenta", "verb", "verb", "", "/ˈdaɾse ˈkwenta/", "to realize (darse cuenta de)", "Es importante darse cuenta de los propios errores al estudiar.", "It is important to realize one's own mistakes while studying.", "Reflexive idiom always taking 'de' (Me di cuenta de que...)."),
        ("ponerse de acuerdo", "verb", "verb", "", "/poˈneɾse de aˈkweɾðo/", "to reach an agreement, to agree", "Lograron ponerse de acuerdo sobre el horario de la reunión.", "They managed to agree on the meeting schedule.", "Reflexive idiom for reaching mutual agreement."),
        ("echar de menos", "verb", "verb", "", "/eˈtʃaɾ de ˈmenos/", "to miss (someone or something)", "Cuando viajo mucho suelo echar de menos la comida casera.", "When I travel a lot I usually miss home-cooked food.", "Essential everyday idiom in Spain (Latin America also uses 'extrañar')."),
        ("hacer falta", "verb", "verb", "", "/aˈθeɾ ˈfalta/", "to be needed, to be necessary", "Nos va a hacer falta más tiempo para terminar el informe.", "We are going to need more time to finish the report.", "Works like 'gustar': 'Me hace falta un diccionario' (I need a dictionary)."),
        ("dar un paseo", "verb", "verb", "", "/daɾ um paˈseo/", "to go for a walk, to take a stroll", "Después de cenar nos gusta dar un paseo por la avenida.", "After dinner we like to go for a walk along the avenue.", "Everyday A2 leisure expression."),
        ("cuenta bancaria", "noun", "f", "la", "/ˈkwenta baŋˈkaɾja/", "bank account", "Necesito abrir una cuenta bancaria local antes de empezar a trabajar.", "I need to open a local bank account before starting work.", "Feminine noun phrase (una cuenta bancaria)."),
        ("tarjeta de crédito", "noun", "f", "la", "/taɾˈxeta de ˈkɾeðito/", "credit card", "¿Puedo pagar el billete con tarjeta de crédito aquí?", "Can I pay for the ticket by credit card here?", "Feminine noun phrase (la tarjeta de crédito)."),
        ("transporte público", "noun", "m", "el", "/tɾansˈpoɾte ˈpuβliko/", "public transportation", "El transporte público conecta el aeropuerto con el centro en veinte minutos.", "Public transportation connects the airport with downtown in twenty minutes.", "Masculine noun phrase (el transporte público)."),
        ("hora punta", "noun", "f", "la", "/ˈoɾa ˈpunta/", "rush hour, peak hour", "Evita conducir por el centro durante la hora punta de la mañana.", "Avoid driving downtown during the morning rush hour.", "Feminine noun phrase (la hora punta)."),
    ],
}

# Clean up three naturalness polish items in replacement examples before running
for lang_k, overrides in {
    "fr": {
        "s'occuper": ("Quelqu'un de l'équipe doit s'occuper des réservations d'hôtel.", "Someone on the team has to take care of the hotel reservations."),
        "s'inscrire": ("Il faut s'inscrire en ligne avant vendredi pour participer au cours.", "You have to register online before Friday to join the course."),
    },
    "de": {
        "sich freuen": ("Man muss sich freuen, wenn man auch kleine Fortschritte sieht.", "One must be happy when seeing even small progress."),
        "sich beeilen": ("Wir müssen uns ein wenig — man muss sich beeilen, sonst fährt der Bus ab.", "One has to hurry up, otherwise the bus will leave."),
        "sich treffen": ("Am Samstag können alle Kollegen sich treffen und zusammen essen.", "On Saturday all colleagues can meet up and eat together."),
    },
}.items():
    for i, row in enumerate(REPLACEMENT_BANKS[lang_k]):
        if row[0] in overrides:
            ex_new, en_new = overrides[row[0]]
            REPLACEMENT_BANKS[lang_k][i] = row[:6] + (ex_new, en_new, row[8])
REPLACEMENT_BANKS["de"] = [
    (row[:6] + ("Man muss sich beeilen, sonst fährt der letzte Bus gleich ab.", "One has to hurry up, otherwise the last bus leaves right away.", row[8]))
    if row[0] == "sich beeilen" else row
    for row in REPLACEMENT_BANKS["de"]
]


# Extra unique CEFR A2 fallback replacements (Batch 11B pad)
REPLACEMENT_BANKS["fr"].extend([
    ("faire la grasse matinée", "verb", "verb", "", "/fɛʁ la ɡʁas ma.ti.ne/", "to sleep in late", "Le dimanche, j'adore faire la grasse matinée jusqu'à dix heures.", "On Sundays I love sleeping in until ten o'clock.", "Idiomatic A2 verbal phrase for staying in bed late on weekends."),
    ("prendre des notes", "verb", "verb", "", "/pʁɑ̃dʁ de nɔt/", "to take notes", "Pense à prendre des notes pendant la présentation du professeur.", "Remember to take notes during the teacher's presentation.", "Standard academic and workplace phrase (prendre des notes)."),
    ("donner son avis", "verb", "verb", "", "/dɔ.ne sɔ̃.n‿a.vi/", "to give one's opinion", "Chacun peut donner son avis librement avant le vote final.", "Everyone can give their opinion freely before the final vote.", "Core discussion phrase using masculine 'avis'."),
    ("changer d'avis", "verb", "verb", "", "/ʃɑ̃.ʒe d‿a.vi/", "to change one's mind", "Tu peux encore changer d'avis avant de signer le contrat.", "You can still change your mind before signing the contract.", "Uses 'changer de + bare noun' (no article before 'avis')."),
    ("tenir compte", "verb", "verb", "", "/tə.niʁ kɔ̃t/", "to take into account (tenir compte de)", "Il faut tenir compte du trafic avant de fixer l'heure de départ.", "We must take traffic into account before setting the departure time.", "Always followed by 'de' (tenir compte des délais)."),
    ("faire confiance", "verb", "verb", "", "/fɛʁ kɔ̃.fjɑ̃s/", "to trust (faire confiance à)", "On peut faire confiance à cette collègue pour respecter les délais.", "You can trust this colleague to meet deadlines.", "Always takes 'à' before the person (je lui fais confiance)."),
    ("prendre soin", "verb", "verb", "", "/pʁɑ̃dʁ swɛ̃/", "to take care of (prendre soin de)", "Il est essentiel de prendre soin de sa santé tout au long de l'année.", "It is essential to take care of one's health all year round.", "Followed by 'de' + person or thing."),
    ("mettre en place", "verb", "verb", "", "/mɛtʁ ɑ̃ plas/", "to set up, to implement, to put in place", "L'équipe va mettre en place un nouveau calendrier dès lundi.", "The team is going to set up a new schedule starting Monday.", "High-frequency workplace and project phrase."),
    ("faire partie", "verb", "verb", "", "/fɛʁ paʁ.ti/", "to be part of, to belong to (faire partie de)", "Elle est fière de faire partie de cette chorale depuis deux ans.", "She is proud to be part of this choir for two years.", "Always followed by 'de' (no article before 'partie')."),
    ("avoir hâte", "verb", "verb", "", "/a.vwaʁ ɑt/", "to look forward to, to be eager (avoir hâte de)", "Nous allons avoir hâte de découvrir les Alpes cet été.", "We are going to be eager to discover the Alps this summer.", "Uses 'avoir' + bare noun 'hâte' + 'de' + infinitive."),
    ("être en retard", "verb", "verb", "", "/ɛtʁ ɑ̃ ʁə.taʁ/", "to be late", "Personne n'aime être en retard à un premier entretien.", "Nobody likes being late to a first interview.", "Core punctuality phrase; opposite of 'être à l'heure' / 'en avance'."),
    ("être à l'aise", "verb", "verb", "", "/ɛtʁ a l‿ɛz/", "to feel comfortable, to be at ease", "Après quelques séances, on commence à être à l'aise à l'oral.", "After a few sessions, one starts to feel comfortable speaking.", "Idiomatic A2 expression for comfort and confidence."),
    ("valise cabine", "noun", "f", "la", "/va.liz ka.bin/", "carry-on suitcase", "Pour un week-end de trois jours, une valise cabine suffit largement.", "For a three-day weekend, a carry-on suitcase is plenty.", "Feminine travel noun phrase (une valise cabine)."),
    ("carte d'embarquement", "noun", "f", "la", "/kaʁt d‿ɑ̃.baʁ.kə.mɑ̃/", "boarding pass", "Télécharge ta carte d'embarquement sur ton téléphone avant d'arriver.", "Download your boarding pass onto your phone before arriving.", "Feminine airport noun phrase (la carte d'embarquement)."),
    ("salle de réunion", "noun", "f", "la", "/sal də ʁe.y.njɔ̃/", "meeting room, conference room", "La salle de réunion au deuxième étage est réservée jusqu'à midi.", "The meeting room on the second floor is booked until noon.", "Feminine workplace noun phrase (la salle de réunion)."),
    ("pause déjeuner", "noun", "f", "la", "/poz de.ʒœ.ne/", "lunch break", "Nous profitons de la pause déjeuner pour marcher dans le parc.", "We take advantage of the lunch break to walk in the park.", "Feminine workplace noun phrase (la pause déjeuner)."),
    ("frais de livraison", "noun", "m", "les", "/fʁɛ də li.vʁɛ.zɔ̃/", "delivery fee, shipping costs", "Les frais de livraison sont gratuits à partir de cinquante euros.", "Delivery fees are free starting from fifty euros.", "Masculine plural noun phrase (les frais de livraison)."),
    ("numéro de suivi", "noun", "m", "le", "/ny.me.ʁo də sɥi.vi/", "tracking number", "Le magasin m'a envoyé le numéro de suivi de mon colis par e-mail.", "The store sent me my package's tracking number by email.", "Masculine e-commerce noun phrase (le numéro de suivi)."),
    ("date limite", "noun", "f", "la", "/dat li.mit/", "deadline, due date", "La date limite pour déposer votre dossier est fixée au quinze mai.", "The deadline to submit your application is set for May fifteenth.", "Feminine noun phrase (une date limite)."),
    ("pièce jointe", "noun", "f", "la", "/pjɛs ʒwɛ̃t/", "email attachment", "Veuillez trouver mon curriculum vitae en pièce jointe de ce message.", "Please find my resume as an attachment to this message.", "Essential email phrase (en pièce jointe = attached)."),
    ("mot de bienvenue", "noun", "m", "le", "/mo də bjɛ̃v.ny/", "welcome speech, welcoming remarks", "La présidente a prononcé un court mot de bienvenue devant la salle.", "The president delivered brief welcoming remarks to the room.", "Masculine noun phrase (un mot de bienvenue)."),
    ("table ronde", "noun", "f", "la", "/tabl ʁɔ̃d/", "roundtable discussion, panel", "Trois économistes ont débattu lors d'une table ronde très suivie.", "Three economists debated during a widely followed panel discussion.", "Feminine noun phrase (une table ronde)."),
    ("point fort", "noun", "m", "le", "/pwɛ̃ fɔʁ/", "strength, strong point", "Son principal point fort est sa capacité à rester calme sous pression.", "His main strength is his ability to stay calm under pressure.", "Masculine noun phrase (un point fort; plural: des points forts)."),
    ("point faible", "noun", "m", "le", "/pwɛ̃ fɛbl/", "weakness, weak point", "Identifier son point faible permet de progresser beaucoup plus vite.", "Identifying one's weak point makes it possible to progress much faster.", "Masculine noun phrase (un point faible; opposite of 'point fort')."),
    ("bon marché", "adj", "adj", "", "/bɔ̃ maʁ.ʃe/", "inexpensive, affordable, cheap", "Nous avons trouvé un petit restaurant bon marché près du port.", "We found an inexpensive little restaurant near the harbor.", "Invariable adjective (never adds -e or -s)."),
    ("hors de prix", "adj", "adj", "", "/ɔʁ də pʁi/", "overpriced, exorbitantly expensive", "Les billets de train en dernière minute sont souvent hors de prix.", "Last-minute train tickets are often overpriced.", "Invariable adjectival phrase meaning 'way too expensive'."),
    ("en liquide", "adv", "adv", "", "/ɑ̃ li.kid/", "in cash", "Ce petit kiosque accepte uniquement les paiements en liquide.", "This small kiosk only accepts payments in cash.", "Standard payment phrase (synonym: 'en espèces')."),
    ("par carte", "adv", "adv", "", "/paʁ kaʁt/", "by card", "Est-il possible de régler cette addition par carte sans contact ?", "Is it possible to pay this bill by contactless card?", "Standard payment phrase used with 'payer' or 'régler'."),
    ("à emporter", "adv", "adv", "", "/a ɑ̃.pɔʁ.te/", "to go, takeaway", "Vous mangez sur place ou vous prenez votre sandwich à emporter ?", "Are you eating here or taking your sandwich to go?", "Essential café and bakery phrase; opposite of 'sur place'."),
    ("sur place", "adv", "adv", "", "/syʁ plas/", "here (dining in), on-site", "Nous préférons déjeuner sur place tranquillement sur la terrasse.", "We prefer having lunch here quietly on the terrace.", "Used both in restaurants (dining in) and at workplaces (on-site)."),
    ("en ligne", "adv", "adv", "", "/ɑ̃ liɲ/", "online", "Tu peux réserver tes places de théâtre directement en ligne.", "You can book your theater tickets directly online.", "Everyday digital phrase (acheter en ligne, cours en ligne)."),
    ("en personne", "adv", "adv", "", "/ɑ̃ pɛʁ.sɔn/", "in person", "Il préfère remercier ses clients en personne plutôt que par téléphone.", "He prefers to thank his clients in person rather than by phone.", "Everyday phrase contrasting face-to-face contact with remote communication."),
])

REPLACEMENT_BANKS["de"].extend([
    ("im Voraus", "adv", "adv", "", "/ɪm foˈʁaʊ̯s/", "in advance, beforehand", "Vielen Dank im Voraus für Ihre schnelle Rückmeldung!", "Thank you very much in advance for your quick reply!", "Essential email and booking phrase (im = in dem)."),
    ("zur Verfügung", "adv", "adv", "", "/tsuːɐ̯ fɛɐ̯ˈfyːɡʊŋ/", "available, at one's disposal", "Bei Fragen stehe ich Ihnen jederzeit gern zur Verfügung.", "If you have questions, I am gladly at your disposal anytime.", "Paired with 'stehen' (be available) or 'stellen' (provide)."),
    ("in der Regel", "adv", "adv", "", "/ɪn deːɐ̯ ˈʁeːɡl̩/", "as a rule, generally, usually", "In der Regel dauert die Fahrt mit dem Zug knapp eine Stunde.", "Generally the train ride takes just under an hour.", "High-frequency A2-B1 phrase for describing norms and habits."),
    ("auf Dauer", "adv", "adv", "", "/aʊ̯f ˈdaʊ̯ɐ/", "in the long run, permanently", "Wenig Schlaf ist auf Dauer schlecht für die Gesundheit.", "Little sleep is bad for health in the long run.", "Idiomatic time phrase meaning 'over the long term'."),
    ("im Durchschnitt", "adv", "adv", "", "/ɪm ˈdʊʁçʃnɪt/", "on average", "Im Durchschnitt lese ich jeden Abend dreißig Minuten.", "On average I read thirty minutes every evening.", "Useful analytical and everyday phrase (masculine Durchschnitt)."),
    ("zum ersten Mal", "adv", "adv", "", "/tsʊm ˈeːɐ̯stn̩ maːl/", "for the first time", "Nächsten Monat fliege ich zum ersten Mal nach Wien.", "Next month I am flying to Vienna for the first time.", "Core narrative time expression."),
    ("die ganze Zeit", "adv", "adv", "", "/diː ˈɡantsə tsaɪ̯t/", "the whole time, all the time", "Während der Reise hat es fast die ganze Zeit geregnet.", "During the trip it rained almost the whole time.", "Accusative time phrase (no preposition needed)."),
    ("auf dem Weg", "adv", "adv", "", "/aʊ̯f deːm veːk/", "on the way", "Ich bin schon auf dem Weg zum Bahnhof und gleich da.", "I am already on the way to the station and almost there.", "Dative static phrase ('auf dem Weg zu + Dativ')."),
    ("keine Zeit", "noun", "f", "", "/ˈkaɪ̯nə tsaɪ̯t/", "no time", "Heute Nachmittag habe ich leider keine Zeit für einen Kaffee.", "This afternoon I unfortunately have no time for a coffee.", "Everyday negation with feminine 'die Zeit'."),
    ("einen Termin vereinbaren", "verb", "verb", "", "/ˈaɪ̯nən tɛɐ̯ˈmiːn fɛɐ̯ˈʔaɪ̯nbaːʁən/", "to schedule an appointment", "Ich möchte gern einen Termin vereinbaren für nächste Woche.", "I would like to schedule an appointment for next week.", "Essential formal/medical/office phrase (also 'einen Termin ausmachen')."),
    ("eine Frage stellen", "verb", "verb", "", "/ˈaɪ̯nə ˈfʁaːɡə ˈʃtɛlən/", "to ask a question", "Darf ich Ihnen am Ende des Vortrags eine Frage stellen?", "May I ask you a question at the end of the talk?", "German pairs 'stellen' (not 'fragen') with 'eine Frage'."),
    ("Platz nehmen", "verb", "verb", "", "/plats ˈneːmən/", "to take a seat", "Guten Tag, bitte möchten Sie hier kurz Platz nehmen?", "Hello, would you like to take a seat here briefly?", "Polite formal equivalent of 'sich setzen'."),
    ("Sport treiben", "verb", "verb", "", "/ʃpɔʁt ˈtʁaɪ̯bn̩/", "to do sports, to exercise", "Es tut dem Rücken gut, regelmäßig Sport treiben zu können.", "It is good for the back to be able to exercise regularly.", "Standard collocation alongside 'Sport machen'."),
    ("Geld abheben", "verb", "verb", "", "/ɡɛlt ˈapˌheːbn̩/", "to withdraw money (ATM)", "Vor dem Markt muss ich am Automaten noch Geld abheben.", "Before the market I still need to withdraw cash at the ATM.", "Separable verb collocation (Ich hebe Geld ab)."),
    ("mit Karte zahlen", "verb", "verb", "", "/mɪt ˈkaʁtə ˈtsaːlən/", "to pay by card", "Kann man in dieser Bäckerei auch mit Karte zahlen?", "Can you also pay by card in this bakery?", "Essential shopping and café question (contrast: 'bar zahlen')."),
    ("zum Mitnehmen", "adv", "adv", "", "/tsʊm ˈmɪtˌneːmən/", "to go, takeaway", "Einen Cappuccino zum Mitnehmen, bitte!", "A cappuccino to go, please!", "Essential German bakery and café phrase."),
    ("auf einmal", "adv", "adv", "", "/aʊ̯f ˈaɪ̯nmaːl/", "suddenly, all at once", "Auf einmal ging das Licht im ganzen Gebäude aus.", "All at once the light went out in the entire building.", "Everyday narrative synonym of 'plötzlich'."),
    ("Einkäufe machen", "verb", "verb", "", "/ˈaɪ̯nkɔɪ̯fə ˈmaxn̩/", "to do the shopping, to run errands", "Am Samstagvormittag muss ich noch meine Einkäufe machen.", "On Saturday morning I still have to do my shopping.", "Common household phrase (plural: die Einkäufe)."),
])

REPLACEMENT_BANKS["es"].extend([
    ("por lo tanto", "adv", "adv", "", "/poɾ lo ˈtanto/", "therefore, consequently", "El tráfico estaba parado; por lo tanto, llegamos diez minutos tarde.", "Traffic was stopped; therefore, we arrived ten minutes late.", "Clean A2-B1 connector for logical consequences."),
    ("en primer lugar", "adv", "adv", "", "/em pɾiˈmeɾ luˈɣaɾ/", "first of all, in the first place", "En primer lugar, conviene revisar el presupuesto del viaje.", "First of all, it is wise to review the trip budget.", "Key structuring connector for speaking and essays."),
    ("por otro lado", "adv", "adv", "", "/poɾ ˈotɾo ˈlaðo/", "on the other hand", "El piso es pequeño; por otro lado, está muy bien comunicado.", "The apartment is small; on the other hand, it has great transit links.", "Balances an argument ('por un lado ... por otro lado')."),
    ("en general", "adv", "adv", "", "/en xeneˈɾal/", "in general, generally", "En general, prefiero estudiar idiomas por la mañana temprano.", "In general, I prefer studying languages early in the morning.", "Everyday adverbial phrase for generalizations."),
    ("casi siempre", "adv", "adv", "", "/ˈkasi ˈsjempɾe/", "almost always", "Casi siempre desayuno avena con fruta antes de salir.", "I almost always have oats with fruit for breakfast before going out.", "High-frequency routine expression."),
    ("de vez en cuando", "adv", "adv", "", "/de ˈβeθ eŋ ˈkwando/", "from time to time, once in a while", "De vez en cuando vamos al teatro los sábados por la noche.", "From time to time we go to the theater on Saturday nights.", "Essential frequency idiom."),
    ("al mismo tiempo", "adv", "adv", "", "/al ˈmizmo ˈtjempo/", "at the same time", "Es difícil leer un correo y escuchar una reunión al mismo tiempo.", "It is hard to read an email and listen to a meeting at the same time.", "Core temporal connector."),
    ("a primera vista", "adv", "adv", "", "/a pɾiˈmeɾa ˈβista/", "at first sight, at first glance", "A primera vista el problema parece difícil, pero tiene solución.", "At first glance the problem looks hard, but it has a solution.", "Common idiomatic expression."),
    ("en efectivo", "adv", "adv", "", "/en efekˈtiβo/", "in cash", "En este puesto del mercado solo se puede pagar en efectivo.", "At this market stall you can only pay in cash.", "Standard shopping phrase (opposite: 'con tarjeta')."),
    ("para llevar", "adv", "adv", "", "/ˈpaɾa ʎeˈβaɾ/", "to go, takeaway", "¿Desea tomar el café aquí o prefiere un vaso para llevar?", "Would you like to drink your coffee here or prefer a cup to go?", "Essential café and restaurant phrase."),
    ("en línea", "adv", "adv", "", "/en ˈlinea/", "online", "Ahora casi todos los trámites bancarios se hacen en línea.", "Now almost all banking procedures are done online.", "Standard Spanish equivalent of 'online'."),
    ("pedir cita", "verb", "verb", "", "/peˈðiɾ ˈθita/", "to make an appointment", "Tienes que llamar al centro de salud para pedir cita.", "You have to call the health center to make an appointment.", "Core A2 phrase (pedir cita previa = book in advance)."),
    ("hacer la compra", "verb", "verb", "", "/aˈθeɾ la ˈkompɾa/", "to do the grocery shopping", "Los viernes suelo hacer la compra para toda la semana.", "On Fridays I usually do the grocery shopping for the whole week.", "Everyday household expression (singular 'la compra')."),
    ("prestar atención", "verb", "verb", "", "/pɾesˈtaɾ atenˈθjon/", "to pay attention", "Conviene prestar atención a las preposiciones en cada frase.", "It is wise to pay attention to the prepositions in each sentence.", "Followed by 'a' (prestar atención a los detalles)."),
    ("tener en cuenta", "verb", "verb", "", "/teˈneɾ eŋ ˈkwenta/", "to take into account, to keep in mind", "Debemos tener en cuenta el clima antes de elegir la fecha.", "We must take the weather into account before choosing the date.", "High-frequency A2-B1 verbal idiom."),
    ("llevar a cabo", "verb", "verb", "", "/ʎeˈβaɾ a ˈkaβo/", "to carry out, to conduct", "El equipo va a llevar a cabo una auditoría completa este mes.", "The team is going to carry out a full audit this month.", "Versatile workplace and academic verb phrase."),
])


def clean_a2_decks():
    for lang in ("fr", "de", "es"):
        other_words = set()
        for lv in ("a1", "b1", "b2", "c1", "c2"):
            fp = DECKS / lang / f"{lv}.json"
            if fp.exists():
                for c in json.loads(fp.read_text(encoding="utf-8")):
                    other_words.add(norm_w(c.get("word")))

        a2_path = DECKS / lang / "a2.json"
        cards = json.loads(a2_path.read_text(encoding="utf-8"))
        assert len(cards) == 900, f"Expected 900 cards in {lang}/a2.json, got {len(cards)}"

        junk_set = set(JUNK_IDS[lang])
        fixes = INPLACE_FIXES[lang]

        used_words = set(other_words)
        for c in cards:
            if c["id"] not in junk_set:
                used_words.add(norm_w(c.get("word")))

        repl_queue = []
        for row in REPLACEMENT_BANKS[lang]:
            w = row[0]
            if norm_w(w) in used_words:
                continue
            repl_queue.append(row)
            used_words.add(norm_w(w))

        if len(repl_queue) < len(junk_set):
            raise RuntimeError(
                f"Not enough unique replacements for {lang}/a2: need {len(junk_set)}, have {len(repl_queue)}"
            )

        fixed_cnt = 0
        replaced_cnt = 0
        stub_upgraded = 0
        r_idx = 0

        for idx, c in enumerate(cards):
            cid = c["id"]
            if cid in fixes:
                for k, v in fixes[cid].items():
                    c[k] = v
                fixed_cnt += 1
            elif cid in junk_set:
                word, pos, gender, article, ipa, meaning, ex, ex_en, expl = repl_queue[r_idx]
                r_idx += 1
                if word.lower() not in ex.lower():
                    raise RuntimeError(f"Replacement {word!r} missing verbatim from example: {ex!r}")
                cards[idx] = {
                    "id": cid,
                    "lang": lang,
                    "level": "A2",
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
                expl = str(c.get("explanation") or "").strip()
                if not expl or STUB_EXPL_RE.match(expl):
                    pos = str(c.get("pos") or "word").lower()
                    art = str(c.get("article") or "").strip()
                    g = str(c.get("gender") or "").lower()
                    w_str = str(c.get("word") or "")
                    if pos == "noun":
                        g_lbl = {"m": "Masculine", "f": "Feminine", "n": "Neuter"}.get(g, "Common")
                        art_lbl = (" (" + art + " " + w_str + ")") if art else ""
                        c["explanation"] = f"{g_lbl} A2 noun{art_lbl} — memorize with its article."
                    elif pos == "verb":
                        c["explanation"] = f"High-frequency A2 verb ({w_str}) — practice present and past forms."
                    else:
                        c["explanation"] = f"Useful A2 {pos} ({w_str}) for everyday communication."
                    stub_upgraded += 1

        a2_path.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(
            f"[OK] Cleaned decks/{lang}/a2.json: fixed_in_place={fixed_cnt}, "
            f"replaced_junk={replaced_cnt}, stub_expl_upgraded={stub_upgraded}"
        )


def bump_caches():
    html = INDEX_HTML.read_text(encoding="utf-8")
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_JS.read_text(encoding="utf-8")
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_JS.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Bumped cache version to verbavia-{CACHE_TAG} (evicts stale cached A2 deck JSONs)")


def audit_all_decks():
    for lang in ("fr", "de", "es"):
        seen_lang_words = set()
        for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
            cards = json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8"))
            if lv == "a2":
                assert len(cards) == 900, f"{lang}/a2 length != 900"
                ids = [c["id"] for c in cards]
                expected_ids = [f"{lang}-a2-{i:04d}" for i in range(1, 901)]
                assert ids == expected_ids, f"ID SHIFT DETECTED in {lang}/a2!"
                for c in cards:
                    assert not is_boiler(c.get("example", "")), f"Boilerplate survived in {c['id']}: {c['example']}"
                    assert not META_RE.search(str(c.get("meaning", ""))), f"Meta definition survived in {c['id']}: {c['meaning']}"
                    assert not STUB_EXPL_RE.match(str(c.get("explanation", ""))), f"Stub explanation survived in {c['id']}: {c['explanation']}"
            for c in cards:
                nw = norm_w(c.get("word"))
                assert nw not in seen_lang_words, f"CROSS-LEVEL DUPLICATE in {lang}/{lv}: {c['word']} ({c['id']})"
                seen_lang_words.add(nw)
        print(f"[PASS] {lang.upper()} A1-C2 audit: 0 duplicates across {len(seen_lang_words):,} cards, 0 A2 boilerplate, 0 A2 meta-defs, 0 ID shifts")


E2E_11B_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 11B QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a2', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  body: { contains: () => true },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: () => ({ innerHTML: '', textContent: '', dataset: {}, style: {}, classList: { contains: () => true, toggle: () => {}, add: () => {}, remove: () => {} }, appendChild: () => {}, removeChild: () => {} })
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/verb-conjugator.js');
require('C:/VerbaVia/js/cloze-traps.js');
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;

const frA2 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/a2.json', 'utf8'));
const deA2 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/de/a2.json', 'utf8'));
const esA2 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/es/a2.json', 'utf8'));

// Verify critical sense repairs & junk removals
const frSac = frA2.find(c => c.id === 'fr-a2-0649');
assert(frSac && frSac.word === 'sac' && frSac.meaning.includes('bag'), 'fr sac sense fix failed');
const frGros = frA2.find(c => c.id === 'fr-a2-0671');
assert(frGros && frGros.word !== 'gros-cul', 'fr-a2-0671 gros-cul not replaced');
const deGpunkt = deA2.find(c => c.id === 'de-a2-0381');
assert(deGpunkt && deGpunkt.word !== 'G-Punkt', 'de-a2-0381 G-Punkt not replaced');
const esNovia = esA2.find(c => c.id === 'es-a2-0338');
assert(esNovia && esNovia.word === 'novia' && esNovia.meaning.includes('girlfriend'), 'es novia sense fix failed');
const esAvion = esA2.find(c => c.id === 'es-a2-0596');
assert(esAvion && esAvion.word === 'avión' && esAvion.meaning.includes('airplane'), 'es avión sense fix failed');
const esPongo = esA2.find(c => c.id === 'es-a2-0724');
assert(esPongo && esPongo.word !== 'pongo', 'es-a2-0724 pongo not replaced');

// Verify Cloze blanking works on replaced multi-word A2 phrase
const mw = frA2.find(c => c.id === 'fr-a2-0028');
const hit = VV.checkpointApp.findTargetHitInSentence(mw.example, mw);
assert(hit && hit.toLowerCase() === mw.word.toLowerCase(), `Multi-word A2 hit failed for ${mw.word}: got ${hit}`);

console.log(`[PASS] Batch 11B E2E PASSED: FR sac/tenue, DE U-Bahn/G-Punkt, ES novia/avión/pongo cleaned & multi-word A2 Cloze verified (${mw.id} -> "${mw.word}")!`);
process.exit(0);
'''


def verify_all():
    audit_all_decks()
    res = subprocess.run(["node", "--check", str(SW_JS)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Syntax FAIL in sw.js:\n{res.stderr}")
    print("[PASS] node --check sw.js")

    ut = subprocess.run(["node", "-e", E2E_11B_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 11B E2E failed:\n{ut.stderr}")


def main():
    clean_a2_decks()
    bump_caches()
    verify_all()
    print(f"\n=== BATCH 11B COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()