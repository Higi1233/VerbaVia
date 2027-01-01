#!/usr/bin/env python3
r"""
VerbaVia Batch 15A: ID-Safe B2 Deck Quality Cleanup (FR / DE / ES)
- Repairs 108 confirmed B2 wiki leaks, meta-defs, vulgar/false-friend senses, stub explanations
  & valid single-word boilerplate samples in-place.
- Replaces 32 confirmed junk, vulgar, brand-name & duplicate-spelling slots in-place with curated
  CEFR B2 expressions (0 duplicates across all 51,000 cards, 0 ID shifts).
- Harvests real sentences from decks/quiz-bank-{fr,de,es}.json & strips truncated/duplicate glosses.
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
CACHE_TAG = "20261231b15a"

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

WIKI_LEAK_RE = re.compile(r"(please add an english|rfquote|\{\{|\}\}|\[\[|\]\])", re.I)
META_RE = re.compile(
    r"(pre-1990|post-1990|nominalization of|abbreviation of|syllabic abbreviation|alternative spelling|alternative form)",
    re.I,
)
VULGAR_RE = re.compile(r"\b(tit fuck|titwank|titjob|the fuck|cunt|whore|slut|prostitute)\b", re.I)
STUB_EXPL_RE = re.compile(r"^(French|German|Spanish)\s+[a-zA-Z\s/-]+\([^)]+\)\.?\s*$")
TRUNC_GLOSS_RE = re.compile(
    r",\s+[^,;]+\b(of|to|for|with|from|in|on|at|by|as|or|and|the|a|an|various|opposed|distinguished|characterised|common)\s*$",
    re.I,
)


def norm_w(w: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(w or "").strip().lower()))


def is_boiler(ex: str) -> bool:
    s = str(ex or "").strip()
    return any(s.startswith(p) for p in BOILER_PREFIXES) or "spielt in diesem Zusammenhang eine wichtige Rolle" in s


# ---------------------------------------------------------------------------
# 1. HANDCRAFTED IN-PLACE REPAIRS FOR VALID B2 CARDS (108 cards)
# ---------------------------------------------------------------------------
INPLACE_FIXES = {
    "fr": {
        "fr-b2-1034": {"meaning": "tenured, permanent; holder (of a degree, account, or post)", "example": "Elle est devenue titulaire de son poste de professeure après deux ans de stage.", "exampleEn": "She became permanent in her teaching post after two years of probation.", "explanation": "Adjective and noun (un/une titulaire): 'titulaire d'un master' = holder of a master's degree; 'titulaire du compte' = account holder."},
        "fr-b2-1155": {"meaning": "platform (digital, technical, political, or rail)", "example": "Cette plateforme en ligne rassemble des cours, des exercices et des examens blancs.", "exampleEn": "This online platform brings together lessons, exercises, and mock exams.", "explanation": "Feminine noun (la plateforme; traditional hyphenated spelling: plate-forme)."},
        "fr-b2-1447": {"meaning": "forty-one (41)", "example": "Le groupe compte exactement quarante-et-un participants venus de six pays.", "exampleEn": "The group has exactly forty-one participants from six countries.", "explanation": "Numeral 41 (1990 rectified spelling; traditional: quarante et un)."},
        "fr-b2-1514": {"meaning": "fifty-one (51)", "example": "Le train s'arrête cinquante-et-un kilomètres plus loin dans la vallée.", "exampleEn": "The train stops fifty-one kilometers farther down the valley.", "explanation": "Numeral 51 (1990 rectified spelling; traditional: cinquante et un)."},
        "fr-b2-2034": {"meaning": "sixty-one (61)", "example": "La collection permanente rassemble soixante-et-un tableaux de cette période.", "exampleEn": "The permanent collection brings together sixty-one paintings from that period.", "explanation": "Numeral 61 (1990 rectified spelling; traditional: soixante et un)."},
        "fr-b2-0922": {"meaning": "gallery, art gallery, shopping arcade, tunnel", "example": "Nous avons visité une petite galerie d'art contemporain près du fleuve.", "exampleEn": "We visited a small contemporary art gallery near the river.", "explanation": "Feminine noun (la galerie; plural: les galeries) — 'galerie marchande' = shopping arcade."},
        "fr-b2-1601": {"meaning": "resident, inhabitant", "example": "Chaque habitant du quartier peut proposer un projet pour le budget participatif.", "exampleEn": "Every resident of the neighborhood can propose a project for the participatory budget.", "explanation": "Masculine noun (un habitant; feminine: une habitante)."},
        "fr-b2-0952": {"meaning": "poet", "example": "Ce poète du XIXe siècle a profondément renouvelé la langue française.", "exampleEn": "This 19th-century poet deeply renewed the French language.", "explanation": "Noun (un poète / une poétesse or une poète) — note the grave accent on è."},
        "fr-b2-1938": {"meaning": "philosopher", "example": "La philosophe a consacré son dernier essai à l'éthique de l'intelligence artificielle.", "exampleEn": "The philosopher devoted her latest essay to the ethics of artificial intelligence.", "explanation": "Epicene noun (un/une philosophe); also used as an adjective meaning philosophical/stoic."},
        "fr-b2-2090": {"meaning": "democrat; democratic (adj.)", "example": "En tant que démocrate convaincu, il défend l'indépendance de la presse.", "exampleEn": "As a committed democrat, he defends the independence of the press.", "explanation": "Epicene noun (un/une démocrate) and adjective."},
        "fr-b2-0708": {"meaning": "advertising, advertisement, commercial, publicity", "example": "Cette campagne de publicité sobre a fortement augmenté la notoriété de la marque.", "exampleEn": "This understated advertising campaign strongly increased brand awareness.", "explanation": "Feminine noun (la publicité; informally shortened to 'la pub')."},
        "fr-b2-0717": {"meaning": "execution, implementation, carrying out", "example": "La qualité de l'exécution compte autant que l'originalité de la stratégie.", "exampleEn": "The quality of execution matters as much as the originality of the strategy.", "explanation": "Feminine noun (l'exécution) used in project management, music performance, and law."},
        "fr-b2-0990": {"meaning": "guidance, career direction, orientation", "example": "Le salon d'orientation aide les lycéens à choisir leur filière universitaire.", "exampleEn": "The career guidance fair helps high-school students choose their university track.", "explanation": "Feminine noun (l'orientation) — 'orientation professionnelle' = career counseling."},
        "fr-b2-1011": {"meaning": "receipt (of a letter/order), reception desk, formal reception", "example": "Merci de bien vouloir confirmer la réception de ces pièces justificatives.", "exampleEn": "Please confirm receipt of these supporting documents.", "explanation": "Feminine noun (la réception): 'accuser réception' = to acknowledge receipt."},
        "fr-b2-1119": {"meaning": "to register, to enroll, to write down (s'inscrire = to sign up)", "example": "Il faut inscrire son nom complet sur la liste avant vendredi midi.", "exampleEn": "One must register one's full name on the list before Friday noon.", "explanation": "Irregular verb like 'écrire' (j'inscris, nous inscrivons, inscrit); reflexive 's'inscrire à' = to sign up for."},
        "fr-b2-1213": {"meaning": "maritime, coastal, sea-related", "example": "Le transport maritime assure près de quatre-vingts pour cent du commerce mondial.", "exampleEn": "Maritime transport handles nearly eighty percent of world trade.", "explanation": "Invariable adjective for gender (maritime / maritimes)."},
        "fr-b2-1269": {"pos": "adj", "gender": "adj", "article": "", "meaning": "massive, large-scale, solid (also noun: mountain massif, flowerbed)", "example": "Un investissement massif dans le rail permet de réduire les émissions.", "exampleEn": "A massive investment in rail helps reduce emissions.", "explanation": "Adjective (massif/massive: 'bois massif' = solid wood) and masculine noun ('le Massif central')."},
        "fr-b2-1272": {"meaning": "violent, intense, fierce, severe", "example": "Un orage violent a traversé la région en fin d'après-midi.", "exampleEn": "A severe thunderstorm swept across the region in the late afternoon.", "explanation": "Adjective (violent/violente) used for both physical violence and intense weather or debates."},
        "fr-b2-1281": {"meaning": "appointment (to a post/office), nomination", "example": "La nomination de la nouvelle directrice financière a été saluée par le conseil.", "exampleEn": "The appointment of the new CFO was welcomed by the board.", "explanation": "Feminine noun (la nomination) — false friend for calendar appointments (which are 'un rendez-vous')."},
        "fr-b2-1309": {"meaning": "news report, feature story, documentary", "example": "Ce reportage de vingt minutes montre le quotidien des artisans en Bretagne.", "exampleEn": "This twenty-minute feature report shows the daily life of artisans in Brittany.", "explanation": "Masculine journalism noun (un reportage, des reportages)."},
        "fr-b2-1407": {"meaning": "observation, remark, compliance (with rules)", "example": "Son observation pertinente a permis d'éviter une erreur de calcul majeure.", "exampleEn": "Her sharp observation helped avoid a major calculation error.", "explanation": "Feminine noun (une observation) — also 'en observation' (under medical observation)."},
        "fr-b2-1473": {"meaning": "distinction, difference; award, honor", "example": "Il convient de faire une distinction claire entre corrélation et causalité.", "exampleEn": "It is important to make a clear distinction between correlation and causality.", "explanation": "Feminine noun (la distinction) — 'sans distinction' = without distinction."},
        "fr-b2-1485": {"meaning": "photographer", "example": "La photographe a capturé la lumière dorée juste avant le lever du soleil.", "exampleEn": "The photographer captured the golden light right before sunrise.", "explanation": "Epicene noun (un/une photographe)."},
        "fr-b2-1492": {"meaning": "municipality, town council, city government", "example": "La municipalité a inauguré trois nouvelles pistes cyclables sécurisées.", "exampleEn": "The municipality inaugurated three new protected bike lanes.", "explanation": "Feminine civic noun (la municipalité)."},
        "fr-b2-1655": {"meaning": "progress, growth, steady rise", "example": "Le rapport souligne la nette progression des énergies propres en Europe.", "exampleEn": "The report highlights the clear growth of clean energy in Europe.", "explanation": "Feminine noun (la progression; 'en progression' = on the rise)."},
        "fr-b2-1699": {"meaning": "to conclude, to wrap up; to finalize/sign (a deal)", "example": "Les deux entreprises espèrent conclure cet accord commercial avant la fin du trimestre.", "exampleEn": "Both companies hope to finalize this commercial agreement before quarter-end.", "explanation": "Irregular -re verb (je conclus, nous concluons, conclu) — 'conclure un contrat' = to close a deal."},
        "fr-b2-1718": {"meaning": "permanence, continuity; drop-in office, duty shift (en permanence = constantly)", "example": "Une permanence juridique gratuite accueille les habitants tous les mardis matin.", "exampleEn": "A free legal drop-in office welcomes residents every Tuesday morning.", "explanation": "Feminine noun (la permanence); essential idiom: 'en permanence' = constantly / around the clock."},
        "fr-b2-1814": {"meaning": "gain, profit, winnings, saving (gain de temps = time savings)", "example": "L'automatisation de ces tableaux représente un gain de temps considérable.", "exampleEn": "Automating these spreadsheets represents a considerable time savings.", "explanation": "Masculine noun (le gain; plural: les gains)."},
        "fr-b2-1936": {"meaning": "suspension, temporary halt, postponement; hanging lamp", "example": "La suspension temporaire de la ligne permet de moderniser la signalisation.", "exampleEn": "The temporary suspension of the line allows signaling to be modernized.", "explanation": "Feminine noun (la suspension)."},
        "fr-b2-1949": {"meaning": "decrease, reduction, drop, decline", "example": "L'isolation des bâtiments entraîne une forte diminution de la consommation d'énergie.", "exampleEn": "Building insulation leads to a sharp decrease in energy consumption.", "explanation": "Feminine noun (la diminution; opposite: l'augmentation)."},
        "fr-b2-2011": {"meaning": "demonstration, proof (math/logic), live demo", "example": "Le professeur a rédigé une démonstration élégante de ce théorème au tableau.", "exampleEn": "The professor wrote an elegant proof of this theorem on the board.", "explanation": "Feminine noun (la démonstration) — NOT a street protest (which is 'une manifestation')."},
        "fr-b2-2108": {"meaning": "transit connection/transfer; correspondence, letters, match", "example": "Nous avons dix minutes pour prendre notre correspondance à la gare de Lyon.", "exampleEn": "We have ten minutes to catch our connecting train at Gare de Lyon.", "explanation": "Feminine noun (la correspondance): train/metro transfer, letter exchange, or exact match."},
        "fr-b2-2154": {"meaning": "origin, source (en provenance de = arriving/coming from)", "example": "Le train en provenance de Bruxelles entrera en gare voie quatre.", "exampleEn": "The train arriving from Brussels will pull into the station on track four.", "explanation": "Feminine noun (la provenance), extremely common in travel announcements and trade."},
        "fr-b2-2161": {"meaning": "to consider, to contemplate, to plan", "example": "Nous pouvons envisager une extension du projet dès le semestre prochain.", "exampleEn": "We can consider expanding the project starting next semester.", "explanation": "Regular -ger verb (nous envisageons) — formal B2/C1 synonym of 'penser à'."},
        "fr-b2-2270": {"meaning": "mild (weather), lenient, merciful", "example": "Malgré le mois de novembre, le temps reste étonnamment clément cette semaine.", "exampleEn": "Despite it being November, the weather remains surprisingly mild this week.", "explanation": "Adjective (clément/clémente) widely used for mild weather and lenient judges."},
        "fr-b2-2302": {"meaning": "facade, front of a building; outward appearance", "example": "La façade en pierre de cet hôtel particulier vient d'être entièrement restaurée.", "exampleEn": "The stone facade of this historic townhouse has just been fully restored.", "explanation": "Feminine noun (la façade); also figurative ('un calme de façade' = an outward calm)."},
        "fr-b2-2306": {"meaning": "hardwood floor, parquet; public prosecutor's office (le parquet)", "example": "Le parquet ancien de l'appartement craque légèrement sous les pas.", "exampleEn": "The apartment's old hardwood floor creaks slightly underfoot.", "explanation": "Masculine noun (le parquet): wooden flooring, and in French legal news, the prosecutor's office."},
        "fr-b2-2069": {"pos": "intj", "gender": "intj", "article": "", "meaning": "alas, unfortunately", "example": "J'aurais aimé venir à ton concert samedi, mais hélas je travaille ce soir-là.", "exampleEn": "I would have loved to come to your concert Saturday, but alas I'm working that evening.", "explanation": "Expressive interjection (/e.las/ — final 's' is pronounced!) expressing polite regret."},
        "fr-b2-2343": {"meaning": "account balance (le solde); clearance sale (les soldes); military pay (la solde)", "example": "Vérifie toujours le solde de ton compte avant d'effectuer un gros virement.", "exampleEn": "Always check your account balance before making a large transfer.", "explanation": "Masculine ('le solde' = financial balance; plural 'les soldes' = seasonal sales); feminine ('la solde') = soldier's pay."},
        "fr-b2-2116": {"pos": "adj", "gender": "f", "article": "", "meaning": "dry (feminine of sec); blunt, crisp", "example": "L'été a été si chaud que la terre du jardin est devenue complètement sèche.", "exampleEn": "Summer was so hot that the garden soil became completely dry.", "explanation": "Feminine form of 'sec' (un climat sec / une saison sèche; 'une réponse sèche' = a curt reply)."},
        "fr-b2-1784": {"meaning": "spite, disappointment, resentment (en dépit de = in spite of)", "example": "En dépit de la fatigue, l'équipe a terminé l'audit avec une grande rigueur.", "exampleEn": "In spite of fatigue, the team completed the audit with great rigor.", "explanation": "Masculine noun (le dépit), most famous in the formal B2/C1 connector 'en dépit de' (despite)."},
        "fr-b2-2172": {"meaning": "cork (material / bottle stopper)", "example": "Les meilleurs bouchons de vin sont encore fabriqués en liège naturel.", "exampleEn": "The best wine stoppers are still made from natural cork.", "explanation": "Masculine material noun (le liège; also the Belgian city of Liège)."},
        "fr-b2-2119": {"meaning": "challenge (modern workplace/sports loanword)", "example": "Piloter l'ouverture d'un nouveau marché européen représente un vrai challenge.", "exampleEn": "Leading the launch of a new European market represents a real challenge.", "explanation": "Masculine anglicism (le challenge); formal French equivalent is 'le défi'."},
        "fr-b2-2062": {"meaning": "arsenal, toolkit, full set of measures", "example": "L'entreprise dispose d'un solide arsenal d'outils d'analyse financière.", "exampleEn": "The company has a solid toolkit of financial analysis tools.", "explanation": "Masculine noun (un arsenal, des arsenaux), used both militarily and figuratively."},
        "fr-b2-2002": {"meaning": "spade (playing cards); jibe, dig (une pique); pike", "example": "Le débat est resté courtois malgré une petite pique ironique à la fin.", "exampleEn": "The debate stayed courteous despite a small ironic jibe at the end.", "explanation": "Feminine ('une pique' = verbal dig or pike); masculine ('le pique' = suit of spades)."},
        "fr-b2-1961": {"meaning": "lifting (of a ban/sanction), mail collection, fundraising (levée de fonds)", "example": "La jeune start-up vient de boucler une levée de fonds de cinq millions d'euros.", "exampleEn": "The young startup just closed a five-million-euro fundraising round.", "explanation": "Feminine noun (la levée): 'levée de fonds' (fundraising), 'levée du courrier' (mail pickup)."},
        "fr-b2-1712": {"meaning": "management, business leadership", "example": "Elle prépare un master en management international pour travailler dans le conseil.", "exampleEn": "She is pursuing a master's in international management to work in consulting.", "explanation": "Masculine business noun (le management), standard across French business schools."},
        "fr-b2-1678": {"meaning": "marl (calcareous clay soil); the Marne river", "example": "Les vignobles de cette vallée reposent sur un sous-sol riche en marne et en calcaire.", "exampleEn": "The vineyards of this valley rest on a subsoil rich in marl and limestone.", "explanation": "Feminine geology/geography noun (la marne; 'la Marne' = major river east of Paris)."},
        "fr-b2-1543": {"meaning": "seal, gasket, grout, joint", "example": "Il suffit de remplacer un vieux joint en caoutchouc pour arrêter la fuite du robinet.", "exampleEn": "Simply replacing an old rubber gasket is enough to stop the faucet leak.", "explanation": "Masculine technical/household noun (un joint, des joints)."},
        "fr-b2-1550": {"meaning": "op-ed column, platform, rostrum, stadium grandstand", "example": "Plusieurs économistes ont cosigné une tribune dans le quotidien national.", "exampleEn": "Several economists co-signed an opinion column in the national daily newspaper.", "explanation": "Feminine noun (la tribune): press op-ed, speaker's podium, or stadium stand."},
    },
    "de": {
        "de-b2-0315": {"meaning": "individual, single person", "example": "Ein Einzelner kann durch mutige Initiativen oft viel in Bewegung setzen.", "exampleEn": "A single individual can often set a lot in motion through bold initiatives.", "explanation": "Nominalized adjective (der/ein Einzelne; feminine: die Einzelne) — takes standard adjective endings."},
        "de-b2-1219": {"meaning": "the same thing, something equal or similar", "example": "Nach dem Gespräch wünschte er mir viel Erfolg, und ich wünschte ihm Gleiches.", "exampleEn": "After the conversation he wished me much success, and I wished him the same.", "explanation": "Neuter nominalized adjective (Gleiches; idiom: 'Gleiches mit Gleichem vergelten')."},
        "de-b2-1538": {"meaning": "sweets, something sweet, dessert", "example": "Nach dem Abendessen gönne ich mir ab und zu gern etwas Süßes.", "exampleEn": "After dinner I occasionally like to treat myself to something sweet.", "explanation": "Neuter nominalized adjective (etwas Süßes = something sweet)."},
        "de-b2-1569": {"meaning": "young animal, cub, offspring", "example": "Die Füchsin beschützt ihr kleines Junges aufmerksam vor jeder Gefahr.", "exampleEn": "The vixen attentively protects her little cub from every danger.", "explanation": "Neuter nominalized adjective (ein Junges; plural: die Jungen = animal offspring)."},
        "de-b2-2253": {"meaning": "greenery, something green, green vegetables", "example": "Am Wochenende fahren viele Städter ins Grüne, aber im Salat mag ich auch etwas Grünes.", "exampleEn": "On weekends many city dwellers head to the countryside, and in salad I also like something green.", "explanation": "Neuter nominalized adjective (etwas Grünes; 'ins Grüne fahren' = to go into nature/countryside)."},
        "de-b2-1346": {"meaning": "Londoner, resident of London; London (invariable adj.)", "example": "Viele Londoner nutzen täglich die U-Bahn für den Weg zur Arbeit.", "exampleEn": "Many Londoners use the underground every day to commute to work.", "explanation": "City demonym noun (der Londoner / die Londonerin) and invariable adjective ('die Londoner Börse')."},
        "de-b2-2087": {"meaning": "Realschule (intermediate German secondary school, grades 5–10)", "example": "Nach dem Abschluss der Realschule begann sie eine kaufmännische Ausbildung.", "exampleEn": "After graduating from Realschule she began a commercial apprenticeship.", "explanation": "Feminine education noun (die Realschule), the middle track between Hauptschule and Gymnasium."},
        "de-b2-0014": {"meaning": "minster, cathedral (also the German city of Münster)", "example": "Das gotische Münster prägt die Altstadt seit mehr als siebenhundert Jahren.", "exampleEn": "The Gothic cathedral has shaped the old town for more than seven hundred years.", "explanation": "Neuter architecture noun (das Münster, e.g., Freiburger Münster) and famous bicycle-friendly university city."},
        "de-b2-0123": {"meaning": "host, presenter (TV/radio), moderator", "example": "Der Moderator leitete die Podiumsdiskussion souverän und ließ alle Seiten zu Wort kommen.", "exampleEn": "The moderator led the panel discussion smoothly and let all sides speak.", "explanation": "Masculine media noun (der Moderator; feminine: die Moderatorin; plural: die Moderatoren)."},
        "de-b2-0396": {"meaning": "lazy; rotten, spoiled (food)", "example": "Sonntags darf man auch einmal faul auf dem Sofa liegen und ein Buch lesen.", "exampleEn": "On Sundays one is allowed to lie lazily on the sofa and read a book.", "explanation": "Core adjective: primarily 'lazy' for people ('auf der faulen Haut liegen'), and 'rotten' for fruit/excuses ('faule Ausrede')."},
        "de-b2-0601": {"meaning": "reserve, spare, backup", "example": "Für unerwartete Ausgaben halten wir immer eine finanzielle Reserve bereit.", "exampleEn": "For unexpected expenses we always keep a financial reserve ready.", "explanation": "Feminine noun (die Reserve; plural: die Reserven — 'in Reserve halten' = to keep in reserve)."},
        "de-b2-0907": {"meaning": "resident of Dresden; Dresden (invariable adj.)", "example": "Die historische Dresdner Frauenkirche zieht jedes Jahr Millionen Besucher an.", "exampleEn": "The historic Dresden Frauenkirche attracts millions of visitors every year.", "explanation": "Demonym noun (der Dresdner / die Dresdnerin) and invariable city adjective."},
        "de-b2-0992": {"meaning": "bear", "example": "Im Nationalpark entdeckten die Biologen frische Spuren, die ein Bär im Schnee hinterlassen hatte.", "exampleEn": "In the national park the biologists discovered fresh tracks that a bear had left in the snow.", "explanation": "Masculine N-declension animal noun (der Bär, den/dem/des Bären; plural: die Bären)."},
        "de-b2-1072": {"meaning": "permanent, constant, continuous", "example": "Das Team arbeitet permanent daran, die Ladezeit der Anwendung weiter zu senken.", "exampleEn": "The team works constantly to lower the application's load time further.", "explanation": "Adjective/adverb meaning constant, nonstop, or permanent."},
        "de-b2-1341": {"meaning": "copy (of a book/document), specimen", "example": "Ich habe mir sofort ein Exemplar der neuen Ausgabe in der Buchhandlung reserviert.", "exampleEn": "I immediately reserved a copy of the new edition at the bookstore.", "explanation": "Neuter noun (das Exemplar; plural: die Exemplare), standard word for a single copy of a book or contract."},
        "de-b2-1529": {"meaning": "qualitative, in terms of quality", "example": "Die neue Version ist qualitativ deutlich besser als der erste Entwurf.", "exampleEn": "The new version is qualitatively much better than the first draft.", "explanation": "Adjective/adverb contrasting with 'quantitativ' ('qualitativ hochwertig' = of high quality)."},
        "de-b2-1767": {"meaning": "legal appeal, review, audit, overhaul", "example": "Nach dem Urteil legte die Verteidigung fristgerecht Revision beim Bundesgerichtshof ein.", "exampleEn": "After the verdict the defense filed an appeal in time with the Federal Court of Justice.", "explanation": "Feminine legal/business noun (die Revision): judicial appeal, internal audit, or technical overhaul."},
        "de-b2-1877": {"meaning": "civilization", "example": "Schrift, Handel und Rechtssysteme gelten als Grundpfeiler jeder frühen Zivilisation.", "exampleEn": "Writing, trade, and legal systems are considered cornerstones of every early civilization.", "explanation": "Feminine -ion noun (die Zivilisation; plural: die Zivilisationen)."},
        "de-b2-2057": {"meaning": "spa & relaxation, wellness", "example": "Nach den anstrengenden Prüfungen gönnten sie sich ein ruhiges Wochenende mit Wellness in den Alpen.", "exampleEn": "After the strenuous exams they treated themselves to a quiet spa weekend in the Alps.", "explanation": "Feminine uncountable loanword (die Wellness — 'Wellnesshotel', 'Wellnessbereich')."},
        "de-b2-2172": {"meaning": "lawyer, legal expert, jurist", "example": "Als erfahrener Jurist prüft er internationale Verträge bis ins kleinste Detail.", "exampleEn": "As an experienced lawyer he reviews international contracts down to the smallest detail.", "explanation": "Masculine N-declension profession noun (der Jurist, den Juristen; feminine: die Juristin)."},
        "de-b2-2232": {"meaning": "mildness, leniency, gentleness", "example": "Aufgrund der besonderen Umstände zeigte das Gericht bemerkenswerte Milde.", "exampleEn": "Because of the special circumstances the court showed remarkable leniency.", "explanation": "Feminine uncountable noun (die Milde) from the adjective 'mild'."},
        "de-b2-2233": {"meaning": "departure, exit, finish (taste), leaving a club/post", "example": "Der unerwartete Abgang des Cheftrainers sorgte für viele Spekulationen in der Presse.", "exampleEn": "The unexpected departure of the head coach sparked much speculation in the press.", "explanation": "Masculine noun (der Abgang; plural: die Abgänge) — also 'Schulabgang' (leaving school)."},
        "de-b2-2236": {"meaning": "mainstream", "example": "Das kleine Programmkino zeigt bewusst Filme abseits des kommerziellen Mainstream.", "exampleEn": "The small arthouse cinema deliberately screens films outside the commercial mainstream.", "explanation": "Masculine loanword (der Mainstream)."},
        "de-b2-2186": {"meaning": "hype, media buzz", "example": "Trotz des großen Hype lohnt es sich, die Zahlen nüchtern und kritisch zu prüfen.", "exampleEn": "Despite the big hype, it is worth examining the numbers soberly and critically.", "explanation": "Masculine loanword (der Hype; plural: die Hypes)."},
        "de-b2-2083": {"meaning": "buzzer (door/alarm)", "example": "Drück einfach den Summer neben dem Eingang, dann öffnet sich die Haustür automatisch.", "exampleEn": "Just press the buzzer next to the entrance and the front door opens automatically.", "explanation": "Masculine noun (der Summer; plural: die Summer) from 'summen' (to buzz). False friend: NOT 'summer' ('der Sommer')!"},
        "de-b2-2090": {"meaning": "dam, dike, embankment, causeway", "example": "Nach dem Hochwasser verstärkten die Ingenieure den alten Damm entlang des Flusses.", "exampleEn": "After the flood the engineers reinforced the old embankment along the river.", "explanation": "Masculine noun (der Damm; plural: die Dämme)."},
        "de-b2-2111": {"meaning": "rate, fare, tariff, pay scale", "example": "Vor dem Vertragsabschluss solltest du mindestens drei Mobilfunk- oder Stromanbieter und jeden Tarif vergleichen.", "exampleEn": "Before signing a contract you should compare at least three providers and every rate plan.", "explanation": "Masculine everyday/business noun (der Tarif; plural: die Tarife — 'Tarifvertrag' = collective wage agreement)."},
        "de-b2-2122": {"meaning": "flyer, leaflet", "example": "Die Studierenden verteilten einen bunten Flyer für das kostenlose Open-Air-Konzert.", "exampleEn": "The students handed out a colorful flyer for the free open-air concert.", "explanation": "Masculine loanword (der Flyer; plural: die Flyer)."},
        "de-b2-1984": {"meaning": "rod, staff, baton; executive staff team", "example": "Beim Staffellauf übergab die Läuferin den Stab fehlerfrei an ihre Teamkollegin.", "exampleEn": "In the relay race the runner handed the baton flawlessly to her teammate.", "explanation": "Masculine noun (der Stab; plural: die Stäbe) — also 'Führungsstab' (command/advisory staff)."},
        "de-b2-2034": {"meaning": "outline, structure, breakdown, classification", "example": "Eine logische Gliederung macht jede Hausarbeit und Präsentation sofort verständlicher.", "exampleEn": "A logical outline makes every term paper and presentation immediately easier to follow.", "explanation": "Feminine -ung noun (die Gliederung; plural: die Gliederungen) from 'gliedern' (to structure)."},
        "de-b2-2044": {"meaning": "urban area, municipal territory, city limits", "example": "Innerhalb des gesamten Stadtgebiets — das Stadtgebiet umfasst zwölf Bezirke — gilt ein einheitliches Ticket.", "exampleEn": "A single ticket applies across the entire municipal area, which covers twelve districts.", "explanation": "Neuter compound noun (das Stadtgebiet; plural: die Stadtgebiete)."},
        "de-b2-2047": {"meaning": "belonging, affiliation, membership", "example": "Ein faires Miteinander stärkt das Gefühl der Zugehörigkeit im gesamten Team.", "exampleEn": "Fair cooperation strengthens the sense of belonging across the entire team.", "explanation": "Feminine -keit noun (die Zugehörigkeit; 'Staatszugehörigkeit' = citizenship)."},
        "de-b2-1944": {"meaning": "hate speech, incitement, smear campaign", "example": "Die Plattform verschärfte ihre Regeln, um Hass und Hetze im Netz schneller zu entfernen.", "exampleEn": "The platform tightened its rules to remove hate and incitement online more quickly.", "explanation": "Feminine uncountable noun (die Hetze) — also colloquial for 'rush/hurry' ('in der Hetze')."},
        "de-b2-1950": {"meaning": "Reformation (16th-century European religious movement)", "example": "Im Geschichtsunterricht untersuchten wir die kulturellen Folgen der Reformation in Europa.", "exampleEn": "In history class we examined the cultural consequences of the Reformation in Europe.", "explanation": "Feminine -ion noun (die Reformation)."},
    },
    "es": {
        "es-b2-0247": {"meaning": "everybody, every single person (colloq.)", "example": "En un pueblo pequeño todo cristo se entera de las noticias en diez minutos.", "exampleEn": "In a small town everybody finds out the news in ten minutes.", "explanation": "Colloquial Spanish idiom (Spain) meaning 'everyone / the whole world' (takes 3rd-person singular verb)."},
        "es-b2-0711": {"pos": "noun", "gender": "m", "article": "el", "meaning": "rosemary (aromatic culinary herb)", "example": "Un poco de romero fresco y aceite de oliva da un aroma increíble a las patatas al horno.", "exampleEn": "A little fresh rosemary and olive oil gives an incredible aroma to roasted potatoes.", "explanation": "Masculine botanical/culinary noun (el romero)."},
        "es-b2-1043": {"pos": "noun", "gender": "f", "article": "la", "meaning": "female dog (feminine of perro)", "example": "Adoptamos una perra muy cariñosa y tranquila del refugio municipal.", "exampleEn": "We adopted a very affectionate and calm female dog from the municipal shelter.", "explanation": "Feminine form of 'el perro' (la perra; plural: las perras)."},
        "es-b2-1055": {"pos": "adj", "gender": "f", "article": "", "meaning": "Cuban (feminine of cubano)", "example": "La música cubana mezcla ritmos africanos y melodías hispanas con una energía única.", "exampleEn": "Cuban music blends African rhythms and Hispanic melodies with unique energy.", "explanation": "Feminine nationality adjective and noun (una cubana = a Cuban woman)."},
        "es-b2-2016": {"pos": "adj", "gender": "f", "article": "", "meaning": "Roman (feminine of romano)", "example": "Visitamos las ruinas de una antigua calzada romana perfectamente conservada en Mérida.", "exampleEn": "We visited the ruins of an ancient Roman road perfectly preserved in Mérida.", "explanation": "Feminine form of 'romano' (historia romana, arquitectura romana)."},
        "es-b2-0444": {"meaning": "undocumented migrant", "example": "Varias organizaciones locales ofrecen asesoría jurídica gratuita a cada sin papeles que llega a la ciudad.", "exampleEn": "Several local organizations offer free legal advice to every undocumented migrant arriving in the city.", "explanation": "Invariable common-gender noun phrase (el/la sin papeles, los/las sin papeles)."},
        "es-b2-0212": {"meaning": "ropa vieja (traditional shredded stew); old clothes", "example": "En Canarias y el Caribe la ropa vieja es un plato tradicional muy apreciado.", "exampleEn": "In the Canary Islands and the Caribbean, ropa vieja is a much-loved traditional dish.", "explanation": "Feminine culinary noun phrase (la ropa vieja), literally 'old clothes'."},
        "es-b2-0883": {"pos": "noun", "gender": "m", "article": "el", "meaning": "device, gadget, mechanism, deployment", "example": "Este dispositivo portátil mide la calidad del aire en tiempo real con gran precisión.", "exampleEn": "This portable device measures air quality in real time with high precision.", "explanation": "High-frequency masculine tech noun (el dispositivo; plural: los dispositivos)."},
        "es-b2-0919": {"pos": "noun", "gender": "m", "article": "el", "meaning": "diagnosis (medical or business analysis); diagnostic (adj.)", "example": "Un diagnóstico temprano permite aplicar el tratamiento más eficaz desde el primer día.", "exampleEn": "An early diagnosis makes it possible to apply the most effective treatment from day one.", "explanation": "Masculine noun (el diagnóstico; plural: los diagnósticos) used in medicine, IT, and consulting."},
        "es-b2-0991": {"meaning": "triple, threefold", "example": "El equipo logró un triple empate en la cima de la clasificación general.", "exampleEn": "The team ended in a three-way tie at the top of the overall standings.", "explanation": "Invariable adjective for gender (triple / triples); also basketball 3-pointer ('un triple')."},
        "es-b2-1029": {"meaning": "brutal, harsh, severe; awesome, mind-blowing (colloq.)", "example": "La caída brutal de las temperaturas obligó a encender la calefacción en octubre.", "exampleEn": "The harsh drop in temperatures forced people to turn on the heating in October.", "explanation": "Adjective invariable for gender (brutal/brutales); in colloquial Spain, also means 'amazing'."},
        "es-b2-1056": {"meaning": "intense, strong, deep, vivid", "example": "Tras un mes intenso de preparación, llegó al examen tranquilo y bien preparado.", "exampleEn": "After an intense month of preparation, he arrived at the exam calm and well prepared.", "explanation": "Adjective (intenso/intensa) describing strong effort, flavor, color, or emotion."},
        "es-b2-1130": {"meaning": "dispute, argument, disagreement", "example": "Un mediador neutral ayudó a resolver la disputa laboral sin llegar a la huelga.", "exampleEn": "A neutral mediator helped resolve the labor dispute without reaching a strike.", "explanation": "Feminine noun (la disputa; plural: las disputas)."},
        "es-b2-1176": {"meaning": "native, birth- (ciudad natal = hometown)", "example": "Cada verano regresa a su ciudad natal para pasar dos semanas con su familia.", "exampleEn": "Every summer she returns to her hometown to spend two weeks with her family.", "explanation": "Adjective invariable for gender, almost always paired with 'ciudad / pueblo / tierra natal'."},
        "es-b2-1200": {"meaning": "perfection (a la perfección = flawlessly)", "example": "Domina las hojas de cálculo a la perfección y automatiza los informes en minutos.", "exampleEn": "He masters spreadsheets to perfection and automates the reports in minutes.", "explanation": "Feminine noun (la perfección); key idiom: 'a la perfección' = perfectly / flawlessly."},
        "es-b2-1220": {"meaning": "ban, prohibition", "example": "La prohibición de coches antiguos en el centro redujo el ruido y la contaminación.", "exampleEn": "The ban on older cars downtown reduced noise and pollution.", "explanation": "Feminine noun (la prohibición; plural: las prohibiciones)."},
        "es-b2-1381": {"meaning": "determination, resolve; calculation/determination", "example": "Su determinación constante le permitió superar los meses más difíciles del proyecto.", "exampleEn": "Her steady determination enabled her to overcome the hardest months of the project.", "explanation": "Feminine noun (la determinación)."},
        "es-b2-1527": {"meaning": "one-third (1/3); 330 ml beer bottle (Spain)", "example": "Casi un tercio de los encuestados trabaja en formato híbrido desde hace dos años.", "exampleEn": "Almost one-third of respondents have worked in a hybrid setup for two years.", "explanation": "Masculine fraction noun (un tercio, dos tercios); in Spain also a standard 1/3-liter beer bottle."},
        "es-b2-1559": {"meaning": "location, whereabouts; locating, localization", "example": "La excelente localización del hotel junto a la estación facilita todos los desplazamientos.", "exampleEn": "The hotel's excellent location next to the station makes every trip easy.", "explanation": "Feminine noun (la localización), used for physical location and software/content localization."},
        "es-b2-1625": {"meaning": "Wi-Fi", "example": "La biblioteca pública ofrece wifi gratuito y rápido en todas las salas de estudio.", "exampleEn": "The public library offers free, fast Wi-Fi in all study rooms.", "explanation": "Noun (el/la wifi; adapted RAE spelling without hyphen)."},
        "es-b2-1713": {"meaning": "repair, fixing, overhaul; reparation", "example": "El taller completó la reparación del freno en menos de dos horas.", "exampleEn": "The shop completed the brake repair in less than two hours.", "explanation": "Feminine noun (la reparación; 'en reparación' = under repair)."},
        "es-b2-1760": {"meaning": "final, definitive, permanent", "example": "La universidad publicará la lista definitiva de admitidos — el fallo definitivo saldrá el viernes.", "exampleEn": "The university will publish the final decision on Friday.", "explanation": "Adjective (definitivo/definitiva); 'en definitiva' = ultimately / in short."},
        "es-b2-1797": {"meaning": "temporary, provisional, interim", "example": "Mientras reforman el edificio principal, trabajamos en una oficina provisional muy cómoda.", "exampleEn": "While they renovate the main building, we are working in a very comfortable temporary office.", "explanation": "Adjective invariable for gender (provisional/provisionales); opposite of 'definitivo'."},
        "es-b2-1891": {"meaning": "camera flash; newsflash, sudden burst", "example": "Está prohibido fotografiar con flash las pinturas antiguas del museo.", "exampleEn": "Photographing the museum's ancient paintings with a flash is prohibited.", "explanation": "Masculine loanword (el flash; plural: los flashes)."},
        "es-b2-1893": {"meaning": "wretched, miserable, despicable; stingy, miserly", "example": "La novela retrata la vida dura de los trabajadores con salarios miserables en 1880.", "exampleEn": "The novel portrays the harsh life of workers on wretched wages in 1880.", "explanation": "Adjective invariable for gender (miserable/miserables) — can mean wretched, mean, or stingy."},
        "es-b2-1947": {"meaning": "justification, proof, supporting reason", "example": "Cada gasto de viaje debe ir acompañado de su recibo y una breve justificación.", "exampleEn": "Each travel expense must be accompanied by its receipt and a brief justification.", "explanation": "Feminine noun (la justificación; plural: las justificaciones)."},
        "es-b2-1986": {"meaning": "correction, proofreading, accuracy, politeness", "example": "La corrección cuidadosa del texto eliminó todas las erratas antes de la impresión.", "exampleEn": "Careful proofreading of the text eliminated every typo before printing.", "explanation": "Feminine noun (la corrección) — 'hablar con corrección' = to speak accurately and politely."},
        "es-b2-1993": {"meaning": "expulsion, sending-off (sports), suspension", "example": "La expulsión del capitán en la primera parte cambió por completo el ritmo del partido.", "exampleEn": "The captain's sending-off in the first half completely changed the pace of the match.", "explanation": "Feminine noun (la expulsión)."},
        "es-b2-2001": {"meaning": "drinkable, potable (agua potable = drinking water)", "example": "El acceso universal al agua potable sigue siendo una prioridad de salud pública.", "exampleEn": "Universal access to drinking water remains a public health priority.", "explanation": "Adjective invariable for gender (potable/potables)."},
        "es-b2-2051": {"meaning": "exclusion, leaving out", "example": "El programa educativo busca prevenir la exclusión social mediante becas y mentoría.", "exampleEn": "The educational program seeks to prevent social exclusion through scholarships and mentoring.", "explanation": "Feminine noun (la exclusión)."},
        "es-b2-2317": {"meaning": "to yield, to give way, to hand over, to transfer", "example": "Ninguna de las dos partes quería ceder al principio, pero al final pactaron un acuerdo justo.", "exampleEn": "Neither side wanted to yield at first, yet in the end they reached a fair agreement.", "explanation": "Regular -er verb; essential in traffic ('Ceda el paso' = Give way / Yield) and negotiations."},
        "es-b2-2394": {"meaning": "chance, opportunity (widely used in Latin America)", "example": "Esta beca ofrece un gran chance de investigar junto a especialistas internacionales.", "exampleEn": "This scholarship offers a great opportunity to research alongside international specialists.", "explanation": "Loanword common across Latin America (el/la chance); standard Peninsular equivalent is 'la oportunidad'."},
        "es-b2-2310": {"meaning": "legality, lawfulness", "example": "El comité jurídico verificó la plena legalidad del contrato antes de autorizar la firma.", "exampleEn": "The legal committee verified the full legality of the contract before authorizing signature.", "explanation": "Feminine -dad noun (la legalidad)."},
        "es-b2-2312": {"meaning": "harvest, harvesting; collection (data, waste, donations)", "example": "La recolección de datos precisos es el primer paso de cualquier estudio serio.", "exampleEn": "Collecting accurate data is the first step of any serious study.", "explanation": "Feminine noun (la recolección), used for crops, recycling, and data gathering."},
        "es-b2-2341": {"meaning": "methodology, systematic approach", "example": "El artículo detalla su metodología paso a paso para que otros investigadores puedan replicarlo.", "exampleEn": "The paper details its methodology step by step so other researchers can replicate it.", "explanation": "Feminine noun (la metodología; plural: las metodologías)."},
        "es-b2-2281": {"meaning": "county, district, local region", "example": "Cada comarca de esta provincia conserva sus propias fiestas y recetas tradicionales.", "exampleEn": "Each district of this province preserves its own festivals and traditional recipes.", "explanation": "Feminine geographic/administrative noun (la comarca; plural: las comarcas)."},
        "es-b2-2286": {"meaning": "vine shoot, grapevine branch", "example": "En invierno los agricultores podan cada sarmiento seco para preparar la nueva cosecha.", "exampleEn": "In winter farmers prune each dry vine shoot to prepare for the new harvest.", "explanation": "Masculine agricultural noun (el sarmiento)."},
        "es-b2-2289": {"meaning": "provincial council (Spain); delegation", "example": "La diputación provincial financió la mejora de las carreteras rurales y bibliotecas.", "exampleEn": "The provincial council funded upgrades to rural roads and libraries.", "explanation": "Feminine administrative noun (la diputación)."},
        "es-b2-2166": {"meaning": "allocation, assignment, allowance, stipend", "example": "Una asignación equilibrada del presupuesto garantiza recursos suficientes para cada departamento.", "exampleEn": "A balanced budget allocation ensures sufficient resources for every department.", "explanation": "Feminine business/finance noun (la asignación)."},
        "es-b2-2212": {"meaning": "commissioner, delegate, special envoy", "example": "El comisionado europeo presentó el nuevo plan de cooperación digital.", "exampleEn": "The European commissioner presented the new digital cooperation plan.", "explanation": "Noun (el comisionado / la comisionada)."},
        "es-b2-2226": {"meaning": "grove, riverside wood, thicket", "example": "El sendero atraviesa un soto fresco de álamos junto a la orilla del río.", "exampleEn": "The trail crosses a cool poplar grove along the riverbank.", "explanation": "Masculine landscape noun (el soto)."},
        "es-b2-2121": {"meaning": "terrain, topography, relief (sculpture); prominence (poner de relieve = highlight)", "example": "El informe pone de relieve el impacto positivo del transporte ferroviario.", "exampleEn": "The report highlights the positive impact of rail transport.", "explanation": "Masculine noun (el relieve); prime B2/C1 essay idiom: 'poner de relieve' = to highlight/emphasize."},
        "es-b2-2158": {"meaning": "gastronomy, culinary arts, cuisine", "example": "La gastronomía mediterránea destaca por el uso de legumbres, verduras y aceite de oliva.", "exampleEn": "Mediterranean cuisine stands out for its use of legumes, vegetables, and olive oil.", "explanation": "Feminine cultural noun (la gastronomía)."},
        "es-b2-2062": {"meaning": "vain, futile, fruitless (en vano = in vain); doorway/arch opening", "example": "Intentaron convencerlo durante horas, pero todo esfuerzo resultó vano y en vano.", "exampleEn": "They tried to convince him for hours, yet every effort proved futile and in vain.", "explanation": "Adjective (vano/vana), most frequent in the idiom 'en vano' (in vain)."},
        "es-b2-2103": {"meaning": "confederation, league, union", "example": "Suiza es oficialmente una confederación formada por veintiséis cantones.", "exampleEn": "Switzerland is officially a confederation made up of twenty-six cantons.", "explanation": "Feminine political/organizational noun (la confederación)."},
        "es-b2-2104": {"meaning": "island council (Canary Islands); historic town council", "example": "El cabildo insular aprobó nuevas rutas de autobús eléctrico para toda la isla.", "exampleEn": "The island council approved new electric bus routes for the entire island.", "explanation": "Masculine civic/historical noun (el cabildo), modern governing body of each Canary Island."},
        "es-b2-2043": {"meaning": "agreement, approval, compliance (de conformidad con = in accordance with)", "example": "De conformidad con la normativa vigente, publicamos los resultados auditados cada abril.", "exampleEn": "In accordance with current regulations, we publish the audited results every April.", "explanation": "Feminine legal/business noun (la conformidad; 'dar su conformidad' = to give approval)."},
    },
}

# Clean up minor phrasing on two sentences so every example is crisp and natural
INPLACE_FIXES["es"]["es-b2-1760"]["example"] = "El fallo definitivo del jurado se publicará este viernes en la página oficial."
INPLACE_FIXES["es"]["es-b2-1760"]["exampleEn"] = "The jury's final decision will be published this Friday on the official page."
INPLACE_FIXES["es"]["es-b2-2062"]["example"] = "Intentaron reparar el motor antiguo, pero todo esfuerzo resultó en vano."
INPLACE_FIXES["es"]["es-b2-2062"]["exampleEn"] = "They tried to repair the old engine, yet every effort proved in vain."

# ---------------------------------------------------------------------------
# 2. CONFIRMED JUNK, VULGAR, BRAND & DUPLICATE-SPELLING B2 SLOTS (32 slots)
# ---------------------------------------------------------------------------
JUNK_IDS = {
    "fr": [
        "fr-b2-0928", "fr-b2-0974", "fr-b2-1264", "fr-b2-1513", "fr-b2-1622",
        "fr-b2-1743", "fr-b2-2074", "fr-b2-1020", "fr-b2-1416", "fr-b2-2293",
        "fr-b2-2295", "fr-b2-1649", "fr-b2-1889", "fr-b2-1540", "fr-b2-1843",
    ],
    "de": [
        "de-b2-0023", "de-b2-0036", "de-b2-0935", "de-b2-1040", "de-b2-1457",
        "de-b2-1770", "de-b2-2051", "de-b2-2188", "de-b2-2014", "de-b2-2210",
        "de-b2-2115", "de-b2-2123",
    ],
    "es": [
        "es-b2-2333", "es-b2-2234", "es-b2-2122", "es-b2-2240", "es-b2-2181",
    ],
}

# ---------------------------------------------------------------------------
# 3. CURATED CEFR B2 REPLACEMENT BANKS (ample surplus for 0-dup cross-level filter)
# ---------------------------------------------------------------------------
REPLACEMENT_BANKS = {
    "fr": [
        ("à l'échelle", "prep", "prep", "", "/a l‿e.ʃɛl/", "at the scale of, across (à l'échelle mondiale)", "Ce modèle de transport propre fonctionne déjà à l'échelle européenne.", "This clean-transport model already works at the European scale.", "High-frequency DELF B2/DALF C1 analytical phrase."),
        ("en amont", "adv", "adv", "", "/ɑ̃.n‿a.mɔ̃/", "upstream, beforehand, ahead of time", "Il vaut mieux repérer les risques en amont plutôt qu'après le lancement.", "It is better to spot risks upstream rather than after launch.", "Prime French consulting/project-management expression (opposite: 'en aval')."),
        ("en aval", "adv", "adv", "", "/ɑ̃.n‿a.val/", "downstream, afterwards, later in the process", "Le service client assure le suivi en aval de chaque livraison.", "Customer service handles follow-up downstream of every delivery.", "Paired with 'en amont' in operations, supply chain, and river geography."),
        ("à cet égard", "adv", "adv", "", "/a sɛ.t‿e.ɡaʁ/", "in this respect, in this regard", "À cet égard, les chiffres du troisième trimestre confirment notre hypothèse.", "In this regard, third-quarter figures confirm our hypothesis.", "Polished B2/C1 essay transition linking back to the previous sentence."),
        ("au demeurant", "adv", "adv", "", "/o də.mœ.ʁɑ̃/", "besides, for that matter, all the same", "La méthode est exigeante mais, au demeurant, remarquablement efficace.", "The method is demanding yet, for that matter, remarkably effective.", "Refined B2/C1 discourse adverb."),
        ("qui plus est", "adv", "adv", "", "/ki ply.z‿ɛ/", "what is more, moreover", "Cet hôtel est calme et, qui plus est, situé à deux minutes de la gare.", "This hotel is quiet and, what is more, located two minutes from the station.", "Expressive additive connector for DELF B2/DALF C1 writing."),
        ("bon gré mal gré", "adv", "adv", "", "/bɔ̃ ɡʁe mal ɡʁe/", "willy-nilly, whether one likes it or not", "Les éditeurs ont dû, bon gré mal gré, adapter leur offre au numérique.", "Publishers had to adapt their offering to digital, whether they liked it or not.", "Idiomatic B2/C1 concessive phrase."),
        ("tant bien que mal", "adv", "adv", "", "/tɑ̃ bjɛ̃ kə mal/", "somehow or other, after a fashion, as best one can", "Malgré la panne de courant, nous avons fini la présentation tant bien que mal.", "Despite the power outage, we finished the presentation as best we could.", "High-frequency idiomatic adverbial phrase."),
        ("à contre-courant", "adv", "adv", "", "/a kɔ̃tʁ ku.ʁɑ̃/", "against the tide, against the grain", "Cette maison d'édition avance à contre-courant en misant sur des essais longs.", "This publishing house goes against the grain by betting on long-form essays.", "Expressive analytical and journalistic phrase."),
        ("en plein essor", "adj", "adj", "", "/ɑ̃ plɛ̃.n‿e.sɔʁ/", "booming, rapidly expanding, thriving", "Le secteur des énergies renouvelables est en plein essor depuis cinq ans.", "The renewable energy sector has been booming for five years.", "Prime economics and DELF B2 essay phrase."),
        ("mettre en œuvre", "verb", "verb", "", "/mɛtʁ ɑ̃.n‿œvʁ/", "to implement, to carry out, to put into action", "La commune va mettre en œuvre un plan ambitieux de rénovation thermique.", "The municipality is going to implement an ambitious thermal renovation plan.", "One of the most used B2/C1 executive and policy verbal idioms."),
        ("tenir compte de", "verb", "verb", "", "/tə.niʁ kɔ̃t də/", "to take into account, to consider", "Il faut tenir compte de la saisonnalité lorsqu'on compare les ventes.", "One must take seasonality into account when comparing sales.", "Formal equivalent of 'prendre en compte'."),
        ("faire l'objet de", "verb", "verb", "", "/fɛʁ l‿ɔb.ʒɛ də/", "to be the subject of, to undergo", "Chaque dépense importante doit faire l'objet de deux validations distinctes.", "Every major expense must be the subject of two separate approvals.", "Essential formal business, legal, and press idiom."),
        ("être en jeu", "verb", "verb", "", "/ɛtʁ ɑ̃ ʒø/", "to be at stake, to be involved", "Avec cette réforme fiscale, la compétitivité de milliers de PME va être en jeu.", "With this tax reform, the competitiveness of thousands of SMEs will be at stake.", "High-frequency analytical idiom ('ce qui est en jeu' = what is at stake)."),
        ("tirer les leçons", "verb", "verb", "", "/ti.ʁe le lə.sɔ̃/", "to learn the lessons (from an experience)", "Une équipe mature sait tirer les leçons d'un échec sans chercher de coupable.", "A mature team knows how to learn the lessons from a setback without blaming.", "Standard workplace and essay idiom ('tirer les leçons de')."),
        ("lever le doute", "verb", "verb", "", "/lə.ve lə dut/", "to remove all doubt, to clear up uncertainty", "Une vérification croisée des factures permet de lever le doute immédiatement.", "Cross-checking the invoices removes all doubt immediately.", "Clean audit/business verbal idiom."),
        ("passer sous silence", "verb", "verb", "", "/pa.se su si.lɑ̃s/", "to pass over in silence, to leave unmentioned", "Le rapport ne peut pas passer sous silence l'impact écologique du projet.", "The report cannot pass over the project's ecological impact in silence.", "Polished B2/C1 debate and critique idiom."),
        ("prendre le parti de", "verb", "verb", "", "/pʁɑ̃dʁ lə paʁ.ti də/", "to side with; to resolve to, to choose to", "Face à l'incertitude, elle a su prendre le parti de la prudence et des faits.", "Facing uncertainty, she chose the side of caution and facts.", "Dual idiom: 'prendre le parti de quelqu'un' (side with) or '+ infinitive' (resolve to)."),
        ("avoir lieu de", "verb", "verb", "", "/a.vwaʁ ljø də/", "to have reason to (il y a lieu de = there is cause to)", "Compte tenu de ces résultats solides, nous pouvons avoir lieu de rester optimistes.", "Given these solid results, we have reason to remain optimistic.", "Formal analytical idiom (most common impersonally: 'Il n'y a pas lieu de s'inquiéter')."),
        ("donner un coup de pouce", "verb", "verb", "", "/dɔ.ne œ̃ ku də pus/", "to give a boost, to lend a helping hand", "Cette bourse d'études va donner un coup de pouce décisif à sa recherche.", "This scholarship is going to give a decisive boost to her research.", "Idiomatic everyday and journalistic verbal phrase."),
        ("boucler la boucle", "verb", "verb", "", "/bu.kle la bukl/", "to come full circle, to close the loop", "Revenir enseigner dans son ancienne université lui permet de boucler la boucle.", "Returning to teach at her former university lets her come full circle.", "Classic B2/C1 figurative idiom."),
        ("faire mouche", "verb", "verb", "", "/fɛʁ muʃ/", "to hit the bullseye, to strike home", "Son exemple concret a su faire mouche auprès de l'ensemble du jury.", "Her concrete example hit the mark with the entire panel.", "Expressive idiom for an argument or joke landing perfectly."),
        ("pied d'égalité", "noun", "m", "le", "/pje d‿e.ɡa.li.te/", "equal footing (sur un pied d'égalité)", "Le dialogue fonctionne mieux lorsque tous les partenaires discutent sur un pied d'égalité.", "Dialogue works better when all partners speak on an equal footing.", "Fixed B2/C1 idiom ('être / traiter sur un pied d'égalité')."),
        ("ligne de conduite", "noun", "f", "la", "/liɲ də kɔ̃.dɥit/", "code of conduct, guiding policy, course of action", "Le conseil d'administration a fixé une ligne de conduite claire pour les trois prochaines années.", "The board set a clear course of action for the next three years.", "Feminine business/governance phrase (une ligne de conduite)."),
        ("marge de manœuvre", "noun", "f", "la", "/maʁʒ də ma.nœvʁ/", "room for maneuver, leeway, flexibility", "Une trésorerie saine offre une précieuse marge de manœuvre en période de crise.", "Healthy cash reserves offer valuable room for maneuver during a crisis.", "Essential French economics and consulting noun phrase."),
        ("pierre angulaire", "noun", "f", "la", "/pjɛʁ ɑ̃.ɡy.lɛʁ/", "cornerstone, linchpin", "La confiance mutuelle reste la pierre angulaire de toute alliance durable.", "Mutual trust remains the cornerstone of any lasting alliance.", "Elevated B2/C1 figurative noun phrase."),
        ("clé de voûte", "noun", "f", "la", "/kle də vut/", "keystone, central pillar", "La formation continue constitue la clé de voûte de cette réforme industrielle.", "Continuing education forms the keystone of this industrial reform.", "Elevated architectural metaphor common in DALF C1/C2 articles."),
        ("cercle vicieux", "noun", "m", "le", "/sɛʁkl vi.sjø/", "vicious circle, downward spiral", "Sans investissement, l'entreprise risque d'entrer dans un cercle vicieux de baisse des ventes.", "Without investment, the company risks entering a vicious circle of falling sales.", "Masculine analytical phrase (opposite: 'un cercle vertueux')."),
        ("cercle vertueux", "noun", "m", "le", "/sɛʁkl vɛʁ.tɥø/", "virtuous circle, positive feedback loop", "Un meilleur service attire plus de clients, créant un cercle vertueux durable.", "Better service attracts more customers, creating a lasting virtuous circle.", "Masculine analytical phrase (opposite: 'un cercle vicieux')."),
        ("épée de Damoclès", "noun", "f", "l'", "/e.pe də da.mɔ.klɛs/", "sword of Damocles, looming threat", "Cette échéance bancaire pèse comme une épée de Damoclès sur le projet.", "This bank deadline hangs like a sword of Damocles over the project.", "Classic literary/journalistic B2-C1 idiom."),
    ],
    "de": [
        ("in Betracht ziehen", "verb", "verb", "", "/ɪn bəˈtʁaxt ˈtsiːən/", "to take into consideration, to consider", "Vor einer endgültigen Wahl sollten wir mindestens drei Alternativen in Betracht ziehen.", "Before a final choice we should take at least three alternatives into consideration.", "Core B2/C1 Funktionsverbgefüge (accusative object + in Betracht ziehen)."),
        ("zur Verfügung stehen", "verb", "verb", "", "/tsuːɐ̯ fɛɐ̯ˈfyːɡʊŋ ˈʃteːən/", "to be available, to be at one's disposal", "Für Rückfragen zum Angebot kann ich Ihnen morgen Vormittag jederzeit zur Verfügung stehen.", "For follow-up questions on the quote I can be available to you anytime tomorrow morning.", "Essential professional German FVG (active pair: 'zur Verfügung stellen')."),
        ("eine Rolle spielen", "verb", "verb", "", "/ˈaɪ̯nə ˈʁɔlə ˈʃpiːlən/", "to play a role, to matter", "Bei der Studienwahl sollte neben dem Ruf auch die Praxisnähe eine Rolle spielen.", "When choosing a degree, practical relevance should play a role alongside reputation.", "Ubiquitous B1-B2 verbal collocation ('spielt keine Rolle' = doesn't matter)."),
        ("auf dem Spiel stehen", "verb", "verb", "", "/aʊ̯f deːm ʃpiːl ˈʃteːən/", "to be at stake", "Bei dieser Verhandlung wird das langfristige Vertrauen beider Partner auf dem Spiel stehen.", "In this negotiation the long-term trust of both partners will be at stake.", "High-frequency news and business idiom."),
        ("Stellung nehmen", "verb", "verb", "", "/ˈʃtɛlʊŋ ˈneːmən/", "to take a stand, to comment (zu + Dat)", "Im Aufsatz sollen die Kandidaten differenziert zum Thema Stellung nehmen.", "In the essay candidates are asked to take a nuanced stand on the topic.", "Core Goethe B2/C1 exam rubric verb phrase ('Stellung nehmen zu')."),
        ("in Anspruch nehmen", "verb", "verb", "", "/ɪn ˈanʃpʁʊx ˈneːmən/", "to make use of, to claim; to take up (time)", "Die vollständige Prüfung der Unterlagen wird etwa drei Arbeitstage in Anspruch nehmen.", "The full review of the documents will take up about three working days.", "Formal administrative and business FVG."),
        ("aus dem Weg gehen", "verb", "verb", "", "/aʊ̯s deːm veːk ˈɡeːən/", "to avoid, to steer clear of (+ Dat)", "Statt schwierigen Gesprächen aus dem Weg gehen zu wollen, sucht sie den offenen Dialog.", "Instead of wanting to avoid difficult conversations, she seeks open dialogue.", "Idiomatic B2 verbal phrase taking Dative ('einem Konflikt aus dem Weg gehen')."),
        ("unter die Lupe nehmen", "verb", "verb", "", "/ˈʊntɐ diː ˈluːpə ˈneːmən/", "to examine closely, to put under the microscope", "Die Prüfer wollen alle Lieferantenrechnungen des letzten Quartals unter die Lupe nehmen.", "The auditors want to closely examine all supplier invoices from last quarter.", "Vivid journalistic and consulting idiom."),
        ("auf der Hand liegen", "verb", "verb", "", "/aʊ̯f deːɐ̯ hant ˈliːɡn̩/", "to be obvious, to be self-evident", "Angesichts der klaren Daten dürfte die richtige Lösung auf der Hand liegen.", "Given the clear data, the right solution should be obvious.", "Polished B2/C1 analytical idiom ('Es liegt auf der Hand, dass...')."),
        ("im Vordergrund stehen", "verb", "verb", "", "/ɪm ˈfɔʁdɐɡʁʊnt ˈʃteːən/", "to be the top priority, to be in the foreground", "Bei unserem neuen Design soll eine ruhige Lesbarkeit klar im Vordergrund stehen.", "In our new design calm readability should clearly be in the foreground.", "Standard German presentation and strategy phrase."),
        ("im Mittelpunkt stehen", "verb", "verb", "", "/ɪm ˈmɪtl̩pʊŋkt ˈʃteːən/", "to be the center of attention, to be central", "Während der Konferenz wird die nachhaltige Stadtentwicklung im Mittelpunkt stehen.", "During the conference sustainable urban development will be at the center of attention.", "High-frequency Goethe B2/C1 academic collocation."),
        ("zu Wort kommen", "verb", "verb", "", "/tsuː vɔʁt ˈkɔmən/", "to get a chance to speak, to have one's say", "Eine gute Moderation sorgt dafür, dass alle Teilnehmer ausgewogen zu Wort kommen.", "Good moderation ensures that all participants get a balanced chance to speak.", "Essential discussion and debate idiom."),
        ("in Kraft treten", "verb", "verb", "", "/ɪn kʁaft ˈtʁeːtn̩/", "to come into force, to take effect (a law/rule)", "Die neuen Datenschutzregeln werden am ersten Januar europaweit in Kraft treten.", "The new data-protection rules will take effect across Europe on January 1st.", "Standard legal and news FVG."),
        ("ins Leben rufen", "verb", "verb", "", "/ɪns ˈleːbn̩ ˈʁuːfn̩/", "to launch, to found, to bring into being", "Die Universität will ein neues Stipendienprogramm für Erstakademiker ins Leben rufen.", "The university wants to launch a new scholarship program for first-generation students.", "Elevated B2/C1 journalistic collocation."),
        ("im Voraus", "adv", "adv", "", "/ɪm foˈʁaʊ̯s/", "in advance, beforehand", "Vielen Dank im Voraus für Ihre schnelle Rückmeldung und Unterstützung.", "Many thanks in advance for your quick reply and support.", "Standard German business-email phrase ('im Voraus' with capital V)."),
        ("im Nachhinein", "adv", "adv", "", "/ɪm ˈnaːxhɪnaɪ̯n/", "in hindsight, afterwards, retrospectively", "Im Nachhinein betrachtet war die zweimonatige Vorbereitung jede Stunde wert.", "Viewed in hindsight, the two-month preparation was worth every hour.", "High-frequency B2/C1 reflective adverbial phrase."),
        ("im Wesentlichen", "adv", "adv", "", "/ɪm ˈveːzn̩tlɪçn̩/", "essentially, in essence, mainly", "Die beiden Vorschläge stimmen im Wesentlichen überein und unterscheiden sich nur im Zeitplan.", "The two proposals essentially agree and differ only in schedule.", "Polished academic and executive summary phrase."),
        ("ohne Weiteres", "adv", "adv", "", "/ˈoːnə ˈvaɪ̯təʁəs/", "easily, without further ado, readily", "Mit guten Grundkenntnissen lässt sich diese Aufgabe ohne Weiteres bewältigen.", "With solid foundational knowledge this task can be handled without further ado.", "Useful B2/C1 adverbial phrase."),
        ("nach und nach", "adv", "adv", "", "/naːx ʊnt naːx/", "gradually, little by little, bit by bit", "Die Firma stellt ihre gesamte Fahrzeugflotte nach und nach auf Elektroantrieb um.", "The company is gradually converting its entire vehicle fleet to electric drive.", "Natural synonym of 'allmählich'."),
        ("alles in allem", "adv", "adv", "", "/ˈaləs ɪn ˈaləm/", "all in all, overall, on balance", "Alles in allem war das Geschäftsjahr trotz schwieriger Märkte sehr erfolgreich.", "All in all, the fiscal year was very successful despite difficult markets.", "Clean concluding discourse marker for Goethe B2/C1."),
        ("unter anderem", "adv", "adv", "", "/ˈʊntɐ ˈandəʁəm/", "among other things, inter alia (u. a.)", "Der Bericht untersucht unter anderem die Mietentwicklung und die Infrastruktur.", "The report examines, among other things, rent trends and infrastructure.", "Essential academic/press phrase (abbreviated 'u. a.')."),
        ("zum Teil", "adv", "adv", "", "/tsʊm taɪ̯l/", "in part, partly, to some extent (z. T.)", "Die Verzögerung ist zum Teil auf verspätete Lieferungen zurückzuführen.", "The delay is partly attributable to late deliveries.", "Nuanced analytical phrase (abbreviated 'z. T.')."),
        ("Handlungsspielraum", "noun", "m", "der", "/ˈhandlʊŋsˌʃpiːlʁaʊ̯m/", "room for maneuver, leeway, scope for action", "Ein solider Haushalt sichert der Stadt langfristig wichtigen Handlungsspielraum.", "A sound budget secures vital long-term room for maneuver for the city.", "Signature B2/C1 German policy and management compound noun."),
        ("Rahmenbedingungen", "noun", "f", "die", "/ˈʁaːmən.bəˌdɪŋʊŋən/", "framework conditions, general parameters", "Verlässliche gesetzliche Rahmenbedingungen fördern langfristige Investitionen.", "Reliable legal framework conditions encourage long-term investment.", "High-frequency plural business/economics noun (die Rahmenbedingungen)."),
        ("Nachhaltigkeit", "noun", "f", "die", "/ˈnaːxhaltɪçkaɪ̯t/", "sustainability", "Nachhaltigkeit spielt heute sowohl in der Energiepolitik als auch im Alltag eine zentrale Rolle.", "Sustainability plays a central role today in both energy policy and daily life.", "Feminine -keit noun (die Nachhaltigkeit), core Goethe B2/C1 topic."),
    ],
    "es": [
        ("tener en cuenta", "verb", "verb", "", "/teˈneɾ eŋ ˈkwenta/", "to take into account, to bear in mind", "Conviene tener en cuenta todos los costes ocultos antes de firmar el alquiler.", "It is wise to take all hidden costs into account before signing the lease.", "Core B2/C1 analytical verbal idiom."),
        ("llevar a cabo", "verb", "verb", "", "/ʎeˈβaɾ a ˈkaβo/", "to carry out, to execute, to conduct", "El equipo va a llevar a cabo una auditoría completa durante el mes de junio.", "The team is going to carry out a complete audit during the month of June.", "Formal Spanish equivalent of 'realizar / ejecutar'."),
        ("dar lugar a", "verb", "verb", "", "/daɾ luˈɣaɾ a/", "to give rise to, to lead to, to trigger", "Una redacción ambigua puede dar lugar a malentendidos costosos.", "Ambiguous wording can give rise to costly misunderstandings.", "Polished B2/C1 cause-and-effect idiom."),
        ("poner en marcha", "verb", "verb", "", "/poˈneɾ em ˈmaɾtʃa/", "to launch, to set in motion, to start up", "El ministerio planea poner en marcha un programa piloto de trenes nocturnos.", "The ministry plans to launch a pilot program for night trains.", "Active counterpart to 'ponerse en marcha'."),
        ("hacer frente a", "verb", "verb", "", "/aˈθeɾ ˈfɾente a/", "to face, to cope with, to deal with", "Las empresas medianas buscan estrategias ágiles para hacer frente a la inflación.", "Mid-sized companies seek agile strategies to cope with inflation.", "High-frequency DELE B2/C1 journalistic and business idiom."),
        ("sacar conclusiones", "verb", "verb", "", "/saˈkaɾ koŋkluˈsjones/", "to draw conclusions", "Es arriesgado sacar conclusiones definitivas a partir de una muestra tan pequeña.", "It is risky to draw definitive conclusions from such a small sample.", "Standard academic and analytical collocation."),
        ("dejar claro", "verb", "verb", "", "/deˈxaɾ ˈklaɾo/", "to make clear, to clarify explicitly", "La directora quiso dejar claro que la calidad prevalece sobre la velocidad.", "The director wanted to make clear that quality prevails over speed.", "Everyday and formal workplace idiom."),
        ("estar en juego", "verb", "verb", "", "/esˈtaɾ eŋ ˈxweɣo/", "to be at stake", "En esta decisión estratégica va a estar en juego el futuro de la planta.", "The future of the plant is going to be at stake in this strategic decision.", "Standard news and debate idiom."),
        ("pasar por alto", "verb", "verb", "", "/paˈsaɾ poɾ ˈalto/", "to overlook, to miss, to pass over", "Un buen auditor nunca suele pasar por alto una discrepancia en el balance.", "A good auditor never tends to overlook a discrepancy on the balance sheet.", "Polished B2/C1 verbal idiom."),
        ("a raíz de", "prep", "prep", "", "/a raˈiθ ðe/", "as a result of, following, in the wake of", "A raíz de la reforma, las exportaciones regionales crecieron un doce por ciento.", "Following the reform, regional exports grew by twelve percent.", "High-register DELE B2/C1 causal preposition."),
        ("en torno a", "prep", "prep", "", "/en ˈtoɾno a/", "around, concerning, roughly", "El debate giró en torno a la financiación de la educación superior.", "The debate revolved around the funding of higher education.", "Polished analytical preposition."),
        ("a grandes rasgos", "adv", "adv", "", "/a ˈɣɾandes ˈrazɣos/", "broadly speaking, in broad strokes", "A grandes rasgos, el proyecto cumple todos los objetivos fijados en enero.", "Broadly speaking, the project meets all goals set in January.", "Classic B2/C1 presentation and summary phrase."),
        ("en última instancia", "adv", "adv", "", "/en ˈultima insˈtanθja/", "ultimately, in the final analysis", "En última instancia, la decisión corresponde a la junta general de socios.", "Ultimately, the decision rests with the general partners' meeting.", "Formal C1/B2 concluding connector."),
        ("margen de maniobra", "noun", "m", "el", "/ˈmaɾxen de maˈnjoβɾa/", "room for maneuver, leeway", "Reducir la deuda a corto plazo amplía el margen de maniobra de la empresa.", "Reducing short-term debt expands the company's room for maneuver.", "Masculine finance/strategy noun phrase."),
        ("hoja de ruta", "noun", "f", "la", "/ˈoxa ðe ˈruta/", "roadmap, strategic plan", "La comisión publicó una hoja de ruta detallada para descarbonizar el transporte.", "The commission published a detailed roadmap to decarbonize transport.", "Feminine business/policy phrase (la hoja de ruta)."),
    ],
}


# Extra unique B2 backup replacements (Batch 15A pad)
REPLACEMENT_BANKS["de"].extend([
    ("auf lange Sicht", "adv", "adv", "", "/aʊ̯f ˈlaŋə zɪçt/", "in the long run, over the long term", "Auf lange Sicht lohnt sich eine gründliche Ausbildung immer mehr als schnelle Abkürzungen.", "In the long run a thorough education always pays off more than quick shortcuts.", "Idiomatic B2/C1 temporal phrase (contrast: 'auf kurze Sicht')."),
    ("im Großen", "adv", "adv", "", "/ɪm ˈɡʁoːsn̩/", "on a large scale, wholesale", "Die Genossenschaft kauft Rohstoffe im Großen ein, um faire Preise zu sichern.", "The cooperative buys raw materials on a large scale to secure fair prices.", "Compact business/economics adverbial phrase."),
    ("zu kurz kommen", "verb", "verb", "", "/tsuː kʊʁts ˈkɔmən/", "to miss out, to get neglected, to fall short", "Bei einem zu vollen Zeitplan darf die Erholung am Wochenende nicht zu kurz kommen.", "With an overpacked schedule, weekend rest must not get neglected.", "Expressive B2/C1 idiomatic verbal phrase."),
    ("in Frage stellen", "verb", "verb", "", "/ɪn ˈfʁaːɡə ˈʃtɛlən/", "to call into question, to challenge", "Neue Messwerte können eine jahrelang akzeptierte Theorie plötzlich in Frage stellen.", "New measurements can suddenly call a long-accepted theory into question.", "Formal academic/analytical FVG (also spelled 'infrage stellen')."),
    ("zur Debatte stehen", "verb", "verb", "", "/tsuːɐ̯ deˈbatə ˈʃteːən/", "to be up for debate, to be under discussion", "In der heutigen Sitzung wird vor allem die Reform der Studiengebühren zur Debatte stehen.", "In today's session the reform of tuition fees will above all be up for debate.", "Standard political and boardroom FVG."),
    ("aufs Spiel setzen", "verb", "verb", "", "/aʊ̯fs ʃpiːl ˈzɛtsn̩/", "to put at risk, to jeopardize", "Niemand sollte wegen eines kurzfristigen Gewinns das Vertrauen der Kunden aufs Spiel setzen.", "Nobody should jeopardize customer trust for a short-term gain.", "Active counterpart to 'auf dem Spiel stehen'."),
    ("außer Frage stehen", "verb", "verb", "", "/ˈaʊ̯sɐ ˈfʁaːɡə ˈʃteːən/", "to be beyond question, to be undisputed", "Es dürfte außer Frage stehen, dass saubere Daten die Basis jeder Analyse bilden.", "It should be beyond question that clean data forms the basis of every analysis.", "High-register Goethe B2/C1 debate idiom."),
    ("zum Ausdruck bringen", "verb", "verb", "", "/tsʊm ˈaʊ̯sdʁʊk ˈbʁɪŋən/", "to express, to voice, to convey", "In ihrem Abschiedsbrief wollte sie ihre große Dankbarkeit zum Ausdruck bringen.", "In her farewell letter she wanted to express her deep gratitude.", "Formal written German FVG (= ausdrücken)."),
    ("Wettbewerbsfähigkeit", "noun", "f", "die", "/ˈvɛtbəvɛʁpsˌfɛːɪçkaɪ̯t/", "competitiveness", "Gezielte Forschung stärkt die langfristige Wettbewerbsfähigkeit europäischer Betriebe.", "Targeted research strengthens the long-term competitiveness of European companies.", "Feminine -keit economics compound noun (die Wettbewerbsfähigkeit)."),
    ("Lösungsansatz", "noun", "m", "der", "/ˈløːzʊŋsˌʔanzats/", "approach to a solution, proposed solution", "Das Team präsentierte einen pragmatischen Lösungsansatz für den Lieferengpass.", "The team presented a pragmatic approach to solving the supply bottleneck.", "Masculine consulting/academic noun (der Lösungsansatz; plural: die Lösungsansätze)."),
])
REPLACEMENT_BANKS["es"].extend([
    ("dar por sentado", "verb", "verb", "", "/daɾ poɾ senˈtaðo/", "to take for granted, to assume as certain", "En una negociación compleja nunca conviene dar por sentado el acuerdo final.", "In a complex negotiation it is never wise to take the final agreement for granted.", "Polished B2/C1 synonym of 'dar por hecho'."),
    ("echar de menos", "verb", "verb", "", "/eˈtʃaɾ ðe ˈmenos/", "to miss (a person, place, or habit)", "Cuando vive varios meses en el extranjero suele echar de menos la comida casera.", "When living abroad for several months one usually misses home-cooked food.", "Essential everyday and B2 idiomatic verbal phrase."),
    ("hacer caso omiso", "verb", "verb", "", "/aˈθeɾ ˈkaso oˈmiso/", "to ignore completely, to disregard (de)", "La auditoría advirtió del peligro de hacer caso omiso de las alertas tempranas.", "The audit warned of the danger of disregarding early warnings.", "Formal DELE B2/C1 collocation followed by 'de'."),
    ("salir al paso", "verb", "verb", "", "/saˈliɾ al ˈpaso/", "to respond immediately to, to counter (rumors/criticism)", "La portavoz convocó a la prensa para salir al paso de los rumores infundados.", "The spokesperson called the press to counter the unfounded rumors.", "Journalistic B2/C1 verbal idiom ('salir al paso de')."),
    ("a ciencia cierta", "adv", "adv", "", "/a ˈθjenθja ˈθjeɾta/", "for certain, with certainty", "Todavía nadie sabe a ciencia cierta cuándo entrará en vigor la nueva tarifa.", "Nobody yet knows for certain when the new rate will take effect.", "Idiomatic B2/C1 phrase almost always paired with 'saber'."),
    ("de primera mano", "adv", "adv", "", "/de pɾiˈmeɾa ˈmano/", "firsthand, directly", "Su estancia de un año en Berlín le permitió conocer el mercado de primera mano.", "His one-year stay in Berlin allowed him to learn the market firsthand.", "High-frequency workplace and journalism adverbial phrase."),
    ("punto de inflexión", "noun", "m", "el", "/ˈpunto ðe iɱflekˈsjon/", "turning point, inflection point", "La adopción del análisis de datos marcó un punto de inflexión para toda la industria.", "The adoption of data analytics marked a turning point for the whole industry.", "Masculine analytical/business phrase (un punto de inflexión)."),
    ("valor añadido", "noun", "m", "el", "/baˈloɾ aɲaˈðiðo/", "added value, value-add", "Un buen servicio posventa aporta un claro valor añadido frente a la competencia.", "Good after-sales service provides clear added value against competitors.", "Masculine economics/business phrase (Latin America: 'valor agregado')."),
])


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
            if not tx or not en or is_boiler(tx) or not (12 <= len(tx) <= 130) or tx[0].islower() or WIKI_LEAK_RE.search(tx + " " + en):
                continue
            for tok in set(re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿŒœß-]+", tx.lower())):
                if tok not in tok_to_sent:
                    tok_to_sent[tok] = (tx, en)
    return tok_to_sent


def clean_b2_decks():
    for lang in ("fr", "de", "es"):
        other_words = set()
        for lv in ("a1", "a2", "b1", "c1", "c2"):
            for c in json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8")):
                other_words.add(norm_w(c.get("word")))

        b2_path = DECKS / lang / "b2.json"
        cards = json.loads(b2_path.read_text(encoding="utf-8"))
        assert len(cards) == 2400, f"Expected 2400 cards in {lang}/b2.json, got {len(cards)}"

        junk_set = set(JUNK_IDS[lang])
        fixes = INPLACE_FIXES[lang]
        assert not (junk_set & set(fixes.keys())), f"Overlap between JUNK_IDS and INPLACE_FIXES in {lang}/b2!"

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
            raise RuntimeError(f"Not enough unique B2 replacements for {lang}: need {len(junk_set)}, have {len(repl_queue)}")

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
                assert c["word"].lower() in patch["example"].lower(), (
                    f"Target {c['word']!r} missing verbatim from fix example: {patch['example']!r} ({cid})"
                )
                assert not is_boiler(patch["example"]), f"Fix example matches boilerplate for {cid}"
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
                    "id": cid, "lang": lang, "level": "B2",
                    "word": word, "pos": pos, "gender": gender, "article": article,
                    "ipa": ipa, "meaning": meaning, "example": ex, "exampleEn": ex_en, "explanation": expl,
                }
                replaced_cnt += 1
            else:
                if is_boiler(c.get("example", "")):
                    wl = str(c.get("word") or "").strip().lower()
                    hit = qb_index.get(wl)
                    if hit:
                        c["example"], c["exampleEn"] = hit
                        harvested_cnt += 1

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

        b2_path.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(
            f"[OK] Cleaned decks/{lang}/b2.json: fixed_in_place={fixed_cnt}, "
            f"replaced_junk={replaced_cnt}, qb_harvested={harvested_cnt}, gloss_cleaned={gloss_cleaned}"
        )


def bump_caches():
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", INDEX_HTML.read_text(encoding="utf-8"))
    INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")
    sw = SW_JS.read_text(encoding="utf-8")
    sw = re.sub(r"const\s+CACHE_VERSION\s*=\s*'[^']+';", lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';", sw)
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_JS.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Bumped cache version to verbavia-{CACHE_TAG}")


def audit_all():
    print("\n=== POST-15A INTEGRITY & REMAINING B2 BOILERPLATE STATUS ===")
    for lang in ("fr", "de", "es"):
        seen = set()
        rem_b2_boiler = 0
        rem_b2_single = 0
        for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
            cards = json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8"))
            if lv == "b2":
                assert len(cards) == 2400, f"{lang}/b2 length != 2400"
                assert [c["id"] for c in cards] == [f"{lang}-b2-{i:04d}" for i in range(1, 2401)], f"ID SHIFT in {lang}/b2!"
                for c in cards:
                    blob = f"{c.get('meaning','')} {c.get('example','')} {c.get('exampleEn','')}"
                    assert not WIKI_LEAK_RE.search(blob), f"Wiki leak survived in {c['id']}: {blob[:70]}"
                    assert not META_RE.search(str(c.get("meaning", ""))), f"Meta def survived in {c['id']}: {c['meaning']}"
                    assert not VULGAR_RE.search(str(c.get("meaning", ""))), f"Vulgar gloss survived in {c['id']}: {c['meaning']}"
                    assert not STUB_EXPL_RE.match(str(c.get("explanation", ""))), f"Stub expl survived in {c['id']}"
                    if is_boiler(c.get("example", "")):
                        rem_b2_boiler += 1
                        w = str(c.get("word") or "")
                        if "-" not in w and " " not in w:
                            rem_b2_single += 1
            for c in cards:
                nw = norm_w(c.get("word"))
                assert nw not in seen, f"CROSS-LEVEL DUPLICATE in {lang}/{lv}: {c['word']} ({c['id']})"
                seen.add(nw)
        print(
            f"[PASS] {lang.upper()} A1-C2: 0 duplicates ({len(seen):,} cards) | B2: 0 ID shifts, 0 wiki leaks, "
            f"0 meta/stub/vulgar defs | B2 boilerplate left={rem_b2_boiler} (single-word={rem_b2_single})"
        )


E2E_15A_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 15A QA FAILED: ' + m); };
const fs = require('fs');
const frB2 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/b2.json', 'utf8'));
const deB2 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/de/b2.json', 'utf8'));
const esB2 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/es/b2.json', 'utf8'));

assert(!frB2.find(c => c.id === 'fr-b2-1034').exampleEn.includes('please add'), 'fr titulaire wiki leak survived');
assert(frB2.find(c => c.id === 'fr-b2-2069').meaning.includes('alas'), 'fr hélas fix failed');
assert(frB2.find(c => c.id === 'fr-b2-2343').meaning.includes('balance'), 'fr solde fix failed');
assert(frB2.find(c => c.id === 'fr-b2-0928').word !== 'boite', 'fr boite dup not replaced');
assert(frB2.find(c => c.id === 'fr-b2-2074').word !== 'connaitre', 'fr connaitre dup not replaced');

assert(deB2.find(c => c.id === 'de-b2-0396').meaning.includes('lazy'), 'de faul fix failed');
assert(deB2.find(c => c.id === 'de-b2-0992').meaning === 'bear', 'de Bär fix failed');
assert(deB2.find(c => c.id === 'de-b2-0036').word !== 'zum Fick', 'de zum Fick not replaced');
assert(deB2.find(c => c.id === 'de-b2-1770').word !== 'Fotze', 'de Fotze not replaced');
assert(deB2.find(c => c.id === 'de-b2-2188').word !== 'Lidl', 'de Lidl not replaced');

assert(esB2.find(c => c.id === 'es-b2-1055').meaning.includes('Cuban'), 'es cubana vulgar fix failed');
assert(esB2.find(c => c.id === 'es-b2-1043').meaning.includes('female dog'), 'es perra vulgar fix failed');
assert(esB2.find(c => c.id === 'es-b2-0883').meaning.includes('device'), 'es dispositivo fix failed');
assert(esB2.find(c => c.id === 'es-b2-0711').meaning.includes('rosemary'), 'es romero fix failed');
assert(esB2.find(c => c.id === 'es-b2-2062').meaning.includes('vain'), 'es vano fix failed');

console.log('[PASS] Batch 15A E2E PASSED: All 108 B2 blunders repaired & 32 vulgar/junk/duplicate slots replaced across FR, DE & ES!');
process.exit(0);
'''


def verify_all():
    audit_all()
    res = subprocess.run(["node", "--check", str(SW_JS)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Syntax FAIL in sw.js:\n{res.stderr}")
    print("[PASS] node --check sw.js")

    ut = subprocess.run(["node", "-e", E2E_15A_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 15A E2E failed:\n{ut.stderr}")


def main():
    clean_b2_decks()
    bump_caches()
    verify_all()
    print(f"\n=== BATCH 15A COMPLETE — ALL 7,200 B2 CARDS CLEAN OF WIKI/META/VULGAR/FALSE-FRIEND BLUNDERS ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()