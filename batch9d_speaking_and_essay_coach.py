#!/usr/bin/env python3
r"""
VerbaVia Batch 9D: Speaking Mock Simulator (MediaRecorder) + Live Essay Connector Coach
- Creates js/exam-coach.js:
    1. 18 official-style Speaking Mock prompts (FR/DE/ES x A1-C2) with Prep/Speak timers,
       client-only MediaRecorder playback & download, optional Web Speech live transcript,
       and 4-criterion CEFR rubric (/20, +30 XP, synced in VV.state.speakingHistory).
    2. 18 standalone Writing Lab prompts + Live Essay Connector & Word-Count Coach
       (Unicode-safe connector highlighting, CEFR target word ranges, language-specific
       grammar self-audit checklists, +25 XP, synced in VV.state.writingHistory).
    3. Non-invasive MutationObserver auto-enhancing #view-exams with a Speaking/Writing bar
       and attaching the Live Connector Coach beneath any writing <textarea> in Canon Exams.
- Patches js/app-core.js (Home Daily Hub button), index.html (#modal-exam-coach + script tag),
  and sw.js (20261228b9d).
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
COACH_JS = ROOT / "js" / "exam-coach.js"
CORE_PATH = ROOT / "js" / "app-core.js"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261228b9d"


EXAM_COACH_CODE = r'''/* VerbaVia Batch 9D: Speaking Mock Simulator & Live Essay Connector Coach (FR / DE / ES · A1-C2) */
(function () {
  const VV = (window.VV = window.VV || {});
  if (VV.examCoach && VV.examCoach._v9d) return;

  const WORD_TARGETS = {
    A1: { min: 40, max: 70 },
    A2: { min: 65, max: 110 },
    B1: { min: 150, max: 200 },
    B2: { min: 220, max: 280 },
    C1: { min: 250, max: 350 },
    C2: { min: 350, max: 480 }
  };

  const CONNECTORS = {
    fr: {
      A1: ["d'abord", "ensuite", "puis", "parce que", "mais", "aussi", "enfin"],
      A2: ["d'abord", "ensuite", "pendant", "parce que", "donc", "cependant", "enfin", "par exemple"],
      B1: ["d'abord", "de plus", "cependant", "pourtant", "parce que", "donc", "en revanche", "bien que", "par exemple", "en conclusion"],
      B2: ["tout d'abord", "en outre", "cependant", "néanmoins", "bien que", "en revanche", "par conséquent", "tandis que", "d'une part", "en somme"],
      C1: ["en premier lieu", "de surcroît", "toutefois", "néanmoins", "bien que", "quoique", "par conséquent", "force est de constater", "en définitive", "dès lors"],
      C2: ["à titre liminaire", "qui plus est", "toutefois", "nonobstant", "quand bien même", "dès lors", "en contrepartie", "il n'en demeure pas moins", "en définitive", "a fortiori"]
    },
    de: {
      A1: ["zuerst", "dann", "danach", "weil", "aber", "auch", "zum Schluss"],
      A2: ["zuerst", "außerdem", "deshalb", "weil", "aber", "trotzdem", "zum Beispiel", "schließlich"],
      B1: ["zunächst", "außerdem", "jedoch", "obwohl", "deshalb", "trotzdem", "einerseits", "andererseits", "zum Beispiel", "abschließend"],
      B2: ["erstens", "darüber hinaus", "jedoch", "dennoch", "obwohl", "allerdings", "infolgedessen", "während", "im Gegensatz dazu", "zusammenfassend"],
      C1: ["zunächst", "ferner", "allerdings", "dennoch", "wenngleich", "demzufolge", "nichtsdestotrotz", "hingegen", "insofern", "abschließend"],
      C2: ["einleitend", "überdies", "indes", "gleichwohl", "wenngleich", "mithin", "demgegenüber", "nichtsdestoweniger", "infolgedessen", "resümierend"]
    },
    es: {
      A1: ["primero", "después", "luego", "porque", "pero", "también", "por fin"],
      A2: ["en primer lugar", "además", "porque", "por eso", "pero", "sin embargo", "por ejemplo", "finalmente"],
      B1: ["en primer lugar", "además", "sin embargo", "aunque", "por lo tanto", "en cambio", "a pesar de", "por ejemplo", "en conclusión"],
      B2: ["para empezar", "asimismo", "sin embargo", "no obstante", "aunque", "por consiguiente", "mientras que", "por un lado", "en definitiva"],
      C1: ["en primer término", "asimismo", "no obstante", "si bien", "por consiguiente", "en contraposición", "pese a que", "conviene señalar", "en última instancia"],
      C2: ["de entrada", "es más", "no obstante", "aun cuando", "por ende", "en contrapartida", "lejos de", "cabe subrayar", "en resumidas cuentas"]
    }
  };

  const SELF_AUDIT_CHECKS = {
    fr: [
      "Checked noun gender & adjective agreement (le/la, -e / -s)",
      "Checked verb tense consistency (passé composé vs. imparfait / futur)",
      "Used Subjonctif after triggers (bien que, pour que, il faut que)",
      "Verified French accents (é, è, ê, à, ç) & elisions (l', d', qu')"
    ],
    de: [
      "Verified V2 word order in main clauses & inversion after time/connectors",
      "Sent conjugated verb to the END after weil, obwohl, dass, wenn",
      "Capitalized every noun & checked der/die/das + Akkusativ/Dativ endings",
      "Checked umlauts (ä, ö, ü), ß & separable verb prefixes"
    ],
    es: [
      "Verified ser vs. estar and por vs. para choices",
      "Checked gender/number agreement across articles, nouns & adjectives",
      "Used Subjuntivo where required (para que, aunque + uncertainty, es importante que)",
      "Checked written accent marks (tildes: á, é, í, ó, ú, ñ) & ¿ / ¡"
    ]
  };

  const SPEAKING_PROMPTS = {
    fr: {
      A1: { exam: 'DELF A1', prepSec: 45, speakSec: 90, title: 'Se présenter et parler de sa journée', prompt: "Présentez-vous à un nouveau voisin à Paris : votre nom, votre ville, ce que vous faites et votre routine du week-end.", bullets: ["Donnez votre prénom, origine et activité", "Décrivez 2 activités que vous aimez", "Posez une question simple à votre voisin"] },
      A2: { exam: 'DELF A2', prepSec: 60, speakSec: 120, title: 'Raconter un voyage mémorable', prompt: "Décrivez un voyage ou une sortie récente que vous avez particulièrement apprécié(e).", bullets: ["Précisez où, quand et avec qui vous êtes parti(e)", "Racontez deux moments précis au passé composé", "Expliquez pourquoi vous recommandez ce lieu"] },
      B1: { exam: 'DELF B1', prepSec: 120, speakSec: 180, title: 'Faut-il limiter les écrans à l’école ?', prompt: "Exprimez votre point de vue sur l'interdiction des téléphones portables dans les lycées.", bullets: ["Présentez un avantage clair pour la concentration", "Nuancez avec une limite pratique (sécurité, outils pédagogiques)", "Concluez avec votre position personnelle"] },
      B2: { exam: 'DELF B2', prepSec: 180, speakSec: 240, title: 'La semaine de quatre jours : progrès ou illusion ?', prompt: "Défendez une position structurée sur la généralisation de la semaine de travail de quatre jours en entreprise.", bullets: ["Formulez une problématique claire", "Développez 2 arguments illustrés par des exemples concrets", "Réfutez une objection majeure avant de conclure"] },
      C1: { exam: 'DALF C1', prepSec: 240, speakSec: 300, title: 'Algorithmes culturels et uniformisation des goûts', prompt: "Analysez dans quelle mesure les plateformes de recommandation appauvrissent ou démocratisent notre accès à la culture.", bullets: ["Exposez les enjeux économiques et culturels", "Confrontez deux thèses nuancées avec connecteurs C1", "Proposez une synthèse ouvrant sur le rôle de la curation humaine"] },
      C2: { exam: 'DALF C2', prepSec: 300, speakSec: 360, title: 'Souveraineté numérique et bien commun', prompt: "Construisez un exposé critique sur la tension entre innovation technologique privée et régulation démocratique.", bullets: ["Dégagez les paradoxes philosophiques et juridiques", "Mobilisez des exemples européens et internationaux", "Soutenez une recommandation stratégique nuancée"] }
    },
    de: {
      A1: { exam: 'Goethe A1', prepSec: 45, speakSec: 90, title: 'Sich vorstellen & Hobbys', prompt: "Stellen Sie sich in einem neuen Sprachkurs vor und erzählen Sie kurz von Ihrem Alltag.", bullets: ["Nennen Sie Name, Wohnort und Beruf/Studium", "Nennen Sie zwei Hobbys am Wochenende", "Fragen Sie eine andere Person nach ihrem Hobby"] },
      A2: { exam: 'Goethe A2', prepSec: 60, speakSec: 120, title: 'Ein besonderes Wochenende', prompt: "Erzählen Sie von einem schönen Wochenende im letzten Monat.", bullets: ["Wo waren Sie und mit wem?", "Was haben Sie gemacht? (Perfekt)", "Was hat Ihnen am besten gefallen?"] },
      B1: { exam: 'Goethe B1', prepSec: 120, speakSec: 180, title: 'Sollten öffentliche Verkehrsmittel kostenlos sein?', prompt: "Halten Sie eine kurze Präsentation über kostenlosen Nahverkehr in Großstädten.", bullets: ["Schildern Sie Ihre persönlichen Erfahrungen", "Nennen Sie Vorteile (Umwelt) und Nachteile (Finanzierung)", "Fassen Sie Ihre eigene Meinung zusammen"] },
      B2: { exam: 'Goethe B2', prepSec: 180, speakSec: 240, title: 'Homeoffice als neuer Standard', prompt: "Nehmen Sie differenziert Stellung zur Frage, ob Unternehmen ein Recht auf Homeoffice garantieren sollten.", bullets: ["Skizzieren Sie die aktuelle Arbeitswelt", "Wägen Sie Produktivität gegen Teamkultur ab", "Nennen Sie konkrete Bedingungen für ein faires Modell"] },
      C1: { exam: 'Goethe C1', prepSec: 240, speakSec: 300, title: 'Künstliche Intelligenz im Bildungswesen', prompt: "Erörtern Sie Chancen und Risiken von KI-Werkzeugen für selbstständiges Denken an Universitäten.", bullets: ["Differenzieren Sie zwischen Hilfsmittel und Ersatz", "Diskutieren Sie neue Prüfungsformate", "Formulieren Sie ein fundiertes Fazit"] },
      C2: { exam: 'Goethe C2', prepSec: 300, speakSec: 360, title: 'Öffentliche Debattenkultur im digitalen Zeitalter', prompt: "Analysieren Sie, wie kurze Nachrichtenformate die Qualität gesellschaftlicher Diskurse verändern.", bullets: ["Untersuchen Sie Polarisierung und Aufmerksamkeitsökonomie", "Bewerten Sie Gegenstrategien der Medienkompetenz", "Entwickeln Sie eine differenzierte Schlussfolgerung"] }
    },
    es: {
      A1: { exam: 'DELE A1', prepSec: 45, speakSec: 90, title: 'Presentarse y hablar de tu familia', prompt: "Preséntate a un compañero nuevo y describe brevemente tu ciudad y tu familia.", bullets: ["Di tu nombre, edad y dónde vives", "Describe a dos personas de tu familia", "Menciona qué te gusta hacer los domingos"] },
      A2: { exam: 'DELE A2', prepSec: 60, speakSec: 120, title: 'Una comida o fiesta especial', prompt: "Habla sobre una celebración reciente a la que asististe con amigos o familia.", bullets: ["Explica cuándo fue y qué celebraban", "Describe la comida y el ambiente", "Di por qué fue un día inolvidable"] },
      B1: { exam: 'DELE B1', prepSec: 120, speakSec: 180, title: 'Vivir en el centro o en las afueras', prompt: "Compara las ventajas y desventajas de vivir en el centro de una gran ciudad frente a las afueras.", bullets: ["Menciona transporte, precios y ruido", "Aporta un ejemplo de tu propia experiencia", "Explica qué opción prefieres hoy y por qué"] },
      B2: { exam: 'DELE B2', prepSec: 180, speakSec: 240, title: 'Turismo masivo en ciudades históricas', prompt: "Valora las medidas que proponen algunos ayuntamientos para regular el turismo en barrios céntricos.", bullets: ["Explica el impacto económico positivo", "Señala los problemas de vivienda y convivencia", "Propón dos medidas equilibradas"] },
      C1: { exam: 'DELE C1', prepSec: 240, speakSec: 300, title: 'El valor económico del tiempo libre', prompt: "Reflexiona sobre la tendencia actual a convertir cada afición personal en una actividad productiva.", bullets: ["Analiza las causas culturales y digitales", "Contrasta productividad con bienestar creativo", "Concluye con una propuesta personal sólida"] },
      C2: { exam: 'DELE C2', prepSec: 300, speakSec: 360, title: 'Tradición lingüística e innovación global', prompt: "Defiende una tesis matizada sobre cómo las lenguas internacionales equilibran cohesión normativa y vitalidad regional.", bullets: ["Aborda la relación entre norma culta y variación", "Evalúa el impacto de los medios digitales", "Cierra con una síntesis argumentativa coherente"] }
    }
  };

  const WRITING_PROMPTS = {
    fr: {
      A1: { exam: 'DELF A1', title: 'Carte postale de vacances', prompt: "Vous êtes en vacances à Nice. Écrivez un court message à un(e) ami(e) : décrivez le temps, vos activités et quand vous rentrez." },
      A2: { exam: 'DELF A2', title: 'Invitation et récit', prompt: "Écrivez un e-mail à un ami français pour lui raconter votre nouvelle ville et l'inviter à venir passer un week-end chez vous." },
      B1: { exam: 'DELF B1', title: 'Courrier des lecteurs (Transport)', prompt: "Votre mairie veut rendre le centre-ville entièrement piéton. Écrivez un texte argumenté pour donner votre avis avec des exemples." },
      B2: { exam: 'DELF B2', title: 'Lettre formelle au maire', prompt: "En tant que représentant d'une association locale, écrivez une lettre formelle demandant l'ouverture d'espaces de coworking publics gratuits." },
      C1: { exam: 'DALF C1', title: 'Essai argumenté (Travail & IA)', prompt: "L'automatisation menace-t-elle le sens du travail ou libère-t-elle notre créativité ? Rédigez un essai structuré et nuancé." },
      C2: { exam: 'DALF C2', title: 'Tribune éditoriale (Mémoire & numérique)', prompt: "Rédigez une tribune critique sur la responsabilité des institutions publiques face à la préservation du patrimoine numérique." }
    },
    de: {
      A1: { exam: 'Goethe A1', title: 'Kurze E-Mail an einen Freund', prompt: "Schreiben Sie einer Freundin eine kurze E-Mail: Laden Sie sie am Samstag zum Kaffee ein, nennen Sie die Uhrzeit und den Ort." },
      A2: { exam: 'Goethe A2', title: 'Nachricht nach dem Umzug', prompt: "Sie sind umgezogen. Schreiben Sie einem Kollegen, wie Ihre neue Wohnung aussieht und wann Sie eine kleine Feier planen." },
      B1: { exam: 'Goethe B1', title: 'Forumsbeitrag (Sprachen lernen)', prompt: "Schreiben Sie einen Beitrag für ein Lernforum: Ist es besser, eine Sprache allein mit Apps oder in einer Gruppe zu lernen?" },
      B2: { exam: 'Goethe B2', title: 'Stellungnahme (Vier-Tage-Woche)', prompt: "Verfassen Sie einen strukturierten Forumsbeitrag über Vor- und Nachteile der Vier-Tage-Woche und mögliche Alternativen." },
      C1: { exam: 'Goethe C1', title: 'Erörterung (Stadtentwicklung)', prompt: "Erörtern Sie, wie moderne Großstädte bezahlbaren Wohnraum und klimafreundliche Grünflächen miteinander vereinbaren können." },
      C2: { exam: 'Goethe C2', title: 'Essay (Wissenschaft & Öffentlichkeit)', prompt: "Verfassen Sie einen fundierten Essay über die Rolle verständlicher Wissenschaftskommunikation in Krisenzeiten." }
    },
    es: {
      A1: { exam: 'DELE A1', title: 'Correo breve a un amigo', prompt: "Escribe un correo corto a un amigo: cuéntale cómo es tu casa nueva, qué haces entre semana y propón quedar el viernes." },
      A2: { exam: 'DELE A2', title: 'Reseña de un restaurante', prompt: "Escribe una breve reseña sobre un restaurante que visitaste la semana pasada: comida, servicio, precio y si lo recomiendas." },
      B1: { exam: 'DELE B1', title: 'Carta de opinión (Teletrabajo)', prompt: "Escribe un texto para el blog de tu empresa explicando las ventajas y retos del trabajo híbrido en tu experiencia." },
      B2: { exam: 'DELE B2', title: 'Carta formal de propuesta', prompt: "Escribe una carta formal al director de un centro cultural proponiendo un ciclo mensual de cine europeo con coloquio." },
      C1: { exam: 'DELE C1', title: 'Artículo argumentativo (Educación)', prompt: "Redacta un artículo de opinión analizando si los sistemas educativos actuales preparan adecuadamente para el pensamiento crítico." },
      C2: { exam: 'DELE C2', title: 'Ensayo crítico (Cultura y algoritmos)', prompt: "Escribe un ensayo riguroso sobre cómo los sistemas de recomendación moldean la diversidad cultural contemporánea." }
    }
  };

  function ensureCoachState() {
    if (!VV.state) VV.state = {};
    if (!Array.isArray(VV.state.speakingHistory)) VV.state.speakingHistory = [];
    if (!Array.isArray(VV.state.writingHistory)) VV.state.writingHistory = [];
    return { speakingHistory: VV.state.speakingHistory, writingHistory: VV.state.writingHistory };
  }

  function accentChars(lang) {
    if (lang === 'de') return ['\u00e4', '\u00f6', '\u00fc', '\u00df', '\u00c4', '\u00d6', '\u00dc'];
    if (lang === 'es') return ['\u00e1', '\u00e9', '\u00ed', '\u00f3', '\u00fa', '\u00f1', '\u00fc', '\u00bf', '\u00a1'];
    return ['\u00e9', '\u00e8', '\u00ea', '\u00e0', '\u00e7', '\u00f9', '\u00f4', '\u00ee', '\u0153'];
  }

  function fmtSec(sec) {
    const s = Math.max(0, Math.floor(Number(sec) || 0));
    const mm = String(Math.floor(s / 60)).padStart(2, '0');
    const ss = String(s % 60).padStart(2, '0');
    return `${mm}:${ss}`;
  }

  function normForConnector(s) {
    return String(s || '').toLowerCase().replace(/\u2019/g, "'").replace(/\s+/g, ' ');
  }

  function hasConnector(normText, connector) {
    if (!normText || !connector) return false;
    const c = normForConnector(connector).trim();
    if (!c) return false;
    const esc = c.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const edge = "[^a-z0-9\\u00c0-\\u024f\\u0153\\u00df']";
    const re = new RegExp(`(?:^|${edge})${esc}(?:$|${edge})`, 'i');
    return re.test(normText);
  }

  function countWords(text) {
    const m = String(text || '').match(/[A-Za-z0-9\u00c0-\u024f\u0152\u0153\u00df]+(?:['\u2019-][A-Za-z0-9\u00c0-\u024f\u0152\u0153\u00df]+)*/g);
    return m ? m.length : 0;
  }

  VV.examCoach = {
    _v9d: true,
    SPEAKING_PROMPTS,
    WRITING_PROMPTS,
    CONNECTORS,
    WORD_TARGETS,
    SELF_AUDIT_CHECKS,

    tab: 'speaking', // 'speaking' | 'writing'
    lang: 'fr',
    level: 'B1',

    // Speaking Mock Simulator state
    spPhase: 'ready', // 'ready' | 'prep' | 'recording' | 'review'
    spTimeLeft: 0,
    spTimer: null,
    spElapsed: 0,
    spRecorder: null,
    spStream: null,
    spChunks: [],
    spAudioUrl: '',
    spMimeType: '',
    spMicError: '',
    spTranscript: '',
    spSpeechRec: null,
    spRubric: { task: 4, coherence: 3, lexis: 3, fluency: 3 },
    spSaved: false,

    // Writing Lab state
    wrText: '',
    wrChecklist: {},
    wrSaved: false,

    getConnectors(lang, level) {
      const l = CONNECTORS[String(lang || 'fr').toLowerCase()] || CONNECTORS.fr;
      return l[String(level || 'B1').toUpperCase()] || l.B1;
    },

    getTargetRange(level) {
      return WORD_TARGETS[String(level || 'B1').toUpperCase()] || WORD_TARGETS.B1;
    },

    analyzeEssay(text, lang, level) {
      const raw = String(text || '');
      const words = countWords(raw);
      const paragraphs = raw.split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean).length || (words > 0 ? 1 : 0);
      const sentences = raw.split(/[.!?]+/).map((s) => s.trim()).filter(Boolean).length;
      const avgSentenceLen = sentences ? Math.round(words / sentences) : 0;
      const range = this.getTargetRange(level);
      const connectors = this.getConnectors(lang, level);
      const norm = normForConnector(raw);
      const used = [];
      const missing = [];
      connectors.forEach((c) => {
        if (hasConnector(norm, c)) used.push(c);
        else missing.push(c);
      });

      const minConnectors = ['A1', 'A2'].includes(String(level || '').toUpperCase()) ? 2 : 4;
      const wordOk = words >= range.min && words <= range.max;
      const wordClose = words >= Math.round(range.min * 0.85) && words <= Math.round(range.max * 1.15);
      const connScore = Math.min(50, Math.round((used.length / Math.max(1, minConnectors)) * 50));
      const lenScore = wordOk ? 40 : (wordClose ? 30 : Math.min(28, Math.round((Math.min(words, range.min) / Math.max(1, range.min)) * 28)));
      const paraScore = paragraphs >= 2 ? 10 : (words > 0 ? 4 : 0);
      const readiness = Math.min(100, connScore + lenScore + paraScore);

      return { words, paragraphs, sentences, avgSentenceLen, range, used, missing, minConnectors, wordOk, readiness };
    },

    renderLiveCoachPanelHtml(text, lang, level, compact) {
      const a = this.analyzeEssay(text, lang, level);
      const lenCls = a.words === 0
        ? 'text-slate-400'
        : (a.wordOk ? 'text-emerald-500 font-bold' : (a.words > a.range.max ? 'text-rose-400 font-bold' : 'text-amber-500 font-bold'));

      const pillsHtml = a.used.map((c) =>
        `<span class="px-2 py-0.5 rounded-full text-[10px] font-mono bg-emerald-500/15 text-emerald-500 border border-emerald-500/40 font-bold">✓ ${VV.escapeHtml(c)}</span>`
      ).concat(a.missing.map((c) =>
        `<span class="px-2 py-0.5 rounded-full text-[10px] font-mono bg-slate-100 dark:bg-slate-900 text-slate-400 border border-slate-300/70 dark:border-slate-700">${VV.escapeHtml(c)}</span>`
      )).join('');

      return `
        <div class="rounded-xl border border-indigo-500/30 bg-slate-50/90 dark:bg-slate-950/75 p-3 space-y-2 text-xs">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <span class="text-[10px] font-mono uppercase tracking-wider text-indigo-400 font-bold">Live ${String(lang).toUpperCase()} ${String(level).toUpperCase()} Essay Coach</span>
            <div class="flex flex-wrap items-center gap-2 font-mono text-[11px]">
              <span class="${lenCls}">${a.words} words <span class="text-slate-400 font-normal">(target ${a.range.min}–${a.range.max})</span></span>
              <span class="text-slate-400">·</span>
              <span class="text-slate-500 dark:text-slate-300">${a.paragraphs} para</span>
              <span class="text-slate-400">·</span>
              <span class="${a.used.length >= a.minConnectors ? 'text-emerald-500 font-bold' : 'text-amber-500'}">Connectors ${a.used.length}/${a.minConnectors}+</span>
              <span class="px-1.5 py-0.5 rounded bg-indigo-500/15 text-indigo-400 font-bold">${a.readiness}%</span>
            </div>
          </div>
          <div class="flex flex-wrap gap-1">${pillsHtml}</div>
          ${!compact && a.avgSentenceLen > 28 ? '<div class="text-[11px] text-amber-500">Tip: Average sentence length is ' + a.avgSentenceLen + ' words — split long clauses for cleaner CEFR clarity.</div>' : ''}
        </div>`;
    },

    /* -----------------------------------------------------------------------
     * SPEAKING MOCK SIMULATOR (TIMERS + MediaRecorder + Web Speech API)
     * ----------------------------------------------------------------------- */
    stopSpeakingMedia() {
      if (this.spTimer) {
        clearInterval(this.spTimer);
        this.spTimer = null;
      }
      if (this.spSpeechRec) {
        try { this.spSpeechRec.stop(); } catch (_e) {}
        this.spSpeechRec = null;
      }
      if (this.spRecorder && this.spRecorder.state && this.spRecorder.state !== 'inactive') {
        try { this.spRecorder.stop(); } catch (_e) {}
      }
      if (this.spStream && typeof this.spStream.getTracks === 'function') {
        try { this.spStream.getTracks().forEach((tr) => tr.stop()); } catch (_e) {}
        this.spStream = null;
      }
    },

    revokeAudioUrl() {
      if (this.spAudioUrl && typeof URL !== 'undefined' && typeof URL.revokeObjectURL === 'function') {
        try { URL.revokeObjectURL(this.spAudioUrl); } catch (_e) {}
      }
      this.spAudioUrl = '';
    },

    getActiveSpeakingPrompt() {
      const lMap = SPEAKING_PROMPTS[this.lang] || SPEAKING_PROMPTS.fr;
      return lMap[this.level] || lMap.B1;
    },

    getActiveWritingPrompt() {
      const lMap = WRITING_PROMPTS[this.lang] || WRITING_PROMPTS.fr;
      return lMap[this.level] || lMap.B1;
    },

    startPrepPhase() {
      this.stopSpeakingMedia();
      this.revokeAudioUrl();
      const prompt = this.getActiveSpeakingPrompt();
      this.spPhase = 'prep';
      this.spTimeLeft = prompt.prepSec;
      this.spElapsed = 0;
      this.spMicError = '';
      this.spTranscript = '';
      this.spSaved = false;

      this.spTimer = setInterval(() => {
        this.spTimeLeft -= 1;
        if (this.spTimeLeft <= 0) {
          this.startRecordingPhase();
        } else {
          const el = document.getElementById('sp-timer-display');
          if (el) el.textContent = fmtSec(this.spTimeLeft);
        }
      }, 1000);
      this.render();
    },

    async startRecordingPhase() {
      this.stopSpeakingMedia();
      this.revokeAudioUrl();
      const prompt = this.getActiveSpeakingPrompt();
      this.spPhase = 'recording';
      this.spTimeLeft = prompt.speakSec;
      this.spElapsed = 0;
      this.spChunks = [];
      this.spMicError = '';
      this.spTranscript = '';
      this.spSaved = false;

      // Attempt client-only MediaRecorder (gracefully degrades to timer-only if mic unavailable)
      if (typeof navigator !== 'undefined' && navigator.mediaDevices && typeof navigator.mediaDevices.getUserMedia === 'function' && typeof MediaRecorder !== 'undefined') {
        try {
          const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
          this.spStream = stream;
          const mimeCandidates = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4'];
          let mimeType = '';
          if (typeof MediaRecorder.isTypeSupported === 'function') {
            mimeType = mimeCandidates.find((m) => MediaRecorder.isTypeSupported(m)) || '';
          }
          this.spMimeType = mimeType;
          const rec = mimeType ? new MediaRecorder(stream, { mimeType }) : new MediaRecorder(stream);
          this.spRecorder = rec;
          rec.ondataavailable = (ev) => {
            if (ev && ev.data && ev.data.size > 0) this.spChunks.push(ev.data);
          };
          rec.onstop = () => {
            if (this.spChunks.length && typeof Blob !== 'undefined' && typeof URL !== 'undefined') {
              const blob = new Blob(this.spChunks, { type: this.spMimeType || 'audio/webm' });
              this.spAudioUrl = URL.createObjectURL(blob);
            }
            if (this.spStream && typeof this.spStream.getTracks === 'function') {
              this.spStream.getTracks().forEach((tr) => tr.stop());
              this.spStream = null;
            }
            if (this.spPhase === 'review') this.render();
          };
          rec.start(500);
        } catch (err) {
          this.spMicError = 'Microphone unavailable or blocked — running in Timer + Self-Review mode.';
        }
      } else {
        this.spMicError = 'Browser recording unavailable — running in Timer + Self-Review mode.';
      }

      // Optional live Web Speech API transcript for real-time connector highlighting
      const SR = (typeof window !== 'undefined') && (window.SpeechRecognition || window.webkitSpeechRecognition);
      if (SR && !this.spMicError) {
        try {
          const sr = new SR();
          const meta = VV.LANG_META && VV.LANG_META[this.lang];
          sr.lang = (meta && meta.bcp47) || 'fr-FR';
          sr.continuous = true;
          sr.interimResults = true;
          sr.onresult = (ev) => {
            let txt = '';
            for (let i = 0; i < ev.results.length; i++) {
              txt += ev.results[i][0].transcript + ' ';
            }
            this.spTranscript = txt.trim();
            const trBox = document.getElementById('sp-live-transcript');
            if (trBox) trBox.textContent = this.spTranscript;
          };
          sr.onerror = () => {};
          sr.start();
          this.spSpeechRec = sr;
        } catch (_e) {}
      }

      this.spTimer = setInterval(() => {
        this.spTimeLeft -= 1;
        this.spElapsed += 1;
        if (this.spTimeLeft <= 0) {
          this.finishRecordingPhase();
        } else {
          const el = document.getElementById('sp-timer-display');
          if (el) el.textContent = fmtSec(this.spTimeLeft);
        }
      }, 1000);

      this.render();
    },

    finishRecordingPhase() {
      this.spPhase = 'review';
      this.stopSpeakingMedia();
      this.render();
    },

    saveSpeakingScore() {
      const r = this.spRubric;
      const total = Number(r.task || 0) + Number(r.coherence || 0) + Number(r.lexis || 0) + Number(r.fluency || 0);
      const prompt = this.getActiveSpeakingPrompt();
      const { speakingHistory } = ensureCoachState();
      speakingHistory.unshift({
        id: `sp-${Date.now()}`,
        date: new Date().toISOString(),
        lang: this.lang,
        level: this.level,
        exam: prompt.exam,
        title: prompt.title,
        durationSec: this.spElapsed,
        score: total,
        maxScore: 20,
        rubric: Object.assign({}, r)
      });
      if (speakingHistory.length > 40) speakingHistory.length = 40;
      if (VV.state) VV.state.xp = (Number(VV.state.xp) || 0) + 30;
      this.spSaved = true;
      if (typeof VV.saveState === 'function') VV.saveState();
      if (VV.sfx) VV.sfx.play(total >= 14 ? 'mastered' : 'correct');
      if (typeof VV.toast === 'function') VV.toast(`Speaking mock saved (${total}/20) · +30 XP!`, 'success');
      this.render();
      return total;
    },

    saveWritingEssay() {
      const analysis = this.analyzeEssay(this.wrText, this.lang, this.level);
      if (analysis.words < 10) {
        if (typeof VV.toast === 'function') VV.toast('Write at least 10 words before logging your essay.', 'warn');
        return null;
      }
      const prompt = this.getActiveWritingPrompt();
      const { writingHistory } = ensureCoachState();
      writingHistory.unshift({
        id: `wr-${Date.now()}`,
        date: new Date().toISOString(),
        lang: this.lang,
        level: this.level,
        exam: prompt.exam,
        title: prompt.title,
        words: analysis.words,
        connectorsUsed: analysis.used.length,
        readiness: analysis.readiness
      });
      if (writingHistory.length > 40) writingHistory.length = 40;
      if (VV.state) VV.state.xp = (Number(VV.state.xp) || 0) + 25;
      this.wrSaved = true;
      if (typeof VV.saveState === 'function') VV.saveState();
      if (VV.sfx) VV.sfx.play('mastered');
      if (typeof VV.toast === 'function') VV.toast(`Essay logged (${analysis.words}w, ${analysis.readiness}% readiness) · +25 XP!`, 'success');
      this.render();
      return analysis;
    },

    open(tabOverride, langOverride, levelOverride) {
      this.stopSpeakingMedia();
      this.tab = tabOverride === 'writing' ? 'writing' : 'speaking';
      this.lang = String(langOverride || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
      if (!SPEAKING_PROMPTS[this.lang]) this.lang = 'fr';
      this.level = String(levelOverride || (typeof VV.getLevel === 'function' ? VV.getLevel(this.lang) : 'B1')).toUpperCase();
      if (!WORD_TARGETS[this.level]) this.level = 'B1';
      this.spPhase = 'ready';
      this.spSaved = false;
      this.wrSaved = false;
      if (typeof VV.openModal === 'function') VV.openModal('modal-exam-coach');
      this.render();
    },

    render() {
      const body = document.getElementById('modal-exam-coach-body');
      const titleEl = document.getElementById('modal-exam-coach-title');
      const subEl = document.getElementById('modal-exam-coach-sub');
      if (!body) return;

      const meta = (VV.LANG_META && VV.LANG_META[this.lang]) || { name: this.lang.toUpperCase() };
      const { speakingHistory, writingHistory } = ensureCoachState();
      if (titleEl) titleEl.textContent = `${meta.name} ${this.level} Speaking & Writing Lab`;
      if (subEl) subEl.textContent = `${speakingHistory.length} speaking mocks · ${writingHistory.length} essays logged · client-only & synced`;

      const levels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'];
      const lvlBar = levels.map((lv) =>
        `<button type="button" data-ec-lvl="${lv}" class="px-2.5 py-1 rounded-lg text-[11px] font-mono font-bold border transition ${lv === this.level ? 'border-amber-500 bg-amber-500 text-slate-950' : 'border-slate-300 dark:border-slate-700 text-slate-500 dark:text-slate-300 hover:border-amber-500'}">${lv}</button>`
      ).join('');

      const tabBar = `
        <div class="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-slate-200 dark:border-slate-800">
          <div class="inline-flex rounded-xl border border-slate-200 dark:border-slate-800 p-1 bg-slate-100/70 dark:bg-slate-950/60">
            <button type="button" id="ec-tab-speaking" class="px-3.5 py-1.5 rounded-lg text-xs font-bold transition ${this.tab === 'speaking' ? 'bg-amber-500 text-slate-950' : 'text-slate-500 dark:text-slate-300'}">Speaking Mock</button>
            <button type="button" id="ec-tab-writing" class="px-3.5 py-1.5 rounded-lg text-xs font-bold transition ${this.tab === 'writing' ? 'bg-indigo-600 text-white' : 'text-slate-500 dark:text-slate-300'}">Writing Coach Lab</button>
          </div>
          <div class="flex flex-wrap items-center gap-1">${lvlBar}</div>
        </div>`;

      let contentHtml = '';
      if (this.tab === 'speaking') {
        const p = this.getActiveSpeakingPrompt();
        const connectors = this.getConnectors(this.lang, this.level);
        const normTr = normForConnector(this.spTranscript);
        const connPills = connectors.map((c) => {
          const hit = this.spTranscript && hasConnector(normTr, c);
          return `<span class="px-2 py-0.5 rounded-full text-[10px] font-mono border ${hit ? 'bg-emerald-500/15 text-emerald-500 border-emerald-500/45 font-bold' : 'bg-slate-100 dark:bg-slate-900 text-slate-400 border-slate-300/70 dark:border-slate-700'}">${hit ? '✓ ' : ''}${VV.escapeHtml(c)}</span>`;
        }).join('');

        let stageHtml = '';
        if (this.spPhase === 'ready') {
          stageHtml = `
            <div class="rounded-xl border border-amber-500/30 bg-amber-500/[0.06] p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div class="text-xs space-y-0.5">
                <div class="font-bold text-amber-500">Exam Format: ${VV.escapeHtml(p.exam)} Oral Production</div>
                <div class="text-slate-500 dark:text-slate-400">Prep timer: <strong>${fmtSec(p.prepSec)}</strong> · Speaking timer: <strong>${fmtSec(p.speakSec)}</strong> · Audio stays 100% local on your device.</div>
              </div>
              <div class="flex items-center gap-2 shrink-0">
                <button type="button" id="sp-btn-start-prep" class="px-4 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400">Start Prep (${fmtSec(p.prepSec)})</button>
                <button type="button" id="sp-btn-start-rec-now" class="px-3.5 py-2 rounded-xl text-xs font-bold border border-rose-500/45 bg-rose-500/10 text-rose-400 hover:bg-rose-500/20">Record Now</button>
              </div>
            </div>`;
        } else if (this.spPhase === 'prep') {
          stageHtml = `
            <div class="rounded-xl border border-amber-500/45 bg-amber-500/10 p-4 text-center space-y-3">
              <div class="text-[11px] font-mono uppercase tracking-widest text-amber-500 font-bold">Preparation Time — Outline Your Points</div>
              <div id="sp-timer-display" class="font-mono text-4xl font-bold text-amber-500">${fmtSec(this.spTimeLeft)}</div>
              <div class="flex items-center justify-center gap-2">
                <button type="button" id="sp-btn-skip-prep" class="px-4 py-2 rounded-xl text-xs font-bold bg-rose-500 text-white hover:bg-rose-400">Start Speaking & Recording Now</button>
                <button type="button" id="sp-btn-cancel" class="px-3 py-2 rounded-xl text-xs border border-slate-300 dark:border-slate-700">Reset</button>
              </div>
            </div>`;
        } else if (this.spPhase === 'recording') {
          stageHtml = `
            <div class="rounded-xl border border-rose-500/50 bg-rose-500/10 p-4 text-center space-y-3">
              <div class="inline-flex items-center gap-2 text-[11px] font-mono uppercase tracking-widest text-rose-400 font-bold">
                <span class="w-2.5 h-2.5 rounded-full bg-rose-500 animate-pulse"></span>
                <span>Recording Monologue</span>
              </div>
              <div id="sp-timer-display" class="font-mono text-4xl font-bold text-rose-400">${fmtSec(this.spTimeLeft)}</div>
              ${this.spMicError ? `<div class="text-[11px] text-amber-400">${VV.escapeHtml(this.spMicError)}</div>` : ''}
              <div id="sp-live-transcript" class="text-xs italic text-slate-500 dark:text-slate-300 max-h-20 overflow-y-auto px-2">${VV.escapeHtml(this.spTranscript || 'Speak clearly — live connector highlights update automatically on supported browsers.')}</div>
              <button type="button" id="sp-btn-stop-rec" class="px-5 py-2.5 rounded-xl text-xs font-bold bg-rose-500 text-white hover:bg-rose-400">Stop & Review Recording</button>
            </div>`;
        } else {
          // review phase
          const r = this.spRubric;
          const total = Number(r.task) + Number(r.coherence) + Number(r.lexis) + Number(r.fluency);
          const criteria = [
            { key: 'task', label: 'Task Fulfillment & Structure' },
            { key: 'coherence', label: 'Coherence & CEFR Connectors' },
            { key: 'lexis', label: 'Vocabulary Precision & Grammar' },
            { key: 'fluency', label: 'Pronunciation & Fluency' }
          ];
          stageHtml = `
            <div class="rounded-xl border border-emerald-500/35 bg-slate-50/90 dark:bg-slate-950/70 p-4 space-y-3.5">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <div class="text-xs font-bold text-emerald-500">Recording Complete (${fmtSec(this.spElapsed)})</div>
                <div class="flex items-center gap-2">
                  ${this.spAudioUrl ? `<a href="${this.spAudioUrl}" download="verbavia-${this.lang}-${this.level.toLowerCase()}-speaking.webm" class="px-2.5 py-1 rounded-lg text-[11px] font-mono border border-slate-300 dark:border-slate-700 hover:border-amber-500">Download Audio</a>` : ''}
                  <button type="button" id="sp-btn-retry" class="px-2.5 py-1 rounded-lg text-[11px] border border-slate-300 dark:border-slate-700 hover:border-amber-500">New Attempt</button>
                </div>
              </div>
              ${this.spAudioUrl ? `<audio controls src="${this.spAudioUrl}" class="w-full h-10"></audio>` : `<div class="text-xs text-slate-400">${VV.escapeHtml(this.spMicError || 'No audio clip captured — complete the CEFR self-rubric below.')}</div>`}
              ${this.spTranscript ? `<div class="rounded-lg border border-slate-200 dark:border-slate-800 p-2.5 text-xs text-slate-600 dark:text-slate-300"><span class="text-[10px] font-mono uppercase text-slate-400 block mb-1">Captured Transcript</span>${VV.escapeHtml(this.spTranscript)}</div>` : ''}
              <div class="space-y-2 pt-2 border-t border-slate-200 dark:border-slate-800">
                <div class="flex items-center justify-between text-xs">
                  <span class="font-bold">CEFR Self-Scoring Rubric</span>
                  <span class="font-mono font-bold text-amber-500">${total} / 20</span>
                </div>
                ${criteria.map((cr) => `
                  <div class="flex items-center justify-between gap-2 text-xs">
                    <span class="text-slate-600 dark:text-slate-300">${cr.label}</span>
                    <div class="flex items-center gap-1">
                      ${[0, 1, 2, 3, 4, 5].map((n) => `
                        <button type="button" data-sp-rubric="${cr.key}" data-sp-val="${n}" class="w-7 h-7 rounded-lg font-mono text-[11px] font-bold border transition ${Number(r[cr.key]) === n ? 'border-amber-500 bg-amber-500 text-slate-950' : 'border-slate-300 dark:border-slate-700 text-slate-400 hover:border-amber-500'}">${n}</button>
                      `).join('')}
                    </div>
                  </div>`).join('')}
              </div>
              <div class="flex justify-end">
                <button type="button" id="sp-btn-save-score" ${this.spSaved ? 'disabled' : ''} class="px-4 py-2 rounded-xl text-xs font-bold bg-emerald-500 text-slate-950 disabled:opacity-50">${this.spSaved ? 'Logged (+30 XP) ✓' : `Log Speaking Score (${total}/20 · +30 XP)`}</button>
              </div>
            </div>`;
        }

        contentHtml = `
          <div class="space-y-3.5 pt-3">
            <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/60 p-4 space-y-2.5">
              <div class="flex items-center justify-between gap-2">
                <span class="px-2 py-0.5 rounded bg-amber-500/15 text-amber-500 font-mono text-[10px] font-bold">${VV.escapeHtml(p.exam)} SPEAKING</span>
                <button type="button" id="sp-btn-read-prompt" class="px-2.5 py-1 rounded-lg text-[11px] border border-slate-300 dark:border-slate-700 hover:border-amber-500">Hear Prompt</button>
              </div>
              <h3 class="font-serif text-lg font-bold">${VV.escapeHtml(p.title)}</h3>
              <p class="text-xs text-slate-700 dark:text-slate-200 leading-relaxed">${VV.escapeHtml(p.prompt)}</p>
              <ul class="list-disc pl-5 text-xs text-slate-500 dark:text-slate-400 space-y-1">
                ${p.bullets.map((b) => `<li>${VV.escapeHtml(b)}</li>`).join('')}
              </ul>
              <div class="pt-2 border-t border-slate-200/70 dark:border-slate-800 space-y-1">
                <div class="text-[10px] font-mono uppercase tracking-wider text-indigo-400 font-bold">Target ${this.level} Discourse Connectors</div>
                <div class="flex flex-wrap gap-1">${connPills}</div>
              </div>
            </div>
            ${stageHtml}
          </div>`;
      } else {
        // WRITING LAB TAB
        const wp = this.getActiveWritingPrompt();
        const checks = SELF_AUDIT_CHECKS[this.lang] || SELF_AUDIT_CHECKS.fr;
        const accBtns = accentChars(this.lang).map((ch) =>
          `<button type="button" data-ec-acc="${VV.escapeHtml(ch)}" class="px-2.5 py-1 rounded-lg text-xs font-mono border border-slate-300 dark:border-slate-700 hover:border-amber-500">${VV.escapeHtml(ch)}</button>`
        ).join('');

        contentHtml = `
          <div class="space-y-3.5 pt-3">
            <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/60 p-4 space-y-1.5">
              <span class="px-2 py-0.5 rounded bg-indigo-500/15 text-indigo-400 font-mono text-[10px] font-bold">${VV.escapeHtml(wp.exam)} WRITING</span>
              <h3 class="font-serif text-lg font-bold">${VV.escapeHtml(wp.title)}</h3>
              <p class="text-xs text-slate-700 dark:text-slate-200 leading-relaxed">${VV.escapeHtml(wp.prompt)}</p>
            </div>

            <div class="space-y-2">
              <textarea id="ec-essay-input" rows="7" placeholder="Draft your ${VV.escapeHtml(meta.name)} ${this.level} essay here — CEFR connectors light up green as you type..." class="w-full p-3.5 rounded-xl bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-700 text-sm leading-relaxed">${VV.escapeHtml(this.wrText)}</textarea>
              <div class="flex flex-wrap gap-1.5">${accBtns}</div>
            </div>

            <div id="ec-live-coach-slot">${this.renderLiveCoachPanelHtml(this.wrText, this.lang, this.level, false)}</div>

            <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-950/50 p-3.5 space-y-2">
              <div class="text-[10px] font-mono uppercase tracking-wider text-amber-500 font-bold">Pre-Submit Grammar Self-Audit</div>
              <div class="space-y-1.5">
                ${checks.map((ck, idx) => `
                  <label class="flex items-start gap-2 text-xs text-slate-600 dark:text-slate-300 cursor-pointer">
                    <input type="checkbox" data-ec-chk="${idx}" ${this.wrChecklist[idx] ? 'checked' : ''} class="mt-0.5 accent-emerald-500" />
                    <span>${VV.escapeHtml(ck)}</span>
                  </label>`).join('')}
              </div>
              <div class="flex items-center justify-between gap-2 pt-2">
                <button type="button" id="ec-btn-clear-wr" class="px-3 py-1.5 rounded-lg text-xs border border-slate-300 dark:border-slate-700">Clear</button>
                <button type="button" id="ec-btn-save-wr" ${this.wrSaved ? 'disabled' : ''} class="px-4 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white hover:bg-indigo-500 disabled:opacity-50">${this.wrSaved ? 'Logged (+25 XP) ✓' : 'Log Essay Practice (+25 XP)'}</button>
              </div>
            </div>
          </div>`;
      }

      body.innerHTML = `${tabBar}${contentHtml}`;

      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      bind('ec-tab-speaking', () => { this.stopSpeakingMedia(); this.tab = 'speaking'; this.render(); });
      bind('ec-tab-writing', () => { this.stopSpeakingMedia(); this.tab = 'writing'; this.render(); });
      document.querySelectorAll('[data-ec-lvl]').forEach((b) => {
        b.onclick = () => {
          this.stopSpeakingMedia();
          this.level = b.dataset.ecLvl;
          this.spPhase = 'ready';
          this.spSaved = false;
          this.wrSaved = false;
          this.render();
        };
      });

      if (this.tab === 'speaking') {
        const p = this.getActiveSpeakingPrompt();
        bind('sp-btn-read-prompt', () => { if (VV.tts) VV.tts.speak(`${p.title}. ${p.prompt}`, this.lang); });
        bind('sp-btn-start-prep', () => this.startPrepPhase());
        bind('sp-btn-start-rec-now', () => this.startRecordingPhase());
        bind('sp-btn-skip-prep', () => this.startRecordingPhase());
        bind('sp-btn-stop-rec', () => this.finishRecordingPhase());
        bind('sp-btn-cancel', () => { this.stopSpeakingMedia(); this.spPhase = 'ready'; this.render(); });
        bind('sp-btn-retry', () => { this.stopSpeakingMedia(); this.revokeAudioUrl(); this.spPhase = 'ready'; this.spSaved = false; this.render(); });
        bind('sp-btn-save-score', () => this.saveSpeakingScore());
        document.querySelectorAll('[data-sp-rubric]').forEach((b) => {
          b.onclick = () => {
            this.spRubric[b.dataset.spRubric] = Number(b.dataset.spVal);
            this.render();
          };
        });
      } else {
        const ta = document.getElementById('ec-essay-input');
        if (ta) {
          ta.oninput = () => {
            this.wrText = ta.value;
            this.wrSaved = false;
            const slot = document.getElementById('ec-live-coach-slot');
            if (slot) slot.innerHTML = this.renderLiveCoachPanelHtml(this.wrText, this.lang, this.level, false);
          };
          ta.onkeydown = (e) => { if (e && e.stopPropagation) e.stopPropagation(); };
        }
        document.querySelectorAll('[data-ec-acc]').forEach((b) => {
          b.onclick = () => {
            this.wrText = (this.wrText || '') + b.dataset.ecAcc;
            this.render();
            const el = document.getElementById('ec-essay-input');
            if (el && typeof el.focus === 'function') el.focus();
          };
        });
        document.querySelectorAll('[data-ec-chk]').forEach((b) => {
          b.onchange = () => { this.wrChecklist[b.dataset.ecChk] = b.checked; };
        });
        bind('ec-btn-clear-wr', () => { this.wrText = ''; this.wrChecklist = {}; this.wrSaved = false; this.render(); });
        bind('ec-btn-save-wr', () => this.saveWritingEssay());
      }
    },

    /* -----------------------------------------------------------------------
     * AUTO-ENHANCE EXISTING CANON EXAMS VIEW (#view-exams)
     * ----------------------------------------------------------------------- */
    enhanceExamsView(rootEl) {
      const root = rootEl || (typeof document !== 'undefined' && document.getElementById('view-exams'));
      if (!root) return 0;

      const lang = typeof VV.getLang === 'function' ? VV.getLang() : 'fr';
      const level = typeof VV.getLevel === 'function' ? VV.getLevel(lang) : 'B1';
      let attached = 0;

      // 1. Add compact Speaking Mock + Writing Coach bar at top of #view-exams once per render
      if (typeof document !== 'undefined' && typeof document.createElement === 'function' && !root.querySelector('#vv-exam-coach-banner')) {
        const banner = document.createElement('div');
        banner.id = 'vv-exam-coach-banner';
        banner.className = 'mb-4 rounded-2xl border border-amber-500/35 bg-white dark:bg-editorial-card p-3.5 flex flex-wrap items-center justify-between gap-2.5 shadow-sm';
        banner.innerHTML = `
          <div class="text-xs">
            <span class="font-mono text-[10px] uppercase tracking-wider text-amber-500 font-bold block">4-Skill Exam Companion</span>
            <span class="text-slate-500 dark:text-slate-400">Practice timed oral production with local audio playback or live CEFR essay connector tracking.</span>
          </div>
          <div class="flex flex-wrap items-center gap-2 shrink-0">
            <button type="button" id="vv-exams-btn-speaking" class="px-3.5 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400 transition">Speaking Mock (${level})</button>
            <button type="button" id="vv-exams-btn-writing" class="px-3.5 py-2 rounded-xl text-xs font-bold border border-indigo-500/45 bg-indigo-500/10 text-indigo-400 hover:bg-indigo-500/20 transition">Writing Lab</button>
          </div>`;
        if (typeof root.prepend === 'function') root.prepend(banner);
        const sb = banner.querySelector ? banner.querySelector('#vv-exams-btn-speaking') : null;
        if (sb) sb.onclick = () => this.open('speaking', lang, level);
        const wb = banner.querySelector ? banner.querySelector('#vv-exams-btn-writing') : null;
        if (wb) wb.onclick = () => this.open('writing', lang, level);
      }

      // 2. Attach Live Essay Connector Coach beneath every writing <textarea> inside #view-exams
      const areas = typeof root.querySelectorAll === 'function' ? root.querySelectorAll('textarea') : [];
      areas.forEach((ta) => {
        if (!ta || ta.dataset && ta.dataset.vvCoachBound === '1') return;
        if (ta.dataset) ta.dataset.vvCoachBound = '1';
        const panel = document.createElement('div');
        panel.className = 'mt-2 vv-inline-essay-coach';
        panel.innerHTML = this.renderLiveCoachPanelHtml(ta.value || '', lang, level, true);
        if (ta.parentNode && typeof ta.parentNode.insertBefore === 'function') {
          ta.parentNode.insertBefore(panel, ta.nextSibling);
        }
        if (typeof ta.addEventListener === 'function') {
          ta.addEventListener('input', () => {
            const curLang = typeof VV.getLang === 'function' ? VV.getLang() : lang;
            const curLvl = typeof VV.getLevel === 'function' ? VV.getLevel(curLang) : level;
            panel.innerHTML = this.renderLiveCoachPanelHtml(ta.value || '', curLang, curLvl, true);
          });
        }
        attached += 1;
      });
      return attached;
    }
  };

  // Auto-observe #view-exams & stop mic cleanly whenever modal closes
  if (typeof document !== 'undefined' && document.addEventListener) {
    document.addEventListener('click', (e) => {
      if (e && e.target && e.target.closest && e.target.closest('[data-close-modal="modal-exam-coach"]')) {
        VV.examCoach.stopSpeakingMedia();
      }
    });

    document.addEventListener('DOMContentLoaded', () => {
      const examsEl = document.getElementById('view-exams');
      if (examsEl && typeof MutationObserver !== 'undefined') {
        let scheduled = false;
        const obs = new MutationObserver(() => {
          if (scheduled) return;
          scheduled = true;
          setTimeout(() => {
            scheduled = false;
            if (examsEl.innerHTML && examsEl.innerHTML.trim()) {
              VV.examCoach.enhanceExamsView(examsEl);
            }
          }, 40);
        });
        obs.observe(examsEl, { childList: true, subtree: true });
      }
    });
  }
})();
'''


EXAM_COACH_MODAL_HTML = """  <!-- BATCH 9D: Speaking Mock Simulator & Live Essay Connector Coach Modal -->
  <div id="modal-exam-coach" class="hidden fixed inset-0 z-50 bg-slate-950/75 backdrop-blur-sm flex items-center justify-center p-3 sm:p-4">
    <div class="w-full max-w-3xl max-h-[90vh] flex flex-col rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-editorial-card shadow-2xl overflow-hidden">
      <div class="px-5 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between gap-2 shrink-0">
        <div class="min-w-0">
          <h2 id="modal-exam-coach-title" class="font-serif text-lg font-bold truncate">Speaking & Writing Lab</h2>
          <p id="modal-exam-coach-sub" class="text-[11px] text-slate-500 dark:text-slate-400 truncate">Client-only oral recording & live CEFR essay connector coach.</p>
        </div>
        <button type="button" data-close-modal="modal-exam-coach" class="px-2.5 py-1 rounded-lg text-sm text-slate-400 hover:text-amber-500 shrink-0">×</button>
      </div>
      <div id="modal-exam-coach-body" class="p-4 sm:p-5 overflow-y-auto flex-1"></div>
    </div>
  </div>"""


def write_exam_coach():
    COACH_JS.write_text(EXAM_COACH_CODE.lstrip(), encoding="utf-8", newline="\n")
    print(f"[OK] Wrote js/exam-coach.js ({COACH_JS.stat().st_size / 1024:.1f} KB)")


def patch_app_core():
    core = CORE_PATH.read_text(encoding="utf-8")

    if "vv-btn-home-exam-coach" not in core:
        old_rd_btn = """          <button type="button" id="vv-btn-home-readers" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-emerald-500/45 bg-emerald-500/10 text-emerald-500 dark:text-emerald-300 hover:bg-emerald-500/20 transition">
            i+1 Micro-Readers${VV.readersApp ? ` (${VV.readersApp.getCompletedCount(lang)}/6)` : ''}
          </button>"""
        new_rd_btn = (
            old_rd_btn + "\n"
            '          <button type="button" id="vv-btn-home-exam-coach" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-amber-500/45 bg-amber-500/10 text-amber-500 dark:text-amber-300 hover:bg-amber-500/20 transition">\n'
            '            Speaking & Essay Lab\n'
            '          </button>'
        )
        if old_rd_btn not in core:
            raise RuntimeError("Could not locate vv-btn-home-readers in js/app-core.js")
        core = core.replace(old_rd_btn, new_rd_btn, 1)

        old_rd_bind = "const rdBtn = document.getElementById('vv-btn-home-readers');\n    if (rdBtn) rdBtn.onclick = () => { if (VV.readersApp) VV.readersApp.open(lang); };"
        new_rd_bind = (
            old_rd_bind + "\n\n"
            "    const ecBtn = document.getElementById('vv-btn-home-exam-coach');\n"
            "    if (ecBtn) ecBtn.onclick = () => { if (VV.examCoach) VV.examCoach.open('speaking', lang, level); };"
        )
        if old_rd_bind not in core:
            raise RuntimeError("Could not locate vv-btn-home-readers listener in js/app-core.js")
        core = core.replace(old_rd_bind, new_rd_bind, 1)

    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Patched js/app-core.js (Home Daily Study Hub Speaking & Essay Lab button)")


def wire_index_and_sw():
    html = INDEX_PATH.read_text(encoding="utf-8")

    if 'id="modal-exam-coach"' not in html:
        if 'id="modal-readers"' in html:
            html = html.replace(
                "  <!-- BATCH 9C: i+1 Graded Micro-Readers Modal -->",
                EXAM_COACH_MODAL_HTML + "\n\n  <!-- BATCH 9C: i+1 Graded Micro-Readers Modal -->",
                1,
            )
        else:
            html = html.replace("</body>", EXAM_COACH_MODAL_HTML + "\n</body>", 1)

    if "exam-coach.js" not in html:
        tag = f'<script src="/js/exam-coach.js?v={CACHE_TAG}"></script>'
        html, n = re.subn(
            r'(<script\s+src="/js/graded-readers\.js(?:\?v=[\w.-]+)?"></script>)',
            lambda m: m.group(1) + "\n  " + tag,
            html,
            count=1,
        )
        if n != 1:
            raise RuntimeError("Could not locate /js/graded-readers.js script tag in index.html")

    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_PATH.read_text(encoding="utf-8")
    if "/js/exam-coach.js" not in sw:
        sw = sw.replace(
            "'/js/graded-readers.js",
            f"'/js/exam-coach.js?v={CACHE_TAG}',\n  '/js/graded-readers.js",
            1,
        )
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Wired js/exam-coach.js & #modal-exam-coach into index.html & sw.js ({CACHE_TAG})")


E2E_9D_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 9D QA FAILED: ' + m); };
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/b1', hash: '', search: '' };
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
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;
const ec = VV.examCoach;

// 1. Verify 18 Speaking & 18 Writing prompts across FR/DE/ES (A1-C2)
['fr', 'de', 'es'].forEach((l) => {
  ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'].forEach((lv) => {
    assert(ec.SPEAKING_PROMPTS[l][lv] && ec.SPEAKING_PROMPTS[l][lv].bullets.length >= 3, `Missing speaking prompt ${l}/${lv}`);
    assert(ec.WRITING_PROMPTS[l][lv] && ec.WRITING_PROMPTS[l][lv].prompt.length > 20, `Missing writing prompt ${l}/${lv}`);
    assert(ec.getConnectors(l, lv).length >= 7, `Missing connectors ${l}/${lv}`);
  });
});

// 2. Unicode-safe Essay Connector & Word-Count Analyzer (FR, DE with ß/ü, ES with accents)
const frEssay = "D'abord, les transports publics réduisent la pollution urbaine. De plus, les quartiers deviennent plus calmes.\n\nCependant, bien que cette mesure soit utile, il faut offrir des bus fiables en périphérie. En conclusion, la transition réussit avec des alternatives.";
const frAnalysis = ec.analyzeEssay(frEssay, 'fr', 'B1');
assert(frAnalysis.paragraphs === 2, 'Expected 2 paragraphs, got ' + frAnalysis.paragraphs);
assert(frAnalysis.used.includes("d'abord") && frAnalysis.used.includes('de plus') && frAnalysis.used.includes('cependant') && frAnalysis.used.includes('bien que') && frAnalysis.used.includes('en conclusion'), 'FR connector detection failed: ' + JSON.stringify(frAnalysis.used));

const deEssay = "Zunächst spart man Zeit. Außerdem arbeitet man ruhiger, obwohl der Austausch fehlt. Dennoch bleibt es sinnvoll.";
const deAnalysis = ec.analyzeEssay(deEssay, 'de', 'B2');
assert(deAnalysis.used.includes('obwohl') && deAnalysis.used.includes('dennoch'), 'DE connector detection failed: ' + JSON.stringify(deAnalysis.used));
const deB1 = ec.analyzeEssay("Außerdem ist es gut, obwohl es regnet.", 'de', 'B1');
assert(deB1.used.includes('außerdem') && deB1.used.includes('obwohl'), 'DE Unicode connector (außerdem) failed');

const esEssay = "En primer lugar, el libro ayuda. Además, sin embargo, aunque cuesta tiempo, aprendemos mejor.";
const esAnalysis = ec.analyzeEssay(esEssay, 'es', 'B1');
assert(esAnalysis.used.includes('en primer lugar') && esAnalysis.used.includes('además') && esAnalysis.used.includes('sin embargo') && esAnalysis.used.includes('aunque'), 'ES connector detection failed: ' + JSON.stringify(esAnalysis.used));

// 3. Speaking Mock Simulator rubric scoring & XP persistence
VV.state.xp = 100;
ec.open('speaking', 'fr', 'B2');
assert((rendered['modal-exam-coach-body'] || '').includes('DELF B2 SPEAKING'), 'Speaking modal did not render DELF B2 prompt');
ec.spPhase = 'review';
ec.spElapsed = 145;
ec.spRubric = { task: 5, coherence: 4, lexis: 4, fluency: 4 };
const score = ec.saveSpeakingScore();
assert(score === 17 && VV.state.speakingHistory.length === 1 && VV.state.xp === 130, 'Speaking score persistence/XP failed');

// 4. Writing Lab save & XP persistence
ec.open('writing', 'fr', 'B1');
ec.wrText = frEssay;
const wRes = ec.saveWritingEssay();
assert(wRes && VV.state.writingHistory.length === 1 && VV.state.xp === 155, 'Writing essay persistence/XP failed');

// 5. Auto-attach Live Essay Connector Coach inside simulated #view-exams textarea
const insertedNodes = [];
let taInputCb = null;
const fakeTextarea = {
  value: '',
  dataset: {},
  nextSibling: null,
  parentNode: { insertBefore: (node) => insertedNodes.push(node) },
  addEventListener: (ev, fn) => { if (ev === 'input') taInputCb = fn; }
};
const prependedBanners = [];
const fakeExamsRoot = {
  querySelector: () => null,
  querySelectorAll: (sel) => sel === 'textarea' ? [fakeTextarea] : [],
  prepend: (el) => prependedBanners.push(el)
};
const countAttached = ec.enhanceExamsView(fakeExamsRoot);
assert(countAttached === 1 && prependedBanners.length === 1 && insertedNodes.length === 1, 'Canon Exams auto-enhancement failed');
fakeTextarea.value = "D'abord, cependant, bien que nous soyons prêts.";
taInputCb();
assert(insertedNodes[0].innerHTML.includes('✓'), 'Inline Canon Exams essay coach did not update live on textarea input');

// 6. Home Daily Study Hub renders Speaking & Essay Lab button
VV.injectHomeBeginnerHub();
const hubHtml = homePrepended[homePrepended.length - 1].innerHTML;
assert(hubHtml.includes('vv-btn-home-exam-coach'), 'Home Hub missing Speaking & Essay Lab button');

ec.stopSpeakingMedia();
console.log('[PASS] Batch 9D QA PASSED: 18 Speaking + 18 Writing prompts, Unicode CEFR connectors, MediaRecorder rubric (+30 XP), Canon Exams auto-coach & Home Hub verified!');
process.exit(0);
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/retention-engine.js", "js/active-drills.js", "js/graded-readers.js", "js/exam-coach.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_9D_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 9D E2E failed:\n{ut.stderr}")


def main():
    write_exam_coach()
    patch_app_core()
    wire_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 9D COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()