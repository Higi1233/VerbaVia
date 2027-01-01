#!/usr/bin/env python3
r"""
VerbaVia Batch 14A: Grammar Pro Studio, Per-Lesson Rule Scrollers, 135-Rule Top Ticker
& Complete 16-Lesson French A1-C2 Curriculum (lazy-loaded per language, 100% SW-offline safe)
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
LAZY_JS = ROOT / "js" / "lazy-loader.js"
CORE_JS = ROOT / "js" / "app-core.js"
APP_CSS = ROOT / "css" / "app.css"
GRAM_PRO_JS = ROOT / "js" / "grammar-pro.js"
GRAM_FR_JS = ROOT / "js" / "grammar-data-fr.js"
INDEX_HTML = ROOT / "index.html"
SW_JS = ROOT / "sw.js"
CACHE_TAG = "20261231b14a"


EXPANDED_TICKER_JS = r'''
  /* -------------------------------------------------------------------------
   * BATCH 14A: Expanded A1-C2 Global Rule Ticker (45 FR / 45 DE / 45 ES = 135)
   * ------------------------------------------------------------------------- */
  VV.RULE_TICKER = {
    fr: [
      "FR A1 GENDER: Nouns ending in -tion, -sion, -té, -ure, -ance, -ence are >95% feminine (la nation, la liberté).",
      "FR A1 GENDER: Nouns ending in -age, -ment, -eau, -isme, -phone, -scope are almost always masculine (le voyage, le moment) — watch exceptions: la page, la plage, l'image, la cage.",
      "FR A1 PARTITIVE: After negation (ne...pas), un / une / du / de la / des collapse to bare 'de' (Je n'ai pas de temps) — EXCEPT after être (Ce n'est pas un problème).",
      "FR A1 CONTRACTIONS: à + le = au, à + les = aux, de + le = du, de + les = des — NEVER write 'à le' or 'de les'.",
      "FR A1 C'EST vs IL EST: Use c'est + article/noun (C'est un bon livre) or general comment; use il/elle est + bare adjective or profession (Il est médecin).",
      "FR A1 BAGS ADJECTIVES: Beauty, Age, Goodness, Size adjectives go BEFORE the noun (un beau vieux grand livre); most others follow.",
      "FR A1 SI RESPONSE: Answer a negative question affirmatively with 'Si !' instead of 'Oui' (Tu ne viens pas ? — Si, je viens !).",
      "FR A1 VERB TRAP: 'Attendre' already means 'to wait FOR' — never add 'pour' (J'attends le bus).",
      "FR A1 VERB TRAP: 'Écouter' (listen to), 'regarder' (look at), 'chercher' (look for), 'payer' (pay for) take direct objects with NO preposition.",
      "FR A2 PASSÉ COMPOSÉ: Use être with all reflexive verbs + DR MRS VANDERTRAMP motion verbs; the past participle agrees with the subject (Elle est partie).",
      "FR A2 COD AGREEMENT: With avoir, the past participle agrees ONLY when a direct object precedes the verb (La lettre que j'ai écrite).",
      "FR A2 IMPARFAIT STEM: Take the nous present stem + -ais/-ais/-ait/-ions/-iez/-aient — only ONE irregular stem in all of French: être -> ét-.",
      "FR A2 IMPARFAIT vs PC: Imparfait sets the scene, habit, or ongoing action; Passé composé delivers the sudden interrupting event.",
      "FR A2 PRONOUN ORDER: Pre-verb order is always me/te/se/nous/vous -> le/la/les -> lui/leur -> y -> en (Je le lui en ai donné).",
      "FR A2 Y vs EN: 'y' replaces à + thing/place (J'y vais / J'y pense); 'en' replaces de + thing, partitives, or quantities (J'en veux trois).",
      "FR A2 SAVOIR vs CONNAÎTRE: Savoir = facts, clauses (que/où), learned skills (+ inf.); Connaître = people, places, familiarity with nouns.",
      "FR A2 DEPUIS / PENDANT / POUR: Depuis = ongoing since past; Pendant = completed duration; Pour = planned future duration (Je pars pour deux semaines).",
      "FR A2 AN vs ANNÉE: Use 'an' for ages & counted units (vingt ans, par an); use 'année' with adjectives or 'toute l'année'.",
      "FR A2 BON vs BIEN: Bon/bonne (comp. meilleur) is an adjective for nouns; Bien (comp. mieux) is an adverb for verbs/adjectives.",
      "FR A2 FALSE FRIEND: 'Actuellement' means CURRENTLY, never 'actually' (en fait); 'éventuellement' means POSSIBLY.",
      "FR A2 FALSE FRIEND: 'Passer un examen' = to TAKE an exam; 'réussir un examen' = to PASS an exam.",
      "FR A2 COUNTRIES: Feminine countries & vowel-start countries take 'en' (en France, en Iran); masculine consonant countries take 'au' (au Japon, au Canada).",
      "FR B1 FUTURE AFTER TIME: Always use Futur Simple (never present) after quand, lorsque, dès que, aussitôt que for future events (Dès que tu arriveras...).",
      "FR B1 RELATIVES: 'Qui' = subject (verb right after); 'Que' = direct object (subject right after); 'Dont' replaces 'de + noun' (le livre dont je parle).",
      "FR B1 CE QUI / CE QUE / CE DONT: Add 'ce' when there is no specific noun antecedent ('what / that which': Je sais ce dont tu as besoin).",
      "FR B1 SI-CLAUSES: Never put future or conditional directly after hypothetical 'si' — Si + Présent -> Futur; Si + Imparfait -> Cond. présent; Si + PQP -> Cond. passé.",
      "FR B1 SUBJUNCTIVE TRIGGERS: Will, emotion, doubt, necessity (il faut que, je veux que, je suis ravi que, je doute que) trigger the Subjonctif.",
      "FR B1 SUBJUNCTIVE CONJUNCTIONS: Bien que, quoique, pour que, afin que, avant que, sans que, à moins que, jusqu'à ce que ALWAYS take the Subjonctif.",
      "FR B1 ESPÉRER TRAP: 'Espérer que' takes the INDICATIVE in affirmative sentences (J'espère qu'il viendra), NOT the subjunctive!",
      "FR B1 APRÈS QUE TRAP: Formally, 'avant que' takes the Subjunctive, while 'après que' takes the Indicative (après qu'il est parti).",
      "FR B1 PENSER / CROIRE: Affirmative takes Indicative (Je pense qu'il a raison); negative/inverted question triggers Subjunctive (Je ne pense pas qu'il ait raison).",
      "FR B1 SAME-SUBJECT RULE: When both clauses share the same subject, replace 'que + subjunctive' with an infinitive (Je veux partir, pour réussir, avant de sortir).",
      "FR B2 NE EXPLÉTIF: Formal French inserts a non-negative 'ne' after avant que, à moins que, de peur que, plus...que (avant qu'il ne parte).",
      "FR B2 REPORTED SPEECH: After a past reporting verb (Il a dit que...), Présent -> Imparfait, PC -> Plus-que-parfait, Futur -> Conditionnel présent.",
      "FR B2 CAUSATIVE FAIRE: 'Faire + infinitive' means to have something done (Je fais réparer ma voiture; Je me suis fait couper les cheveux).",
      "FR B2 PASSIVE ALTERNATIVE: Prefer 'on' or reflexive passive over awkward heavy passives (Ça se vend bien; On m'a dit que...).",
      "FR B2 MALGRÉ vs BIEN QUE: 'Malgré' & 'en dépit de' take a NOUN (malgré la pluie); 'bien que' takes a CLAUSE + subjunctive (bien qu'il pleuve).",
      "FR B2 GRÂCE À vs À CAUSE DE: 'Grâce à' introduces positive causes; 'à cause de' introduces negative causes.",
      "FR B2 DONT WORD ORDER: Never add 'en' or 'son/sa' redundantly after 'dont' — keep normal S+V+O order (l'auteur dont j'admire le style).",
      "FR C1 GÉRONDIF: 'En + participe présent' expresses simultaneous action, means, or condition — ONLY when both clauses share the same subject.",
      "FR C1 PARTICIPE vs ADJECTIF VERBAL: Participle is invariable (des arguments convainquant le jury); verbal adjective agrees & may shift spelling (des preuves convaincantes).",
      "FR C1 CONCESSION: 'Tout + adj. + que' takes indicative; 'si / quelque + adj. + que' takes subjunctive (Si difficile que ce soit...).",
      "FR C1 STYLISTIC INVERSION: Starting a sentence with aussi (therefore), peut-être, à peine, sans doute, encore triggers subject-verb inversion (Aussi avons-nous décidé...).",
      "FR C1 PASSÉ SIMPLE: Literary past in novels, history & press — learn 3rd-person forms (il fut, il eut, il fit, il vint, ils parlèrent) for reading fluency.",
      "FR C2 NE LITTÉRAIRE: With cesser, oser, pouvoir, savoir, formal prose can drop 'pas' (Je ne saurais dire; Il n'ose répondre)."
    ],
    de: [
      "DE A1 V2 RULE: In every main statement, the conjugated verb MUST occupy Position 2 — only ONE element (subject, time, or full clause) may precede it.",
      "DE A1 POSITION 0: Coordinating conjunctions 'aber, denn, und, oder, sondern' occupy Position 0 and never alter V2 word order.",
      "DE A1 GENDER ENDINGS: -ung, -heit, -keit, -schaft, -tät, -ion, -ik, -ei are ALWAYS feminine (die); -chen, -lein, -ment, -um are ALWAYS neuter (das).",
      "DE A1 GENDER ENDINGS: Days, months, seasons, weather, car brands, and nouns in -ling, -ismus, -ig, -or are masculine (der).",
      "DE A1 ACCUSATIVE SHIFT: Only MASCULINE singular changes from Nominative to Accusative (der -> den, ein -> einen); die, das & plural stay identical.",
      "DE A1 DATIVE PLURAL: Every plural noun in the Dative adds '-n' unless it already ends in -n or -s (mit den Kindern, aus den Häusern).",
      "DE A1 SATZKLAMMER: Modals, Perfekt auxiliaries & future 'werden' hold Position 2 while the infinitive or participle locks at the very end.",
      "DE A1 TE-KA-MO-LO: Standard middle-field adverb order is Temporal -> Kausal -> Modal -> Lokal (Ich fahre heute wegen des Regens schnell nach Hause).",
      "DE A1 NICHT vs KEIN: Negate indefinite/bare nouns with 'kein' (Ich habe keine Zeit); negate verbs, adjectives & definite nouns with 'nicht'.",
      "DE A1 SEPARABLE VERBS: Stressed prefixes (an-, auf-, ein-, mit-, vor-, zu-) split to the end in main clauses, but stay joined in subordinate clauses & infinitives.",
      "DE A1 INSEPARABLE PREFIXES: 'be-, emp-, ent-, er-, ge-, miss-, ver-, zer-' NEVER detach and NEVER take 'ge-' in the past participle (verstanden, bezahlt).",
      "DE A2 AKKUSATIV PREPS: 'durch, für, gegen, ohne, um, bis, entlang' ALWAYS govern the Accusative case.",
      "DE A2 DATIV PREPS: 'aus, außer, bei, gegenüber, mit, nach, seit, von, zu' ALWAYS govern the Dative case.",
      "DE A2 WECHSELPRÄPOSITIONEN: 'an, auf, hinter, in, neben, über, unter, vor, zwischen' take DATIVE for static location (Wo?) and ACCUSATIVE for direction (Wohin?).",
      "DE A2 PERFEKT SEIN: Use 'sein' in Perfekt for change of location (gehen, fahren), change of state (einschlafen, wachsen), plus sein, bleiben & passieren.",
      "DE A2 VERB-FINAL: Subordinate conjunctions (weil, dass, ob, wenn, als, obwohl, damit, bevor, nachdem) push the conjugated verb to the VERY END.",
      "DE A2 ALS vs WENN: Use 'als' for ONE completed event in the past (Als ich jung war); use 'wenn' for present/future or repeated past habits (immer wenn).",
      "DE A2 MODALS TRAP: 'Ich muss nicht' means 'I don't have to'; 'I must not' is ALWAYS 'Ich darf nicht'!",
      "DE A2 ES GIBT: 'Es gibt' (there is / there are) ALWAYS takes the Accusative case (Hier gibt es einen guten Bäcker).",
      "DE A2 N-DECLENSION: Masculine weak nouns (der Student, der Kunde, der Mensch, der Name) add -(e)n in Akkusativ, Dativ & Genitiv singular.",
      "DE A2 FALSE FRIEND: 'Bekommen' means TO RECEIVE/GET, never 'to become' (werden); 'aktuell' means CURRENT, not actual.",
      "DE B1 ADJECTIVE RULE: After der/die/das, endings are mostly -e (Nom sg & Akk fem/neut) or -en (everything else); without an article, the adjective carries the article's ending.",
      "DE B1 DATIVE VERBS: 'helfen, danken, gefallen, gehören, glauben, folgen, gratulieren, passen, schmecken, vertrauen' ALWAYS govern the Dative.",
      "DE B1 PRONOUN ORDER: If both objects are nouns -> Dative before Accusative; if Accusative is a pronoun -> Accusative before Dative (Ich gebe es ihm).",
      "DE B1 REFLEXIVE CASE: Reflexive pronoun is Accusative by default (Ich wasche mich), but shifts to Dative when a second direct object appears (Ich wasche mir die Hände).",
      "DE B1 DA- / WO- COMPOUNDS: Refer to THINGS after prepositions with da(r)+prep (Ich freue mich darauf), NEVER 'auf es'; use prep+pronoun for PEOPLE (auf ihn).",
      "DE B1 FREUEN AUF vs ÜBER: 'sich freuen auf + Akk' = look forward to a future event; 'sich freuen über + Akk' = be happy about a present/past event.",
      "DE B1 UM...ZU vs DAMIT: Use 'um...zu + Inf.' when both clauses share the SAME subject; switch to 'damit' (verb-final) when subjects differ.",
      "DE B1 RELATIVE PRONOUNS: Match gender/number to the antecedent, and CASE to its role inside the relative clause; Genitive uses 'dessen/deren', Dative plural uses 'denen'.",
      "DE B1 GENITIVE PREPS: 'trotz, während, wegen, (an)statt, innerhalb, außerhalb, aufgrund' govern the Genitive (während des Meetings).",
      "DE B1 ZU + SEPARABLE: In infinitive clauses, 'zu' wedges inside separable verbs (einzukaufen, anzufangen); omit 'zu' after modals, lassen, gehen, sehen, hören.",
      "DE B1 NACHDEM SEQUENCE: 'Nachdem' requires anterior tense: Perfekt -> Präsens, Plusquamperfekt -> Präteritum (Nachdem er gegessen hatte, ging er los).",
      "DE B2 KONJUNKTIV II: Prefer real stems for 'wäre, hätte, könnte, müsste, dürfte, sollte, ginge, käme'; use 'würde + Inf.' for regular & obscure verbs.",
      "DE B2 PAST UNREAL: 'hätte / wäre + Partizip II' expresses counterfactual past (Wenn ich mehr Zeit gehabt hätte, wäre ich länger geblieben).",
      "DE B2 VORGANGSPASSIV: 'werden + Partizip II' describes the action/process (Das Haus wird gebaut); agent uses 'von + Dat' (person) or 'durch + Akk' (means).",
      "DE B2 ZUSTANDSPASSIV: 'sein + Partizip II' describes the resulting state (Das Geschäft ist seit 18 Uhr geschlossen).",
      "DE B2 DOUBLE CONNECTORS: 'je + comparative..., desto/umso + comparative...' — 'je' clause is verb-final, 'desto' clause puts verb immediately after the comparative.",
      "DE B2 VERB-COMMA-VERB: When a subordinate clause sits in Position 1, the main clause starts immediately with its conjugated verb (Weil es regnet, bleiben wir hier).",
      "DE B2 NICHT NUR...SONDERN AUCH: Pairs two positive points; 'weder...noch' negates both; 'zwar...aber' concedes before contrasting.",
      "DE C1 PARTIZIPIALATTRIBUT: Partizip I (-end) = active ongoing (der lesende Student); Partizip II = passive completed (der gestern geschriebene Brief).",
      "DE C1 NOMINALSTIL: Academic/TestDaF writing converts subordinate clauses into prepositional noun phrases (Weil die Kosten stiegen -> Aufgrund der steigenden Kosten).",
      "DE C1 KONJUNKTIV I: Used in news & academic reports for indirect speech (Er sagte, er habe keine Zeit); switch to Konjunktiv II if Konj. I matches Indicative.",
      "DE C1 SUBJECTIVE MODALS: 'Er muss es vergessen haben' (must have, ~95% sure); 'Er dürfte krank sein' (probably); 'Er soll reich sein' (is said to be); 'Er will es gesehen haben' (claims to have).",
      "DE C1 FUNKTIONSVERBGEFÜGE: Formal prose pairs fixed nouns + verbs: eine Entscheidung treffen, Kritik üben an, zur Verfügung stehen, in Kauf nehmen.",
      "DE C2 MODAL PARTICLES: 'doch' (shared knowledge/impatience), 'mal' (softener), 'halt/eben' (resignation), 'ja' (surprise/consensus), 'wohl' (assumption) are unstressed & mid-clause."
    ],
    es: [
      "ES A1 GENDER TRAPS: Greek-origin words in -ma, -pa, -ta are MASCULINE (el problema, el sistema, el tema, el mapa, el planeta); la mano, la foto & la moto are feminine.",
      "ES A1 STRESSED A- RULE: Feminine singular nouns starting with stressed 'a-' take 'el/un' to avoid hiatus, yet stay feminine (el agua fría, el área metropolitana, las aguas).",
      "ES A1 SER vs ESTAR: Use SER for identity, origin, profession, material, time & event locations (La fiesta es aquí); use ESTAR for states, emotions & physical locations.",
      "ES A1 MEANING SHIFTS: 'ser listo' (clever) vs 'estar listo' (ready); 'ser aburrido' (boring) vs 'estar aburrido' (bored); 'ser rico' (wealthy) vs 'estar rico' (delicious).",
      "ES A1 HAY vs ESTÁ: 'Hay' introduces unspecified existence (Hay un café cerca); 'está(n)' locates specific definite nouns (El café está en la esquina).",
      "ES A1 PERSONAL A: Always insert 'a' before a specific human (or pet) direct object (Veo a María; Busco a un médico que conozco) — omit after 'tener'.",
      "ES A1 GUSTAR VERBS: Gustar, encantar, importar, doler, faltar & parecer agree with the THING liked (Me gustan los libros; Nos hace falta tiempo).",
      "ES A1 SABER vs CONOCER: Saber = facts, clauses & how to do (+ inf.); Conocer = people, places & familiarity with works (¿Conoces Madrid?).",
      "ES A1 CONTRACTIONS: Spanish has ONLY two mandatory contractions: a + el = al, de + el = del (Voy al banco; Vengo del parque).",
      "ES A1 APOCOPATION: 'bueno, malo, alguno, ninguno, primero, tercero' drop -o before masculine singular nouns (un buen día, el primer paso); 'grande -> gran' before any singular noun.",
      "ES A2 PRETÉRITO vs IMPERFECTO: Indefinido = completed actions & plot events (Llegó, comió y salió); Imperfecto = background, age, clock time & repeated habits.",
      "ES A2 PRETERITE MEANING SHIFTS: 'supe' (I found out), 'conocí' (I met), 'pude' (I managed to), 'no quise' (I refused) — vs. ongoing states in Imperfecto.",
      "ES A2 IRREGULAR PRETERITES: Tener (tuv-), estar (estuv-), poder (pud-), poner (pus-), saber (sup-), hacer (hic-), venir (vin-), decir (dij-) take -e/-iste/-o/-imos/-isteis/-ieron with NO accents.",
      "ES A2 PRONOUN ORDER: Always Reflexive -> Indirect -> Direct (RID); when 'le/les' meets 'lo/la/los/las', change 'le/les' to 'se' (Se lo dije ayer).",
      "ES A2 PRONOUN ATTACHMENT: Attach pronouns to infinitives, gerunds & affirmative commands (dímelo, estudiándolo); place BEFORE conjugated verbs & negative commands (no me lo digas).",
      "ES A2 DOUBLE NEGATION: Negative words after the verb REQUIRE 'no' before the verb (No veo a nadie; No tengo nada); before the verb, omit 'no' (Nadie vino).",
      "ES A2 POR vs PARA: PARA = destination, recipient, deadline, purpose (+ inf.), opinion; POR = cause/reason, exchange/price, duration, through/along, means, passive agent.",
      "ES A2 HACER + TIME: 'Hace + time + que + present' = ongoing duration (Hace dos años que vivo aquí); with preterite = 'ago' (Llegué hace dos horas).",
      "ES A2 FALSE FRIENDS: 'Embarazada' = pregnant (NOT embarrassed = avergonzado); 'éxito' = success (NOT exit); 'actualmente' = currently; 'noticia' = news.",
      "ES A2 PEDIR vs PREGUNTAR: 'Pedir' = ask for/request an object or favor; 'Preguntar' = ask a question.",
      "ES B1 FUTURE CONJECTURE: Spanish uses Futur simple for present probability (¿Dónde estará Juan? = Where could Juan be?) and Conditional for past probability (Serían las diez).",
      "ES B1 IMPERATIVES: Irregular tú affirmative commands: ven, di, sal, haz, ten, ve, pon, sé; ALL negative commands use the Present Subjunctive (no vengas, no digas).",
      "ES B1 SUBJUNCTIVE FORMATION: Take yo-present stem and swap endings (-ar -> -e/-es/-e/-emos/-éis/-en; -er/-ir -> -a/-as/-a/-amos/-áis/-an); DISHES irregulars: dé, esté, haya, sea, sepa, vaya.",
      "ES B1 SUBJUNCTIVE NOUN CLAUSES: Wishes, recommendations, emotions, doubts & impersonal judgments trigger Subjunctive when subjects change (Quiero que vengas vs. Quiero venir).",
      "ES B1 FUTURE TIME CLAUSES: 'Cuando, hasta que, en cuanto, tan pronto como, después de que' take SUBJUNCTIVE for future/uncompleted events (Llámame cuando llegues).",
      "ES B1 CREER / PENSAR: Affirmative takes Indicative (Creo que tiene razón); negative triggers Subjunctive (No creo que tenga razón).",
      "ES B1 SUBJUNCTIVE CONJUNCTIONS: 'Para que, sin que, antes de que, con tal de que, a menos que, en caso de que' ALWAYS require the Subjunctive (ESCAPA).",
      "ES B1 NEUTER LO: 'Lo + masculine singular adjective' turns qualities into abstract nouns (lo importante, lo mejor, lo difícil).",
      "ES B1 PERO vs SINO: Use 'pero' to add contrast; use 'sino' ('but rather') after a negation that directly replaces the first item (No es caro, sino barato; sino que + verb).",
      "ES B1 LLEVAR + GERUNDIO: Expresses how long an action has been ongoing (Llevo tres meses estudiando alemán) — never use 'desde hace' inside 'llevar'.",
      "ES B2 IMPERFECT SUBJUNCTIVE: Drop '-ron' from 3rd-plural preterite (tuvieron -> tuvie-) and add -ra/-ras/-ra/-ramos/-rais/-ran (or -se); accent the nosotros form (tuviéramos).",
      "ES B2 SI-CLAUSES: Never use present subjunctive after 'si'! Si + Pres -> Fut; Si + Imp. Subj. -> Condicional; Si + Pluscuamp. Subj. -> Cond. Compuesto / Pluscuamp. Subj.",
      "ES B2 COMO SI: 'Como si' (as if) ALWAYS triggers the Imperfect or Pluperfect Subjunctive, regardless of main-clause tense (Habla como si supiera todo).",
      "ES B2 ACCIDENTAL SE: 'Se + IOP + verb' removes blame for accidents (Se me olvidaron las llaves; Se le rompió el móvil).",
      "ES B2 PASSIVE SE: 'Se + 3rd-person verb' agrees with the noun (Se vende piso / Se venden pisos) and sounds far more natural than 'ser + participle'.",
      "ES B2 SER vs ESTAR + PARTICIPLE: 'Ser + p.p.' describes the action (La puerta fue cerrada por el guardia); 'Estar + p.p.' describes the state (La puerta está cerrada).",
      "ES B2 ACABAR DE / VOLVER A / DEJAR DE: 'Acabar de + inf.' = just did; 'volver a + inf.' = do again; 'dejar de + inf.' = quit/stop doing.",
      "ES B2 RELATIVES WITH SUBJUNCTIVE: Use Indicative for a known existing antecedent (Busco al traductor que habla ruso); Subjunctive for an unknown/desired one (Busco un traductor que hable ruso).",
      "ES C1 AUNQUE NUANCE: 'Aunque + Indicative' states a known fact (Aunque llueve, salgo); 'Aunque + Subjunctive' states a hypothetical or dismissed fact (Aunque llueva, saldré).",
      "ES C1 POR MÁS QUE / POR MUCHO QUE: Expresses strong concession ('no matter how much'): Por mucho que insistas, no cambiaré de opinión.",
      "ES C1 DEBER vs DEBER DE: 'Deber + inf.' = moral/legal obligation (Debes estudiar); 'deber de + inf.' = strong deduction/probability (Debe de estar en casa).",
      "ES C1 CUYO AGREEMENT: Relative possessive 'cuyo/cuya/cuyos/cuyas' agrees with the OWNED noun, never the owner (la autora cuyas novelas admiro).",
      "ES C1 REDUPLICATIVE SUBJUNCTIVE: 'Diga lo que diga', 'pase lo que pase', 'cueste lo que cueste' = whatever happens / no matter what.",
      "ES C2 ESTILO INDIRECTO: Past reporting verbs backshift Present -> Imperfect, Indefinido/Perfecto -> Pluscuamperfecto, Future -> Conditional, Pres. Subj. -> Imp. Subj.",
      "ES C2 DEQUEÍSMO / QUEÍSMO: Keep 'de' ONLY when the verb/noun requires it ('darse cuenta de que', 'estar seguro de que'); NEVER add 'de' after 'pensar que', 'creer que', 'decir que'."
    ]
  };
'''


GRAMMAR_PRO_CODE = r'''/* VerbaVia Batch 14A: Interactive CEFR A1-C2 Grammar Studio & Per-Lesson Seamless Rule Scrollers */
(function () {
  const VV = (window.VV = window.VV || {});
  if (VV.grammarPro && VV.grammarPro._v14a) return;

  function esc(s) {
    return typeof VV.escapeHtml === 'function'
      ? VV.escapeHtml(s)
      : String(s == null ? '' : s)
          .replace(/&/g, '&amp;')
          .replace(/</g, '&lt;')
          .replace(/>/g, '&gt;')
          .replace(/"/g, '&quot;');
  }

  function levelGroup(lv) {
    const u = String(lv || 'A1').toUpperCase();
    if (u.startsWith('C')) return 'C1-C2';
    if (u.startsWith('B2')) return 'B2';
    if (u.startsWith('B1')) return 'B1';
    if (u.startsWith('A2')) return 'A2';
    return 'A1';
  }

  function levelBadgeCls(lv) {
    const u = String(lv || 'A1').toUpperCase();
    if (u.startsWith('A1')) return 'bg-emerald-500/15 text-emerald-500 border-emerald-500/35';
    if (u.startsWith('A2')) return 'bg-teal-500/15 text-teal-400 border-teal-500/35';
    if (u.startsWith('B1')) return 'bg-sky-500/15 text-sky-400 border-sky-500/35';
    if (u.startsWith('B2')) return 'bg-indigo-500/15 text-indigo-400 border-indigo-500/35';
    return 'bg-amber-500/15 text-amber-500 border-amber-500/35';
  }

  function shuffleArr(arr) {
    const out = (arr || []).slice();
    for (let i = out.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      const tmp = out[i]; out[i] = out[j]; out[j] = tmp;
    }
    return out;
  }

  function prefersReducedMotion() {
    try {
      return typeof window !== 'undefined' && typeof window.matchMedia === 'function'
        && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    } catch (_e) { return false; }
  }

  // Fallback adapter: converts legacy VV.GRAMMAR_DATA[lang].modules into Grammar Pro lesson objects
  function adaptLegacyLessons(lang) {
    const legacy = VV.GRAMMAR_DATA && VV.GRAMMAR_DATA[lang];
    const mods = (legacy && Array.isArray(legacy.modules)) ? legacy.modules : [];
    const ticker = (VV.RULE_TICKER && VV.RULE_TICKER[lang]) || [];
    return mods.map((m, idx) => {
      const rules = (m.rows || []).map((r) => ({
        tag: m.title.split(' ')[0] || 'Rule',
        rule: `${r[0] || ''}: ${r[1] || ''}`,
        ex: r[2] || r[1] || '',
        en: r[3] || ''
      }));
      if (idx === 0 && ticker.length) {
        ticker.slice(0, 12).forEach((t) => {
          const parts = t.split(':');
          rules.push({ tag: (parts[0] || 'Rule').trim(), rule: parts.slice(1).join(':').trim() || t, ex: '', en: '' });
        });
      }
      return {
        id: m.id || `${lang}-legacy-${idx}`,
        level: idx === 0 ? 'A1' : (idx === 1 ? 'A2' : 'B1'),
        category: 'Core Structure',
        title: m.title,
        summary: m.summary,
        rules,
        headers: m.headers || [],
        rows: m.rows || [],
        traps: [],
        checks: []
      };
    });
  }

  VV.grammarPro = {
    _v14a: true,
    levelFilter: 'ALL',
    query: '',
    ipaOpen: false,
    globalAutoScroll: !prefersReducedMotion(),
    _pausedById: {},
    _expandedById: {},
    _shuffledOrder: {},
    _quizState: {},
    _rafId: null,
    _scrollBoxes: [],
    _lastTickMs: 0,

    getLessons(lang) {
      const l = String(lang || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
      const pro = VV.GRAMMAR_PRO_DATA && VV.GRAMMAR_PRO_DATA[l];
      if (pro && Array.isArray(pro.lessons) && pro.lessons.length) return pro.lessons;
      return adaptLegacyLessons(l);
    },

    getMetaTitle(lang) {
      const l = String(lang || 'fr').toLowerCase();
      const pro = VV.GRAMMAR_PRO_DATA && VV.GRAMMAR_PRO_DATA[l];
      if (pro && pro.title) return pro.title;
      const leg = VV.GRAMMAR_DATA && VV.GRAMMAR_DATA[l];
      if (leg && leg.title) return leg.title;
      const m = VV.LANG_META && VV.LANG_META[l];
      return `${(m && m.name) || l.toUpperCase()} Grammar Studio`;
    },

    stopAllRuleScrolls() {
      if (this._rafId && typeof cancelAnimationFrame === 'function') {
        cancelAnimationFrame(this._rafId);
      }
      this._rafId = null;
      this._scrollBoxes = [];
    },

    startRuleScrollLoop() {
      this.stopAllRuleScrolls();
      if (!this.globalAutoScroll || typeof requestAnimationFrame !== 'function' || typeof document === 'undefined') return;

      const nodes = Array.from(document.querySelectorAll('[data-gram-scroll]'));
      if (!nodes.length) return;

      this._scrollBoxes = nodes.map((el) => {
        const lid = el.dataset.gramScroll;
        const box = { el, lid, hovering: false, pausedByUser: Boolean(this._pausedById[lid]), acc: 0 };
        if (typeof el.addEventListener === 'function') {
          el.addEventListener('mouseenter', () => { box.hovering = true; });
          el.addEventListener('mouseleave', () => { box.hovering = false; });
          el.addEventListener('touchstart', () => { box.hovering = true; }, { passive: true });
          el.addEventListener('touchend', () => { setTimeout(() => { box.hovering = false; }, 1400); }, { passive: true });
        }
        return box;
      });

      this._lastTickMs = Date.now();
      const SPEED_PX_PER_SEC = 24;

      const step = () => {
        if (VV.currentView !== 'grammar' || !this.globalAutoScroll) {
          this.stopAllRuleScrolls();
          return;
        }
        const now = Date.now();
        const dt = Math.min(0.1, Math.max(0.008, (now - this._lastTickMs) / 1000));
        this._lastTickMs = now;

        this._scrollBoxes.forEach((b) => {
          if (b.hovering || b.pausedByUser || this._expandedById[b.lid]) return;
          const el = b.el;
          if (!el || !el.firstElementChild) return;
          const setH = el.firstElementChild.offsetHeight || 0;
          if (setH <= 10 || el.scrollHeight <= el.clientHeight + 6) return;
          b.acc += SPEED_PX_PER_SEC * dt;
          if (b.acc >= 1) {
            const px = Math.floor(b.acc);
            b.acc -= px;
            el.scrollTop += px;
            if (el.scrollTop >= setH) el.scrollTop -= setH;
          }
        });

        this._rafId = requestAnimationFrame(step);
      };

      this._rafId = requestAnimationFrame(step);
    },

    renderRuleRowsHtml(rules, lang) {
      return rules.map((r) => `
        <div class="flex items-start justify-between gap-2.5 py-2 px-3 border-b last:border-b-0 border-slate-200/60 dark:border-slate-800/80 text-xs">
          <div class="min-w-0 flex-1 space-y-0.5">
            <div class="flex flex-wrap items-center gap-1.5">
              <span class="px-1.5 py-0.5 rounded bg-indigo-500/12 text-indigo-500 dark:text-indigo-300 font-mono text-[9px] font-bold uppercase">${esc(r.tag || 'Rule')}</span>
              <span class="font-semibold text-slate-800 dark:text-slate-100 leading-snug">${esc(r.rule || '')}</span>
            </div>
            ${r.ex ? `<div class="text-[11px] text-amber-600 dark:text-amber-300 font-medium leading-snug">${esc(r.ex)}${r.en ? ` <span class="text-slate-500 dark:text-slate-400 font-normal italic">— ${esc(r.en)}</span>` : ''}</div>` : ''}
          </div>
          ${r.ex ? `<button type="button" data-gram-speak="${esc(r.ex)}" class="shrink-0 mt-0.5 px-2 py-1 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 text-[10px]" title="Pronounce example">\u25b6</button>` : ''}
        </div>`).join('');
    },

    render() {
      this.stopAllRuleScrolls();
      const root = typeof document !== 'undefined' && document.getElementById('view-grammar');
      if (!root) return;

      const lang = typeof VV.getLang === 'function' ? VV.getLang() : 'fr';
      const meta = (VV.LANG_META && VV.LANG_META[lang]) || { name: lang.toUpperCase() };
      const sounds = (VV.PHONETICS_DATA && VV.PHONETICS_DATA[lang]) || [];
      const allLessons = this.getLessons(lang);
      const totalRulesAll = allLessons.reduce((sum, l) => sum + ((l.rules && l.rules.length) || 0), 0);
      const totalChecksAll = allLessons.reduce((sum, l) => sum + ((l.checks && l.checks.length) || 0), 0);
      const q = String(this.query || '').trim().toLowerCase();

      const filteredLessons = allLessons.filter((l) => {
        if (this.levelFilter !== 'ALL' && levelGroup(l.level) !== this.levelFilter) return false;
        if (!q) return true;
        const hay = [
          l.title, l.summary, l.category, l.level,
          ...(l.rules || []).map((r) => `${r.tag} ${r.rule} ${r.ex} ${r.en}`),
          ...(l.traps || []),
          ...(l.rows || []).map((row) => row.join(' '))
        ].join(' ').toLowerCase();
        return hay.includes(q);
      });

      const levelCounts = { ALL: allLessons.length, A1: 0, A2: 0, B1: 0, B2: 0, 'C1-C2': 0 };
      allLessons.forEach((l) => {
        const g = levelGroup(l.level);
        if (levelCounts[g] !== undefined) levelCounts[g] += 1;
      });

      const soundCards = sounds.map((s) => `
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 space-y-2.5">
          <div class="flex items-center justify-between gap-2">
            <span class="font-mono text-base font-bold text-amber-500">${esc(s.ipa)}</span>
            <span class="text-xs font-semibold">${esc(s.label)}</span>
          </div>
          <p class="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">${esc(s.tip)}</p>
          <div class="flex flex-wrap gap-1.5 pt-1">
            ${(s.pairs || []).map((p) => `<button type="button" data-phon-speak="${esc(p.word)}" class="px-2.5 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 hover:border-amber-500 text-left transition"><div class="text-xs font-bold">${esc(p.word)} <span class="font-mono font-normal text-indigo-400">${esc(p.ipa)}</span></div><div class="text-[10px] text-slate-400">${esc(p.en)}</div></button>`).join('')}
          </div>
        </div>`).join('');

      const jumpChips = filteredLessons.map((l, idx) => `
        <button type="button" data-gram-jump="gram-lesson-${esc(l.id)}" class="shrink-0 px-2.5 py-1 rounded-lg text-[11px] font-semibold border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/60 hover:border-amber-500 text-slate-700 dark:text-slate-200 transition">
          <span class="font-mono text-[9px] text-amber-500 mr-1">${esc(l.level)}</span>${idx + 1}. ${esc(l.title.replace(/^\d+\.\s*/, ''))}
        </button>`).join('');

      const lessonCards = filteredLessons.map((l, idx) => {
        const lid = l.id;
        const baseRules = l.rules || [];
        const order = this._shuffledOrder[lid];
        const orderedRules = (Array.isArray(order) && order.length === baseRules.length)
          ? order.map((i) => baseRules[i])
          : baseRules;
        const visibleRules = q
          ? orderedRules.filter((r) => `${r.tag} ${r.rule} ${r.ex} ${r.en}`.toLowerCase().includes(q))
          : orderedRules;
        const rulesToShow = visibleRules.length ? visibleRules : orderedRules;

        const isExpanded = Boolean(this._expandedById[lid]);
        const isPaused = Boolean(this._pausedById[lid]) || !this.globalAutoScroll;
        const shouldClone = !isExpanded && !isPaused && rulesToShow.length > 3;
        const ruleRowsHtml = this.renderRuleRowsHtml(rulesToShow, lang);

        const trapsHtml = (l.traps && l.traps.length) ? `
          <div class="mx-4 sm:mx-5 my-3 rounded-xl border border-rose-500/30 bg-rose-500/[0.06] p-3.5 space-y-1.5">
            <div class="text-[10px] font-mono uppercase tracking-wider text-rose-400 font-bold">Exam Traps &amp; Common Mistakes</div>
            <ul class="space-y-1 text-xs text-slate-700 dark:text-slate-200 list-disc pl-4">
              ${l.traps.map((t) => `<li>${esc(t)}</li>`).join('')}
            </ul>
          </div>` : '';

        const checksHtml = (l.checks && l.checks.length) ? `
          <div class="mx-4 sm:mx-5 mb-4 rounded-xl border border-emerald-500/30 bg-emerald-500/[0.05] p-3.5 space-y-3">
            <div class="text-[10px] font-mono uppercase tracking-wider text-emerald-500 font-bold">Quick Self-Check (${l.checks.length})</div>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
              ${l.checks.map((ck, ci) => {
                const qKey = `${lid}:${ci}`;
                const picked = this._quizState[qKey];
                const answered = picked !== undefined;
                const ok = answered && String(picked).toLowerCase() === String(ck.ans).toLowerCase();
                return `
                  <div class="rounded-lg border border-slate-200/80 dark:border-slate-800 bg-white/80 dark:bg-slate-950/60 p-3 space-y-2 text-xs">
                    <div class="font-semibold text-slate-800 dark:text-slate-100 leading-snug">${ci + 1}. ${esc(ck.q)}</div>
                    <div class="flex flex-wrap gap-1.5">
                      ${(ck.opts || []).map((opt) => {
                        let cls = 'border-slate-300 dark:border-slate-700 hover:border-amber-500';
                        if (answered) {
                          if (String(opt).toLowerCase() === String(ck.ans).toLowerCase()) cls = 'border-emerald-500 bg-emerald-500/15 text-emerald-500 font-bold';
                          else if (opt === picked) cls = 'border-rose-500 bg-rose-500/15 text-rose-400';
                          else cls = 'opacity-45 border-slate-200 dark:border-slate-800';
                        }
                        return `<button type="button" data-gram-ck="${esc(qKey)}" data-gram-opt="${esc(opt)}" ${answered ? 'disabled' : ''} class="px-2.5 py-1 rounded-lg border text-[11px] font-semibold transition ${cls}">${esc(opt)}</button>`;
                      }).join('')}
                    </div>
                    ${answered ? `<div class="text-[11px] ${ok ? 'text-emerald-500' : 'text-rose-400'}"><strong>${ok ? 'Correct!' : `Answer: ${esc(ck.ans)}`}</strong> — ${esc(ck.why || '')}</div>` : ''}
                  </div>`;
              }).join('')}
            </div>
          </div>` : '';

        return `
          <article id="gram-lesson-${esc(lid)}" class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card overflow-hidden shadow-sm">
            <div class="p-4 sm:p-5 border-b border-slate-200 dark:border-slate-800 flex flex-wrap items-start justify-between gap-2">
              <div class="space-y-1 min-w-0">
                <div class="flex flex-wrap items-center gap-1.5">
                  <span class="px-2 py-0.5 rounded border font-mono text-[10px] font-bold ${levelBadgeCls(l.level)}">${esc(l.level)}</span>
                  <span class="text-[10px] font-mono uppercase tracking-wider text-slate-400">${esc(l.category || 'Grammar')} · Lesson ${idx + 1}</span>
                </div>
                <h3 class="font-serif text-lg sm:text-xl font-bold">${esc(l.title)}</h3>
                <p class="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">${esc(l.summary)}</p>
              </div>
              <span class="px-2.5 py-1 rounded-lg bg-amber-500/10 text-amber-500 font-mono text-[10px] font-bold shrink-0">${baseRules.length} rules</span>
            </div>

            ${rulesToShow.length ? `
              <div class="mx-4 sm:mx-5 mt-3.5 rounded-xl border border-indigo-500/30 bg-slate-50/90 dark:bg-slate-950/70 overflow-hidden">
                <div class="flex flex-wrap items-center justify-between gap-1.5 px-3 py-1.5 border-b border-slate-200/70 dark:border-slate-800 bg-indigo-500/[0.06]">
                  <span class="text-[10px] font-mono font-bold uppercase tracking-wider text-indigo-500 dark:text-indigo-300">Scrolling Rule Stream (${rulesToShow.length} rules · hover/tap to pause)</span>
                  <div class="flex items-center gap-1">
                    <button type="button" data-gram-toggle-loop="${esc(lid)}" class="px-2 py-0.5 rounded text-[10px] font-semibold border ${!isPaused && !isExpanded ? 'border-emerald-500/45 bg-emerald-500/15 text-emerald-500' : 'border-slate-300 dark:border-slate-700 text-slate-400'}">${!isPaused && !isExpanded ? 'Loop ON' : 'Paused'}</button>
                    <button type="button" data-gram-shuffle="${esc(lid)}" class="px-2 py-0.5 rounded text-[10px] font-semibold border border-indigo-500/35 text-indigo-500 dark:text-indigo-300 hover:bg-indigo-500/15">Shuffle</button>
                    <button type="button" data-gram-expand="${esc(lid)}" class="px-2 py-0.5 rounded text-[10px] font-semibold border border-amber-500/45 text-amber-500 hover:bg-amber-500/15">${isExpanded ? 'Compact Scroll' : 'Read All'}</button>
                  </div>
                </div>
                <div data-gram-scroll="${esc(lid)}" class="vv-gram-rule-scroll ${isExpanded ? 'is-expanded' : ''}">
                  <div class="vv-gram-rule-set">${ruleRowsHtml}</div>
                  ${shouldClone ? `<div class="vv-gram-rule-set" aria-hidden="true">${ruleRowsHtml}</div>` : ''}
                </div>
              </div>` : ''}

            ${(l.headers && l.headers.length && l.rows && l.rows.length) ? `
              <div class="overflow-x-auto mt-3.5 border-t border-slate-200/70 dark:border-slate-800">
                <table class="w-full text-left min-w-[540px]">
                  <thead class="bg-slate-50 dark:bg-slate-900/70 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400">
                    <tr>${l.headers.map((h) => `<th class="py-2.5 px-4">${esc(h)}</th>`).join('')}</tr>
                  </thead>
                  <tbody class="text-xs">
                    ${l.rows.map((r) => `
                      <tr class="border-t border-slate-200/70 dark:border-slate-800">
                        ${r.map((cell, ci) => `<td class="py-2.5 px-4 ${ci === 0 ? 'font-semibold text-amber-600 dark:text-amber-400' : ''}">${esc(cell)}</td>`).join('')}
                      </tr>`).join('')}
                  </tbody>
                </table>
              </div>` : ''}

            ${trapsHtml}
            ${checksHtml}
          </article>`;
      }).join('');

      root.innerHTML = `
        <div class="space-y-4">
          <div class="flex flex-wrap items-end justify-between gap-2">
            <div>
              <p class="text-xs font-mono uppercase tracking-widest text-amber-500">Phonetics &amp; Complete CEFR A1–C2 Grammar Studio</p>
              <h1 class="font-serif text-2xl sm:text-3xl font-bold">${esc(this.getMetaTitle(lang))}</h1>
              <p class="text-xs text-slate-500 dark:text-slate-400 mt-1">${allLessons.length} structured lessons · ${totalRulesAll} scrolling grammar rules · ${totalChecksAll} inline self-checks · ${sounds.length} IPA minimal-pair drills</p>
            </div>
            <div class="flex flex-wrap items-center gap-1.5">
              <button type="button" id="gram-btn-global-scroll" class="px-3 py-1.5 rounded-xl text-xs font-bold border ${this.globalAutoScroll ? 'border-emerald-500/45 bg-emerald-500/15 text-emerald-500' : 'border-slate-300 dark:border-slate-700 text-slate-400'}">Auto-Scroll All: ${this.globalAutoScroll ? 'ON' : 'OFF'}</button>
              <button type="button" id="gram-btn-toggle-ipa" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-indigo-500/45 bg-indigo-500/10 text-indigo-400 hover:bg-indigo-500/20">${this.ipaOpen ? 'Hide IPA Board ▲' : `IPA Sound Board (${sounds.length}) ▼`}</button>
            </div>
          </div>

          <div class="${this.ipaOpen ? 'block' : 'hidden'} space-y-2.5">
            <h2 class="font-serif text-lg font-bold">Clickable IPA Sound Board &amp; Minimal Pairs</h2>
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">${soundCards}</div>
          </div>

          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-3.5 sm:p-4 space-y-3 shadow-sm">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="flex flex-wrap items-center gap-1.5">
                ${['ALL', 'A1', 'A2', 'B1', 'B2', 'C1-C2'].map((lv) => {
                  const active = this.levelFilter === lv;
                  const lbl = lv === 'ALL' ? `All (${levelCounts.ALL})` : `${lv} (${levelCounts[lv] || 0})`;
                  return `<button type="button" data-gram-lvl="${lv}" class="px-2.5 py-1.5 rounded-lg text-xs font-semibold border transition ${active ? 'border-amber-500 bg-amber-500 text-slate-950 font-bold' : 'border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-300 hover:border-amber-500/50'}">${lbl}</button>`;
                }).join('')}
              </div>
              <input id="gram-search-input" type="search" value="${esc(this.query)}" placeholder="Search rules (e.g., subjunctive, passive, si, dont)..." class="w-full sm:w-72 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 px-3 py-1.5 text-xs focus:outline-none focus:border-amber-500" />
            </div>
            ${jumpChips ? `<div class="flex items-center gap-1.5 overflow-x-auto no-scrollbar pt-1 border-t border-slate-200/70 dark:border-slate-800">${jumpChips}</div>` : ''}
          </div>

          <div class="space-y-4">
            ${lessonCards || '<div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-8 text-center text-sm text-slate-400">No grammar rules match your current filter. Try clearing the search box.</div>'}
          </div>
        </div>`;

      // Bindings
      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      bind('gram-btn-global-scroll', () => {
        this.globalAutoScroll = !this.globalAutoScroll;
        this.render();
      });
      bind('gram-btn-toggle-ipa', () => {
        this.ipaOpen = !this.ipaOpen;
        this.render();
      });

      const inp = document.getElementById('gram-search-input');
      if (inp) {
        inp.oninput = () => {
          this.query = inp.value;
          const pos = inp.selectionStart;
          this.render();
          const nextInp = document.getElementById('gram-search-input');
          if (nextInp) {
            try { nextInp.focus(); if (pos !== null) nextInp.setSelectionRange(pos, pos); } catch (_e) {}
          }
        };
      }

      document.querySelectorAll('[data-phon-speak]').forEach((b) => {
        b.onclick = () => { if (VV.tts) VV.tts.speak(b.dataset.phonSpeak, lang); };
      });
      document.querySelectorAll('[data-gram-speak]').forEach((b) => {
        b.onclick = () => { if (VV.tts) VV.tts.speak(b.dataset.gramSpeak, lang); };
      });
      document.querySelectorAll('[data-gram-lvl]').forEach((b) => {
        b.onclick = () => { this.levelFilter = b.dataset.gramLvl || 'ALL'; this.render(); };
      });
      document.querySelectorAll('[data-gram-jump]').forEach((b) => {
        b.onclick = () => {
          const target = document.getElementById(b.dataset.gramJump);
          if (target && typeof target.scrollIntoView === 'function') {
            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
          }
        };
      });
      document.querySelectorAll('[data-gram-toggle-loop]').forEach((b) => {
        b.onclick = () => {
          const lid = b.dataset.gramToggleLoop;
          if (!this.globalAutoScroll) this.globalAutoScroll = true;
          this._expandedById[lid] = false;
          this._pausedById[lid] = !this._pausedById[lid];
          this.render();
        };
      });
      document.querySelectorAll('[data-gram-shuffle]').forEach((b) => {
        b.onclick = () => {
          const lid = b.dataset.gramShuffle;
          const lesson = allLessons.find((x) => x.id === lid);
          if (lesson && lesson.rules) {
            this._shuffledOrder[lid] = shuffleArr(lesson.rules.map((_, i) => i));
          }
          this.render();
        };
      });
      document.querySelectorAll('[data-gram-expand]').forEach((b) => {
        b.onclick = () => {
          const lid = b.dataset.gramExpand;
          this._expandedById[lid] = !this._expandedById[lid];
          this.render();
        };
      });
      document.querySelectorAll('[data-gram-ck]').forEach((b) => {
        b.onclick = () => {
          const key = b.dataset.gramCk;
          const opt = b.dataset.gramOpt;
          if (this._quizState[key] !== undefined) return;
          this._quizState[key] = opt;
          const [lid, ciStr] = key.split(':');
          const lesson = allLessons.find((x) => x.id === lid);
          const ck = lesson && lesson.checks && lesson.checks[Number(ciStr)];
          if (ck) {
            const ok = String(opt).toLowerCase() === String(ck.ans).toLowerCase();
            if (ok && VV.state) {
              VV.state.xp = (Number(VV.state.xp) || 0) + 5;
              if (typeof VV.saveState === 'function') VV.saveState();
            }
            if (VV.sfx) VV.sfx.play(ok ? 'correct' : 'wrong');
          }
          this.render();
        };
      });

      this.startRuleScrollLoop();
    }
  };
})();
'''


GRAMMAR_FR_DATA_CODE = r'''/* VerbaVia Batch 14A: Complete French Structural Grammar Curriculum (16 Lessons · DELF A1 – DALF C2 · 176 Rules) */
(function () {
  const VV = (window.VV = window.VV || {});
  VV.GRAMMAR_PRO_DATA = VV.GRAMMAR_PRO_DATA || {};

  VV.GRAMMAR_PRO_DATA.fr = {
    title: 'French Structural Grammar Reference (DELF A1 – DALF C2)',
    lessons: [
      {
        id: 'fr-articles-gender',
        level: 'A1',
        category: 'Nouns & Determiners',
        title: '1. Articles, Gender Patterns & Contractions',
        summary: 'Master definite, indefinite, and partitive articles, mandatory à/de contractions, elision, and high-reliability noun gender endings.',
        rules: [
          { tag: 'Definite', rule: 'Use le (m), la (f), l\' (vowel/mute h), les (pl) for specific nouns and ALL general concepts/preferences.', ex: "J'aime le café et la musique classique.", en: 'I like coffee and classical music.' },
          { tag: 'Indefinite', rule: 'Use un (m), une (f), des (pl) for countable unspecified items.', ex: 'Il a acheté un livre et des cahiers.', en: 'He bought a book and some notebooks.' },
          { tag: 'Partitive', rule: 'Use du, de la, de l\', des for uncountable quantities ("some / any").', ex: 'Nous prenons du pain, de la confiture et de l\'eau.', en: 'We are having some bread, jam, and water.' },
          { tag: 'Negation Collapse', rule: 'After ne...pas (or any negative), un/une/du/de la/des collapse to bare de / d\'.', ex: "Je n'ai pas de voiture ni d'argent liquide.", en: "I don't have a car or cash." },
          { tag: 'Être Exception', rule: 'Keep un/une/des intact after negative être (ce n\'est pas un...).', ex: "Ce n'est pas un problème grave.", en: 'It is not a serious problem.' },
          { tag: 'Contractions', rule: 'Always contract à + le → au, à + les → aux, de + le → du, de + les → des.', ex: 'Je vais au marché près du parc aux oiseaux.', en: 'I am going to the market near the bird park.' },
          { tag: 'Quantity + de', rule: 'Expressions of quantity (beaucoup, peu, trop, assez, un kilo, une bouteille) take bare de / d\' (never du/des).', ex: 'Elle a beaucoup de patience et peu de temps.', en: 'She has a lot of patience and little time.' },
          { tag: 'Fem Endings', rule: 'Nouns ending in -tion, -sion, -té, -ure, -ance, -ence, -ette, -ie are >95% feminine.', ex: 'la solution, la liberté, la culture, la différence', en: 'the solution, freedom, culture, difference' },
          { tag: 'Masc Endings', rule: 'Nouns ending in -age, -ment, -eau, -isme, -phone, -oir, -euil are ~95% masculine.', ex: 'le voyage, le bâtiment, le bureau, le tourisme', en: 'the trip, building, office, tourism' },
          { tag: 'Key Exceptions', rule: 'High-frequency feminine -age/-eau traps: la page, la plage, l\'image, la cage, la rage, la nage, l\'eau, la peau.', ex: 'La plage est calme et l\'eau est claire.', en: 'The beach is calm and the water is clear.' },
          { tag: 'Pre-Noun Plural', rule: 'Before a plural adjective + noun, formal French reduces des → de / d\'.', ex: 'Il a de très bonnes idées pour le projet.', en: 'He has very good ideas for the project.' }
        ],
        headers: ['Type', 'Masc. Sg.', 'Fem. Sg.', 'Vowel / Mute h', 'Plural'],
        rows: [
          ['Definite (the)', 'le (le livre)', 'la (la table)', "l' (l'aide)", 'les (les amis)'],
          ['Indefinite (a / some)', 'un (un train)', 'une (une gare)', 'un / une', 'des (des idées)'],
          ['Partitive (some)', 'du (du fromage)', 'de la (de la soupe)', "de l' (de l'eau)", 'des (des fruits)'],
          ['à + Definite', 'au (au bureau)', 'à la (à la banque)', "à l' (à l'école)", 'aux (aux États-Unis)'],
          ['de + Definite', 'du (du directeur)', 'de la (de la ville)', "de l' (de l'hôtel)", 'des (des étudiants)']
        ],
        traps: [
          "Never write 'de les' or 'à le' — they are ungrammatical; always contract to 'des' and 'au'.",
          "Never add an article after beaucoup de, trop de, or negation ('pas de pain', NEVER 'pas du pain').",
          "H aspiré words (le héros, le hasard, la honte, le haut) block elision and liaison: say 'le héros', not 'l'héros'."
        ],
        checks: [
          { q: "Choose the correct negative sentence: 'I don't drink coffee.'", opts: ["Je ne bois pas du café.", "Je ne bois pas de café.", "Je ne bois pas le café."], ans: "Je ne bois pas de café.", why: "Partitive 'du' collapses to bare 'de' after ne...pas." },
          { q: "Complete: 'Elle a ___ amis à Lyon.'", opts: ["beaucoup des", "beaucoup de", "beaucoup d'"], ans: "beaucoup d'", why: "Quantity expressions take bare de, which elides to d' before a vowel." }
        ]
      },
      {
        id: 'fr-present-verbs',
        level: 'A1',
        category: 'Verbs & Tenses',
        title: '2. Present Tense, Spelling Changers & Core Irregulars',
        summary: 'Conjugate -er, -ir, and -re groups, handle -ger/-cer/-yer stem shifts, and master the high-frequency irregular verbs.',
        rules: [
          { tag: '-ER Group', rule: 'Drop -er and add -e, -es, -e, -ons, -ez, -ent (~90% of French verbs); 4 of 6 endings sound identical!', ex: 'Je parle, tu parles, il parle, ils parlent.', en: 'I speak, you speak, he speaks, they speak.' },
          { tag: '-IR (Finir)', rule: 'Regular -ir verbs insert -iss- in plural forms: -is, -is, -it, -issons, -issez, -issent.', ex: 'Nous choisissons et ils réussissent.', en: 'We choose and they succeed.' },
          { tag: '-RE Group', rule: 'Regular -re verbs take -s, -s, (nothing), -ons, -ez, -ent.', ex: 'Il attend le train et nous répondons.', en: 'He waits for the train and we reply.' },
          { tag: '-GER / -CER', rule: 'Preserve soft g/c before -ons: nous mangeons (+e), nous commençons (ç).', ex: 'Nous voyageons ensemble et nous lançons le projet.', en: 'We travel together and we launch the project.' },
          { tag: 'Boot Stems', rule: 'Verbs like acheter, préférer, appeler, payer shift stem in je/tu/il/ils (the boot) while nous/vous stay regular.', ex: "J'achète du pain, mais nous achetons des fruits.", en: 'I buy bread, but we buy fruit.' },
          { tag: 'Être / Avoir', rule: 'Master être (suis/es/est/sommes/êtes/sont) and avoir (ai/as/a/avons/avez/ont) — they power all compound tenses.', ex: 'Nous sommes prêts et ils ont les billets.', en: 'We are ready and they have the tickets.' },
          { tag: 'Avoir Idioms', rule: 'French uses avoir (not être) for age, hunger, thirst, cold, heat, fear, need, and being right/wrong.', ex: "J'ai vingt-cinq ans et j'ai besoin d'aide.", en: 'I am 25 years old and I need help.' },
          { tag: 'Modals', rule: 'Pouvoir (peux/peut/peuvent), vouloir (veux/veut/veulent), devoir (dois/doit/doivent) are followed directly by a bare infinitive.', ex: 'Je dois finir ce rapport avant de pouvoir sortir.', en: 'I must finish this report before I can go out.' },
          { tag: 'En train de', rule: 'French has no -ing tense; use présent alone, or être en train de + inf. to stress "right in the middle of".', ex: 'Je suis en train de relire le contrat.', en: 'I am right in the middle of proofreading the contract.' },
          { tag: 'Venir de', rule: 'Use venir de + infinitive for the recent past ("to have just done").', ex: "Le train vient d'arriver sur le quai trois.", en: 'The train has just arrived on platform three.' },
          { tag: 'On = We', rule: 'In everyday spoken French, "on + 3rd-person singular verb" replaces "nous" 90% of the time.', ex: 'On commence la réunion à dix heures.', en: 'We are starting the meeting at ten o\'clock.' }
        ],
        headers: ['Verb', 'je / tu', 'il / elle / on', 'nous / vous', 'ils / elles'],
        rows: [
          ['parler (-er)', 'parle / parles', 'parle', 'parlons / parlez', 'parlent'],
          ['finir (-ir)', 'finis / finis', 'finit', 'finissons / finissez', 'finissent'],
          ['prendre (-re)', 'prends / prends', 'prend', 'prenons / prenez', 'prennent'],
          ['aller', 'vais / vas', 'va', 'allons / allez', 'vont'],
          ['faire', 'fais / fais', 'fait', 'faisons / faites', 'font'],
          ['pouvoir / vouloir', 'peux / veux', 'peut / veut', 'pouvons / voulons', 'peuvent / veulent'],
          ['venir / tenir', 'viens / tiens', 'vient / tient', 'venons / tenons', 'viennent / tiennent']
        ],
        traps: [
          "Never pronounce the -ent verb ending ('ils parlent' sounds identical to 'il parle').",
          "Vous faites and vous dites (NOT 'faisez' or 'disez') are two of the only three -tes forms in French (with vous êtes).",
          "In 'prendre / venir / tenir', double the 'n' in the 3rd-person plural: ils prennent, ils viennent, ils tiennent."
        ],
        checks: [
          { q: "Choose the correct nous form of 'commencer':", opts: ["nous commencons", "nous commençons", "nous commenceons"], ans: "nous commençons", why: "-cer verbs take a cedilla (ç) before -ons to keep the soft /s/ sound." },
          { q: "How do you say 'She has just arrived'?", opts: ["Elle vient arriver.", "Elle vient d'arriver.", "Elle arrive juste."], ans: "Elle vient d'arriver.", why: "Recent past always uses venir + de + infinitive." }
        ]
      },
      {
        id: 'fr-negation-questions',
        level: 'A1',
        category: 'Syntax',
        title: '3. Negation Systems & Question Formation',
        summary: 'Build every negative frame (pas, jamais, plus, rien, personne, que, aucun) and ask natural questions across casual, standard, and formal registers.',
        rules: [
          { tag: 'Simple Frame', rule: 'Wrap ne...pas around the conjugated verb (n\' before vowel/mute h).', ex: 'Je ne comprends pas cette question.', en: "I don't understand this question." },
          { tag: 'Compound Frame', rule: 'In passé composé, ne...pas/jamais/plus/rien wrap the AUXILIARY, before the past participle.', ex: "Je n'ai rien oublié dans le train.", en: "I didn't forget anything on the train." },
          { tag: 'Personne / Aucun', rule: 'Exception: personne, aucun(e), and nulle part sit AFTER the past participle.', ex: "Je n'ai vu personne devant la gare.", en: "I didn't see anyone in front of the station." },
          { tag: 'Infinitive Neg', rule: 'Before an infinitive, keep both negative words together in front (ne pas, ne plus, ne jamais, ne rien).', ex: 'Merci de ne pas fumer près de la porte.', en: 'Thank you for not smoking near the door.' },
          { tag: 'Ne...que', rule: 'Ne...que means "only" (restrictive, not negative); place "que" right before the restricted item.', ex: "Il n'a que dix minutes avant son vol.", en: 'He only has ten minutes before his flight.' },
          { tag: 'Negative Subject', rule: 'Personne ne and Rien ne can open a sentence as singular subjects (no pas!).', ex: 'Personne ne connaît encore la date exacte.', en: 'Nobody knows the exact date yet.' },
          { tag: '3 Question Registers', rule: 'Intonation (Tu viens ? — casual), Est-ce que (Est-ce que tu viens ? — neutral), Inversion (Viens-tu ? — formal).', ex: 'Où habitez-vous ? / Où est-ce que vous habitez ?', en: 'Where do you live?' },
          { tag: 'Euphonic -t-', rule: 'In 3rd-person inversion, insert -t- between two vowels (parle-t-il, va-t-elle, a-t-on).', ex: 'À quelle heure arrive-t-il à Paris ?', en: 'What time does he arrive in Paris?' },
          { tag: 'Noun Inversion', rule: 'When inverting with a full noun subject, keep the noun first and echo it with a pronoun after the verb.', ex: 'Le train est-il déjà parti ?', en: 'Has the train already left?' },
          { tag: 'Quel vs Lequel', rule: 'Quel(le)(s) modifies a noun ("which book?"); Lequel/laquelle replaces a noun ("which one?").', ex: 'Quelle langue préfères-tu ? Laquelle parles-tu le mieux ?', en: 'Which language do you prefer? Which one do you speak best?' },
          { tag: 'Ni...ni', rule: 'Use ne...ni...ni for "neither...nor" (drop indefinite/partitive articles, keep definite articles).', ex: 'Elle ne boit ni thé ni café le soir.', en: 'She drinks neither tea nor coffee in the evening.' }
        ],
        headers: ['Negative Frame', 'Meaning', 'Position in Passé Composé', 'Example'],
        rows: [
          ['ne ... pas', 'not', 'around auxiliary', "Je n'ai pas fini."],
          ['ne ... plus', 'no longer / no more', 'around auxiliary', 'Il ne travaille plus ici.'],
          ['ne ... jamais', 'never', 'around auxiliary', "Nous n'avons jamais visité Rome."],
          ['ne ... rien', 'nothing', 'around auxiliary', "Elle n'a rien dit."],
          ['ne ... personne', 'nobody / anyone', 'after past participle', "Je n'ai rencontré personne."],
          ['ne ... aucun(e)', 'no / not any', 'before noun (after p.p.)', "Il n'a fait aucune erreur."],
          ['ne ... que', 'only', 'before restricted word', "Je n'ai lu que deux pages."]
        ],
        traps: [
          "Never combine 'pas' with jamais, plus, rien, personne, or aucun ('Je ne vois personne', NOT 'Je ne vois pas personne').",
          "Never invert 'je' with most verbs — use 'Est-ce que je peux...' (only 'puis-je', 'suis-je', 'ai-je', 'dois-je', 'sais-je' invert naturally).",
          "In casual speech people drop 'ne' ('Je sais pas'), but ALWAYS write 'ne' in DELF/DALF exams and professional emails."
        ],
        checks: [
          { q: "Choose the correct passé composé placement for 'personne':", opts: ["Je n'ai personne vu.", "Je n'ai vu personne.", "Je n'ai pas vu personne."], ans: "Je n'ai vu personne.", why: "Unlike rien/jamais/plus, 'personne' always goes AFTER the past participle." },
          { q: "Correct formal inversion of 'Elle parle anglais':", opts: ["Parle-elle anglais ?", "Parle-t-elle anglais ?", "Elle parle-t-elle anglais ?"], ans: "Parle-t-elle anglais ?", why: "Insert euphonic -t- between a vowel-ending verb and il/elle/on." }
        ]
      },
      {
        id: 'fr-adj-adv-comp',
        level: 'A2',
        category: 'Modifiers',
        title: '4. Adjectives, Adverbs & Comparisons',
        summary: 'Agree adjectives in gender/number, master pre-noun BAGS & meaning-shifting adjectives, form -ment adverbs, and build crisp comparisons.',
        rules: [
          { tag: 'Agreement', rule: 'Adjectives agree in gender & number with the noun: add -e (fem) and -s (pl); -eux → -euse, -if → -ive, -er → -ère.', ex: 'Une décision sérieuse et des résultats positifs.', en: 'A serious decision and positive results.' },
          { tag: 'BAGS Before Noun', rule: 'Short adjectives of Beauty, Age, Goodness, Size precede the noun (beau, joli, jeune, vieux, nouveau, bon, mauvais, grand, petit, gros, long).', ex: 'Un petit appartement dans un vieux quartier.', en: 'A small apartment in an old neighborhood.' },
          { tag: '5 Liaison Forms', rule: 'Beau/bel, nouveau/nouvel, vieux/vieil, fou/fol, mou/mol use the -l form before masculine singular vowel/mute-h nouns.', ex: 'Un bel hôtel et un nouvel ordinateur.', en: 'A beautiful hotel and a new computer.' },
          { tag: 'Position = Meaning', rule: 'Some adjectives change meaning before vs. after the noun: un ancien collègue (former) vs. une maison ancienne (old/antique).', ex: 'Un grand homme (great) vs. un homme grand (tall).', en: 'A great man vs. a tall man.' },
          { tag: 'Chère / Propre', rule: 'Mon propre bureau (my own) vs. un bureau propre (clean); ma chère amie (dear) vs. un billet cher (expensive).', ex: 'Ce restaurant est cher, mais très propre.', en: 'This restaurant is expensive, yet very clean.' },
          { tag: '-MENT Adverbs', rule: 'Add -ment to the feminine adjective (lente → lentement), directly to vowel-ending adjectives (vrai → vraiment), and -ant/-ent → -amment/-emment.', ex: 'Il parle couramment et répond rapidement.', en: 'He speaks fluently and answers quickly.' },
          { tag: 'Adverb Position', rule: 'Short common adverbs (bien, mal, déjà, souvent, toujours, beaucoup) sit right after the conjugated verb (between auxiliary and participle in PC).', ex: "J'ai déjà bien compris cette règle.", en: 'I have already understood this rule well.' },
          { tag: 'Comparatives', rule: 'plus / moins / aussi + adj/adv + que; with nouns use plus de / moins de / autant de + noun + que.', ex: 'Lyon est moins cher que Paris et offre autant de culture.', en: 'Lyon is less expensive than Paris and offers as much culture.' },
          { tag: 'Meilleur vs Mieux', rule: 'Meilleur(e)(s) compares nouns (comp. of bon); mieux compares verbs/actions (comp. of bien). Never say "plus bon" or "plus bien"!', ex: 'Ce café est meilleur et on y travaille mieux.', en: 'This coffee is better and one works better there.' },
          { tag: 'Superlative', rule: 'le/la/les + plus/moins + adj (+ de for "in the..."). If the adjective follows the noun, repeat the article.', ex: "C'est le livre le plus utile de la bibliothèque.", en: 'It is the most useful book in the library.' },
          { tag: 'Plus...Plus', rule: 'Express parallel change with "Plus..., plus..." (or moins) with NO "le" before plus!', ex: 'Plus on pratique, plus on parle avec aisance.', en: 'The more one practices, the more easily one speaks.' }
        ],
        headers: ['Adjective', 'Before Noun (Figurative)', 'After Noun (Literal)'],
        rows: [
          ['ancien(ne)', 'un ancien professeur (former)', 'un immeuble ancien (old/historic)'],
          ['cher / chère', 'un cher ami (dear)', 'un hôtel cher (expensive)'],
          ['grand(e)', 'un grand écrivain (great)', 'un homme grand (tall)'],
          ['propre', 'sa propre voiture (own)', 'une voiture propre (clean)'],
          ['même', 'le même jour (the same)', 'le jour même (that very day)'],
          ['pauvre', 'le pauvre garçon (unfortunate)', 'un pays pauvre (poor/low-income)']
        ],
        traps: [
          "Never say 'plus bon' or 'plus bien' — always use 'meilleur' (adj.) and 'mieux' (adv.).",
          "In superlatives, translate 'in the world / in the class' with 'du monde / de la classe' (using 'de', NEVER 'dans').",
          "Never write 'Le plus tu étudies, le plus tu réussis' — drop 'le': 'Plus tu étudies, plus tu réussis'."
        ],
        checks: [
          { q: "Complete: 'Ils ont acheté un ___ appartement près du parc.'", opts: ["nouveau", "nouvel", "nouvelle"], ans: "nouvel", why: "Before a masculine singular noun starting with a vowel (appartement), nouveau becomes nouvel." },
          { q: "How do you say 'She sings better than me'?", opts: ["Elle chante plus bien que moi.", "Elle chante meilleure que moi.", "Elle chante mieux que moi."], ans: "Elle chante mieux que moi.", why: "Modifying the verb chanter requires the comparative adverb 'mieux'." }
        ]
      },
      {
        id: 'fr-pc-imparfait',
        level: 'A2',
        category: 'Past Tenses',
        title: '5. Passé Composé vs. Imparfait',
        summary: 'Choose effortlessly between foreground completed events (Passé Composé) and background states/habits (Imparfait), with airtight participle agreement.',
        rules: [
          { tag: 'PC Formation', rule: 'Present tense of avoir or être + past participle (-er → -é, -ir → -i, -re → -u, plus core irregulars).', ex: 'Nous avons réservé les billets hier soir.', en: 'We booked the tickets last night.' },
          { tag: 'Être Motion Verbs', rule: '17 intransitive motion/state verbs take être (aller, venir, arriver, partir, entrer, sortir, monter, descendre, naître, mourir, rester, tomber, retourner, passer, devenir, revenir, rentrer).', ex: 'Elles sont arrivées tôt et sont restées deux heures.', en: 'They arrived early and stayed two hours.' },
          { tag: 'Transitive Switch', rule: 'Sortir, monter, descendre, passer, rentrer switch to AVOIR when they take a direct object!', ex: "J'ai sorti les poubelles et j'ai passé une bonne soirée.", en: 'I took out the trash and spent a great evening.' },
          { tag: 'Reflexive Être', rule: 'ALL pronominal/reflexive verbs use être in compound tenses; agree with the reflexive pronoun ONLY if it is a direct object.', ex: 'Elle s\'est levée tôt, mais elle s\'est lavé les mains.', en: 'She got up early, but she washed her hands.' },
          { tag: 'Preceding COD', rule: 'With avoir, the past participle agrees with a DIRECT object placed BEFORE the verb (pronoun le/la/les, relative que, or quel + noun).', ex: 'Les photos que tu m\'as envoyées sont superbes.', en: 'The photos that you sent me are superb.' },
          { tag: 'En No Agreement', rule: 'The past participle NEVER agrees with the pronoun "en" or an indirect object (lui/leur).', ex: "Des pommes ? J'en ai acheté deux kilos.", en: 'Apples? I bought two kilos of them.' },
          { tag: 'Imparfait Uses', rule: 'Use Imparfait for past habits ("used to"), ongoing actions ("was doing"), weather, clock time, age, physical descriptions & emotions.', ex: 'Quand j\'étais étudiant, il pleuvait souvent et je lisais au café.', en: 'When I was a student, it often rained and I used to read at the café.' },
          { tag: 'PC Uses', rule: 'Use Passé Composé for single completed events, bounded time frames (pendant trois ans), and sequential actions.', ex: 'Je marchais dans la rue quand j\'ai croisé mon ancien professeur.', en: 'I was walking down the street when I ran into my former teacher.' },
          { tag: 'Meaning Shifts', rule: 'PC vs. Imparfait shifts key verbs: j\'ai su (I found out) vs. je savais (I knew); j\'ai voulu (I tried/decided) vs. je voulais (I wanted).', ex: "J'ai connu Paul à Madrid en 2022.", en: 'I met Paul in Madrid in 2022.' },
          { tag: 'Venais de', rule: 'Imparfait of venir + de + inf. = "had just done" in a past story.', ex: 'Il venait de fermer son ordinateur quand le téléphone a sonné.', en: 'He had just shut his laptop when the phone rang.' },
          { tag: 'Il y a = Ago', rule: 'Il y a + time duration placed with Passé Composé means "ago".', ex: 'Nous avons déménagé à Bordeaux il y a trois ans.', en: 'We moved to Bordeaux three years ago.' }
        ],
        headers: ['Aspect', 'Passé Composé (Foreground)', 'Imparfait (Background)'],
        rows: [
          ['Core function', 'Completed event, change, sequence', 'Scene, description, habit, ongoing action'],
          ['Time markers', 'hier, soudain, tout à coup, une fois, en 2024', 'toujours, souvent, chaque été, d\'habitude, pendant que'],
          ['Duration', 'Bounded: J\'ai vécu à Lyon pendant 2 ans.', 'Unbounded/ongoing: À l\'époque, je vivais à Lyon.'],
          ['Interruption', 'Event that interrupts: ...quand le train est arrivé.', 'Ongoing backdrop: J\'attendais sur le quai...'],
          ['Savoir / Connaître', 'J\'ai su (found out) / J\'ai connu (met)', 'Je savais (knew) / Je connaissais (knew/was familiar)']
        ],
        traps: [
          "Never say 'Je suis sorti la valise' — with a direct object, sortir takes avoir: 'J'ai sorti la valise'.",
          "No agreement in 'Elles se sont parlé' or 'Elle s'est téléphoné' because parler à / téléphoner à take INDIRECT objects!",
          "Do not use Imparfait with a counted number of times ('Je suis allé trois fois à Nice', NOT 'J'allais trois fois')."
        ],
        checks: [
          { q: "Complete: 'Les lettres que j'ai ___ hier sont déjà arrivées.'", opts: ["écrit", "écrite", "écrites"], ans: "écrites", why: "Feminine plural direct object 'les lettres' precedes the avoir verb via 'que'." },
          { q: "Choose the right verb: 'Nous ___ une excellente semaine en Bretagne.'", opts: ["sommes passés", "avons passé", "passions"], ans: "avons passé", why: "Passer + direct object (une semaine = to spend time) takes avoir." }
        ]
      },
      {
        id: 'fr-pronouns',
        level: 'A2',
        category: 'Pronouns',
        title: '6. Object Pronouns, Y, En & Exact Word Order',
        summary: 'Replace nouns seamlessly with COD, COI, y, en, and stressed pronouns, and lock in pre-verb and imperative pronoun order.',
        rules: [
          { tag: 'COD (Direct)', rule: 'me, te, le/la/l\', nous, vous, les replace direct objects (no preposition between verb and noun).', ex: 'Tu connais cette rue ? — Oui, je la connais bien.', en: 'Do you know this street? — Yes, I know it well.' },
          { tag: 'COI (Indirect)', rule: 'me, te, lui, nous, vous, leur replace à + PERSON (parler à, donner à, écrire à, répondre à, téléphoner à).', ex: 'Je lui écris un message chaque semaine.', en: 'I write him/her a message every week.' },
          { tag: 'Y (à + Thing/Place)', rule: 'y replaces à/en/dans/sur/chez + place, OR à + inanimate thing/idea (penser à, s\'intéresser à, participer à).', ex: "Tu penses à ton voyage ? — Oui, j'y pense souvent.", en: 'Are you thinking about your trip? — Yes, I think about it often.' },
          { tag: 'Person Trap with à', rule: 'With penser à / tenir à / faire attention à + PERSON, use stressed pronoun (à lui, à elle), NEVER y or lui!', ex: 'Je pense souvent à elle (NOT je lui pense).', en: 'I often think about her.' },
          { tag: 'En (de / Quantity)', rule: 'en replaces de + thing, partitive nouns (du/de la/des), and quantified nouns — keep the number/adverb at the end!', ex: "Des billets ? J'en ai réservé deux.", en: 'Tickets? I booked two of them.' },
          { tag: '5-Column Order', rule: 'Before a verb/infinitive: (1) me/te/se/nous/vous → (2) le/la/les → (3) lui/leur → (4) y → (5) en.', ex: 'Il nous les a déjà expliqués ; elle le lui en a parlé.', en: 'He already explained them to us; she spoke to him about it.' },
          { tag: 'Infinitive Placement', rule: 'With two verbs (modal/futur proche + infinitive), place the pronoun directly before the INFINITIVE.', ex: 'Je vais lui téléphoner et je peux t\'aider.', en: 'I am going to call him and I can help you.' },
          { tag: 'Affirmative Imp.', rule: 'In affirmative imperatives, pronouns move AFTER the verb with hyphens: le/la/les → moi/toi/lui/nous/vous/leur → y → en.', ex: 'Donne-le-moi ! Parlez-lui-en ! Vas-y !', en: 'Give it to me! Talk to him about it! Go ahead!' },
          { tag: 'Negative Imp.', rule: 'In negative imperatives, pronouns return to normal pre-verb order (ne me le donne pas!).', ex: "Ne lui en parle pas et n'y va pas seul.", en: "Don't talk to him about it and don't go there alone." },
          { tag: 'Imperative + -s', rule: '-er imperatives (and va) restore their final -s directly before y or en (Manges-en ! Vas-y ! Penses-y !).', ex: 'Vas-y sans attendre et parles-en au directeur.', en: 'Go ahead without waiting and talk to the director about it.' },
          { tag: 'Stressed Pronouns', rule: 'moi, toi, lui, elle, nous, vous, eux, elles follow prepositions (avec eux, chez moi), c\'est, comparisons, and emphasis.', ex: 'Moi, je viens avec eux chez toi.', en: 'Me, I am coming with them to your place.' }
        ],
        headers: ['Col 1', 'Col 2 (COD)', 'Col 3 (COI)', 'Col 4', 'Col 5'],
        rows: [
          ['me / te / se / nous / vous', 'le / la / l\' / les', 'lui / leur', 'y', 'en'],
          ['Il me le donne.', 'Je la leur envoie.', 'Tu lui en parles.', 'Il y en a trois.', 'Je m\'y habitue.']
        ],
        traps: [
          "Never put 'lui' before 'le/la/les' — say 'Je le lui donne', NEVER 'Je lui le donne' (opposite of 'me le').",
          "Never write 'Je vais y aller' -> acceptable, though 'J'y vais' is preferred; never say 'J'y vais y aller'.",
          "In affirmative commands, 'me/te' become 'moi/toi' (Regarde-moi !), EXCEPT before y/en (Donne-m'en !)."
        ],
        checks: [
          { q: "Replace the objects in 'Je donne la clé à Paul':", opts: ["Je lui la donne.", "Je la lui donne.", "Je l'y donne."], ans: "Je la lui donne.", why: "Column 2 (le/la/les) always precedes Column 3 (lui/leur)." },
          { q: "Choose the correct affirmative command for 'Go there!':", opts: ["Va-y !", "Vas-y !", "Y va !"], ans: "Vas-y !", why: "'Va' restores its -s before 'y' for smooth liaison." }
        ]
      },
      {
        id: 'fr-future-tenses',
        level: 'A2',
        category: 'Verbs & Tenses',
        title: '7. Future Tenses (Proche, Simple & Antérieur)',
        summary: 'Distinguish planned near future (Futur Proche), objective/distant future (Futur Simple), and future-completed actions (Futur Antérieur).',
        rules: [
          { tag: 'Futur Proche', rule: 'Present of aller + infinitive expresses imminent, already-decided, or concrete plans.', ex: 'Je vais appeler le client dès la fin de cette réunion.', en: 'I am going to call the client right after this meeting.' },
          { tag: 'Futur Simple', rule: 'Take the full infinitive (drop final -e on -re verbs) + -ai, -as, -a, -ons, -ez, -ont.', ex: 'Nous visiterons Strasbourg et vous prendrez le train.', en: 'We will visit Strasbourg and you will take the train.' },
          { tag: 'Core Irreg Stems', rule: 'Memorize the key irregular future stems (all end in -r): ser-, aur-, ir-, fer-, saur-, verr-, pourr-, voudr-, devr-, viendr-, tiendr-, enverr-, faudr-, vaudr-.', ex: 'Il faudra partir tôt pour que tout soit prêt ; nous serons à l\'heure.', en: 'We will need to leave early; we will be on time.' },
          { tag: 'Double -rr-', rule: 'Watch the double r in: je pourrai, je verrai, je courrai, je mourrai, j\'enverrai.', ex: 'Je vous enverrai le dossier complet demain matin.', en: 'I will send you the complete file tomorrow morning.' },
          { tag: 'Quand + Futur', rule: 'CRITICAL RULE: After quand, lorsque, dès que, aussitôt que, tant que, French MUST use Futur Simple (never present!) when referring to the future.', ex: 'Quand tu arriveras à la gare, envoie-moi un message.', en: 'When you arrive at the station, send me a message.' },
          { tag: 'Si + Présent', rule: 'Never use Futur Simple directly after hypothetical "si" — use Présent in the si-clause and Futur in the main clause.', ex: 'Si tu révises chaque jour, tu réussiras facilement.', en: 'If you review every day, you will succeed easily.' },
          { tag: 'Futur Antérieur', rule: 'Futur Simple of avoir/être + past participle = "will have done" (anteriority before another future event).', ex: 'Dès que j\'aurai terminé ce chapitre, je ferai une pause.', en: 'As soon as I have finished this chapter, I will take a break.' },
          { tag: 'FA Conjecture', rule: 'Futur Antérieur can also express a likely assumption about a past event ("must have").', ex: 'Il n\'est pas là ? Il aura sûrement oublié notre rendez-vous.', en: "He isn't here? He must have forgotten our appointment." },
          { tag: 'Dans vs En', rule: 'Dans + time = "in X time from now" (future); En + time = duration needed to complete an action.', ex: 'Le train part dans dix minutes et fait le trajet en deux heures.', en: 'The train leaves in ten minutes and makes the trip in two hours.' },
          { tag: 'Futur dans le Passé', rule: 'When narrating a future plan from a past viewpoint, Futur Simple shifts to Conditionnel Présent.', ex: 'Il m\'a promis qu\'il arriverait avant midi.', en: 'He promised me he would arrive before noon.' }
        ],
        headers: ['Infinitive', 'Future Stem', 'je Form', 'nous Form'],
        rows: [
          ['être / avoir', 'ser- / aur-', 'je serai / j\'aurai', 'nous serons / aurons'],
          ['aller / faire', 'ir- / fer-', 'j\'irai / je ferai', 'nous irons / ferons'],
          ['pouvoir / vouloir', 'pourr- / voudr-', 'je pourrai / je voudrai', 'nous pourrons / voudrons'],
          ['voir / envoyer', 'verr- / enverr-', 'je verrai / j\'enverrai', 'nous verrons / enverrons'],
          ['savoir / devoir', 'saur- / devr-', 'je saurai / je devrai', 'nous saurons / devrons'],
          ['venir / tenir', 'viendr- / tiendr-', 'je viendrai / je tiendrai', 'nous viendrons / tiendrons']
        ],
        traps: [
          "English speakers often say 'Quand j'arrive demain...' — always use the future: 'Quand j'arriverai demain...'.",
          "Do not confuse 'je serai' (future: I will be) with 'je serais' (conditional: I would be); pay attention to the -s in writing.",
          "After 'si' meaning 'whether' (indirect question), future IS allowed: 'Je ne sais pas s'il viendra demain.'"
        ],
        checks: [
          { q: "Complete: 'Dès que nous ___ les résultats, nous vous appellerons.'", opts: ["recevons", "recevrons", "recevrions"], ans: "recevrons", why: "Temporal conjunctions (dès que, quand, lorsque) require Future for future actions." },
          { q: "Choose the correct future stem of 'envoyer':", opts: ["j'envoyerai", "j'enverrai", "j'envoirai"], ans: "j'enverrai", why: "Envoyer has the irregular double-r future stem 'enverr-'." }
        ]
      },
      {
        id: 'fr-relatives',
        level: 'B1',
        category: 'Clauses & Pronouns',
        title: '8. Relative Pronouns (Qui, Que, Où, Dont, Lequel)',
        summary: 'Link clauses smoothly without repetition using simple, compound, and indefinite relative pronouns.',
        rules: [
          { tag: 'Qui (Subject)', rule: 'Use qui as the SUBJECT of the relative clause — it is followed directly by a verb (or object pronoun + verb) and NEVER elides.', ex: "C'est un collègue qui parle quatre langues.", en: 'He is a colleague who speaks four languages.' },
          { tag: 'Que (Object)', rule: 'Use que (qu\' before vowel) as the DIRECT OBJECT — it is followed by a new subject + verb and can NEVER be omitted in French!', ex: 'Le film que nous avons vu hier était captivant.', en: 'The movie (that) we saw yesterday was captivating.' },
          { tag: 'Où (Place/Time)', rule: 'Use où for places ("where") AND time expressions ("when": le jour où, l\'année où, le moment où).', ex: "Je me souviens du jour où nous sommes arrivés à Nice.", en: 'I remember the day (when) we arrived in Nice.' },
          { tag: 'Dont (de + Noun)', rule: 'Use dont to replace ANY phrase starting with de: parler de, avoir besoin de, être fier de, se souvenir de, or possession ("whose").', ex: "Voici l'outil dont j'ai besoin pour l'audit.", en: 'Here is the tool (that) I need for the audit.' },
          { tag: 'Dont Possession', rule: 'When dont means "whose", keep the definite article (le/la/les) on the possessed noun and keep normal S-V-O order.', ex: "C'est une écrivaine dont j'admire beaucoup le style.", en: 'She is a writer whose style I greatly admire.' },
          { tag: 'Ce qui / Ce que', rule: 'When there is no specific noun antecedent ("what / that which"), use ce qui (subject), ce que (object), ce dont (de).', ex: 'Dis-moi ce qui te préoccupe et ce dont tu as besoin.', en: 'Tell me what worries you and what you need.' },
          { tag: 'Lequel + Prep', rule: 'After prepositions (avec, dans, sur, pour, sans) referring to THINGS, use lequel / laquelle / lesquels / lesquelles.', ex: 'La table sur laquelle j\'ai posé le dossier est libre.', en: 'The table on which I placed the file is free.' },
          { tag: 'Auquel / Duquel', rule: 'Contract à + lequel → auquel / auxquels / auxquelles (à laquelle stays uncontracted); de + lequel → duquel / desquels / desquelles.', ex: 'Le projet auquel nous participons commence en mai.', en: 'The project in which we are participating starts in May.' },
          { tag: 'Prep + Qui', rule: 'After prepositions referring to PEOPLE, prefer qui (avec qui, pour qui, chez qui) — though lequel is also grammatical.', ex: "C'est l'architecte avec qui nous collaborons.", en: 'That is the architect with whom we collaborate.' },
          { tag: 'Compound Prep + Duquel', rule: 'After compound prepositions ending in de (à côté de, près de, au sujet de, grâce à), use duquel/de laquelle — NEVER dont!', ex: 'Le parc près duquel j\'habite est ouvert jusqu\'à minuit.', en: 'The park near which I live is open until midnight.' }
        ],
        headers: ['Pronoun', 'Function', 'Antecedent', 'Example'],
        rows: [
          ['qui', 'Subject (or Prep + Person)', 'People & Things', 'Le train qui part à 8h est direct.'],
          ['que / qu\'', 'Direct Object (never omitted)', 'People & Things', 'Le rapport que j\'ai relu est prêt.'],
          ['où', 'Place or Time', 'Places & Dates', 'L\'année où j\'ai appris le français.'],
          ['dont', 'Replaces de + noun / whose', 'People & Things', 'Le sujet dont nous parlons.'],
          ['ce qui / ce que / ce dont', 'Indefinite "what / which"', 'Whole clause / none', 'Il a réussi, ce qui m\'a ravi.'],
          ['auquel / à laquelle', 'à + Thing', 'Things', 'L\'examen auquel il se prépare.']
        ],
        traps: [
          "Never omit 'que' like English omits 'that' ('Le livre j'ai lu' is ALWAYS wrong — say 'Le livre que j'ai lu').",
          "Never use 'quand' as a relative pronoun after 'le jour / le moment / l'année' — always use 'où' ('le jour où').",
          "Never use 'dont' after a compound preposition like 'à côté de' or 'au milieu de' — use 'à côté duquel'."
        ],
        checks: [
          { q: "Complete: 'C'est la compétence ___ les recruteurs ont le plus besoin.'", opts: ["que", "dont", "laquelle"], ans: "dont", why: "'Avoir besoin de' takes 'de', so the relative pronoun must be 'dont'." },
          { q: "Complete: 'La conférence ___ j'ai assisté était passionnante.'", opts: ["dont", "où", "à laquelle"], ans: "à laquelle", why: "'Assister à' + feminine thing (la conférence) requires 'à laquelle'." }
        ]
      },
      {
        id: 'fr-conditional-si',
        level: 'B1',
        category: 'Hypotheticals',
        title: '9. Conditional Mood & Si-Clause Architecture',
        summary: 'Form Conditionnel Présent and Passé, deploy all three si-clause patterns cleanly, and use conditional for politeness, advice, and press hedging.',
        rules: [
          { tag: 'Cond. Présent', rule: 'Take the EXACT Futur Simple stem + Imparfait endings (-ais, -ais, -ait, -ions, -iez, -aient).', ex: 'Je voudrais réserver une table et nous aimerions rester près de la fenêtre.', en: 'I would like to book a table and we would like to sit near the window.' },
          { tag: 'Cond. Passé', rule: 'Conditionnel présent of avoir/être + past participle = "would have done" (regrets, missed opportunities, reproach).', ex: "J'aurais dû vérifier l'horaire avant de partir.", en: 'I should have checked the schedule before leaving.' },
          { tag: 'Si Type 1 (Likely)', rule: 'Si + Présent → Présent, Futur Simple, or Impératif (real, likely conditions).', ex: 'Si tu as le temps demain, appelle-moi !', en: 'If you have time tomorrow, call me!' },
          { tag: 'Si Type 2 (Unreal Now)', rule: 'Si + Imparfait → Conditionnel Présent (hypothetical/contrary-to-fact present or future).', ex: 'Si j\'habitais à Paris, j\'irais au théâtre chaque semaine.', en: 'If I lived in Paris, I would go to the theater every week.' },
          { tag: 'Si Type 3 (Unreal Past)', rule: 'Si + Plus-que-parfait → Conditionnel Passé (counterfactual past).', ex: 'Si nous avions réservé plus tôt, nous aurions payé moins cher.', en: 'If we had booked earlier, we would have paid less.' },
          { tag: 'Mixed Si-Clause', rule: 'Past cause with present consequence: Si + Plus-que-parfait → Conditionnel Présent.', ex: 'Si tu avais dormi huit heures, tu ne serais pas fatigué aujourd\'hui.', en: 'If you had slept eight hours, you wouldn\'t be tired today.' },
          { tag: 'Polite Softener', rule: 'Use je voudrais, pourriez-vous, auriez-vous, j\'aimerais to sound genuinely polite in France.', ex: 'Pourriez-vous me transmettre la facture par e-mail ?', en: 'Could you send me the invoice by email?' },
          { tag: 'Advice Modals', rule: 'Tu devrais (you should), il vaudrait mieux (it would be better), tu aurais pu (you could have).', ex: 'Tu devrais écouter un podcast de dix minutes chaque matin.', en: 'You should listen to a ten-minute podcast every morning.' },
          { tag: 'Journalistic Cond.', rule: 'French press uses Conditionnel to report unverified claims ("reportedly / allegedly").', ex: "L'accord serait signé dès la fin de la semaine.", en: 'The agreement is reportedly set to be signed by the end of the week.' },
          { tag: 'Au cas où', rule: 'Au cas où ("in case") ALWAYS takes the Conditionnel (never the present or subjunctive!).', ex: 'Prends un parapluie au cas où il pleuvrait cet après-midi.', en: 'Take an umbrella in case it rains this afternoon.' },
          { tag: 'Si Elision', rule: 'Si elides ONLY before il and ils (s\'il, s\'ils) — NEVER before elle or on (si elle, si on).', ex: "S'il vient et si elle accepte, nous partirons à midi.", en: 'If he comes and if she accepts, we will leave at noon.' }
        ],
        headers: ['Si-Clause Type', 'If-Clause (Si + ...)', 'Main Clause', 'Example'],
        rows: [
          ['Type 1 (Real)', 'Présent', 'Futur / Présent / Impératif', 'S\'il fait beau, nous marcherons.'],
          ['Type 2 (Hypothetical)', 'Imparfait', 'Conditionnel Présent', 'Si j\'avais le choix, je partirais.'],
          ['Type 3 (Past Unreal)', 'Plus-que-parfait', 'Conditionnel Passé', 'Si tu m\'avais prévenu, je serais venu.'],
          ['Mixed (Past → Now)', 'Plus-que-parfait', 'Conditionnel Présent', 'S\'il avait étudié, il parlerait mieux.']
        ],
        traps: [
          "Golden rule: 'Les si n'aiment pas les -rais!' — NEVER put conditional directly after hypothetical 'si' ('Si j'aurais' is a classic error).",
          "Never write 's'elle' — 'si' ONLY elides before 'il' and 'ils' ('s'il', 's'ils', 'si elle').",
          "Remember 'au cas où' governs Conditionnel, not Subjunctive: 'au cas où tu aurais besoin d'aide'."
        ],
        checks: [
          { q: "Complete: 'Si j'___ plus de temps libre, j'apprendrais le piano.'", opts: ["aurais", "avais", "ai"], ans: "avais", why: "Type 2 hypothetical si-clauses require Imparfait after 'si' and Conditionnel in the main clause." },
          { q: "Complete: 'Note mon numéro au cas où tu ___ en retard.'", opts: ["serais", "sois", "es"], ans: "serais", why: "'Au cas où' always governs the Conditional mood in French." }
        ]
      },
      {
        id: 'fr-prepositions',
        level: 'B1',
        category: 'Prepositions',
        title: '10. Prepositions of Geography, Time & Verb Governance',
        summary: 'Stop guessing between en/au/aux/à/de for countries and cities, time prepositions, and which verbs require à, de, or zero preposition before an infinitive.',
        rules: [
          { tag: 'Cities & Islands', rule: 'Use à (to/in) and de (from) before cities and most small islands (à Paris, à Lyon, à Cuba, de Tokyo).', ex: 'Elle travaille à Nantes et revient de Marseille.', en: 'She works in Nantes and is coming back from Marseille.' },
          { tag: 'Fem / Vowel Countries', rule: 'Feminine countries (ending in -e, except le Mexique/le Cambodge/le Mozambique/le Zimbabwe) and vowel-start countries take en (to/in) and de/d\' (from).', ex: 'Nous partons en Espagne, en Allemagne et en Iran.', en: 'We are leaving for Spain, Germany, and Iran.' },
          { tag: 'Masc Countries', rule: 'Masculine consonant-start countries take au (to/in) and du (from); plural countries take aux / des.', ex: 'Il vit au Japon, voyage au Canada et vient des États-Unis.', en: 'He lives in Japan, travels to Canada, and comes from the US.' },
          { tag: 'Chez', rule: 'Use chez + person, profession, or company/brand for "at/to someone\'s place" (never à le médecin!).', ex: 'Je vais chez le dentiste, puis je dîne chez mes parents.', en: 'I am going to the dentist, then having dinner at my parents\' place.' },
          { tag: 'Time Preps', rule: 'depuis (ongoing since), pendant (completed span), pour (planned future), dans (in X from now), en (time required to complete).', ex: 'Il vit ici depuis 5 ans et a écrit ce livre en 6 mois.', en: 'He has lived here for 5 years and wrote this book in 6 months.' },
          { tag: 'Verb + Zero + Inf', rule: 'No preposition after: aimer, aller, devoir, espérer, faire, falloir, laisser, oser, penser, pouvoir, préférer, savoir, sembler, venir, vouloir.', ex: 'J\'espère pouvoir venir te voir dimanche.', en: 'I hope to be able to come see you on Sunday.' },
          { tag: 'Verb + à + Inf', rule: 'Key verbs taking à + inf.: aider à, apprendre à, arriver à (manage), chercher à, commencer à, continuer à, hésiter à, inviter à, réussir à, tenir à, s\'habituer à.', ex: 'Il apprend à coder et réussit à résoudre le bug.', en: 'He is learning to code and manages to fix the bug.' },
          { tag: 'Verb + de + Inf', rule: 'Key verbs taking de + inf.: accepter de, arrêter de, choisir de, conseiller de, décider de, essayer de, éviter de, finir de, oublier de, permettre de, promettre de, refuser de, risquer de.', ex: "J'ai décidé d'essayer de lire vingt pages chaque soir.", en: 'I decided to try to read twenty pages every evening.' },
          { tag: 'Il est + Adj + de', rule: 'Impersonal "Il est + adj. + DE + inf.", vs. specific subject "Ce livre est + adj. + À + inf."!', ex: "Il est facile de comprendre ce texte — ce texte est facile à comprendre.", en: 'It is easy to understand this text — this text is easy to understand.' },
          { tag: 'Jouer à vs de', rule: 'Jouer à + sports/games (jouer au tennis, aux échecs); Jouer de + musical instruments (jouer du piano, de la guitare).', ex: 'Elle joue au football le samedi et joue du violon le soir.', en: 'She plays soccer on Saturdays and plays the violin in the evening.' }
        ],
        headers: ['Category', 'Rule', 'Examples'],
        rows: [
          ['Cities', 'à (in/to) · de (from)', 'à Lyon, à Berlin · de Madrid'],
          ['Fem. / Vowel Countries', 'en (in/to) · de / d\' (from)', 'en France, en Italie, en Israël'],
          ['Masc. / Plural Countries', 'au / aux · du / des', 'au Portugal, au Maroc, aux Pays-Bas'],
          ['Verbs + à + inf.', 'effort, starting, helping, succeeding', 'apprendre à, réussir à, aider à, hésiter à'],
          ['Verbs + de + inf.', 'deciding, stopping, trying, refusing', 'décider de, essayer de, éviter de, oublier de'],
          ['Impersonal vs Specific Adj.', 'Il est + adj + DE vs C\'est + adj + À', 'Il est difficile de lire / C\'est difficile à lire']
        ],
        traps: [
          "Always say 'chez le médecin / chez le coiffeur / chez moi' — NEVER 'à le médecin'.",
          "Classic DELF trap: 'Il est important DE réviser' (impersonal) vs. 'Cette règle est facile À retenir' (referring back to a specific noun).",
          "Mexico (le Mexique) ends in -e yet is MASCULINE: say 'au Mexique', not 'en Mexique'."
        ],
        checks: [
          { q: "Complete: 'Il est très utile ___ pratiquer à voix haute.'", opts: ["à", "de", "pour"], ans: "de", why: "Impersonal 'Il est + adjective + de + infinitive' always uses 'de'." },
          { q: "Complete: 'Elle a enfin réussi ___ obtenir son visa pour aller ___ Japon.'", opts: ["de / en", "à / au", "à / en"], ans: "à / au", why: "'Réussir à + inf.' and masculine country 'au Japon'." }
        ]
      },
      {
        id: 'fr-subjunctive',
        level: 'B1',
        category: 'Moods',
        title: '11. The Subjunctive Mood (Subjonctif Présent & Passé)',
        summary: 'Form regular and irregular subjunctives, recognize every WEIRDO & conjunction trigger, and know the exact borders where Indicative wins.',
        rules: [
          { tag: 'Regular Stem', rule: 'Take the 3rd-person plural present (ils parlent → parl-, ils finissent → finiss-) + -e, -es, -e, -ions, -iez, -ent.', ex: 'Il faut que tu finisses avant que nous partions.', en: 'You must finish before we leave.' },
          { tag: 'Two-Stem Verbs', rule: 'Verbs with a different nous-present stem (prendre, venir, boire, devoir, voir) use the nous stem for nous/vous (que je vienne / que nous venions).', ex: 'Je veux que tu prennes ton temps et que nous prenions la bonne décision.', en: 'I want you to take your time and for us to make the right decision.' },
          { tag: '7 Super Irregulars', rule: 'Memorize: être (sois/soyons), avoir (aie/ayons), aller (aille/allions), faire (fasse), pouvoir (puisse), savoir (sache), vouloir (veuille/voulions), falloir (faille).', ex: 'Je suis ravi que vous soyez là et que vous puissiez participer.', en: 'I am delighted that you are here and that you can participate.' },
          { tag: 'Will & Necessity', rule: 'Vouloir que, souhaiter que, exiger que, demander que, il faut que, il est essentiel/important que → Subjunctive.', ex: 'Il est indispensable que chaque candidat présente sa pièce d\'identité.', en: 'It is essential that each candidate present their ID.' },
          { tag: 'Emotion & Judgment', rule: 'Être content/triste/surpris/désolé que, regretter que, craindre que, avoir peur que, il est dommage/normal que → Subjunctive.', ex: 'Je regrette que la réunion ait été annulée.', en: 'I regret that the meeting was canceled.' },
          { tag: 'Doubt vs Certainty', rule: 'Douter que, il est peu probable que, ne pas être sûr que → Subjunctive; être sûr/certain que, il est évident/probable que → Indicative.', ex: 'Je doute qu\'il vienne, mais il est probable qu\'elle acceptera.', en: 'I doubt he will come, yet it is likely she will accept.' },
          { tag: 'Penser / Croire', rule: 'Affirmative penser/croire/trouver que takes INDICATIVE; negative or inverted-question form triggers SUBJUNCTIVE.', ex: "Je pense qu'il a raison, mais je ne pense pas qu'il soit prêt.", en: "I think he is right, but I don't think he is ready." },
          { tag: 'Mandatory Conj.', rule: 'Always Subjunctive after: bien que, quoique, pour que, afin que, avant que, sans que, à moins que, jusqu\'à ce que, à condition que, pourvu que.', ex: 'Bien que le délai soit court, nous livrerons le dossier à temps.', en: 'Although the deadline is short, we will deliver the file on time.' },
          { tag: 'Same-Subject Trap', rule: 'NEVER use que + subjunctive when both clauses share the same subject — switch to infinitive (pour + inf., avant de + inf., sans + inf., afin de + inf.).', ex: 'Il étudie chaque soir afin de réussir (NOT afin qu\'il réussisse).', en: 'He studies every evening in order to succeed.' },
          { tag: 'Superlative / Seul', rule: 'Relative clauses after a superlative, le seul, l\'unique, le premier, le dernier, or indefinite negation (personne qui, rien qui) trigger Subjunctive.', ex: "C'est le meilleur professeur que j'aie jamais eu.", en: 'He is the best teacher I have ever had.' },
          { tag: 'Subjonctif Passé', rule: 'Subjunctive of avoir/être + past participle expresses an action completed BEFORE the main verb.', ex: 'Je suis content que tu aies réussi ton examen !', en: 'I am glad that you passed your exam!' }
        ],
        headers: ['Verb', 'je / tu / il', 'nous / vous', 'ils / elles'],
        rows: [
          ['être', 'sois / sois / soit', 'soyons / soyez', 'soient'],
          ['avoir', 'aie / aies / ait', 'ayons / ayez', 'aient'],
          ['faire', 'fasse / fasses / fasse', 'fassions / fassiez', 'fassent'],
          ['pouvoir / savoir', 'puisse / sache', 'puissions / sachions', 'puissent / sachent'],
          ['aller / vouloir', 'aille / veuille', 'allions / voulions', 'aillent / veuillent'],
          ['venir / prendre', 'vienne / prenne', 'venions / prenions', 'viennent / prennent']
        ],
        traps: [
          "'Espérer que' takes the INDICATIVE in affirmative statements ('J'espère que tu viendras', NOT 'que tu viennes').",
          "'Il est probable que' takes Indicative; 'il est possible que' takes Subjunctive!",
          "Formal French uses Indicative after 'après que' ('après qu'il est arrivé') and Subjunctive after 'avant que' ('avant qu'il n'arrive')."
        ],
        checks: [
          { q: "Complete: 'Bien qu'il ___ beaucoup de travail, il nous aide toujours.'", opts: ["a", "ait", "aura"], ans: "ait", why: "'Bien que' always governs the Subjunctive (avoir -> il ait)." },
          { q: "Complete: 'J'espère que tout ___ bien demain.'", opts: ["soit", "ira", "aille"], ans: "ira", why: "Affirmative 'espérer que' takes the Indicative (future 'ira'), not Subjunctive." }
        ]
      },
      {
        id: 'fr-pqp-reported',
        level: 'B2',
        category: 'Narrative & Speech',
        title: '12. Plus-que-parfait, Concordance & Reported Speech',
        summary: 'Sequence past events with Plus-que-parfait and backshift tenses, pronouns, and time markers accurately in indirect speech.',
        rules: [
          { tag: 'PQP Formation', rule: 'Imparfait of avoir/être + past participle expresses an action already completed BEFORE another past event ("had done").', ex: 'Quand je suis arrivé, le train était déjà parti.', en: 'When I arrived, the train had already left.' },
          { tag: 'PQP Agreement', rule: 'Same agreement rules as Passé Composé: être agrees with subject; avoir agrees with a preceding direct object.', ex: 'Elle a relu les notes qu\'elle avait prises la veille.', en: 'She reread the notes she had taken the day before.' },
          { tag: 'Present Intro', rule: 'When the reporting verb is in Présent or Futur (Il dit que...), DO NOT backshift the verb tense!', ex: 'Elle dit qu\'elle viendra demain et qu\'elle a fini.', en: 'She says she will come tomorrow and that she has finished.' },
          { tag: 'Past Backshift', rule: 'When the reporting verb is in the past (Il a dit / Il disait que...): Présent → Imparfait; PC → Plus-que-parfait; Futur → Cond. Présent; Futur Antérieur → Cond. Passé.', ex: 'Il m\'a répondu qu\'il avait envoyé le dossier et qu\'il appellerait le lendemain.', en: 'He replied to me that he had sent the file and would call the next day.' },
          { tag: 'Unchanged Tenses', rule: 'Imparfait, Plus-que-parfait, Conditionnel, and Subjonctif stay unchanged in standard indirect speech.', ex: 'Elle a expliqué qu\'elle aimait ce quartier et qu\'elle voudrait y rester.', en: 'She explained that she liked this area and would like to stay there.' },
          { tag: 'Yes/No Indirect Q', rule: 'Convert direct yes/no questions with "si" (never "est-ce que" and no inversion!).', ex: 'Il m\'a demandé si j\'étais libre vendredi.', en: 'He asked me whether I was free Friday.' },
          { tag: 'What Indirect Q', rule: 'Qu\'est-ce qui → ce qui; Qu\'est-ce que / Que → ce que.', ex: 'Je me demande ce qui s\'est passé et ce qu\'il veut dire.', en: 'I wonder what happened and what he means.' },
          { tag: 'Imperative → de', rule: 'Convert commands in reported speech using "de + infinitive".', ex: 'Le professeur nous a conseillé de relire chaque phrase.', en: 'The teacher advised us to proofread every sentence.' },
          { tag: 'Time Marker Shifts', rule: 'In past reported speech: aujourd\'hui → ce jour-là; hier → la veille; demain → le lendemain; la semaine prochaine → la semaine suivante.', ex: 'Il a précisé qu\'il était arrivé la veille.', en: 'He specified that he had arrived the day before.' },
          { tag: 'Timeless Truths', rule: 'Universal facts or still-true present situations may optionally stay in the present tense.', ex: 'Le guide a rappelé que la Seine traverse Paris.', en: 'The guide reminded us that the Seine flows through Paris.' }
        ],
        headers: ['Direct Speech', 'Past Reported Speech (Il a dit que...)', 'Time Marker Shift'],
        rows: [
          ['Je travaille ici.', 'qu\'il travaillait là.', 'aujourd\'hui → ce jour-là'],
          ['J\'ai fini le rapport.', 'qu\'il avait fini le rapport.', 'hier → la veille'],
          ['Je partirai demain.', 'qu\'il partirait le lendemain.', 'demain → le lendemain'],
          ['Est-ce que tu viens ?', 'Il a demandé si je venais.', 'maintenant → alors / à ce moment-là'],
          ['Qu\'est-ce que tu fais ?', 'Il a demandé ce que je faisais.', 'dans deux jours → deux jours plus tard'],
          ['Ferme la porte !', 'Il m\'a dit de fermer la porte.', 'ici → là / là-bas']
        ],
        traps: [
          "Never keep 'est-ce que' or subject-verb inversion inside an indirect question ('Je ne sais pas où il habite', NEVER 'où habite-t-il').",
          "Never write 'Il a demandé qu'est-ce que je faisais' — always convert to 'ce que': 'Il a demandé ce que je faisais'.",
          "Remember 'si' (whether) elides before 'il/ils' ('Il a demandé s'il pleuvait')."
        ],
        checks: [
          { q: "Convert to past reported speech: Il m'a dit : « Je finirai demain. »", opts: ["Il m'a dit qu'il finira demain.", "Il m'a dit qu'il finirait le lendemain.", "Il m'a dit qu'il avait fini la veille."], ans: "Il m'a dit qu'il finirait le lendemain.", why: "Futur Simple backshifts to Conditionnel Présent, and demain shifts to le lendemain." },
          { q: "Complete: 'Elle m'a demandé ___ j'avais lu pour le cours.'", opts: ["qu'est-ce que", "que", "ce que"], ans: "ce que", why: "Direct 'Qu'est-ce que' becomes 'ce que' in indirect questions." }
        ]
      },
      {
        id: 'fr-passive-causative',
        level: 'B2',
        category: 'Voice & Idioms',
        title: '13. Passive Voice, Causative Faire & Impersonals',
        summary: 'Form clean passives with par/de, sound native by substituting on or reflexive passives, and master faire/laisser + infinitive.',
        rules: [
          { tag: 'Passive Formula', rule: 'Conjugate être in the target tense + past participle (which ALWAYS agrees with the subject!).', ex: 'La décision a été prise et les contrats seront signés demain.', en: 'The decision was made and the contracts will be signed tomorrow.' },
          { tag: 'Par vs De', rule: 'Introduce an action agent with "par"; use "de" with verbs of emotion, state, or description (aimé de, respecté de, entouré de, accompagné de).', ex: 'Ce parc est entouré d\'arbres et très apprécié des habitants.', en: 'This park is surrounded by trees and very appreciated by residents.' },
          { tag: 'Only Direct Objects', rule: 'French passive works ONLY with verbs that take a direct object — NEVER say "J\'ai été donné un livre" (say "On m\'a donné un livre")!', ex: 'On lui a offert un poste à Zurich.', en: 'He was offered a position in Zurich.' },
          { tag: 'On Replacement', rule: 'French strongly prefers active "on" over heavy agentless passives.', ex: 'On parle trois langues dans ce bureau.', en: 'Three languages are spoken in this office.' },
          { tag: 'Pronominal Passive', rule: 'Use reflexive "se + 3rd-person verb" for general rules, prices, and habitual processes.', ex: 'Ce mot s\'écrit avec un accent et ce vin se boit frais.', en: 'This word is spelled with an accent and this wine is drunk chilled.' },
          { tag: 'Causative Faire', rule: 'faire + infinitive = to have something done (by someone else) or to cause an action; the noun follows BOTH verbs.', ex: 'Je fais réparer mon vélo chez le mécanicien.', en: 'I am having my bike repaired at the mechanic\'s.' },
          { tag: 'Se Faire + Inf.', rule: 'se faire + infinitive = to have something done to/for oneself (or suffer an unwelcome event: se faire voler).', ex: 'Elle s\'est fait couper les cheveux avant l\'entretien.', en: 'She got her hair cut before the interview.' },
          { tag: 'Fait No Agreement', rule: 'CRITICAL RULE: The past participle "fait" followed directly by an infinitive is ALWAYS INVARIABLE (never faite/faits)!', ex: 'Les maisons qu\'ils ont fait construire sont écologiques.', en: 'The houses they had built are eco-friendly.' },
          { tag: 'Laisser + Inf.', rule: 'laisser + infinitive = to let/allow someone do something; se laisser + inf. = to let oneself be...', ex: 'Laisse-moi vérifier les chiffres avant d\'envoyer le mail.', en: 'Let me check the numbers before sending the email.' },
          { tag: 'Il s\'agit de', rule: 'Essential formal impersonal: il s\'agit de + noun/infinitive ("it is a matter of / it is about").', ex: 'Il s\'agit d\'une réforme majeure qui concerne tout le secteur.', en: 'It is a major reform that affects the entire sector.' }
        ],
        headers: ['Structure', 'Formula', 'Native Example'],
        rows: [
          ['Standard Passive', 'être (any tense) + p.p. (+ par/de)', 'Le pont a été inauguré par la maire.'],
          ['Active On (Preferred)', 'on + active verb', 'On m\'a conseillé ce manuel.'],
          ['Pronominal Passive', 'se + 3rd-person verb', 'Ces billets se vendent très vite.'],
          ['Causative Active', 'faire + infinitive (+ noun)', 'Nous faisons traduire le contrat.'],
          ['Causative Reflexive', 'se faire + infinitive (fait invariable!)', 'Elle s\'est fait livrer les livres.']
        ],
        traps: [
          "Never translate English indirect passives literally ('Je suis dit', 'Il a été demandé') — always switch to 'On m'a dit', 'On lui a demandé'.",
          "Never agree 'fait' before an infinitive ('Elle s'est fait remarquer', NEVER 'faite').",
          "Put the object AFTER the infinitive in causative faire: 'Je fais laver la voiture', NEVER 'Je fais la voiture laver'."
        ],
        checks: [
          { q: "Translate naturally: 'She was told the good news.'", opts: ["Elle a été dite la bonne nouvelle.", "On lui a annoncé la bonne nouvelle.", "Elle s'est dite la bonne nouvelle."], ans: "On lui a annoncé la bonne nouvelle.", why: "French cannot make an indirect object ('lui') the subject of a passive verb; use 'on'." },
          { q: "Choose the correct agreement: 'Elle s'est ___ expliquer la règle.'", opts: ["fait", "faite", "faits"], ans: "fait", why: "'Fait' directly preceding an infinitive is strictly invariable in French." }
        ]
      },
      {
        id: 'fr-connectors',
        level: 'B2',
        category: 'Discourse & Logic',
        title: '14. Logical Connectors, Concession & Argumentation',
        summary: 'Structure DELF B2 and DALF C1 essays with exact mood and noun-vs-clause governance across cause, consequence, contrast, concession, and purpose.',
        rules: [
          { tag: 'Cause (Clause)', rule: 'parce que (answers why), car (formal, never starts a sentence), puisque (known/obvious cause), comme (ALWAYS opens the sentence), étant donné que.', ex: 'Comme le vol était complet, nous avons pris le train.', en: 'Since the flight was full, we took the train.' },
          { tag: 'Cause (Noun)', rule: 'grâce à (positive), à cause de (negative), en raison de (neutral/formal), faute de (for lack of, bare noun).', ex: 'En raison des travaux, la station reste fermée faute d\'accès.', en: 'Due to construction, the station stays closed for lack of access.' },
          { tag: 'Consequence', rule: 'donc, alors, par conséquent, ainsi, c\'est pourquoi, d\'où (+ noun), de sorte que / si bien que (+ indicative for actual result).', ex: 'Les coûts ont baissé ; par conséquent, la marge s\'est améliorée.', en: 'Costs fell; consequently, the margin improved.' },
          { tag: 'Opposition', rule: 'mais, pourtant, cependant, toutefois, néanmoins, en revanche (balanced contrast), par contre (spoken), tandis que / alors que (+ indicative).', ex: 'Le trajet est plus long ; en revanche, il est beaucoup plus confortable.', en: 'The trip is longer; on the other hand, it is much more comfortable.' },
          { tag: 'Concession (Subj.)', rule: 'bien que, quoique, encore que + SUBJUNCTIVE; même si + INDICATIVE (never subjunctive after même si!).', ex: 'Même s\'il fait froid, nous sortons — bien qu\'il fasse froid, nous sortons.', en: 'Even if it is cold, we go out — although it is cold, we go out.' },
          { tag: 'Concession (Noun)', rule: 'malgré + noun, en dépit de + noun (NEVER write "malgré que" in formal exams!).', ex: 'Malgré la complexité du dossier, l\'accord a été conclu.', en: 'Despite the complexity of the file, the agreement was reached.' },
          { tag: 'Purpose', rule: 'pour / afin de / dans le but de / de peur de + INFINITIVE (same subject); pour que / afin que / de crainte que + SUBJUNCTIVE (different subjects).', ex: 'J\'explique lentement afin que tous les participants puissent suivre.', en: 'I explain slowly so that all participants can follow.' },
          { tag: 'Condition', rule: 'à condition que, pourvu que, à moins que (+ ne) → SUBJUNCTIVE; à condition de + INFINITIVE (same subject); sauf si + INDICATIVE.', ex: 'Nous maintiendrons la sortie à moins qu\'il ne pleuve.', en: 'We will keep the outing unless it rains.' },
          { tag: 'Structuring Essay', rule: 'Opening: tout d\'abord, en premier lieu; Balance: d\'une part... d\'autre part; Addition: de plus, en outre, par ailleurs; Closing: en somme, en définitive.', ex: 'D\'une part le projet crée des emplois ; d\'autre part il protège le climat.', en: 'On the one hand the project creates jobs; on the other it protects the climate.' },
          { tag: 'Nuance (Pour autant)', rule: 'ne...pas pour autant ("not for all that") adds high-level B2/C1 nuance when moderating a concession.', ex: 'L\'outil est rapide, mais il ne remplace pas pour autant l\'esprit critique.', en: 'The tool is fast, yet it does not replace critical thinking for all that.' }
        ],
        headers: ['Logic', '+ Noun / Infinitive', '+ Indicative Clause', '+ Subjunctive Clause'],
        rows: [
          ['Cause', 'grâce à, à cause de, en raison de, faute de', 'parce que, car, puisque, comme', 'non que (not because)'],
          ['Concession', 'malgré, en dépit de', 'même si, alors que, tandis que', 'bien que, quoique'],
          ['Purpose', 'pour, afin de, dans le but de (+ inf.)', '—', 'pour que, afin que, de peur que'],
          ['Condition', 'à condition de (+ inf.), sans (+ noun)', 'si, sauf si (+ ind.)', 'à condition que, à moins que, pourvu que'],
          ['Consequence', 'd\'où (+ noun), au point de (+ inf.)', 'donc, par conséquent, si bien que', 'de sorte que (goal), trop...pour que']
        ],
        traps: [
          "NEVER write 'malgré que' in DELF/DALF — use 'malgré + noun' or 'bien que + subjunctive'.",
          "'Même si' ALWAYS takes Indicative ('Même s'il pleut'), never Subjunctive.",
          "'Car' can NEVER open a sentence — start a causal sentence with 'Comme' or 'Puisque' instead."
        ],
        checks: [
          { q: "Choose the exam-correct concession:", opts: ["Malgré qu'il soit tard, nous continuons.", "Bien qu'il soit tard, nous continuons.", "Bien qu'il est tard, nous continuons."], ans: "Bien qu'il soit tard, nous continuons.", why: "Avoid 'malgré que'; use 'bien que + subjunctive'." },
          { q: "Complete: '___ les délais étaient courts, toute l'équipe s'est mobilisée.'", opts: ["Car", "Comme", "Grâce à"], ans: "Comme", why: "Only 'Comme' (or 'Puisque') naturally opens a causal clause at the start of a sentence." }
        ]
      },
      {
        id: 'fr-participles-gerondif',
        level: 'C1',
        category: 'Advanced Verb Forms',
        title: '15. Participe Présent, Gérondif & Adjectif Verbal',
        summary: 'Compress wordy relative and adverbial clauses into crisp C1 prose while separating invariable participles from agreeing verbal adjectives.',
        rules: [
          { tag: 'Formation', rule: 'Take the nous present stem + -ant (parlant, finissant, prenant); only 3 irregulars in all of French: étant (être), ayant (avoir), sachant (savoir).', ex: 'Sachant la vérité, elle a pris la bonne décision.', en: 'Knowing the truth, she made the right decision.' },
          { tag: 'Gérondif (en + -ant)', rule: 'en + participe présent expresses simultaneity ("while"), means ("by"), or condition ("if") — ALWAYS invariable.', ex: 'C\'est en forgeant qu\'on devient forgeron.', en: 'Practice makes perfect (lit. it is by forging that one becomes a blacksmith).' },
          { tag: 'Same-Subject Rule', rule: 'The Gérondif MUST share the exact same subject as the main verb to avoid dangling modifiers.', ex: 'En sortant du métro, j\'ai aperçu la librairie.', en: 'Leaving the metro, I spotted the bookstore.' },
          { tag: 'Tout en + -ant', rule: 'Add "tout" before "en + -ant" to emphasize sharp simultaneity or subtle concession ("while at the same time").', ex: 'Il écoute le débat tout en prenant des notes précises.', en: 'He listens to the debate while taking precise notes.' },
          { tag: 'Participe Présent (Verb)', rule: 'Without "en", Participe Présent acts as a concise formal equivalent of "qui + verb" or "comme + verb" — ALWAYS INVARIABLE.', ex: 'Les candidats ayant déjà validé le niveau B2 peuvent s\'inscrire.', en: 'Candidates who have already completed B2 may register.' },
          { tag: 'Adjectif Verbal', rule: 'When the -ant form describes a lasting quality (with no direct object or adverb of manner), it is an adjective and AGREES in gender & number!', ex: 'Ces explications sont très convaincantes et rassurantes.', en: 'These explanations are very convincing and reassuring.' },
          { tag: 'Spelling Splits', rule: 'Key participle (verb, invariable) vs. verbal adjective (agrees) spelling pairs: convainquant/convaincant, fatiguant/fatigant, négligeant/négligent, différant/différent, précédant/précédent, excellant/excellent.', ex: 'Un voyage fatigant (adj.) vs. Un travail fatiguant les yeux (verb).', en: 'A tiring trip vs. Work tiring the eyes.' },
          { tag: 'Participe Passé Composé', rule: 'ayant / étant + past participle expresses a completed cause or prior event concisely ("having done").', ex: 'Ayant terminé ses études à Lyon, il a rejoint un cabinet à Genève.', en: 'Having finished his studies in Lyon, he joined a firm in Geneva.' },
          { tag: 'Absolute Participle', rule: 'A noun + past participle can open a C1 sentence with its own subject ("once X was done").', ex: 'La séance terminée, les membres ont signé le procès-verbal.', en: 'Once the session was over, the members signed the minutes.' },
          { tag: 'No English -ing', rule: 'Never use -ant as a noun subject or after prepositions other than "en" — French uses the INFINITIVE!', ex: 'Lire chaque matin améliore le vocabulaire (NOT Lisant...).', en: 'Reading every morning improves vocabulary.' }
        ],
        headers: ['Infinitive', 'Participe Présent (Invariable Verb)', 'Adjectif Verbal (Agrees in Gender/Num)'],
        rows: [
          ['convaincre', 'convainquant (le jury)', 'convaincant / convaincante'],
          ['fatiguer', 'fatiguant (son auditoire)', 'fatigant / fatigante'],
          ['négliger', 'négligeant (les détails)', 'négligent / négligente'],
          ['précéder', 'précédant (la réunion)', 'précédent / précédente'],
          ['différer', 'différant (de l\'original)', 'différent / différente'],
          ['provoquer', 'provoquant (une crise)', 'provocant / provocante']
        ],
        traps: [
          "Never translate English 'Before leaving' or 'Without knowing' with -ant — use infinitives: 'Avant de partir', 'Sans savoir'.",
          "Distinguish 'des arguments convainquants' (WRONG!) -> 'des arguments convaincants' (verbal adj. drops the 'u').",
          "Only 3 irregular -ant stems exist: étant, ayant, sachant (do NOT say 'savant' as a verb participle)."
        ],
        checks: [
          { q: "Choose the correct spelling: 'Cette journée a été particulièrement ___.'", opts: ["fatiguante", "fatigante", "fatiguant"], ans: "fatigante", why: "Used as a descriptive verbal adjective (agrees with feminine journée), it drops the 'u'." },
          { q: "Choose the correct verb participle: '___ que le train avait du retard, il est parti à pied.'", opts: ["Savant", "Sachant", "En savant"], ans: "Sachant", why: "Savoir has the irregular present participle 'sachant'." }
        ]
      },
      {
        id: 'fr-c1-c2-literary',
        level: 'C2',
        category: 'Style & Mastery',
        title: '16. Literary Tenses, Stylistic Inversion & DALF Precision',
        summary: 'Read French literature and high press effortlessly (Passé Simple, Subjonctif Imparfait) and elevate C1/C2 essays with stylistic inversion, nominalization, and ne littéraire.',
        rules: [
          { tag: 'Passé Simple (-er)', rule: 'Literary narrative past for -er verbs: -ai, -as, -a, -âmes, -âtes, -èrent (il parla, ils parlèrent).', ex: 'L\'écrivain publia son premier roman en 1862 et connut aussitôt le succès.', en: 'The writer published his first novel in 1862 and immediately achieved success.' },
          { tag: 'Passé Simple (-i / -u)', rule: '-ir/-re verbs mostly take -is/-is/-it/-îmes/-îtes/-irent (il finit, il fit, il vit); core -u stems: il fut, il eut, il put, il sut, il dut, il voulut; venir/tenir → il vint, il tint.', ex: 'Dès qu\'elle vit la lettre, elle sut qu\'il fallait agir.', en: 'As soon as she saw the letter, she knew action was needed.' },
          { tag: 'Passé Antérieur', rule: 'Passé Simple of avoir/être + past participle: literary twin of Plus-que-parfait after dès que, aussitôt que, quand, à peine.', ex: 'Dès qu\'il eut signé le décret, la réforme entra en vigueur.', en: 'As soon as he had signed the decree, the reform took effect.' },
          { tag: 'Subj. Imparfait', rule: 'Built from 2nd-sg. Passé Simple + -sse/-sses/-^t/-ssions/-ssiez/-ssent (qu\'il fût, qu\'elle eût, qu\'il parlât). Encountered in formal literature & DALF C2 reading.', ex: 'Bien qu\'il fût tard, le comité poursuivit ses délibérations.', en: 'Although it was late, the committee continued its deliberations.' },
          { tag: 'Adverb Inversion', rule: 'Opening a clause with aussi ("therefore"), peut-être, à peine, sans doute, encore, du moins, en vain triggers formal subject-verb inversion.', ex: 'Aussi avons-nous décidé de réviser l\'ensemble du calendrier.', en: 'Therefore we decided to revise the entire schedule.' },
          { tag: 'Relative Inversion', rule: 'After que, où, dont, or a preposition + lequel, French frequently inverts a long noun subject for balance.', ex: 'Voici les conclusions auxquelles est parvenu le groupe de travail.', en: 'Here are the conclusions reached by the working group.' },
          { tag: 'Ne Littéraire', rule: 'With cesser, oser, pouvoir, and savoir, formal prose may omit "pas" (especially "je ne saurais" = I could not).', ex: 'Je ne saurais trop vous recommander cette lecture.', en: 'I cannot recommend this reading highly enough.' },
          { tag: 'Ne Explétif', rule: 'Formal French inserts non-negative "ne" after craindre que, avant que, à moins que, plus/moins...que, autre...que.', ex: 'Le résultat est bien meilleur que nous ne l\'espérions.', en: 'The result is much better than we had hoped.' },
          { tag: 'Nominalization', rule: 'DALF C1/C2 synthesis converts verbose clauses into compact noun phrases (On a réduit les émissions → La réduction des émissions).', ex: 'La mise en œuvre rapide de cette mesure a permis le redressement des comptes.', en: 'Rapid implementation of this measure enabled the recovery of the accounts.' },
          { tag: 'Concessive Inversion', rule: 'Si / Quelque + adj. + que + subjunctive ("however + adj."), or "Quel que soit + noun" ("whatever the...").', ex: 'Quelles que soient les difficultés, l\'équipe maintiendra le cap.', en: 'Whatever the difficulties may be, the team will stay the course.' }
        ],
        headers: ['C1–C2 Device', 'Structure', 'Example'],
        rows: [
          ['Passé Simple (3rd sg/pl)', 'parla / parlèrent · fut / furent · vint / vinrent', 'Ils partirent à l\'aube et atteignirent le port.'],
          ['Adverbial Inversion', 'Aussi / Peut-être / À peine + V-S', 'À peine fut-il arrivé que la pluie cessa.'],
          ['Quel que soit', 'Quel(le)(s) que soit/soient + Noun', 'Quel que soit votre choix, prévenez-nous.'],
          ['Ne littéraire', 'ne + pouvoir / oser / cesser / savoir (no pas)', 'Elle n\'ose contredire une telle évidence.'],
          ['Nominalization', 'Verb phrase → Abstract noun phrase', 'L\'amélioration continue de la qualité prime.']
        ],
        traps: [
          "Watch 'aussi' at the very start of a sentence: with inversion ('Aussi avons-nous...'), it means 'THEREFORE', not 'also'!",
          "Do not confuse 'quelque' (adv. invariable before adj.: 'quelque habiles qu'ils soient') with 'quel que' (two words agreeing with the noun: 'quelles que soient vos raisons').",
          "Distinguish 'il fut' (Passé Simple: he was) from 'qu'il fût' (Subjonctif Imparfait with circumflex ^)."
        ],
        checks: [
          { q: "What does 'Aussi avons-nous choisi cette piste.' mean?", opts: ["We also chose this path.", "Therefore, we chose this path.", "Unless we chose this path."], ans: "Therefore, we chose this path.", why: "Sentence-initial 'Aussi' + subject-verb inversion means 'therefore / consequently'." },
          { q: "Complete: '___ soient les obstacles, nous poursuivrons le projet.'", opts: ["Quelque", "Quels que", "Quelles que"], ans: "Quels que", why: "'Obstacles' is masculine plural -> 'Quels que soient les obstacles'." }
        ]
      }
    ]
  };
})();
'''


CSS_14A_BLOCK = r'''
/* === BATCH 14A: Grammar Pro Per-Lesson Seamless Rule Scrollers === */
.vv-gram-rule-scroll {
  width: 100%;
  max-height: 215px;
  overflow-y: auto;
  overscroll-behavior: contain;
  -webkit-overflow-scrolling: touch;
  scroll-behavior: auto !important;
  scrollbar-width: thin;
  scrollbar-color: rgba(148, 163, 184, 0.35) transparent;
}
.vv-gram-rule-scroll.is-expanded {
  max-height: none !important;
  overflow-y: visible !important;
}
.vv-gram-rule-scroll::-webkit-scrollbar {
  width: 5px;
}
.vv-gram-rule-scroll::-webkit-scrollbar-thumb {
  background: rgba(148, 163, 184, 0.35);
  border-radius: 9999px;
}
#rule-ticker-bar {
  cursor: pointer;
}
@media (max-width: 639px) {
  .vv-gram-rule-scroll {
    max-height: 176px;
  }
}
'''


def write_new_files():
    GRAM_PRO_JS.write_text(GRAMMAR_PRO_CODE.lstrip(), encoding="utf-8", newline="\n")
    GRAM_FR_JS.write_text(GRAMMAR_FR_DATA_CODE.lstrip(), encoding="utf-8", newline="\n")
    print(f"[OK] Wrote js/grammar-pro.js ({GRAM_PRO_JS.stat().st_size / 1024:.1f} KB)")
    print(f"[OK] Wrote js/grammar-data-fr.js ({GRAM_FR_JS.stat().st_size / 1024:.1f} KB)")


def patch_lazy_loader():
    txt = LAZY_JS.read_text(encoding="utf-8")

    # 1. Add grammar + per-language grammar data bundles to BUNDLES
    old_b = "    drills: ['/js/active-drills.js']\n  };"
    new_b = (
        "    drills: ['/js/active-drills.js'],\n"
        "    grammar: ['/js/grammar-pro.js'],\n"
        "    grammar_fr: ['/js/grammar-data-fr.js'],\n"
        "    grammar_de: ['/js/grammar-data-de.js'],\n"
        "    grammar_es: ['/js/grammar-data-es.js']\n  };"
    )
    if "grammar_fr:" not in txt:
        if old_b not in txt:
            raise RuntimeError("Could not locate BUNDLES tail in js/lazy-loader.js")
        txt = txt.replace(old_b, new_b, 1)

    # 2. Inject expanded 135-rule VV.RULE_TICKER before closing })();
    if "BATCH 14A: Expanded A1-C2 Global Rule Ticker" not in txt:
        idx = txt.rfind("})();")
        if idx < 0:
            raise RuntimeError("Could not locate closing })(); in js/lazy-loader.js")
        txt = txt[:idx] + EXPANDED_TICKER_JS + "\n})();\n"

    LAZY_JS.write_text(txt, encoding="utf-8", newline="\n")
    print("[OK] Patched js/lazy-loader.js (added grammar bundles + 135-rule A1-C2 RULE_TICKER)")


def patch_app_core():
    core = CORE_JS.read_text(encoding="utf-8")

    # 1. Dynamic smooth-speed VV.renderTicker() + click-to-open Grammar Lab
    old_ticker = """  VV.renderTicker = function () {
    const track = document.getElementById('rule-ticker-track');
    if (!track) return;
    const lang = VV.getLang();
    const tips = (VV.RULE_TICKER && VV.RULE_TICKER[lang]) || [];
    if (!tips.length) return;
    track.innerHTML = tips.concat(tips).map((t) =>
      `<span class="inline-flex items-center gap-2"><span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span>${VV.escapeHtml(t)}</span>`
    ).join('');
  };"""

    new_ticker = """  VV.renderTicker = function () {
    const track = document.getElementById('rule-ticker-track');
    if (!track) return;
    const lang = VV.getLang();
    const tips = (VV.RULE_TICKER && VV.RULE_TICKER[lang]) || [];
    if (!tips.length) return;
    const totalChars = tips.reduce((sum, s) => sum + String(s || '').length, 0);
    const durSec = Math.max(55, Math.min(480, Math.round(totalChars * 0.085)));
    track.style.animationDuration = `${durSec}s`;
    track.innerHTML = tips.concat(tips).map((t) =>
      `<span class="inline-flex items-center gap-2"><span class="w-1.5 h-1.5 rounded-full bg-amber-500 shrink-0"></span>${VV.escapeHtml(t)}</span>`
    ).join('');
    const bar = document.getElementById('rule-ticker-bar');
    if (bar && !bar._v14Bound) {
      bar._v14Bound = true;
      bar.title = 'Click to open full CEFR A1-C2 Grammar Studio (hover to pause)';
      bar.onclick = () => {
        if (VV.currentView !== 'grammar') {
          const slug = VV.router && typeof VV.router.slugFor === 'function' ? VV.router.slugFor(VV.getLang()) : 'french';
          if (VV.router && typeof VV.router.navigate === 'function') VV.router.navigate(`/${slug}/grammar`);
          else VV.switchView('grammar');
        }
      };
    }
  };"""

    if "durSec = Math.max(55" not in core:
        if old_ticker not in core:
            raise RuntimeError("Could not locate VV.renderTicker in js/app-core.js")
        core = core.replace(old_ticker, new_ticker, 1)

    # 2. Pause Grammar Pro scroll loops when leaving grammar view
    old_sw_stop = "    if (VV.tts) VV.tts.stop();"
    new_sw_stop = "    if (VV.tts) VV.tts.stop();\n    if (target !== 'grammar' && VV.grammarPro && typeof VV.grammarPro.stopAllRuleScrolls === 'function') VV.grammarPro.stopAllRuleScrolls();"
    if "VV.grammarPro.stopAllRuleScrolls" not in core:
        if old_sw_stop not in core:
            raise RuntimeError("Could not locate VV.tts.stop() in VV.switchView")
        core = core.replace(old_sw_stop, new_sw_stop, 1)

    # 3. Delegate VV.grammarApp.render() to lazy-loaded VV.grammarPro + per-language grammar data
    old_gram = """  VV.grammarApp = {
    render() {
      const root = document.getElementById('view-grammar');
      if (!root) return;
      const lang = VV.getLang(); const meta = VV.LANG_META[lang];"""

    new_gram = """  VV.grammarApp = {
    _renderSeq: 0,
    render() {
      const root = document.getElementById('view-grammar');
      if (!root) return;
      const lang = VV.getLang(); const meta = VV.LANG_META[lang];
      if (VV.lazy && typeof VV.lazy.load === 'function') {
        const hasPro = Boolean(VV.grammarPro && VV.grammarPro._v14a);
        const hasLangData = Boolean(VV.GRAMMAR_PRO_DATA && VV.GRAMMAR_PRO_DATA[lang]);
        const needsLangData = lang === 'fr' || Boolean(VV.lazy.BUNDLES && VV.lazy.BUNDLES[`grammar_${lang}`]);
        if (!hasPro || (needsLangData && !hasLangData && !this[`_tried_${lang}`])) {
          const seq = ++this._renderSeq;
          root.innerHTML = `<div class="py-12 text-center text-xs font-mono text-amber-500">Loading ${VV.escapeHtml(meta.name)} CEFR A1–C2 Grammar Studio &amp; Rule Scrollers...</div>`;
          const loads = [];
          if (!hasPro) loads.push(VV.lazy.load('grammar'));
          if (needsLangData && !hasLangData) {
            this[`_tried_${lang}`] = true;
            loads.push(VV.lazy.load(`grammar_${lang}`).catch(() => {}));
          }
          Promise.all(loads).then(() => {
            if (seq === this._renderSeq && VV.currentView === 'grammar' && VV.grammarPro) {
              VV.grammarPro.render();
            }
          }).catch(() => {
            if (seq === this._renderSeq && VV.grammarPro) VV.grammarPro.render();
          });
          return;
        }
        if (hasPro) {
          VV.grammarPro.render();
          return;
        }
      }"""

    if "VV.grammarPro.render();" not in core:
        if old_gram not in core:
            raise RuntimeError("Could not locate VV.grammarApp.render() in js/app-core.js")
        core = core.replace(old_gram, new_gram, 1)

    CORE_JS.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Patched js/app-core.js (proportional ticker speed + lazy Grammar Pro delegation)")


def patch_css_index_sw():
    css = APP_CSS.read_text(encoding="utf-8")
    if "BATCH 14A: Grammar Pro Per-Lesson Seamless Rule Scrollers" not in css:
        css = css.rstrip() + "\n\n" + CSS_14A_BLOCK.lstrip()
        APP_CSS.write_text(css, encoding="utf-8", newline="\n")
        print("[OK] Appended Batch 14A rule-scroller CSS to css/app.css")

    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", INDEX_HTML.read_text(encoding="utf-8"))
    INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_JS.read_text(encoding="utf-8")
    for rel in ("/js/grammar-pro.js", "/js/grammar-data-fr.js"):
        if rel not in sw:
            sw = sw.replace(
                "'/js/lazy-loader.js",
                f"'{rel}?v={CACHE_TAG}',\n  '/js/lazy-loader.js",
                1,
            )
    sw = re.sub(r"const\s+CACHE_VERSION\s*=\s*'[^']+';", lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';", sw)
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_JS.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Updated index.html & sw.js precache ({CACHE_TAG})")


E2E_14A_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 14A QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/grammar', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;
global.addEventListener = () => {};
global.removeEventListener = () => {};
global.matchMedia = () => ({ matches: false, addEventListener: () => {}, removeEventListener: () => {} });
global.scrollTo = () => {};
global.requestAnimationFrame = () => 1;
global.cancelAnimationFrame = () => {};
global.speechSynthesis = { cancel: () => {}, getVoices: () => [], addEventListener: () => {} };

const elems = {};
const getEl = (id) => {
  if (!elems[id]) {
    elems[id] = {
      id, innerHTML: '', textContent: '', dataset: {}, style: {}, scrollTop: 0,
      classList: { contains: () => true, toggle: () => {}, add: () => {}, remove: () => {} },
      appendChild: () => {}, removeChild: () => {}, querySelectorAll: () => [], addEventListener: () => {}
    };
  }
  return elems[id];
};

global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  body: { contains: () => true }, head: { appendChild: () => {} },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  createElement: (tag) => ({ tagName: tag.toUpperCase(), style: {}, classList: { add: () => {}, remove: () => {}, toggle: () => {} } }),
  querySelector: (sel) => sel && sel.includes('lazy-loader.js') ? { getAttribute: () => '/js/lazy-loader.js?v=20261231b14a' } : null,
  querySelectorAll: () => [],
  getElementById: getEl
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/id-migration-v7d.js');
require('C:/VerbaVia/js/retention-engine.js');
require('C:/VerbaVia/js/data-vocab.js');
require('C:/VerbaVia/js/data-verbs.js');
require('C:/VerbaVia/js/lazy-loader.js');
require('C:/VerbaVia/js/shadowing-coach.js');
require('C:/VerbaVia/js/cloze-traps.js');
require('C:/VerbaVia/js/app-core.js');

const VV = global.VV;

// TEST 1: Expanded 135-rule global ticker + smooth proportional scroll duration
assert(VV.RULE_TICKER.fr.length >= 45 && VV.RULE_TICKER.de.length >= 45 && VV.RULE_TICKER.es.length >= 45,
  `Expected >=45 ticker rules per language, got FR=${VV.RULE_TICKER.fr.length}, DE=${VV.RULE_TICKER.de.length}, ES=${VV.RULE_TICKER.es.length}`);
VV.state.lang = 'fr';
VV.renderTicker();
const dur = parseInt(elems['rule-ticker-track'].style.animationDuration, 10);
assert(dur >= 150 && dur <= 480, `Expected smooth proportional ticker duration >=150s, got ${elems['rule-ticker-track'].style.animationDuration}`);

// TEST 2: Lazy-load Grammar Pro + French 16-lesson A1-C2 curriculum
VV.lazy._loadScriptImpl = async (basePath) => {
  require('C:/VerbaVia' + basePath);
};

(async () => {
  await VV.lazy.load(['grammar', 'grammar_fr']);
  assert(VV.grammarPro && VV.grammarPro._v14a, 'VV.grammarPro failed to load');
  const frLessons = VV.grammarPro.getLessons('fr');
  assert(frLessons.length === 16, `Expected 16 French A1-C2 lessons, got ${frLessons.length}`);
  const frRules = frLessons.reduce((s, l) => s + l.rules.length, 0);
  const frTraps = frLessons.reduce((s, l) => s + l.traps.length, 0);
  const frChecks = frLessons.reduce((s, l) => s + l.checks.length, 0);
  assert(frRules >= 165 && frTraps >= 45 && frChecks === 32,
    `French curriculum counts low: rules=${frRules}, traps=${frTraps}, checks=${frChecks}`);

  // TEST 3: Render French Grammar Studio -> verify CEFR filters, search, per-lesson scrollers & Quick-Check
  VV.currentView = 'grammar';
  VV.grammarApp.render();
  const h = elems['view-grammar'].innerHTML;
  assert(h.includes('data-gram-lvl="C1-C2"') && h.includes('data-gram-scroll="fr-subjunctive"') && h.includes('Scrolling Rule Stream') && h.includes('gram-search-input'),
    'Rendered Grammar Pro HTML missing filters, per-lesson rule scrollers, or search input');

  // Search filter isolates subjunctive cleanly
  VV.grammarPro.query = 'subjonctif';
  VV.grammarPro.render();
  const sh = elems['view-grammar'].innerHTML;
  assert(sh.includes('fr-subjunctive') && !sh.includes('gram-lesson-fr-articles-gender'), 'Search filter failed to narrow lessons');

  // Fallback adapter still works cleanly for DE before 14B lands
  VV.grammarPro.query = '';
  VV.state.lang = 'de';
  VV.grammarPro.render();
  assert(elems['view-grammar'].innerHTML.includes('Scrolling Rule Stream'), 'Legacy DE fallback adapter failed');

  // Verify index.html stays lean (no grammar-pro.js eager tag) & sw.js precaches both files
  const idxHtml = fs.readFileSync('C:/VerbaVia/index.html', 'utf8');
  assert(!idxHtml.includes('grammar-pro.js') && !idxHtml.includes('grammar-data-fr.js'), 'Grammar modules must stay lazy-loaded!');
  const swTxt = fs.readFileSync('C:/VerbaVia/sw.js', 'utf8');
  assert(swTxt.includes('/js/grammar-pro.js?v=20261231b14a') && swTxt.includes('/js/grammar-data-fr.js?v=20261231b14a'),
    'sw.js missing grammar-pro.js or grammar-data-fr.js');

  console.log(`[PASS] Batch 14A QA PASSED: 135 top-bar ticker rules (dur=${dur}s), 16 FR A1-C2 lessons (${frRules} scrolling rules, ${frTraps} traps, ${frChecks} self-checks), search/filters & lazy offline wiring verified!`);
  process.exit(0);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
'''


def verify_all():
    for rel in ("sw.js", "js/lazy-loader.js", "js/app-core.js", "js/grammar-pro.js", "js/grammar-data-fr.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_14A_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 14A E2E failed:\n{ut.stderr}")


def main():
    write_new_files()
    patch_lazy_loader()
    patch_app_core()
    patch_css_index_sw()
    verify_all()
    print(f"\n=== BATCH 14A COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()