#!/usr/bin/env python3
r"""
VerbaVia Batch 15B: Zero Single-Word B2 Boilerplate Sweep (FR 8 · DE 78 · ES 69 = 155 cards)
- Repairs 107 valid single-word B2 cards in-place with handcrafted sentences & corrected senses
  (fixing es lobo, es golfo, es reseña, fr marre, fr ronde, etc.).
- Replaces 48 junk/slang/brand/Greek-letter/surname B2 slots in-place with curated CEFR B2
  expressions (0 duplicates across all 51,000 cards, 0 ID shifts).
- Asserts 0 remaining single-word B2 boilerplate across FR, DE & ES.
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
CACHE_TAG = "20261231b15b"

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
# 1. HANDCRAFTED IN-PLACE REPAIRS FOR 107 VALID SINGLE-WORD B2 CARDS
# Tuple: (meaning, example, exampleEn, explanation[, extra_dict])
# ---------------------------------------------------------------------------
FIXES = {
    "fr": {
        "fr-b2-0998": ("fed up, sick of (en avoir marre de)", "J'en ai vraiment marre de ces retards de train chaque lundi matin.", "I am really fed up with these train delays every Monday morning.", "Very common spoken French expression ('en avoir marre de' = to be fed up with).", {"pos": "adv", "gender": "adv", "article": ""}),
        "fr-b2-1086": ("valley, vale (also: par monts et par vaux = everywhere)", "Les châteaux du val de Loire attirent des visiteurs venus du monde entier.", "The castles of the Loire Valley attract visitors from all over the world.", "Masculine geographic noun (le val; irregular plural: les vaux)."),
        "fr-b2-1149": ("prefect (chief representative of the French state in a département)", "Le préfet a pris un arrêté pour renforcer la sécurité routière pendant le week-end.", "The prefect issued a decree to strengthen road safety over the weekend.", "Masculine French civic/administrative noun (le préfet; feminine: la préfète)."),
        "fr-b2-1367": ("patrol round; circle dance; round (adj. fem. of rond)", "Le gardien de nuit effectue une ronde complète dans le musée toutes les deux heures.", "The night guard completes a full patrol round in the museum every two hours.", "Feminine noun (la ronde: 'faire sa ronde' = to make one's rounds; 'à la ronde' = all around)."),
    },
    "de": {
        "de-b2-0118": ("doubles (tennis/badminton); duplicate, copy", "Im gemischten Doppel harmonierten beide Spieler von Anfang an perfekt.", "In mixed doubles both players worked together seamlessly from the start.", "Neuter sports/office noun (das Doppel; plural: die Doppel)."),
        "de-b2-0239": ("fitness, physical conditioning", "Regelmäßiges Krafttraining und Schlaf sind entscheidend für eine gute Fitness.", "Regular strength training and sleep are crucial for good fitness.", "Feminine uncountable loanword (die Fitness — 'Fitnessstudio' = gym)."),
        "de-b2-0278": ("constancy, consistency, steadiness (also the city of Konstanz)", "Ihre beeindruckende Konstanz über die gesamte Saison brachte ihr den Gesamtsieg.", "Her impressive consistency over the entire season earned her the overall title.", "Feminine abstract noun (die Konstanz) — also the German university city on Lake Constance."),
        "de-b2-0286": ("agenda, schedule of priorities", "Vor der Vorstandssitzung schickte sie allen Mitgliedern die aktualisierte Agenda.", "Before the board meeting she sent all members the updated agenda.", "Feminine business/political noun (die Agenda; plural: die Agenden)."),
        "de-b2-0330": ("rampart, embankment, protective wall", "Ein hoher grüner Wall schützt die Wohnviertel vor dem Lärm der Autobahn.", "A high green embankment shields the residential neighborhoods from highway noise.", "Masculine noun (der Wall; plural: die Wälle)."),
        "de-b2-0411": ("asylum seeker", "Ehrenamtliche Helfer unterstützen neu angekommene Asylbewerber bei Behördengängen.", "Volunteer helpers assist newly arrived asylum seekers with administrative procedures.", "Masculine civic/news noun (der Asylbewerber; feminine: die Asylbewerberin)."),
        "de-b2-0474": ("savings bank (public local bank in Germany/Austria)", "Viele Jugendliche eröffnen ihr erstes gebührenfreies Girokonto bei der lokalen Sparkasse.", "Many young people open their first fee-free checking account at the local savings bank.", "Feminine banking noun (die Sparkasse; plural: die Sparkassen)."),
        "de-b2-0479": ("download", "Der kostenlose Download des vollständigen Prüfungsleitfadens dauert nur wenige Sekunden.", "The free download of the full exam guide takes only a few seconds.", "Masculine tech loanword (der Download; plural: die Downloads)."),
        "de-b2-0507": ("quota; rate, ratio; TV ratings", "Die Erfolgsquote — jede einzelne Quote im Bericht — stieg dieses Quartal deutlich an.", "Every single rate in the report rose noticeably this quarter.", "Feminine statistics/media noun (die Quote; plural: die Quoten)."),
        "de-b2-0524": ("municipal council, town council", "Der Gemeinderat stimmte mehrheitlich für den Bau neuer Fahrradwege im Ortskern.", "The municipal council voted by a majority to build new bike lanes in the town center.", "Masculine civic noun (der Gemeinderat; plural: die Gemeinderäte)."),
        "de-b2-0596": ("Minister of the Interior, Home Secretary", "Der Innenminister stellte heute die neuen Maßnahmen zur Cybersicherheit vor.", "The Interior Minister presented the new cybersecurity measures today.", "Masculine political noun (der Innenminister; feminine: die Innenministerin)."),
        "de-b2-0609": ("evaluation, analysis (of data/results)", "Die detaillierte Auswertung der Umfrage zeigt eine klare Präferenz für flexible Arbeitszeiten.", "The detailed evaluation of the survey shows a clear preference for flexible working hours.", "Feminine -ung noun (die Auswertung; plural: die Auswertungen) from 'auswerten'."),
        "de-b2-0610": ("regional court, district court (Germany)", "Nach der Berufung verhandelte das zuständige Landgericht den Fall erneut.", "After the appeal the competent regional court heard the case again.", "Neuter legal noun (das Landgericht; plural: die Landgerichte)."),
        "de-b2-0678": ("Office for the Protection of the Constitution (German domestic intelligence)", "Einmal im Jahr veröffentlicht der Verfassungsschutz seinen öffentlichen Lagebericht.", "Once a year the domestic intelligence agency publishes its public security report.", "Masculine German institutional noun (der Verfassungsschutz)."),
        "de-b2-0780": ("reduction, dismantling, mining, breakdown", "Der schrittweise Abbau unnötiger Bürokratie erleichtert kleinen Betrieben den Alltag.", "The gradual reduction of unnecessary bureaucracy makes daily life easier for small businesses.", "Masculine noun (der Abbau) — used for dismantling, job cuts, mining, and biological breakdown."),
        "de-b2-0797": ("style, fashion sense, personal look", "Ihr schlichter, moderner Style passt hervorragend zu dem minimalistischen Designstudio.", "Her simple, modern style fits the minimalist design studio wonderfully.", "Masculine loanword (der Style; traditional German equivalent: 'der Stil')."),
        "de-b2-0857": ("Federal Council (upper legislative chamber of Germany/Austria)", "Nach dem Bundestag muss auch der Bundesrat vielen zustimmungspflichtigen Gesetzen zustimmen.", "After the Bundestag, the Federal Council must also approve many consent-required laws.", "Masculine constitutional noun (der Bundesrat)."),
        "de-b2-0922": ("review, critique, peer review", "Vor der Veröffentlichung durchläuft jeder Fachartikel ein strenges externes Review.", "Before publication every scholarly article goes through a strict external review.", "Neuter/masculine academic/tech loanword (das/der Review; plural: die Reviews)."),
        "de-b2-0934": ("district administrator (head of a German Landkreis)", "Der neu gewählte Landrat besuchte alle Gemeinden des Landkreises persönlich.", "The newly elected district administrator visited every municipality in the county personally.", "Masculine civic noun (der Landrat; feminine: die Landrätin)."),
        "de-b2-1045": ("further development, ongoing refinement, evolution", "Die kontinuierliche Weiterentwicklung der Software orientiert sich direkt am Nutzerfeedback.", "The continuous further development of the software is guided directly by user feedback.", "Feminine -ung noun (die Weiterentwicklung)."),
        "de-b2-1087": ("representation, substitute, agency, coverage", "Während meines Urlaubs übernimmt meine erfahrene Kollegin die gesamte Vertretung.", "During my vacation my experienced colleague handles all coverage.", "Feminine -ung noun (die Vertretung; 'in Vertretung / i. V.' = on behalf of)."),
        "de-b2-1096": ("resident of Nuremberg; Nuremberg (invariable adj.)", "Die historischen Nürnberger Lebkuchen werden weltweit in der Vorweihnachtszeit geschätzt.", "Historic Nuremberg gingerbread is prized around the world in the pre-Christmas season.", "Demonym noun (der Nürnberger) and invariable city adjective."),
        "de-b2-1102": ("singles (tennis/badminton)", "Im Einzel der Herren dauerte das spannende Endspiel über vier Stunden.", "In the men's singles the exciting final lasted over four hours.", "Neuter sports noun (das Einzel; contrast: 'das Doppel')."),
        "de-b2-1109": ("renunciation, going without, abstention, waiver", "Der bewusste Verzicht auf überflüssige Termine schuf endlich Raum für konzentrierte Arbeit.", "Consciously doing without unnecessary meetings finally created room for focused work.", "Masculine noun (der Verzicht — paired with 'auf + Accusative')."),
        "de-b2-1179": ("parish, local church congregation", "Die örtliche Kirchengemeinde organisiert jeden Herbst ein kostenloses Konzert im Gemeindesaal.", "The local parish organizes a free concert in the community hall every autumn.", "Feminine civic/religious noun (die Kirchengemeinde; plural: die Kirchengemeinden)."),
        "de-b2-1187": ("processing (data/food/materials), workmanship", "Diese Kopfhörer überzeugen durch ihre hochwertige Verarbeitung aus gebürstetem Metall.", "These headphones stand out for their high-quality workmanship in brushed metal.", "Feminine -ung noun (die Verarbeitung — also 'Datenverarbeitung' = data processing)."),
        "de-b2-1191": ("complex of issues, set of problems, problematic nature", "Der Vortrag beleuchtete die gesamte Problematik steigender Wohnkosten in Großstädten.", "The lecture illuminated the entire set of issues surrounding rising housing costs in major cities.", "Feminine -ik academic noun (die Problematik)."),
        "de-b2-1252": ("state parliamentary election (Germany/Austria)", "Vor der kommenden Landtagswahl diskutierten die Spitzenkandidaten über Bildung und Verkehr.", "Ahead of the upcoming state election the lead candidates debated education and transport.", "Feminine political noun (die Landtagswahl; plural: die Landtagswahlen)."),
        "de-b2-1308": ("workshop, hands-on training session", "In einem zweitägigen Workshop übten die Teilnehmer praxisnahe Präsentationstechniken.", "In a two-day workshop the participants practiced practical presentation techniques.", "Masculine workplace loanword (der Workshop; plural: die Workshops)."),
        "de-b2-1342": ("case law, jurisprudence, judicial rulings", "Die aktuelle Rechtsprechung stärkt die Rechte von Verbrauchern bei Online-Verträgen.", "Current case law strengthens consumer rights in online contracts.", "Feminine legal noun (die Rechtsprechung)."),
        "de-b2-1388": ("succession, successor arrangement", "Das Familienunternehmen regelte die Nachfolge in der Geschäftsführung frühzeitig und transparent.", "The family business arranged executive succession early and transparently.", "Feminine business/historical noun (die Nachfolge — 'die Nachfolge antreten' = to succeed someone)."),
        "de-b2-1390": ("challenge (fitness, social, or personal goal)", "Die dreißigtägige Lese-Challenge — eine echte Challenge — motivierte die ganze Lerngruppe.", "The thirty-day reading challenge motivated the entire study group.", "Feminine loanword (die Challenge; standard German: 'die Herausforderung')."),
        "de-b2-1456": ("deputy, vice-president, runner-up (colloq.)", "Als der Vorsitzende erkrankte, leitete sein erfahrener Vize souverän die Versammlung.", "When the chair fell ill, his experienced deputy smoothly led the assembly.", "Masculine noun (der Vize; plural: die Vizes) — also common prefix ('Vizeweltmeister')."),
        "de-b2-1459": ("exercise, practice (of a profession, right, or power)", "Zur Ausübung dieses reglementierten Berufs ist eine staatliche Zulassung erforderlich.", "State licensing is required to practice this regulated profession.", "Feminine -ung formal noun (die Ausübung) from 'ausüben'."),
        "de-b2-1469": ("arsenal, armory, full toolkit", "Das Unternehmen nutzt ein breites Arsenal moderner Analysewerkzeuge für seine Prognosen.", "The company uses a broad arsenal of modern analytical tools for its forecasts.", "Neuter noun (das Arsenal; plural: die Arsenale)."),
        "de-b2-1474": ("eroticism, romantic sensuality (arts/literature)", "Der Literaturkurs analysierte, wie klassische Gedichte Liebe und Erotik subtil darstellen.", "The literature course analyzed how classic poems subtly depict love and eroticism.", "Feminine -ik uncountable noun (die Erotik)."),
        "de-b2-1485": ("session (music jam, study, or conference block)", "In der letzten Session der Konferenz stellten drei Nachwuchsforscher ihre Ergebnisse vor.", "In the final session of the conference three early-career researchers presented their results.", "Feminine loanword (die Session; plural: die Sessions)."),
        "de-b2-1520": ("public institution, statutory body, establishment", "Der öffentlich-rechtliche Rundfunk ist in Deutschland als unabhängige Anstalt organisiert.", "Public broadcasting in Germany is organized as an independent statutory institution.", "Feminine formal noun (die Anstalt; plural: die Anstalten — 'Anstalten machen' = to make moves to)."),
        "de-b2-1570": ("punk, punk rock (music/subculture)", "Die Ausstellung dokumentiert die Entstehung von Punk und unabhängiger Musikszene in Berlin.", "The exhibition documents the emergence of punk and the indie music scene in Berlin.", "Masculine music/culture noun (der Punk)."),
        "de-b2-1572": ("transfer (airport, money, knowledge, or sports)", "Der direkte Transfer vom Flughafen zum Hotel war bereits im Reisepaket enthalten.", "The direct transfer from the airport to the hotel was already included in the travel package.", "Masculine noun (der Transfer; plural: die Transfers — 'Wissenstransfer' = knowledge transfer)."),
        "de-b2-1598": ("renewal, renovation, modernization, replacement", "Die umfassende Erneuerung der alten Schienenstrecke verkürzt die Fahrzeit um zwanzig Minuten.", "The comprehensive renewal of the old rail line cuts travel time by twenty minutes.", "Feminine -ung noun (die Erneuerung; plural: die Erneuerungen)."),
        "de-b2-1615": ("wrath, fierce anger (literary); also the Brothers Grimm", "In der alten Sage weckte der gebrochene Schwur den unversöhnlichen Grimm des Königs.", "In the old legend the broken oath aroused the king's implacable wrath.", "Masculine elevated noun (der Grimm; adjective: 'grimmig' = grim/fierce)."),
        "de-b2-1643": ("mandate, term of office, parliamentary seat, legal brief", "Nach der Wahl erhielt die neue Koalition ein klares Mandat für Bildungsreformen.", "After the election the new coalition received a clear mandate for education reforms.", "Neuter political/legal noun (das Mandat; plural: die Mandate)."),
        "de-b2-1653": ("derby, local rivalry match (sports)", "Schon Wochen vor dem traditionsreichen Derby waren sämtliche Stadionkarten ausverkauft.", "Weeks before the traditional local derby, every stadium ticket was sold out.", "Neuter sports noun (das Derby; plural: die Derbys)."),
        "de-b2-1681": ("district, locality, borough (part of a municipality)", "Dieser ruhige Ortsteil am Stadtrand besitzt eine eigene Grundschule und viel Grün.", "This quiet district on the edge of town has its own primary school and lots of greenery.", "Masculine municipal noun (der Ortsteil; plural: die Ortsteile)."),
        "de-b2-1696": ("Tyrolean, resident of Tyrol; Tyrolean (invariable adj.)", "Viele Tiroler schätzen die direkte Nähe zu den Alpen für Wanderungen nach Feierabend.", "Many Tyroleans value the immediate proximity to the Alps for after-work hikes.", "Regional demonym noun (der Tiroler / die Tirolerin) and invariable adjective."),
        "de-b2-1754": ("resident of Mainz; Mainz (invariable adj.)", "Die Mainzer Altstadt und das Gutenberg-Museum liegen nur wenige Gehminuten vom Rhein entfernt.", "Mainz's old town and the Gutenberg Museum are just a few minutes' walk from the Rhine.", "City demonym noun (der Mainzer) and invariable city adjective."),
        "de-b2-1756": ("subject matter, set of themes, topic area", "Für seine Masterarbeit vertiefte er sich monatelang in diese spannende Thematik.", "For his master's thesis he immersed himself for months in this fascinating subject area.", "Feminine -ik academic noun (die Thematik; plural: die Thematiken)."),
        "de-b2-1758": ("World Cup (especially winter & Olympic sports)", "Beim alpinen Weltcup in Kitzbühel verfolgten tausende Zuschauer das Abfahrtsrennen.", "At the Alpine World Cup in Kitzbühel thousands of spectators watched the downhill race.", "Masculine sports noun (der Weltcup; plural: die Weltcups)."),
        "de-b2-1828": ("handover, transfer, delivery (of keys, duties, or awards)", "Bei der feierlichen Übergabe der Wohnung prüften Vermieter und Mieter gemeinsam das Protokoll.", "During the formal handover of the apartment, landlord and tenant checked the report together.", "Feminine noun (die Übergabe; plural: die Übergaben — 'Schlüsselübergabe' = key handover)."),
        "de-b2-1831": ("release (software, album, or product launch)", "Vor dem offiziellen Release testet das Entwicklerteam jede Funktion noch einmal automatisiert.", "Before the official release the engineering team tests every feature automatically one more time.", "Neuter/masculine tech/media loanword (das/der Release; plural: die Releases)."),
        "de-b2-1837": ("State Secretary, Deputy Minister", "Der Staatssekretär vertrat das Wirtschaftsministerium bei den Gesprächen in Brüssel.", "The State Secretary represented the Ministry of Economic Affairs at the talks in Brussels.", "Masculine political noun (der Staatssekretär; feminine: die Staatssekretärin)."),
        "de-b2-1887": ("special feature, distinctive trait, peculiarity", "Eine besondere Besonderheit dieser Grammatik ist die klare Verbposition im Nebensatz.", "A distinctive feature of this grammar is the clear verb position in subordinate clauses.", "Feminine -heit noun (die Besonderheit; plural: die Besonderheiten)."),
        "de-b2-1896": ("port (computing/networking/hardware); port wine", "Die Firewall blockiert standardmäßig jeden ungenutzten Port auf dem Firmenserver.", "The firewall blocks every unused port on the company server by default.", "Masculine IT/hardware noun (der Port; plural: die Ports)."),
        "de-b2-1904": ("resident of Zurich; Zurich (invariable adj.)", "Die Zürcher Straßenbahnen sind für ihre außergewöhnliche Pünktlichkeit bekannt.", "Zurich's trams are known for their extraordinary punctuality.", "City demonym noun (der Zürcher / die Zürcherin) and invariable adjective."),
        "de-b2-1977": ("futures contract (finance)", "Unternehmen sichern sich über einen Future gegen plötzliche Schwankungen bei Rohstoffpreisen ab.", "Companies hedge against sudden swings in commodity prices using a futures contract.", "Masculine finance noun (der Future; plural: die Futures)."),
    },
    "es": {
        "es-b2-0685": ("fair, just, exact (adj. fem. of justo); joust, tournament (noun)", "Buscamos una solución justa que equilibre los intereses de trabajadores y clientes.", "We are looking for a fair solution that balances the interests of workers and clients.", "Feminine form of adjective 'justo' (fair/exact); as a historical noun, 'la justa' = joust/contest.", {"pos": "adj", "gender": "f", "article": ""}),
        "es-b2-0758": ("info, information (short for información)", "Encontrarás toda la info actualizada sobre horarios y aulas en la web del curso.", "You will find all the updated info on schedules and rooms on the course website.", "Informal feminine clipping of 'información' (la info)."),
        "es-b2-0787": ("open call, exam session, official notice (of jobs, grants, or exams)", "La convocatoria de becas de posgrado se cierra el quince de marzo a medianoche.", "The graduate scholarship call closes on March 15 at midnight.", "Essential feminine academic/HR noun (la convocatoria; plural: las convocatorias)."),
        "es-b2-0795": ("use, utilization", "La utilización eficiente del agua de lluvia redujo en un treinta por ciento el riego.", "Efficient utilization of rainwater reduced irrigation by thirty percent.", "Feminine -ción formal noun (la utilización; verb: 'utilizar')."),
        "es-b2-0836": ("fertile plain, river valley, meadow", "Los huertos de la vega producen frutas y verduras frescas durante casi todo el año.", "The orchards of the fertile river plain produce fresh fruit and vegetables nearly all year.", "Feminine geographic noun (la vega; plural: las vegas)."),
        "es-b2-0947": ("wolf", "El documental sigue a una manada de lobos — un lobo solitario cruzó el valle al amanecer.", "The documentary follows a wolf pack — a lone wolf crossed the valley at dawn.", "Core masculine animal noun (el lobo; feminine: la loba; plural: los lobos)."),
        "es-b2-1032": ("gulf (geography); rogue, scoundrel (colloq.)", "Numerosos barcos mercantes navegan cada día por las aguas del golfo de Vizcaya.", "Numerous merchant ships sail every day through the waters of the Bay of Biscay.", "Masculine geographic noun (el golfo; plural: los golfos)."),
        "es-b2-1049": ("snag, drawback, catch (Spain: poner pegas); job (Chile); glue", "El contrato parece sólido y nadie le ha encontrado ninguna pega importante.", "The contract looks solid and nobody has found any major snag in it.", "Feminine noun (la pega): 'poner pegas' = to raise objections/nitpick; in Chile, 'job'."),
        "es-b2-1098": ("financing, funding", "La empresa obtuvo financiamiento bancario a largo plazo para modernizar su fábrica.", "The company obtained long-term bank financing to modernize its factory.", "Masculine finance noun (el financiamiento — standard across Latin America; Spain also uses 'la financiación')."),
        "es-b2-1140": ("relay, baton (tomar la posta); coaching post; the real deal (Arg.)", "Tras la jubilación del fundador, su hija decidió tomar la posta y dirigir la editorial.", "After the founder retired, his daughter decided to take up the baton and lead the publisher.", "Feminine noun (la posta): 'tomar la posta' = to pick up the baton / take over."),
        "es-b2-1141": ("seminar, workshop; seminary", "Asistí a un seminario intensivo sobre análisis financiero y valoración de empresas.", "I attended an intensive seminar on financial analysis and company valuation.", "Masculine academic noun (el seminario; plural: los seminarios)."),
        "es-b2-1164": ("modification, amendment, change", "Cualquier modificación en el presupuesto debe aprobarse por escrito antes del cierre.", "Any modification to the budget must be approved in writing before closing.", "Feminine -ción noun (la modificación; plural: las modificaciones)."),
        "es-b2-1201": ("brotherhood, fellowship, guild, solidarity", "Durante la fiesta tradicional, cada hermandad recorre las calles históricas del barrio.", "During the traditional festival, each brotherhood parades through the historic neighborhood streets.", "Feminine -dad noun (la hermandad)."),
        "es-b2-1257": ("reconstruction, rebuilding", "La reconstrucción del antiguo puente de piedra respetó fielmente los planos originales.", "The reconstruction of the old stone bridge faithfully respected the original blueprints.", "Feminine -ción noun (la reconstrucción)."),
        "es-b2-1296": ("bonus, extra allowance, added advantage", "Hablar dos idiomas extranjeros aporta un plus decisivo en cualquier proceso de selección.", "Speaking two foreign languages provides a decisive bonus in any hiring process.", "Masculine noun (el plus; plural: los pluses — 'plus de transporte' = commuting allowance)."),
        "es-b2-1307": ("guy, kid, young fellow (Rioplatense Spanish)", "Ese pibe del equipo juvenil juega al ajedrez con una madurez sorprendente.", "That kid on the youth team plays chess with surprising maturity.", "Masculine colloquial noun from Argentina/Uruguay (el pibe; feminine: la piba)."),
        "es-b2-1402": ("legislature, legislative term", "Durante la actual legislatura el parlamento aprobó tres reformas educativas clave.", "During the current legislative term parliament passed three key education reforms.", "Feminine political noun (la legislatura; plural: las legislaturas)."),
        "es-b2-1417": ("manipulation, handling", "El curso enseña a detectar datos sesgados y cualquier intento de manipulación informativa.", "The course teaches how to spot biased data and any attempt at media manipulation.", "Feminine -ción noun (la manipulación) — also physical handling ('manipulación de alimentos')."),
        "es-b2-1474": ("review (book/film/restaurant), brief summary, profile", "Antes de reservar, siempre leo más de una reseña detallada escrita por otros lectores.", "Before booking, I always read more than one detailed review written by other readers.", "Essential feminine everyday/cultural noun (la reseña; plural: las reseñas)."),
        "es-b2-1490": ("prestige, standing, high reputation", "La facultad ha ganado un enorme prestigio internacional gracias a su investigación aplicada.", "The faculty has earned tremendous international prestige thanks to its applied research.", "Masculine noun (el prestigio; 'de prestigio' = prestigious)."),
        "es-b2-1556": ("concession, grant, awarding (of a license or scholarship)", "La concesión de la licencia municipal permitió iniciar las obras en primavera.", "The granting of the municipal permit allowed construction to begin in spring.", "Feminine -sión noun (la concesión; plural: las concesiones)."),
        "es-b2-1597": ("appointment (to an official post or office)", "El nombramiento de la nueva directora general se anunció ayer ante la prensa.", "The appointment of the new CEO was announced yesterday to the press.", "Masculine formal noun (el nombramiento; verb: 'nombrar')."),
        "es-b2-1618": ("validity, force, currency (en vigencia = in force / still relevant)", "El convenio firmado hace cinco años mantiene plena vigencia en toda la región.", "The agreement signed five years ago remains in full force across the entire region.", "Feminine legal/business noun (la vigencia — 'perder vigencia' = to expire / become outdated)."),
        "es-b2-1650": ("succession, sequence, series, inheritance", "Una rápida sucesión de avances tecnológicos transformó la logística en pocos años.", "A rapid succession of technological advances transformed logistics within a few years.", "Feminine -sión noun (la sucesión; 'impuesto de sucesiones' = inheritance tax)."),
        "es-b2-1653": ("mockery, teasing, ridicule", "El reglamento escolar prohíbe cualquier tipo de burla hacia los compañeros.", "School rules prohibit any kind of mockery toward classmates.", "Feminine noun (la burla; verb: 'burlarse de' = to make fun of)."),
        "es-b2-1656": ("format, mode, category, modality (e.g., online vs. in-person)", "El máster ofrece una modalidad presencial y otra semipresencial para profesionales.", "The master's offers an in-person format and a hybrid one for working professionals.", "Feminine -dad noun (la modalidad; plural: las modalidades)."),
        "es-b2-1659": ("stretch, section (of road/rail), bracket (tax/age)", "El último tramo del sendero de montaña ofrece vistas espectaculares del valle.", "The final stretch of the mountain trail offers spectacular views of the valley.", "Masculine noun (el tramo; plural: los tramos — 'tramo fiscal' = tax bracket)."),
        "es-b2-1663": ("merger (business), fusion, melting", "La fusión de ambos bancos creó una de las entidades financieras más sólidas de Europa.", "The merger of both banks created one of the most solid financial institutions in Europe.", "Feminine -sión noun (la fusión — used in M&A finance, physics, and cuisine)."),
        "es-b2-1664": ("onboarding, joining, incorporation, integration", "La incorporación de tres analistas nuevos aceleró la entrega de los informes trimestrales.", "Onboarding three new analysts accelerated the delivery of quarterly reports.", "Feminine -ción HR/business noun (la incorporación)."),
        "es-b2-1712": ("governance, regional government, interior ministry", "La gobernación provincial destinó fondos adicionales a escuelas rurales y clínicas.", "The provincial government allocated additional funds to rural schools and clinics.", "Feminine civic noun (la gobernación)."),
        "es-b2-1749": ("group, association, ensemble, grouping", "Una agrupación coral de jóvenes músicos inauguró el festival de otoño.", "A choral ensemble of young musicians opened the autumn festival.", "Feminine -ción noun (la agrupación; plural: las agrupaciones)."),
        "es-b2-1771": ("parish, parish church", "La antigua parroquia del pueblo conserva retablos y archivos del siglo XVII.", "The village's old parish church preserves altarpieces and archives from the 17th century.", "Feminine civic/religious noun (la parroquia; plural: las parroquias)."),
        "es-b2-1777": ("mobilization, rally, civic turnout", "La movilización vecinal consiguió salvar los árboles centenarios de la plaza.", "Neighborhood mobilization succeeded in saving the century-old trees in the square.", "Feminine -ción civic/news noun (la movilización)."),
        "es-b2-1778": ("replacement, substitution", "La sustitución de las bombillas antiguas por focos LED redujo la factura eléctrica.", "Replacing the old bulbs with LED lights reduced the electricity bill.", "Feminine -ción noun (la sustitución; verb: 'sustituir')."),
        "es-b2-1809": ("official name, designation, denomination (denominación de origen)", "Este queso artesanal cuenta con denominación de origen protegida desde 1996.", "This artisanal cheese has held a protected designation of origin since 1996.", "Feminine -ción noun (la denominación)."),
        "es-b2-1810": ("theme, subject matter, topic focus", "La revista mensual dedica cada número a una temática distinta de actualidad europea.", "The monthly magazine devotes each issue to a different current European theme.", "Feminine academic/media noun (la temática; plural: las temáticas)."),
        "es-b2-1856": ("bibliography, reading list, references", "Incluye siempre una bibliografía ordenada alfabéticamente al final de tu ensayo.", "Always include an alphabetically ordered bibliography at the end of your essay.", "Feminine academic noun (la bibliografía)."),
        "es-b2-1878": ("drug trafficking", "El informe analiza la cooperación policial internacional contra el narcotráfico.", "The report analyzes international police cooperation against drug trafficking.", "Masculine news/legal noun (el narcotráfico)."),
        "es-b2-1904": ("town council, municipal council", "El concejo municipal aprobó el presupuesto anual para parques y transporte público.", "The town council approved the annual budget for parks and public transit.", "Masculine civic noun (el concejo — spelled with 'c', distinct from 'el consejo' = advice/board)."),
        "es-b2-1909": ("salvo, salute, burst (of applause or gunfire)", "Al terminar la sinfonía, el público dedicó a la orquesta una cálida salva de aplausos.", "When the symphony ended, the audience gave the orchestra a warm burst of applause.", "Feminine noun (la salva; plural: las salvas)."),
        "es-b2-1917": ("hiring, recruitment, contracting", "La contratación de perfiles técnicos aumentó notablemente durante el segundo semestre.", "Hiring of technical profiles increased markedly during the second half of the year.", "Feminine -ción HR/business noun (la contratación; verb: 'contratar')."),
        "es-b2-1932": ("entity, public body, organization, being", "Un ente regulador independiente supervisa la competencia en el sector energético.", "An independent regulatory body oversees competition in the energy sector.", "Masculine formal/legal noun (el ente; plural: los entes)."),
        "es-b2-1942": ("inspector, auditor, detective", "El inspector revisó minuciosamente las salidas de emergencia antes de firmar el acta.", "The inspector thoroughly checked the emergency exits before signing the report.", "Masculine noun (el inspector; feminine: la inspectora; plural: los inspectores)."),
        "es-b2-1948": ("ranking, leaderboard, league table", "La escuela de negocios subió cuatro puestos en el ranking europeo este año.", "The business school climbed four spots in the European ranking this year.", "Masculine loanword (el ranking; also adapted as 'el ranquin')."),
        "es-b2-1953": ("assessment, evaluation, rating, valuation (finance)", "Los analistas actualizaron su valoración de la compañía tras publicarse los resultados.", "Analysts updated their valuation of the company after the earnings were published.", "Feminine -ción business/everyday noun (la valoración; 'valoración de clientes' = customer rating)."),
        "es-b2-1995": ("appointment, designation, naming", "La designación del nuevo árbitro principal se comunicó cuarenta y ocho horas antes del encuentro.", "The appointment of the new head referee was announced forty-eight hours before the match.", "Feminine -ción formal noun (la designación)."),
        "es-b2-1996": ("statute, charter, legal status, bylaws", "El estatuto de la asociación establece claramente los derechos de cada socio.", "The association's charter clearly sets out the rights of every member.", "Masculine legal/institutional noun (el estatuto; plural: los estatutos = bylaws)."),
    },
}

# Polish the two minor phrasing redundancies so every sentence reads naturally
FIXES["de"]["de-b2-1887"] = (
    "special feature, distinctive trait, peculiarity",
    "Eine wichtige Besonderheit der deutschen Grammatik ist die feste Verbposition im Nebensatz.",
    "An important distinctive feature of German grammar is the fixed verb position in subordinate clauses.",
    "Feminine -heit noun (die Besonderheit; plural: die Besonderheiten).",
)
FIXES["es"]["es-b2-0947"] = (
    "wolf",
    "El biólogo observó a un lobo solitario cruzando el valle nevado al amanecer.",
    "The biologist watched a lone wolf crossing the snowy valley at dawn.",
    "Core masculine animal noun (el lobo; feminine: la loba; plural: los lobos).",
)

# ---------------------------------------------------------------------------
# 2. 48 JUNK / SLANG / BRAND / GREEK-LETTER / SURNAME B2 SLOTS TO REPLACE
# ---------------------------------------------------------------------------
JUNK_IDS = {
    "fr": ["fr-b2-0973", "fr-b2-1126", "fr-b2-1224", "fr-b2-1266"],
    "de": [
        "de-b2-0121", "de-b2-0157", "de-b2-0164", "de-b2-0198", "de-b2-0237",
        "de-b2-0240", "de-b2-0384", "de-b2-0417", "de-b2-0791", "de-b2-0825",
        "de-b2-0894", "de-b2-0989", "de-b2-1381", "de-b2-1393", "de-b2-1432",
        "de-b2-1458", "de-b2-1508", "de-b2-1526", "de-b2-1602", "de-b2-1727",
        "de-b2-1757", "de-b2-1971",
    ],
    "es": [
        "es-b2-0680", "es-b2-0753", "es-b2-0757", "es-b2-0828", "es-b2-0867",
        "es-b2-0870", "es-b2-0898", "es-b2-0908", "es-b2-0933", "es-b2-1040",
        "es-b2-1088", "es-b2-1188", "es-b2-1229", "es-b2-1363", "es-b2-1431",
        "es-b2-1433", "es-b2-1534", "es-b2-1585", "es-b2-1780", "es-b2-1786",
        "es-b2-1877", "es-b2-1879",
    ],
}

# ---------------------------------------------------------------------------
# 3. CURATED CEFR B2 REPLACEMENT BANKS (large surplus to guarantee 0-dup vs A1-C2)
# ---------------------------------------------------------------------------
REPLACEMENT_BANKS = {
    "fr": [
        ("à vrai dire", "adv", "adv", "", "/a vʁɛ diʁ/", "to tell the truth, actually", "À vrai dire, cette approche structurée m'a fait gagner un temps précieux.", "To tell the truth, this structured approach saved me precious time.", "Natural spoken/written clarifier."),
        ("au bout du compte", "adv", "adv", "", "/o bu dy kɔ̃t/", "at the end of the day, in the end", "Au bout du compte, la régularité l'emporte toujours sur les révisions de dernière minute.", "At the end of the day, consistency always beats last-minute cramming.", "Idiomatic DELF B2/DALF C1 concluding phrase."),
        ("en l'occurrence", "adv", "adv", "", "/ɑ̃ l‿ɔ.ky.ʁɑ̃s/", "in this particular case, as it happens", "Plusieurs facteurs expliquent le retard ; en l'occurrence, la météo a tout bloqué.", "Several factors explain the delay; in this case, the weather blocked everything.", "Signature French formal and consulting connector."),
        ("à l'issue de", "prep", "prep", "", "/a l‿i.sy də/", "at the end of, following (an event/meeting)", "Un communiqué conjoint a été publié à l'issue de trois heures d'entretien.", "A joint statement was issued following three hours of talks.", "Formal journalistic and business preposition."),
        ("à défaut de", "prep", "prep", "", "/a de.fo də/", "failing, for lack of, in the absence of", "À défaut de vol direct, nous avons choisi le train de nuit.", "For lack of a direct flight, we chose the night train.", "Polished B2/C1 preposition (+ noun or infinitive)."),
        ("au fur et à mesure", "adv", "adv", "", "/o fyʁ e a mə.zyʁ/", "gradually, as things progress", "Le projet gagne en clarté au fur et à mesure des entretiens utilisateurs.", "The project gains clarity gradually across user interviews.", "Core B2 progression idiom."),
        ("de plein gré", "adv", "adv", "", "/də plɛ̃ ɡʁe/", "willingly, of one's own free will", "Il a accepté cette mutation à Bruxelles de plein gré pour élargir son expérience.", "He accepted this transfer to Brussels willingly to broaden his experience.", "Refined B2/C1 adverbial idiom."),
        ("en connaissance de cause", "adv", "adv", "", "/ɑ̃ kɔ.nɛ.sɑ̃s də koz/", "knowingly, with full knowledge of the facts", "Lire les avis indépendants permet de choisir en connaissance de cause.", "Reading independent reviews lets you choose with full knowledge of the facts.", "Polished French analytical idiom."),
        ("faire abstraction de", "verb", "verb", "", "/fɛʁ abs.tʁak.sjɔ̃ də/", "to disregard, to set aside, to leave out", "Pour juger objectivement, il faut faire abstraction de ses préférences personnelles.", "To judge objectively, one must set aside one's personal preferences.", "High-register DELF B2/DALF C1 verbal idiom."),
        ("porter ses fruits", "verb", "verb", "", "/pɔʁ.te se fʁɥi/", "to bear fruit, to pay off", "Six mois de pratique quotidienne commencent enfin à porter ses fruits à l'oral.", "Six months of daily practice are finally starting to pay off in speaking.", "Classic positive-outcome verbal idiom."),
        ("prendre le dessus", "verb", "verb", "", "/pʁɑ̃dʁ lə də.sy/", "to gain the upper hand, to prevail", "Dans un débat tendu, les faits chiffrés finissent souvent par prendre le dessus.", "In a tense debate, quantified facts often end up prevailing.", "Idiomatic B2/C1 verbal phrase."),
        ("à double tranchant", "adj", "adj", "", "/a dubl tʁɑ̃.ʃɑ̃/", "double-edged (une arme à double tranchant)", "L'automatisation rapide est un outil à double tranchant qui exige de la vigilance.", "Rapid automation is a double-edged tool that demands vigilance.", "Expressive B2/C1 adjectival idiom."),
    ],
    "de": [
        ("auf den Punkt bringen", "verb", "verb", "", "/aʊ̯f deːn pʊŋkt ˈbʁɪŋən/", "to sum up concisely, to get straight to the point", "Die Rednerin konnte das komplexe Thema in zwei Sätzen auf den Punkt bringen.", "The speaker managed to sum up the complex topic concisely in two sentences.", "High-frequency German business and debate idiom."),
        ("in Frage stellen", "verb", "verb", "", "/ɪn ˈfʁaːɡə ˈʃtɛlən/", "to call into question, to challenge", "Überraschende Testergebnisse können bisherige Annahmen plötzlich in Frage stellen.", "Surprising test results can suddenly call previous assumptions into question.", "Formal academic/analytical FVG."),
        ("zur Debatte stehen", "verb", "verb", "", "/tsuːɐ̯ deˈbatə ˈʃteːən/", "to be up for debate, to be under discussion", "In der nächsten Ausschusssitzung werden zwei Reformmodelle zur Debatte stehen.", "Two reform models will be up for debate at the next committee meeting.", "Standard political and boardroom FVG."),
        ("aufs Spiel setzen", "verb", "verb", "", "/aʊ̯fs ʃpiːl ˈzɛtsn̩/", "to put at risk, to jeopardize", "Wegen eines kurzen Vorteils sollte man niemals seine Glaubwürdigkeit aufs Spiel setzen.", "One should never jeopardize one's credibility for a short-term advantage.", "Active counterpart to 'auf dem Spiel stehen'."),
        ("außer Frage stehen", "verb", "verb", "", "/ˈaʊ̯sɐ ˈfʁaːɡə ˈʃteːən/", "to be beyond question, to be undisputed", "Es dürfte außer Frage stehen, dass regelmäßiges Lesen den Ausdruck verbessert.", "It should be beyond question that regular reading improves expression.", "High-register Goethe B2/C1 idiom."),
        ("zum Ausdruck bringen", "verb", "verb", "", "/tsʊm ˈaʊ̯sdʁʊk ˈbʁɪŋən/", "to express, to voice, to convey", "In ihrer Dankesrede wollte sie ihren Respekt vor dem ganzen Team zum Ausdruck bringen.", "In her thank-you speech she wanted to express her respect for the whole team.", "Formal written German FVG (= ausdrücken)."),
        ("zu kurz kommen", "verb", "verb", "", "/tsuː kʊʁts ˈkɔmən/", "to miss out, to be neglected, to fall short", "Trotz hoher Arbeitslast darf der regelmäßige Sport nicht zu kurz kommen.", "Despite a heavy workload, regular exercise must not get neglected.", "Expressive everyday and B2 verbal idiom."),
        ("in Kauf nehmen", "verb", "verb", "", "/ɪn kaʊ̯f ˈneːmən/", "to accept (a trade-off/downside), to put up with", "Für eine ruhige Wohnung am Stadtrand muss man oft längere Wege in Kauf nehmen.", "For a quiet apartment on the outskirts one often has to accept longer commutes.", "Essential B2/C1 FVG for weighing trade-offs."),
        ("zur Geltung kommen", "verb", "verb", "", "/tsuːɐ̯ ˈɡɛltʊŋ ˈkɔmən/", "to shine, to come into its own, to stand out", "Durch die ruhige Beleuchtung können die historischen Gemälde optimal zur Geltung kommen.", "Through the calm lighting the historic paintings can come into their own.", "Refined Goethe B2/C1 verbal phrase."),
        ("Rechnung tragen", "verb", "verb", "", "/ˈʁɛçnʊŋ ˈtʁaːɡn̩/", "to take into account, to accommodate (+ Dat)", "Das neue Gesetz soll den veränderten Arbeitsmodellen besser Rechnung tragen.", "The new law is meant to better accommodate changing work models.", "Formal C1/B2 legal and business FVG taking Dative."),
        ("in Gang setzen", "verb", "verb", "", "/ɪn ɡaŋ ˈzɛtsn̩/", "to set in motion, to kick off, to trigger", "Die Bürgerinitiative konnte eine stadtweite Diskussion über Radwege in Gang setzen.", "The civic initiative managed to kick off a citywide debate on bike lanes.", "Active journalism/policy FVG."),
        ("zu Grunde liegen", "verb", "verb", "", "/tsuː ˈɡʁʊndə ˈliːɡn̩/", "to underlie, to form the basis of (+ Dat)", "Diesem Modell dürfte eine sehr klare mathematische Annahme zu Grunde liegen.", "A very clear mathematical assumption probably underlies this model.", "Academic FVG taking Dative (also spelled 'zugrunde liegen')."),
        ("im Weg stehen", "verb", "verb", "", "/ɪm veːk ˈʃteːən/", "to stand in the way of (+ Dat)", "Nach der Freigabe wird einer schnellen Umsetzung nichts mehr im Weg stehen.", "After approval, nothing will stand in the way of rapid implementation anymore.", "Common workplace and conversational idiom."),
        ("auf dem Laufenden halten", "verb", "verb", "", "/aʊ̯f deːm ˈlaʊ̯fn̩dn̩ ˈhaltn̩/", "to keep someone up to date / informed", "Ich werde dich per E-Mail über jeden Schritt der Bewerbung auf dem Laufenden halten.", "I will keep you up to date by email on every step of the application.", "Essential professional German phrase."),
        ("zu Recht", "adv", "adv", "", "/tsuː ʁɛçt/", "rightly, deservedly, with good reason", "Die Autorin wurde zu Recht für ihre präzise Recherche ausgezeichnet.", "The author was rightly honored for her meticulous research.", "Compact B2/C1 evaluative adverbial (opposite: 'zu Unrecht')."),
        ("zu Unrecht", "adv", "adv", "", "/tsuː ˈʊnʁɛçt/", "wrongly, unjustly, unfairly", "Manche regionale Universitäten werden zu Unrecht von internationalen Rankings übersehen.", "Some regional universities are unjustly overlooked by international rankings.", "Opposite of 'zu Recht'."),
        ("auf lange Sicht", "adv", "adv", "", "/aʊ̯f ˈlaŋə zɪçt/", "in the long run, over the long term", "Auf lange Sicht senken Investitionen in Wärmedämmung die Heizkosten erheblich.", "In the long run investments in insulation substantially lower heating costs.", "High-frequency economics and essay phrase."),
        ("auf Anhieb", "adv", "adv", "", "/aʊ̯f ˈanhiːp/", "right away, on the first try, straight off", "Sie hat die theoretische Führerscheinprüfung auf Anhieb fehlerfrei bestanden.", "She passed the driving theory exam flawlessly on the first try.", "Very natural German B2 adverbial idiom."),
        ("im Vorfeld", "adv", "adv", "", "/ɪm ˈfoːɐ̯fɛlt/", "beforehand, in the run-up to", "Im Vorfeld des Gipfeltreffens stimmten die Delegationen die wichtigsten Punkte ab.", "In the run-up to the summit the delegations coordinated the key points.", "Standard German press and project-management phrase."),
        ("im Zuge", "prep", "prep", "", "/ɪm ˈtsuːɡə/", "in the course of, as part of (+ Gen)", "Im Zuge der Digitalisierung wurden sämtliche Archive systematisch durchsuchbar gemacht.", "In the course of digitalization all archives were made systematically searchable.", "Formal B2/C1 Genitive preposition."),
        ("anhand von", "prep", "prep", "", "/anˈhant fɔn/", "on the basis of, by means of, using (+ Dat)", "Der Dozent erklärte die Formel anhand von drei konkreten Fallbeispielen.", "The lecturer explained the formula using three concrete case examples.", "Essential academic/presentation preposition (also 'anhand + Gen')."),
        ("angesichts", "prep", "prep", "", "/ˈanɡəzɪçts/", "in view of, given, in light of (+ Gen)", "Angesichts der knappen Frist priorisierte das Team zuerst die kritischen Fehler.", "In view of the tight deadline the team prioritized the critical bugs first.", "High-register Goethe B2/C1 Genitive preposition."),
        ("hinsichtlich", "prep", "prep", "", "/ˈhɪnzɪçtlɪç/", "with regard to, regarding, concerning (+ Gen)", "Hinsichtlich der Qualität erfüllen alle drei Lieferanten unsere strengen Kriterien.", "Regarding quality, all three suppliers meet our strict criteria.", "Formal academic/business Genitive preposition."),
        ("infolge", "prep", "prep", "", "/ɪnˈfɔlɡə/", "as a result of, owing to (+ Gen)", "Infolge des starken Sturms blieben mehrere Bahnstrecken am Morgen gesperrt.", "As a result of the strong storm several rail lines remained closed in the morning.", "Standard news/Nominalstil Genitive preposition."),
        ("mangels", "prep", "prep", "", "/ˈmaŋl̩s/", "for lack of, due to a lack of (+ Gen)", "Mangels belastbarer Beweise wurde das Verfahren rasch wieder eingestellt.", "For lack of reliable evidence the proceedings were quickly closed.", "Concise formal Genitive preposition (equivalent to French 'faute de')."),
        ("ungeachtet", "prep", "prep", "", "/ˈʊnɡəˌʔaxtət/", "regardless of, notwithstanding (+ Gen)", "Ungeachtet einzelner Rückschläge hielt die Forschergruppe an ihrem Zeitplan fest.", "Notwithstanding occasional setbacks the research group stuck to its schedule.", "Elevated C1/B2 concessive Genitive preposition."),
        ("sozusagen", "adv", "adv", "", "/ˈzoːtsuˌzaːɡn̩/", "so to speak, as it were", "Das Praktikum war für ihn sozusagen der direkte Einstieg in die Finanzanalyse.", "The internship was, so to speak, his direct entry into financial analysis.", "Natural spoken and written hedging adverb."),
        ("gewissermaßen", "adv", "adv", "", "/ɡəˈvɪsɐˌmaːsn̩/", "to a certain extent, in a sense, so to speak", "Die Grammatik bildet gewissermaßen das tragende Gerüst jeder neuen Sprache.", "Grammar forms, in a sense, the supporting framework of every new language.", "Polished B2/C1 nuance adverb."),
        ("keineswegs", "adv", "adv", "", "/ˈkaɪ̯nəsˌveːks/", "by no means, not at all", "Die Aufgabe ist keineswegs unlösbar, wenn man sie in kleine Schritte zerlegt.", "The task is by no means unsolvable when you break it into small steps.", "Strong formal negating adverb."),
        ("allenfalls", "adv", "adv", "", "/ˈalənfals/", "at most, at best, if at all", "Diese kleine Änderung kostet allenfalls fünf Minuten, verhindert aber spätere Fehler.", "This small change takes five minutes at most, yet prevents later errors.", "Precise B2/C1 qualifying adverb."),
        ("gegebenenfalls", "adv", "adv", "", "/ɡəˈɡeːbənənfals/", "if necessary, where applicable (ggf.)", "Prüfen Sie die Angaben sorgfältig und korrigieren Sie sie gegebenenfalls vor dem Versand.", "Check the details carefully and correct them if necessary before sending.", "Ubiquitous formal/business German adverb (abbreviated 'ggf.')."),
        ("dementsprechend", "adv", "adv", "", "/deːmʔɛntˈʃpʁɛçn̩t/", "accordingly, correspondingly", "Die Nachfrage stieg sprunghaft an; dementsprechend mussten wir die Produktion ausweiten.", "Demand surged sharply; accordingly we had to expand production.", "Strong Position-1 logical consequence adverb."),
        ("nichtsdestotrotz", "adv", "adv", "", "/nɪçtsdɛstoˈtʁɔts/", "nevertheless, nonetheless, all the same", "Die Bedingungen waren anspruchsvoll; nichtsdestotrotz lieferte das Team pünktlich.", "Conditions were demanding; nevertheless the team delivered on time.", "Expressive B2/C1 concessive connector."),
        ("Handlungsbedarf", "noun", "m", "der", "/ˈhandlʊŋsbəˌdaʁf/", "need for action, urgency to act", "Die aktuelle Infrastrukturstudie zeigt vor allem bei den Brücken dringenden Handlungsbedarf.", "The latest infrastructure study shows an urgent need for action, especially on bridges.", "Masculine policy/consulting compound noun (der Handlungsbedarf)."),
        ("Wettbewerbsfähigkeit", "noun", "f", "die", "/ˈvɛtbəvɛʁpsˌfɛːɪçkaɪ̯t/", "competitiveness", "Kontinuierliche Weiterbildung stärkt die Wettbewerbsfähigkeit mittelständischer Betriebe.", "Continuous training strengthens the competitiveness of mid-sized enterprises.", "Feminine -keit economics compound noun."),
        ("Lösungsansatz", "noun", "m", "der", "/ˈløːzʊŋsˌʔanzats/", "approach to a solution, proposed solution", "Das Projektteam stellte einen überzeugenden Lösungsansatz für das Logistikproblem vor.", "The project team presented a convincing approach to solving the logistics problem.", "Masculine business/academic noun (plural: die Lösungsansätze)."),
        ("Wertschöpfung", "noun", "f", "die", "/ˈveːɐ̯tˌʃœpfʊŋ/", "value creation, value added (economics)", "Lokale Zulieferer erhöhen die regionale Wertschöpfung und verkürzen Lieferwege.", "Local suppliers increase regional value creation and shorten supply routes.", "Feminine -ung economics/consulting term."),
        ("Meilenstein", "noun", "m", "der", "/ˈmaɪ̯lənˌʃtaɪ̯n/", "milestone, landmark achievement", "Der Abschluss des Pilotprojekts markiert einen wichtigen Meilenstein für das gesamte Team.", "Completing the pilot project marks an important milestone for the entire team.", "Masculine project/history compound noun (plural: die Meilensteine)."),
        ("Stichprobe", "noun", "f", "die", "/ˈʃtɪçˌpʁoːbə/", "random sample, spot check (statistics/audit)", "Für die Qualitätskontrolle prüft der Auditor eine repräsentative Stichprobe von hundert Belegen.", "For quality control the auditor checks a representative sample of a hundred vouchers.", "Feminine statistics/audit noun (plural: die Stichproben)."),
        ("Datenschutz", "noun", "m", "der", "/ˈdaːtn̩ˌʃʊts/", "data protection, data privacy", "In europäischen Unternehmen genießt der Datenschutz bei Kundendaten höchste Priorität.", "In European companies data privacy for customer records holds top priority.", "Masculine legal/tech compound noun (der Datenschutz)."),
    ],
    "es": [
        ("dar por sentado", "verb", "verb", "", "/daɾ poɾ senˈtaðo/", "to take for granted, to assume as certain", "En un proyecto complejo nunca conviene dar por sentado que todo saldrá bien sin pruebas.", "In a complex project it is never wise to take for granted that everything will work without testing.", "Polished B2/C1 verbal idiom."),
        ("echar de menos", "verb", "verb", "", "/eˈtʃaɾ ðe ˈmenos/", "to miss (a person, place, or routine)", "Al mudarse al norte suele echar de menos las tardes soleadas junto al mar.", "Upon moving north one usually misses sunny afternoons by the sea.", "Essential everyday & B2 verbal idiom (Latin America also 'extrañar')."),
        ("hacer caso omiso", "verb", "verb", "", "/aˈθeɾ ˈkaso oˈmiso/", "to ignore completely, to disregard (de)", "El informe advirtió del error de hacer caso omiso de las señales de alerta.", "The report warned against the mistake of disregarding the warning signs.", "Formal DELE B2/C1 verbal collocation followed by 'de'."),
        ("salir al paso", "verb", "verb", "", "/saˈliɾ al ˈpaso/", "to counter immediately, to respond to (rumors/criticism)", "La dirección emitió una nota oficial para salir al paso de las especulaciones.", "Management issued an official note to counter the speculation.", "Journalistic B2/C1 idiom ('salir al paso de')."),
        ("poner de manifiesto", "verb", "verb", "", "/poˈneɾ ðe maniˈfjesto/", "to reveal, to highlight, to make evident", "Las gráficas van a poner de manifiesto el fuerte crecimiento del comercio electrónico.", "The charts are going to highlight the strong growth of e-commerce.", "Signature DELE B2/C1 academic & essay collocation."),
        ("dar abasto", "verb", "verb", "", "/daɾ aˈβasto/", "to keep up, to cope with demand (usually negative: no dar abasto)", "Durante la semana de rebajas el equipo logístico apenas lograba dar abasto con los pedidos.", "During sales week the logistics team could barely keep up with the orders.", "Idiomatic B2/C1 verbal phrase ('no doy abasto')."),
        ("hacerse eco", "verb", "verb", "", "/aˈθeɾse ˈeko/", "to echo, to report on, to pick up (news/demands)", "Toda la prensa europea volvió a hacerse eco de los resultados de la cumbre.", "All the European press echoed the results of the summit.", "Journalistic reflexive idiom ('hacerse eco de')."),
        ("quitar importancia", "verb", "verb", "", "/kiˈtaɾ impoɾˈtanθja/", "to downplay, to play down", "El entrenador intentó quitar importancia al tropiezo para mantener la calma del vestuario.", "The coach tried to downplay the setback to keep the locker room calm.", "Everyday and media collocation (opposite: 'dar importancia')."),
        ("tomar cartas en el asunto", "verb", "verb", "", "/toˈmaɾ ˈkaɾtas en el aˈsunto/", "to intervene, to take action on the matter", "Tras varias quejas formales, el ayuntamiento decidió tomar cartas en el asunto.", "After several formal complaints, city hall decided to step in and take action.", "Expressive B2/C1 idiom."),
        ("estar a la altura", "verb", "verb", "", "/esˈtaɾ a la alˈtuɾa/", "to live up to expectations, to rise to the occasion", "Con meses de entrenamiento metódico logrará estar a la altura del desafío.", "With months of methodical training she will rise to the challenge.", "High-frequency positive idiom ('estar a la altura de las circunstancias')."),
        ("tener cabida", "verb", "verb", "", "/teˈneɾ kaˈβiða/", "to have a place, to fit in, to be accommodated", "En un debate plural deben tener cabida argumentos diversos respaldados por hechos.", "In a plural debate diverse arguments backed by facts must have a place.", "Formal B2/C1 essay idiom."),
        ("a ciencia cierta", "adv", "adv", "", "/a ˈθjenθja ˈθjeɾta/", "for certain, with certainty", "Todavía nadie puede afirmar a ciencia cierta cuánto durará la transición.", "Nobody can yet state for certain how long the transition will last.", "Classic B2/C1 adverbial phrase."),
        ("de primera mano", "adv", "adv", "", "/de pɾiˈmeɾa ˈmano/", "firsthand, directly", "Entrevistar a los usuarios permite conocer sus necesidades reales de primera mano.", "Interviewing users allows you to learn their real needs firsthand.", "Standard consulting, journalism, and everyday phrase."),
        ("a contracorriente", "adv", "adv", "", "/a kontɾakoˈrjente/", "against the tide, against the current", "Esta librería independiente avanza a contracorriente apostando por ediciones cuidadas.", "This indie bookstore goes against the tide by focusing on finely crafted editions.", "Expressive B2/C1 adverbial phrase."),
        ("a corto y medio plazo", "adv", "adv", "", "/a ˈkoɾto j ˈmeðjo ˈplaθo/", "in the short and medium term", "La medida estabiliza la liquidez a corto y medio plazo sin frenar la inversión.", "The measure stabilizes liquidity in the short and medium term without slowing investment.", "Finance and policy planning phrase."),
        ("de cara a", "prep", "prep", "", "/de ˈkaɾa a/", "with a view to, ahead of, looking toward", "Reforzamos la práctica oral de cara a las entrevistas del próximo trimestre.", "We are stepping up speaking practice ahead of next quarter's interviews.", "Ubiquitous Spanish B2/C1 forward-looking preposition."),
        ("a raíz de", "prep", "prep", "", "/a raˈiθ ðe/", "following, as a result of, in the wake of", "A raíz de la auditoría interna, se actualizaron todos los controles de acceso.", "Following the internal audit, all access controls were updated.", "Formal causal preposition."),
        ("en aras de", "prep", "prep", "", "/en ˈaɾas ðe/", "for the sake of, in the interest of", "En aras de la máxima claridad, resumimos cada sección en tres puntos clave.", "For the sake of maximum clarity, we summarize each section in three key points.", "Elevated B2/C1/C2 academic and executive preposition."),
        ("pese a todo", "adv", "adv", "", "/ˈpese a ˈtoðo/", "despite everything, all the same", "El presupuesto se redujo a la mitad; pese a todo, el equipo entregó el producto a tiempo.", "The budget was cut in half; despite everything, the team delivered the product on time.", "Concise formal concessive connector."),
        ("dicho sea de paso", "adv", "adv", "", "/ˈditʃo ˈsea ðe ˈpaso/", "by the way, incidentally", "El informe —dicho sea de paso, muy bien documentado— propone tres reformas urgentes.", "The report—incidentally very well documented—proposes three urgent reforms.", "Refined parenthetical discourse marker."),
        ("por añadidura", "adv", "adv", "", "/poɾ aɲaðiˈðuɾa/", "in addition, on top of that, furthermore", "El piso es luminoso, céntrico y, por añadidura, recién aislado acústicamente.", "The apartment is bright, central, and on top of that freshly soundproofed.", "Formal additive connector for DELE B2/C1 writing."),
        ("a fin de cuentas", "adv", "adv", "", "/a ˈfin de ˈkwentas/", "after all, when all is said and done", "A fin de cuentas, la claridad del razonamiento vale más que usar palabras rebuscadas.", "After all, clarity of reasoning is worth more than using convoluted words.", "Natural concluding discourse marker."),
        ("sin lugar a dudas", "adv", "adv", "", "/sin luˈɣaɾ a ˈðuðas/", "without a shadow of a doubt, undoubtedly", "Practicar la recuperación activa es, sin lugar a dudas, el método más eficaz.", "Practicing active recall is, without a shadow of a doubt, the most effective method.", "Emphatic B2/C1 certainty marker."),
        ("en el fondo", "adv", "adv", "", "/en el ˈfondo/", "deep down, basically, fundamentally", "Aunque discuten sobre los detalles, en el fondo ambos defienden el mismo objetivo.", "Although they argue over details, basically both defend the same goal.", "Everyday and analytical clarifier."),
        ("a grandes rasgos", "adv", "adv", "", "/a ˈɣɾandes ˈrazɣos/", "broadly speaking, in broad outline", "A grandes rasgos, el plan coincide con las recomendaciones de la consultora.", "Broadly speaking, the plan matches the consulting firm's recommendations.", "Classic presentation and summary adverbial phrase."),
        ("de antemano", "adv", "adv", "", "/de anteˈmano/", "beforehand, in advance", "Agradezco de antemano su tiempo y su atención a esta solicitud.", "I thank you in advance for your time and attention to this request.", "Standard formal Spanish email/letter phrase."),
        ("en última instancia", "adv", "adv", "", "/en ˈultima insˈtanθja/", "ultimately, in the final analysis", "En última instancia, la sostenibilidad financiera depende de ofrecer valor real.", "Ultimately, financial sustainability depends on delivering real value.", "Formal B2/C1 concluding marker."),
        ("punto de inflexión", "noun", "m", "el", "/ˈpunto ðe iɱflekˈsjon/", "turning point, inflection point", "Aquel acuerdo comercial supuso un verdadero punto de inflexión para el puerto.", "That trade deal marked a true turning point for the port.", "Masculine analytical phrase (un punto de inflexión)."),
        ("valor añadido", "noun", "m", "el", "/baˈloɾ aɲaˈðiðo/", "added value, value-add", "La atención personalizada representa un claro valor añadido frente a plataformas genéricas.", "Personalized service represents a clear added value compared with generic platforms.", "Masculine business/economics phrase."),
        ("margen de maniobra", "noun", "m", "el", "/ˈmaɾxen de maˈnjoβɾa/", "room for maneuver, leeway", "Mantener costes fijos bajos otorga mayor margen de maniobra ante imprevistos.", "Keeping fixed costs low gives greater room for maneuver against surprises.", "Masculine strategy/finance phrase."),
        ("hoja de ruta", "noun", "f", "la", "/ˈoxa ðe ˈruta/", "roadmap, strategic action plan", "El consorcio presentó una hoja de ruta realista para modernizar la red ferroviaria.", "The consortium presented a realistic roadmap to modernize the rail network.", "Feminine business/policy phrase."),
        ("piedra angular", "noun", "f", "la", "/ˈpjeðɾa aŋɡuˈlaɾ/", "cornerstone, foundational pillar", "La transparencia contable constituye la piedra angular de la confianza inversora.", "Accounting transparency forms the cornerstone of investor trust.", "Elevated B2/C1 figurative noun phrase."),
        ("círculo vicioso", "noun", "m", "el", "/ˈθiɾkulo βiˈθjoso/", "vicious circle, downward spiral", "Recortar en mantenimiento suele generar un círculo vicioso de averías más caras.", "Cutting maintenance usually creates a vicious circle of costlier breakdowns.", "Masculine analytical phrase (opposite: 'círculo virtuoso')."),
        ("círculo virtuoso", "noun", "m", "el", "/ˈθiɾkulo βiɾˈtwoso/", "virtuous circle, positive feedback loop", "Formar mejor al personal impulsa un círculo virtuoso de productividad y retención.", "Training staff better drives a virtuous circle of productivity and retention.", "Masculine analytical phrase (opposite: 'círculo vicioso')."),
        ("cuello de botella", "noun", "m", "el", "/ˈkweʎo ðe βoˈteʎa/", "bottleneck (operations, traffic, supply chain)", "Un único paso manual provocaba un cuello de botella en todo el proceso de facturación.", "A single manual step caused a bottleneck across the entire invoicing process.", "Essential operations/consulting noun phrase."),
        ("efecto dominó", "noun", "m", "el", "/eˈfekto ðomiˈno/", "domino effect, chain reaction", "El retraso en un puerto asiático desató un efecto dominó en las fábricas europeas.", "The delay at an Asian port triggered a domino effect across European factories.", "Masculine economics/journalism phrase."),
        ("carta blanca", "noun", "f", "la", "/ˈkaɾta ˈβlaŋka/", "carte blanche, free hand, full authority", "La directiva dio carta blanca al equipo de diseño para renovar toda la identidad visual.", "Management gave the design team carte blanche to overhaul the entire visual identity.", "Classic B2/C1 idiomatic noun phrase."),
        ("doble filo", "noun", "m", "el", "/ˈdoβle ˈfilo/", "double edge (arma de doble filo = double-edged sword)", "El endeudamiento barato puede resultar un arma de doble filo cuando suben los tipos.", "Cheap borrowing can turn out to be a double-edged sword when interest rates rise.", "High-frequency DELE B2/C1 essay idiom."),
    ],
}


# Extra unique multi-word B2/C1 backups (Batch 15B pad — avoids single-word A1-C2 collisions)
REPLACEMENT_BANKS["de"].extend([
    ("zur Sprache kommen", "verb", "verb", "", "/tsuːɐ̯ ˈʃpʁaːxə ˈkɔmən/", "to come up, to be raised (in discussion)", "Im zweiten Teil des Gesprächs wird auch das Budget für nächstes Jahr zur Sprache kommen.", "In the second part of the talk next year's budget will also come up.", "Passive-sense counterpart to 'zur Sprache bringen'."),
    ("zur Kenntnis nehmen", "verb", "verb", "", "/tsuːɐ̯ ˈkɛntnɪs ˈneːmən/", "to take note of, to acknowledge formally", "Alle Mitarbeiter müssen die neuen Sicherheitsvorschriften sorgfältig zur Kenntnis nehmen.", "All employees must carefully take note of the new safety regulations.", "Standard formal/business German FVG."),
    ("in Erwägung ziehen", "verb", "verb", "", "/ɪn ɛɐ̯ˈvɛːɡʊŋ ˈtsiːən/", "to consider, to contemplate (a serious option)", "Nach dem positiven Testlauf will die Leitung eine dauerhafte Einführung in Erwägung ziehen.", "After the positive trial management wants to consider a permanent rollout.", "High-register Goethe B2/C1 FVG."),
    ("unter Beweis stellen", "verb", "verb", "", "/ˈʊntɐ bəˈvaɪ̯s ˈʃtɛlən/", "to prove, to demonstrate (ability/skill)", "Im Praktikum konnte sie ihre analytischen Stärken eindrucksvoll unter Beweis stellen.", "During the internship she impressively demonstrated her analytical strengths.", "Classic CV, interview, and journalism FVG."),
    ("zum Scheitern verurteilt", "adj", "adj", "", "/tsʊm ˈʃaɪ̯tɐn fɛɐ̯ˈʔʊʁtaɪ̯lt/", "doomed to fail", "Ohne klare Absprachen ist ein so großes Projekt von Anfang an zum Scheitern verurteilt.", "Without clear agreements such a large project is doomed to fail from the start.", "Expressive B2/C1 idiomatic predicate phrase."),
    ("ins Gewicht fallen", "verb", "verb", "", "/ɪns ɡəˈvɪçt ˈfalən/", "to carry weight, to matter significantly", "Bei der Gesamtbewertung dürfte die praktische Erfahrung stark ins Gewicht fallen.", "In the overall evaluation practical experience should carry heavy weight.", "Polished analytical idiom."),
    ("in Mitleidenschaft ziehen", "verb", "verb", "", "/ɪn ˈmɪtlaɪ̯dn̩ʃaft ˈtsiːən/", "to affect adversely, to take a toll on", "Der lange Streik könnte mehrere kleine Zulieferer stark in Mitleidenschaft ziehen.", "The long strike could take a heavy toll on several small suppliers.", "High-frequency German press FVG."),
    ("auf Nummer sicher gehen", "verb", "verb", "", "/aʊ̯f ˈnʊmɐ ˈzɪçɐ ˈɡeːən/", "to play it safe, to be on the safe side", "Vor der Präsentation will ich auf Nummer sicher gehen und alle Folien doppelt prüfen.", "Before the presentation I want to play it safe and double-check all slides.", "Everyday and workplace German idiom."),
    ("den Kürzeren ziehen", "verb", "verb", "", "/deːn ˈkʏʁtsəʁən ˈtsiːən/", "to get the short end of the stick, to lose out", "Ohne gute Vorbereitung wird das unerfahrene Team im Finale wahrscheinlich den Kürzeren ziehen.", "Without good preparation the inexperienced team will probably lose out in the final.", "Classic B2/C1 idiom."),
    ("ins Schwarze treffen", "verb", "verb", "", "/ɪns ˈʃvaʁtsə ˈtʁɛfn̩/", "to hit the bullseye, to hit the nail on the head", "Mit ihrer präzisen Analyse konnte die Beraterin sofort ins Schwarze treffen.", "With her precise analysis the consultant immediately hit the nail on the head.", "Vivid German idiom (target center = 'das Schwarze')."),
    ("auf die leichte Schulter nehmen", "verb", "verb", "", "/aʊ̯f diː ˈlaɪ̯çtə ˈʃʊltɐ ˈneːmən/", "to take lightly, to underestimate", "Man sollte anhaltende Erschöpfung niemals auf die leichte Schulter nehmen.", "One should never take persistent exhaustion lightly.", "Very common B2 advisory idiom."),
    ("über den Tellerrand schauen", "verb", "verb", "", "/ˈyːbɐ deːn ˈtɛlɐʁant ˈʃaʊ̯ən/", "to think outside the box, to look beyond one's own horizon", "Auslandssemester helfen Studierenden dabei, über den Tellerrand schauen zu lernen.", "Semesters abroad help students learn to look beyond their own horizon.", "Signature German career and academic idiom."),
    ("im Stich lassen", "verb", "verb", "", "/ɪm ʃtɪç ˈlasn̩/", "to let down, to abandon, to leave in the lurch", "Ein verlässlicher Partner wird sein Team in einer schwierigen Phase niemals im Stich lassen.", "A reliable partner will never let their team down during a difficult phase.", "Core B2 verbal idiom."),
    ("außer Acht lassen", "verb", "verb", "", "/ˈaʊ̯sɐ axt ˈlasn̩/", "to disregard, to leave out of account", "Bei diesem Vergleich darf man die langfristigen Wartungskosten nicht außer Acht lassen.", "In this comparison one must not disregard long-term maintenance costs.", "Essential Goethe B2/C1 analytical FVG."),
    ("in Vergessenheit geraten", "verb", "verb", "", "/ɪn fɛɐ̯ˈɡɛsn̩haɪ̯t ɡəˈʁaːtn̩/", "to fall into oblivion, to be forgotten", "Ohne aktive Pflege können alte handwerkliche Traditionen rasch in Vergessenheit geraten.", "Without active care old craft traditions can quickly be forgotten.", "Refined literary and journalistic FVG."),
    ("auf dem Holzweg sein", "verb", "verb", "", "/aʊ̯f deːm ˈhɔltsveːk zaɪ̯n/", "to be on the wrong track, to be mistaken", "Wer glaubt, dass Grammatik im Beruf unwichtig ist, dürfte auf dem Holzweg sein.", "Anyone who thinks grammar doesn't matter at work is probably on the wrong track.", "Classic idiomatic German expression."),
    ("zum Vorschein kommen", "verb", "verb", "", "/tsʊm ˈfoːɐ̯ʃaɪ̯n ˈkɔmən/", "to come to light, to emerge, to appear", "Beim genauen Vergleich der Tabellen wird der Rechenfehler sofort zum Vorschein kommen.", "On closer comparison of the tables the calculation error will immediately come to light.", "Standard formal and narrative FVG."),
    ("in Ordnung bringen", "verb", "verb", "", "/ɪn ˈɔʁdnʊŋ ˈbʁɪŋən/", "to fix, to put right, to sort out", "Wir werden die fehlerhafte Abrechnung noch heute Nachmittag in Ordnung bringen.", "We will sort out the incorrect billing this very afternoon.", "Everyday and workplace verbal collocation."),
    ("aus dem Ruder laufen", "verb", "verb", "", "/aʊ̯s deːm ˈʁuːdɐ ˈlaʊ̯fn̩/", "to get out of hand, to spiral out of control", "Ohne feste Meilensteine können die Projektkosten schnell aus dem Ruder laufen.", "Without firm milestones project costs can quickly get out of hand.", "High-frequency German press and management idiom."),
    ("auf dem neuesten Stand", "adv", "adv", "", "/aʊ̯f deːm ˈnɔɪ̯əstn̩ ʃtant/", "up to date, state of the art", "Dank wöchentlicher Fachartikel bleibt sie in ihrem Arbeitsfeld immer auf dem neuesten Stand.", "Thanks to weekly trade articles she always stays up to date in her field.", "Standard tech and professional phrase."),
    ("in aller Ruhe", "adv", "adv", "", "/ɪn ˈalɐ ˈʁuːə/", "calmly, at leisure, without rushing", "Lies dir den Vertrag am Wochenende in aller Ruhe durch, bevor du unterschreibst.", "Read through the contract calmly over the weekend before you sign.", "Natural everyday and B2 adverbial phrase."),
    ("im Handumdrehen", "adv", "adv", "", "/ɪm ˈhantʔʊmˌdʁeːən/", "in no time, in the blink of an eye", "Mit der richtigen Formel lassen sich tausend Zeilen im Handumdrehen auswerten.", "With the right formula a thousand rows can be analyzed in no time.", "Idiomatic adverbial phrase."),
    ("auf eigene Faust", "adv", "adv", "", "/aʊ̯f ˈaɪ̯ɡənə faʊ̯st/", "on one's own, independently, off one's own bat", "Nach dem Studium erkundete er zwei Monate lang auf eigene Faust Südamerika.", "After university he explored South America independently for two months.", "Vivid everyday B2 idiom."),
    ("unter vier Augen", "adv", "adv", "", "/ˈʊntɐ fiːɐ̯ ˈaʊ̯ɡn̩/", "in private, one-on-one, between just the two of us", "Ein kritisches Feedback sollte man immer respektvoll unter vier Augen besprechen.", "Critical feedback should always be discussed respectfully in private.", "Essential workplace and social idiom."),
    ("von Grund auf", "adv", "adv", "", "/fɔn ɡʁʊnt aʊ̯f/", "from the ground up, completely, thoroughly", "Das historische Theater wurde innerhalb von zwei Jahren von Grund auf saniert.", "The historic theater was renovated from the ground up within two years.", "High-frequency B2/C1 adverbial phrase."),
    ("auf keinen Fall", "adv", "adv", "", "/aʊ̯f ˈkaɪ̯nən fal/", "under no circumstances, definitely not", "Diesen wichtigen Abgabetermin dürfen wir auf keinen Fall verpassen.", "Under no circumstances may we miss this important submission deadline.", "Core emphatic phrase (opposite: 'auf jeden Fall')."),
    ("auf die Beine stellen", "verb", "verb", "", "/aʊ̯f diː ˈbaɪ̯nə ˈʃtɛlən/", "to organize, to pull off, to get off the ground", "Die Studierenden konnten in drei Wochen eine internationale Konferenz auf die Beine stellen.", "The students managed to pull off an international conference in three weeks.", "Energetic B2/C1 organizational idiom."),
])

REPLACEMENT_BANKS["es"].extend([
    ("dar en el clavo", "verb", "verb", "", "/daɾ en el ˈklaβo/", "to hit the nail on the head", "Con ese diagnóstico tan claro, la analista logró dar en el clavo a la primera.", "With such a clear diagnosis the analyst managed to hit the nail on the head on the first try.", "Classic everyday and B2 Spanish idiom."),
    ("estar al alcance", "verb", "verb", "", "/esˈtaɾ al alˈkanθe/", "to be within reach, to be accessible (de)", "Hoy en día la formación de calidad suele estar al alcance de cualquiera con conexión.", "Nowadays quality training is usually within reach of anyone with an internet connection.", "High-frequency essay and journalism verbal phrase."),
    ("poner sobre la mesa", "verb", "verb", "", "/poˈneɾ ˈsoβɾe la ˈmesa/", "to put on the table, to lay out openly", "Durante la reunión conviene poner sobre la mesa todas las cifras sin rodeos.", "During the meeting it is wise to lay out all the figures openly without beating around the bush.", "Standard negotiation and workplace idiom."),
    ("tomar el relevo", "verb", "verb", "", "/toˈmaɾ el reˈleβo/", "to take over, to pick up the baton", "Tras diez años en la dirección, su subdirectora va a tomar el relevo en septiembre.", "After ten years in leadership, her deputy director is going to take over in September.", "Idiomatic workplace and sports collocation."),
    ("salirse con la suya", "verb", "verb", "", "/saˈliɾse kon la ˈsuja/", "to get one's own way", "Aunque la negociación fue tensa, ningún grupo pudo salirse con la suya sin ceder algo.", "Although the negotiation was tense, no group could get its own way without conceding something.", "Expressive B2 reflexive idiom."),
    ("meter la pata", "verb", "verb", "", "/meˈteɾ la ˈpata/", "to put one's foot in it, to slip up, to blunder", "A veces es inevitable meter la pata al hablar un idioma nuevo, y así se aprende.", "Sometimes it is inevitable to slip up when speaking a new language, and that's how you learn.", "Ubiquitous colloquial B2 idiom."),
    ("hacerse ilusiones", "verb", "verb", "", "/aˈθeɾse iluˈsjones/", "to get one's hopes up", "Antes de recibir la oferta escrita, no conviene hacerse ilusiones demasiado pronto.", "Before receiving the written offer, it is best not to get one's hopes up too soon.", "Common reflexive idiom ('no te hagas ilusiones')."),
    ("ir al grano", "verb", "verb", "", "/iɾ al ˈɣɾano/", "to get straight to the point", "Como solo tenemos quince minutos, vamos a ir al grano con los resultados clave.", "Since we only have fifteen minutes, let's get straight to the point with the key results.", "Essential meeting and conversational idiom."),
    ("quedar en nada", "verb", "verb", "", "/keˈðaɾ en ˈnaða/", "to come to nothing, to fizzle out", "Sin un calendario concreto, las buenas intenciones suelen quedar en nada.", "Without a concrete schedule, good intentions usually come to nothing.", "Natural B2/C1 idiom."),
    ("echar por tierra", "verb", "verb", "", "/eˈtʃaɾ poɾ ˈtjera/", "to ruin, to dash, to undo completely", "Un solo error de comunicación puede echar por tierra meses de trabajo conjunto.", "A single communication mistake can undo months of joint work.", "Strong B2/C1 journalistic verbal idiom."),
    ("tener en mente", "verb", "verb", "", "/teˈneɾ em ˈmente/", "to keep in mind, to have in mind", "Es útil tener en mente el perfil del lector al redactar cualquier informe técnico.", "It is useful to keep the reader's profile in mind when drafting any technical report.", "Versatile workplace and everyday collocation."),
    ("perder de vista", "verb", "verb", "", "/peɾˈðeɾ ðe ˈβista/", "to lose sight of", "En medio de los detalles diarios nunca hay que perder de vista el objetivo principal.", "Amid daily details one must never lose sight of the main objective.", "Core analytical idiom."),
    ("estar en manos de", "verb", "verb", "", "/esˈtaɾ em ˈmanoz ðe/", "to be in the hands of, to depend on", "La decisión definitiva va a estar en manos de un comité independiente de evaluación.", "The final decision will be in the hands of an independent evaluation committee.", "Standard news and business phrase."),
    ("llevar la contraria", "verb", "verb", "", "/ʎeˈβaɾ la konˈtɾaɾja/", "to contradict, to argue just for the sake of opposing", "No discuto por llevar la contraria, sino para contrastar mejor los argumentos.", "I'm not arguing just to be contrary, but to compare the arguments better.", "Everyday Spanish social idiom."),
    ("dar la talla", "verb", "verb", "", "/daɾ la ˈtaʎa/", "to measure up, to rise to the standard", "Con una preparación disciplinada el equipo demostrará que puede dar la talla en la final.", "With disciplined preparation the team will show it can measure up in the final.", "High-frequency B2/C1 idiom."),
    ("a toda costa", "adv", "adv", "", "/a ˈtoða ˈkosta/", "at all costs, by any means", "La compañía quiso evitar a toda costa cualquier retraso en la entrega hospitalaria.", "The company wanted to avoid any delay in the hospital delivery at all costs.", "Emphatic adverbial phrase."),
    ("de cabo a rabo", "adv", "adv", "", "/de ˈkaβo a ˈraβo/", "from start to finish, from cover to cover", "Revisamos el expediente de cabo a rabo antes de enviarlo al comité académico.", "We checked the file from start to finish before sending it to the academic committee.", "Colorful idiomatic adverbial phrase."),
    ("a rajatabla", "adv", "adv", "", "/a raxaˈtaβla/", "strictly, to the letter, without exception", "En el laboratorio se cumplen a rajatabla todas las normas de seguridad.", "In the laboratory all safety rules are followed strictly to the letter.", "Expressive B2/C1 adverbial idiom."),
    ("de buenas a primeras", "adv", "adv", "", "/de ˈβwenas a pɾiˈmeɾas/", "all of a sudden, out of the blue, just like that", "No se puede cambiar un proceso crítico de buenas a primeras sin avisar al equipo.", "You cannot change a critical process out of the blue without notifying the team.", "Natural conversational & B2 idiom."),
    ("en tela de juicio", "adv", "adv", "", "/en ˈtela ðe ˈxwiθjo/", "into question, under doubt (poner en tela de juicio)", "Las contradicciones del informe pusieron en tela de juicio la metodología empleada.", "The report's contradictions called the methodology used into question.", "Signature DELE B2/C1 academic/press idiom."),
    ("con pelos y señales", "adv", "adv", "", "/kom ˈpelos i seˈɲales/", "in full detail, down to the smallest detail", "El testigo describió el accidente con pelos y señales ante los investigadores.", "The witness described the accident in full detail to the investigators.", "Classic Spanish descriptive idiom."),
    ("al pie del cañón", "adv", "adv", "", "/al ˈpje ðel kaˈɲon/", "at one's post, tirelessly on the job", "Incluso en las semanas más exigentes del cierre fiscal siguió al pie del cañón.", "Even during the most demanding weeks of fiscal close she stayed tirelessly at her post.", "Expressive workplace idiom."),
    ("en resumidas cuentas", "adv", "adv", "", "/en resuˈmiðas ˈkwentas/", "in short, to sum up, in a nutshell", "En resumidas cuentas, la inversión inicial se recupera en menos de tres años.", "In short, the initial investment pays back in under three years.", "Polished DELE B2/C1 concluding marker."),
])


def clean_b2_singles():
    for lang in ("fr", "de", "es"):
        other_words = set()
        for lv in ("a1", "a2", "b1", "c1", "c2"):
            for c in json.loads((DECKS / lang / f"{lv}.json").read_text(encoding="utf-8")):
                other_words.add(norm_w(c.get("word")))

        b2_path = DECKS / lang / "b2.json"
        cards = json.loads(b2_path.read_text(encoding="utf-8"))
        assert len(cards) == 2400, f"{lang}/b2 length != 2400"

        junk_set = set(JUNK_IDS[lang])
        fixes = FIXES[lang]
        assert not (junk_set & set(fixes.keys())), f"Overlap between JUNK_IDS and FIXES in {lang}"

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
            raise RuntimeError(f"Not enough unique replacements for {lang}/b2: need {len(junk_set)}, have {len(repl_queue)}")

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
                c["meaning"] = meaning
                c["example"] = ex
                c["exampleEn"] = ex_en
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
                    "id": cid, "lang": lang, "level": "B2",
                    "word": word, "pos": pos, "gender": gender, "article": article,
                    "ipa": ipa, "meaning": meaning, "example": ex, "exampleEn": ex_en, "explanation": expl,
                }
                replaced_cnt += 1

        b2_path.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(
            f"[OK] Cleaned decks/{lang}/b2.json: fixed_in_place={fixed_cnt}, "
            f"replaced_junk={replaced_cnt} (surplus unique bank={len(repl_queue) - replaced_cnt})"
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
    print("\n=== POST-15B INTEGRITY & B2 BOILERPLATE STATUS ===")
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
                    if is_boiler(c.get("example", "")):
                        rem_b2_boiler += 1
                        w = str(c.get("word") or "")
                        if "-" not in w and " " not in w:
                            rem_b2_single += 1
            for c in cards:
                nw = norm_w(c.get("word"))
                assert nw not in seen, f"CROSS-LEVEL DUPLICATE in {lang}/{lv}: {c['word']} ({c['id']})"
                seen.add(nw)
        assert rem_b2_single == 0, f"{lang.upper()} B2 still has {rem_b2_single} single-word boilerplate cards!"
        print(
            f"[PASS] {lang.upper()} A1-C2: 0 duplicates ({len(seen):,} cards) | B2: 0 ID shifts, "
            f"0 single-word boilerplate! (remaining compound boilerplate={rem_b2_boiler})"
        )

    fr_b2 = json.loads((DECKS / "fr" / "b2.json").read_text(encoding="utf-8"))
    de_b2 = json.loads((DECKS / "de" / "b2.json").read_text(encoding="utf-8"))
    es_b2 = json.loads((DECKS / "es" / "b2.json").read_text(encoding="utf-8"))
    assert "fed up" in next(c for c in fr_b2 if c["id"] == "fr-b2-0998")["meaning"], "fr marre fix failed"
    assert next(c for c in fr_b2 if c["id"] == "fr-b2-1126")["word"] != "ed", "fr ed not replaced"
    assert next(c for c in de_b2 if c["id"] == "de-b2-0894")["word"] != "Kacke", "de Kacke not replaced"
    assert next(c for c in de_b2 if c["id"] == "de-b2-0237")["word"] != "Opel", "de Opel not replaced"
    assert next(c for c in de_b2 if c["id"] == "de-b2-1458")["word"] != "Maas", "de Maas not replaced"
    assert next(c for c in es_b2 if c["id"] == "es-b2-0947")["meaning"] == "wolf", "es lobo fix failed"
    assert "gulf" in next(c for c in es_b2 if c["id"] == "es-b2-1032")["meaning"], "es golfo fix failed"
    assert "review" in next(c for c in es_b2 if c["id"] == "es-b2-1474")["meaning"], "es reseña fix failed"
    assert next(c for c in es_b2 if c["id"] == "es-b2-1088")["word"] != "boy", "es boy not replaced"

    res = subprocess.run(["node", "--check", str(SW_JS)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(res.stderr)
    print(f"[PASS] node --check sw.js ({CACHE_TAG})")


def main():
    clean_b2_singles()
    bump_caches()
    audit_all()
    print(f"\n=== BATCH 15B COMPLETE — 0 SINGLE-WORD B2 BOILERPLATE ACROSS FR, DE & ES ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()