#!/usr/bin/env python3
r"""
VerbaVia Batch 9E: Guided A1-A2 Thematic Units (ID-Safe Overlay) + Confusable Pairs Clinic
- Creates js/units-confusables.js:
    1. 8 Guided A1-A2 Thematic Units per language (FR/DE/ES) overlaid dynamically on decks/{lang}/a1.json & a2.json
       with 0 card ID changes, live mastery progress bars, and 1-tap Flashcards unit study mode.
    2. Confusable Pairs Clinic: 24 high-yield pairs (8 per language, 96 original contrast drills)
       with Mixed-10 or Single-Pair mode, audio/0.75x, immediate grammar rationale, +20 XP,
       and synced VV.state.confusableStats.
- Patches js/app-core.js (activeUnit support, Unit exit badge, Home Hub buttons),
  index.html (#modal-units-clinic + script tag), and sw.js (20261228b9e).
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
UNITS_JS = ROOT / "js" / "units-confusables.js"
CORE_PATH = ROOT / "js" / "app-core.js"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261228b9e"


UNITS_CONFUSABLES_CODE = r'''/* VerbaVia Batch 9E: Guided A1-A2 Thematic Units & Confusable Pairs Clinic (FR / DE / ES) */
(function () {
  const VV = (window.VV = window.VV || {});
  if (VV.unitsClinic && VV.unitsClinic._v9e) return;

  const UNIT_DEFS = [
    {
      id: 'greetings',
      title: '1. Greetings & Essentials',
      desc: 'Politeness, pronouns, questions & survival phrases.',
      posHints: ['intj', 'pron'],
      enKw: ['hello', 'hi', 'goodbye', 'bye', 'please', 'thank', 'sorry', 'excuse', 'yes', 'no', 'welcome', 'name', 'who', 'what', 'where', 'when', 'why', 'how', 'mr', 'mrs', 'sir', 'madam', 'good morning', 'good evening', 'good night'],
      seeds: {
        fr: ['bonjour', 'salut', 'bonsoir', 'merci', 'pardon', 'oui', 'non', 'au revoir', 'comment', 'pourquoi', 'quand', 'qui', 'quoi', 'nom', 'prénom', 'monsieur', 'madame', 'bienvenue'],
        de: ['hallo', 'tschüss', 'danke', 'bitte', 'ja', 'nein', 'entschuldigung', 'name', 'wer', 'was', 'wo', 'wann', 'warum', 'wie', 'herr', 'frau', 'willkommen', 'guten morgen', 'guten tag'],
        es: ['hola', 'adiós', 'gracias', 'por favor', 'perdón', 'sí', 'no', 'nombre', 'quién', 'qué', 'dónde', 'cuándo', 'por qué', 'cómo', 'señor', 'señora', 'buenos días', 'buenas noches']
      }
    },
    {
      id: 'people',
      title: '2. People, Family & Home',
      desc: 'Relatives, friends, rooms, furniture & everyday objects.',
      posHints: ['noun'],
      enKw: ['mother', 'father', 'mom', 'dad', 'parent', 'sister', 'brother', 'family', 'child', 'son', 'daughter', 'baby', 'husband', 'wife', 'friend', 'man', 'woman', 'boy', 'girl', 'person', 'people', 'neighbor', 'house', 'home', 'room', 'apartment', 'kitchen', 'bed', 'table', 'chair', 'door', 'window', 'key', 'garden', 'floor', 'wall'],
      seeds: {
        fr: ['mère', 'père', 'sœur', 'frère', 'famille', 'enfant', 'fils', 'fille', 'ami', 'homme', 'femme', 'gens', 'personne', 'maison', 'chambre', 'appartement', 'cuisine', 'lit', 'table', 'chaise', 'porte', 'fenêtre', 'clé', 'jardin'],
        de: ['mutter', 'vater', 'schwester', 'bruder', 'familie', 'kind', 'sohn', 'tochter', 'freund', 'mann', 'frau', 'mensch', 'leute', 'haus', 'zimmer', 'wohnung', 'küche', 'bett', 'tisch', 'stuhl', 'tür', 'fenster', 'schlüssel', 'garten'],
        es: ['madre', 'padre', 'hermana', 'hermano', 'familia', 'niño', 'hijo', 'hija', 'amigo', 'hombre', 'mujer', 'persona', 'gente', 'casa', 'habitación', 'piso', 'cocina', 'cama', 'mesa', 'silla', 'puerta', 'ventana', 'llave', 'jardín']
      }
    },
    {
      id: 'food',
      title: '3. Café, Food & Shopping',
      desc: 'Ordering drinks, meals, ingredients, prices & markets.',
      posHints: ['noun'],
      enKw: ['water', 'coffee', 'tea', 'milk', 'wine', 'beer', 'juice', 'bread', 'cheese', 'meat', 'fish', 'chicken', 'egg', 'fruit', 'apple', 'vegetable', 'salad', 'soup', 'cake', 'sugar', 'salt', 'breakfast', 'lunch', 'dinner', 'meal', 'food', 'eat', 'drink', 'hungry', 'thirsty', 'restaurant', 'café', 'menu', 'bill', 'price', 'money', 'euro', 'shop', 'store', 'market', 'buy', 'pay', 'cheap', 'expensive'],
      seeds: {
        fr: ['eau', 'café', 'thé', 'lait', 'vin', 'pain', 'fromage', 'viande', 'poisson', 'œuf', 'fruit', 'pomme', 'légume', 'salade', 'soupe', 'sucre', 'sel', 'repas', 'manger', 'boire', 'faim', 'soif', 'restaurant', 'prix', 'argent', 'magasin', 'marché', 'acheter', 'payer'],
        de: ['wasser', 'kaffee', 'tee', 'milch', 'wein', 'bier', 'brot', 'käse', 'fleisch', 'fisch', 'ei', 'obst', 'apfel', 'gemüse', 'salat', 'suppe', 'zucker', 'salz', 'essen', 'trinken', 'hunger', 'durst', 'restaurant', 'preis', 'geld', 'laden', 'markt', 'kaufen', 'bezahlen'],
        es: ['agua', 'café', 'té', 'leche', 'vino', 'pan', 'queso', 'carne', 'pescado', 'huevo', 'fruta', 'manzana', 'verdura', 'ensalada', 'sopa', 'azúcar', 'sal', 'comida', 'comer', 'beber', 'hambre', 'sed', 'restaurante', 'precio', 'dinero', 'tienda', 'mercado', 'comprar', 'pagar']
      }
    },
    {
      id: 'time',
      title: '4. Time, Numbers & Weather',
      desc: 'Days, seasons, clocks, counting & sky conditions.',
      posHints: ['num', 'noun', 'adv'],
      enKw: ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'hundred', 'thousand', 'first', 'second', 'third', 'time', 'hour', 'minute', 'day', 'week', 'month', 'year', 'today', 'tomorrow', 'yesterday', 'morning', 'evening', 'night', 'noon', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'spring', 'summer', 'autumn', 'winter', 'always', 'never', 'often', 'sometimes', 'soon', 'early', 'late', 'weather', 'sun', 'rain', 'snow', 'wind', 'cold', 'hot', 'warm'],
      seeds: {
        fr: ['un', 'deux', 'trois', 'quatre', 'cinq', 'dix', 'cent', 'temps', 'heure', 'minute', 'jour', 'semaine', 'mois', 'an', 'année', 'aujourd\'hui', 'demain', 'hier', 'matin', 'soir', 'nuit', 'toujours', 'jamais', 'souvent', 'soleil', 'pluie', 'neige', 'froid', 'chaud'],
        de: ['eins', 'zwei', 'drei', 'vier', 'fünf', 'zehn', 'hundert', 'zeit', 'stunde', 'minute', 'tag', 'woche', 'monat', 'jahr', 'heute', 'morgen', 'gestern', 'abend', 'nacht', 'immer', 'nie', 'oft', 'wetter', 'sonne', 'regen', 'schnee', 'kalt', 'warm'],
        es: ['uno', 'dos', 'tres', 'cuatro', 'cinco', 'diez', 'cien', 'tiempo', 'hora', 'minuto', 'día', 'semana', 'mes', 'año', 'hoy', 'mañana', 'ayer', 'tarde', 'noche', 'siempre', 'nunca', 'pronto', 'sol', 'lluvia', 'nieve', 'frío', 'calor']
      }
    },
    {
      id: 'travel',
      title: '5. City, Transit & Directions',
      desc: 'Getting around town, stations, tickets & locations.',
      posHints: ['noun', 'prep'],
      enKw: ['city', 'town', 'village', 'street', 'road', 'square', 'bridge', 'park', 'station', 'airport', 'train', 'bus', 'car', 'bike', 'bicycle', 'plane', 'ticket', 'trip', 'travel', 'hotel', 'map', 'left', 'right', 'straight', 'near', 'far', 'here', 'there', 'north', 'south', 'east', 'west', 'country', 'sea', 'mountain', 'river', 'bank', 'hospital', 'pharmacy', 'museum', 'school', 'library'],
      seeds: {
        fr: ['ville', 'rue', 'route', 'place', 'pont', 'parc', 'gare', 'aéroport', 'train', 'bus', 'voiture', 'vélo', 'avion', 'billet', 'voyage', 'hôtel', 'carte', 'gauche', 'droite', 'près', 'loin', 'pays', 'mer', 'montagne', 'banque', 'hôpital', 'musée', 'école'],
        de: ['stadt', 'straße', 'platz', 'brücke', 'park', 'bahnhof', 'flughafen', 'zug', 'bus', 'auto', 'fahrrad', 'flugzeug', 'fahrkarte', 'reise', 'hotel', 'karte', 'links', 'rechts', 'nah', 'weit', 'land', 'meer', 'berg', 'bank', 'krankenhaus', 'museum', 'schule'],
        es: ['ciudad', 'calle', 'plaza', 'puente', 'parque', 'estación', 'aeropuerto', 'tren', 'autobús', 'coche', 'bicicleta', 'avión', 'billete', 'viaje', 'hotel', 'mapa', 'izquierda', 'derecha', 'cerca', 'lejos', 'país', 'mar', 'montaña', 'banco', 'hospital', 'museo', 'escuela']
      }
    },
    {
      id: 'work',
      title: '6. Work, Study & Daily Life',
      desc: 'Jobs, school, phone, health, clothes & routines.',
      posHints: ['noun'],
      enKw: ['work', 'job', 'office', 'company', 'boss', 'colleague', 'meeting', 'study', 'student', 'teacher', 'class', 'book', 'pen', 'paper', 'letter', 'email', 'phone', 'computer', 'internet', 'music', 'film', 'movie', 'sport', 'health', 'doctor', 'head', 'hand', 'eye', 'heart', 'body', 'clothes', 'shirt', 'shoe', 'coat', 'bag', 'sleep', 'wake', 'read', 'write', 'learn', 'language', 'word', 'problem', 'idea', 'life', 'world'],
      seeds: {
        fr: ['travail', 'bureau', 'entreprise', 'réunion', 'étudiant', 'professeur', 'cours', 'livre', 'papier', 'lettre', 'téléphone', 'ordinateur', 'musique', 'film', 'sport', 'santé', 'médecin', 'tête', 'main', 'œil', 'cœur', 'corps', 'vêtement', 'sac', 'langue', 'mot', 'problème', 'idée', 'vie', 'monde'],
        de: ['arbeit', 'beruf', 'büro', 'firma', 'student', 'lehrer', 'kurs', 'buch', 'papier', 'brief', 'telefon', 'computer', 'musik', 'film', 'sport', 'gesundheit', 'arzt', 'kopf', 'hand', 'auge', 'herz', 'körper', 'kleidung', 'tasche', 'sprache', 'wort', 'problem', 'idee', 'leben', 'welt'],
        es: ['trabajo', 'oficina', 'empresa', 'reunión', 'estudiante', 'profesor', 'clase', 'libro', 'papel', 'carta', 'teléfono', 'ordenador', 'música', 'película', 'deporte', 'salud', 'médico', 'cabeza', 'mano', 'ojo', 'corazón', 'cuerpo', 'ropa', 'bolsa', 'idioma', 'palabra', 'problema', 'idea', 'vida', 'mundo']
      }
    },
    {
      id: 'actions',
      title: '7. Core Action & Modal Verbs',
      desc: 'High-frequency A1-A2 verbs that power 80% of sentences.',
      posHints: ['verb'],
      enKw: ['to be', 'to have', 'to go', 'to come', 'to do', 'to make', 'to say', 'to tell', 'to speak', 'to talk', 'to see', 'to look', 'to watch', 'to hear', 'to listen', 'to know', 'to think', 'to want', 'to need', 'to be able', 'must', 'to give', 'to take', 'to put', 'to find', 'to search', 'to live', 'to stay', 'to leave', 'to arrive', 'to open', 'to close', 'to begin', 'to start', 'to finish', 'to help', 'to ask', 'to answer', 'to wait', 'to love', 'to like', 'to understand', 'to believe', 'to remember', 'to forget', 'to bring', 'to carry', 'to run', 'to walk'],
      seeds: {
        fr: ['être', 'avoir', 'aller', 'venir', 'faire', 'dire', 'parler', 'voir', 'regarder', 'écouter', 'savoir', 'connaître', 'penser', 'vouloir', 'pouvoir', 'devoir', 'donner', 'prendre', 'mettre', 'trouver', 'chercher', 'vivre', 'rester', 'partir', 'arriver', 'ouvrir', 'fermer', 'commencer', 'finir', 'aider', 'demander', 'répondre', 'attendre', 'aimer', 'comprendre', 'croire'],
        de: ['sein', 'haben', 'werden', 'gehen', 'kommen', 'machen', 'tun', 'sagen', 'sprechen', 'sehen', 'hören', 'wissen', 'kennen', 'denken', 'wollen', 'können', 'müssen', 'dürfen', 'sollen', 'geben', 'nehmen', 'finden', 'suchen', 'leben', 'wohnen', 'bleiben', 'fahren', 'öffnen', 'beginnen', 'helfen', 'fragen', 'antworten', 'warten', 'lieben', 'verstehen', 'glauben'],
        es: ['ser', 'estar', 'haber', 'tener', 'ir', 'venir', 'hacer', 'decir', 'hablar', 'ver', 'mirar', 'oír', 'escuchar', 'saber', 'conocer', 'pensar', 'querer', 'poder', 'deber', 'dar', 'tomar', 'poner', 'encontrar', 'buscar', 'vivir', 'quedar', 'salir', 'llegar', 'abrir', 'cerrar', 'empezar', 'terminar', 'ayudar', 'pedir', 'preguntar', 'esperar', 'entender', 'creer']
      }
    },
    {
      id: 'opinions',
      title: '8. Descriptions & Glue Words',
      desc: 'Adjectives, feelings, prepositions & sentence connectors.',
      posHints: ['adj', 'adv', 'conj', 'prep'],
      enKw: ['good', 'bad', 'big', 'large', 'small', 'little', 'new', 'old', 'young', 'long', 'short', 'high', 'low', 'fast', 'slow', 'easy', 'difficult', 'hard', 'happy', 'sad', 'tired', 'beautiful', 'nice', 'important', 'true', 'false', 'right', 'wrong', 'free', 'full', 'empty', 'clean', 'dirty', 'strong', 'weak', 'rich', 'poor', 'same', 'other', 'different', 'possible', 'ready', 'alone', 'together', 'because', 'but', 'however', 'although', 'if', 'with', 'without', 'very', 'more', 'less', 'also', 'already', 'still', 'only'],
      seeds: {
        fr: ['bon', 'mauvais', 'grand', 'petit', 'nouveau', 'vieux', 'jeune', 'long', 'court', 'facile', 'difficile', 'heureux', 'triste', 'beau', 'important', 'vrai', 'faux', 'libre', 'seul', 'ensemble', 'parce que', 'mais', 'avec', 'sans', 'très', 'plus', 'moins', 'aussi', 'déjà', 'encore'],
        de: ['gut', 'schlecht', 'groß', 'klein', 'neu', 'alt', 'jung', 'lang', 'kurz', 'leicht', 'schwer', 'glücklich', 'traurig', 'schön', 'wichtig', 'richtig', 'falsch', 'frei', 'allein', 'zusammen', 'weil', 'aber', 'obwohl', 'mit', 'ohne', 'sehr', 'mehr', 'auch', 'schon', 'noch'],
        es: ['bueno', 'malo', 'grande', 'pequeño', 'nuevo', 'viejo', 'joven', 'largo', 'corto', 'fácil', 'difícil', 'feliz', 'triste', 'bonito', 'importante', 'verdadero', 'falso', 'libre', 'solo', 'juntos', 'porque', 'pero', 'aunque', 'con', 'sin', 'muy', 'más', 'menos', 'también', 'ya', 'todavía']
      }
    }
  ];

  // 24 original high-yield Confusable Pairs (8 per language x 4 drills = 96 original items)
  const CONFUSABLES = {
    fr: [
      {
        id: 'fr-savoir-connaitre', title: 'savoir vs. connaître',
        rule: 'Use savoir for facts, clauses (que/où), and learned skills (+ infinitive). Use connaître for people, places, and familiarity with things.',
        drills: [
          { s: "Je ___ nager depuis l'âge de six ans.", en: "I have known how to swim since age six.", opts: ['sais', 'connais'], ans: 'sais', why: "Learned skill followed by an infinitive (nager) always uses savoir." },
          { s: "Tu ___ bien le quartier de Montmartre ?", en: "Do you know the Montmartre neighborhood well?", opts: ['sais', 'connais'], ans: 'connais', why: "Familiarity with a place requires connaître." },
          { s: "Nous ___ que la réunion commence à midi.", en: "We know that the meeting starts at noon.", opts: ['savons', 'connaissons'], ans: 'savons', why: "Before a 'que' clause stating a fact, use savoir." },
          { s: "Elle ___ mon professeur de musique.", en: "She knows my music teacher.", opts: ['sait', 'connaît'], ans: 'connaît', why: "Knowing a person always uses connaître." }
        ]
      },
      {
        id: 'fr-cest-ilest', title: "c'est vs. il / elle est",
        rule: "Use c'est before a noun with an article (un/une/le/la/mon) or general comments. Use il/elle est before a bare adjective or unmodified profession.",
        drills: [
          { s: "___ un excellent livre sur l'histoire européenne.", en: "It is an excellent book on European history.", opts: ["C'est", "Il est"], ans: "C'est", why: "Followed by an article + noun (un excellent livre) -> C'est." },
          { s: "Mon frère ? ___ médecin à Marseille.", en: "My brother? He is a doctor in Marseille.", opts: ["C'est", "Il est"], ans: "Il est", why: "Unmodified profession with no article uses Il est." },
          { s: "Regarde ce tableau : ___ magnifique !", en: "Look at this painting: it's magnificent!", opts: ["c'est", "il est"], ans: "c'est", why: "General evaluative reaction to an object or situation uses c'est." },
          { s: "Ma collègue parle peu, mais ___ très efficace.", en: "My colleague speaks little, but she is very efficient.", opts: ["c'est", "elle est"], ans: "elle est", why: "Describing a specific person directly with an adjective uses elle est." }
        ]
      },
      {
        id: 'fr-depuis-pendant-pour', title: 'depuis vs. pendant vs. pour',
        rule: 'depuis = action started in the past and still continues now. pendant = completed duration. pour = planned future duration.',
        drills: [
          { s: "J'habite à Toulouse ___ trois ans.", en: "I have been living in Toulouse for three years.", opts: ['depuis', 'pendant', 'pour'], ans: 'depuis', why: "Present tense + ongoing duration up to now takes depuis." },
          { s: "Il a plu ___ toute la journée hier.", en: "It rained throughout the whole day yesterday.", opts: ['depuis', 'pendant', 'pour'], ans: 'pendant', why: "Completed past duration uses pendant." },
          { s: "Nous partons en Italie ___ deux semaines.", en: "We are leaving for Italy for two weeks.", opts: ['depuis', 'pendant', 'pour'], ans: 'pour', why: "Intended future stay after partir uses pour." },
          { s: "Elle étudie le piano ___ son enfance.", en: "She has studied piano since her childhood.", opts: ['depuis', 'pendant', 'pour'], ans: 'depuis', why: "Starting point continuing into the present uses depuis." }
        ]
      },
      {
        id: 'fr-an-annee', title: 'an vs. année',
        rule: 'Use an as a countable unit (ages, frequencies like par an). Use année to emphasize the full duration or with descriptive adjectives.',
        drills: [
          { s: "Mon cousin a vingt-deux ___ aujourd'hui.", en: "My cousin is twenty-two years old today.", opts: ['ans', 'années'], ans: 'ans', why: "Ages and simple counted numbers use an / ans." },
          { s: "Nous avons passé une ___ inoubliable à Lyon.", en: "We spent an unforgettable year in Lyon.", opts: ['an', 'année'], ans: 'année', why: "Descriptive adjective (inoubliable) emphasizing the lived duration uses année." },
          { s: "Il voyage deux fois par ___ pour son travail.", en: "He travels twice a year for his job.", opts: ['an', 'année'], ans: 'an', why: "Fixed rate expression 'par an' uses an." },
          { s: "Toute l'___ a été marquée par ce projet.", en: "The whole year was marked by this project.", opts: ['an', 'année'], ans: 'année', why: "'Tout(e)' highlighting the entire span uses année." }
        ]
      },
      {
        id: 'fr-bon-bien', title: 'bon vs. bien',
        rule: 'bon / bonne is an adjective describing a noun. bien is an adverb modifying a verb, adjective, or adverb.',
        drills: [
          { s: "Ce gâteau aux pommes est vraiment ___.", en: "This apple cake is really good.", opts: ['bon', 'bien'], ans: 'bon', why: "Describing the taste/quality of a noun (gâteau) requires the adjective bon." },
          { s: "Elle parle ___ français après un an d'étude.", en: "She speaks French well after one year of study.", opts: ['bon', 'bien'], ans: 'bien', why: "Modifying the verb parler takes the adverb bien." },
          { s: "C'est une ___ idée de réserver en avance.", en: "It is a good idea to book in advance.", opts: ['bonne', 'bien'], ans: 'bonne', why: "Modifying feminine noun idée requires feminine adjective bonne." },
          { s: "Merci, nous avons très ___ dormi cette nuit.", en: "Thank you, we slept very well last night.", opts: ['bon', 'bien'], ans: 'bien', why: "Modifying the verb dormir requires the adverb bien." }
        ]
      },
      {
        id: 'fr-meilleur-mieux', title: 'meilleur vs. mieux',
        rule: 'meilleur(e) is the comparative of bon (adjective). mieux is the comparative of bien (adverb).',
        drills: [
          { s: "Ce café est ___ que celui de la gare.", en: "This coffee is better than the one at the station.", opts: ['meilleur', 'mieux'], ans: 'meilleur', why: "Comparing a noun (le café) uses the adjective meilleur." },
          { s: "Tu chantes beaucoup ___ cette année.", en: "You sing much better this year.", opts: ['meilleur', 'mieux'], ans: 'mieux', why: "Comparing how a verb is performed (chanter) uses mieux." },
          { s: "C'est la ___ solution pour toute l'équipe.", en: "It is the best solution for the whole team.", opts: ['meilleure', 'mieux'], ans: 'meilleure', why: "Feminine noun solution takes the agreeing adjective meilleure." },
          { s: "Il vaut ___ partir tôt pour éviter les bouchons.", en: "It is better to leave early to avoid traffic jams.", opts: ['meilleur', 'mieux'], ans: 'mieux', why: "Fixed verbal idiom 'il vaut mieux' always uses mieux." }
        ]
      },
      {
        id: 'fr-apporter-amener', title: 'apporter vs. amener',
        rule: 'apporter = bring/carry objects you can hold. amener = bring people or animals who walk/travel with you.',
        drills: [
          { s: "Peux-tu ___ ton ordinateur portable demain ?", en: "Can you bring your laptop tomorrow?", opts: ['apporter', 'amener'], ans: 'apporter', why: "An object you carry (ordinateur) takes apporter." },
          { s: "Je vais ___ ma sœur à la fête ce soir.", en: "I am going to bring my sister to the party tonight.", opts: ['apporter', 'amener'], ans: 'amener', why: "Bringing a person (ma sœur) requires amener." },
          { s: "Il a ___ une bouteille de jus pour le dîner.", en: "He brought a bottle of juice for dinner.", opts: ['apporté', 'amené'], ans: 'apporté', why: "An inanimate object uses apporter (apporté)." },
          { s: "Nous avons ___ le chien chez le vétérinaire.", en: "We brought the dog to the vet.", opts: ['apporté', 'amené'], ans: 'amené', why: "Taking a living animal along uses amener (amené)." }
        ]
      },
      {
        id: 'fr-visiter-rendre', title: 'visiter vs. rendre visite à',
        rule: 'visiter is strictly for places, museums, and cities. For people, always use rendre visite à.',
        drills: [
          { s: "Demain, nous allons ___ le musée d'Orsay.", en: "Tomorrow we are going to visit the Musée d'Orsay.", opts: ['visiter', 'rendre visite à'], ans: 'visiter', why: "Visiting a museum/place takes visiter directly." },
          { s: "Dimanche, je vais ___ mes grands-parents.", en: "On Sunday I am going to visit my grandparents.", opts: ['visiter', 'rendre visite à'], ans: 'rendre visite à', why: "Never use visiter for people — use rendre visite à." },
          { s: "Ils ont ___ trois châteaux dans la Loire.", en: "They visited three castles in the Loire.", opts: ['visité', 'rendu visite à'], ans: 'visité', why: "Castles are places, so visiter (visité) is correct." },
          { s: "Tu devrais ___ ton oncle avant ton départ.", en: "You should visit your uncle before your departure.", opts: ['visiter', 'rendre visite à'], ans: 'rendre visite à', why: "Visiting a relative requires rendre visite à." }
        ]
      }
    ],
    de: [
      {
        id: 'de-kennen-wissen', title: 'kennen vs. wissen',
        rule: 'kennen = be familiar with a person, place, book, or film (noun object). wissen = know a fact or subordinate clause (dass/wo/wann).',
        drills: [
          { s: "___ du den neuen Film von diesem Regisseur?", en: "Do you know the new film by this director?", opts: ['Kennst', 'Weißt'], ans: 'Kennst', why: "Familiarity with a film takes kennen." },
          { s: "Ich ___ leider nicht, wann der Zug abfährt.", en: "Unfortunately I don't know when the train departs.", opts: ['kenne', 'weiß'], ans: 'weiß', why: "Knowing a fact introduced by 'wann' requires wissen." },
          { s: "Wir ___ diese Stadt schon seit Jahren.", en: "We have known this city for years.", opts: ['kennen', 'wissen'], ans: 'kennen', why: "Being familiar with a city uses kennen." },
          { s: "Er ___ genau, wo der Schlüssel liegt.", en: "He knows exactly where the key is.", opts: ['kennt', 'weiß'], ans: 'weiß', why: "Knowing factual information ('wo ...') takes wissen." }
        ]
      },
      {
        id: 'de-wenn-wann-als', title: 'wenn vs. wann vs. als',
        rule: 'als = single completed event/period in the past. wenn = if / whenever (present, future, or repeated past). wann = direct or indirect time question.',
        drills: [
          { s: "___ ich zehn Jahre alt war, lernte ich schwimmen.", en: "When I was ten years old, I learned to swim.", opts: ['Als', 'Wenn', 'Wann'], ans: 'Als', why: "A single non-repeating period in the past requires als." },
          { s: "Sag mir bitte, ___ das Konzert beginnt.", en: "Please tell me when the concert starts.", opts: ['als', 'wenn', 'wann'], ans: 'wann', why: "Indirect question asking 'at what time?' uses wann." },
          { s: "___ es regnet, nehme ich immer den Bus.", en: "Whenever it rains, I always take the bus.", opts: ['Als', 'Wenn', 'Wann'], ans: 'Wenn', why: "Repeated habits ('whenever') always take wenn." },
          { s: "___ ich morgen Zeit habe, rufe ich dich an.", en: "If I have time tomorrow, I'll call you.", opts: ['Als', 'Wenn', 'Wann'], ans: 'Wenn', why: "Future conditions ('if / when') use wenn." }
        ]
      },
      {
        id: 'de-seit-vor', title: 'seit vs. vor',
        rule: 'seit (+ Dativ) = since / for an action still continuing now. vor (+ Dativ) = ago for a completed past event.',
        drills: [
          { s: "Ich lerne ___ zwei Jahren Deutsch.", en: "I have been learning German for two years.", opts: ['seit', 'vor'], ans: 'seit', why: "Still learning now (present tense) requires seit." },
          { s: "Wir sind ___ drei Wochen nach Berlin gezogen.", en: "We moved to Berlin three weeks ago.", opts: ['seit', 'vor'], ans: 'vor', why: "Completed past action ('ago') requires vor." },
          { s: "Sie arbeitet ___ Montag im neuen Büro.", en: "She has been working in the new office since Monday.", opts: ['seit', 'vor'], ans: 'seit', why: "Starting point continuing to the present uses seit." },
          { s: "Der Brief kam ___ zwei Tagen an.", en: "The letter arrived two days ago.", opts: ['seit', 'vor'], ans: 'vor', why: "Point in the past ('two days ago') uses vor." }
        ]
      },
      {
        id: 'de-stellen-stehen', title: 'stellen vs. stehen',
        rule: 'stellen (transitive, Akkusativ) = put/place upright (Wohin?). stehen (intransitive, Dativ) = stand in place (Wo?).',
        drills: [
          { s: "Bitte ___ die Tasse auf den Tisch.", en: "Please put the cup on the table.", opts: ['stell', 'steh'], ans: 'stell', why: "Active placement with Akkusativ (auf den Tisch) uses stellen." },
          { s: "Die Tasse ___ schon auf dem Tisch.", en: "The cup is already standing on the table.", opts: ['stellt', 'steht'], ans: 'steht', why: "Static location with Dativ (auf dem Tisch) uses stehen." },
          { s: "Er ___ sein Fahrrad neben die Tür.", en: "He puts his bicycle next to the door.", opts: ['stellt', 'steht'], ans: 'stellt', why: "Moving the bike upright (neben die Tür, Akk.) uses stellen." },
          { s: "Das Fahrrad ___ direkt vor dem Haus.", en: "The bicycle is standing right in front of the house.", opts: ['stellt', 'steht'], ans: 'steht', why: "Static state (vor dem Haus, Dat.) uses stehen." }
        ]
      },
      {
        id: 'de-legen-liegen', title: 'legen vs. liegen',
        rule: 'legen (Akkusativ) = lay something down flat (Wohin?). liegen (Dativ) = lie/rest flat in place (Wo?).',
        drills: [
          { s: "Ich ___ das Buch auf den Stuhl.", en: "I lay the book onto the chair.", opts: ['lege', 'liege'], ans: 'lege', why: "Action with Akkusativ (auf den Stuhl) uses legen." },
          { s: "Das Buch ___ auf dem Stuhl.", en: "The book is lying on the chair.", opts: ['legt', 'liegt'], ans: 'liegt', why: "Static position with Dativ (auf dem Stuhl) uses liegen." },
          { s: "Sie ___ ihren Mantel aufs Bett.", en: "She lays her coat on the bed.", opts: ['legt', 'liegt'], ans: 'legt', why: "Putting an object down (aufs = auf das, Akk.) uses legen." },
          { s: "Die Schlüssel ___ noch auf dem Schreibtisch.", en: "The keys are still lying on the desk.", opts: ['legen', 'liegen'], ans: 'liegen', why: "Resting in place (auf dem Schreibtisch, Dat.) uses liegen." }
        ]
      },
      {
        id: 'de-aber-sondern', title: 'aber vs. sondern',
        rule: 'sondern ("but rather") ONLY follows a negation (nicht/kein) when replacing it with a mutually exclusive alternative. Otherwise use aber.',
        drills: [
          { s: "Das Zimmer ist klein, ___ sehr gemütlich.", en: "The room is small, but very cozy.", opts: ['aber', 'sondern'], ans: 'aber', why: "No negation to contradict — normal contrast uses aber." },
          { s: "Er kommt nicht aus Wien, ___ aus Graz.", en: "He is not from Vienna, but rather from Graz.", opts: ['aber', 'sondern'], ans: 'sondern', why: "Directly replaces negated 'nicht aus Wien' with Graz -> sondern." },
          { s: "Ich möchte gern mitkommen, ___ ich habe keine Zeit.", en: "I'd love to come along, but I have no time.", opts: ['aber', 'sondern'], ans: 'aber', why: "Adds a contrasting obstacle without negating the first clause -> aber." },
          { s: "Wir fahren nicht mit dem Auto, ___ mit dem Zug.", en: "We aren't going by car, but by train.", opts: ['aber', 'sondern'], ans: 'sondern', why: "Corrects negated transport choice -> sondern." }
        ]
      },
      {
        id: 'de-nach-zu-in', title: 'nach vs. zu vs. in',
        rule: 'nach = cities & article-free countries. zu = people & general destinations. in = enclosed spaces & countries with articles (die Schweiz).',
        drills: [
          { s: "Nächsten Sommer fliegen wir ___ Spanien.", en: "Next summer we are flying to Spain.", opts: ['nach', 'zu', 'in'], ans: 'nach', why: "Article-free countries (Spanien) take nach." },
          { s: "Heute Nachmittag gehe ich ___ meinem Arzt.", en: "This afternoon I am going to my doctor.", opts: ['nach', 'zu', 'in'], ans: 'zu', why: "Going to a person always takes zu (+ Dativ)." },
          { s: "Abends gehen wir gern ___ die Bibliothek.", en: "In the evening we like going into the library.", opts: ['nach', 'zu', 'in'], ans: 'in', why: "Going inside an enclosed building takes in (+ Akkusativ)." },
          { s: "Am Wochenende fahren sie ___ die Schweiz.", en: "On the weekend they are driving to Switzerland.", opts: ['nach', 'zu', 'in'], ans: 'in', why: "Countries with an article (die Schweiz) require in, not nach." }
        ]
      },
      {
        id: 'de-brauchen-muessen', title: 'brauchen vs. müssen',
        rule: 'müssen = positive obligation ("must"). For "don\'t have to", German uses nicht brauchen + zu (nicht müssen sounds awkward/rare).',
        drills: [
          { s: "Du ___ heute nicht so früh aufzustehen.", en: "You don't have to get up so early today.", opts: ['brauchst', 'musst'], ans: 'brauchst', why: "'nicht ... zu + Infinitiv' (no obligation) takes brauchen." },
          { s: "Wir ___ den Bericht bis fünf Uhr abgeben.", en: "We must hand in the report by five o'clock.", opts: ['brauchen', 'müssen'], ans: 'müssen', why: "Positive obligation without 'zu' uses müssen." },
          { s: "Für diese Suppe ___ ich frische Tomaten.", en: "For this soup I need fresh tomatoes.", opts: ['brauche', 'muss'], ans: 'brauche', why: "Needing a direct noun object requires brauchen." },
          { s: "Ihr ___ jetzt wirklich losgehen.", en: "You really must head off now.", opts: ['braucht', 'müsst'], ans: 'müsst', why: "Direct modal obligation uses müssen." }
        ]
      }
    ],
    es: [
      {
        id: 'es-ser-estar', title: 'ser vs. estar',
        rule: 'ser = identity, profession, origin, time, permanent traits. estar = physical location, temporary states, emotions, and -ndo actions.',
        drills: [
          { s: "Mi hermana ___ arquitecta en Valencia.", en: "My sister is an architect in Valencia.", opts: ['es', 'está'], ans: 'es', why: "Professions and core identity use ser." },
          { s: "El museo ___ cerca de la estación central.", en: "The museum is near the central station.", opts: ['es', 'está'], ans: 'está', why: "Physical location of a place always uses estar." },
          { s: "Hoy ___ muy cansado después del entrenamiento.", en: "Today I am very tired after training.", opts: ['soy', 'estoy'], ans: 'estoy', why: "Temporary physical condition (cansado) requires estar." },
          { s: "La reunión ___ a las diez de la mañana.", en: "The meeting is at ten in the morning.", opts: ['es', 'está'], ans: 'es', why: "Scheduled time/place of an event uses ser." }
        ]
      },
      {
        id: 'es-por-para', title: 'por vs. para',
        rule: 'por = cause/reason, gratitude, exchange, duration, movement through. para = recipient, goal/purpose, deadline, destination.',
        drills: [
          { s: "Este regalo es ___ mi madre.", en: "This gift is for my mother.", opts: ['por', 'para'], ans: 'para', why: "Intended recipient always takes para." },
          { s: "Gracias ___ tu ayuda durante la mudanza.", en: "Thank you for your help during the move.", opts: ['por', 'para'], ans: 'por', why: "Reason or gratitude ('gracias por') uses por." },
          { s: "Necesito terminar el informe ___ el viernes.", en: "I need to finish the report by Friday.", opts: ['por', 'para'], ans: 'para', why: "Deadlines ('by Friday') require para." },
          { s: "Caminamos ___ el parque todas las mañanas.", en: "We walk through the park every morning.", opts: ['por', 'para'], ans: 'por', why: "Movement through/around a place uses por." }
        ]
      },
      {
        id: 'es-saber-conocer', title: 'saber vs. conocer',
        rule: 'saber = facts, information, and skills (+ infinitive). conocer = be acquainted with people, places, or works.',
        drills: [
          { s: "¿___ tocar la guitarra acústica?", en: "Do you know how to play acoustic guitar?", opts: ['Sabes', 'Conoces'], ans: 'Sabes', why: "Learned skill + infinitive (tocar) always uses saber." },
          { s: "Todavía no ___ a tu nuevo vecino.", en: "I still don't know your new neighbor.", opts: ['sé', 'conozco'], ans: 'conozco', why: "Being acquainted with a person takes conocer (+ personal a)." },
          { s: "Ellos ___ dónde está la farmacia más cercana.", en: "They know where the nearest pharmacy is.", opts: ['saben', 'conocen'], ans: 'saben', why: "Knowing a specific fact ('dónde está...') uses saber." },
          { s: "Nosotros ___ muy bien el centro de Córdoba.", en: "We know downtown Córdoba very well.", opts: ['sabemos', 'conocemos'], ans: 'conocemos', why: "Familiarity with a place requires conocer." }
        ]
      },
      {
        id: 'es-pedir-preguntar', title: 'pedir vs. preguntar',
        rule: 'pedir = request, ask for an item/favor, or order food. preguntar = ask a question to get information.',
        drills: [
          { s: "Voy a ___ un café con leche al camarero.", en: "I'm going to order a coffee with milk from the waiter.", opts: ['pedir', 'preguntar'], ans: 'pedir', why: "Ordering food or drinks always uses pedir." },
          { s: "Quiero ___ a qué hora sale el último tren.", en: "I want to ask what time the last train leaves.", opts: ['pedir', 'preguntar'], ans: 'preguntar', why: "Asking for factual information requires preguntar." },
          { s: "Siempre me ___ ayuda con las matemáticas.", en: "He always asks me for help with math.", opts: ['pide', 'pregunta'], ans: 'pide', why: "Requesting help ('pedir ayuda') uses pedir." },
          { s: "El turista ___ dónde queda el teatro.", en: "The tourist asked where the theater is.", opts: ['pidió', 'preguntó'], ans: 'preguntó', why: "Asking a question takes preguntar." }
        ]
      },
      {
        id: 'es-pero-sino', title: 'pero vs. sino',
        rule: 'sino ("but rather") replaces a negated element in the first clause. pero adds a contrast without canceling the first clause.',
        drills: [
          { s: "El hotel es sencillo, ___ muy limpio.", en: "The hotel is simple, but very clean.", opts: ['pero', 'sino'], ans: 'pero', why: "Simple contrast with no negation uses pero." },
          { s: "No quiero té, ___ un vaso de agua fría.", en: "I don't want tea, but rather a glass of cold water.", opts: ['pero', 'sino'], ans: 'sino', why: "Replaces the negated noun ('no té') -> sino." },
          { s: "Estudiamos mucho, ___ el examen fue difícil.", en: "We studied a lot, but the exam was hard.", opts: ['pero', 'sino'], ans: 'pero', why: "Contrasting outcome without negation takes pero." },
          { s: "No vive en Madrid, ___ en Bilbao.", en: "He doesn't live in Madrid, but in Bilbao.", opts: ['pero', 'sino'], ans: 'sino', why: "Direct correction after 'no' requires sino." }
        ]
      },
      {
        id: 'es-muy-mucho', title: 'muy vs. mucho',
        rule: 'muy ("very") modifies adjectives and adverbs (invariable). mucho/a/os/as modifies nouns or verbs.',
        drills: [
          { s: "Esta película es ___ interesante.", en: "This movie is very interesting.", opts: ['muy', 'mucho'], ans: 'muy', why: "Before an adjective (interesante), always use muy." },
          { s: "Hoy hace ___ calor en toda la ciudad.", en: "Today it is very hot across the whole city.", opts: ['muy', 'mucho'], ans: 'mucho', why: "calor is a noun ('hace mucho calor'), so use mucho." },
          { s: "Mi amigo trabaja ___ los lunes.", en: "My friend works a lot on Mondays.", opts: ['muy', 'mucho'], ans: 'mucho', why: "Modifying a verb (trabajar) requires mucho." },
          { s: "Ella habla español ___ bien.", en: "She speaks Spanish very well.", opts: ['muy', 'mucho'], ans: 'muy', why: "Before an adverb (bien), use muy." }
        ]
      },
      {
        id: 'es-ya-todavia', title: 'ya vs. todavía',
        rule: 'ya = already (ya no = no longer). todavía = still (todavía no = not yet).',
        drills: [
          { s: "___ he terminado todos los ejercicios de hoy.", en: "I have already finished all of today's exercises.", opts: ['Ya', 'Todavía'], ans: 'Ya', why: "Completed action ('already') uses ya." },
          { s: "___ no ha llegado el autobús al aeropuerto.", en: "The bus still hasn't arrived at the airport yet.", opts: ['Ya', 'Todavía'], ans: 'Todavía', why: "'Not yet' is expressed with todavía no." },
          { s: "Mi abuelo ___ vive en la misma casa.", en: "My grandfather still lives in the same house.", opts: ['ya', 'todavía'], ans: 'todavía', why: "Continuing state ('still') uses todavía." },
          { s: "___ no trabajo en esa oficina.", en: "I no longer work in that office.", opts: ['Ya', 'Todavía'], ans: 'Ya', why: "'No longer' is expressed with ya no." }
        ]
      },
      {
        id: 'es-llevar-traer', title: 'llevar vs. traer',
        rule: 'traer = bring toward where the speaker is. llevar = take/carry away to another location.',
        drills: [
          { s: "¿Puedes ___ tu pasaporte cuando vengas aquí?", en: "Can you bring your passport when you come here?", opts: ['llevar', 'traer'], ans: 'traer', why: "Movement toward the speaker ('aquí') requires traer." },
          { s: "Voy a ___ estos documentos a la oficina mañana.", en: "I'm going to take these documents to the office tomorrow.", opts: ['llevar', 'traer'], ans: 'llevar', why: "Taking objects away to another place uses llevar." },
          { s: "Siempre me ___ flores cuando viene a cenar.", en: "He always brings me flowers when he comes for dinner.", opts: ['lleva', 'trae'], ans: 'trae', why: "Bringing items to the speaker's place uses traer." },
          { s: "___ un paraguas porque va a llover afuera.", en: "Take an umbrella because it's going to rain outside.", opts: ['Lleva', 'Trae'], ans: 'Lleva', why: "Taking something out with you uses llevar." }
        ]
      }
    ]
  };

  function shuffle(arr) {
    const a = (arr || []).slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      const t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  function ensureConfusableStats() {
    if (!VV.state) VV.state = {};
    if (!VV.state.confusableStats || typeof VV.state.confusableStats !== 'object') {
      VV.state.confusableStats = {};
    }
    return VV.state.confusableStats;
  }

  function matchCardToUnit(card, lang) {
    const wl = String((card && card.word) || '').trim().toLowerCase();
    const pos = String((card && card.pos) || '').trim().toLowerCase();
    const mean = ' ' + String((card && card.meaning) || '').toLowerCase().replace(/[^a-z\s]/g, ' ') + ' ';

    // Pass 1: exact seed word match (highest precision)
    for (const u of UNIT_DEFS) {
      const seeds = (u.seeds && u.seeds[lang]) || [];
      if (seeds.includes(wl)) return u.id;
    }

    // Pass 2: English meaning keyword match (respecting verbs for Unit 7)
    if (pos === 'verb') {
      const vUnit = UNIT_DEFS.find((u) => u.id === 'actions');
      if (vUnit) return vUnit.id;
    }
    for (const u of UNIT_DEFS) {
      if (u.id === 'actions') continue;
      for (const kw of u.enKw) {
        if (mean.includes(' ' + kw + ' ')) return u.id;
      }
    }

    // Pass 3: Clean POS fallback for remaining A1-A2 words
    if (pos === 'num') return 'time';
    if (pos === 'intj' || pos === 'pron') return 'greetings';
    if (pos === 'adj' || pos === 'adv' || pos === 'conj' || pos === 'prep' || pos === 'det') return 'opinions';
    return 'work';
  }

  VV.unitsClinic = {
    _v9e: true,
    UNIT_DEFS,
    CONFUSABLES,

    tab: 'units', // 'units' | 'confusables'
    lang: 'fr',
    _unitCache: {}, // lang -> [{ id, title, desc, cards }]

    // Confusable Clinic session state
    _pairFilter: 'all', // 'all' | pair.id
    _sessionQs: [],
    _qIdx: 0,
    _picked: null,
    _answered: false,
    _correct: 0,
    _done: false,
    _activeSession: false,

    getPairs(lang) {
      return CONFUSABLES[String(lang || 'fr').toLowerCase()] || CONFUSABLES.fr;
    },

    getMasteredPairCount(lang) {
      const st = ensureConfusableStats();
      return this.getPairs(lang).filter((p) => {
        const r = st[p.id];
        return r && r.attempted >= 3 && (r.correct / r.attempted) >= 0.75;
      }).length;
    },

    async buildUnitsForLang(lang) {
      const l = String(lang || 'fr').toLowerCase();
      const [dA1, dA2] = await Promise.all([VV.loadDeck(l, 'A1'), VV.loadDeck(l, 'A2')]);
      const buckets = {};
      UNIT_DEFS.forEach((u) => { buckets[u.id] = []; });

      const seen = new Set();
      [dA1, dA2].forEach((d) => {
        (d && d.cards ? d.cards : []).forEach((c) => {
          if (!c || !c.id || seen.has(c.id)) return;
          seen.add(c.id);
          const uid = matchCardToUnit(c, l);
          if (buckets[uid]) buckets[uid].push(c);
        });
      });

      const units = UNIT_DEFS.map((u) => {
        // Put seed words first, then remaining A1 before A2
        const seeds = new Set((u.seeds && u.seeds[l]) || []);
        const cards = buckets[u.id].slice().sort((a, b) => {
          const sa = seeds.has(String(a.word || '').toLowerCase()) ? 0 : 1;
          const sb = seeds.has(String(b.word || '').toLowerCase()) ? 0 : 1;
          if (sa !== sb) return sa - sb;
          const la = String(a.level || 'A1') === 'A1' ? 0 : 1;
          const lb = String(b.level || 'A1') === 'A1' ? 0 : 1;
          return la - lb;
        });
        return { id: u.id, title: u.title, desc: u.desc, cards };
      });

      this._unitCache[l] = units;
      return units;
    },

    getUnitStats(unit) {
      let mastered = 0;
      let due = 0;
      (unit.cards || []).forEach((c) => {
        const rec = typeof VV.getCardRecord === 'function' ? VV.getCardRecord(c.id) : { status: 'new' };
        if (rec && rec.status === 'mastered') mastered += 1;
        else if (!rec || rec.status !== 'pending') due += 1;
      });
      const total = (unit.cards || []).length || 1;
      return { mastered, due, total: (unit.cards || []).length, pct: Math.round((mastered / total) * 100) };
    },

    launchUnit(lang, unitId) {
      const l = String(lang || this.lang || 'fr').toLowerCase();
      const units = this._unitCache[l] || [];
      const unit = units.find((u) => u.id === unitId);
      if (!unit || !unit.cards.length) {
        if (typeof VV.toast === 'function') VV.toast('Unit cards not loaded yet.', 'warn');
        return false;
      }
      if (VV.flashcardsApp) {
        VV.flashcardsApp.activeUnit = {
          lang: l,
          levelSnap: 'A1',
          id: unit.id,
          title: unit.title,
          cards: unit.cards.slice()
        };
        VV.flashcardsApp.filter = 'due';
      }
      if (typeof VV.closeModal === 'function') VV.closeModal('modal-units-clinic');
      const slug = VV.router && typeof VV.router.slugFor === 'function' ? VV.router.slugFor(l) : 'french';
      if (VV.router && typeof VV.router.navigate === 'function') {
        VV.router.navigate(`/${slug}/a1`);
      } else if (VV.flashcardsApp && typeof VV.flashcardsApp.open === 'function') {
        VV.flashcardsApp.open();
      }
      if (typeof VV.toast === 'function') VV.toast(`Studying ${unit.title} (${unit.cards.length} A1-A2 cards)`, 'success');
      return true;
    },

    startConfusableSession(pairId) {
      const pairs = this.getPairs(this.lang);
      this._pairFilter = pairId || 'all';
      let pool = [];

      if (this._pairFilter === 'all') {
        pairs.forEach((p) => {
          p.drills.forEach((d) => pool.push(Object.assign({ pairId: p.id, pairTitle: p.title, rule: p.rule }, d)));
        });
        pool = shuffle(pool).slice(0, 10);
      } else {
        const p = pairs.find((x) => x.id === this._pairFilter);
        if (p) {
          pool = shuffle(p.drills).map((d) => Object.assign({ pairId: p.id, pairTitle: p.title, rule: p.rule }, d));
        }
      }

      this._sessionQs = pool;
      this._qIdx = 0;
      this._picked = null;
      this._answered = false;
      this._correct = 0;
      this._done = false;
      this._activeSession = true;
      this.render();
    },

    answerConfusable(choice) {
      if (!this._activeSession || this._answered || this._done) return;
      const q = this._sessionQs[this._qIdx];
      if (!q) return;

      this._picked = choice;
      this._answered = true;
      const ok = String(choice).toLowerCase() === String(q.ans).toLowerCase();

      const st = ensureConfusableStats();
      if (!st[q.pairId]) st[q.pairId] = { attempted: 0, correct: 0 };
      st[q.pairId].attempted += 1;
      if (ok) {
        this._correct += 1;
        st[q.pairId].correct += 1;
        if (VV.sfx) VV.sfx.play('correct');
      } else {
        if (VV.sfx) VV.sfx.play('wrong');
      }
      if (typeof VV.saveState === 'function') VV.saveState();
      this.render();
    },

    nextConfusable() {
      this._qIdx += 1;
      this._picked = null;
      this._answered = false;
      if (this._qIdx >= this._sessionQs.length) {
        this._done = true;
        if (VV.state) VV.state.xp = (Number(VV.state.xp) || 0) + 20;
        if (typeof VV.saveState === 'function') VV.saveState();
        if (VV.sfx) VV.sfx.play(this._correct >= Math.ceil(this._sessionQs.length * 0.7) ? 'mastered' : 'correct');
      }
      this.render();
    },

    async open(tabOverride, langOverride) {
      this.tab = tabOverride === 'confusables' ? 'confusables' : 'units';
      this.lang = String(langOverride || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
      if (!CONFUSABLES[this.lang]) this.lang = 'fr';
      this._activeSession = false;

      if (typeof VV.openModal === 'function') VV.openModal('modal-units-clinic');
      const body = document.getElementById('modal-units-clinic-body');
      if (this.tab === 'units' && !this._unitCache[this.lang]) {
        if (body) body.innerHTML = '<div class="py-10 text-center text-xs font-mono text-slate-400">Organizing A1-A2 cards into Guided Thematic Units...</div>';
        await this.buildUnitsForLang(this.lang);
      }
      this.render();
    },

    render() {
      const body = document.getElementById('modal-units-clinic-body');
      const titleEl = document.getElementById('modal-units-clinic-title');
      const subEl = document.getElementById('modal-units-clinic-sub');
      if (!body) return;

      const meta = (VV.LANG_META && VV.LANG_META[this.lang]) || { name: this.lang.toUpperCase() };
      const pairs = this.getPairs(this.lang);
      if (titleEl) titleEl.textContent = `${meta.name} Guided Units & Confusables Clinic`;
      if (subEl) subEl.textContent = `100% ID-safe A1-A2 thematic playlists · ${this.getMasteredPairCount(this.lang)}/${pairs.length} contrast pairs mastered`;

      const tabBar = `
        <div class="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-slate-200 dark:border-slate-800">
          <div class="inline-flex rounded-xl border border-slate-200 dark:border-slate-800 p-1 bg-slate-100/70 dark:bg-slate-950/60">
            <button type="button" id="uc-tab-units" class="px-3.5 py-1.5 rounded-lg text-xs font-bold transition ${this.tab === 'units' ? 'bg-amber-500 text-slate-950' : 'text-slate-500 dark:text-slate-300'}">Guided A1-A2 Units</button>
            <button type="button" id="uc-tab-conf" class="px-3.5 py-1.5 rounded-lg text-xs font-bold transition ${this.tab === 'confusables' ? 'bg-indigo-600 text-white' : 'text-slate-500 dark:text-slate-300'}">Confusable Pairs (${pairs.length})</button>
          </div>
          <span class="text-[10px] font-mono text-slate-400">${VV.escapeHtml(meta.name)} · Zero ID changes</span>
        </div>`;

      let contentHtml = '';
      if (this.tab === 'units') {
        const units = this._unitCache[this.lang] || [];
        if (!units.length) {
          contentHtml = '<div class="py-8 text-center text-xs font-mono text-slate-400">Loading A1-A2 units...</div>';
        } else {
          contentHtml = `
            <div class="space-y-3 pt-3">
              <p class="text-xs text-slate-500 dark:text-slate-400">Study A1-A2 vocabulary by real-world topic instead of raw frequency order. All mastery & cloud sync stays tied to your original card IDs.</p>
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                ${units.map((u) => {
                  const st = this.getUnitStats(u);
                  return `
                    <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/60 p-3.5 flex flex-col justify-between gap-2.5">
                      <div class="space-y-1">
                        <div class="flex items-center justify-between gap-2">
                          <span class="font-serif text-sm font-bold text-slate-900 dark:text-slate-100">${VV.escapeHtml(u.title)}</span>
                          <span class="font-mono text-[10px] text-amber-500 font-bold">${st.pct}%</span>
                        </div>
                        <p class="text-[11px] text-slate-500 dark:text-slate-400 leading-snug">${VV.escapeHtml(u.desc)}</p>
                      </div>
                      <div class="space-y-2">
                        <div class="h-1.5 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
                          <div class="h-full bg-emerald-500 transition-all" style="width:${st.pct}%"></div>
                        </div>
                        <div class="flex items-center justify-between gap-2 text-[11px]">
                          <span class="font-mono text-slate-400">${st.mastered}/${st.total} mastered · ${st.due} due</span>
                          <button type="button" data-uc-launch="${VV.escapeHtml(u.id)}" class="px-3 py-1 rounded-lg text-[11px] font-bold bg-amber-500 text-slate-950 hover:bg-amber-400">Study →</button>
                        </div>
                      </div>
                    </div>`;
                }).join('')}
              </div>
            </div>`;
        }
      } else if (!this._activeSession) {
        // CONFUSABLES OVERVIEW LIST
        const st = ensureConfusableStats();
        contentHtml = `
          <div class="space-y-3 pt-3">
            <div class="rounded-xl border border-indigo-500/35 bg-indigo-500/[0.08] p-3.5 flex flex-wrap items-center justify-between gap-2.5">
              <div class="text-xs">
                <div class="font-bold text-indigo-400">Mixed Contrast Gauntlet (10 Questions)</div>
                <div class="text-slate-500 dark:text-slate-400">Tests all ${pairs.length} high-error ${VV.escapeHtml(meta.name)} pairs in context (+20 XP).</div>
              </div>
              <button type="button" id="uc-btn-mixed-10" class="px-4 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white hover:bg-indigo-500 shrink-0">Start Mixed 10 →</button>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
              ${pairs.map((p) => {
                const rec = st[p.id];
                const acc = rec && rec.attempted ? Math.round((rec.correct / rec.attempted) * 100) : null;
                const badge = acc === null
                  ? '<span class="text-[10px] font-mono text-slate-400">New</span>'
                  : `<span class="text-[10px] font-mono font-bold ${acc >= 75 ? 'text-emerald-500' : 'text-amber-500'}">${acc}% (${rec.correct}/${rec.attempted})</span>`;
                return `
                  <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/60 p-3.5 flex flex-col justify-between gap-2">
                    <div class="space-y-1">
                      <div class="flex items-center justify-between gap-2">
                        <span class="font-serif text-sm font-bold text-amber-500">${VV.escapeHtml(p.title)}</span>
                        ${badge}
                      </div>
                      <p class="text-[11px] text-slate-500 dark:text-slate-400 leading-snug">${VV.escapeHtml(p.rule)}</p>
                    </div>
                    <div class="flex justify-end">
                      <button type="button" data-uc-pair="${VV.escapeHtml(p.id)}" class="px-3 py-1 rounded-lg text-[11px] font-bold border border-indigo-500/45 text-indigo-400 hover:bg-indigo-500/15">Drill Pair (4) →</button>
                    </div>
                  </div>`;
              }).join('')}
            </div>
          </div>`;
      } else if (this._done) {
        const total = this._sessionQs.length || 1;
        const pct = Math.round((this._correct / total) * 100);
        contentHtml = `
          <div class="text-center py-6 space-y-4">
            <div class="text-[11px] font-mono uppercase tracking-widest text-indigo-400 font-bold">Confusables Clinic Complete</div>
            <div class="font-serif text-4xl font-bold ${pct >= 75 ? 'text-emerald-500' : 'text-amber-500'}">${this._correct}/${total} (${pct}%)</div>
            <p class="text-xs text-slate-500 dark:text-slate-400">+20 XP logged and per-pair accuracy saved for Cloud Sync.</p>
            <div class="flex items-center justify-center gap-2">
              <button type="button" id="uc-btn-retry-conf" class="px-4 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white">Drill Again</button>
              <button type="button" id="uc-btn-back-pairs" class="px-4 py-2 rounded-xl text-xs border border-slate-300 dark:border-slate-700">All Pairs</button>
            </div>
          </div>`;
      } else {
        // ACTIVE CONFUSABLE DRILL QUESTION
        const q = this._sessionQs[this._qIdx];
        const ok = this._answered && String(this._picked).toLowerCase() === String(q.ans).toLowerCase();
        const completedSentence = q.s.replace('___', q.ans);

        contentHtml = `
          <div class="space-y-3.5 pt-3">
            <div class="flex items-center justify-between text-xs font-mono text-slate-400">
              <button type="button" id="uc-btn-back-pairs" class="text-slate-400 hover:text-amber-500">← Pairs</button>
              <span class="text-indigo-400 font-bold">${VV.escapeHtml(q.pairTitle)} · ${this._qIdx + 1}/${this._sessionQs.length}</span>
              <span>Score ${this._correct}</span>
            </div>

            <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/75 p-4 space-y-2">
              <div class="flex items-center justify-between gap-2">
                <span class="text-[10px] font-mono uppercase tracking-wider text-amber-500 font-bold">Choose the exact fit</span>
                <div class="flex items-center gap-1">
                  <button type="button" id="uc-btn-spk" class="px-2 py-0.5 rounded text-[10px] border border-slate-300 dark:border-slate-700 hover:border-amber-500">Audio</button>
                  <button type="button" id="uc-btn-spk-slow" class="px-2 py-0.5 rounded text-[10px] font-mono border border-slate-300 dark:border-slate-700 hover:border-indigo-500">0.75x</button>
                </div>
              </div>
              <p class="font-serif text-lg sm:text-xl font-bold leading-snug">${VV.escapeHtml(this._answered ? completedSentence : q.s)}</p>
              <p class="text-xs italic text-slate-500 dark:text-slate-400">${VV.escapeHtml(q.en)}</p>
            </div>

            <div class="grid ${q.opts.length === 3 ? 'grid-cols-3' : 'grid-cols-2'} gap-2">
              ${q.opts.map((opt) => {
                let cls = 'border-slate-200 dark:border-slate-700 hover:border-amber-500';
                if (this._answered) {
                  if (opt.toLowerCase() === q.ans.toLowerCase()) cls = 'border-emerald-500 bg-emerald-500/15 text-emerald-500 font-bold';
                  else if (opt === this._picked) cls = 'border-rose-500 bg-rose-500/15 text-rose-500';
                  else cls = 'opacity-45 border-slate-200 dark:border-slate-800';
                }
                return `<button type="button" data-uc-opt="${VV.escapeHtml(opt)}" ${this._answered ? 'disabled' : ''} class="p-3 rounded-xl border text-center text-sm font-semibold transition ${cls}">${VV.escapeHtml(opt)}</button>`;
              }).join('')}
            </div>

            ${this._answered ? `
              <div class="rounded-xl border ${ok ? 'border-emerald-500/40 bg-emerald-500/10' : 'border-rose-500/40 bg-rose-500/10'} p-3.5 space-y-1 text-xs">
                <div class="font-bold ${ok ? 'text-emerald-500' : 'text-rose-500'}">${ok ? 'Exact fit!' : `Correct choice: ${VV.escapeHtml(q.ans)}`}</div>
                <p class="text-slate-700 dark:text-slate-200">${VV.escapeHtml(q.why)}</p>
                <p class="text-[11px] text-amber-500/90 pt-1 border-t border-slate-200/50 dark:border-slate-800">${VV.escapeHtml(q.rule)}</p>
              </div>
              <div class="flex justify-end">
                <button type="button" id="uc-btn-next" class="px-5 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white">${this._qIdx + 1 >= this._sessionQs.length ? 'Finish Clinic' : 'Next Contrast \u2192'}</button>
              </div>` : ''}
          </div>`;
      }

      body.innerHTML = `${tabBar}${contentHtml}`;

      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      bind('uc-tab-units', async () => {
        this.tab = 'units';
        this._activeSession = false;
        if (!this._unitCache[this.lang]) await this.buildUnitsForLang(this.lang);
        this.render();
      });
      bind('uc-tab-conf', () => { this.tab = 'confusables'; this._activeSession = false; this.render(); });
      bind('uc-btn-mixed-10', () => this.startConfusableSession('all'));
      bind('uc-btn-back-pairs', () => { this._activeSession = false; this.render(); });
      bind('uc-btn-retry-conf', () => this.startConfusableSession(this._pairFilter));
      bind('uc-btn-next', () => this.nextConfusable());

      document.querySelectorAll('[data-uc-launch]').forEach((b) => {
        b.onclick = () => this.launchUnit(this.lang, b.dataset.ucLaunch);
      });
      document.querySelectorAll('[data-uc-pair]').forEach((b) => {
        b.onclick = () => this.startConfusableSession(b.dataset.ucPair);
      });
      document.querySelectorAll('[data-uc-opt]').forEach((b) => {
        b.onclick = () => this.answerConfusable(b.dataset.ucOpt);
      });

      if (this._activeSession && !this._done && this._sessionQs[this._qIdx]) {
        const q = this._sessionQs[this._qIdx];
        const spoken = this._answered ? q.s.replace('___', q.ans) : q.s.replace('___', '...');
        bind('uc-btn-spk', () => { if (VV.tts) VV.tts.speak(spoken, this.lang); });
        bind('uc-btn-spk-slow', () => { if (VV.speakSlow) VV.speakSlow(spoken, this.lang); });
      }
    }
  };
})();
'''


UNITS_MODAL_HTML = """  <!-- BATCH 9E: Guided A1-A2 Thematic Units & Confusable Pairs Clinic Modal -->
  <div id="modal-units-clinic" class="hidden fixed inset-0 z-50 bg-slate-950/75 backdrop-blur-sm flex items-center justify-center p-3 sm:p-4">
    <div class="w-full max-w-3xl max-h-[90vh] flex flex-col rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-editorial-card shadow-2xl overflow-hidden">
      <div class="px-5 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between gap-2 shrink-0">
        <div class="min-w-0">
          <h2 id="modal-units-clinic-title" class="font-serif text-lg font-bold truncate">Guided Units & Confusables Clinic</h2>
          <p id="modal-units-clinic-sub" class="text-[11px] text-slate-500 dark:text-slate-400 truncate">100% ID-safe A1-A2 thematic playlists & head-to-head contrast drills.</p>
        </div>
        <button type="button" data-close-modal="modal-units-clinic" class="px-2.5 py-1 rounded-lg text-sm text-slate-400 hover:text-amber-500 shrink-0">×</button>
      </div>
      <div id="modal-units-clinic-body" class="p-4 sm:p-5 overflow-y-auto flex-1"></div>
    </div>
  </div>"""


def write_units_js():
    UNITS_JS.write_text(UNITS_CONFUSABLES_CODE.lstrip(), encoding="utf-8", newline="\n")
    print(f"[OK] Wrote js/units-confusables.js ({UNITS_JS.stat().st_size / 1024:.1f} KB)")


def patch_app_core():
    core = CORE_PATH.read_text(encoding="utf-8")

    # 1. Support activeUnit overlay cleanly inside VV.flashcardsApp.open()
    if "this.activeUnit" not in core:
        old_open_block = """      this.deckSource = deck.source;
      this.totalDeckCards = deck.cards.length;
      this._lastDeckCards = deck.cards;

      let list = deck.cards.slice();
      if (focusCardId) this.filter = 'all';"""

        new_open_block = """      if (this.activeUnit && (focusCardId || this.activeUnit.lang !== lang || (this.activeUnit.levelSnap && this.activeUnit.levelSnap !== level))) {
        this.activeUnit = null;
      }
      const baseCards = (this.activeUnit && Array.isArray(this.activeUnit.cards) && this.activeUnit.cards.length)
        ? this.activeUnit.cards
        : deck.cards;
      this.deckSource = this.activeUnit ? 'unit' : deck.source;
      this.totalDeckCards = baseCards.length;
      this._lastDeckCards = baseCards;

      let list = baseCards.slice();
      if (focusCardId) this.filter = 'all';"""
        if old_open_block not in core:
            raise RuntimeError("Could not locate deck.cards setup block in VV.flashcardsApp.open()")
        core = core.replace(old_open_block, new_open_block, 1)

    # 2. Add Unit exit pill / Units launch button inside Flashcards header + bind events
    if "fc-btn-units" not in core:
        old_read_btn = """            <button type="button" id="fc-btn-readers" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-emerald-500/45 bg-emerald-500/10 text-emerald-500 dark:text-emerald-300 hover:bg-emerald-500/20 transition">Read</button>"""
        new_read_btn = (
            """            ${this.activeUnit ? `<button type="button" id="fc-btn-exit-unit" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-amber-500/60 bg-amber-500/15 text-amber-500 hover:bg-amber-500/25 transition">${VV.escapeHtml(this.activeUnit.title)} ×</button>` : '<button type="button" id="fc-btn-units" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-sky-500/45 bg-sky-500/10 text-sky-500 dark:text-sky-300 hover:bg-sky-500/20 transition">Units</button>'}\n"""
            + old_read_btn
        )
        if old_read_btn not in core:
            raise RuntimeError("Could not locate fc-btn-readers in VV.flashcardsApp.render()")
        core = core.replace(old_read_btn, new_read_btn, 1)

        old_read_bind = "bind('fc-btn-readers', () => { if (VV.readersApp) VV.readersApp.open(VV.getLang()); });"
        new_read_bind = (
            old_read_bind + "\n"
            "      bind('fc-btn-units', () => { if (VV.unitsClinic) VV.unitsClinic.open('units', VV.getLang()); });\n"
            "      bind('fc-btn-exit-unit', () => { this.activeUnit = null; this.open(); });"
        )
        if old_read_bind not in core:
            raise RuntimeError("Could not locate fc-btn-readers binding in bindEvents()")
        core = core.replace(old_read_bind, new_read_bind, 1)

    # 3. Add Guided Units & Confusables Clinic buttons to Home Daily Study Hub
    if "vv-btn-home-units" not in core:
        old_ec_btn = """          <button type="button" id="vv-btn-home-exam-coach" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-amber-500/45 bg-amber-500/10 text-amber-500 dark:text-amber-300 hover:bg-amber-500/20 transition">
            Speaking & Essay Lab
          </button>"""
        new_ec_btn = (
            old_ec_btn + "\n"
            '          <button type="button" id="vv-btn-home-units" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-teal-500/45 bg-teal-500/10 text-teal-500 dark:text-teal-300 hover:bg-teal-500/20 transition">\n'
            '            Guided A1-A2 Units\n'
            '          </button>\n'
            '          <button type="button" id="vv-btn-home-confusables" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-rose-500/45 bg-rose-500/10 text-rose-500 dark:text-rose-300 hover:bg-rose-500/20 transition">\n'
            '            Confusables Clinic${VV.unitsClinic ? ` (${VV.unitsClinic.getMasteredPairCount(lang)}/8)` : \'\'}\n'
            '          </button>'
        )
        if old_ec_btn not in core:
            raise RuntimeError("Could not locate vv-btn-home-exam-coach in js/app-core.js")
        core = core.replace(old_ec_btn, new_ec_btn, 1)

        old_ec_bind = "const ecBtn = document.getElementById('vv-btn-home-exam-coach');\n    if (ecBtn) ecBtn.onclick = () => { if (VV.examCoach) VV.examCoach.open('speaking', lang, level); };"
        new_ec_bind = (
            old_ec_bind + "\n\n"
            "    const unBtn = document.getElementById('vv-btn-home-units');\n"
            "    if (unBtn) unBtn.onclick = () => { if (VV.unitsClinic) VV.unitsClinic.open('units', lang); };\n\n"
            "    const cfBtn = document.getElementById('vv-btn-home-confusables');\n"
            "    if (cfBtn) cfBtn.onclick = () => { if (VV.unitsClinic) VV.unitsClinic.open('confusables', lang); };"
        )
        if old_ec_bind not in core:
            raise RuntimeError("Could not locate vv-btn-home-exam-coach listener in js/app-core.js")
        core = core.replace(old_ec_bind, new_ec_bind, 1)

    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Patched js/app-core.js (activeUnit overlay, Unit exit pill & Home Hub buttons)")


def wire_index_and_sw():
    html = INDEX_PATH.read_text(encoding="utf-8")

    if 'id="modal-units-clinic"' not in html:
        if 'id="modal-exam-coach"' in html:
            html = html.replace(
                "  <!-- BATCH 9D: Speaking Mock Simulator & Live Essay Connector Coach Modal -->",
                UNITS_MODAL_HTML + "\n\n  <!-- BATCH 9D: Speaking Mock Simulator & Live Essay Connector Coach Modal -->",
                1,
            )
        else:
            html = html.replace("</body>", UNITS_MODAL_HTML + "\n</body>", 1)

    if "units-confusables.js" not in html:
        tag = f'<script src="/js/units-confusables.js?v={CACHE_TAG}"></script>'
        html, n = re.subn(
            r'(<script\s+src="/js/exam-coach\.js(?:\?v=[\w.-]+)?"></script>)',
            lambda m: m.group(1) + "\n  " + tag,
            html,
            count=1,
        )
        if n != 1:
            raise RuntimeError("Could not locate /js/exam-coach.js script tag in index.html")

    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_PATH.read_text(encoding="utf-8")
    if "/js/units-confusables.js" not in sw:
        sw = sw.replace(
            "'/js/exam-coach.js",
            f"'/js/units-confusables.js?v={CACHE_TAG}',\n  '/js/exam-coach.js",
            1,
        )
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Wired js/units-confusables.js & #modal-units-clinic into index.html & sw.js ({CACHE_TAG})")


E2E_9E_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 9E QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;

const rendered = {};
const homePrepended = [];
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  body: { contains: () => true },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  createElement: (tag) => ({
    tagName: tag.toUpperCase(), id: '', className: '', innerHTML: '', textContent: '', style: {},
    classList: { add: () => {}, remove: () => {}, toggle: () => {} },
    querySelector: () => null, remove: () => {}
  }),
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: (id) => {
    if (id === 'view-home') return { innerHTML: '<div>hero</div>', prepend: (el) => homePrepended.push(el) };
    if (id === 'vv-home-daily-hub') return null;
    return {
      set innerHTML(v) { rendered[id] = v; },
      get innerHTML() { return rendered[id] || ''; },
      textContent: '',
      style: {},
      classList: { contains: () => false, toggle: () => {}, add: () => {}, remove: () => {} },
      appendChild: () => {}, removeChild: () => {}, focus: () => {}
    };
  }
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/retention-engine.js');
require('C:/VerbaVia/js/data-vocab.js');
require('C:/VerbaVia/js/data-verbs.js');
require('C:/VerbaVia/js/verb-conjugator.js');
require('C:/VerbaVia/js/active-drills.js');
require('C:/VerbaVia/js/graded-readers.js');
require('C:/VerbaVia/js/exam-coach.js');
require('C:/VerbaVia/js/units-confusables.js');
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;
const uc = VV.unitsClinic;

// 1. Validate all 24 confusable pairs (8 per lang) & 96 drills have valid options containing exact answer
['fr', 'de', 'es'].forEach((l) => {
  const pairs = uc.getPairs(l);
  assert(pairs.length === 8, `Expected 8 confusable pairs for ${l}, got ${pairs.length}`);
  pairs.forEach((p) => {
    assert(p.drills.length === 4, `Expected 4 drills in ${p.id}`);
    p.drills.forEach((d) => {
      assert(d.s.includes('___') && d.opts.includes(d.ans) && d.why.length > 10, `Invalid drill in ${p.id}: ${d.s}`);
    });
  });
});

// 2. Test Guided A1-A2 Units overlay on real FR A1 & A2 decks (1,700 cards, 0 ID loss)
const frA1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/a1.json', 'utf8'));
const frA2 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/a2.json', 'utf8'));
VV.loadDeck = async (_lang, lv) => ({
  source: 'json',
  level: lv,
  cards: lv === 'A1' ? frA1 : (lv === 'A2' ? frA2 : [])
});

VV.state.srs = {};
frA1.slice(0, 100).forEach((c) => { VV.state.srs[c.id] = { status: 'mastered', goodCount: 3, reps: 4 }; });

(async () => {
  const units = await uc.buildUnitsForLang('fr');
  assert(units.length === 8, 'Expected 8 FR thematic units');
  const totalAssigned = units.reduce((acc, u) => acc + u.cards.length, 0);
  assert(totalAssigned === frA1.length + frA2.length, `Expected all ${frA1.length + frA2.length} A1+A2 cards partitioned cleanly, got ${totalAssigned}`);
  units.forEach((u) => {
    assert(u.cards.length >= 20, `Unit ${u.id} unexpectedly small: ${u.cards.length}`);
  });

  // 3. Launch Unit 'food' -> Flashcards queue loads strictly that unit's cards with exit pill, then restores full A1 deck
  VV.router = { slugFor: () => 'french', navigate: () => VV.flashcardsApp.open() };
  const foodUnit = units.find((u) => u.id === 'food');
  assert(uc.launchUnit('fr', 'food') === true, 'launchUnit failed');
  await VV.flashcardsApp.open();
  assert(VV.flashcardsApp.activeUnit && VV.flashcardsApp.activeUnit.id === 'food', 'activeUnit not active in flashcardsApp');
  assert(VV.flashcardsApp.totalDeckCards === foodUnit.cards.length, 'Unit totalDeckCards mismatch');
  assert((rendered['view-flashcards'] || '').includes('id="fc-btn-exit-unit"'), 'Unit exit pill missing from Flashcards header');

  // Exiting unit restores full 800-card A1 deck
  VV.flashcardsApp.activeUnit = null;
  await VV.flashcardsApp.open();
  assert(VV.flashcardsApp.totalDeckCards === frA1.length, 'Exiting unit did not restore full 800-card A1 deck');

  // 4. Run a 4-question Confusable Pair session -> updates stats & awards +20 XP
  VV.state.xp = 200;
  uc.lang = 'fr';
  uc.tab = 'confusables';
  uc.startConfusableSession('fr-savoir-connaitre');
  assert(uc._sessionQs.length === 4, 'Expected 4 questions for single pair');
  for (let i = 0; i < 4; i++) {
    uc.answerConfusable(uc._sessionQs[uc._qIdx].ans);
    uc.nextConfusable();
  }
  assert(uc._done === true && uc._correct === 4, 'Confusable session did not complete with 4/4');
  assert(VV.state.xp === 220, 'Expected +20 XP after Confusable Clinic');
  assert(uc.getMasteredPairCount('fr') === 1, 'Expected 1 mastered pair after 4/4');

  // 5. Home Hub renders Guided Units & Confusables Clinic buttons
  VV.injectHomeBeginnerHub();
  const hubHtml = homePrepended[homePrepended.length - 1].innerHTML;
  assert(hubHtml.includes('vv-btn-home-units') && hubHtml.includes('vv-btn-home-confusables') && hubHtml.includes('(1/8)'), 'Home Hub missing Guided Units or Confusables Clinic (1/8) button');

  console.log(`[PASS] Batch 9E QA PASSED: 8 FR units (${totalAssigned} A1+A2 cards partitioned with 0 ID loss), 24 pairs / 96 drills, Confusables +20 XP & Home Hub verified!`);
  process.exit(0);
})().catch((e) => { console.error(e); process.exit(1); });
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/retention-engine.js", "js/active-drills.js", "js/graded-readers.js", "js/exam-coach.js", "js/units-confusables.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_9E_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 9E E2E failed:\n{ut.stderr}")


def main():
    write_units_js()
    patch_app_core()
    wire_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 9E COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()