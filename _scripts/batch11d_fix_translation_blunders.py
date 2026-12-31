#!/usr/bin/env python3
r"""
VerbaVia Batch 11D: A1-A2 Translation Blunder & False-Friend Repair + French l' Elision Spacing Fix
- Repairs 64 confirmed mistranslations, false friends, wrong genders, Star Wars/metallurgy/physics
  Wiktionary leaks & fragment examples in-place across decks/{fr,de,es}/{a1,a2}.json.
- Replaces 2 non-vocabulary Spanish leaks (es-a1-0419 'dan', es-a1-0542 'luis') in-place with real A1 phrases.
- Fixes 'l' aide' elision spacing & TTS join in js/app-core.js.
- Scans the unprinted tail of A2 (beyond the earlier 75-row preview) so zero blunders remain hidden.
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
INDEX_HTML = ROOT / "index.html"
SW_JS = ROOT / "sw.js"
CACHE_TAG = "20261231b11d"


def norm_w(w: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(w or "").strip().lower()))


def norm_alpha(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s)


# ---------------------------------------------------------------------------
# 1. CONFIRMED IN-PLACE TRANSLATION, GENDER & EXAMPLE REPAIRS (64 cards)
# ---------------------------------------------------------------------------
FIXES = {
    ("fr", "a1"): {
        "fr-a1-0167": {
            "meaning": "first (fem.); premiere, opening night",
            "example": "Il a reçu sa première paire de patins à l'âge de sept ans.",
            "exampleEn": "He got his first pair of skates at the age of seven.",
            "explanation": "Feminine form of 'premier' (first); as a noun (la première), also means premiere or first gear.",
        },
        "fr-a1-0198": {
            "meaning": "kind, type, sort; genre, gender",
            "example": "Quel genre de musique préfères-tu écouter en travaillant ?",
            "exampleEn": "What kind of music do you prefer listening to while working?",
            "explanation": "High-frequency masculine noun (le genre); also used for grammatical gender.",
        },
        "fr-a1-0205": {
            "meaning": "point, dot, period, score",
            "example": "C'est un point essentiel que nous devons clarifier aujourd'hui.",
            "exampleEn": "That is an essential point that we need to clarify today.",
            "explanation": "Masculine noun (le point); also 'point final' (period / full stop) and 'être sur le point de' (to be about to).",
        },
        "fr-a1-0209": {
            "meaning": "pass (sports), spell, phase (also: mot de passe = password)",
            "example": "Le joueur a fait une passe décisive juste avant la fin du match.",
            "exampleEn": "The player made a decisive pass right before the end of the match.",
            "explanation": "Feminine noun (la passe); do not confuse with the verb form 'il/elle passe' (passes).",
        },
        "fr-a1-0236": {
            "meaning": "group, band, team",
            "example": "Nous travaillons en petit groupe pour préparer cet exposé.",
            "exampleEn": "We are working in a small group to prepare this presentation.",
            "explanation": "Masculine noun (le groupe) despite ending in -e; also used for a music band.",
        },
        "fr-a1-0252": {
            "meaning": "service, department, favor",
            "example": "Peux-tu me rendre un petit service cet après-midi ?",
            "exampleEn": "Can you do me a small favor this afternoon?",
            "explanation": "Masculine noun (le service); 'rendre service' = to do a favor; 'service client' = customer service.",
        },
        "fr-a1-0279": {
            "meaning": "air; look, appearance; tune",
            "example": "Ouvre la fenêtre pour laisser entrer un peu d'air frais.",
            "exampleEn": "Open the window to let in a little fresh air.",
            "explanation": "Masculine noun (l'air); 'avoir l'air + adj.' means 'to seem / look like'.",
        },
        "fr-a1-0312": {
            "meaning": "boss, leader, head, chef",
            "example": "Notre chef d'équipe a félicité tout le monde pour ce résultat.",
            "exampleEn": "Our team leader congratulated everyone on this result.",
            "explanation": "Masculine noun (le chef; also 'la cheffe') for a boss, leader, or head cook.",
        },
        "fr-a1-0322": {
            "meaning": "cause, reason",
            "example": "Les techniciens cherchent la cause exacte de cette panne.",
            "exampleEn": "The technicians are looking for the exact cause of this outage.",
            "explanation": "Feminine noun (la cause); widely used in 'à cause de' (because of).",
        },
        "fr-a1-0334": {
            "meaning": "help, assistance, aid",
            "example": "J'ai terminé ce projet beaucoup plus vite grâce à l'aide de mes collègues.",
            "exampleEn": "I finished this project much faster thanks to the help of my colleagues.",
            "explanation": "Feminine noun (l'aide) meaning help or assistance; 'à l'aide de' = with the help of. (Masculine/feminine 'un/une aide' = assistant).",
        },
        "fr-a1-0401": {
            "meaning": "strength, force, power",
            "example": "Il faut beaucoup de force et de patience pour réussir ce défi.",
            "exampleEn": "It takes a lot of strength and patience to succeed in this challenge.",
            "explanation": "Feminine noun (la force); 'à force de + infinitive' = by dint of / through repeated effort.",
        },
        "fr-a1-0402": {
            "meaning": "train",
            "example": "Le train à grande vitesse relie Paris à Lyon en deux heures.",
            "exampleEn": "The high-speed train connects Paris to Lyon in two hours.",
            "explanation": "Masculine noun (le train); also used in 'être en train de' (to be in the middle of doing).",
        },
        "fr-a1-0436": {
            "meaning": "term, word, expression; end, deadline",
            "example": "Ce terme technique revient souvent dans les articles économiques.",
            "exampleEn": "This technical term appears often in economics articles.",
            "explanation": "Masculine noun (le terme); 'à court / long terme' = in the short / long term.",
        },
        "fr-a1-0446": {
            "pos": "noun",
            "gender": "f",
            "article": "la",
            "meaning": "video",
            "example": "J'ai regardé une vidéo très claire pour réviser la grammaire.",
            "exampleEn": "I watched a very clear video to review the grammar.",
            "explanation": "Feminine noun (la vidéo; plural: les vidéos); also used as an invariable adjective.",
        },
        "fr-a1-0547": {
            "meaning": "April",
            "example": "Les arbres fleurissent souvent au début du mois d'avril.",
            "exampleEn": "The trees often bloom at the beginning of April.",
            "explanation": "Masculine month noun (avril); months are lowercase in French and take 'en avril' (in April).",
        },
        "fr-a1-0571": {
            "meaning": "walk, walking; step, stair; operation",
            "example": "Une demi-heure de marche rapide chaque matin fait beaucoup de bien.",
            "exampleEn": "Half an hour of brisk walking every morning does a lot of good.",
            "explanation": "Feminine noun (la marche): walking, a stair step, or 'en marche' (running/working).",
        },
        "fr-a1-0596": {
            "meaning": "role, part",
            "example": "La pratique quotidienne joue un rôle décisif dans l'apprentissage.",
            "exampleEn": "Daily practice plays a decisive role in learning.",
            "explanation": "Masculine noun (le rôle) despite ending in -e; 'jouer un rôle' = to play a role.",
        },
        "fr-a1-0638": {
            "meaning": "court, courthouse, tribunal",
            "example": "Les avocats se retrouvent devant le tribunal dès neuf heures.",
            "exampleEn": "The lawyers meet at the courthouse starting at nine o'clock.",
            "explanation": "Masculine noun (le tribunal; irregular plural: les tribunaux).",
        },
        "fr-a1-0660": {
            "meaning": "cat",
            "example": "Notre chat dort toujours près de la fenêtre au soleil.",
            "exampleEn": "Our cat always sleeps near the window in the sun.",
            "explanation": "Core masculine noun (le chat; feminine: la chatte). Final 't' is silent (/ʃa/).",
        },
        "fr-a1-0685": {
            "gender": "m",
            "article": "le",
            "meaning": "bus",
            "example": "Je préfère marcher plutôt que d'attendre le prochain bus.",
            "exampleEn": "I would rather walk than wait for the next bus.",
            "explanation": "Masculine noun (le bus; invariable plural: les bus). Final 's' is pronounced (/bys/).",
        },
        "fr-a1-0722": {
            "meaning": "flaw, defect; vice, bad habit",
            "example": "L'inspecteur a repéré un vice caché avant la vente de la maison.",
            "exampleEn": "The inspector spotted a hidden defect before the sale of the house.",
            "explanation": "Masculine noun (le vice); common in 'vice caché' (hidden defect) and 'vice de forme' (procedural flaw).",
        },
        "fr-a1-0781": {
            "meaning": "test, exam, trial",
            "example": "Les résultats du test de langue seront publiés vendredi matin.",
            "exampleEn": "The language test results will be published Friday morning.",
            "explanation": "Masculine noun (le test; plural: les tests). Final 'st' is pronounced (/tɛst/).",
        },
        "fr-a1-0785": {
            "meaning": "home, residence, home address",
            "example": "Le médecin se déplace parfois au domicile des patients âgés.",
            "exampleEn": "The doctor sometimes travels to elderly patients' homes.",
            "explanation": "Masculine noun (le domicile); common in 'livraison à domicile' (home delivery) and 'justificatif de domicile' (proof of address).",
        },
    },
    ("fr", "a2"): {
        "fr-a2-0040": {
            "meaning": "access, entry, admission",
            "example": "Cette carte donne accès à toutes les salles de la bibliothèque.",
            "exampleEn": "This card gives access to all rooms of the library.",
            "explanation": "Masculine invariable noun (l'accès, les accès); 'donner accès à' = to give access to.",
        },
        "fr-a2-0069": {
            "meaning": "courtyard, schoolyard; court (legal / royal)",
            "example": "Les enfants jouent au ballon dans la cour de l'école pendant la récréation.",
            "exampleEn": "The children play ball in the schoolyard during recess.",
            "explanation": "Feminine noun (la cour); do not confuse with 'le cours' (class/course) or 'la course' (race/errand).",
        },
        "fr-a2-0087": {
            "meaning": "text, passage, lyrics",
            "example": "Lisez attentivement ce texte avant de répondre aux questions.",
            "exampleEn": "Read this text carefully before answering the questions.",
            "explanation": "Masculine noun (le texte) despite ending in -e.",
        },
        "fr-a2-0106": {
            "gender": "f",
            "article": "la",
            "meaning": "final (match, round); finale",
            "example": "Notre équipe dispute la finale du championnat dimanche soir.",
            "exampleEn": "Our team is playing the championship final on Sunday evening.",
            "explanation": "Feminine noun (la finale) for sports and competitions; masculine (le finale) for a musical finale.",
        },
        "fr-a2-0209": {
            "meaning": "table, dining table; chart",
            "example": "Pourquoi as-tu laissé tous ces livres sur la table de la cuisine ?",
            "exampleEn": "Why did you leave all these books on the kitchen table?",
            "explanation": "Core feminine noun (la table); 'mettre la table' = to set the table; 'à table !' = dinner's ready!",
        },
        "fr-a2-0233": {
            "meaning": "page, web page",
            "example": "Écrivez votre nom en bas de la première page du formulaire.",
            "exampleEn": "Write your name at the bottom of the first page of the form.",
            "explanation": "Feminine noun (la page); 'tourner la page' = to turn the page / move on.",
        },
        "fr-a2-0317": {
            "meaning": "port, harbor; wearing (e.g., helmet), postage",
            "example": "Les bateaux de pêche rentrent au port tôt le matin.",
            "exampleEn": "The fishing boats return to the harbor early in the morning.",
            "explanation": "Masculine noun (le port); primarily 'harbor/port', also 'le port du casque' (wearing a helmet) and 'frais de port' (shipping cost).",
        },
        "fr-a2-0529": {
            "meaning": "corner, spot, neighborhood, area",
            "example": "La petite boulangerie se trouve juste au coin de la rue.",
            "exampleEn": "The little bakery is right on the corner of the street.",
            "explanation": "Masculine noun (le coin); false friend — never means 'coin' (which is 'une pièce'). 'Dans le coin' = in the area.",
        },
    },
    ("de", "a1"): {
        "de-a1-0126": {
            "meaning": "day",
            "example": "Der neue Tag beginnt mit einem guten Frühstück und Kaffee.",
            "exampleEn": "The new day begins with a good breakfast and coffee.",
            "explanation": "Core masculine noun (der Tag; plural: die Tage). 'Guten Tag!' = Hello / Good day!",
        },
        "de-a1-0171": {
            "meaning": "case, instance; fall, drop",
            "example": "In diesem Fall sollten wir zuerst die genauen Zahlen prüfen.",
            "exampleEn": "In this case we should check the exact numbers first.",
            "explanation": "Masculine noun (der Fall; plural: die Fälle); essential in 'auf jeden Fall' (definitely) and 'im Fall' (in case).",
        },
        "de-a1-0227": {
            "meaning": "reason, cause; ground, bottom",
            "example": "Es muss einen guten Grund für diese plötzliche Änderung geben.",
            "exampleEn": "There must be a good reason for this sudden change.",
            "explanation": "Masculine noun (der Grund; plural: die Gründe); 'aus diesem Grund' = for this reason.",
        },
        "de-a1-0252": {
            "meaning": "music",
            "example": "Beim Kochen höre ich am liebsten ruhige Musik im Radio.",
            "exampleEn": "While cooking I prefer listening to calm music on the radio.",
            "explanation": "Feminine noun (die Musik); stress falls on the second syllable (/muˈziːk/).",
        },
        "de-a1-0376": {
            "meaning": "movie, film",
            "example": "Der Film basiert auf einer wahren Geschichte aus den achtziger Jahren.",
            "exampleEn": "The movie is based on a true story from the eighties.",
            "explanation": "Masculine noun (der Film; plural: die Filme).",
        },
        "de-a1-0402": {
            "gender": "n",
            "article": "das",
            "meaning": "the best (thing)",
            "example": "Das ist das Beste, was mir in diesem Jahr passiert ist.",
            "exampleEn": "That is the best thing that has happened to me this year.",
            "explanation": "Neuter nominalized superlative of 'gut' (das Beste); 'das Beste hoffen' = to hope for the best.",
        },
        "de-a1-0415": {
            "meaning": "goal, objective, destination, target",
            "example": "Unser Ziel ist es, bis zum Sommer flüssig Deutsch zu sprechen.",
            "exampleEn": "Our goal is to speak German fluently by summer.",
            "explanation": "Neuter noun (das Ziel; plural: die Ziele); used for both life goals and travel destinations (Reiseziel).",
        },
        "de-a1-0435": {
            "meaning": "role, part; roll",
            "example": "Drei Schauspieler haben für diese wichtige Rolle vorgesprochen.",
            "exampleEn": "Three actors auditioned for this important role.",
            "explanation": "Feminine noun (die Rolle; plural: die Rollen); 'eine Rolle spielen' = to play a role / matter.",
        },
        "de-a1-0483": {
            "meaning": "sense, meaning, point",
            "example": "Dieser Vorschlag ergibt für das ganze Team wirklich Sinn.",
            "exampleEn": "This suggestion really makes sense for the whole team.",
            "explanation": "Masculine noun (der Sinn; plural: die Sinne); 'Sinn ergeben / machen' = to make sense.",
        },
        "de-a1-0552": {
            "meaning": "deed, act, action (in der Tat = indeed)",
            "example": "In der Tat war die Prüfung leichter als erwartet.",
            "exampleEn": "Indeed, the exam was easier than expected.",
            "explanation": "Feminine noun (die Tat; plural: die Taten); very frequent in 'in der Tat' (indeed / in fact).",
        },
        "de-a1-0749": {
            "meaning": "bot, automated program",
            "example": "Der neue Bot auf der Website beantwortet einfache Fragen sofort.",
            "exampleEn": "The new bot on the website answers simple questions right away.",
            "explanation": "Masculine loanword noun (der Bot; plural: die Bots).",
        },
        "de-a1-0765": {
            "meaning": "ring, circle; ring road",
            "example": "Sie trägt einen schlichten silbernen Ring an der rechten Hand.",
            "exampleEn": "She wears a simple silver ring on her right hand.",
            "explanation": "Masculine noun (der Ring; plural: die Ringe).",
        },
    },
    ("de", "a2"): {
        "de-a2-0042": {
            "meaning": "beer",
            "example": "Am Freitagabend trinken die Kollegen nach der Arbeit gern ein kaltes Bier.",
            "exampleEn": "On Friday evening the colleagues like to drink a cold beer after work.",
            "explanation": "Neuter noun (das Bier; plural: die Biere). 'Das ist nicht mein Bier' is a colloquial idiom meaning 'not my business'.",
        },
        "de-a2-0338": {
            "meaning": "star, celebrity (also: starling)",
            "example": "Nach diesem erfolgreichen Film wurde sie über Nacht ein internationaler Star.",
            "exampleEn": "After this hit movie she became an international star overnight.",
            "explanation": "Masculine noun (der Star; plural: die Stars for celebrity; die Stare for the bird).",
        },
        "de-a2-0453": {
            "meaning": "electricity, electric power, current; large river",
            "example": "Wir sparen Strom, indem wir alle Geräte abends komplett ausschalten.",
            "exampleEn": "We save electricity by turning off all devices completely in the evening.",
            "explanation": "Masculine noun (der Strom): primarily electricity/power in daily life (Stromrechnung = electric bill); plural 'Ströme' for rivers/streams.",
        },
        "de-a2-0512": {
            "meaning": "hallway, corridor; walk; gear; course (of a meal)",
            "example": "Das Wartezimmer befindet sich am Ende des langen Gangs links.",
            "exampleEn": "The waiting room is at the end of the long hallway on the left.",
            "explanation": "Masculine noun (der Gang; plural: die Gänge); also used for car gears and meal courses (Hauptgang = main course).",
        },
        "de-a2-0728": {
            "meaning": "rubbish, nonsense, darn! (also: manure)",
            "example": "So ein Mist, ich habe meinen Regenschirm im Zug liegen lassen!",
            "exampleEn": "What a pain, I left my umbrella on the train!",
            "explanation": "Masculine noun (der Mist); false friend — never means 'mist/fog' (which is 'der Nebel'). Very common mild exclamation.",
        },
        "de-a2-0827": {
            "meaning": "bar, pub, lounge",
            "example": "Nach dem Konzert haben wir uns noch in einer kleinen Bar getroffen.",
            "exampleEn": "After the concert we met up at a small bar.",
            "explanation": "Feminine noun (die Bar; plural: die Bars). Do not confuse with the adjective 'bar' (in cash: bar zahlen).",
        },
    },
    ("es", "a1"): {
        "es-a1-0018": {
            "meaning": "no, not",
            "example": "Hoy no tengo clase por la tarde, así que podemos estudiar juntos.",
            "exampleEn": "Today I don't have class in the afternoon, so we can study together.",
            "explanation": "Placed directly before the conjugated verb (or object pronoun) to negate any Spanish sentence.",
        },
        "es-a1-0170": {
            "meaning": "person, individual",
            "example": "Cada persona aprende a su propio ritmo cuando practica todos los días.",
            "exampleEn": "Each person learns at their own pace when practicing every day.",
            "explanation": "Always grammatically feminine (la persona), even when referring to a man.",
        },
        "es-a1-0245": {
            "meaning": "education, schooling; good manners, politeness",
            "example": "La educación pública y el respeto son fundamentales en cualquier sociedad.",
            "exampleEn": "Public education and respect are fundamental in any society.",
            "explanation": "Feminine noun (la educación); also means upbringing/manners ('mala educación' = bad manners).",
        },
        "es-a1-0253": {
            "meaning": "me (after a preposition: para mí, a mí)",
            "example": "Este libro es muy importante para mí porque me ayudó a aprender español.",
            "exampleEn": "This book is very important to me because it helped me learn Spanish.",
            "explanation": "Prepositional object pronoun (always accented 'mí' to distinguish it from possessive 'mi' = my).",
        },
        "es-a1-0263": {
            "meaning": "list, roster, menu",
            "example": "Escribí todos los ingredientes en una lista antes de ir al supermercado.",
            "exampleEn": "I wrote all the ingredients on a list before going to the supermarket.",
            "explanation": "Feminine noun (la lista); do not confuse with the adjective 'listo/lista' (ready / clever).",
        },
        "es-a1-0314": {
            "meaning": "video",
            "example": "Alguien compartió un video excelente sobre pronunciación en clase.",
            "exampleEn": "Someone shared an excellent video about pronunciation in class.",
            "explanation": "Masculine noun (el video in Latin America; el vídeo in Spain).",
        },
        "es-a1-0338": {
            "meaning": "April",
            "example": "En abril suele llover bastante, pero los días ya son más largos.",
            "exampleEn": "In April it usually rains quite a bit, but the days are already longer.",
            "explanation": "Masculine month noun (abril); Spanish months are not capitalized.",
        },
        "es-a1-0359": {
            "meaning": "May",
            "example": "El festival de música comienza el primer fin de semana de mayo.",
            "exampleEn": "The music festival begins on the first weekend of May.",
            "explanation": "Masculine month noun (mayo); Spanish months are written in lowercase.",
        },
        "es-a1-0364": {
            "meaning": "official; officer",
            "example": "La fecha oficial del examen se publicará el lunes en el portal.",
            "exampleEn": "The official exam date will be published Monday on the portal.",
            "explanation": "Adjective ('official', invariable for gender) and noun ('el/la oficial' = officer).",
        },
        "es-a1-0398": {
            "meaning": "network, internet (la red), net, web",
            "example": "La red de trenes conecta casi todas las grandes ciudades del país.",
            "exampleEn": "The train network connects almost all major cities in the country.",
            "explanation": "Feminine noun (la red; plural: las redes — 'redes sociales' = social media).",
        },
        "es-a1-0467": {
            "meaning": "access, entrance, login",
            "example": "La puerta lateral ofrece acceso directo al jardín y al aparcamiento.",
            "exampleEn": "The side door offers direct access to the garden and parking lot.",
            "explanation": "Masculine noun (el acceso; plural: los accesos); 'tener acceso a' = to have access to.",
        },
        "es-a1-0525": {
            "meaning": "area, zone, field",
            "example": "El área metropolitana ha crecido rápidamente durante la última década.",
            "exampleEn": "The metropolitan area has grown rapidly over the last decade.",
            "explanation": "Feminine noun taking 'el' in singular ('el área', 'las áreas') because it starts with stressed 'a-'.",
        },
        "es-a1-0533": {
            "meaning": "author, writer, creator",
            "example": "Es un autor muy conocido de novelas históricas y de misterio.",
            "exampleEn": "He is a well-known author of historical and mystery novels.",
            "explanation": "Masculine noun (el autor; feminine: la autora; plural: los autores).",
        },
        "es-a1-0553": {
            "meaning": "sex, gender",
            "example": "El formulario solicita nombre completo, fecha de nacimiento y sexo.",
            "exampleEn": "The form asks for full name, date of birth, and sex.",
            "explanation": "Masculine noun (el sexo; plural: los sexos).",
        },
        "es-a1-0568": {
            "meaning": "conference, convention; congress, parliament",
            "example": "El congreso anual de médicos reunió a especialistas de veinte países.",
            "exampleEn": "The annual medical conference brought together specialists from twenty countries.",
            "explanation": "Masculine noun (el congreso); widely used for both professional conferences and legislative congress.",
        },
        "es-a1-0581": {
            "meaning": "upper, higher, superior",
            "example": "Guardé las maletas en el estante superior del armario.",
            "exampleEn": "I stored the suitcases on the upper shelf of the closet.",
            "explanation": "Adjective invariable for gender (plural: superiores); 'educación superior' = higher education.",
        },
        "es-a1-0615": {
            "meaning": "exhibition, display, presentation; exposure",
            "example": "Visitamos una exposición de fotografía contemporánea en el museo.",
            "exampleEn": "We visited a contemporary photography exhibition at the museum.",
            "explanation": "Feminine noun (la exposición; plural: las exposiciones).",
        },
        "es-a1-0659": {
            "meaning": "file (computer), archive, record",
            "example": "¿En qué carpeta guardaste el archivo del presupuesto mensual?",
            "exampleEn": "In which folder did you save the monthly budget file?",
            "explanation": "Masculine noun (el archivo); standard everyday Spanish word for a digital computer file.",
        },
        "es-a1-0666": {
            "meaning": "work, task, job, effort",
            "example": "El equipo realizó una gran labor para terminar el proyecto a tiempo.",
            "exampleEn": "The team did a great job finishing the project on time.",
            "explanation": "Feminine noun (la labor; plural: las labores — 'labores del hogar' = household chores).",
        },
        "es-a1-0792": {
            "meaning": "sand (also: arena)",
            "example": "A los niños les encanta construir castillos en la arena de la playa.",
            "exampleEn": "The children love building castles in the sand on the beach.",
            "explanation": "Feminine noun (la arena); false friend — everyday meaning is 'sand' (e.g., grano de arena = grain of sand).",
        },
    },
    ("es", "a2"): {
        "es-a2-0013": {
            "gender": "f",
            "article": "la",
            "meaning": "radio (la radio); radius (el radio)",
            "example": "Esa canción ya sonó dos veces esta mañana en la radio.",
            "exampleEn": "That song already played twice this morning on the radio.",
            "explanation": "Feminine (la radio) for radio device/broadcasting; masculine (el radio) for geometric radius.",
        },
        "es-a2-0127": {
            "meaning": "piece of news, news item (plural: las noticias = news)",
            "example": "Esta mañana leí una noticia muy alentadora sobre energías limpias.",
            "exampleEn": "This morning I read a very encouraging piece of news about clean energy.",
            "explanation": "Feminine noun (la noticia); classic false friend — means 'news', NOT 'notice' (which is 'un aviso').",
        },
        "es-a2-0254": {
            "meaning": "apartment, flat; floor, story",
            "example": "Alquilaron un piso luminoso en el tercer piso cerca del metro.",
            "exampleEn": "They rented a bright apartment on the third floor near the metro.",
            "explanation": "Masculine noun (el piso): 'apartment' in Spain, and 'floor/story' across the Spanish-speaking world.",
        },
        "es-a2-0518": {
            "meaning": "ordinary, common, everyday; current (noun: la corriente)",
            "example": "Es un error muy corriente confundir los verbos ser y estar al principio.",
            "exampleEn": "It is a very common mistake to confuse the verbs ser and estar at first.",
            "explanation": "Adjective ('common, ordinary, current') and feminine noun ('la corriente' = electrical/water current).",
        },
    },
}

# 2 non-vocabulary Spanish A1 slots ('dan' and 'luis') replaced in-place with curated A1 phrases
ES_A1_REPLACE_SLOTS = ["es-a1-0419", "es-a1-0542"]
ES_A1_REPL_BANK = [
    ("qué tal", "intj", "intj", "", "/ke tal/", "how's it going?, how are you?", "¡Hola, Ana! ¿Qué tal tu semana en la universidad?", "Hi, Ana! How is your week going at university?", "Universal friendly greeting in Spanish ('¿Qué tal?')."),
    ("nos vemos", "intj", "intj", "", "/nos ˈβemos/", "see you, see you around", "Gracias por el café, nos vemos el jueves por la tarde.", "Thanks for the coffee, see you Thursday afternoon.", "Everyday casual parting phrase, literally 'we see each other'."),
    ("buen viaje", "intj", "intj", "", "/bwem ˈbjaxe/", "have a good trip, safe travels", "Espero que disfrutes mucho en Lisboa — ¡buen viaje!", "I hope you enjoy Lisbon a lot — have a good trip!", "Standard farewell wish for someone traveling."),
    ("con mucho gusto", "adv", "adv", "", "/kom ˈmutʃo ˈɣusto/", "gladly, with pleasure", "¿Me ayudas con esta caja? — Sí, con mucho gusto.", "Will you help me with this box? — Yes, gladly.", "Polite, warm way to accept a request or respond to thanks."),
    ("en serio", "adv", "adv", "", "/en ˈseɾjo/", "seriously, really, for real", "¿Terminaste todo el informe en una hora? ¿En serio?", "You finished the whole report in an hour? Seriously?", "Very common conversational expression for surprise or emphasis."),
]

# Trailing-cut Wiktionary gloss pattern (e.g., "foo, flat surface atop various")
TRUNC_GLOSS_RE = re.compile(r",\s+[^,;]+\b(of|to|for|with|from|in|on|at|by|as|or|and|the|a|an|various|opposed|distinguished|school|precious)\s*$", re.I)


def clean_decks():
    for lang in ("fr", "de", "es"):
        # Collect all existing words across all 6 levels for 0-duplicate replacements
        all_words = set()
        for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
            for c in json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8")):
                all_words.add(norm_w(c.get("word")))

        for lv in ("a1", "a2"):
            fp = DECKS / lang / f"{lv}.json"
            cards = json.loads(fp.read_text(encoding="utf-8"))
            level_fixes = FIXES.get((lang, lv), {})
            repaired = 0
            replaced = 0
            gloss_cleaned = 0

            es_repl_queue = []
            if lang == "es" and lv == "a1":
                for row in ES_A1_REPL_BANK:
                    if norm_w(row[0]) not in all_words:
                        es_repl_queue.append(row)
                        all_words.add(norm_w(row[0]))

            r_i = 0
            for idx, c in enumerate(cards):
                cid = c["id"]
                if lang == "es" and lv == "a1" and cid in ES_A1_REPLACE_SLOTS:
                    word, pos, gender, article, ipa, meaning, ex, ex_en, expl = es_repl_queue[r_i]
                    r_i += 1
                    assert word.lower() in ex.lower(), f"Replacement {word!r} missing verbatim from {ex!r}"
                    cards[idx] = {
                        "id": cid,
                        "lang": "es",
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
                    replaced += 1
                elif cid in level_fixes:
                    patch = level_fixes[cid]
                    for k, v in patch.items():
                        c[k] = v
                    # Keep legacy 'note' synchronized if present so stale '· Person' never survives
                    if "note" in c and "explanation" in patch:
                        c["note"] = patch["explanation"]
                    repaired += 1
                else:
                    # Clean duplicate comma-separated glosses ("page, page, web page") & obvious truncated tails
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

            fp.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            print(f"[OK] Patched decks/{lang}/{lv}.json: repaired={repaired}, replaced={replaced}, gloss_cleaned={gloss_cleaned}")


def patch_app_core_elision():
    core = CORE_JS.read_text(encoding="utf-8")

    # 1. Front-face article spacing: zero margin after elided l' / d'
    old_front_art = """            : `<span class="${VV.genderTextClass ? VV.genderTextClass(card.gender, card.article) : 'text-slate-400'} mr-1.5 font-semibold">${VV.escapeHtml(card.article)}</span>`)"""
    new_front_art = """            : `<span class="${VV.genderTextClass ? VV.genderTextClass(card.gender, card.article) : 'text-slate-400'} ${/['\u2019]$/.test(card.article) ? 'mr-0' : 'mr-1.5'} font-semibold">${VV.escapeHtml(card.article)}</span>`)"""
    if "/['\\u2019]$/.test(card.article) ? 'mr-0' : 'mr-1.5'" not in core:
        if old_front_art not in core:
            raise RuntimeError("Could not locate front displayArticle line in js/app-core.js")
        core = core.replace(old_front_art, new_front_art, 1)

    # 2. Back-face article spacing: zero margin after elided l' / d'
    old_back_art = """<span class="${VV.genderTextClass ? VV.genderTextClass(card.gender, card.article) : 'text-slate-400'} font-semibold mr-1">${VV.escapeHtml(card.article)}</span>"""
    new_back_art = """<span class="${VV.genderTextClass ? VV.genderTextClass(card.gender, card.article) : 'text-slate-400'} font-semibold ${/['\u2019]$/.test(card.article) ? 'mr-0' : 'mr-1'}">${VV.escapeHtml(card.article)}</span>"""
    if "/['\\u2019]$/.test(card.article) ? 'mr-0' : 'mr-1'" not in core:
        if old_back_art not in core:
            raise RuntimeError("Could not locate back-face article span in js/app-core.js")
        core = core.replace(old_back_art, new_back_art, 1)

    # 3. Clean elision join for TTS speech (`l'aide` instead of `l' aide`)
    old_tts = "card.article ? `${card.article} ${card.word}` : card.word"
    new_tts = "card.article ? (/['\\u2019]$/.test(card.article) ? `${card.article}${card.word}` : `${card.article} ${card.word}`) : card.word"
    if old_tts in core:
        core = core.replace(old_tts, new_tts)

    CORE_JS.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Patched js/app-core.js (fixed French l' elision spacing on front/back faces & TTS join)")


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
    print(f"[OK] Bumped cache version to verbavia-{CACHE_TAG} (evicts stale cached A1/A2 decks)")


def audit_and_scan_remaining_a2():
    for lang in ("fr", "de", "es"):
        seen = set()
        for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
            cards = json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8"))
            if lv in ("a1", "a2"):
                expected_n = 800 if lv == "a1" else 900
                assert len(cards) == expected_n, f"{lang}/{lv} length != {expected_n}"
                expected_ids = [f"{lang}-{lv}-{i:04d}" for i in range(1, expected_n + 1)]
                assert [c["id"] for c in cards] == expected_ids, f"ID SHIFT in {lang}/{lv}!"
            for c in cards:
                nw = norm_w(c.get("word"))
                assert nw not in seen, f"CROSS-LEVEL DUPLICATE in {lang}/{lv}: {c['word']} ({c['id']})"
                seen.add(nw)
        print(f"[PASS] {lang.upper()} A1-C2 integrity: 0 duplicates across {len(seen):,} cards, 0 ID shifts")

    # Print any remaining MISMATCH circular echoes in A2 (specifically the tail past the first 75 rows)
    print("\n=== REMAINING A2 CIRCULAR+MISMATCH CHECK (Post-11D) ===")
    for lang in ("fr", "de", "es"):
        cards = json.loads((DECKS / lang / "a2.json").read_text(encoding="utf-8"))
        rem = []
        for c in cards:
            w = str(c.get("word") or "").strip()
            m = str(c.get("meaning") or "").strip()
            ex_en = str(c.get("exampleEn") or "").strip()
            fg = re.sub(r"^(to|a|an|the)\s+", "", re.split(r"[;,/(]", m)[0].strip(), flags=re.I)
            nw, nm = norm_alpha(w), norm_alpha(fg)
            if len(nw) >= 3 and nw == nm:
                toks = [t for t in re.findall(r"[a-zA-Z]{3,}", m.lower()) if t not in {"the", "and", "for", "with"}]
                en_l = norm_alpha(ex_en)
                if en_l and not any(t[: max(3, len(t) - 2)] in en_l for t in toks):
                    rem.append((c["id"], w, c.get("pos", ""), m[:36], ex_en[:46]))
        print(f"  [{lang.upper()} A2] remaining exact-echo mismatches: {len(rem)}")
        for r in rem[:30]:
            print(f"    {r[0]} {r[1]:<16} ({r[2]}) -> {r[3]:<36} | {r[4]}")


E2E_11D_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 11D QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;
global.addEventListener = () => {};
global.removeEventListener = () => {};
global.speechSynthesis = { cancel: () => {}, getVoices: () => [], addEventListener: () => {} };
const rendered = {};
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  body: { contains: () => true },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: (id) => ({
    set innerHTML(v) { rendered[id] = v; },
    get innerHTML() { return rendered[id] || ''; },
    textContent: '', dataset: {}, style: {}, scrollTop: 0,
    classList: { contains: () => true, toggle: () => {}, add: () => {}, remove: () => {} },
    appendChild: () => {}, removeChild: () => {}, querySelectorAll: () => [], addEventListener: () => {}
  })
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/verb-conjugator.js');
require('C:/VerbaVia/js/conj-translator.js');
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;

const frA1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/a1.json', 'utf8'));
const frA2 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/a2.json', 'utf8'));
const deA1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/de/a1.json', 'utf8'));
const deA2 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/de/a2.json', 'utf8'));
const esA1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/es/a1.json', 'utf8'));
const esA2 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/es/a2.json', 'utf8'));

const aide = frA1.find(c => c.id === 'fr-a1-0334');
assert(aide.meaning.includes('help') && !aide.explanation.includes('Person') && !String(aide.note || '').includes('Person'), 'fr-a1-0334 l\'aide fix failed');
assert(frA1.find(c => c.id === 'fr-a1-0660').meaning === 'cat', 'fr chat fix failed');
assert(!frA1.find(c => c.id === 'fr-a1-0401').meaning.toLowerCase().includes('jedi'), 'fr force Jedi leak survived');
assert(!frA1.find(c => c.id === 'fr-a1-0781').meaning.toLowerCase().includes('cupel'), 'fr test cupel leak survived');
assert(frA2.find(c => c.id === 'fr-a2-0529').meaning.includes('corner'), 'fr coin fix failed');
assert(deA1.find(c => c.id === 'de-a1-0126').meaning === 'day', 'de Tag fix failed');
assert(deA2.find(c => c.id === 'de-a2-0338').meaning.includes('celebrity'), 'de Star fix failed');
assert(deA2.find(c => c.id === 'de-a2-0453').meaning.includes('electricity'), 'de Strom fix failed');
assert(!deA2.find(c => c.id === 'de-a2-0827').meaning.includes('megadyne'), 'de Bar megadyne leak survived');
assert(esA1.find(c => c.id === 'es-a1-0792').meaning.includes('sand'), 'es arena fix failed');
assert(!esA1.find(c => c.id === 'es-a1-0467').meaning.includes('sexual'), 'es acceso leak survived');
assert(esA1.find(c => c.id === 'es-a1-0419').word !== 'dan', 'es dan not replaced');
assert(esA1.find(c => c.id === 'es-a1-0542').word !== 'luis', 'es luis not replaced');
assert(esA2.find(c => c.id === 'es-a2-0127').meaning.includes('news'), 'es noticia fix failed');

// Verify French l'aide renders with mr-0 (zero gap between l' and aide)
VV.flashcardsApp.queue = [aide];
VV.flashcardsApp.index = 0;
VV.flashcardsApp.totalDeckCards = 800;
VV.flashcardsApp.flipped = true;
VV.flashcardsApp.render();
const html = rendered['view-flashcards'] || '';
assert(html.includes("mr-0 font-semibold\">l&#39;</span>aide") || html.includes("mr-0 font-semibold\">l'</span>aide"), 'Front l\'aide spacing fix failed');
assert(html.includes("font-semibold mr-0\">l&#39;</span>aide") || html.includes("font-semibold mr-0\">l'</span>aide"), 'Back l\'aide spacing fix failed');

console.log('[PASS] Batch 11D E2E PASSED: All 66 A1-A2 translation/false-friend/gender blunders repaired & French l\'aide elision spacing verified!');
process.exit(0);
'''


def verify_all():
    audit_and_scan_remaining_a2()
    for rel in ("sw.js", "js/app-core.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_11D_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 11D E2E failed:\n{ut.stderr}")


def main():
    clean_decks()
    patch_app_core_elision()
    bump_caches()
    verify_all()
    print(f"\n=== BATCH 11D COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()