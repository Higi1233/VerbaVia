#!/usr/bin/env python3
r"""
VerbaVia Batch 12C-2: Zero-Boilerplate B1 Sweep for French (237 cards)
- Repairs 176 valid French B1 compounds in-place with handcrafted natural sentences & fixed senses
  (fixing hors-d'œuvre, bac, maison mère, tue-l'amour, etc.).
- Replaces 61 junk/vulgar/niche French B1 slots in-place with curated CEFR B1/B2 expressions.
- Asserts 0 remaining boilerplate across FR/DE/ES A1-B1, 0 ID shifts & 0 duplicates across all 51,000 cards.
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
CACHE_TAG = "20261231b12c2"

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
# 1. HANDCRAFTED IN-PLACE REPAIRS FOR 176 VALID FRENCH B1 COMPOUNDS
# Tuple: (meaning, example, exampleEn, explanation)
# ---------------------------------------------------------------------------
FR_FIXES = {
    "fr-b1-0020": ("counterrevolution", "Le cours d'histoire analyse la montée de la contre-révolution à la fin du XVIIIe siècle.", "The history class analyzes the rise of the counterrevolution at the end of the 18th century.", "Feminine noun (la contre-révolution)."),
    "fr-b1-0022": ("background (image, audio, figurative)", "Tu peux flouter l'arrière-plan pendant nos réunions en visioconférence.", "You can blur the background during our video meetings.", "Masculine noun (l'arrière-plan; 'au second / à l'arrière-plan' = in the background)."),
    "fr-b1-0026": ("foretaste, preview, glimpse", "Ce premier chapitre offre un excellent avant-goût du reste du roman.", "This first chapter offers an excellent foretaste of the rest of the novel.", "Masculine invariable noun (un avant-goût)."),
    "fr-b1-0028": ("late season, autumn", "Nous préférons voyager sur la côte en arrière-saison quand les plages sont calmes.", "We prefer traveling to the coast in the late season when the beaches are quiet.", "Feminine noun (l'arrière-saison)."),
    "fr-b1-0030": ("major center, hotspot, landmark", "Avignon est un haut lieu du théâtre européen chaque mois de juillet.", "Avignon is a major center of European theater every July.", "Masculine noun phrase (un haut lieu, des hauts lieux)."),
    "fr-b1-0037": ("false bottom, hidden compartment", "Le douanier a inspecté la valise et découvert un double-fond vide.", "The customs officer inspected the suitcase and found an empty false bottom.", "Masculine noun (un double-fond, des doubles-fonds)."),
    "fr-b1-0041": ("great-grandmother", "Mon arrière-grand-mère a conservé toutes ses lettres manuscrites dans une boîte.", "My great-grandmother kept all her handwritten letters in a box.", "Feminine family noun (une arrière-grand-mère)."),
    "fr-b1-0042": ("pantry, larder", "Nous rangeons les bocaux de lentilles et la farine dans le garde-manger.", "We store the jars of lentils and flour in the pantry.", "Masculine invariable noun (un garde-manger)."),
    "fr-b1-0048": ("underconsumption", "Les économistes étudient les causes de la sous-consommation en période de récession.", "Economists study the causes of underconsumption during a recession.", "Feminine economics noun (la sous-consommation)."),
    "fr-b1-0052": ("appetizer, starter, hors d'oeuvre", "En hors-d'œuvre, le chef sert une salade fraîche aux agrumes et aux herbes.", "As an appetizer, the chef serves a fresh citrus and herb salad.", "Masculine invariable culinary noun (un hors-d'œuvre, des hors-d'œuvre)."),
    "fr-b1-0055": ("rights holder, beneficiary", "Chaque ayant droit doit signer l'autorisation avant la réédition de l'ouvrage.", "Each rights holder must sign the authorization before the book is reissued.", "Masculine legal/publishing phrase (un ayant droit, des ayants droit)."),
    "fr-b1-0059": ("key word, guiding principle, watchword", "La rigueur reste le maître-mot de toute notre équipe d'analyse.", "Rigor remains the guiding principle of our entire analytics team.", "Masculine noun (le maître-mot, les maîtres-mots)."),
    "fr-b1-0060": ("water point, water source, watering spot", "Les randonneurs ont rempli leurs gourdes au dernier point d'eau avant le col.", "The hikers refilled their water bottles at the last water point before the pass.", "Masculine noun phrase (un point d'eau, des points d'eau)."),
    "fr-b1-0064": ("city-state", "Athènes était une cité-État influente dans la Grèce antique.", "Athens was an influential city-state in ancient Greece.", "Feminine historical/political noun (une cité-État, des cités-États)."),
    "fr-b1-0066": ("cheat sheet, memory aid, reference card", "J'ai rédigé un aide-mémoire d'une page pour réviser les prépositions françaises.", "I wrote a one-page reference sheet to review French prepositions.", "Masculine invariable noun (un aide-mémoire, des aide-mémoire)."),
    "fr-b1-0068": ("great-grandson", "Pour son quatre-vingt-dixième anniversaire, il a fêté la naissance de son arrière-petit-fils.", "For his ninetieth birthday he celebrated the birth of his great-grandson.", "Masculine family noun (un arrière-petit-fils)."),
    "fr-b1-0081": ("new deal, game-changer, new situation", "L'arrivée de l'énergie solaire bon marché crée une nouvelle donne industrielle.", "The arrival of cheap solar energy creates a new industrial landscape.", "Feminine idiomatic phrase (une nouvelle donne)."),
    "fr-b1-0085": ("parent company, head office, headquarters", "La filiale de Milan rapporte chaque trimestre ses résultats à la maison mère.", "The Milan subsidiary reports its results every quarter to the parent company.", "Feminine business phrase (la maison mère, les maisons mères)."),
    "fr-b1-0086": ("nonviolence", "Son discours a rappelé la force historique de la non-violence dans les mouvements civiques.", "His speech recalled the historic power of nonviolence in civic movements.", "Feminine noun (la non-violence)."),
    "fr-b1-0098": ("framework agreement, master contract", "Les deux entreprises ont signé un contrat-cadre valable pour trois ans.", "The two companies signed a framework agreement valid for three years.", "Masculine business/legal noun (un contrat-cadre, des contrats-cadres)."),
    "fr-b1-0099": ("house museum, historic home", "Nous avons visité la maison-musée de Victor Hugo sur la place des Vosges.", "We visited Victor Hugo's house museum on Place des Vosges.", "Feminine cultural noun (une maison-musée)."),
    "fr-b1-0101": ("lots of people, big crowd; high society", "Il y avait du beau monde hier soir pour l'inauguration de la galerie.", "There was quite a crowd last night for the gallery opening.", "Masculine phrase ('du beau monde' = many people / notable guests)."),
    "fr-b1-0111": ("undersecretary", "Le sous-secrétaire d'État a représenté son ministère lors du sommet européen.", "The undersecretary of state represented his ministry at the European summit.", "Epicene noun (un/une sous-secrétaire)."),
    "fr-b1-0116": ("false friend (deceptive cognate)", "Le mot « actuellement » est un faux-ami classique : il signifie « currently », pas « actually ».", "The word 'actuellement' is a classic false friend: it means 'currently', not 'actually'.", "Masculine linguistic noun (un faux-ami / un faux ami)."),
    "fr-b1-0119": ("great-grandchild", "Elle raconte volontiers ses souvenirs d'enfance à chaque arrière-petit-enfant.", "She gladly tells her childhood memories to each great-grandchild.", "Masculine family noun (un arrière-petit-enfant)."),
    "fr-b1-0121": ("rearguard, outdated faction", "Il refuse de mener un combat d'arrière-garde contre les outils numériques.", "He refuses to fight a rearguard battle against digital tools.", "Feminine noun (l'arrière-garde; 'd'arrière-garde' = behind the times)."),
    "fr-b1-0123": ("lucky charm, talisman", "Elle garde toujours ce petit porte-bonheur dans sa trousse les jours d'examen.", "She always keeps this little lucky charm in her pencil case on exam days.", "Masculine invariable noun (un porte-bonheur, des porte-bonheur)."),
    "fr-b1-0125": ("great-granddaughter", "Sa jeune arrière-petite-fille lui a offert un dessin fait main pour Noël.", "Her young great-granddaughter gave her a handmade drawing for Christmas.", "Feminine family noun (une arrière-petite-fille)."),
    "fr-b1-0134": ("baby carrier", "Grâce au porte-bébé ergonomique, les parents gardent les mains libres en voyage.", "Thanks to the ergonomic baby carrier, parents keep their hands free while traveling.", "Masculine invariable noun (un porte-bébé)."),
    "fr-b1-0138": ("semifinal", "L'équipe s'est qualifiée pour la demi-finale grâce à une défense solide.", "The team qualified for the semifinal thanks to a solid defense.", "Feminine sports noun (une demi-finale, des demi-finales)."),
    "fr-b1-0141": ("life insurance, long-term savings policy", "En France, l'assurance-vie est aussi l'un des placements d'épargne les plus répandus.", "In France, life insurance is also one of the most widespread savings vehicles.", "Feminine finance noun (une assurance-vie)."),
    "fr-b1-0153": ("golden years, heyday", "Ce documentaire retrace les années d'or du cinéma français des années 1960.", "This documentary traces the golden years of 1960s French cinema.", "Feminine plural phrase (les années d'or)."),
    "fr-b1-0159": ("bookmark", "Glisse un marque-page entre les feuilles au lieu de plier le coin du livre.", "Slip a bookmark between the sheets instead of folding the corner of the book.", "Masculine noun (un marque-page, des marque-pages)."),
    "fr-b1-0162": ("subsection", "Consultez la deuxième sous-section du règlement pour connaître les délais de remboursement.", "Check the second subsection of the policy to find the refund deadlines.", "Feminine noun (une sous-section, des sous-sections)."),
    "fr-b1-0163": ("safeguard, guardrail, safety rail", "Le contrat prévoit plusieurs garde-fous — chaque garde-fou protège les deux parties.", "The contract includes safeguards — each safeguard protects both parties.", "Masculine noun (un garde-fou, des garde-fous), used both literally and for institutional safeguards."),
    "fr-b1-0165": ("head of state", "Le chef d'État a prononcé une allocution télévisée devant les citoyens.", "The head of state delivered a televised address to the citizens.", "Masculine political phrase (le chef d'État, les chefs d'État)."),
    "fr-b1-0166": ("grandma, granny", "Chaque mercredi après-midi, les enfants préparent une tarte aux pommes chez grand-maman.", "Every Wednesday afternoon the children bake an apple pie at Grandma's.", "Affectionate feminine family noun (grand-maman)."),
    "fr-b1-0167": ("backyard, rear courtyard", "Les voisins ont aménagé un petit potager partagé dans l'arrière-cour de l'immeuble.", "The neighbors set up a small shared vegetable garden in the building's rear courtyard.", "Feminine noun (une arrière-cour, des arrière-cours)."),
    "fr-b1-0168": ("backdrop, deeper background", "On comprend mieux ce roman quand on connaît l'arrière-fond historique de l'époque.", "One understands this novel better when knowing the historical backdrop of the era.", "Masculine noun (l'arrière-fond)."),
    "fr-b1-0169": ("back room (of a café or shop)", "Les membres du club d'échecs se réunissent chaque jeudi dans l'arrière-salle du café.", "The chess club members meet every Thursday in the café's back room.", "Feminine noun (une arrière-salle, des arrière-salles)."),
    "fr-b1-0172": ("movie trailer, preview", "La bande-annonce de ce documentaire m'a tout de suite donné envie de le voir.", "The trailer for this documentary immediately made me want to watch it.", "Feminine cinema noun (une bande-annonce, des bandes-annonces)."),
    "fr-b1-0182": ("Third World, developing world (historical)", "Le manuel de géopolitique explique l'origine historique de l'expression tiers-monde.", "The geopolitics textbook explains the historical origin of the term Third World.", "Masculine historical/economic noun (le tiers-monde)."),
    "fr-b1-0188": ("textbook case, classic case study", "Cette restructuration réussie est devenue un véritable cas d'école en école de commerce.", "This successful turnaround became a true textbook case in business school.", "Masculine business/academic phrase (un cas d'école)."),
    "fr-b1-0193": ("child's play, piece of cake", "Une fois les bases maîtrisées, ce calcul devient un vrai jeu d'enfant.", "Once the basics are mastered, this calculation becomes real child's play.", "Masculine idiomatic phrase (un jeu d'enfant)."),
    "fr-b1-0197": ("indigenous art, tribal art", "Le musée du quai Branly à Paris rassemble des collections majeures d'art premier.", "The Quai Branly Museum in Paris houses major collections of indigenous art.", "Masculine art-history phrase (l'art premier / les arts premiers)."),
    "fr-b1-0198": ("public law", "Elle se spécialise en droit public pour préparer les concours administratifs.", "She specializes in public law to prepare for civil-service exams.", "Masculine legal phrase (le droit public; contrast: le droit privé)."),
    "fr-b1-0202": ("sister-in-law", "Ma belle-sœur vient d'ouvrir un cabinet d'architecture durable à Toulouse.", "My sister-in-law just opened a sustainable architecture studio in Toulouse.", "Feminine family noun (une belle-sœur, des belles-sœurs)."),
    "fr-b1-0203": ("non-intervention", "Le diplomate a réaffirmé le principe de non-intervention dans les affaires intérieures.", "The diplomat reaffirmed the principle of non-intervention in internal affairs.", "Feminine diplomatic noun (la non-intervention)."),
    "fr-b1-0211": ("love story, romance", "Ce film raconte une histoire d'amour sobre et touchante dans le Lyon des années 1950.", "This movie tells an understated, touching love story in 1950s Lyon.", "Feminine noun phrase (une histoire d'amour)."),
    "fr-b1-0215": ("pool lane line; waterline (ship)", "À la piscine municipale, la ligne d'eau de gauche est réservée aux nageurs rapides.", "At the municipal pool, the left lane is reserved for fast swimmers.", "Feminine swimming/nautical phrase (la ligne d'eau)."),
    "fr-b1-0229": ("Old French", "Certaines tournures modernes conservent encore des traces de l'ancien français.", "Some modern turns of phrase still preserve traces of Old French.", "Masculine linguistics phrase (l'ancien français)."),
    "fr-b1-0233": ("nonexistence, absence", "La non-existence de preuves écrites empêche de confirmer cette hypothèse.", "The nonexistence of written evidence prevents confirming this hypothesis.", "Feminine formal noun (la non-existence)."),
    "fr-b1-0238": ("in-laws, parents-in-law", "Nous avons invité mes beaux-parents à déjeuner dimanche pour fêter notre emménagement.", "We invited my in-laws for lunch on Sunday to celebrate our move.", "Masculine plural family noun (les beaux-parents)."),
    "fr-b1-0240": ("backstage, behind the scenes", "Les techniciens vérifient l'éclairage depuis l'arrière-scène avant le lever du rideau.", "The technicians check the lighting from backstage before the curtain rises.", "Feminine theater noun (l'arrière-scène)."),
    "fr-b1-0247": ("underexposure (photography)", "Une légère sous-exposition a assombri le visage sur cette photo de nuit.", "Slight underexposure darkened the face in this night photo.", "Feminine photography noun (la sous-exposition)."),
    "fr-b1-0263": ("overview, big picture", "Ce tableau de bord donne en un coup d'œil une vue d'ensemble de tous nos projets.", "This dashboard gives at a glance an overview of all our projects.", "Feminine analytical phrase (une vue d'ensemble)."),
    "fr-b1-0277": ("undead, zombie", "Ce film fantastique revisite le mythe du mort-vivant avec beaucoup d'humour.", "This fantasy movie revisits the undead myth with a lot of humor.", "Masculine noun (un mort-vivant, des morts-vivants)."),
    "fr-b1-0279": ("slingshot", "Dans le roman, le garçon fabriquait un lance-pierre avec une branche fourchue.", "In the novel, the boy made a slingshot out of a forked branch.", "Masculine noun (un lance-pierre, des lance-pierres)."),
    "fr-b1-0280": ("tinplate, tin", "Ma grand-mère conservait ses biscuits dans une vieille boîte en fer-blanc peinte.", "My grandmother kept her biscuits in an old painted tin box.", "Masculine material noun (le fer-blanc)."),
    "fr-b1-0283": ("home nurse, caregiver", "Une garde-malade bienveillante veille sur notre voisin chaque nuit cette semaine.", "A kind caregiver watches over our neighbor each night this week.", "Epicene noun (un/une garde-malade, des garde-malades)."),
    "fr-b1-0285": ("golden ratio (mathematics / art)", "Les architectes de la Renaissance utilisaient souvent le nombre d'or pour équilibrer les façades.", "Renaissance architects often used the golden ratio to balance facades.", "Masculine math/art phrase (le nombre d'or ≈ 1.618)."),
    "fr-b1-0291": ("high society, polite society", "Les chroniques du XIXe siècle décrivent les salons de la belle société parisienne.", "19th-century chronicles describe the salons of Parisian high society.", "Feminine historical/literary phrase (la belle société)."),
    "fr-b1-0293": ("classical music, great music", "Il écoute de la grande musique le soir pour se détendre après une longue journée.", "He listens to classical music in the evening to relax after a long day.", "Feminine cultural phrase (la grande musique = classical music)."),
    "fr-b1-0294": ("businessman", "Cet homme d'affaires voyage chaque semaine entre Paris, Francfort et Londres.", "This businessman travels every week between Paris, Frankfurt, and London.", "Masculine business phrase (un homme d'affaires, des hommes d'affaires)."),
    "fr-b1-0306": ("vice president", "Le vice-président a présenté la nouvelle feuille de route devant l'assemblée.", "The vice president presented the new roadmap before the assembly.", "Masculine noun (le vice-président; feminine: la vice-présidente)."),
    "fr-b1-0311": ("coast guard", "Les équipes de garde-côte ont secouru le voilier en panne près du phare.", "The coast guard crews rescued the disabled sailboat near the lighthouse.", "Noun (un/une garde-côte; plural: des garde-côtes)."),
    "fr-b1-0317": ("behind-the-scenes artisan, seamstress, unsung worker", "Chaque défilé de haute couture repose sur le savoir-faire de chaque petite main de l'atelier.", "Every haute couture show relies on the craftsmanship of each artisan in the workshop.", "Feminine noun phrase (une petite main, les petites mains — usually plural)."),
    "fr-b1-0322": ("forward gear, moving forward", "Vérifie que la voiture est bien en marche avant avant d'accélérer.", "Check that the car is properly in forward gear before accelerating.", "Feminine driving phrase (la marche avant; opposite: la marche arrière)."),
    "fr-b1-0335": ("fortified castle, medieval castle", "Ce château-fort domine toute la vallée depuis le XIIIe siècle.", "This fortified castle has overlooked the entire valley since the 13th century.", "Masculine historical noun (un château-fort / château fort, des châteaux forts)."),
    "fr-b1-0338": ("briefcase, document folder", "Il a rangé les contrats signés et son ordinateur dans son porte-documents en tissu.", "He put the signed contracts and his laptop in his fabric briefcase.", "Masculine invariable noun (un porte-documents)."),
    "fr-b1-0340": ("body of water, lake, reservoir", "La commune a aménagé une piste cyclable tout autour du plan d'eau.", "The town built a bike path all around the lake.", "Masculine geography/leisure phrase (un plan d'eau)."),
    "fr-b1-0360": ("underwear", "Pense à emporter assez de chaussettes et de sous-vêtements pour toute la semaine.", "Remember to pack enough socks and underwear for the whole week.", "Masculine plural clothing noun (les sous-vêtements)."),
    "fr-b1-0366": ("windbreaker, light jacket", "Prends un coupe-vent léger pour la promenade sur le bord de mer.", "Take a light windbreaker for the walk along the seafront.", "Masculine invariable clothing noun (un coupe-vent)."),
    "fr-b1-0369": ("timer, kitchen timer", "Règle le compte-minute sur vingt minutes pour ne pas trop cuire les légumes.", "Set the timer for twenty minutes so you don't overcook the vegetables.", "Masculine household noun (un compte-minute; also 'un minuteur')."),
    "fr-b1-0390": ("letter opener", "Il utilise un vieux coupe-papier en laiton pour ouvrir son courrier officiel.", "He uses an old brass letter opener to open his official mail.", "Masculine invariable noun (un coupe-papier)."),
    "fr-b1-0404": ("businesswoman", "Cette femme d'affaires dirige trois filiales industrielles en Europe centrale.", "This businesswoman leads three industrial subsidiaries in Central Europe.", "Feminine business phrase (une femme d'affaires, des femmes d'affaires)."),
    "fr-b1-0410": ("man of action, doer", "Plus qu'un théoricien, c'est un homme d'action qui aime résoudre les problèmes sur le terrain.", "More than a theorist, he is a man of action who likes solving problems in the field.", "Masculine phrase (un homme d'action; feminine: une femme d'action)."),
    "fr-b1-0411": ("golden hour (photography)", "Les photographes attendent toujours l'heure d'or juste avant le coucher du soleil.", "Photographers always wait for the golden hour right before sunset.", "Feminine photography phrase (l'heure d'or)."),
    "fr-b1-0446": ("Saint Bernard (dog breed)", "Dans les Alpes, le saint-bernard est célèbre pour son rôle historique de chien de secours.", "In the Alps, the Saint Bernard is famous for its historic role as a rescue dog.", "Masculine dog-breed noun (un saint-bernard)."),
    "fr-b1-0447": ("superhero", "Les bandes dessinées de super-héros séduisent aussi bien les enfants que les adultes.", "Superhero comic books appeal to both children and adults.", "Masculine invariable noun (un super-héros, des super-héros)."),
    "fr-b1-0448": ("dog handler, K9 officer", "Un maître-chien accompagne les équipes de secours lors des recherches en montagne.", "A dog handler accompanies rescue teams during mountain searches.", "Masculine noun (un maître-chien, des maîtres-chiens)."),
    "fr-b1-0458": ("security staff, stewards, event security", "Le service d'ordre a guidé calmement les spectateurs vers les sorties après le concert.", "The event security team calmly guided spectators toward the exits after the concert.", "Masculine civic/event phrase (le service d'ordre)."),
    "fr-b1-0462": ("affair of state, major political scandal", "Ce simple retard administratif ne mérite pas de devenir une affaire d'État.", "This simple administrative delay does not deserve to become an affair of state.", "Feminine political/idiomatic phrase (une affaire d'État)."),
    "fr-b1-0463": ("ex-husband", "Elle partage la garde des enfants avec son ex-mari dans une bonne entente.", "She shares custody of the children with her ex-husband on good terms.", "Masculine family noun (un ex-mari)."),
    "fr-b1-0493": ("free trade", "L'accord de libre-échange supprime la majorité des droits de douane entre les deux zones.", "The free-trade agreement removes most customs duties between the two zones.", "Masculine economics noun (le libre-échange)."),
    "fr-b1-0499": ("clipboard (computing); paperweight", "Le texte copié reste enregistré dans le presse-papier jusqu'au prochain collage.", "Copied text stays stored in the clipboard until the next paste.", "Masculine noun (le presse-papier / presse-papiers)."),
    "fr-b1-0500": ("supermodel", "Cette top-modèle participe à la semaine de la mode à Paris et à Milan.", "This supermodel takes part in Fashion Week in Paris and Milan.", "Epicene noun (un/une top-modèle)."),
    "fr-b1-0506": ("leading role, lead part", "L'actrice a remporté un prix prestigieux pour son premier rôle dans ce drame.", "The actress won a prestigious award for her leading role in this drama.", "Masculine cinema/theater phrase (un premier rôle)."),
    "fr-b1-0552": ("deadwood", "Les gardes forestiers ramassent le bois mort pour limiter les risques d'incendie l'été.", "Forest rangers clear deadwood to reduce fire risk in summer.", "Masculine forestry/idiomatic phrase (le bois mort)."),
    "fr-b1-0560": ("baccalauréat (French high-school exam); bin, tub; ferry", "Elle révise la philosophie et les mathématiques pour réussir son bac avec mention.", "She is reviewing philosophy and math to pass her baccalauréat with honors.", "High-frequency masculine noun (le bac): French high-school diploma exam, sorting bin (bac de tri), or river ferry."),
    "fr-b1-0574": ("vol-au-vent (savory puff pastry shell)", "Le traiteur prépare un vol-au-vent aux champignons des bois pour le menu végétarien.", "The caterer prepares a wild-mushroom vol-au-vent for the vegetarian menu.", "Masculine invariable culinary noun (un vol-au-vent)."),
    "fr-b1-0584": ("whey", "Lors de la fabrication du fromage frais, le petit-lait se sépare naturellement du caillé.", "During fresh cheese making, whey naturally separates from the curds.", "Masculine culinary noun (le petit-lait; idiom: 'boire du petit-lait' = to be delighted)."),
    "fr-b1-0587": ("balaclava, ski mask", "Par moins quinze degrés sur les pistes, un passe-montagne protège bien le visage.", "At minus fifteen degrees on the slopes, a balaclava protects the face well.", "Masculine winter-gear noun (un passe-montagne)."),
    "fr-b1-0588": ("driving school", "Il s'est inscrit dans une auto-école près de chez lui pour passer le permis manuel.", "He enrolled in a driving school near home to get his manual driver's license.", "Feminine everyday noun (une auto-école, des auto-écoles)."),
    "fr-b1-0591": ("off-season, low season", "Les tarifs d'hôtel baissent de moitié pendant la morte-saison en novembre.", "Hotel rates drop by half during the off-season in November.", "Feminine travel/business noun (la morte-saison)."),
    "fr-b1-0593": ("photo novel, comic made of photographs", "En classe de langue, les élèves créent un court roman-photo pour pratiquer les dialogues.", "In language class, students create a short photo novel to practice dialogues.", "Masculine media noun (un roman-photo, des romans-photos)."),
    "fr-b1-0594": ("army corps", "L'historien retrace les déplacements de chaque corps d'armée sur la carte.", "The historian traces the movements of each army corps on the map.", "Masculine military/history phrase (un corps d'armée)."),
    "fr-b1-0603": ("second row (rugby, seating, or line)", "Les grands joueurs de deuxième ligne sont décisifs lors des touches au rugby.", "Tall second-row players are decisive during rugby lineouts.", "Feminine sports/general phrase (la deuxième ligne)."),
    "fr-b1-0622": ("dead end, cul-de-sac, impasse", "La rue se termine en cul-de-sac juste devant l'entrée du jardin botanique.", "The street ends in a dead end right in front of the botanical garden entrance.", "Masculine noun (un cul-de-sac, des culs-de-sac; also 'une impasse')."),
    "fr-b1-0634": ("gas station, service station", "Nous nous sommes arrêtés à la station-service sur l'autoroute pour faire le plein.", "We stopped at the service station on the highway to fill up the tank.", "Feminine travel noun (une station-service, des stations-service)."),
    "fr-b1-0641": ("two days before, day before the eve", "Nous avons bouclé toutes les valises dès l'avant-veille du départ.", "We packed all the suitcases two days before departure.", "Feminine time noun (l'avant-veille = two days earlier; contrast: la veille = the day before)."),
    "fr-b1-0642": ("sole proprietorship, freelance micro-business", "Beaucoup de consultants indépendants créent une auto-entreprise pour facturer leurs premiers clients.", "Many independent consultants set up a micro-business to invoice their first clients.", "Feminine French business term (une auto-entreprise / micro-entreprise)."),
    "fr-b1-0677": ("mindset, state of mind, attitude", "Aborder une négociation avec un état d'esprit constructif facilite toujours un accord.", "Approaching a negotiation with a constructive mindset always facilitates an agreement.", "Masculine high-frequency phrase (un état d'esprit)."),
    "fr-b1-0678": ("viceroy", "Le musée conserve des décrets signés par l'ancien vice-roi au XVIIe siècle.", "The museum preserves decrees signed by the former viceroy in the 17th century.", "Masculine historical noun (un vice-roi, des vice-rois)."),
    "fr-b1-0679": ("bribe, kickback, under-the-table payment", "L'enquête interne a révélé un dessous-de-table versé pour décrocher le contrat.", "The internal investigation revealed a kickback paid to land the contract.", "Masculine invariable noun (un dessous-de-table)."),
    "fr-b1-0681": ("free verse (poetry)", "À partir de la fin du XIXe siècle, de nombreux poètes adoptent le vers libre.", "From the late 19th century onward, many poets adopted free verse.", "Masculine literary phrase (le vers libre)."),
    "fr-b1-0683": ("simple substance, pure element (chemistry)", "En chimie, le dioxygène est un corps simple composé d'un seul type d'atome.", "In chemistry, dioxygen is a simple substance composed of only one kind of atom.", "Masculine chemistry phrase (un corps simple)."),
    "fr-b1-0719": ("subchapter", "Chaque sous-chapitre du mémoire se conclut par une synthèse de trois lignes.", "Each subchapter of the thesis concludes with a three-line summary.", "Masculine academic noun (un sous-chapitre, des sous-chapitres)."),
    "fr-b1-0721": ("broken link, dead link", "Le script de vérification a repéré un lien mort dans la bibliographie du site.", "The verification script spotted a dead link in the site's bibliography.", "Masculine web/tech phrase (un lien mort, des liens morts)."),
    "fr-b1-0722": ("grandpa, granddad", "Mon grand-papa nous a appris à jouer aux échecs pendant les vacances d'été.", "My grandpa taught us how to play chess during summer vacation.", "Affectionate masculine family noun (grand-papa)."),
    "fr-b1-0724": ("front man, nominee, figurehead", "Le journaliste a prouvé que le véritable propriétaire agissait derrière un prête-nom.", "The journalist proved that the real owner was operating behind a front man.", "Masculine legal/finance noun (un prête-nom, des prête-noms)."),
    "fr-b1-0734": ("business owner, company head, CEO", "En tant que chef d'entreprise, elle supervise à la fois la stratégie et le recrutement.", "As a business owner, she oversees both strategy and recruiting.", "Masculine/epicene business phrase (un/une chef d'entreprise)."),
    "fr-b1-0736": ("service included (restaurant bill)", "En France, les prix affichés au restaurant indiquent presque toujours service compris.", "In France, listed restaurant prices almost always indicate service included.", "Masculine restaurant phrase (service compris = tip/service charge already in the price)."),
    "fr-b1-0768": ("gamekeeper, wildlife warden", "Le garde-chasse veille au respect des zones protégées dans toute la forêt.", "The gamekeeper ensures protected areas are respected throughout the forest.", "Epicene noun (un/une garde-chasse)."),
    "fr-b1-0774": ("back kitchen, prep kitchen, scullery", "Le chef prépare les sauces au calme dans l'arrière-cuisine avant le service de midi.", "The chef prepares the sauces quietly in the prep kitchen before lunch service.", "Feminine noun (une arrière-cuisine)."),
    "fr-b1-0799": ("ulterior motive, hidden agenda", "Je te propose mon aide sans aucune arrière-pensée.", "I am offering you my help with no ulterior motive whatsoever.", "Feminine high-frequency noun (une arrière-pensée, des arrière-pensées)."),
    "fr-b1-0813": ("primer, undercoat (paint / clothing)", "Applique une sous-couche blanche avant de peindre le mur en bleu foncé.", "Apply a white primer coat before painting the wall dark blue.", "Feminine DIY/clothing noun (une sous-couche)."),
    "fr-b1-0814": ("superclass, parent class (programming)", "En programmation orientée objet, les attributs communs sont définis dans la classe mère.", "In object-oriented programming, shared attributes are defined in the parent class.", "Feminine computing term (la classe mère; contrast: la classe fille)."),
    "fr-b1-0816": ("safe-conduct, official travel pass", "Les envoyés disposaient d'un sauf-conduit leur permettant de franchir la frontière sans danger.", "The envoys held a safe-conduct pass allowing them to cross the border safely.", "Masculine diplomatic/historical noun (un sauf-conduit, des sauf-conduits)."),
    "fr-b1-0821": ("feat of arms, major exploit", "Les chroniques anciennes célèbrent chaque fait d'armes accompli durant le siège.", "Ancient chronicles celebrate every feat of arms accomplished during the siege.", "Masculine historical phrase (un fait d'armes)."),
    "fr-b1-0825": ("team spirit", "Un fort esprit d'équipe permet de surmonter rapidement les imprévus sur un projet.", "Strong team spirit makes it possible to overcome setbacks quickly on a project.", "Masculine workplace/sports phrase (l'esprit d'équipe)."),
    "fr-b1-0826": ("magnum opus, crowning achievement", "Les critiques considèrent cette symphonie comme le grand œuvre de sa carrière.", "Critics consider this symphony the magnum opus of his career.", "Masculine elevated phrase (le grand œuvre — masculine even though 'œuvre' is usually feminine)."),
    "fr-b1-0830": ("keyword", "Choisis un mot-clé précis pour retrouver rapidement cet article dans tes archives.", "Choose a precise keyword to quickly find this article again in your archives.", "Masculine tech/study noun (un mot-clé, des mots-clés)."),
    "fr-b1-0835": ("public tender, government contract", "Trois cabinets d'ingénierie ont répondu à ce marché public de rénovation ferroviaire.", "Three engineering firms bid on this public tender for rail renovation.", "Masculine business/public-sector phrase (un marché public)."),
    "fr-b1-0836": ("private lesson, one-on-one tutoring", "Un cours particulier par semaine suffit à corriger ses réflexes de prononciation.", "One private lesson per week is enough to correct pronunciation habits.", "Masculine education phrase (un cours particulier)."),
    "fr-b1-0845": ("misstep, blunder, faux pas", "Reconnaître rapidement un faux pas permet de préserver la confiance de ses partenaires.", "Quickly acknowledging a misstep helps preserve your partners' trust.", "Masculine invariable phrase (un faux pas)."),
    "fr-b1-0865": ("guest book", "Les visiteurs laissent souvent un mot chaleureux dans le livre d'or de l'exposition.", "Visitors often leave a warm note in the exhibition guest book.", "Masculine hospitality/cultural phrase (le livre d'or)."),
    "fr-b1-0873": ("coin purse, small wallet", "J'ai gardé quelques pièces de deux euros dans mon porte-monnaie pour le marché.", "I kept a few two-euro coins in my coin purse for the market.", "Masculine invariable everyday noun (un porte-monnaie)."),
    "fr-b1-0878": ("dining car (train)", "Nous avons pris un café chaud dans la voiture-restaurant en traversant les Alpes.", "We had a hot coffee in the dining car while crossing the Alps.", "Feminine rail-travel noun (une voiture-restaurant)."),
    "fr-b1-0879": ("subclass, child class (programming)", "La classe fille hérite automatiquement des méthodes définies dans la classe parente.", "The subclass automatically inherits the methods defined in the parent class.", "Feminine computing term (une classe fille)."),
    "fr-b1-0886": ("formidable opponent, tough match", "En finale du tournoi, notre club aura affaire à forte partie.", "In the tournament final, our club will face a formidable opponent.", "Feminine idiom ('avoir affaire à forte partie' = to meet one's match)."),
    "fr-b1-0914": ("pass, permit, security badge", "Les journalistes accrédités présentent leur laissez-passer à l'entrée du palais.", "Accredited journalists show their pass at the entrance to the hall.", "Masculine invariable noun (un laissez-passer)."),
    "fr-b1-0918": ("watchword, directive, slogan", "Pour cette semaine de révisions, notre mot d'ordre est la régularité.", "For this review week, our watchword is consistency.", "Masculine phrase (un mot d'ordre, des mots d'ordre)."),
    "fr-b1-0920": ("comedy café, cabaret theater", "Nous avons réservé deux places dans un petit café-théâtre du Marais samedi soir.", "We booked two seats at a small comedy theater in the Marais on Saturday evening.", "Masculine cultural noun (un café-théâtre, des cafés-théâtres)."),
    "fr-b1-0931": ("heart of gold", "Malgré son air réservé, notre voisin a vraiment un cœur d'or.", "Despite his reserved manner, our neighbor truly has a heart of gold.", "Masculine idiomatic phrase ('avoir un cœur d'or')."),
    "fr-b1-0934": ("action movie", "Après une semaine intense, il aime parfois regarder un bon film d'action pour décompresser.", "After an intense week, he sometimes likes watching a good action movie to unwind.", "Masculine cinema phrase (un film d'action)."),
    "fr-b1-0935": ("parent language, ancestral language", "Le latin est la langue mère du français, de l'espagnol, de l'italien et du portugais.", "Latin is the parent language of French, Spanish, Italian, and Portuguese.", "Feminine linguistics phrase (une langue mère)."),
    "fr-b1-0977": ("puzzle, brainteaser, logistical headache", "Trouver un créneau commun pour six fuseaux horaires est un vrai casse-tête.", "Finding a common slot across six time zones is a real headache.", "Masculine invariable noun (un casse-tête)."),
    "fr-b1-0979": ("turn-off, romance killer", "Regarder son téléphone sans arrêt pendant un dîner est un vrai tue-l'amour.", "Looking at your phone nonstop during dinner is a real turn-off.", "Colloquial masculine invariable noun (un tue-l'amour)."),
    "fr-b1-0981": ("appetite suppressant, filling snack", "Une poignée d'amandes constitue un coupe-faim sain entre deux repas.", "A handful of almonds makes a healthy filling snack between two meals.", "Masculine invariable nutrition noun (un coupe-faim)."),
    "fr-b1-0982": ("experience point (XP)", "Chaque exercice réussi rapporte au moins un point d'expérience dans l'application.", "Each completed exercise earns at least one experience point in the app.", "Masculine gaming/gamification phrase (un point d'expérience)."),
    "fr-b1-0983": ("political economy", "Elle suit un séminaire d'économie politique sur les politiques commerciales européennes.", "She is taking a political economy seminar on European trade policies.", "Feminine academic phrase (l'économie politique)."),
    "fr-b1-0984": ("golden age, heyday", "Le XVIIe siècle est souvent présenté comme l'âge d'or du théâtre classique français.", "The 17th century is often presented as the golden age of French classical theater.", "Masculine historical/cultural phrase (l'âge d'or)."),
    "fr-b1-0987": ("mouth-to-mouth resuscitation", "La formation aux premiers secours enseigne le massage cardiaque et le bouche-à-bouche.", "First-aid training teaches chest compressions and mouth-to-mouth resuscitation.", "Masculine medical/first-aid noun (le bouche-à-bouche)."),
    "fr-b1-0989": ("action plan, roadmap", "Après l'audit, la direction a publié un plan d'action détaillé sur six mois.", "After the audit, management published a detailed six-month action plan.", "Masculine business/consulting phrase (un plan d'action)."),
    "fr-b1-0990": ("interest, hobby, area of interest", "Précise chaque centre d'intérêt pertinent en bas de ton curriculum vitae.", "List each relevant interest at the bottom of your resume.", "Masculine everyday/CV phrase (un centre d'intérêt, des centres d'intérêt)."),
    "fr-b1-0995": ("second lieutenant", "Le jeune sous-lieutenant vient de prendre le commandement de sa première section.", "The young second lieutenant has just taken command of his first platoon.", "Masculine military rank (un sous-lieutenant)."),
    "fr-b1-0996": ("border guard", "Le garde-frontière a vérifié nos passeports en quelques secondes avant le passage du train.", "The border guard checked our passports in a few seconds before the train crossed.", "Epicene noun (un/une garde-frontière)."),
    "fr-b1-0997": ("daughter language (linguistics)", "Le français et l'espagnol sont deux langues filles issues du latin — chacune est une langue fille romane.", "French and Spanish are two daughter languages from Latin — each is a Romance daughter language.", "Feminine linguistics phrase (une langue fille)."),
    "fr-b1-0999": ("buying and selling, trade", "Cette boutique en ligne facilite l'achat-vente d'instruments de musique d'occasion.", "This online shop makes buying and selling secondhand musical instruments easy.", "Masculine commerce noun (l'achat-vente)."),
    "fr-b1-1001": ("army general (highest French military rank)", "Le général d'armée a remis les décorations officielles devant les troupes rassemblées.", "The army general presented the official medals before the assembled troops.", "Masculine military rank phrase (un général d'armée)."),
    "fr-b1-1002": ("value for money, price-to-quality ratio", "Ce restaurant de quartier offre un excellent rapport qualité-prix pour le déjeuner.", "This neighborhood restaurant offers excellent value for money for lunch.", "Essential masculine consumer phrase (le rapport qualité-prix)."),
    "fr-b1-1038": ("border post, border crossing", "La circulation était fluide au poste-frontière entre la France et la Suisse ce matin.", "Traffic flowed smoothly at the border crossing between France and Switzerland this morning.", "Masculine travel noun (un poste-frontière)."),
    "fr-b1-1039": ("film noir", "Le cinéma indépendant organise ce week-end une rétrospective dédiée au film noir.", "The indie cinema is hosting a weekend retrospective dedicated to film noir.", "Masculine cinema term borrowed into English (le film noir)."),
    "fr-b1-1042": ("foundling (abandoned infant)", "Plusieurs romans célèbres du XIXe siècle suivent le destin d'un enfant trouvé.", "Several famous 19th-century novels follow the fate of a foundling.", "Masculine literary/historical phrase (un enfant trouvé)."),
    "fr-b1-1046": ("black gold (oil / petroleum)", "Les cours mondiaux de l'or noir ont fortement fluctué cette année.", "Global prices of black gold fluctuated sharply this year.", "Masculine economics/journalism metaphor (l'or noir = petroleum)."),
    "fr-b1-1048": ("oxbow lake, river backwater", "Les oiseaux migrateurs nichent volontiers près de ce bras mort calme du fleuve.", "Migratory birds readily nest near this calm river backwater.", "Masculine geography phrase (un bras mort)."),
    "fr-b1-1049": ("white gold (metal; or winter snow tourism)", "Les stations des Alpes dépendent beaucoup de l'or blanc pendant la saison d'hiver.", "Alpine resorts depend heavily on white gold (snow) during the winter season.", "Masculine phrase (l'or blanc: white gold alloy, or snow in French media)."),
    "fr-b1-1053": ("labor and social security law", "Notre cabinet recrute une juriste spécialisée en droit social européen.", "Our firm is recruiting a lawyer specializing in European labor and social law.", "Masculine legal/HR phrase (le droit social)."),
    "fr-b1-1056": ("shower room (bathroom with shower, no tub)", "L'appartement rénové comprend une chambre lumineuse et une salle d'eau moderne.", "The renovated apartment includes a bright bedroom and a modern shower room.", "Feminine real-estate phrase (une salle d'eau; contrast: 'salle de bains' with bathtub)."),
    "fr-b1-1057": ("social death, social ostracism", "L'essai sociologique explore les mécanismes d'exclusion menant à une forme de mort sociale.", "The sociology essay explores the exclusion mechanisms leading to a form of social death.", "Feminine sociology phrase (la mort sociale)."),
    "fr-b1-1095": ("freethinker, skeptic", "Au siècle des Lumières, un esprit fort remettait volontiers en cause les dogmes établis.", "In the Age of Enlightenment, a freethinker readily questioned established dogmas.", "Masculine intellectual/literary phrase (un esprit fort)."),
    "fr-b1-1100": ("ordinary folks, common people", "L'historien s'intéresse aux récits du petit peuple plutôt qu'aux seuls monarques.", "The historian focuses on the stories of ordinary people rather than only monarchs.", "Masculine historical phrase (le petit peuple)."),
    "fr-b1-1105": ("arthouse film, auteur film", "Cette salle programme chaque soir un film d'auteur en version originale sous-titrée.", "This theater screens an arthouse film with original audio and subtitles every evening.", "Masculine cinema phrase (un film d'auteur)."),
    "fr-b1-1145": ("storm window, secondary window", "Installer une contre-fenêtre améliore nettement l'isolation thermique des vieux immeubles.", "Installing a storm window clearly improves thermal insulation in old buildings.", "Feminine housing noun (une contre-fenêtre)."),
    "fr-b1-1149": ("place of honor, seat of honor", "Le lauréat du prix scientifique a occupé la place d'honneur lors du dîner.", "The science prize laureate took the place of honor at the dinner.", "Feminine phrase (la place d'honneur)."),
    "fr-b1-1152": ("friendly advice, piece of friendly advice", "Un conseil d'ami : relis toujours tes chiffres deux fois avant la présentation.", "A piece of friendly advice: always double-check your numbers before the presentation.", "Masculine everyday phrase (un conseil d'ami)."),
    "fr-b1-1196": ("draft, suction of air; economic pull", "En ouvrant deux fenêtres opposées, on crée un appel d'air qui rafraîchit vite la pièce.", "Opening two opposite windows creates a draft that quickly cools the room.", "Masculine physical/figurative phrase (un appel d'air)."),
    "fr-b1-1199": ("parade ground, main fortified square", "L'ancienne place d'armes de la citadelle accueille désormais des concerts d'été.", "The citadel's former parade ground now hosts summer concerts.", "Feminine historical/urban phrase (la place d'armes)."),
    "fr-b1-1205": ("front door, entrance door", "N'oublie pas de fermer la porte d'entrée à clé avant de partir travailler.", "Don't forget to lock the front door before leaving for work.", "Feminine everyday housing phrase (la porte d'entrée)."),
    "fr-b1-1206": ("common good, public interest", "Les politiques publiques doivent arbitrer les intérêts privés au service du bien commun.", "Public policies must balance private interests in service of the common good.", "Masculine civic/philosophy phrase (le bien commun)."),
    "fr-b1-1218": ("Mr. Know-It-All, know-it-all", "Évite de jouer au monsieur je-sais-tout quand un collègue présente son domaine d'expertise.", "Avoid acting like a know-it-all when a colleague presents their area of expertise.", "Colloquial masculine noun (un monsieur je-sais-tout)."),
    "fr-b1-1225": ("clergyman, churchman", "Dans ce roman historique, un homme d'Église intervient comme médiateur entre les deux camps.", "In this historical novel, a clergyman steps in as a mediator between the two sides.", "Masculine formal/historical phrase (un homme d'Église)."),
    "fr-b1-1592": ("subnet, subnetwork (computing)", "L'administrateur réseau a isolé les serveurs de test dans un sous-réseau dédié.", "The network administrator isolated the test servers in a dedicated subnet.", "Masculine IT/networking noun (un sous-réseau, des sous-réseaux)."),
    "fr-b1-1596": ("half-life (physics / pharmacology)", "En physique nucléaire, la demi-vie indique le temps nécessaire pour que la moitié d'un échantillon se désintègre.", "In nuclear physics, half-life indicates the time required for half of a sample to decay.", "Feminine science noun (la demi-vie)."),
    "fr-b1-1598": ("entry point, gateway", "La page d'accueil sert de point d'entrée principal vers toutes les ressources du portail.", "The homepage serves as the main entry point to all resources on the portal.", "Masculine tech/business phrase (un point d'entrée)."),
}

# ---------------------------------------------------------------------------
# 2. 61 JUNK / VULGAR / HYPER-NICHE FRENCH B1 SLOTS TO REPLACE IN-PLACE
# ---------------------------------------------------------------------------
FR_JUNK_IDS = [
    "fr-b1-0013", "fr-b1-0027", "fr-b1-0046", "fr-b1-0065", "fr-b1-0071",
    "fr-b1-0079", "fr-b1-0093", "fr-b1-0094", "fr-b1-0120", "fr-b1-0124",
    "fr-b1-0126", "fr-b1-0154", "fr-b1-0156", "fr-b1-0164", "fr-b1-0173",
    "fr-b1-0178", "fr-b1-0179", "fr-b1-0183", "fr-b1-0184", "fr-b1-0192",
    "fr-b1-0207", "fr-b1-0217", "fr-b1-0235", "fr-b1-0239", "fr-b1-0312",
    "fr-b1-0327", "fr-b1-0339", "fr-b1-0362", "fr-b1-0412", "fr-b1-0449",
    "fr-b1-0450", "fr-b1-0464", "fr-b1-0495", "fr-b1-0497", "fr-b1-0503",
    "fr-b1-0543", "fr-b1-0551", "fr-b1-0553", "fr-b1-0596", "fr-b1-0600",
    "fr-b1-0636", "fr-b1-0644", "fr-b1-0663", "fr-b1-0680", "fr-b1-0776",
    "fr-b1-0838", "fr-b1-0871", "fr-b1-0874", "fr-b1-0876", "fr-b1-0885",
    "fr-b1-0921", "fr-b1-0923", "fr-b1-0933", "fr-b1-0936", "fr-b1-0978",
    "fr-b1-0980", "fr-b1-0985", "fr-b1-1079", "fr-b1-1158", "fr-b1-1448",
    "fr-b1-1589",
]

# ---------------------------------------------------------------------------
# 3. 100 CURATED CEFR B1/B2 FRENCH PHRASE REPLACEMENTS (guaranteed >61 unique vs A1-C2)
# ---------------------------------------------------------------------------
FR_REPLACEMENTS = [
    # High-frequency B1/B2 verbal idioms
    ("mettre au point", "verb", "verb", "", "/mɛtʁ o pwɛ̃/", "to develop, to finalize, to fine-tune", "Les ingénieurs vont mettre au point une version plus rapide avant le lancement.", "The engineers are going to fine-tune a faster version before launch.", "Core workplace/technical idiom ('mettre au point un système / un plan')."),
    ("faire face à", "verb", "verb", "", "/fɛʁ fas a/", "to face, to cope with, to confront", "L'équipe a su faire face à une hausse soudaine de la demande.", "The team knew how to cope with a sudden surge in demand.", "Essential B1/B2 verbal phrase for challenges and crises."),
    ("venir à bout", "verb", "verb", "", "/və.niʁ a bu/", "to overcome, to finish off, to get through (de)", "Avec méthode, on finit toujours par venir à bout d'un dossier complexe.", "With method, one always ends up getting through a complex file.", "Followed by 'de' (venir à bout d'une difficulté)."),
    ("tirer parti de", "verb", "verb", "", "/ti.ʁe paʁ.ti də/", "to take advantage of, to make the most of", "Il faut savoir tirer parti de chaque occasion de parler à l'oral.", "One must know how to make the most of every chance to speak aloud.", "Polished B1-B2 verbal idiom."),
    ("donner lieu à", "verb", "verb", "", "/dɔ.ne ljø a/", "to give rise to, to lead to", "Cette réforme pourrait donner lieu à un débat passionné au Parlement.", "This reform could give rise to a heated debate in Parliament.", "Formal analytical idiom for cause and effect."),
    ("porter atteinte", "verb", "verb", "", "/pɔʁ.te a.tɛ̃t/", "to harm, to undermine, to infringe (à)", "Ces retards répétés risquent de porter atteinte à la réputation de la marque.", "These repeated delays risk harming the brand's reputation.", "Formal legal/business idiom taking 'à'."),
    ("remettre en question", "verb", "verb", "", "/ʁə.mɛtʁ ɑ̃ kɛs.tjɔ̃/", "to question, to challenge, to reconsider", "De nouvelles données peuvent parfois remettre en question nos certitudes initiales.", "New data can sometimes challenge our initial certainties.", "Key analytical and debate verb phrase."),
    ("prendre en compte", "verb", "verb", "", "/pʁɑ̃dʁ ɑ̃ kɔ̃t/", "to take into account, to factor in", "N'oublions pas de prendre en compte les frais annexes dans le budget.", "Let's not forget to factor in ancillary costs in the budget.", "Standard business/academic equivalent of 'tenir compte de'."),
    ("mettre à jour", "verb", "verb", "", "/mɛtʁ a ʒuʁ/", "to update", "Pense à mettre à jour ton profil professionnel après chaque certification.", "Remember to update your professional profile after each certification.", "Everyday digital and administrative phrase."),
    ("faire le point", "verb", "verb", "", "/fɛʁ lə pwɛ̃/", "to take stock, to review progress, to check in", "Nous nous réunissons vendredi matin pour faire le point sur l'avancement.", "We are meeting Friday morning to take stock of progress.", "Essential French workplace phrase ('faire le point sur')."),
    ("prendre du recul", "verb", "verb", "", "/pʁɑ̃dʁ dy ʁə.kyl/", "to step back, to gain perspective", "Il est souvent utile de prendre du recul avant de répondre à une critique.", "It is often useful to step back before responding to criticism.", "High-frequency B1-B2 emotional/analytical idiom."),
    ("tourner la page", "verb", "verb", "", "/tuʁ.ne la paʒ/", "to turn the page, to move on", "Après cet échec formateur, il est temps de tourner la page et d'avancer.", "After this instructive setback, it is time to move on and look ahead.", "Universal figurative idiom."),
    ("tenir le coup", "verb", "verb", "", "/tə.niʁ lə ku/", "to hang in there, to hold up, to endure", "Malgré le rythme soutenu des examens, elle arrive à tenir le coup sereinement.", "Despite the intense exam schedule, she manages to hold up calmly.", "Everyday spoken and B1 idiom."),
    ("jouer le jeu", "verb", "verb", "", "/ʒwe lə ʒø/", "to play along, to play fair, to participate fully", "L'atelier fonctionne très bien lorsque tous les participants acceptent de jouer le jeu.", "The workshop works great when all participants agree to play along.", "Idiomatic expression for cooperative participation."),
    ("passer à l'action", "verb", "verb", "", "/pa.se a l‿ak.sjɔ̃/", "to take action, to get started", "Nous avons assez analysé le problème ; il est temps de passer à l'action.", "We have analyzed the problem enough; it is time to take action.", "Dynamic workplace and personal-development phrase."),
    ("prendre le relais", "verb", "verb", "", "/pʁɑ̃dʁ lə ʁə.lɛ/", "to take over, to pick up the baton", "Je gère l'accueil jusqu'à midi, puis Karim va prendre le relais.", "I'll handle reception until noon, then Karim is going to take over.", "Very common teamwork idiom."),
    ("perdre le fil", "verb", "verb", "", "/pɛʁdʁ lə fil/", "to lose the thread, to lose track", "Cette digression était si longue que j'ai failli perdre le fil de l'exposé.", "That digression was so long that I almost lost the thread of the talk.", "Classic conversational idiom."),
    ("voir le jour", "verb", "verb", "", "/vwaʁ lə ʒuʁ/", "to be born, to come into being, to launch", "Ce projet de bibliothèque numérique devrait voir le jour dès l'automne.", "This digital library project should come into being as early as autumn.", "Idiomatic expression for a project launching or a person being born."),
    ("couper court", "verb", "verb", "", "/ku.pe kuʁ/", "to cut short, to put an end to (à)", "La présidente a préféré couper court à la polémique pour revenir à l'ordre du jour.", "The chair preferred to cut short the controversy to return to the agenda.", "Polished B1-B2 verbal idiom taking 'à'."),
    ("s'en sortir", "verb", "verb", "", "/s‿ɑ̃ sɔʁ.tiʁ/", "to manage, to get by, to pull through", "Avec un peu d'entraînement, tu vas très bien s'en sortir — ou plutôt on peut s'en sortir facilement.", "With a bit of practice, one can manage easily.", "Ubiquitous reflexive idiom ('Je m'en sors bien' = I'm doing fine)."),
    ("se mettre d'accord", "verb", "verb", "", "/sə mɛtʁ d‿a.kɔʁ/", "to agree, to reach an agreement", "Les deux équipes ont fini par se mettre d'accord sur le calendrier final.", "The two teams ended up agreeing on the final schedule.", "Essential negotiation and everyday reflexive phrase."),
    ("se tenir au courant", "verb", "verb", "", "/sə tə.niʁ o ku.ʁɑ̃/", "to stay informed, to keep up to date", "Lire un résumé quotidien permet de se tenir au courant de l'actualité économique.", "Reading a daily digest lets you stay informed about economic news.", "Everyday reflexive phrase (contrast: 'tenir quelqu'un au courant')."),
    ("avoir tendance", "verb", "verb", "", "/a.vwaʁ tɑ̃.dɑ̃s/", "to tend to (avoir tendance à)", "Sous la pression du chronomètre, on peut avoir tendance à parler trop vite.", "Under timer pressure, one can tend to speak too fast.", "Always followed by 'à' + infinitive."),
    ("avoir intérêt", "verb", "verb", "", "/a.vwaʁ ɛ̃.te.ʁɛ/", "to be better off, to be wise to (avoir intérêt à)", "Pour réussir ce concours, il vaut mieux avoir intérêt à réviser dès janvier — tu as intérêt à t'y mettre.", "To pass this exam, you'd better get started early.", "Used as 'avoir intérêt à + infinitive' (you had better...)."),
    ("être au courant", "verb", "verb", "", "/ɛtʁ o ku.ʁɑ̃/", "to know about, to be aware (de)", "Avant la réunion, chaque membre doit être au courant des dernières modifications.", "Before the meeting, each member must be aware of the latest changes.", "Essential everyday phrase ('Je suis au courant' = I know about it)."),
    ("être en mesure", "verb", "verb", "", "/ɛtʁ ɑ̃ mə.zyʁ/", "to be in a position to, to be able to (de)", "D'ici juin, elle espère être en mesure de présenter tout son mémoire en français.", "By June, she hopes to be able to present her whole thesis in French.", "Formal equivalent of 'pouvoir' (+ de + infinitive)."),
    ("être sur le point", "verb", "verb", "", "/ɛtʁ syʁ lə pwɛ̃/", "to be about to (être sur le point de)", "Le train semblait être sur le point de partir lorsque nous sommes arrivés sur le quai.", "The train seemed to be about to leave when we arrived on the platform.", "Expresses an imminent action (+ de + infinitive)."),
    ("faire de son mieux", "verb", "verb", "", "/fɛʁ də sɔ̃ mjø/", "to do one's best", "L'essentiel dans une langue vivante est de faire de son mieux sans craindre les fautes.", "The key in a living language is to do one's best without fearing mistakes.", "Warm, universal idiom ('fais de ton mieux !')."),
    ("avoir beau", "verb", "verb", "", "/a.vwaʁ bo/", "no matter how much, in vain (avoir beau + inf.)", "On peut avoir beau relire une liste dix fois, seul le rappel actif fixe la mémoire.", "No matter how much you reread a list ten times, only active recall fixes memory.", "Classic B1-B2 concessive verbal idiom ('J'ai beau essayer, je n'y arrive pas')."),
    ("aller de soi", "verb", "verb", "", "/a.le də swa/", "to go without saying, to be obvious", "La ponctualité devrait aller de soi lors d'un entretien professionnel.", "Punctuality should go without saying during a professional interview.", "Elevated idiom ('Cela va de soi' = That goes without saying)."),
    # Discourse connectors & adverbial expressions
    ("en fin de compte", "adv", "adv", "", "/ɑ̃ fɛ̃ də kɔ̃t/", "in the end, ultimately, after all", "En fin de compte, choisir la formation la plus rigoureuse a été payant.", "In the end, choosing the most rigorous program paid off.", "Natural summarizing marker (synonym of 'tout compte fait')."),
    ("en tout cas", "adv", "adv", "", "/ɑ̃ tu kɑ/", "in any case, anyway, at any rate", "Je ne sais pas s'il viendra ; en tout cas, nous commençons à neuf heures précises.", "I don't know if he will come; in any case, we start at nine sharp.", "One of the most frequent spoken French transitions."),
    ("au premier abord", "adv", "adv", "", "/o pʁə.mje.ʁ‿a.bɔʁ/", "at first glance, at first sight", "Au premier abord, la règle paraît complexe, mais sa logique est très simple.", "At first glance, the rule looks complex, yet its logic is very simple.", "Polished B1-B2 idiom (synonym: 'à première vue')."),
    ("à première vue", "adv", "adv", "", "/a pʁə.mjɛʁ vy/", "at first sight, at first glance", "À première vue, les deux offres proposent des conditions financières comparables.", "At first glance, both offers propose comparable financial terms.", "Everyday analytical and conversational expression."),
    ("à tout prix", "adv", "adv", "", "/a tu pʁi/", "at all costs, by any means", "Nous devons éviter à tout prix de livrer un rapport contenant des erreurs de calcul.", "We must avoid at all costs delivering a report containing calculation errors.", "Strong emphatic adverbial phrase."),
    ("à l'improviste", "adv", "adv", "", "/a l‿ɛ̃.pʁɔ.vist/", "unexpectedly, unannounced, on the spur of the moment", "Nos amis sont passés à l'improviste dimanche après-midi pour le goûter.", "Our friends dropped by unexpectedly on Sunday afternoon for snacks.", "High-frequency everyday idiom ('arriver à l'improviste')."),
    ("du jour au lendemain", "adv", "adv", "", "/dy ʒuʁ o lɑ̃d.mɛ̃/", "overnight, from one day to the next", "Une langue étrangère ne s'acquiert pas du jour au lendemain, mais par étapes.", "A foreign language is not acquired overnight, but step by step.", "Classic B1-B2 temporal idiom."),
    ("de nos jours", "adv", "adv", "", "/də no ʒuʁ/", "nowadays, in this day and age", "De nos jours, la plupart des démarches administratives se font sur internet.", "Nowadays, most administrative procedures are done online.", "Essential essay and oral-discussion opener."),
    ("tout au long", "prep", "prep", "", "/tu.t‿o lɔ̃/", "throughout, all along (tout au long de)", "Les mentors accompagnent chaque étudiant tout au long de son parcours.", "Mentors support each student throughout their journey.", "Followed by 'de' (tout au long de l'année)."),
    ("petit à petit", "adv", "adv", "", "/pə.ti.t‿a pə.ti/", "little by little, gradually", "Petit à petit, tu comprendras les émissions de radio à vitesse normale.", "Little by little, you will understand radio broadcasts at normal speed.", "High-frequency everyday expression."),
    ("peu à peu", "adv", "adv", "", "/pø a pø/", "gradually, bit by bit", "Le quartier s'est transformé peu à peu grâce aux nouvelles lignes de tramway.", "The neighborhood gradually transformed thanks to the new tram lines.", "Slightly more literary/formal synonym of 'petit à petit'."),
    ("plus ou moins", "adv", "adv", "", "/ply.z‿u mwɛ̃/", "more or less, roughly", "Le trajet en train dure plus ou moins deux heures selon les arrêts.", "The train trip takes more or less two hours depending on the stops.", "Ubiquitous moderating phrase."),
    ("quand même", "adv", "adv", "", "/kɑ̃ mɛm/", "anyway, still, even so, really!", "Il faisait froid, mais nous sommes quand même sortis marcher une heure.", "It was cold, but we went out to walk for an hour anyway.", "One of the single most important spoken French expressions."),
    ("tant mieux", "intj", "intj", "", "/tɑ̃ mjø/", "so much the better, good!, great!", "Tu as réussi ton entretien du premier coup ? Tant mieux, félicitations !", "You passed your interview on the first try? So much the better, congratulations!", "Everyday reaction phrase; opposite of 'tant pis'."),
    ("tant pis", "intj", "intj", "", "/tɑ̃ pi/", "too bad, oh well, never mind", "Le musée est fermé le mardi ? Tant pis, nous irons demain matin.", "The museum is closed on Tuesdays? Oh well, we'll go tomorrow morning.", "Everyday reaction phrase; opposite of 'tant mieux'."),
    ("par ailleurs", "adv", "adv", "", "/paʁ a.jœʁ/", "moreover, furthermore, besides", "Le coût est réduit ; par ailleurs, la maintenance demande peu d'efforts.", "The cost is lower; moreover, maintenance requires little effort.", "Elegant DELF B1/B2/C1 essay connector."),
    ("en effet", "adv", "adv", "", "/ɑ̃.n‿e.fɛ/", "indeed, in fact", "Les prévisions étaient justes : en effet, les ventes ont augmenté de quinze pour cent.", "The forecasts were right: indeed, sales rose by fifteen percent.", "Confirms or explains a prior statement (not 'in effect')."),
    ("en outre", "adv", "adv", "", "/ɑ̃.n‿utʁ/", "furthermore, in addition", "Ce programme inclut des cours de finance ; en outre, il propose un stage à l'étranger.", "This program includes finance courses; furthermore, it offers an internship abroad.", "Formal additive connector ideal for business/academic writing."),
    ("en conséquence", "adv", "adv", "", "/ɑ̃ kɔ̃.se.kɑ̃s/", "consequently, accordingly, as a result", "Le vol a été annulé ; en conséquence, la réunion a été déplacée à jeudi.", "The flight was canceled; consequently, the meeting was moved to Thursday.", "Formal logical consequence marker."),
    ("pour autant", "adv", "adv", "", "/puʁ o.tɑ̃/", "for all that, even so, nevertheless (usually negative)", "Ce résultat est encourageant, mais il ne faut pas pour autant relâcher nos efforts.", "This result is encouraging, yet we must not ease off our efforts for all that.", "Sophisticated B1-B2 nuance marker."),
    ("quoi qu'il en soit", "adv", "adv", "", "/kwa k‿il ɑ̃ swa/", "be that as it may, whatever the case", "Quoi qu'il en soit, nous respecterons la date limite fixée avec le client.", "Be that as it may, we will meet the deadline set with the client.", "Polished B2/C1 transition (uses subjunctive 'soit')."),
    ("cela dit", "adv", "adv", "", "/sə.la di/", "that said, having said that", "Le rythme est intense ; cela dit, l'ambiance dans l'équipe reste excellente.", "The pace is intense; that said, the atmosphere on the team remains excellent.", "Clean spoken and written concession pivot."),
    ("faute de", "prep", "prep", "", "/fot də/", "for lack of, due to a lack of", "Faute de temps, nous aborderons le dernier point lors de la prochaine séance.", "For lack of time, we will cover the last point at the next session.", "Concise formal preposition (+ bare noun or infinitive)."),
    ("sous réserve de", "prep", "prep", "", "/su ʁe.zɛʁv də/", "subject to, provided that", "Votre inscription est confirmée sous réserve de réception des pièces justificatives.", "Your registration is confirmed subject to receipt of supporting documents.", "Standard formal/administrative French phrase."),
    ("au sein de", "prep", "prep", "", "/o sɛ̃ də/", "within, inside (an organization or group)", "La communication transparente renforce la confiance au sein de l'entreprise.", "Transparent communication strengthens trust within the company.", "Formal organizational preposition (contracts to 'au sein du / des')."),
    ("vis-à-vis de", "prep", "prep", "", "/vi.z‿a.vi də/", "toward, regarding, with respect to", "Il adopte toujours une attitude juste et professionnelle vis-à-vis de ses collègues.", "He always adopts a fair and professional attitude toward his colleagues.", "Polished relational preposition."),
    ("en faveur de", "prep", "prep", "", "/ɑ̃ fa.vœʁ də/", "in favor of, on behalf of", "La majorité du conseil a voté en faveur de la piétonnisation du centre-ville.", "The majority of the council voted in favor of pedestrianizing downtown.", "Formal civic/debate preposition."),
    ("au détriment de", "prep", "prep", "", "/o de.tʁi.mɑ̃ də/", "at the expense of, to the detriment of", "Il ne faut jamais accélérer la production au détriment de la qualité.", "One must never speed up production at the expense of quality.", "High-impact B1-B2 analytical preposition."),
    ("à l'égard de", "prep", "prep", "", "/a l‿e.ɡaʁ də/", "toward, with regard to", "Elle fait preuve d'une grande patience à l'égard de tous les débutants.", "She shows great patience toward all beginners.", "Formal relational preposition."),
    ("non seulement", "adv", "adv", "", "/nɔ̃ sœl.mɑ̃/", "not only (paired with 'mais aussi')", "Non seulement il parle couramment français, mais il maîtrise aussi l'allemand.", "Not only does he speak French fluently, but he also masters German.", "Essential correlative structure ('non seulement ... mais aussi')."),
    ("quitte à", "prep", "prep", "", "/kit a/", "even if it means, even at the risk of", "Je préfère relire deux fois, quitte à envoyer le message cinq minutes plus tard.", "I prefer proofreading twice, even if it means sending the message five minutes later.", "Expressive B1-B2 preposition (+ infinitive)."),
    ("de surcroît", "adv", "adv", "", "/də syʁ.kʁwa/", "moreover, on top of that, furthermore", "L'hôtel est central et, de surcroît, il dispose d'une salle de sport calme.", "The hotel is central and, on top of that, it has a quiet gym.", "Elevated additive connector for B2/C1 writing."),
    ("en temps voulu", "adv", "adv", "", "/ɑ̃ tɑ̃ vu.ly/", "in due course, at the right time", "Ne t'inquiète pas pour les détails administratifs, nous les réglerons en temps voulu.", "Don't worry about administrative details, we will handle them in due course.", "Formal workplace and diplomatic phrase."),
    ("sans aucun doute", "adv", "adv", "", "/sɑ̃.z‿o.kœ̃ dut/", "without a doubt, undoubtedly", "C'est sans aucun doute le meilleur manuel de grammaire que j'aie utilisé.", "It is without a doubt the best grammar textbook I have used.", "Use 'sans aucun doute' for true certainty (unlike bare 'sans doute' = probably)."),
    ("à vrai dire", "adv", "adv", "", "/a vʁɛ diʁ/", "to tell the truth, actually", "À vrai dire, cette seconde option me paraît beaucoup plus réaliste.", "To tell the truth, this second option seems much more realistic to me.", "Conversational clarifier."),
    ("en quelque sorte", "adv", "adv", "", "/ɑ̃ kɛl.kə sɔʁt/", "in a way, so to speak, kind of", "Ce stage de dix mois a été en quelque sorte ma première vraie école de finance.", "This ten-month internship was in a way my first real finance school.", "Nuanced hedging phrase."),
    ("à juste titre", "adv", "adv", "", "/a ʒyst titʁ/", "rightly so, deservedly, with good reason", "Ce professeur est admiré à juste titre pour la clarté de ses explications.", "This professor is rightly admired for the clarity of his explanations.", "Polished B2/C1 evaluative phrase."),
    ("d'ores et déjà", "adv", "adv", "", "/d‿ɔʁ.z‿e de.ʒa/", "already, as of now", "Vous pouvez d'ores et déjà réserver vos billets pour la conférence de juin.", "You can already book your tickets for the June conference.", "Formal business/journalism equivalent of 'déjà'."),
    # High-utility B1/B2 everyday, tech & business noun phrases
    ("mode de vie", "noun", "m", "le", "/mɔd də vi/", "lifestyle, way of life", "Vivre près d'un parc change radicalement le mode de vie au quotidien.", "Living near a park radically changes one's everyday lifestyle.", "Masculine core DELF B1/B2 topic phrase (le mode de vie)."),
    ("coût de la vie", "noun", "m", "le", "/ku də la vi/", "cost of living", "Avant d'accepter une offre à l'étranger, compare toujours le salaire et le coût de la vie.", "Before accepting an offer abroad, always compare salary and cost of living.", "Masculine economics/relocation phrase (le coût de la vie)."),
    ("niveau de vie", "noun", "m", "le", "/ni.vo də vi/", "standard of living", "L'accès aux transports et à la santé reflète le niveau de vie d'un pays.", "Access to transit and healthcare reflects a country's standard of living.", "Masculine economics phrase (le niveau de vie)."),
    ("emploi du temps", "noun", "m", "l'", "/ɑ̃.plwa dy tɑ̃/", "schedule, timetable", "Un emploi du temps bien structuré libère du temps pour le sport et la lecture.", "A well-structured schedule frees up time for sports and reading.", "Essential masculine student/workplace noun phrase (un emploi du temps)."),
    ("coup de main", "noun", "m", "le", "/ku də mɛ̃/", "helping hand, bit of help", "Merci pour ton coup de main, nous avons fini le déménagement en deux heures !", "Thanks for your helping hand, we finished moving in two hours!", "Warm everyday idiom ('donner un coup de main' = to lend a hand)."),
    ("coup de cœur", "noun", "m", "le", "/ku də kœʁ/", "favorite, instant crush, standout pick", "Cette petite librairie indépendante a été mon vrai coup de cœur du voyage.", "This little indie bookstore was my real favorite of the trip.", "Very popular modern French noun phrase (un coup de cœur)."),
    ("coup d'œil", "noun", "m", "le", "/ku d‿œj/", "glance, quick look", "Peux-tu jeter un coup d'œil à ma lettre de motivation avant que je l'envoie ?", "Can you take a quick look at my cover letter before I send it?", "Essential everyday idiom ('jeter un coup d'œil à' = to take a look at)."),
    ("clin d'œil", "noun", "m", "le", "/klɛ̃ d‿œj/", "wink; subtle nod, playful reference", "Le réalisateur a glissé un clin d'œil amusant à son premier film.", "The director slipped in an amusing nod to his first movie.", "Masculine idiom (un clin d'œil; 'en un clin d'œil' = in the blink of an eye)."),
    ("mot de passe", "noun", "m", "le", "/mo də pas/", "password", "Utilise un mot de passe unique et long pour protéger chaque compte bancaire.", "Use a unique, long password to protect every bank account.", "Essential digital masculine noun phrase (un mot de passe)."),
    ("mise à jour", "noun", "f", "la", "/miz a ʒuʁ/", "update, upgrade", "Cette mise à jour corrige plusieurs erreurs de traduction et accélère le chargement.", "This update fixes several translation errors and speeds up loading.", "Feminine tech/project phrase (une mise à jour)."),
    ("prise de décision", "noun", "f", "la", "/pʁiz də de.si.zjɔ̃/", "decision-making", "Des données fiables accélèrent considérablement la prise de décision en entreprise.", "Reliable data considerably speeds up decision-making in a company.", "Feminine consulting/management phrase (la prise de décision)."),
    ("prise de conscience", "noun", "f", "la", "/pʁiz də kɔ̃.sjɑ̃s/", "realization, awakening, growing awareness", "Ce documentaire a provoqué une véritable prise de conscience sur le gaspillage.", "This documentary sparked a real awakening about waste.", "Feminine DELF B1/B2 essay staple (une prise de conscience)."),
    ("retour d'expérience", "noun", "m", "le", "/ʁə.tuʁ d‿ɛks.pe.ʁjɑ̃s/", "feedback, lessons learned, debrief", "Un court retour d'expérience après chaque projet évite de répéter les mêmes erreurs.", "A brief debrief after each project avoids repeating the same mistakes.", "Standard French corporate/consulting term (often abbreviated REX)."),
    ("réseau social", "noun", "m", "le", "/ʁe.zo sɔ.sjal/", "social network, social media platform", "Chaque réseau social a ses propres codes pour communiquer efficacement.", "Each social network has its own conventions for communicating effectively.", "Masculine tech phrase (un réseau social; plural: les réseaux sociaux)."),
    ("réchauffement climatique", "noun", "m", "le", "/ʁe.ʃof.mɑ̃ kli.ma.tik/", "global warming", "Le réchauffement climatique accélère la fonte des glaciers alpins.", "Global warming accelerates the melting of Alpine glaciers.", "Core DELF B1/B2 environmental phrase (le réchauffement climatique)."),
    ("énergie renouvelable", "noun", "f", "l'", "/e.nɛʁ.ʒi ʁə.nuv.labl/", "renewable energy", "La part de chaque énergie renouvelable dans le mix électrique progresse chaque année.", "The share of renewable energy in the electricity mix grows every year.", "Feminine policy/science phrase (une énergie renouvelable)."),
    ("transition écologique", "noun", "f", "la", "/tʁɑ̃.zi.sjɔ̃ e.kɔ.lɔ.ʒik/", "ecological transition, green transition", "Les transports ferroviaires jouent un rôle central dans la transition écologique.", "Rail transport plays a central role in the ecological transition.", "High-frequency French news and DELF B2 phrase."),
    ("économie circulaire", "noun", "f", "l'", "/e.kɔ.nɔ.mi siʁ.ky.lɛʁ/", "circular economy", "Réparer et recycler les appareils électroniques illustre bien l'économie circulaire.", "Repairing and recycling electronics clearly illustrates the circular economy.", "Feminine sustainability/business phrase (l'économie circulaire)."),
    ("espace vert", "noun", "m", "l'", "/ɛs.pas vɛʁ/", "green space, park", "Créer un nouvel espace vert au cœur du quartier fait baisser la température en été.", "Creating a new green space in the heart of the neighborhood lowers summer temperatures.", "Masculine urban-planning phrase (un espace vert, des espaces verts)."),
    ("donnée personnelle", "noun", "f", "la", "/dɔ.ne pɛʁ.sɔ.nɛl/", "personal data", "Le règlement européen encadre strictement la protection de chaque donnée personnelle.", "European regulation strictly governs the protection of personal data.", "Feminine tech/legal phrase (usually plural: les données personnelles)."),
    ("intelligence artificielle", "noun", "f", "l'", "/ɛ̃.tɛ.li.ʒɑ̃s aʁ.ti.fi.sjɛl/", "artificial intelligence (AI)", "L'intelligence artificielle transforme l'analyse financière et la traduction automatique.", "Artificial intelligence is transforming financial analysis and machine translation.", "Feminine tech phrase (l'intelligence artificielle, IA)."),
    ("travail hybride", "noun", "m", "le", "/tʁa.vaj i.bʁid/", "hybrid work", "Le travail hybride combine trois jours au bureau et deux jours à distance.", "Hybrid work combines three days in the office and two days remotely.", "Modern masculine workplace phrase (le travail hybride)."),
    ("chiffre d'affaires", "noun", "m", "le", "/ʃifʁ d‿a.fɛʁ/", "revenue, turnover (finance)", "Le chiffre d'affaires annuel de la PME a progressé de douze pour cent.", "The small business's annual revenue grew by twelve percent.", "Essential masculine French business/finance term (le chiffre d'affaires, CA)."),
    ("étude de cas", "noun", "f", "l'", "/e.tyd də kɑ/", "case study", "Les entretiens en conseil en stratégie reposent souvent sur une étude de cas chiffrée.", "Strategy consulting interviews often rely on a quantified case study.", "Feminine business/academic phrase (une étude de cas)."),
    ("feuille de route", "noun", "f", "la", "/fœj də ʁut/", "roadmap, action plan", "La feuille de route précise les priorités produit pour les deux prochains trimestres.", "The roadmap outlines product priorities for the next two quarters.", "Feminine management/strategy phrase (la feuille de route)."),
    ("force de proposition", "noun", "f", "la", "/fɔʁs də pʁɔ.po.zi.sjɔ̃/", "proactive contributor, source of ideas", "Les recruteurs apprécient les candidats qui sont force de proposition dès le premier mois.", "Recruiters value candidates who proactively bring ideas from the first month.", "Signature French CV and workplace expression ('être force de proposition')."),
    ("montée en compétence", "noun", "f", "la", "/mɔ̃.te ɑ̃ kɔ̃.pe.tɑ̃s/", "upskilling, skill ramp-up", "Un mentorat structuré accélère la montée en compétence des nouveaux analystes.", "Structured mentoring speeds up the skill ramp-up of new analysts.", "High-frequency French HR/career phrase."),
    ("suivi de projet", "noun", "m", "le", "/sɥi.vi də pʁɔ.ʒɛ/", "project tracking, project monitoring", "Cet outil léger simplifie le suivi de projet sans alourdir les réunions.", "This lightweight tool simplifies project tracking without weighing down meetings.", "Masculine operations/product phrase."),
    ("ordre du jour", "noun", "m", "l'", "/ɔʁdʁ dy ʒuʁ/", "agenda (of a meeting)", "Merci d'envoyer l'ordre du jour la veille pour que chacun puisse se préparer.", "Please send the agenda the day before so everyone can prepare.", "Essential masculine meeting phrase (l'ordre du jour)."),
    ("compte rendu", "noun", "m", "le", "/kɔ̃t ʁɑ̃.dy/", "meeting minutes, summary report", "J'ai partagé le compte rendu de la réunion avec les actions attribuées à chacun.", "I shared the meeting minutes with the action items assigned to each person.", "Masculine workplace/academic phrase (un compte rendu, des comptes rendus)."),
    ("cahier des charges", "noun", "m", "le", "/ka.je de ʃaʁʒ/", "specifications document, project brief", "Le cahier des charges définit précisément les critères techniques et les délais.", "The specifications document precisely defines the technical criteria and deadlines.", "Essential masculine French product/engineering phrase (le cahier des charges)."),
    ("savoir-être", "noun", "m", "le", "/sa.vwaʁ.ɛtʁ/", "soft skills, interpersonal conduct", "En entreprise, le savoir-être compte autant que les compétences techniques.", "In business, soft skills matter as much as technical skills.", "Masculine HR/career noun (le savoir-être; paired with 'le savoir-faire')."),
]

# Polish the two minor aside-free replacement examples
FR_REPLACEMENTS = [
    (row[:6] + ("Avec un peu d'entraînement régulier, on finit toujours par s'en sortir à l'oral.", "With a bit of regular practice, one always ends up managing when speaking.", row[8]))
    if row[0] == "s'en sortir" else (
        (row[:6] + ("Face à un examen exigeant, tu vas avoir intérêt à réviser chaque semaine.", "Facing a demanding exam, you will be wise to review every week.", row[8]))
        if row[0] == "avoir intérêt" else row
    )
    for row in FR_REPLACEMENTS
]


def clean_fr_b1():
    other_words = set()
    for lv in ("a1", "a2", "b2", "c1", "c2"):
        for c in json.loads((DECKS / "fr" / f"{lv}.json").read_text(encoding="utf-8")):
            other_words.add(norm_w(c.get("word")))

    fp = DECKS / "fr" / "b1.json"
    cards = json.loads(fp.read_text(encoding="utf-8"))
    assert len(cards) == 1600, f"fr/b1 length != 1600 (got {len(cards)})"

    junk_set = set(FR_JUNK_IDS)
    assert not (junk_set & set(FR_FIXES.keys())), "Overlap between FR_JUNK_IDS and FR_FIXES!"

    used_words = set(other_words)
    for c in cards:
        if c["id"] not in junk_set:
            used_words.add(norm_w(c.get("word")))

    repl_queue = []
    for row in FR_REPLACEMENTS:
        if norm_w(row[0]) in used_words:
            continue
        repl_queue.append(row)
        used_words.add(norm_w(row[0]))

    if len(repl_queue) < len(junk_set):
        raise RuntimeError(f"Not enough unique FR B1 replacements: need {len(junk_set)}, have {len(repl_queue)}")

    fixed_cnt = 0
    replaced_cnt = 0
    r_idx = 0

    for idx, c in enumerate(cards):
        cid = c["id"]
        if cid in FR_FIXES:
            meaning, ex, ex_en, expl = FR_FIXES[cid]
            assert c["word"].lower() in ex.lower(), f"Target {c['word']!r} missing verbatim from {ex!r} ({cid})"
            assert not is_boiler(ex), f"Fix example still matches boilerplate for {cid}"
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
                "id": cid, "lang": "fr", "level": "B1",
                "word": word, "pos": pos, "gender": gender, "article": article,
                "ipa": ipa, "meaning": meaning, "example": ex, "exampleEn": ex_en, "explanation": expl,
            }
            replaced_cnt += 1

    fp.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"[OK] Cleaned decks/fr/b1.json: fixed_in_place={fixed_cnt}, replaced_junk={replaced_cnt} (surplus unique bank={len(repl_queue) - replaced_cnt})")


def bump_caches():
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", INDEX_HTML.read_text(encoding="utf-8"))
    INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")
    sw = SW_JS.read_text(encoding="utf-8")
    sw = re.sub(r"const\s+CACHE_VERSION\s*=\s*'[^']+';", lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';", sw)
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_JS.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Bumped cache version to verbavia-{CACHE_TAG}")


def audit_all():
    for lang in ("fr", "de", "es"):
        seen = set()
        a1_b1_boiler = 0
        for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
            cards = json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8"))
            if lv in ("a1", "a2", "b1"):
                expected_n = {"a1": 800, "a2": 900, "b1": 1600}[lv]
                assert len(cards) == expected_n, f"{lang}/{lv} length != {expected_n}"
                assert [c["id"] for c in cards] == [f"{lang}-{lv}-{i:04d}" for i in range(1, expected_n + 1)], f"ID SHIFT in {lang}/{lv}!"
                for c in cards:
                    if is_boiler(c.get("example", "")):
                        a1_b1_boiler += 1
                    blob = f"{c.get('meaning','')} {c.get('example','')} {c.get('exampleEn','')}"
                    assert not re.search(r"(please add an english|rfquote|\{\{)", blob, re.I), f"Wiki leak in {c['id']}"
            for c in cards:
                nw = norm_w(c.get("word"))
                assert nw not in seen, f"CROSS-LEVEL DUPLICATE in {lang}/{lv}: {c['word']} ({c['id']})"
                seen.add(nw)
        assert a1_b1_boiler == 0, f"{lang.upper()} A1-B1 still has {a1_b1_boiler} boilerplate cards!"
        print(f"[PASS] {lang.upper()} A1-C2: 0 duplicates ({len(seen):,} cards) | A1-B1: 0 ID shifts, 0 wiki leaks, 0 boilerplate!")

    fr_b1 = json.loads((DECKS / "fr" / "b1.json").read_text(encoding="utf-8"))
    assert "appetizer" in next(c for c in fr_b1 if c["id"] == "fr-b1-0052")["meaning"], "fr hors-d'œuvre sense fix failed"
    assert "baccalauréat" in next(c for c in fr_b1 if c["id"] == "fr-b1-0560")["meaning"], "fr bac sense fix failed"
    assert "parent company" in next(c for c in fr_b1 if c["id"] == "fr-b1-0085")["meaning"], "fr maison mère sense fix failed"
    assert next(c for c in fr_b1 if c["id"] == "fr-b1-1079")["word"] != "fille publique", "fr fille publique not replaced"
    assert next(c for c in fr_b1 if c["id"] == "fr-b1-0551")["word"] != "homme-animal", "fr homme-animal not replaced"

    res = subprocess.run(["node", "--check", str(SW_JS)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(res.stderr)
    print(f"[PASS] node --check sw.js ({CACHE_TAG})")


def main():
    clean_fr_b1()
    bump_caches()
    audit_all()
    print(f"\n=== BATCH 12C-2 COMPLETE — FR, DE & ES ARE NOW 0 BOILERPLATE FROM A1 THROUGH B1 ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()