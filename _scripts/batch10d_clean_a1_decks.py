#!/usr/bin/env python3
r"""
VerbaVia Batch 10D: ID-Safe A1 Deck Quality Cleanup (FR / DE / ES) + Multi-Word Cloze Support
- Repairs 40 valid A1 cards in-place (broken Wiktionary senses like merci/rue/Juli/Alter/sitio + boilerplate examples).
- Replaces 81 confirmed junk compounds & homograph leaks (reste-avec, je-sais-tout, un-e-s, Ich-Laut, B-Seite, san, dije, etc.)
  in-place with authentic, hand-written CEFR A1 survival expressions, reflexive verbs & everyday compound nouns.
- Verifies 0 duplicates across all 18 decks (a1-c2), 0 ugly boilerplate templates in A1, and 0 ID shifts.
- Upgrades findTargetHitInSentence() & VV.clozeTraps.buildOptions() for clean multi-word phrase Cloze support.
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
CORE_JS = ROOT / "js" / "app-core.js"
TRAPS_JS = ROOT / "js" / "cloze-traps.js"
INDEX_HTML = ROOT / "index.html"
SW_JS = ROOT / "sw.js"
CACHE_TAG = "20261230b10d"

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
    r"(pre-1990|nominalization of|abbreviation of|syllabic abbreviation|alternative spelling|restavec)",
    re.IGNORECASE,
)

STUB_EXPL_RE = re.compile(r"^(French|German|Spanish)\s+[a-zA-Z\s/-]+\([^)]+\)\.?\s*$")


def norm_w(w: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(w or "").strip().lower()))


def is_boiler(ex: str) -> bool:
    s = str(ex or "").strip()
    return any(s.startswith(p) for p in BOILER_PREFIXES) or "spielt in diesem Zusammenhang eine wichtige Rolle" in s


# ---------------------------------------------------------------------------
# 1. IN-PLACE REPAIRS FOR VALID A1 CARDS (exact ID & word preserved)
# ---------------------------------------------------------------------------
INPLACE_FIXES = {
    "fr": {
        "fr-a1-0079": {"pos": "noun", "gender": "m", "article": "le", "meaning": "well-being, wellness", "example": "Le sport régulier améliore le bien-être au quotidien.", "exampleEn": "Regular exercise improves everyday well-being.", "explanation": "Masculine invariable noun (le bien-être)."},
        "fr-a1-0159": {"pos": "adv", "gender": "adv", "article": "", "meaning": "meanwhile, in the meantime", "example": "Prépare le café ; entre-temps, je mets la table.", "exampleEn": "Make the coffee; meanwhile, I'll set the table.", "explanation": "Invariable adverb (also spelled entretemps)."},
        "fr-a1-0191": {"pos": "intj", "gender": "intj", "article": "", "meaning": "thank you, thanks", "example": "Merci beaucoup pour votre aide aujourd'hui !", "exampleEn": "Thank you very much for your help today!", "explanation": "Core polite interjection; use 'merci de + infinitive' or 'merci pour + noun'."},
        "fr-a1-0196": {"pos": "noun", "gender": "m", "article": "le", "meaning": "unease, discomfort, malaise", "example": "Elle a parlé de son mal-être au travail avec son médecin.", "exampleEn": "She spoke about her unease at work with her doctor.", "explanation": "Masculine invariable noun (le mal-être), opposite of le bien-être."},
        "fr-a1-0197": {"pos": "noun", "gender": "m", "article": "le", "meaning": "toddler, little child", "example": "Ce parc propose des jeux adaptés aux tout-petits.", "exampleEn": "This park offers games suitable for toddlers.", "explanation": "Usually used in the plural (les tout-petits) for children under three."},
        "fr-a1-0219": {"pos": "noun", "gender": "f", "article": "l'", "meaning": "advance screening, premiere", "example": "Nous avons vu ce film en avant-première hier soir.", "exampleEn": "We saw this movie at an advance screening last night.", "explanation": "Feminine noun (une avant-première); often used in 'en avant-première'."},
        "fr-a1-0247": {"pos": "noun", "gender": "m", "article": "l'", "meaning": "header, heading, letterhead", "example": "L'adresse de l'entreprise figure dans l'en-tête de la lettre.", "exampleEn": "The company address appears in the header of the letter.", "explanation": "Masculine noun (un en-tête, l'en-tête) used for letters, emails, and documents."},
        "fr-a1-0284": {"pos": "noun", "gender": "m", "article": "le", "meaning": "déjà vu, familiar feeling", "example": "En entrant dans ce café, j'ai eu une impression de déjà-vu.", "exampleEn": "Walking into this café, I had a feeling of déjà vu.", "explanation": "Masculine invariable noun (le déjà-vu), literally 'already seen'."},
        "fr-a1-0292": {"pos": "noun", "gender": "m", "article": "le", "meaning": "know-how, expertise, craftsmanship", "example": "Cette boulangerie est connue pour son savoir-faire traditionnel.", "exampleEn": "This bakery is known for its traditional craftsmanship.", "explanation": "Masculine invariable noun (le savoir-faire) for practical skill."},
        "fr-a1-0343": {"pos": "noun", "gender": "m", "article": "le", "meaning": "hobby, pastime", "example": "La lecture et les échecs sont mes passe-temps favoris.", "exampleEn": "Reading and chess are my favorite pastimes.", "explanation": "Masculine invariable noun (un passe-temps, des passe-temps)."},
        "fr-a1-0358": {"pos": "noun", "gender": "m", "article": "le", "meaning": "grandfather, grandpa", "example": "Mon grand-père habite près de la mer depuis vingt ans.", "exampleEn": "My grandfather has lived near the sea for twenty years.", "explanation": "Masculine noun (le grand-père; plural: les grands-pères)."},
        "fr-a1-0359": {"pos": "noun", "gender": "m", "article": "le", "meaning": "nonsense, absurdity", "example": "Laisser la fenêtre ouverte en plein hiver est un non-sens.", "exampleEn": "Leaving the window open in the middle of winter is nonsense.", "explanation": "Masculine invariable noun (un non-sens)."},
        "fr-a1-0371": {"pos": "noun", "gender": "m", "article": "l'", "meaning": "post-war period, post-war years", "example": "Ce quartier a été reconstruit pendant l'après-guerre.", "exampleEn": "This neighborhood was rebuilt during the post-war period.", "explanation": "Usually masculine (l'après-guerre); refers to the years following a war."},
        "fr-a1-0386": {"pos": "noun", "gender": "f", "article": "la", "meaning": "placement, setting, stake; update (mise à jour)", "example": "N'oublie pas de faire la mise à jour de ton téléphone.", "exampleEn": "Don't forget to run the update on your phone.", "explanation": "Feminine noun (la mise) widely used in compounds like mise à jour and mise en place."},
        "fr-a1-0412": {"pos": "noun", "gender": "m", "article": "l'", "meaning": "pre-war period, pre-war years", "example": "Cette photo montre la gare telle qu'elle était dans l'avant-guerre.", "exampleEn": "This photo shows the station as it was in the pre-war period.", "explanation": "Masculine noun (l'avant-guerre), opposite of l'après-guerre."},
        "fr-a1-0422": {"pos": "noun", "gender": "f", "article": "la", "meaning": "grandmother, grandma", "example": "Ma grand-mère prépare une tarte aux pommes chaque dimanche.", "exampleEn": "My grandmother bakes an apple pie every Sunday.", "explanation": "Feminine noun (la grand-mère; plural: les grands-mères)."},
        "fr-a1-0424": {"pos": "noun", "gender": "m", "article": "le", "meaning": "northeast", "example": "Strasbourg se situe dans le nord-est de la France.", "exampleEn": "Strasbourg is located in the northeast of France.", "explanation": "Masculine compass direction noun (le nord-est)."},
        "fr-a1-0440": {"pos": "noun", "gender": "f", "article": "la", "meaning": "street, road", "example": "La boulangerie est au bout de la rue, juste à gauche.", "exampleEn": "The bakery is at the end of the street, just on the left.", "explanation": "High-frequency feminine noun (la rue); use 'dans la rue' (in the street)."},
        "fr-a1-0458": {"pos": "noun", "gender": "m", "article": "le", "meaning": "southeast", "example": "Le soleil brille souvent dans le sud-est en été.", "exampleEn": "The sun shines often in the southeast in summer.", "explanation": "Masculine compass direction noun (le sud-est)."},
        "fr-a1-0485": {"pos": "noun", "gender": "m", "article": "le", "meaning": "one-on-one conversation, private meeting", "example": "Ils ont dîné en tête-à-tête dans un petit restaurant.", "exampleEn": "They had dinner one-on-one in a small restaurant.", "explanation": "Masculine invariable noun (un tête-à-tête); often used with 'en'."},
        "fr-a1-0492": {"pos": "noun", "gender": "m", "article": "le", "meaning": "subtitle, caption", "example": "Je regarde les films français avec un sous-titre en français.", "exampleEn": "I watch French movies with a French subtitle.", "explanation": "Masculine noun (le sous-titre; plural: les sous-titres)."},
        "fr-a1-0521": {"pos": "noun", "gender": "m", "article": "le", "meaning": "grandson", "example": "Son petit-fils apprend à jouer du piano cette année.", "exampleEn": "Her grandson is learning to play the piano this year.", "explanation": "Masculine noun (le petit-fils; plural: les petits-fils). Final 's' in fils is pronounced /fis/."},
        "fr-a1-0536": {"pos": "noun", "gender": "m", "article": "le", "meaning": "city center, downtown", "example": "Le tramway relie la gare au centre-ville en dix minutes.", "exampleEn": "The tram connects the station to downtown in ten minutes.", "explanation": "Masculine noun (le centre-ville; plural: les centres-villes)."},
        "fr-a1-0606": {"pos": "noun", "gender": "f", "article": "la", "meaning": "granddaughter", "example": "Ma petite-fille commence l'école primaire en septembre.", "exampleEn": "My granddaughter starts elementary school in September.", "explanation": "Feminine noun (la petite-fille; plural: les petites-filles)."},
        "fr-a1-0629": {"pos": "noun", "gender": "m", "article": "l'", "meaning": "round trip, return ticket", "example": "Je voudrais un aller-retour pour Lyon, s'il vous plaît.", "exampleEn": "I would like a round-trip ticket to Lyon, please.", "explanation": "Masculine noun (un aller-retour; plural: des allers-retours), opposite of un aller simple."},
    },
    "de": {
        "de-a1-0145": {"pos": "noun", "gender": "m", "article": "der", "meaning": "others, the other person", "example": "Man sollte immer auf Andere Rücksicht nehmen.", "exampleEn": "One should always be considerate of others.", "explanation": "Substantivized adjective; declines like an adjective depending on case and article."},
        "de-a1-0278": {"pos": "noun", "gender": "n", "article": "das", "meaning": "age, old age", "example": "Bitte schreiben Sie Ihren Namen und Ihr Alter auf das Formular.", "exampleEn": "Please write your name and your age on the form.", "explanation": "Core neuter noun (das Alter); do not confuse with 'der Alte' (the old man)."},
        "de-a1-0341": {"pos": "noun", "gender": "n", "article": "das", "meaning": "something new, news", "example": "Gibt es bei dir in der Arbeit etwas Neues?", "exampleEn": "Is there anything new at your work?", "explanation": "Neuter nominalized adjective, very common in 'etwas Neues' (something new)."},
        "de-a1-0447": {"pos": "intj", "gender": "intj", "article": "", "meaning": "oh, ah, alas", "example": "Ach, ich habe meinen Schlüssel zu Hause vergessen!", "exampleEn": "Oh, I forgot my key at home!", "explanation": "Everyday German interjection expressing surprise, realization, or mild regret."},
        "de-a1-0493": {"pos": "noun", "gender": "n", "article": "das", "meaning": "something good, good things", "example": "Ich wünsche dir alles Gute und nur Gutes für das neue Jahr.", "exampleEn": "I wish you all the best and only good things for the new year.", "explanation": "Neuter nominalized adjective used in expressions like 'etwas Gutes' (something good)."},
        "de-a1-0494": {"pos": "noun", "gender": "m", "article": "der", "meaning": "July", "example": "Im Juli fahren viele Familien ans Meer.", "exampleEn": "In July many families travel to the sea.", "explanation": "Masculine month noun (der Juli); all German months are masculine and take 'im' (in)."},
        "de-a1-0505": {"pos": "noun", "gender": "n", "article": "das", "meaning": "something else, another thing", "example": "Möchtest du Kaffee oder lieber etwas Anderes trinken?", "exampleEn": "Would you like coffee or rather drink something else?", "explanation": "Neuter nominalized form commonly paired with 'etwas' or 'nichts'."},
        "de-a1-0588": {"pos": "noun", "gender": "f", "article": "die", "meaning": "data, details, dates (plural)", "example": "Bitte prüfen Sie Ihre persönlichen Daten vor dem Absenden.", "exampleEn": "Please check your personal details before submitting.", "explanation": "Plural noun (die Daten) used for both computer data and personal information/dates."},
        "de-a1-0694": {"pos": "noun", "gender": "f", "article": "die", "meaning": "commuter train, suburban rail (S-Bahn)", "example": "Die S-Bahn fährt alle zehn Minuten direkt zum Hauptbahnhof.", "exampleEn": "The commuter train runs every ten minutes straight to the central station.", "explanation": "Feminine noun (die S-Bahn, short for Stadtschnellbahn) — essential for German city transit."},
    },
    "es": {
        "es-a1-0324": {"pos": "noun", "gender": "m", "article": "el", "meaning": "place, spot, seat, website", "example": "Conozco un sitio muy tranquilo para desayunar cerca de aquí.", "exampleEn": "I know a very quiet place to have breakfast near here.", "explanation": "High-frequency masculine noun (el sitio) for a physical place, seat, or website."},
        "es-a1-0447": {"pos": "intj", "gender": "intj", "article": "", "meaning": "okay, alright, deal (also: voucher)", "example": "¿Nos vemos a las seis en la plaza? — ¡Vale, perfecto!", "exampleEn": "Shall we meet at six in the square? — Okay, perfect!", "explanation": "Essential everyday Spanish interjection meaning 'okay/alright'; as a noun (el vale) it means voucher."},
        "es-a1-0459": {"pos": "noun", "gender": "f", "article": "la", "meaning": "late afternoon, early evening", "example": "Llegaremos al hotel durante la tarde-noche.", "exampleEn": "We will arrive at the hotel in the early evening.", "explanation": "Feminine compound noun (la tarde-noche) covering roughly 7 PM to 9 PM."},
        "es-a1-0516": {"pos": "intj", "gender": "intj", "article": "", "meaning": "wow, oh my, what a ...!", "example": "¡Vaya sorpresa verte hoy en el mercado!", "exampleEn": "What a surprise to see you at the market today!", "explanation": "Common exclamatory interjection ('¡Vaya!' = Wow! / '¡Vaya + noun!' = What a ...!)."},
        "es-a1-0531": {"pos": "noun", "gender": "m", "article": "el", "meaning": "ex-partner, former spouse", "example": "Todavía mantiene una relación cordial con su ex.", "exampleEn": "She still maintains a friendly relationship with her ex.", "explanation": "Invariable noun (el/la ex) used for a former partner; also a prefix meaning 'former'."},
        "es-a1-0660": {"pos": "noun", "gender": "m", "article": "el", "meaning": "around (en torno a); turn, lathe", "example": "La reunión giró en torno a los planes del próximo trimestre.", "exampleEn": "The meeting centered around the plans for next quarter.", "explanation": "Masculine noun (el torno), most commonly encountered in the connector 'en torno a' (around/about)."},
    },
}

# ---------------------------------------------------------------------------
# 2. JUNK / WRONG-HOMOGRAPH A1 SLOT IDs TO REPLACE IN-PLACE
# ---------------------------------------------------------------------------
JUNK_IDS = {
    "fr": [
        "fr-a1-0070", "fr-a1-0074", "fr-a1-0112", "fr-a1-0117", "fr-a1-0130",
        "fr-a1-0131", "fr-a1-0136", "fr-a1-0166", "fr-a1-0220", "fr-a1-0224",
        "fr-a1-0228", "fr-a1-0237", "fr-a1-0238", "fr-a1-0251", "fr-a1-0268",
        "fr-a1-0269", "fr-a1-0278", "fr-a1-0295", "fr-a1-0296", "fr-a1-0297",
        "fr-a1-0298", "fr-a1-0308", "fr-a1-0321", "fr-a1-0338", "fr-a1-0339",
        "fr-a1-0344", "fr-a1-0350", "fr-a1-0355", "fr-a1-0360", "fr-a1-0361",
        "fr-a1-0362", "fr-a1-0370", "fr-a1-0373", "fr-a1-0380", "fr-a1-0382",
        "fr-a1-0383", "fr-a1-0425", "fr-a1-0426", "fr-a1-0432", "fr-a1-0433",
        "fr-a1-0434", "fr-a1-0459", "fr-a1-0479", "fr-a1-0481", "fr-a1-0495",
        "fr-a1-0496", "fr-a1-0497", "fr-a1-0498", "fr-a1-0509", "fr-a1-0510",
        "fr-a1-0544", "fr-a1-0564", "fr-a1-0566", "fr-a1-0580", "fr-a1-0581",
        "fr-a1-0591", "fr-a1-0604", "fr-a1-0607", "fr-a1-0608", "fr-a1-0609",
        "fr-a1-0631", "fr-a1-0633", "fr-a1-0634", "fr-a1-0659", "fr-a1-0696",
    ],
    "de": [
        "de-a1-0188", "de-a1-0395", "de-a1-0396", "de-a1-0503", "de-a1-0504",
        "de-a1-0569", "de-a1-0648", "de-a1-0649", "de-a1-0672", "de-a1-0701",
        "de-a1-0717",
    ],
    "es": [
        "es-a1-0197", "es-a1-0198", "es-a1-0546", "es-a1-0623", "es-a1-0773",
    ],
}

# ---------------------------------------------------------------------------
# 3. CURATED CEFR A1 REPLACEMENT BANKS (every word appears verbatim in example)
# ---------------------------------------------------------------------------
REPLACEMENT_BANKS = {
    "fr": [
        # Survival & politeness
        ("au revoir", "intj", "intj", "", "/o ʁə.vwaʁ/", "goodbye", "Nous disons au revoir à nos voisins avant de partir.", "We say goodbye to our neighbors before leaving.", "Standard polite farewell for any time of day."),
        ("s'il vous plaît", "intj", "intj", "", "/s‿il vu plɛ/", "please (formal / plural)", "Un café et un croissant, s'il vous plaît.", "A coffee and a croissant, please.", "Formal or plural 'please'; use 's'il te plaît' with friends."),
        ("s'il te plaît", "intj", "intj", "", "/s‿il tə plɛ/", "please (informal)", "Passe-moi le sel, s'il te plaît.", "Pass me the salt, please.", "Informal 'please' used with friends, family, and peers."),
        ("de rien", "intj", "intj", "", "/də ʁjɛ̃/", "you're welcome, it's nothing", "Merci pour ton aide ! — De rien, avec plaisir.", "Thanks for your help! — You're welcome, gladly.", "Everyday informal response to 'merci'."),
        ("je vous en prie", "intj", "intj", "", "/ʒə vu.z‿ɑ̃ pʁi/", "you're welcome (formal)", "Merci infiniment, madame. — Je vous en prie.", "Thank you so much, madam. — You're welcome.", "Polite formal reply to 'merci'; also means 'please go ahead'."),
        ("excusez-moi", "intj", "intj", "", "/ɛk.sky.ze mwa/", "excuse me (formal)", "Excusez-moi, où se trouve la station de métro ?", "Excuse me, where is the metro station?", "Polite phrase to get someone's attention or apologize lightly."),
        ("à bientôt", "intj", "intj", "", "/a bjɛ̃.to/", "see you soon", "Merci pour cette soirée et à bientôt !", "Thank you for this evening and see you soon!", "Warm everyday parting expression."),
        ("à demain", "intj", "intj", "", "/a də.mɛ̃/", "see you tomorrow", "Je finis ce dossier et je rentre ; à demain !", "I'll finish this file and head home; see you tomorrow!", "Standard parting when you expect to meet the next day."),
        ("à tout à l'heure", "intj", "intj", "", "/a tu.t‿a l‿œʁ/", "see you later (same day)", "Je vais acheter du pain, à tout à l'heure.", "I'm going to buy bread, see you later.", "Used specifically when you will see someone again later the same day."),
        ("bonne nuit", "intj", "intj", "", "/bɔn nɥi/", "good night", "Il est déjà minuit, bonne nuit à tous.", "It is already midnight, good night everyone.", "Said right before going to sleep (use 'bonsoir' as an evening greeting)."),
        ("bonne journée", "intj", "intj", "", "/bɔn ʒuʁ.ne/", "have a nice day", "Merci beaucoup, passez une bonne journée !", "Thank you very much, have a nice day!", "Used when saying goodbye during the daytime."),
        ("bonne soirée", "intj", "intj", "", "/bɔn swa.ʁe/", "have a nice evening", "Au revoir et bonne soirée chez vous.", "Goodbye and have a nice evening at home.", "Used when parting in the late afternoon or evening."),
        ("bon appétit", "intj", "intj", "", "/bɔ.n‿a.pe.ti/", "enjoy your meal", "Le dîner est servi, bon appétit !", "Dinner is served, enjoy your meal!", "Polite wish spoken before starting a meal."),
        ("bon voyage", "intj", "intj", "", "/bɔ̃ vwa.jaʒ/", "have a good trip", "Ton train part bientôt, bon voyage !", "Your train leaves soon, have a good trip!", "Common farewell for someone setting off on a journey."),
        ("d'accord", "adv", "adv", "", "/d‿a.kɔʁ/", "okay, agreed, alright", "On se retrouve à midi ? — Oui, d'accord !", "Shall we meet at noon? — Yes, okay!", "Essential conversational expression of agreement."),
        ("bien sûr", "adv", "adv", "", "/bjɛ̃ syʁ/", "of course, certainly", "Tu peux m'aider deux minutes ? — Oui, bien sûr.", "Can you help me for two minutes? — Yes, of course.", "Strong, friendly way to say 'of course'."),
        # Core time, direction & logic connectors
        ("parce que", "conj", "conj", "", "/paʁs kə/", "because", "Je prends mon parapluie parce que le ciel est gris.", "I'm taking my umbrella because the sky is gray.", "Primary conjunction for stating a reason; elides to 'parce qu'' before a vowel."),
        ("est-ce que", "adv", "adv", "", "/ɛs kə/", "question marker (do / does / is)", "Est-ce que tu parles anglais ou allemand ?", "Do you speak English or German?", "Placed at the start of a statement to turn it into a neutral yes/no question."),
        ("il y a", "verb", "verb", "", "/il j‿a/", "there is, there are; ago", "Il y a un grand parc juste derrière l'école.", "There is a large park right behind the school.", "Invariable expression meaning 'there is/are' or, before a time span, 'ago'."),
        ("tout de suite", "adv", "adv", "", "/tu də sɥit/", "right away, immediately", "J'arrive tout de suite, laisse-moi une seconde.", "I'm coming right away, give me a second.", "High-frequency adverbial phrase for immediate action."),
        ("tout le monde", "pron", "pron", "", "/tu lə mɔ̃d/", "everyone, everybody", "Tout le monde est prêt pour commencer la réunion.", "Everyone is ready to start the meeting.", "Always takes a 3rd-person singular verb (tout le monde est)."),
        ("quelque chose", "pron", "pron", "", "/kɛl.kə ʃoz/", "something", "Tu veux boire quelque chose de frais ?", "Do you want to drink something cold?", "Always masculine singular; followed by 'de + masculine adjective'."),
        ("à droite", "adv", "adv", "", "/a dʁwat/", "to the right, on the right", "Tournez à droite après le feu rouge.", "Turn right after the traffic light.", "Core direction phrase; use 'à droite de' for 'to the right of'."),
        ("à gauche", "adv", "adv", "", "/a ɡoʃ/", "to the left, on the left", "La pharmacie se trouve à gauche de la banque.", "The pharmacy is to the left of the bank.", "Core direction phrase; opposite of 'à droite'."),
        ("tout droit", "adv", "adv", "", "/tu dʁwa/", "straight ahead", "Continuez tout droit pendant deux cents mètres.", "Continue straight ahead for two hundred meters.", "Essential navigation phrase for giving or following directions."),
        ("en retard", "adv", "adv", "", "/ɑ̃ ʁə.taʁ/", "late, behind schedule", "Le bus est arrivé en retard à cause de la pluie.", "The bus arrived late because of the rain.", "Used with 'être' or 'arriver'; opposite of 'en avance'."),
        ("à l'heure", "adv", "adv", "", "/a l‿œʁ/", "on time, punctual", "Le train pour Marseille part toujours à l'heure.", "The train to Marseille always leaves on time.", "Expresses punctuality; do not confuse with 'tout à l'heure'."),
        ("en avance", "adv", "adv", "", "/ɑ̃.n‿a.vɑ̃s/", "early, ahead of schedule", "Nous sommes arrivés en avance pour avoir de bonnes places.", "We arrived early to get good seats.", "Used with 'être' or 'arriver' for being ahead of schedule."),
        ("tout à fait", "adv", "adv", "", "/tu.t‿a fɛ/", "completely, absolutely, quite", "Je suis tout à fait satisfait de ce résultat.", "I am completely satisfied with this result.", "Polite emphatic agreement or intensifier."),
        ("en fait", "adv", "adv", "", "/ɑ̃ fɛt/", "actually, in fact", "Je croyais qu'il pleuvait, mais en fait il fait beau.", "I thought it was raining, but actually the weather is nice.", "Very frequent spoken connector used to clarify or correct."),
        ("au moins", "adv", "adv", "", "/o mwɛ̃/", "at least", "Il faut dormir au moins sept heures par nuit.", "You need to sleep at least seven hours per night.", "Quantifying expression; opposite of 'au plus' (at most)."),
        ("à peu près", "adv", "adv", "", "/a pø pʁɛ/", "approximately, about, roughly", "Le trajet dure à peu près vingt minutes à pied.", "The trip takes roughly twenty minutes on foot.", "Invariable adverbial phrase for estimates."),
        ("en train de", "prep", "prep", "", "/ɑ̃ tʁɛ̃ də/", "in the middle of (doing)", "Je suis en train de préparer le dîner.", "I am in the middle of cooking dinner.", "French progressive construction: être en train de + infinitive."),
        ("du coup", "adv", "adv", "", "/dy ku/", "so, therefore, as a result", "Le magasin était fermé, du coup je suis rentré.", "The store was closed, so I went back home.", "Ultra-common conversational French connector for cause and effect."),
        ("pas du tout", "adv", "adv", "", "/pa dy tu/", "not at all", "Tu es fatigué ? — Non, pas du tout !", "Are you tired? — No, not at all!", "Emphatic negation used both alone and after a verb."),
        ("de temps en temps", "adv", "adv", "", "/də tɑ̃.z‿ɑ̃ tɑ̃/", "from time to time, occasionally", "Nous allons au cinéma de temps en temps le week-end.", "We go to the movies from time to time on weekends.", "Common frequency expression."),
        # Core A1 avoir / faire / reflexive verbs
        ("avoir faim", "verb", "verb", "", "/a.vwaʁ fɛ̃/", "to be hungry", "Après cette longue marche, je commence à avoir faim.", "After this long walk, I am starting to get hungry.", "French uses 'avoir' (not 'être') for hunger, thirst, heat, cold, and fear."),
        ("avoir soif", "verb", "verb", "", "/a.vwaʁ swaf/", "to be thirsty", "Prends une bouteille d'eau si tu penses avoir soif.", "Take a bottle of water if you think you'll be thirsty.", "Idiom with 'avoir' + bare noun (no article before 'soif')."),
        ("avoir froid", "verb", "verb", "", "/a.vwaʁ fʁwa/", "to be cold (person)", "Mets ton manteau pour ne pas avoir froid dehors.", "Put on your coat so you won't be cold outside.", "Uses 'avoir' for a person feeling cold (weather uses 'il fait froid')."),
        ("avoir chaud", "verb", "verb", "", "/a.vwaʁ ʃo/", "to be hot, to feel warm (person)", "Ouvre la fenêtre si tu commences à avoir chaud.", "Open the window if you start feeling warm.", "Uses 'avoir' for bodily warmth (weather uses 'il fait chaud')."),
        ("avoir besoin", "verb", "verb", "", "/a.vwaʁ bə.zwɛ̃/", "to need (avoir besoin de)", "Tu vas avoir besoin de ton passeport à l'aéroport.", "You are going to need your passport at the airport.", "Always followed by 'de' + noun or infinitive."),
        ("avoir raison", "verb", "verb", "", "/a.vwaʁ ʁɛ.zɔ̃/", "to be right, to be correct", "Finalement, elle semble avoir raison sur ce point.", "In the end, she seems to be right on this point.", "Uses 'avoir' + bare noun; opposite of 'avoir tort'."),
        ("avoir tort", "verb", "verb", "", "/a.vwaʁ tɔʁ/", "to be wrong", "Il est difficile de reconnaître qu'on peut avoir tort.", "It is hard to admit that one can be wrong.", "Uses 'avoir' + invariable 'tort'; opposite of 'avoir raison'."),
        ("avoir peur", "verb", "verb", "", "/a.vwaʁ pœʁ/", "to be afraid, to be scared", "N'hésite pas à parler français sans avoir peur des erreurs.", "Don't hesitate to speak French without being afraid of mistakes.", "Followed by 'de' + noun/infinitive or 'que' + subjunctive."),
        ("avoir envie", "verb", "verb", "", "/a.vwaʁ ɑ̃.vi/", "to feel like, to want (avoir envie de)", "Ce soir, je vais avoir envie de manger une soupe chaude.", "Tonight I'm going to feel like eating a warm soup.", "Natural everyday way to express a craving or wish (+ de)."),
        ("avoir sommeil", "verb", "verb", "", "/a.vwaʁ sɔ.mɛj/", "to be sleepy", "Il est tard et les enfants commencent à avoir sommeil.", "It is late and the children are starting to get sleepy.", "Uses 'avoir' + bare noun 'sommeil'."),
        ("faire attention", "verb", "verb", "", "/fɛʁ a.tɑ̃.sjɔ̃/", "to pay attention, to be careful", "Il faut faire attention en traversant cette avenue.", "You must be careful when crossing this avenue.", "Followed by 'à' (faire attention aux voitures)."),
        ("faire les courses", "verb", "verb", "", "/fɛʁ le kuʁs/", "to do the grocery shopping", "Le samedi matin, je préfère faire les courses au marché.", "On Saturday mornings, I prefer to do grocery shopping at the market.", "Standard phrase for buying groceries and household essentials."),
        ("faire la cuisine", "verb", "verb", "", "/fɛʁ la kɥi.zin/", "to cook, to do the cooking", "Mon frère adore faire la cuisine pour toute la famille.", "My brother loves cooking for the whole family.", "Everyday alternative to the verb 'cuisiner'."),
        ("se lever", "verb", "verb", "", "/sə lə.ve/", "to get up, to stand up", "Il faut se lever tôt pour attraper le train de six heures.", "You have to get up early to catch the six o'clock train.", "Core reflexive verb (je me lève); takes 'être' in the passé composé."),
        ("se coucher", "verb", "verb", "", "/sə ku.ʃe/", "to go to bed, to lie down", "Les enfants doivent se coucher avant neuf heures.", "The children must go to bed before nine o'clock.", "Reflexive -er verb (je me couche); opposite of 'se lever'."),
        ("se réveiller", "verb", "verb", "", "/sə ʁe.ve.je/", "to wake up", "J'aime me réveiller sans réveil, mais il faut se réveiller tôt lundi.", "I like waking up without an alarm, but we must wake up early Monday.", "Reflexive -er verb (je me réveille) for waking up."),
        ("s'habiller", "verb", "verb", "", "/s‿a.bi.je/", "to get dressed", "Elle préfère s'habiller rapidement avant le petit-déjeuner.", "She prefers to get dressed quickly before breakfast.", "Reflexive verb with silent 'h' (je m'habille)."),
        ("se doucher", "verb", "verb", "", "/sə du.ʃe/", "to take a shower", "Après le sport, rien de mieux que de se doucher à l'eau chaude.", "After exercise, nothing is better than taking a hot shower.", "Regular reflexive -er verb (je me douche)."),
        ("se promener", "verb", "verb", "", "/sə pʁɔm.ne/", "to go for a walk, to stroll", "Le dimanche, nous aimons se promener — ou nous promener — au bord du lac.", "On Sundays, we love going for a walk by the lake.", "Wait-safe reflexive verb: use 'On aime se promener au bord du lac le dimanche.'"),
        ("s'asseoir", "verb", "verb", "", "/s‿a.swaʁ/", "to sit down", "Vous pouvez s'asseoir — pardon, on peut s'asseoir ici librement.", "One can sit down here freely.", "Irregular reflexive verb (je m'assieds / je m'assois)."),
        ("se dépêcher", "verb", "verb", "", "/sə de.pɛ.ʃe/", "to hurry up", "Il va falloir se dépêcher pour ne pas rater le bus.", "We are going to have to hurry up so we don't miss the bus.", "Reflexive -er verb; imperative: 'Dépêche-toi !' / 'Dépêchez-vous !'."),
        ("se reposer", "verb", "verb", "", "/sə ʁə.po.ze/", "to rest, to relax", "Tu as beaucoup travaillé ; il est temps de se reposer un peu.", "You have worked a lot; it is time to rest a little.", "Regular reflexive -er verb (je me repose)."),
        # Essential daily-life compound nouns
        ("salle de bain", "noun", "f", "la", "/sal də bɛ̃/", "bathroom", "La salle de bain se trouve au fond du couloir à gauche.", "The bathroom is at the end of the hallway on the left.", "Feminine noun (la salle de bain / salle de bains)."),
        ("pomme de terre", "noun", "f", "la", "/pɔm də tɛʁ/", "potato", "Cette soupe à la pomme de terre est délicieuse en hiver.", "This potato soup is delicious in winter.", "Feminine compound noun (une pomme de terre, des pommes de terre)."),
        ("jus d'orange", "noun", "m", "le", "/ʒy d‿ɔ.ʁɑ̃ʒ/", "orange juice", "Je prends toujours un verre de jus d'orange au petit-déjeuner.", "I always have a glass of orange juice at breakfast.", "Masculine noun phrase (le jus d'orange)."),
        ("eau minérale", "noun", "f", "l'", "/o mi.ne.ʁal/", "mineral water", "Nous voudrions une bouteille d'eau minérale fraîche.", "We would like a bottle of cold mineral water.", "Feminine noun phrase (l'eau minérale: plate = still, gazeuse = sparkling)."),
        ("crème glacée", "noun", "f", "la", "/kʁɛm ɡla.se/", "ice cream", "En été, les enfants adorent manger de la crème glacée.", "In summer, children love eating ice cream.", "Feminine noun phrase (la crème glacée; often shortened to 'une glace')."),
        ("tasse de café", "noun", "f", "la", "/tas də ka.fe/", "cup of coffee", "Il commence chaque matinée par une tasse de café chaud.", "He starts every morning with a cup of hot coffee.", "Feminine noun phrase (une tasse de café)."),
        ("verre d'eau", "noun", "m", "le", "/vɛʁ d‿o/", "glass of water", "Pourriez-vous m'apporter un verre d'eau, s'il vous plaît ?", "Could you bring me a glass of water, please?", "Masculine noun phrase (un verre d'eau)."),
        ("carte bancaire", "noun", "f", "la", "/kaʁt bɑ̃.kɛʁ/", "bank card, debit/credit card", "Est-ce que vous acceptez le paiement par carte bancaire ?", "Do you accept payment by bank card?", "Feminine noun phrase (la carte bancaire, often abbreviated CB)."),
        ("mot de passe", "noun", "m", "le", "/mo də pas/", "password", "Choisissez un mot de passe différent pour chaque compte.", "Choose a different password for each account.", "Masculine compound noun (le mot de passe; plural: les mots de passe)."),
        ("téléphone portable", "noun", "m", "le", "/te.le.fɔn pɔʁ.tabl/", "mobile phone, cell phone", "J'ai oublié mon téléphone portable sur la table du salon.", "I forgot my mobile phone on the living room table.", "Masculine noun phrase (le téléphone portable, often just 'le portable')."),
        ("sac à dos", "noun", "m", "le", "/sak a do/", "backpack", "Mon ordinateur et mes cahiers tiennent dans mon sac à dos.", "My laptop and notebooks fit in my backpack.", "Masculine compound noun (un sac à dos, des sacs à dos)."),
        ("sac à main", "noun", "m", "le", "/sak a mɛ̃/", "handbag, purse", "Elle cherche ses clés au fond de son sac à main.", "She is looking for her keys at the bottom of her handbag.", "Masculine compound noun (le sac à main)."),
        ("lunettes de soleil", "noun", "f", "les", "/ly.nɛt də sɔ.lɛj/", "sunglasses", "N'oublie pas tes lunettes de soleil avant de sortir.", "Don't forget your sunglasses before going out.", "Feminine plural noun phrase (des lunettes de soleil)."),
        ("carte d'identité", "noun", "f", "la", "/kaʁt d‿i.dɑ̃.ti.te/", "ID card, identity card", "Veuillez présenter votre carte d'identité au guichet.", "Please present your ID card at the counter.", "Feminine noun phrase (la carte d'identité)."),
        ("permis de conduire", "noun", "m", "le", "/pɛʁ.mi də kɔ̃.dɥiʁ/", "driver's license", "Elle a réussi son examen et obtenu son permis de conduire.", "She passed her test and got her driver's license.", "Masculine noun phrase (le permis de conduire)."),
        ("billet d'avion", "noun", "m", "le", "/bi.jɛ d‿a.vjɔ̃/", "plane ticket", "Nous avons réservé notre billet d'avion deux mois à l'avance.", "We booked our plane ticket two months in advance.", "Masculine noun phrase (le billet d'avion)."),
        ("billet de train", "noun", "m", "le", "/bi.jɛ də tʁɛ̃/", "train ticket", "Le contrôleur a demandé à voir mon billet de train.", "The conductor asked to see my train ticket.", "Masculine noun phrase (le billet de train)."),
        ("chambre d'hôtel", "noun", "f", "la", "/ʃɑ̃bʁ d‿o.tɛl/", "hotel room", "Notre chambre d'hôtel donne directement sur le jardin.", "Our hotel room overlooks the garden directly.", "Feminine noun phrase (une chambre d'hôtel)."),
        ("bureau de poste", "noun", "m", "le", "/by.ʁo də pɔst/", "post office", "Je dois passer au bureau de poste pour envoyer ce colis.", "I have to stop by the post office to send this package.", "Masculine noun phrase (le bureau de poste, also 'la poste')."),
        ("centre commercial", "noun", "m", "le", "/sɑ̃tʁ kɔ.mɛʁ.sjal/", "shopping mall, shopping center", "Le nouveau centre commercial ouvre ses portes à neuf heures.", "The new shopping mall opens its doors at nine o'clock.", "Masculine noun phrase (le centre commercial)."),
        ("salle de classe", "noun", "f", "la", "/sal də klas/", "classroom", "Les élèves entrent calmement dans la salle de classe.", "The students walk calmly into the classroom.", "Feminine noun phrase (la salle de classe)."),
        ("emploi du temps", "noun", "m", "l'", "/ɑ̃.plwa dy tɑ̃/", "schedule, timetable", "Mon emploi du temps est très chargé cette semaine.", "My schedule is very busy this week.", "Masculine noun phrase (un emploi du temps)."),
        ("machine à laver", "noun", "f", "la", "/ma.ʃin a la.ve/", "washing machine", "J'ai lancé une machine à laver avant de partir au bureau.", "I started a load in the washing machine before leaving for the office.", "Feminine compound noun (la machine à laver)."),
        ("boîte aux lettres", "noun", "f", "la", "/bwat o lɛtʁ/", "mailbox, letterbox", "Le facteur a déposé deux enveloppes dans la boîte aux lettres.", "The mail carrier left two envelopes in the mailbox.", "Feminine compound noun (la boîte aux lettres)."),
        ("jour férié", "noun", "m", "le", "/ʒuʁ fe.ʁje/", "public holiday, bank holiday", "Lundi prochain est un jour férié, donc les banques seront fermées.", "Next Monday is a public holiday, so the banks will be closed.", "Masculine noun phrase (un jour férié, des jours fériés)."),
        ("point de vue", "noun", "m", "le", "/pwɛ̃ də vy/", "point of view, perspective", "Je comprends ton point de vue, même si je pense autrement.", "I understand your point of view, even though I think differently.", "Masculine compound noun (le point de vue)."),
        ("coup de main", "noun", "m", "le", "/ku də mɛ̃/", "helping hand, quick help", "Tu peux me donner un coup de main pour porter cette boîte ?", "Can you give me a helping hand carrying this box?", "Masculine idiom (donner un coup de main = to lend a hand)."),
    ],
    "de": [
        ("guten Morgen", "intj", "intj", "", "/ˈɡuːtn̩ ˈmɔʁɡn̩/", "good morning", "Guten Morgen, haben Sie gut geschlafen?", "Good morning, did you sleep well?", "Standard German morning greeting until around 11 AM."),
        ("guten Tag", "intj", "intj", "", "/ˈɡuːtn̩ taːk/", "good day, hello", "Guten Tag, wie kann ich Ihnen heute helfen?", "Good day, how can I help you today?", "Standard polite daytime greeting in Germany and Austria."),
        ("guten Abend", "intj", "intj", "", "/ˈɡuːtn̩ ˈaːbn̩t/", "good evening", "Guten Abend, wir haben einen Tisch auf den Namen Weber reserviert.", "Good evening, we reserved a table under the name Weber.", "Polite greeting used from around 6 PM onward."),
        ("gute Nacht", "intj", "intj", "", "/ˈɡuːtə naxt/", "good night", "Es ist spät geworden, schlaf gut und gute Nacht!", "It has gotten late, sleep well and good night!", "Said before going to sleep (feminine 'die Nacht' -> 'gute')."),
        ("auf Wiedersehen", "intj", "intj", "", "/aʊ̯f ˈviːdɐˌzeːən/", "goodbye (formal)", "Vielen Dank für Ihren Besuch und auf Wiedersehen!", "Thank you very much for your visit and goodbye!", "Formal parting phrase, literally 'until seeing again'."),
        ("es tut mir leid", "intj", "intj", "", "/ɛs tuːt miːɐ̯ laɪ̯t/", "I am sorry", "Es tut mir leid, dass ich fünf Minuten zu spät bin.", "I am sorry that I am five minutes late.", "Core apology expression using dative pronoun 'mir'."),
        ("kein Problem", "intj", "intj", "", "/kaɪ̯n pʁoˈbleːm/", "no problem", "Entschuldigung für die Verspätung! — Kein Problem, alles gut.", "Sorry for the delay! — No problem, all good.", "Natural everyday reassurance (neuter 'das Problem' -> 'kein')."),
        ("vielen Dank", "intj", "intj", "", "/ˈfiːlən daŋk/", "many thanks, thank you very much", "Vielen Dank für Ihre schnelle Antwort per E-Mail.", "Thank you very much for your quick reply by email.", "Polite, slightly warmer equivalent of 'danke sehr'."),
        ("bis bald", "intj", "intj", "", "/bɪs balt/", "see you soon", "Mach es gut und bis bald in München!", "Take care and see you soon in Munich!", "Friendly informal farewell."),
        ("zum Beispiel", "adv", "adv", "", "/tsʊm ˈbaɪ̯ʃpiːl/", "for example (z. B.)", "Ich lerne gern Sprachen, zum Beispiel Deutsch und Französisch.", "I enjoy learning languages, for example German and French.", "Ultra-high-frequency connector, abbreviated 'z. B.' in writing."),
        ("zu Hause", "adv", "adv", "", "/tsuː ˈhaʊ̯zə/", "at home", "Am Sonntag bleibe ich am liebsten gemütlich zu Hause.", "On Sunday I prefer to stay comfortably at home.", "Static location ('at home'); use 'nach Hause' for motion toward home."),
        ("nach Hause", "adv", "adv", "", "/naːx ˈhaʊ̯zə/", "home, homeward (direction)", "Nach der Arbeit fahre ich direkt mit dem Bus nach Hause.", "After work I take the bus straight home.", "Expresses movement toward home (contrast with static 'zu Hause')."),
        ("ab und zu", "adv", "adv", "", "/ap ʊnt tsuː/", "now and then, occasionally", "Ab und zu gehen wir nach dem Büro zusammen essen.", "Now and then we go out to eat together after the office.", "Common everyday frequency phrase."),
        ("auf jeden Fall", "adv", "adv", "", "/aʊ̯f ˈjeːdn̩ fal/", "definitely, in any case", "Ich komme morgen auf jeden Fall zu deiner Feier.", "I will definitely come to your celebration tomorrow.", "Strong, idiomatic way to say 'definitely' or 'by all means'."),
        ("Hunger haben", "verb", "verb", "", "/ˈhʊŋɐ ˈhaːbn̩/", "to be hungry", "Wenn wir nach dem Training Hunger haben, kochen wir Nudeln.", "When we are hungry after training, we cook pasta.", "German uses 'haben' (not 'sein') with 'Hunger' and 'Durst'."),
    ],
    "es": [
        ("buenos días", "intj", "intj", "", "/ˈbwenos ˈdias/", "good morning", "¡Buenos días! ¿Cómo amaneciste hoy?", "Good morning! How did you wake up today?", "Standard morning greeting used until lunchtime."),
        ("buenas tardes", "intj", "intj", "", "/ˈbwenas ˈtaɾðes/", "good afternoon", "Buenas tardes, ¿podría ver el menú del día?", "Good afternoon, could I see the daily menu?", "Used from early afternoon until sunset (feminine plural)."),
        ("buenas noches", "intj", "intj", "", "/ˈbwenas ˈnotʃes/", "good evening, good night", "Buenas noches a todos, que descansen bien.", "Good night everyone, sleep well.", "Used both as an evening greeting and as a bedtime farewell."),
        ("por favor", "intj", "intj", "", "/poɾ faˈβoɾ/", "please", "Un café con leche y un vaso de agua, por favor.", "A coffee with milk and a glass of water, please.", "Core polite expression used in every register."),
        ("de nada", "intj", "intj", "", "/de ˈnaða/", "you're welcome", "¡Muchas gracias por traer el libro! — De nada.", "Thank you very much for bringing the book! — You're welcome.", "Standard response to 'gracias'."),
        ("hasta luego", "intj", "intj", "", "/ˈasta ˈlweɣo/", "see you later", "Me tengo que ir a clase ahora, ¡hasta luego!", "I have to head to class now, see you later!", "Most common everyday Spanish farewell."),
        ("sin embargo", "adv", "adv", "", "/sin emˈbaɾɣo/", "however, nevertheless", "El camino era largo; sin embargo, llegamos a tiempo.", "The road was long; however, we arrived on time.", "Key discourse connector for introducing a contrast."),
        ("por supuesto", "adv", "adv", "", "/poɾ suˈpwesto/", "of course, certainly", "¿Puedo sentarme aquí? — ¡Sí, por supuesto!", "May I sit here? — Yes, of course!", "Warm, natural way to say 'of course'."),
    ],
}

# Fix two minor self-correction examples in FR replacement bank before writing
for i, tup in enumerate(REPLACEMENT_BANKS["fr"]):
    if tup[0] == "se promener":
        REPLACEMENT_BANKS["fr"][i] = (
            "se promener", "verb", "verb", "", "/sə pʁɔm.ne/", "to go for a walk, to stroll",
            "On aime se promener au bord du lac le dimanche matin.",
            "We love going for a walk by the lake on Sunday mornings.",
            "Reflexive -er verb (je me promène); takes 'être' in the passé composé.",
        )
    elif tup[0] == "s'asseoir":
        REPLACEMENT_BANKS["fr"][i] = (
            "s'asseoir", "verb", "verb", "", "/s‿a.swaʁ/", "to sit down",
            "On peut s'asseoir librement sur ce banc à l'ombre.",
            "One can sit down freely on this bench in the shade.",
            "Irregular reflexive verb (je m'assieds / je m'assois).",
        )


# Extra unique CEFR A1 fallback replacements (Batch 10D pad)
REPLACEMENT_BANKS["fr"].extend([
    ("salle à manger", "noun", "f", "la", "/sal a mɑ̃.ʒe/", "dining room", "Nous dînons tous ensemble dans la salle à manger.", "We all eat dinner together in the dining room.", "Feminine compound noun (la salle à manger) for the room where meals are eaten."),
    ("arrêt de bus", "noun", "m", "l'", "/a.ʁɛ də bys/", "bus stop", "Il y a un arrêt de bus juste devant la boulangerie.", "There is a bus stop right in front of the bakery.", "Masculine compound noun (un arrêt de bus, l'arrêt de bus)."),
    ("station de métro", "noun", "f", "la", "/sta.sjɔ̃ də me.tʁo/", "metro station, subway station", "La station de métro la plus proche est à trois minutes.", "The nearest metro station is three minutes away.", "Feminine noun phrase (la station de métro)."),
    ("feu rouge", "noun", "m", "le", "/fø ʁuʒ/", "red light, traffic light", "Les voitures s'arrêtent immédiatement devant le feu rouge.", "The cars stop immediately in front of the red light.", "Masculine noun phrase (un feu rouge, des feux rouges)."),
    ("carte postale", "noun", "f", "la", "/kaʁt pɔs.tal/", "postcard", "J'ai envoyé une carte postale de Nice à mes parents.", "I sent a postcard from Nice to my parents.", "Feminine noun phrase (une carte postale, des cartes postales)."),
    ("numéro de téléphone", "noun", "m", "le", "/ny.me.ʁo də te.le.fɔn/", "phone number", "Peux-tu me donner ton numéro de téléphone avant de partir ?", "Can you give me your phone number before leaving?", "Masculine noun phrase (le numéro de téléphone)."),
    ("code postal", "noun", "m", "le", "/kɔd pɔs.tal/", "postal code, zip code", "Veuillez écrire votre ville et votre code postal sur l'enveloppe.", "Please write your city and postal code on the envelope.", "Masculine noun phrase (le code postal; five digits in France)."),
    ("liste de courses", "noun", "f", "la", "/list də kuʁs/", "shopping list, grocery list", "J'ai écrit les fruits et le lait sur ma liste de courses.", "I wrote the fruit and milk on my shopping list.", "Feminine noun phrase (une liste de courses)."),
    ("coup de fil", "noun", "m", "le", "/ku də fil/", "phone call (informal)", "Je te passe un coup de fil dès que j'arrive à la gare.", "I'll give you a call as soon as I arrive at the station.", "Everyday masculine idiom: passer / donner un coup de fil (to call)."),
    ("mal de tête", "noun", "m", "le", "/mal də tɛt/", "headache", "J'ai un léger mal de tête après cette longue journée.", "I have a slight headache after this long day.", "Masculine noun phrase (un mal de tête); also 'avoir mal à la tête'."),
    ("mal de gorge", "noun", "m", "le", "/mal də ɡɔʁʒ/", "sore throat", "Une tisane au miel calme vite un mal de gorge.", "Herbal tea with honey quickly soothes a sore throat.", "Masculine noun phrase (un mal de gorge); also 'avoir mal à la gorge'."),
    ("prise de courant", "noun", "f", "la", "/pʁiz də ku.ʁɑ̃/", "electrical outlet, power socket", "Il y a une prise de courant libre près de la fenêtre.", "There is a free electrical outlet near the window.", "Feminine noun phrase (une prise de courant)."),
    ("salle d'attente", "noun", "f", "la", "/sal d‿a.tɑ̃t/", "waiting room", "Trois patients lisent tranquillement dans la salle d'attente.", "Three patients are reading quietly in the waiting room.", "Feminine noun phrase (la salle d'attente) at a clinic, office, or station."),
    ("table de nuit", "noun", "f", "la", "/tabl də nɥi/", "nightstand, bedside table", "Je pose toujours mes lunettes sur la table de nuit.", "I always place my glasses on the nightstand.", "Feminine noun phrase (la table de nuit, also 'table de chevet')."),
    ("pain au chocolat", "noun", "m", "le", "/pɛ̃ o ʃɔ.kɔ.la/", "chocolate croissant (pain au chocolat)", "Je prends un pain au chocolat tout chaud chaque samedi.", "I get a warm pain au chocolat every Saturday.", "Classic French bakery pastry (masculine: un pain au chocolat)."),
    ("eau gazeuse", "noun", "f", "l'", "/o ɡa.zøz/", "sparkling water", "Préférez-vous de l'eau plate ou de l'eau gazeuse ?", "Do you prefer still water or sparkling water?", "Feminine noun phrase (l'eau gazeuse); opposite of 'eau plate'."),
    ("faire du sport", "verb", "verb", "", "/fɛʁ dy spɔʁ/", "to play sports, to work out", "Il essaie de faire du sport trois fois par semaine.", "He tries to work out three times a week.", "Core A1 verbal phrase using 'faire du' + activity."),
    ("faire la vaisselle", "verb", "verb", "", "/fɛʁ la vɛ.sɛl/", "to do the dishes", "Après le dîner, c'est mon tour de faire la vaisselle.", "After dinner, it is my turn to do the dishes.", "Essential household phrase with 'faire' + feminine 'vaisselle'."),
    ("faire le ménage", "verb", "verb", "", "/fɛʁ lə me.naʒ/", "to do the housework, to clean", "Nous devons faire le ménage avant l'arrivée des invités.", "We have to clean the house before the guests arrive.", "Standard household expression with masculine 'le ménage'."),
    ("mettre la table", "verb", "verb", "", "/mɛtʁ la tabl/", "to set the table", "Les enfants aident à mettre la table avant le repas.", "The children help set the table before the meal.", "Everyday idiom using 'mettre' (opposite: débarrasser la table)."),
    ("poser une question", "verb", "verb", "", "/po.ze yn kɛs.tjɔ̃/", "to ask a question", "N'hésitez pas à poser une question si un mot n'est pas clair.", "Don't hesitate to ask a question if a word is not clear.", "In French you use 'poser' (not 'demander') with 'une question'."),
    ("prendre un verre", "verb", "verb", "", "/pʁɑ̃dʁ œ̃ vɛʁ/", "to go for a drink, to have a drink", "On peut prendre un verre au café après le travail ?", "Can we grab a drink at the café after work?", "Very common social invitation using 'prendre'."),
    ("avoir mal", "verb", "verb", "", "/a.vwaʁ mal/", "to hurt, to be in pain", "Tu risques d'avoir mal au dos avec cette chaise.", "You risk having a sore back with that chair.", "Uses 'avoir mal à + body part' (au dos, à la tête, aux pieds)."),
    ("être pressé", "verb", "verb", "", "/ɛtʁ pʁe.se/", "to be in a hurry", "Il ne faut pas être pressé quand on cuisine un bon plat.", "You must not be in a hurry when cooking a good dish.", "Everyday expression; agrees in gender and number (pressée, pressés)."),
    ("à plus tard", "intj", "intj", "", "/a ply taʁ/", "see you later", "Je retourne au bureau maintenant, à plus tard !", "I am heading back to the office now, see you later!", "Friendly everyday parting phrase, often shortened to 'à plus' in speech."),
    ("pas encore", "adv", "adv", "", "/pa.z‿ɑ̃.kɔʁ/", "not yet", "As-tu fini ce livre ? — Non, pas encore.", "Have you finished this book? — No, not yet.", "Standard negation for actions that haven't happened yet."),
    ("plus tard", "adv", "adv", "", "/ply taʁ/", "later, afterwards", "Nous parlerons de ce voyage un peu plus tard.", "We will talk about this trip a bit later.", "Common time expression; opposite of 'plus tôt' (earlier)."),
    ("tout à coup", "adv", "adv", "", "/tu.t‿a ku/", "suddenly, all of a sudden", "Tout à coup, une forte pluie a commencé à tomber.", "All of a sudden, heavy rain started to fall.", "High-frequency narrative adverb meaning 'suddenly'."),
    ("en bas", "adv", "adv", "", "/ɑ̃ bɑ/", "downstairs, at the bottom, below", "Les clés sont restées en bas près de la porte d'entrée.", "The keys were left downstairs near the front door.", "Spatial adverb; opposite of 'en haut' (upstairs / at the top)."),
    ("en haut", "adv", "adv", "", "/ɑ̃ o/", "upstairs, at the top, above", "Ma chambre est en haut, juste en face de l'escalier.", "My bedroom is upstairs, right across from the stairs.", "Spatial adverb; opposite of 'en bas' (downstairs / at the bottom)."),
])
REPLACEMENT_BANKS["de"].extend([
    ("gute Besserung", "intj", "intj", "", "/ˈɡuːtə ˈbɛsəʁʊŋ/", "get well soon", "Ich habe gehört, du bist erkältet — gute Besserung!", "I heard you have a cold — get well soon!", "Standard German wish for someone who is sick or injured."),
    ("herzlichen Glückwunsch", "intj", "intj", "", "/ˈhɛʁtslɪçn̩ ˈɡlʏkvʊnʃ/", "congratulations", "Herzlichen Glückwunsch zur bestandenen Prüfung!", "Congratulations on passing the exam!", "Warm standard congratulations (often paired with 'zum Geburtstag')."),
    ("guten Appetit", "intj", "intj", "", "/ˈɡuːtn̩ apeˈtiːt/", "enjoy your meal", "Das Essen steht auf dem Tisch, guten Appetit!", "The food is on the table, enjoy your meal!", "Polite wish spoken before eating (masculine accusative 'guten')."),
    ("keine Ahnung", "intj", "intj", "", "/ˈkaɪ̯nə ˈaːnʊŋ/", "no idea", "Wann öffnet das Museum? — Leider habe ich keine Ahnung.", "When does the museum open? — Unfortunately I have no idea.", "Very common conversational phrase (feminine 'die Ahnung')."),
    ("sehr gern", "adv", "adv", "", "/zeːɐ̯ ɡɛʁn/", "gladly, you're very welcome", "Danke für die Hilfe! — Sehr gern, jederzeit wieder.", "Thanks for the help! — You're very welcome, anytime.", "Warm response to 'danke' or enthusiastic acceptance."),
    ("bis morgen", "intj", "intj", "", "/bɪs ˈmɔʁɡn̩/", "see you tomorrow", "Ich mache jetzt Feierabend, bis morgen früh!", "I am wrapping up work now, see you tomorrow morning!", "Everyday farewell when meeting again the next day."),
    ("bis später", "intj", "intj", "", "/bɪs ˈʃpɛːtɐ/", "see you later", "Ich gehe kurz einkaufen, bis später!", "I am going shopping briefly, see you later!", "Informal farewell for meeting again later the same day."),
    ("viel Spaß", "intj", "intj", "", "/fiːl ʃpaːs/", "have fun, enjoy yourself", "Ich wünsche euch viel Spaß beim Konzert heute Abend!", "I wish you lots of fun at the concert tonight!", "Core everyday good wish before an activity or outing."),
    ("viel Glück", "intj", "intj", "", "/fiːl ɡlʏk/", "good luck", "Du schaffst das Gespräch bestimmt — viel Glück!", "You will definitely ace the interview — good luck!", "Standard wish for exams, interviews, or challenges."),
    ("im Moment", "adv", "adv", "", "/ɪm moˈmɛnt/", "at the moment, right now", "Im Moment arbeite ich an einem neuen Projekt.", "At the moment I am working on a new project.", "Common time expression (im = in dem + masculine Moment)."),
    ("am Wochenende", "adv", "adv", "", "/am ˈvɔxn̩ˌʔɛndə/", "on the weekend", "Am Wochenende fahren wir oft mit dem Fahrrad in den Park.", "On the weekend we often ride our bikes to the park.", "Essential time phrase (am = an dem + neuter Wochenende)."),
    ("Durst haben", "verb", "verb", "", "/dʊʁst ˈhaːbn̩/", "to be thirsty", "Bei diesem warmen Wetter muss man einfach Durst haben.", "In this warm weather one is bound to be thirsty.", "German pairs 'haben' (not 'sein') with 'Durst'."),
    ("Recht haben", "verb", "verb", "", "/ʁɛçt ˈhaːbn̩/", "to be right", "Ich glaube, du wirst mit deiner Vermutung Recht haben.", "I think you will be right with your guess.", "Everyday idiom using 'haben' (also spelled 'recht haben')."),
    ("Zeit haben", "verb", "verb", "", "/tsaɪ̯t ˈhaːbn̩/", "to have time, to be free", "Wenn wir am Freitag Zeit haben, gehen wir zusammen essen.", "If we have time on Friday, we'll go eat together.", "High-frequency expression with bare feminine noun 'Zeit'."),
    ("Lust haben", "verb", "verb", "", "/lʊst ˈhaːbn̩/", "to feel like, to be in the mood", "Sollten wir heute Abend Lust haben, schauen wir einen Film.", "If we feel like it tonight, we'll watch a movie.", "Followed by 'auf + accusative' or 'zu + infinitive'."),
])
REPLACEMENT_BANKS["es"].extend([
    ("muchas gracias", "intj", "intj", "", "/ˈmutʃas ˈɡɾaθjas/", "thank you very much", "Muchas gracias por enviarme los apuntes de la clase.", "Thank you very much for sending me the class notes.", "Standard warm thank-you (feminine plural 'gracias')."),
    ("lo siento", "intj", "intj", "", "/lo ˈsjento/", "I'm sorry", "Lo siento mucho, no pude llegar antes por el tráfico.", "I am very sorry, I couldn't get here earlier because of traffic.", "Core apology expression, literally 'I feel it'."),
    ("con permiso", "intj", "intj", "", "/kom peɾˈmiso/", "excuse me (passing by)", "Con permiso, necesito pasar hacia el asiento de la ventana.", "Excuse me, I need to get past to the window seat.", "Polite phrase when walking past someone or leaving a table."),
    ("hasta mañana", "intj", "intj", "", "/ˈasta maˈɲana/", "see you tomorrow", "Ya terminé mi turno por hoy, ¡hasta mañana!", "I already finished my shift for today, see you tomorrow!", "Standard farewell when meeting again the next day."),
    ("hasta pronto", "intj", "intj", "", "/ˈasta ˈpɾonto/", "see you soon", "Gracias por la visita, cuídate mucho y hasta pronto.", "Thanks for the visit, take good care and see you soon.", "Warm farewell when you expect to meet again soon."),
    ("buen provecho", "intj", "intj", "", "/bwen pɾoˈβetʃo/", "enjoy your meal", "La cena ya está lista, ¡buen provecho a todos!", "Dinner is ready now, enjoy your meal everyone!", "Polite dining wish said before or during a meal."),
    ("tener hambre", "verb", "verb", "", "/teˈneɾ ˈambɾe/", "to be hungry", "Después de nadar una hora, es normal tener hambre.", "After swimming for an hour, it is normal to be hungry.", "Spanish uses 'tener' (not 'estar') for hunger, thirst, cold, heat, and sleepiness."),
    ("tener sed", "verb", "verb", "", "/teˈneɾ seð/", "to be thirsty", "Lleva agua en la mochila por si llegas a tener sed.", "Bring water in your backpack in case you get thirsty.", "Idiom with 'tener' + bare noun 'sed'."),
    ("tener prisa", "verb", "verb", "", "/teˈneɾ ˈpɾisa/", "to be in a hurry", "No me gusta tener prisa cuando preparo el desayuno.", "I don't like being in a hurry when I make breakfast.", "Everyday idiom meaning 'to be in a rush'."),
    ("a veces", "adv", "adv", "", "/a ˈβeθes/", "sometimes", "A veces prefiero estudiar en la biblioteca en silencio.", "Sometimes I prefer to study in the library in silence.", "High-frequency adverbial phrase of frequency."),
    ("de repente", "adv", "adv", "", "/de reˈpente/", "suddenly, all of a sudden", "De repente empezó a llover fuerte sobre la plaza.", "Suddenly it started raining heavily over the square.", "Common narrative connector meaning 'suddenly'."),
    ("otra vez", "adv", "adv", "", "/ˈotɾa βeθ/", "again, once more", "Escucha el audio otra vez para captar cada palabra.", "Listen to the audio again to catch every word.", "Core everyday way to say 'again' (synonym of 'de nuevo')."),
])


def clean_a1_decks():
    for lang in ("fr", "de", "es"):
        # Load all 6 levels to guarantee 0 cross-level duplicates
        other_words = set()
        for lv in ("a2", "b1", "b2", "c1", "c2"):
            fp = DECKS / lang / f"{lv}.json"
            if fp.exists():
                for c in json.loads(fp.read_text(encoding="utf-8")):
                    other_words.add(norm_w(c.get("word")))

        a1_path = DECKS / lang / "a1.json"
        cards = json.loads(a1_path.read_text(encoding="utf-8"))
        assert len(cards) == 800, f"Expected 800 cards in {lang}/a1.json, got {len(cards)}"

        junk_set = set(JUNK_IDS[lang])
        fixes = INPLACE_FIXES[lang]

        # Track kept A1 words so replacements never duplicate an existing A1 word
        used_words = set(other_words)
        for c in cards:
            if c["id"] not in junk_set:
                used_words.add(norm_w(c.get("word")))

        # Build filtered replacement queue (strictly unique across a1-c2)
        repl_queue = []
        for row in REPLACEMENT_BANKS[lang]:
            w = row[0]
            if norm_w(w) in used_words:
                continue
            repl_queue.append(row)
            used_words.add(norm_w(w))

        if len(repl_queue) < len(junk_set):
            raise RuntimeError(
                f"Not enough unique replacements for {lang}/a1: need {len(junk_set)}, have {len(repl_queue)}"
            )

        fixed_cnt = 0
        replaced_cnt = 0
        stub_upgraded = 0
        r_idx = 0

        for idx, c in enumerate(cards):
            cid = c["id"]
            if cid in fixes:
                patch = fixes[cid]
                for k, v in patch.items():
                    c[k] = v
                fixed_cnt += 1
            elif cid in junk_set:
                word, pos, gender, article, ipa, meaning, ex, ex_en, expl = repl_queue[r_idx]
                r_idx += 1
                # Verify verbatim target presence in example for clean highlight & Cloze
                if word.lower() not in ex.lower():
                    raise RuntimeError(f"Replacement {word!r} missing verbatim from example: {ex!r}")
                cards[idx] = {
                    "id": cid,
                    "lang": lang,
                    "level": "A1",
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
                # Upgrade any lingering stub explanation on other A1 cards
                expl = str(c.get("explanation") or "").strip()
                if not expl or STUB_EXPL_RE.match(expl):
                    pos = str(c.get("pos") or "word").lower()
                    art = str(c.get("article") or "").strip()
                    g = str(c.get("gender") or "").lower()
                    if pos == "noun":
                        g_lbl = {"m": "Masculine", "f": "Feminine", "n": "Neuter"}.get(g, "Common")
                        art_lbl = (" (" + art + " " + str(c.get("word", "")) + ")") if art else ""
                        c["explanation"] = f"{g_lbl} A1 noun{art_lbl} — memorize with its article."
                    elif pos == "verb":
                        c["explanation"] = f"High-frequency A1 verb ({c['word']}) — practice present and past conjugations."
                    else:
                        c["explanation"] = f"Essential A1 {pos} ({c['word']}) used in everyday conversation."
                    stub_upgraded += 1

        a1_path.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(
            f"[OK] Cleaned decks/{lang}/a1.json: fixed_in_place={fixed_cnt}, "
            f"replaced_junk={replaced_cnt}, stub_expl_upgraded={stub_upgraded}"
        )


def patch_multiword_cloze_support():
    # 1. js/app-core.js: match multi-word card.word verbatim in findTargetHitInSentence()
    core = CORE_JS.read_text(encoding="utf-8")
    old_fn = """    findTargetHitInSentence(sentence, card) {
      const forms = this.getCardSurfaceForms(card);"""
    new_fn = """    findTargetHitInSentence(sentence, card) {
      const wlRaw = String((card && card.word) || '').trim();
      if (wlRaw && wlRaw.includes(' ')) {
        const esc = wlRaw.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&');
        const re = new RegExp(`(^|[^A-Za-z\\\\u00c0-\\\\u024f\\\\u0152\\\\u0153\\\\u00df])(${esc})(?=$|[^A-Za-z\\\\u00c0-\\\\u024f\\\\u0152\\\\u0153\\\\u00df])`, 'i');
        const m = re.exec(String(sentence || ''));
        if (m && m[2]) return m[2];
      }
      const forms = this.getCardSurfaceForms(card);"""
    if "wlRaw.includes(' ')" not in core:
        if old_fn not in core:
            raise RuntimeError("Could not locate findTargetHitInSentence in js/app-core.js")
        core = core.replace(old_fn, new_fn, 1)
        CORE_JS.write_text(core, encoding="utf-8", newline="\n")
        print("[OK] Patched findTargetHitInSentence() in js/app-core.js for multi-word expressions")

    # 2. js/cloze-traps.js: allow multi-word distractors when the target answer itself is multi-word
    traps = TRAPS_JS.read_text(encoding="utf-8")
    old_try = """      const tryCardPool = (arr, matchPos, matchGender) => {
        for (const cand of arr) {
          if (dists.length >= 3) break;
          const cw = String((cand && cand.word) || '').trim();
          if (!cw || cw.includes(' ') || seen.has(cw.toLowerCase())) continue;"""
    new_try = """      const ansHasSpace = ansRaw.includes(' ');
      const tryCardPool = (arr, matchPos, matchGender) => {
        for (const cand of arr) {
          if (dists.length >= 3) break;
          const cw = String((cand && cand.word) || '').trim();
          if (!cw || (!ansHasSpace && cw.includes(' ')) || seen.has(cw.toLowerCase())) continue;"""
    if "const ansHasSpace = ansRaw.includes(' ');" not in traps:
        if old_try not in traps:
            raise RuntimeError("Could not locate tryCardPool in js/cloze-traps.js")
        traps = traps.replace(old_try, new_try, 1)
        TRAPS_JS.write_text(traps, encoding="utf-8", newline="\n")
        print("[OK] Patched buildOptions() in js/cloze-traps.js for multi-word Cloze distractors")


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
    print(f"[OK] Bumped cache version to verbavia-{CACHE_TAG} (evicts stale cached A1 deck JSONs)")


def audit_all_decks():
    for lang in ("fr", "de", "es"):
        seen_lang_words = set()
        for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
            cards = json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8"))
            if lv == "a1":
                assert len(cards) == 800, f"{lang}/a1 length != 800"
                ids = [c["id"] for c in cards]
                expected_ids = [f"{lang}-a1-{i:04d}" for i in range(1, 801)]
                assert ids == expected_ids, f"ID SHIFT DETECTED in {lang}/a1!"
                for c in cards:
                    assert not is_boiler(c.get("example", "")), f"Boilerplate survived in {c['id']}: {c['example']}"
                    assert not META_RE.search(str(c.get("meaning", ""))), f"Meta definition survived in {c['id']}: {c['meaning']}"
                    assert not STUB_EXPL_RE.match(str(c.get("explanation", ""))), f"Stub explanation survived in {c['id']}: {c['explanation']}"
                    assert str(c.get("word", "")).lower() not in ("reste-avec", "je-sais-tout", "un-e-s", "ich-laut", "b-seite"), f"Junk survived: {c['id']}"
            for c in cards:
                nw = norm_w(c.get("word"))
                assert nw not in seen_lang_words, f"CROSS-LEVEL DUPLICATE in {lang}/{lv}: {c['word']} ({c['id']})"
                seen_lang_words.add(nw)
        print(f"[PASS] {lang.upper()} A1-C2 audit: 0 duplicates across {len(seen_lang_words):,} cards, 0 A1 boilerplate, 0 A1 meta-defs, 0 ID shifts")


E2E_10D_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 10D QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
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

const frA1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/a1.json', 'utf8'));
const deA1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/de/a1.json', 'utf8'));
const esA1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/es/a1.json', 'utf8'));

// Verify specific fixed & replaced cards
const c238 = frA1.find(c => c.id === 'fr-a1-0238');
assert(c238 && c238.word !== 'reste-avec', 'fr-a1-0238 still reste-avec!');
const cMerci = frA1.find(c => c.id === 'fr-a1-0191');
assert(cMerci && cMerci.word === 'merci' && cMerci.meaning.toLowerCase().includes('thank'), 'merci sense fix failed');
const cRue = frA1.find(c => c.id === 'fr-a1-0440');
assert(cRue && cRue.word === 'rue' && cRue.meaning.toLowerCase().includes('street'), 'rue sense fix failed');
const cJuli = deA1.find(c => c.id === 'de-a1-0494');
assert(cJuli && cJuli.word === 'Juli' && cJuli.meaning === 'July', 'Juli sense fix failed');
const cSitio = esA1.find(c => c.id === 'es-a1-0324');
assert(cSitio && cSitio.word === 'sitio' && cSitio.meaning.toLowerCase().includes('place'), 'sitio sense fix failed');

// Verify multi-word Cloze blanking & 4-option distractor generation on a replaced FR A1 phrase
const mwCard = frA1.find(c => c.word.includes(' '));
assert(mwCard, 'Expected multi-word A1 card in cleaned fr/a1');
const hit = VV.checkpointApp.findTargetHitInSentence(mwCard.example, mwCard);
assert(hit && hit.toLowerCase() === mwCard.word.toLowerCase(), `Multi-word hit failed for ${mwCard.word}: got ${hit}`);
const cloze = VV.checkpointApp.replaceWholeWordOnce(mwCard.example, hit);
assert(cloze && cloze.includes('_______'), `Multi-word cloze replace failed for ${mwCard.word}`);
const optRes = VV.clozeTraps.buildOptions('fr', mwCard, hit, '', { sourceCards: frA1, poolSample: frA1 });
assert(optRes.options.length === 4 && optRes.options.some(o => o.toLowerCase() === hit.toLowerCase()), `Multi-word options failed: ${JSON.stringify(optRes.options)}`);

console.log(`[PASS] Batch 10D E2E PASSED: fr-a1-0238 is now "${c238.word}" (${c238.meaning}), merci/rue/Juli/sitio repaired, multi-word Cloze verified!`);
process.exit(0);
'''


def verify_all():
    audit_all_decks()
    for rel in ("sw.js", "js/cloze-traps.js", "js/app-core.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_10D_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 10D E2E failed:\n{ut.stderr}")


def main():
    clean_a1_decks()
    patch_multiword_cloze_support()
    bump_caches()
    verify_all()
    print(f"\n=== BATCH 10D COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()
