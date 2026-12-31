#!/usr/bin/env python3
r"""
VerbaVia Batch 12C-1: Zero-Boilerplate B1 Sweep for German (6) & Spanish (135)
- Repairs 5 DE B1 + 111 ES B1 valid cards in-place with handcrafted, natural sentences & fixed senses
  (eliminating broken/vulgar leaks like de Leib, es rusa, es bien cuidado, es prima).
- Replaces 1 DE B1 + 24 ES B1 junk/vulgar/letter-name slots in-place with curated CEFR B1 expressions.
- Asserts 0 remaining boilerplate in de/b1.json & es/b1.json, 0 ID shifts & 0 duplicates across all 51,000 cards.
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
CACHE_TAG = "20261231b12c1"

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
# 1. HANDCRAFTED IN-PLACE REPAIRS: DE B1 (5) & ES B1 (111)
# Tuple format: (meaning_or_None, example, exampleEn, explanation_or_None[, extra_dict])
# ---------------------------------------------------------------------------
DE_FIXES = {
    "de-b1-1383": (
        "body, torso, belly (idiom: mit Leib und Seele = heart and soul)",
        "Sie widmet sich ihrer Arbeit als Musikerin mit Leib und Seele.",
        "She devotes herself to her work as a musician heart and soul.",
        "Masculine noun (der Leib; plural: die Leiber); common in idioms like 'mit Leib und Seele' and 'am eigenen Leib erfahren'.",
    ),
    "de-b1-1428": (
        "gang, crew; rink board, cushion (sports)",
        "Die Polizei nahm eine gut organisierte Bande nach monatelangen Ermittlungen fest.",
        "The police arrested a well-organized gang after months of investigation.",
        "Feminine noun (die Bande; plural: die Banden): a gang/crew, or the perimeter boards of a hockey rink or billiard table.",
    ),
    "de-b1-1433": (
        "head (literary/elevated); chief, head (of a group)",
        "Der König neigte sein Haupt zum Zeichen des Respekts vor den Bürgern.",
        "The king bowed his head as a sign of respect before the citizens.",
        "Neuter noun (das Haupt; plural: die Häupter); elevated synonym of 'Kopf', still productive in compounds like 'Hauptstadt' and 'Hauptsache'.",
    ),
    "de-b1-1467": (
        "renovation, remodeling, conversion, restructuring",
        "Nach dem langen Umbau erstrahlt der alte Bahnhof in modernem Glanz.",
        "After the lengthy renovation, the old train station shines in modern splendor.",
        "Masculine noun (der Umbau; plural: die Umbauten) from 'umbauen' (to remodel/restructure).",
    ),
    "de-b1-1485": (
        "superego (psychology)",
        "In Freuds Modell vertritt das Über-Ich moralische Normen und das Gewissen.",
        "In Freud's model, the superego represents moral norms and conscience.",
        "Neuter psychology term (das Über-Ich) coined by Sigmund Freud alongside 'das Es' and 'das Ich'.",
    ),
}

ES_FIXES = {
    "es-b1-0035": ("general knowledge, general culture", "Leer prensa internacional todos los días amplía mucho tu cultura general.", "Reading international press every day greatly broadens your general knowledge.", "Feminine noun phrase (la cultura general)."),
    "es-b1-0052": ("social welfare program, charitable foundation", "La fundación financia becas escolares a través de su obra social.", "The foundation funds school scholarships through its social welfare program.", "Feminine noun phrase (la obra social); in Argentina, also health insurance plan."),
    "es-b1-0053": ("personal law, personal right", "El abogado explicó la diferencia entre el derecho personal y los bienes materiales.", "The lawyer explained the difference between personal rights and material property.", "Masculine legal phrase (el derecho personal)."),
    "es-b1-0057": ("public law", "En segundo curso de la carrera estudiamos derecho público y administración.", "In the second year of the degree we study public law and administration.", "Masculine legal phrase (el derecho público)."),
    "es-b1-0058": ("Common Era (CE)", "El templo original fue construido en el siglo segundo de la era común.", "The original temple was built in the second century of the Common Era.", "Feminine historical phrase (la era común, abbreviated e. c.)."),
    "es-b1-0059": ("international law", "Los tratados comerciales se rigen por las normas del derecho internacional.", "Trade treaties are governed by the rules of international law.", "Masculine legal phrase (el derecho internacional)."),
    "es-b1-0066": ("marital status", "El formulario de visado pide indicar tu nacionalidad y tu estado civil.", "The visa form asks you to indicate your nationality and marital status.", "Masculine administrative phrase (el estado civil: soltero, casado, etc.)."),
    "es-b1-0073": ("royal highway, main historic road", "Los senderistas siguieron el antiguo camino real que cruza la sierra.", "The hikers followed the old royal road crossing the mountain range.", "Masculine historical/geographic phrase (el camino real)."),
    "es-b1-0077": ("free period, free hour, spare time", "Aproveché una hora libre entre reuniones para terminar el informe.", "I took advantage of a free hour between meetings to finish the report.", "Feminine everyday phrase (una hora libre)."),
    "es-b1-0079": ("chief justice, supreme magistrate (historical)", "El historiador analizó el papel del justicia mayor en el antiguo reino de Aragón.", "The historian analyzed the role of the chief justice in the former Kingdom of Aragon.", "Historical legal office (el/la justicia mayor)."),
    "es-b1-0081": ("I spy (children's guessing game)", "Durante el viaje en coche jugamos al veo veo para entretener a los niños.", "During the car trip we played I spy to keep the children entertained.", "Masculine game name (el veo veo: 'Veo, veo... ¿Qué ves?')."),
    "es-b1-0103": ("cliché, platitude, truism", "El profesor nos pidió evitar cualquier lugar común al redactar el ensayo.", "The teacher asked us to avoid any cliché when writing the essay.", "Masculine noun phrase (un lugar común, lugares comunes)."),
    "es-b1-0105": ("share capital, equity capital; social capital", "Los fundadores ampliaron el capital social de la empresa para abrir dos oficinas.", "The founders increased the company's share capital to open two offices.", "Masculine finance/sociology term (el capital social)."),
    "es-b1-0107": ("main square, town square", "Todos los domingos hay un mercado de libros antiguos en la plaza mayor.", "Every Sunday there is an antique book market in the main square.", "Feminine urban phrase (la plaza mayor)."),
    "es-b1-0109": ("first cause, primary cause", "En clase de filosofía debatimos el concepto aristotélico de causa primera.", "In philosophy class we debated the Aristotelian concept of first cause.", "Feminine philosophical phrase (la causa primera)."),
    "es-b1-0135": ("breath of fresh air, fresh approach", "La llegada de la nueva directora trajo un aire nuevo a toda la redacción.", "The arrival of the new director brought a breath of fresh air to the whole newsroom.", "Masculine idiomatic phrase (un aire nuevo)."),
    "es-b1-0142": ("holy war", "El capítulo explica cómo los cronistas medievales describían una guerra santa.", "The chapter explains how medieval chroniclers described a holy war.", "Feminine historical phrase (la guerra santa)."),
    "es-b1-0150": ("social justice", "Numerosas organizaciones ciudadanas trabajan para promover la justicia social.", "Many civic organizations work to promote social justice.", "Feminine civic/political phrase (la justicia social)."),
    "es-b1-0151": ("free love", "El documental repasa los movimientos culturales que defendían el amor libre en los años sesenta.", "The documentary reviews the cultural movements that championed free love in the 1960s.", "Masculine cultural/historical phrase (el amor libre)."),
    "es-b1-0152": ("public order, law and order", "Las autoridades reforzaron la vigilancia para garantizar el orden público durante la final.", "Authorities increased security to ensure public order during the final.", "Masculine legal/civic phrase (el orden público)."),
    "es-b1-0169": ("calendar year", "Las vacaciones deben disfrutarse antes de que finalice el año natural.", "Vacation days must be used before the calendar year ends.", "Masculine administrative phrase (el año natural: Jan 1 to Dec 31)."),
    "es-b1-0170": ("final cause, ultimate purpose", "Para comprender un diseño hay que preguntarse cuál es su causa final.", "To understand a design one must ask what its ultimate purpose is.", "Feminine philosophical phrase (la causa final)."),
    "es-b1-0183": ("political right; constitutional law", "El derecho al voto es un derecho político esencial en cualquier democracia.", "The right to vote is an essential political right in any democracy.", "Masculine civic/legal phrase (el derecho político)."),
    "es-b1-0187": ("public safety, public security", "El ayuntamiento invirtió en mejor iluminación para reforzar la seguridad pública.", "City hall invested in better lighting to strengthen public safety.", "Feminine civic phrase (la seguridad pública)."),
    "es-b1-0202": ("clean and jerk (weightlifting); two-stroke (engine)", "El levantador batió su marca personal en la prueba de dos tiempos.", "The weightlifter broke his personal record in the clean and jerk event.", "Masculine sports/mechanics phrase (dos tiempos; motor de dos tiempos = two-stroke engine)."),
    "es-b1-0206": ("undeclared cash, black money, dirty money", "La agencia tributaria endureció los controles para combatir el dinero negro.", "The tax agency tightened controls to combat undeclared cash.", "Masculine economics/news phrase (el dinero negro)."),
    "es-b1-0208": ("live action (film / TV)", "El estudio anunció una versión en acción real de la famosa película animada.", "The studio announced a live-action version of the famous animated film.", "Feminine media phrase (en acción real)."),
    "es-b1-0209": ("live action; real image", "La serie combina escenarios digitales con escenas rodadas en imagen real.", "The series blends digital sets with scenes shot in live action.", "Feminine cinema/optics phrase (la imagen real)."),
    "es-b1-0211": ("folk wisdom, common knowledge", "Muchos refranes sobre el clima provienen del saber popular acumulado durante siglos.", "Many proverbs about the weather come from folk wisdom accumulated over centuries.", "Masculine cultural phrase (el saber popular)."),
    "es-b1-0223": ("social media", "La campaña se difundió rápidamente por todos los medios sociales.", "The campaign spread rapidly across all social media.", "Masculine plural phrase (los medios sociales; also 'las redes sociales')."),
    "es-b1-0225": ("political economy", "En su maestría cursó un seminario avanzado de economía política europea.", "In her master's program she took an advanced seminar in European political economy.", "Feminine academic phrase (la economía política)."),
    "es-b1-0246": ("public office, public official", "Quien ocupa un cargo público debe rendir cuentas de su gestión.", "Anyone holding public office must be accountable for their management.", "Masculine civic phrase (un cargo público)."),
    "es-b1-0249": ("public enterprise, state-owned company", "La empresa pública de ferrocarriles modernizó su flota de trenes regionales.", "The state-owned railway company modernized its fleet of regional trains.", "Feminine economics phrase (una empresa pública)."),
    "es-b1-0266": ("secretariat, administrative office, registrar's office", "Debes entregar el título compulsado en la secretaría de la facultad antes del viernes.", "You must submit the certified degree at the faculty registrar's office before Friday.", "Feminine noun (la secretaría — note the accent on í; 'la secretaria' without accent = secretary)."),
    "es-b1-0285": ("public works, public infrastructure project", "La nueva línea de metro es la mayor obra pública de la ciudad en veinte años.", "The new metro line is the city's largest public works project in twenty years.", "Feminine noun phrase (una obra pública, obras públicas)."),
    "es-b1-0291": ("common law, general law", "El seminario comparó el derecho común anglosajón con el sistema continental.", "The seminar compared Anglo-Saxon common law with the continental system.", "Masculine legal phrase (el derecho común)."),
    "es-b1-0292": ("web address, URL", "Anota bien la dirección web del portal para consultar tus calificaciones.", "Write down the portal's web address carefully to check your grades.", "Feminine tech phrase (la dirección web)."),
    "es-b1-0333": ("senior executive, high-ranking official", "Un alto cargo del ministerio inauguró el foro sobre transición energética.", "A high-ranking ministry official opened the forum on energy transition.", "Masculine business/government phrase (un alto cargo)."),
    "es-b1-0335": ("civil service", "Miles de graduados preparan oposiciones para ingresar en el servicio civil.", "Thousands of graduates prepare for exams to enter the civil service.", "Masculine administrative phrase (el servicio civil)."),
    "es-b1-0338": ("lesser of two evils", "Aplazar el viaje una semana fue el mal menor frente a la tormenta anunciada.", "Postponing the trip by a week was the lesser of two evils given the forecast storm.", "Masculine idiomatic phrase (el mal menor)."),
    "es-b1-0373": ("free market", "Los economistas debatieron las ventajas y los límites del mercado libre.", "The economists debated the advantages and limits of the free market.", "Masculine economics phrase (el mercado libre)."),
    "es-b1-0377": ("civil law", "Los contratos de alquiler y las herencias pertenecen al ámbito del derecho civil.", "Rental contracts and inheritances belong to the field of civil law.", "Masculine legal phrase (el derecho civil)."),
    "es-b1-0378": ("university residence hall, residential college", "Durante su primer año en Madrid vivió en un colegio mayor cerca del campus.", "During her first year in Madrid she lived in a university residence hall near campus.", "Masculine university term in Spain (un colegio mayor)."),
    "es-b1-0404": ("term of office, mandate, order", "Al concluir su segundo mandato, la alcaldesa decidió retirarse de la política.", "Upon finishing her second term of office, the mayor decided to retire from politics.", "Masculine noun (el mandato; plural: los mandatos)."),
    "es-b1-0427": ("first place, pole position", "El corredor mantuvo la primera posición desde la tercera vuelta hasta la meta.", "The driver held first place from the third lap all the way to the finish.", "Feminine sports/ranking phrase (la primera posición)."),
    "es-b1-0433": ("popular front (political coalition)", "El curso de historia del siglo XX dedica una unidad al frente popular.", "The 20th-century history course devotes a unit to the popular front.", "Masculine political/historical phrase (el frente popular)."),
    "es-b1-0434": ("natural law", "Las leyes de la física describen cada ley natural que observamos en el universo.", "The laws of physics describe each natural law we observe in the universe.", "Feminine science/philosophy phrase (la ley natural)."),
    "es-b1-0435": ("midfield (sports); midline, center line", "El entrenador reforzó la línea media para recuperar más balones.", "The coach strengthened the midfield to win back more balls.", "Feminine sports/geometry phrase (la línea media)."),
    "es-b1-0436": ("civil society", "La participación activa de la sociedad civil fortalece las instituciones locales.", "Active participation by civil society strengthens local institutions.", "Feminine civic phrase (la sociedad civil)."),
    "es-b1-0472": ("biological child (historically: child born out of wedlock)", "La ley moderna otorga exactamente los mismos derechos a cualquier hijo natural o adoptivo.", "Modern law grants the exact same rights to any biological or adopted child.", "Masculine legal/family phrase (un hijo natural)."),
    "es-b1-0478": ("highland, upland, high ground", "El café cultivado en tierra alta suele tener un aroma más intenso.", "Coffee grown in highland areas usually has a stronger aroma.", "Feminine geographic phrase (tierra alta, tierras altas)."),
    "es-b1-0480": ("nation-state", "La conferencia analizó cómo la globalización transforma el concepto de estado nación.", "The conference analyzed how globalization transforms the concept of the nation-state.", "Masculine political science phrase (el estado nación)."),
    "es-b1-0550": ("B-side (of a record); flip side, hidden side", "En aquel vinilo antiguo la canción más original estaba escondida en la cara B.", "On that old vinyl record the most original song was hidden on the B-side.", "Feminine music/idiomatic phrase (la cara B)."),
    "es-b1-0552": ("nouveau riche, newly rich person", "La sátira retrata con humor las extravagancias de un nuevo rico.", "The satire humorously portrays the extravagances of a nouveau riche character.", "Masculine noun phrase (un nuevo rico, nuevos ricos)."),
    "es-b1-0553": ("the fourth estate (the press / journalism)", "La prensa independiente ha sido llamada tradicionalmente el cuarto poder.", "The independent press has traditionally been called the fourth estate.", "Masculine media/civics phrase (el cuarto poder)."),
    "es-b1-0557": ("law enforcement, police force", "La fuerza pública acordonó la avenida tras el accidente de tráfico.", "Law enforcement cordoned off the avenue after the traffic accident.", "Feminine civic phrase (la fuerza pública)."),
    "es-b1-0566": ("female cousin; bonus, insurance premium", "Mi prima recibió una prima anual muy buena por superar sus objetivos de ventas.", "My cousin received a very good annual bonus for exceeding her sales targets.", "Feminine noun (la prima): everyday meaning is 'female cousin'; in finance/work, 'bonus' or 'insurance premium'."),
    "es-b1-0593": ("federal city", "Berlín y Viena funcionan a la vez como capitales y como ciudad federal.", "Berlin and Vienna function both as capitals and as federal cities.", "Feminine geographic/political phrase (una ciudad federal)."),
    "es-b1-0599": ("lowland, plain", "El río se ensancha y corre despacio al llegar a la tierra baja del valle.", "The river widens and flows slowly upon reaching the valley lowland.", "Feminine geographic phrase (tierra baja, tierras bajas)."),
    "es-b1-0601": ("public image, public reputation", "La empresa contrató asesores para mejorar su imagen pública tras la crisis.", "The company hired advisors to improve its public image after the crisis.", "Feminine communications/PR phrase (la imagen pública)."),
    "es-b1-0603": ("natural law, natural right", "Los pensadores ilustrados defendían el derecho natural a la libertad individual.", "Enlightenment thinkers defended the natural right to individual liberty.", "Masculine legal/philosophical phrase (el derecho natural)."),
    "es-b1-0651": ("eigenvalue (mathematics); intrinsic value", "En álgebra lineal calculamos cada valor propio de la matriz antes de diagonalizarla.", "In linear algebra we calculate each eigenvalue of the matrix before diagonalizing it.", "Masculine math/analytics phrase (un valor propio)."),
    "es-b1-0654": ("overpass, flyover", "Construyeron un paso superior peatonal para cruzar la autopista con seguridad.", "They built a pedestrian overpass to cross the highway safely.", "Masculine infrastructure phrase (un paso superior; opposite: paso subterráneo)."),
    "es-b1-0660": ("member state", "Cada estado miembro de la Unión Europea participa en las decisiones del consejo.", "Each member state of the European Union participates in council decisions.", "Masculine diplomatic/EU phrase (un estado miembro, estados miembros)."),
    "es-b1-0662": ("country risk, sovereign risk (finance)", "Los inversores evalúan el riesgo país antes de financiar proyectos de infraestructura.", "Investors assess country risk before financing infrastructure projects.", "Masculine finance phrase (el riesgo país)."),
    "es-b1-0663": ("scatterbrain, bad judgment, poor sense", "No es mala persona, pero a veces tiene mala cabeza y olvida sus compromisos.", "He isn't a bad person, but sometimes he has poor judgment and forgets his commitments.", "Feminine idiom ('tener mala cabeza' = to be scatterbrained / reckless)."),
    "es-b1-0695": ("member country", "La cumbre reunió a los ministros de economía de cada país miembro.", "The summit brought together the finance ministers of every member country.", "Masculine international-relations phrase (un país miembro)."),
    "es-b1-0708": ("webcam", "Comprueba el micrófono y la cámara web cinco minutos antes de la entrevista en línea.", "Check your microphone and webcam five minutes before the online interview.", "Feminine tech noun phrase (la cámara web)."),
    "es-b1-0710": ("lower class, working class", "El estudio histórico analiza las condiciones de vivienda de la clase baja en 1900.", "The historical study analyzes the housing conditions of the lower class in 1900.", "Feminine sociological phrase (la clase baja)."),
    "es-b1-0714": ("military order", "El castillo medieval perteneció durante siglos a una antigua orden militar.", "The medieval castle belonged for centuries to an ancient military order.", "Feminine historical phrase (una orden militar)."),
    "es-b1-0715": ("fine dining, good food", "Esta región es famosa en toda Europa por sus mercados y su buena mesa.", "This region is famous across Europe for its markets and fine dining.", "Feminine cultural phrase (la buena mesa = gastronomy / good eating)."),
    "es-b1-0717": ("holy year (e.g., Camino de Santiago Jubilee)", "Durante el año santo llegan miles de peregrinos adicionales a Santiago de Compostela.", "During the holy year thousands of additional pilgrims arrive in Santiago de Compostela.", "Masculine cultural phrase (el año santo)."),
    "es-b1-0760": ("friendly fire", "El informe investigó cómo evitar incidentes de fuego amigo mediante mejores comunicaciones.", "The report investigated how to prevent friendly fire incidents through better communications.", "Masculine news/military phrase (el fuego amigo)."),
    "es-b1-0767": ("popular music, folk/pop music", "El festival mezcla música popular tradicional con arreglos contemporáneos.", "The festival blends traditional popular music with contemporary arrangements.", "Feminine cultural phrase (la música popular)."),
    "es-b1-0768": ("public sector", "Ella trabaja en el sector público diseñando políticas de transporte sostenible.", "She works in the public sector designing sustainable transport policies.", "Masculine economics phrase (el sector público; contrast: el sector privado)."),
    "es-b1-0828": ("medical report, injury report", "El club publicó el parte médico oficial para confirmar cuánto durará la recuperación.", "The club published the official medical report to confirm how long recovery will take.", "Masculine noun phrase (el parte médico — note masculine 'el parte' = official report/bulletin)."),
    "es-b1-0833": ("freestyle (swimming, music, sports)", "En la piscina suelo nadar quinientos metros en estilo libre para desconectar.", "At the pool I usually swim five hundred meters freestyle to unwind.", "Masculine sports/arts phrase (el estilo libre)."),
    "es-b1-0837": ("backcourt violation (basketball)", "El árbitro pitó campo atrás cuando el jugador volvió a pisar su propia mitad de pista.", "The referee called a backcourt violation when the player stepped back into his own half-court.", "Masculine basketball term (campo atrás)."),
    "es-b1-0892": ("culture war", "El ensayo analiza cómo las redes amplifican la llamada guerra cultural.", "The essay analyzes how social networks amplify the so-called culture war.", "Feminine media/politics phrase (la guerra cultural)."),
    "es-b1-0893": ("natural order", "El libro reflexiona sobre el equilibrio de los ecosistemas y el orden natural.", "The book reflects on ecosystem balance and the natural order.", "Masculine phrase (el orden natural)."),
    "es-b1-0894": ("Last Judgment (art / religion)", "Los visitantes admiraron el célebre fresco del juicio final en la capilla.", "Visitors admired the famous Last Judgment fresco in the chapel.", "Masculine art/cultural phrase (el juicio final)."),
    "es-b1-0929": ("follow-up, tracking, monitoring", "Hacemos un seguimiento semanal del proyecto para detectar retrasos a tiempo.", "We do a weekly follow-up on the project to catch delays on time.", "Masculine business/tech noun (el seguimiento; 'número de seguimiento' = tracking number)."),
    "es-b1-0944": ("political science", "Se graduó en ciencia política antes de especializarse en relaciones internacionales.", "She graduated in political science before specializing in international relations.", "Feminine academic phrase (la ciencia política / las ciencias políticas)."),
    "es-b1-0949": ("common stock, ordinary share; joint action", "Cada acción común otorga derecho a voto en la junta anual de accionistas.", "Each common share grants voting rights at the annual shareholders' meeting.", "Feminine finance/civic phrase (la acción común)."),
    "es-b1-0952": ("dot product, scalar product (math)", "El producto punto de dos vectores perpendiculares siempre es igual a cero.", "The dot product of two perpendicular vectors is always equal to zero.", "Masculine math/data phrase (el producto punto; also 'producto escalar')."),
    "es-b1-0976": ("Russian (feminine of ruso); ensaladilla rusa = potato salad", "Esta novela rusa del siglo XIX sigue fascinando a lectores de todo el mundo.", "This 19th-century Russian novel continues to fascinate readers worldwide.", "Feminine form of 'ruso' (adjective and noun: 'una rusa' = a Russian woman).", {"pos": "adj", "gender": "f", "article": ""}),
    "es-b1-0994": ("poor neighborhood, rough district, slum", "El documental muestra cómo la música transformó a los jóvenes de un barrio bajo.", "The documentary shows how music transformed young people in a poor neighborhood.", "Masculine urban phrase (un barrio bajo, barrios bajos)."),
    "es-b1-1000": ("black gold (oil / petroleum)", "Durante décadas la economía de la región dependió casi por completo del oro negro.", "For decades the region's economy depended almost entirely on black gold.", "Masculine figurative economics phrase (el oro negro = petroleum)."),
    "es-b1-1003": ("serious business, a big deal, another level", "Correr un maratón completo ya son palabras mayores y exige meses de preparación.", "Running a full marathon is serious business and requires months of preparation.", "Feminine plural idiom ('ser palabras mayores' = to be no joke / on another level)."),
    "es-b1-1005": ("swear word, curse word, bad word", "El locutor pidió disculpas en directo tras dejar escapar una mala palabra.", "The announcer apologized live after letting a swear word slip.", "Feminine everyday phrase (una mala palabra, malas palabras)."),
    "es-b1-1012": ("minor key, minor mode (music)", "La sonata en modo menor transmite una atmósfera serena y melancólica.", "The sonata in a minor key conveys a serene and melancholic atmosphere.", "Masculine music phrase (el modo menor; contrast: el modo mayor)."),
    "es-b1-1053": ("pull effect, magnet effect", "Un descuento agresivo puede generar un fuerte efecto llamada entre nuevos clientes.", "An aggressive discount can create a strong pull effect among new customers.", "Masculine media/economics phrase (el efecto llamada)."),
    "es-b1-1056": ("social contact, social interaction", "Mantener un contacto social regular resulta clave para el bienestar mental.", "Maintaining regular social contact is key for mental well-being.", "Masculine everyday phrase (el contacto social)."),
    "es-b1-1058": ("human capital", "Las compañías más competitivas invierten continuamente en formación y capital humano.", "The most competitive companies continually invest in training and human capital.", "Masculine business/economics phrase (el capital humano)."),
    "es-b1-1059": ("loved one", "Apoyar a un ser querido en un momento difícil demuestra verdadera cercanía.", "Supporting a loved one during a difficult moment shows true closeness.", "Masculine noun phrase (un ser querido, seres queridos)."),
    "es-b1-1061": ("public street, public road, thoroughfare", "Está prohibido aparcar bicicletas bloqueando el paso en la vía pública.", "Parking bicycles blocking the path on a public street is prohibited.", "Feminine formal/legal phrase (la vía pública)."),
    "es-b1-1092": ("transparency, openness; slide", "La transparencia en las cuentas genera confianza entre clientes e inversores.", "Transparency in the accounts builds trust among clients and investors.", "Feminine noun (la transparencia)."),
    "es-b1-1097": ("common-law partnership, domestic partnership", "En muchos países la unión libre reconoce derechos legales similares al matrimonio.", "In many countries a common-law partnership recognizes legal rights similar to marriage.", "Feminine legal/social phrase (la unión libre)."),
    "es-b1-1100": ("teacher-training college, normal school", "Mi abuela estudió magisterio en la escuela normal de su provincia.", "My grandmother studied teaching at her province's teacher-training college.", "Feminine educational phrase (la escuela normal)."),
    "es-b1-1104": ("bad deed, wrong act", "Reconocer una mala acción a tiempo permite reparar el daño causado.", "Acknowledging a bad deed in time makes it possible to repair the harm done.", "Feminine phrase (una mala acción; opposite: una buena acción)."),
    "es-b1-1107": ("framework agreement", "Ambas universidades firmaron un acuerdo marco para intercambiar estudiantes y profesores.", "Both universities signed a framework agreement to exchange students and professors.", "Masculine business/diplomatic phrase (un acuerdo marco)."),
    "es-b1-1108": ("middle ground, happy medium", "Entre el exceso de prisa y la duda eterna siempre conviene buscar un medio término.", "Between too much haste and endless doubt it is always wise to seek a middle ground.", "Masculine phrase (un medio término; synonym: 'término medio')."),
    "es-b1-1144": ("buzz cut, crew cut", "Con el calor del verano muchos jóvenes prefieren llevar un corte militar cómodo.", "In the summer heat many young men prefer wearing a comfortable buzz cut.", "Masculine everyday phrase (un corte militar)."),
    "es-b1-1146": ("low blow, dirty trick", "Criticar la vida privada de un rival durante un debate fue un golpe bajo.", "Criticizing a rival's private life during a debate was a low blow.", "Masculine idiom (un golpe bajo)."),
    "es-b1-1148": ("social science", "La sociología y la economía son ramas fundamentales de toda ciencia social.", "Sociology and economics are core branches of social science.", "Feminine academic phrase (la ciencia social / las ciencias sociales)."),
    "es-b1-1149": ("civil union", "La nueva ley amplió las garantías patrimoniales para parejas en unión civil.", "The new law expanded property protections for couples in a civil union.", "Feminine legal phrase (la unión civil)."),
    "es-b1-1155": ("inner struggle, internal conflict", "La protagonista atraviesa una profunda lucha interior antes de cambiar de profesión.", "The protagonist goes through a deep inner struggle before changing careers.", "Feminine psychological/literary phrase (una lucha interior)."),
    "es-b1-1577": ("property right, right in rem (law)", "La hipoteca y el usufructo son ejemplos clásicos de derecho real.", "A mortgage and usufruct are classic examples of property rights in law.", "Masculine legal phrase (el derecho real)."),
    "es-b1-1579": ("front line, forefront", "Los médicos y enfermeros estuvieron en primera línea durante toda la emergencia.", "Doctors and nurses were on the front line throughout the entire emergency.", "Feminine phrase ('en primera línea' = on the front line / at the forefront)."),
    "es-b1-1599": ("double fault (tennis)", "Una doble falta en el último juego le costó el punto decisivo del partido.", "A double fault in the final game cost him the decisive point of the match.", "Feminine tennis term (una doble falta)."),
    "es-b1-1600": ("recycling point, recycling center", "Llevamos las pilas usadas y el aceite de cocina al punto verde del barrio.", "We take used batteries and cooking oil to the neighborhood recycling center.", "Masculine municipal/eco phrase (el punto verde; also 'punto limpio' in Spain)."),
}

# ---------------------------------------------------------------------------
# 2. JUNK / VULGAR / LETTER-NAME B1 SLOTS TO REPLACE IN-PLACE (1 DE + 24 ES)
# ---------------------------------------------------------------------------
JUNK_IDS = {
    "de": ["de-b1-1038"],
    "es": [
        "es-b1-0078", "es-b1-0099", "es-b1-0134", "es-b1-0166", "es-b1-0220",
        "es-b1-0329", "es-b1-0356", "es-b1-0390", "es-b1-0409", "es-b1-0459",
        "es-b1-0474", "es-b1-0479", "es-b1-0521", "es-b1-0544", "es-b1-0563",
        "es-b1-0589", "es-b1-0605", "es-b1-0607", "es-b1-0650", "es-b1-0838",
        "es-b1-0863", "es-b1-0899", "es-b1-0950", "es-b1-1001",
    ],
}

REPLACEMENT_BANKS = {
    "de": [
        ("auf den ersten Blick", "adv", "adv", "", "/aʊ̯f deːn ˈeːɐ̯stn̩ blɪk/", "at first glance, at first sight", "Auf den ersten Blick wirkt der Vertrag kompliziert, aber er ist sehr fair.", "At first glance the contract looks complicated, but it is very fair.", "Idiomatic B1 phrase using Accusative masculine ('den ersten Blick')."),
        ("im Anschluss", "adv", "adv", "", "/ɪm ˈanʃlʊs/", "afterwards, following that", "Zuerst hören wir den Vortrag, und im Anschluss gibt es Zeit für Fragen.", "First we listen to the talk, and afterwards there is time for questions.", "Polished B1-B2 sequencing phrase ('im Anschluss an + Akk.')."),
        ("in diesem Sinne", "adv", "adv", "", "/ɪn ˈdiːzm̩ ˈzɪnə/", "in this spirit, with that in mind", "In diesem Sinne wünsche ich dem gesamten Team ein erfolgreiches Quartal.", "With that in mind, I wish the whole team a successful quarter.", "Common formal closing expression in German meetings and emails."),
    ],
    "es": [
        ("sin embargo", "adv", "adv", "", "/sin emˈbaɾɣo/", "however, nevertheless", "El proyecto era ambicioso; sin embargo, logramos terminarlo antes de la fecha.", "The project was ambitious; however, we managed to finish it ahead of deadline.", "Core B1-B2 contrast connector for essays and presentations."),
        ("por supuesto", "adv", "adv", "", "/poɾ suˈpwesto/", "of course, certainly", "¿Puedes enviarme el resumen antes del mediodía? — Sí, por supuesto.", "Can you send me the summary before noon? — Yes, of course.", "Essential polite confirmation phrase."),
        ("en absoluto", "adv", "adv", "", "/en aβsoˈluto/", "not at all, by no means", "¿Te molesta si abro un poco la ventana? — No, en absoluto.", "Do you mind if I open the window a bit? — No, not at all.", "Emphatic negation meaning 'not at all'."),
        ("de hecho", "adv", "adv", "", "/de ˈetʃo/", "in fact, actually", "Parece un barrio tranquilo; de hecho, está a solo diez minutos del centro.", "It looks like a quiet neighborhood; in fact, it is only ten minutes from downtown.", "High-frequency conversational and analytical connector."),
        ("o sea", "conj", "conj", "", "/o ˈsea/", "that is, in other words, I mean", "El tren sale a las siete, o sea que debemos salir de casa a las seis.", "The train leaves at seven, which means we need to leave home at six.", "Ubiquitous spoken Spanish clarifier."),
        ("es decir", "conj", "conj", "", "/es deˈθiɾ/", "that is to say, namely, i.e.", "La tarifa incluye alojamiento y media pensión, es decir, desayuno y cena.", "The rate includes lodging and half board, that is, breakfast and dinner.", "Standard written and spoken clarifying connector."),
        ("por suerte", "adv", "adv", "", "/poɾ ˈsweɾte/", "luckily, fortunately", "Empezó a llover fuerte, pero por suerte llevábamos paraguas en la mochila.", "It started raining heavily, but luckily we had umbrellas in our backpack.", "Everyday narrative adverbial phrase (synonym: 'afortunadamente')."),
        ("por desgracia", "adv", "adv", "", "/poɾ dezˈɣɾaθja/", "unfortunately, sadly", "Por desgracia, las entradas para el concierto del sábado ya están agotadas.", "Unfortunately, tickets for Saturday's concert are already sold out.", "High-frequency contrast to 'por suerte'."),
        ("a partir de", "prep", "prep", "", "/a paɾˈtiɾ de/", "starting from, from ... onward", "La biblioteca ampliará su horario a partir del próximo lunes.", "The library will extend its hours starting next Monday.", "Essential temporal and numerical threshold preposition."),
        ("en vez de", "prep", "prep", "", "/em ˈbeθ de/", "instead of", "Prefiero caminar veinte minutos en vez de esperar en el atasco.", "I prefer walking twenty minutes instead of waiting in traffic.", "Everyday synonym of 'en lugar de'; followed by a noun or infinitive."),
        ("a causa de", "prep", "prep", "", "/a ˈkawsa de/", "because of, due to", "Varios vuelos sufrieron retrasos a causa de la niebla en el aeropuerto.", "Several flights suffered delays because of fog at the airport.", "Standard causal preposition (synonym: 'debido a')."),
        ("debido a", "prep", "prep", "", "/deˈβiðo a/", "due to, owing to", "Debido a la alta demanda, abrieron una segunda fecha para el taller.", "Due to high demand, they opened a second date for the workshop.", "Formal B1-B2 causal connector."),
        ("gracias a", "prep", "prep", "", "/ˈɡɾaθjas a/", "thanks to", "Aprobó el examen con nota alta gracias a su constancia diaria.", "She passed the exam with a high mark thanks to her daily consistency.", "Positive causal preposition."),
        ("en torno a", "prep", "prep", "", "/en ˈtoɾno a/", "around, about, roughly", "La conferencia reunió en torno a trescientos profesionales del sector.", "The conference brought together around three hundred industry professionals.", "Formal way to express approximation or 'revolving around a topic'."),
        ("a través de", "prep", "prep", "", "/a tɾaˈβes de/", "through, via, by means of", "Puedes solicitar el certificado oficial a través de la sede electrónica.", "You can request the official certificate through the online portal.", "Versatile spatial and instrumental preposition."),
        ("a lo largo de", "prep", "prep", "", "/a lo ˈlaɾɣo de/", "throughout, along, over the course of", "A lo largo del año organizamos cuatro encuentros presenciales con alumnos.", "Throughout the year we organize four in-person meetups with students.", "Used for both physical length and spans of time."),
        ("en resumen", "adv", "adv", "", "/en reˈsumen/", "in summary, in short, to sum up", "En resumen, la propuesta reduce costes sin comprometer la calidad.", "In summary, the proposal cuts costs without compromising quality.", "Classic concluding discourse marker for DELE B1/B2."),
        ("sobre todo", "adv", "adv", "", "/ˈsoβɾe ˈtoðo/", "above all, especially", "Disfruté mucho el viaje, sobre todo la arquitectura y la gastronomía local.", "I really enjoyed the trip, especially the architecture and local food.", "One of the most frequent Spanish emphasis phrases (always two words)."),
        ("por completo", "adv", "adv", "", "/poɾ komˈpleto/", "completely, entirely", "Después de descansar dos días se recuperó por completo del cansancio.", "After resting two days he recovered completely from fatigue.", "Adverbial synonym of 'completamente'."),
        ("de repente", "adv", "adv", "", "/de reˈpente/", "suddenly, all of a sudden", "Íbamos caminando tranquilos y de repente empezó a granizar.", "We were walking calmly and suddenly it started to hail.", "Core narrative adverbial phrase."),
        ("al fin y al cabo", "adv", "adv", "", "/al ˈfin j al ˈkaβo/", "after all, when all is said and done", "Al fin y al cabo, cometer errores es parte inevitable de aprender.", "After all, making mistakes is an unavoidable part of learning.", "Idiomatic B1-B2 discourse marker."),
        ("poco a poco", "adv", "adv", "", "/ˈpoko a ˈpoko/", "little by little, gradually", "Poco a poco empezarás a entender conversaciones rápidas sin traducir.", "Little by little you will start understanding fast conversations without translating.", "High-frequency everyday adverbial idiom."),
        ("de memoria", "adv", "adv", "", "/de meˈmoɾja/", "by heart, from memory", "Se sabía de memoria todos los verbos irregulares antes del examen.", "She knew all the irregular verbs by heart before the exam.", "Standard study idiom ('aprender de memoria')."),
        ("a propósito", "adv", "adv", "", "/a pɾoˈposito/", "on purpose; by the way", "Perdona, te pisé sin querer; no lo hice a propósito.", "Sorry, I stepped on your foot by accident; I didn't do it on purpose.", "Means 'on purpose' at the end of a clause, or 'by the way' at the start."),
        ("sin querer", "adv", "adv", "", "/siŋ keˈɾeɾ/", "by accident, unintentionally", "Borré el borrador sin querer, pero pude recuperarlo en la papelera.", "I deleted the draft by accident, but I was able to recover it from the trash.", "Everyday opposite of 'a propósito'."),
        ("hacerse cargo", "verb", "verb", "", "/aˈθeɾse ˈkaɾɣo/", "to take charge of, to take responsibility for (de)", "Marta va a hacerse cargo de la coordinación logística durante mi ausencia.", "Marta is going to take charge of logistics coordination during my absence.", "Reflexive B1 workplace idiom followed by 'de'."),
        ("ponerse al día", "verb", "verb", "", "/poˈneɾse al ˈdia/", "to catch up, to get up to date", "Necesito una mañana tranquila para ponerme al día — o para ponerse al día con los correos.", "One needs a quiet morning to catch up on emails.", "Reflexive idiom ('ponerse al día con' = catch up on/with)."),
        ("sacar provecho", "verb", "verb", "", "/saˈkaɾ pɾoˈβetʃo/", "to make the most of, to benefit from (de)", "Queremos sacar provecho de cada sesión práctica antes de viajar.", "We want to make the most of each practice session before traveling.", "High-frequency B1-B2 verbal idiom taking 'de'."),
        ("llamar la atención", "verb", "verb", "", "/ʎaˈmaɾ la atenˈθjon/", "to attract attention, to stand out", "Este edificio moderno suele llamar la atención de todos los visitantes.", "This modern building usually attracts the attention of all visitors.", "Versatile idiom meaning 'to catch one's eye' (or 'to scold' with indirect object)."),
        ("tener lugar", "verb", "verb", "", "/teˈneɾ luˈɣaɾ/", "to take place, to be held", "La ceremonia de graduación va a tener lugar en el auditorio principal.", "The graduation ceremony is going to take place in the main auditorium.", "Formal equivalent of 'celebrarse' for scheduled events."),
        ("dar por hecho", "verb", "verb", "", "/daɾ poɾ ˈetʃo/", "to take for granted, to assume", "Nunca conviene dar por hecho que el cliente conoce todos los términos técnicos.", "It is never wise to take for granted that the client knows every technical term.", "Polished B1-B2 idiom ('dar por hecho que...')."),
        ("pasarlo bien", "verb", "verb", "", "/paˈsaɾlo ˈβjen/", "to have a good time, to enjoy oneself", "El objetivo del encuentro es practicar idiomas y pasarlo bien en grupo.", "The goal of the meetup is to practice languages and have a good time as a group.", "Everyday leisure idiom (in Latin America often 'pasarla bien')."),
        ("quedarse sin", "verb", "verb", "", "/keˈðaɾse sin/", "to run out of", "Carga el teléfono antes de salir para no quedarse sin batería en el tren.", "Charge your phone before leaving so as not to run out of battery on the train.", "Essential reflexive verb phrase ('me quedé sin tiempo' = I ran out of time)."),
        ("punto de vista", "noun", "m", "el", "/ˈpunto ðe ˈβista/", "point of view, perspective", "Desde mi punto de vista, esta estrategia equilibra bien riesgo y crecimiento.", "From my point of view, this strategy balances risk and growth well.", "Essential opinion-giving phrase ('desde mi punto de vista')."),
        ("sentido común", "noun", "m", "el", "/senˈtiðo koˈmun/", "common sense", "Ante una situación imprevista, el sentido común suele ser la mejor guía.", "Facing an unexpected situation, common sense is usually the best guide.", "Masculine everyday noun phrase (el sentido común)."),
        ("cambio climático", "noun", "m", "el", "/ˈkambjo kliˈmatiko/", "climate change", "El cambio climático obliga a repensar el consumo de agua y energía.", "Climate change forces us to rethink water and energy consumption.", "High-frequency B1-B2 DELE topic noun phrase (el cambio climático)."),
        ("medio ambiente", "noun", "m", "el", "/ˈmeðjo amˈbjente/", "environment, natural environment", "Reducir los envases de un solo uso protege el medio ambiente.", "Reducing single-use packaging protects the environment.", "Masculine core DELE B1/B2 noun phrase (el medio ambiente)."),
        ("redes sociales", "noun", "f", "las", "/ˈreðes soˈθjales/", "social networks, social media", "Conviene limitar el tiempo diario en las redes sociales para mantener el foco.", "It is wise to limit daily time on social media to stay focused.", "Feminine plural noun phrase (las redes sociales)."),
        ("correo electrónico", "noun", "m", "el", "/koˈreo elekˈtɾoniko/", "email", "Te enviaré el contrato firmado por correo electrónico esta misma tarde.", "I will send you the signed contract by email this very afternoon.", "Masculine workplace/everyday phrase (el correo electrónico)."),
        ("inteligencia artificial", "noun", "f", "la", "/inteliˈxenθja aɾtifiˈθjal/", "artificial intelligence (AI)", "La inteligencia artificial automatiza tareas repetitivas en muchos sectores.", "Artificial intelligence automates repetitive tasks across many industries.", "Feminine modern tech phrase (la inteligencia artificial)."),
    ],
}

# Polish the one Spanish reflexive sentence so it reads smoothly without em-dash aside
REPLACEMENT_BANKS["es"] = [
    (row[:6] + ("El lunes por la mañana es ideal para ponerse al día con los correos pendientes.", "Monday morning is ideal for catching up on pending emails.", row[8]))
    if row[0] == "ponerse al día" else row
    for row in REPLACEMENT_BANKS["es"]
]


# Extra unique CEFR B1 Spanish replacements (Batch 12C-1 pad)
REPLACEMENT_BANKS["es"].extend([
    ("dar un paso", "verb", "verb", "", "/daɾ um ˈpaso/", "to take a step", "Decidimos dar un paso adelante y lanzar el proyecto piloto en otoño.", "We decided to take a step forward and launch the pilot project in autumn.", "High-frequency verbal idiom ('dar un paso adelante / atrás')."),
    ("salir adelante", "verb", "verb", "", "/saˈliɾ aðeˈlante/", "to get by, to pull through, to succeed", "Con esfuerzo y el apoyo de su familia logró salir adelante en la nueva ciudad.", "With effort and her family's support she managed to pull through in the new city.", "Everyday B1 verbal idiom for overcoming hardship."),
    ("dejar de lado", "verb", "verb", "", "/deˈxaɾ de ˈlaðo/", "to set aside, to put aside", "Conviene dejar de lado las distracciones durante la hora de estudio.", "It is wise to set aside distractions during study hour.", "Common B1 idiom meaning to leave something aside or postpone it."),
    ("poner en práctica", "verb", "verb", "", "/poˈneɾ em ˈpɾaktika/", "to put into practice, to apply", "Este taller permite poner en práctica la teoría aprendida durante el semestre.", "This workshop lets you put into practice the theory learned during the semester.", "Essential academic and workplace collocation."),
    ("estar al tanto", "verb", "verb", "", "/esˈtaɾ al ˈtanto/", "to be up to date, to be aware (de)", "Me gusta leer el boletín semanal para estar al tanto de las novedades.", "I like reading the weekly newsletter to stay up to date on the news.", "Paired with 'de' ('mantener al tanto' = to keep someone informed)."),
    ("estar de acuerdo", "verb", "verb", "", "/esˈtaɾ de aˈkweɾðo/", "to agree, to be in agreement", "No siempre hace falta estar de acuerdo en todo para trabajar bien en equipo.", "You don't always need to agree on everything to work well as a team.", "Core discussion phrase ('estar de acuerdo con alguien / en algo')."),
    ("tener sentido", "verb", "verb", "", "/teˈneɾ senˈtiðo/", "to make sense", "Tu explicación va a tener sentido en cuanto veamos los gráficos completos.", "Your explanation will make sense as soon as we see the full charts.", "Spanish uses 'tener' (not 'hacer') for 'to make sense'."),
    ("tener éxito", "verb", "verb", "", "/teˈneɾ ˈeksito/", "to succeed, to be successful", "Para tener éxito en una entrevista conviene investigar bien a la empresa.", "To succeed in an interview it is wise to research the company thoroughly.", "Uses 'tener' + 'éxito' (false friend: 'éxito' = success, not exit)."),
    ("hacer caso", "verb", "verb", "", "/aˈθeɾ ˈkaso/", "to pay attention to, to heed (a)", "Es recomendable hacer caso a las indicaciones del guía durante la ruta.", "It is advisable to heed the guide's instructions along the route.", "Takes indirect object ('no me hizo caso' = he ignored me)."),
    ("hacer hincapié", "verb", "verb", "", "/aˈθeɾ iŋkaˈpje/", "to emphasize, to stress (en)", "La ponente quiso hacer hincapié en la importancia de verificar cada fuente.", "The speaker wanted to stress the importance of verifying every source.", "Polished B1-B2 verbal idiom always followed by 'en'."),
    ("tomar el pelo", "verb", "verb", "", "/toˈmaɾ el ˈpelo/", "to pull someone's leg, to tease", "Pensé que me quería tomar el pelo cuando dijo que nevaba en agosto.", "I thought he was trying to pull my leg when he said it was snowing in August.", "Classic everyday idiom taking an indirect object ('me estás tomando el pelo')."),
    ("perder el tiempo", "verb", "verb", "", "/peɾˈðeɾ el ˈtjempo/", "to waste time", "Planificar la semana el domingo evita perder el tiempo buscando prioridades.", "Planning the week on Sunday avoids wasting time searching for priorities.", "Everyday collocation (opposite: 'aprovechar el tiempo')."),
    ("ganar tiempo", "verb", "verb", "", "/ɡaˈnaɾ ˈtjempo/", "to save time, to buy time", "Enviamos los documentos por adelantado para ganar tiempo antes de la reunión.", "We sent the documents in advance to save time before the meeting.", "Standard workplace and everyday collocation."),
    ("llegar a un acuerdo", "verb", "verb", "", "/ʎeˈɣaɾ a un aˈkweɾðo/", "to reach an agreement", "Tras tres horas de negociación consiguieron llegar a un acuerdo justo.", "After three hours of negotiation they managed to reach a fair agreement.", "Essential business and diplomacy collocation."),
    ("echar una mano", "verb", "verb", "", "/eˈtʃaɾ ˈuna ˈmano/", "to lend a hand, to help out", "¿Puedes echar una mano con las maletas mientras abro la puerta?", "Can you lend a hand with the suitcases while I open the door?", "Warm everyday idiom for helping someone."),
    ("dar la bienvenida", "verb", "verb", "", "/daɾ la βjembeˈniða/", "to welcome", "El decano subió al escenario para dar la bienvenida a los estudiantes internacionales.", "The dean stepped onstage to welcome the international students.", "Standard formal and friendly greeting collocation ('a' + person)."),
    ("pedir disculpas", "verb", "verb", "", "/peˈðiɾ ðisˈkulpas/", "to apologize", "La aerolínea envió un mensaje para pedir disculpas por el retraso del vuelo.", "The airline sent a message to apologize for the flight delay.", "Polite collocation paired with 'por' (also 'pedir perdón')."),
    ("correr el riesgo", "verb", "verb", "", "/koˈreɾ el ˈrjezɣo/", "to run the risk (de)", "Sin copia de seguridad podemos correr el riesgo de perder meses de trabajo.", "Without a backup we can run the risk of losing months of work.", "Followed by 'de' + infinitive or noun."),
    ("marcar la diferencia", "verb", "verb", "", "/maɾˈkaɾ la ðifeˈɾenθja/", "to make the difference, to stand out", "Los pequeños hábitos diarios suelen marcar la diferencia al cabo de un año.", "Small daily habits usually make the difference after a year.", "High-frequency B1-B2 workplace and essay idiom."),
    ("a fin de cuentas", "adv", "adv", "", "/a ˈfin de ˈkwentas/", "after all, in the end, ultimately", "A fin de cuentas, lo más importante es que el servicio funcione bien.", "After all, the most important thing is that the service works well.", "Natural concluding discourse marker (synonym: 'al fin y al cabo')."),
    ("en todo caso", "adv", "adv", "", "/en ˈtoðo ˈkaso/", "in any case, at any rate", "Puede que llueva; en todo caso, llevaremos chubasquero en la mochila.", "It might rain; in any case, we'll carry a raincoat in the backpack.", "Useful B1-B2 connector for fallback plans or clarifications."),
    ("por si acaso", "adv", "adv", "", "/poɾ si aˈkaso/", "just in case", "Guarda el número de emergencia en tu libreta por si acaso te quedas sin batería.", "Write the emergency number in your notebook just in case your battery dies.", "Ubiquitous spoken Spanish phrase."),
    ("ni siquiera", "adv", "adv", "", "/ni siˈkjeɾa/", "not even", "Estaba tan concentrado leyendo que ni siquiera escuchó sonar el timbre.", "He was so focused reading that he didn't even hear the doorbell ring.", "Emphatic negative adverb ('no ... ni siquiera' when after the verb)."),
    ("por lo general", "adv", "adv", "", "/poɾ lo xeneˈɾal/", "generally, usually, as a rule", "Por lo general, las tiendas pequeñas cierran al mediodía en esa comarca.", "Generally, small shops close at midday in that region.", "Polished B1 alternative to 'normalmente'."),
    ("de ahora en adelante", "adv", "adv", "", "/de aˈoɾa en aðeˈlante/", "from now on", "De ahora en adelante revisaremos los gastos el último viernes de cada mes.", "From now on we will review expenses on the last Friday of every month.", "Core temporal phrase for new habits or policies."),
    ("de todas formas", "adv", "adv", "", "/de ˈtoðas ˈfoɾmas/", "anyway, in any case, nonetheless", "El museo cierra pronto, pero de todas formas podemos pasear por el jardín.", "The museum closes soon, but anyway we can stroll through the garden.", "Everyday spoken and written concessive connector."),
    ("de todos modos", "adv", "adv", "", "/de ˈtoðoz ˈmoðos/", "anyway, anyhow, either way", "Aunque el tren salga tarde, de todos modos llegaremos antes de la cena.", "Even if the train leaves late, either way we will arrive before dinner.", "Interchangeable synonym of 'de todas formas'."),
    ("a duras penas", "adv", "adv", "", "/a ˈðuɾas ˈpenas/", "barely, with great difficulty", "Con tanto viento pudimos abrir el paraguas a duras penas al salir del metro.", "With so much wind we barely managed to open the umbrella leaving the metro.", "Expressive B1-B2 adverbial idiom."),
    ("al pie de la letra", "adv", "adv", "", "/al ˈpje ðe la ˈletɾa/", "literally, to the letter", "No hace falta traducir cada frase al pie de la letra; busca el sentido natural.", "There is no need to translate every sentence literally; look for the natural meaning.", "Classic Spanish idiom ('seguir instrucciones al pie de la letra')."),
    ("sin previo aviso", "adv", "adv", "", "/sim ˈpɾeβjo aˈβiso/", "without prior notice, without warning", "La plataforma realizó tareas de mantenimiento sin previo aviso durante la madrugada.", "The platform ran maintenance without prior notice in the early morning.", "Formal administrative and news phrase."),
    ("a simple vista", "adv", "adv", "", "/a ˈsimple ˈβista/", "at a glance, with the naked eye", "A simple vista ambos informes parecen idénticos, pero los totales difieren.", "At a glance both reports look identical, yet the totals differ.", "Versatile everyday and analytical phrase."),
    ("en voz alta", "adv", "adv", "", "/em ˈboθ ˈalta/", "out loud, aloud", "Leer un párrafo en voz alta cada día mejora mucho la fluidez y el ritmo.", "Reading a paragraph out loud every day greatly improves fluency and rhythm.", "Opposite of 'en voz baja'."),
    ("en voz baja", "adv", "adv", "", "/em ˈboθ ˈbaxa/", "in a low voice, quietly", "Hablaban en voz baja en la sala de lectura para no molestar a nadie.", "They spoke in a low voice in the reading room so as not to disturb anyone.", "Opposite of 'en voz alta'."),
    ("frente a frente", "adv", "adv", "", "/ˈfɾente a ˈfɾente/", "face to face", "Prefiero resolver los malentendidos frente a frente en lugar de por mensajes.", "I prefer resolving misunderstandings face to face instead of over messages.", "Idiomatic adverbial phrase (also 'cara a cara')."),
    ("fuera de lugar", "adj", "adj", "", "/ˈfweɾa ðe luˈɣaɾ/", "out of place, inappropriate", "Su comentario irónico resultó completamente fuera de lugar en una reunión formal.", "His ironic remark was completely out of place in a formal meeting.", "Invariable adjectival phrase used with 'estar' or 'resultar'."),
    ("fuera de servicio", "adj", "adj", "", "/ˈfweɾa ðe seɾˈβiθjo/", "out of order, out of service", "El ascensor del andén norte está fuera de servicio por obras hasta el martes.", "The north-platform elevator is out of service for repairs until Tuesday.", "Essential everyday signage and transit phrase."),
    ("coste de vida", "noun", "m", "el", "/ˈkoste ðe ˈβiða/", "cost of living", "Antes de mudarse comparó los salarios y el coste de vida en ambas capitales.", "Before moving she compared salaries and the cost of living in both capitals.", "Masculine economics/relocation phrase (in Latin America: 'costo de vida')."),
    ("estilo de vida", "noun", "m", "el", "/esˈtilo ðe ˈβiða/", "lifestyle", "Caminar al trabajo y cocinar en casa transformaron su estilo de vida.", "Walking to work and cooking at home transformed his lifestyle.", "Masculine everyday and DELE B1/B2 topic phrase."),
    ("zona horaria", "noun", "f", "la", "/ˈθona oˈɾaɾja/", "time zone", "Confirma siempre la zona horaria antes de agendar una videollamada internacional.", "Always confirm the time zone before scheduling an international video call.", "Feminine global-work and travel phrase (also 'huso horario')."),
    ("carta de presentación", "noun", "f", "la", "/ˈkaɾta ðe pɾesentaˈθjon/", "cover letter", "Adjunta una carta de presentación breve explicando por qué te interesa el puesto.", "Attach a brief cover letter explaining why the role interests you.", "Feminine career/application phrase (la carta de presentación)."),
])


def clean_de_es_b1():
    for lang, fixes in (("de", DE_FIXES), ("es", ES_FIXES)):
        other_words = set()
        for lv in ("a1", "a2", "b2", "c1", "c2"):
            for c in json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8")):
                other_words.add(norm_w(c.get("word")))

        fp = DECKS / lang / "b1.json"
        cards = json.loads(fp.read_text(encoding="utf-8"))
        assert len(cards) == 1600, f"{lang}/b1 length != 1600"

        junk_set = set(JUNK_IDS[lang])
        assert not (junk_set & set(fixes.keys())), f"Overlap between JUNK_IDS and fixes in {lang}"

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

        fixed_cnt = 0
        replaced_cnt = 0
        r_idx = 0

        for idx, c in enumerate(cards):
            cid = c["id"]
            if cid in fixes:
                entry = fixes[cid]
                meaning, ex, ex_en, expl = entry[0], entry[1], entry[2], entry[3]
                extra = entry[4] if len(entry) > 4 else {}
                assert c["word"].lower() in ex.lower(), f"Target {c['word']!r} missing verbatim from {ex!r} ({cid})"
                assert not is_boiler(ex), f"Fix example still matches boilerplate for {cid}"
                if meaning:
                    c["meaning"] = meaning
                c["example"] = ex
                c["exampleEn"] = ex_en
                if expl:
                    c["explanation"] = expl
                    if "note" in c:
                        c["note"] = expl
                for k, v in extra.items():
                    c[k] = v
                fixed_cnt += 1
            elif cid in junk_set:
                word, pos, gender, article, ipa, meaning, ex, ex_en, expl = repl_queue[r_idx]
                r_idx += 1
                assert word.lower() in ex.lower(), f"Replacement {word!r} missing verbatim from {ex!r}"
                cards[idx] = {
                    "id": cid, "lang": lang, "level": "B1",
                    "word": word, "pos": pos, "gender": gender, "article": article,
                    "ipa": ipa, "meaning": meaning, "example": ex, "exampleEn": ex_en, "explanation": expl,
                }
                replaced_cnt += 1

        fp.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"[OK] Cleaned decks/{lang}/b1.json: fixed_in_place={fixed_cnt}, replaced_junk={replaced_cnt}")


def bump_caches():
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", INDEX_HTML.read_text(encoding="utf-8"))
    INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")
    sw = SW_JS.read_text(encoding="utf-8")
    sw = re.sub(r"const\s+CACHE_VERSION\s*=\s*'[^']+';", lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';", sw)
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_JS.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Bumped cache version to verbavia-{CACHE_TAG}")


def audit_all():
    for lang in ("de", "es", "fr"):
        seen = set()
        b1_boiler = 0
        for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
            cards = json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8"))
            if lv == "b1":
                assert len(cards) == 1600, f"{lang}/b1 length != 1600"
                assert [c["id"] for c in cards] == [f"{lang}-b1-{i:04d}" for i in range(1, 1601)], f"ID SHIFT in {lang}/b1!"
                for c in cards:
                    if is_boiler(c.get("example", "")):
                        b1_boiler += 1
            for c in cards:
                nw = norm_w(c.get("word"))
                assert nw not in seen, f"CROSS-LEVEL DUPLICATE in {lang}/{lv}: {c['word']} ({c['id']})"
                seen.add(nw)
        if lang in ("de", "es"):
            assert b1_boiler == 0, f"{lang.upper()} B1 still has {b1_boiler} boilerplate cards!"
        print(f"[PASS] {lang.upper()} A1-C2: 0 duplicates across {len(seen):,} cards, 0 B1 ID shifts | B1 boilerplate left={b1_boiler}")

    # Spot-check critical fixes
    de_b1 = json.loads((DECKS / "de" / "b1.json").read_text(encoding="utf-8"))
    es_b1 = json.loads((DECKS / "es" / "b1.json").read_text(encoding="utf-8"))
    assert "body" in next(c for c in de_b1 if c["id"] == "de-b1-1383")["meaning"], "de Leib fix failed"
    assert next(c for c in de_b1 if c["id"] == "de-b1-1038")["word"] != "Boy", "de Boy not replaced"
    assert "Russian" in next(c for c in es_b1 if c["id"] == "es-b1-0976")["meaning"], "es rusa fix failed"
    assert next(c for c in es_b1 if c["id"] == "es-b1-0356")["word"] != "puto", "es puto not replaced"
    assert next(c for c in es_b1 if c["id"] == "es-b1-0134")["word"] != "mujer pública", "es mujer pública not replaced"

    res = subprocess.run(["node", "--check", str(SW_JS)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(res.stderr)
    print(f"[PASS] node --check sw.js ({CACHE_TAG})")


def main():
    clean_de_es_b1()
    bump_caches()
    audit_all()
    print(f"\n=== BATCH 12C-1 COMPLETE — DE & ES B1 NOW AT 0 BOILERPLATE ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()