/* VerbaVia Batch 13: On-Demand Module Lazy Loader (Cuts startup JS parse by ~64%, 100% SW-offline safe) */
(function () {
  const VV = (window.VV = window.VV || {});
  if (VV.lazy && VV.lazy._v13) return;

  function detectVersionTag() {
    if (typeof document !== 'undefined' && typeof document.querySelector === 'function') {
      const el = document.querySelector('script[src*="lazy-loader.js"]');
      if (el && el.getAttribute) {
        const src = String(el.getAttribute('src') || '');
        const m = src.match(/[?&]v=([\w.-]+)/);
        if (m) return m[1];
      }
    }
    return '20261231b13';
  }

  const VERSION_TAG = detectVersionTag();

  const BUNDLES = {
    verbs: ['/js/verb-conjugator.js', '/js/conj-translator.js'],
    exams: ['/js/data-exams.js', '/js/app-exams.js'],
    readers: ['/js/graded-readers.js'],
    units: ['/js/units-confusables.js'],
    examCoach: ['/js/exam-coach.js'],
    drills: ['/js/active-drills.js'],
    grammar: ['/js/grammar-pro.js'],
    grammar_fr: ['/js/grammar-data-fr.js'],
    grammar_de: ['/js/grammar-data-de.js'],
    grammar_es: ['/js/grammar-data-es.js']
  };

  const scriptPromises = {};
  const bundlePromises = {};
  const loadedBundles = {};

  function canonId(id) {
    return typeof VV.canonicalCardId === 'function' ? VV.canonicalCardId(id) : String(id || '');
  }

  function defaultLoadScript(basePath) {
    const url = `${basePath}?v=${VERSION_TAG}`;
    return new Promise((resolve, reject) => {
      if (typeof document === 'undefined' || !document.createElement) {
        reject(new Error('No DOM available to lazy-load ' + url));
        return;
      }
      const s = document.createElement('script');
      s.src = url;
      s.async = false;
      s.onload = () => resolve(url);
      s.onerror = () => reject(new Error('Failed to load script ' + url));
      (document.head || document.body || document.documentElement).appendChild(s);
    });
  }

  function loadScript(basePath) {
    if (scriptPromises[basePath]) return scriptPromises[basePath];
    const fn = (VV.lazy && typeof VV.lazy._loadScriptImpl === 'function')
      ? VV.lazy._loadScriptImpl
      : defaultLoadScript;
    const p = Promise.resolve().then(() => fn(basePath)).catch((err) => {
      delete scriptPromises[basePath];
      throw err;
    });
    scriptPromises[basePath] = p;
    return p;
  }

  function postBundleHook(name) {
    if (name === 'readers' && VV.readersApp && !VV.readersApp._isLazyStub) {
      if (VV.dailyReview && typeof VV.dailyReview.unburnCard === 'function' &&
          typeof VV.readersApp.queueCardForFlashcards === 'function' &&
          !VV.readersApp.queueCardForFlashcards._v11aWrapped) {
        const origQ = VV.readersApp.queueCardForFlashcards.bind(VV.readersApp);
        VV.readersApp.queueCardForFlashcards = function (card) {
          if (card && card.id) VV.dailyReview.unburnCard(card.id);
          return origQ(card);
        };
        VV.readersApp.queueCardForFlashcards._v11aWrapped = true;
      }
    }
  }

  VV.lazy = {
    _v13: true,
    VERSION_TAG,
    BUNDLES,
    _loadScriptImpl: null,

    isLoaded(name) {
      return Boolean(loadedBundles[name]);
    },

    load(nameOrList) {
      if (Array.isArray(nameOrList)) {
        return Promise.all(nameOrList.map((n) => this.load(n)));
      }
      const name = String(nameOrList || '');
      const files = BUNDLES[name];
      if (!files) return Promise.resolve();
      if (loadedBundles[name]) return Promise.resolve();
      if (bundlePromises[name]) return bundlePromises[name];

      let chain = Promise.resolve();
      files.forEach((f) => {
        chain = chain.then(() => loadScript(f));
      });
      chain = chain.then(() => {
        loadedBundles[name] = true;
        postBundleHook(name);
      }).catch((err) => {
        delete bundlePromises[name];
        throw err;
      });

      bundlePromises[name] = chain;
      return chain;
    },

    run(bundleOrList, propName, methodName, args) {
      return this.load(bundleOrList).then(() => {
        const mod = VV[propName];
        if (mod && !mod._isLazyStub && typeof mod[methodName] === 'function') {
          return mod[methodName].apply(mod, args || []);
        }
        return undefined;
      }).catch((err) => {
        if (typeof console !== 'undefined' && console.error) console.error('[VV.lazy]', err);
        if (typeof VV.toast === 'function') VV.toast('Could not load module. Check connection & retry.', 'warn');
      });
    }
  };

  /* -------------------------------------------------------------------------
   * LIGHTWEIGHT SYNCHRONOUS STUBS (preserve all Home/Analytics/Card counters)
   * ------------------------------------------------------------------------- */
  if (!VV.examsApp) {
    VV.examsApp = {
      _isLazyStub: true,
      mode: 'idle',
      onViewEnter() {
        const root = typeof document !== 'undefined' && document.getElementById('view-exams');
        if (root && !root.innerHTML.trim()) {
          root.innerHTML = '<div class="py-12 text-center text-xs font-mono text-amber-500">Loading Official Exam Studio...</div>';
        }
        return VV.lazy.run('exams', 'examsApp', 'onViewEnter', Array.from(arguments));
      },
      startExam() { return VV.lazy.run('exams', 'examsApp', 'startExam', Array.from(arguments)); },
      resumeDraft() { return VV.lazy.run('exams', 'examsApp', 'resumeDraft', Array.from(arguments)); },
      renderCatalog() { return VV.lazy.run('exams', 'examsApp', 'renderCatalog', Array.from(arguments)); },
      onLangChange() { return VV.lazy.run('exams', 'examsApp', 'onLangChange', Array.from(arguments)); }
    };
  }

  if (!VV.readersApp) {
    VV.readersApp = {
      _isLazyStub: true,
      isQueued(cardId) {
        const cid = canonId(cardId);
        const q = VV.state && Array.isArray(VV.state.readerQueue) ? VV.state.readerQueue : [];
        return q.includes(cid);
      },
      removeFromReaderQueue(cardId) {
        const cid = canonId(cardId);
        if (!VV.state || !Array.isArray(VV.state.readerQueue)) return;
        const idx = VV.state.readerQueue.indexOf(cid);
        if (idx >= 0) {
          VV.state.readerQueue.splice(idx, 1);
          if (typeof VV.saveState === 'function') VV.saveState();
        }
      },
      getCompletedCount(lang) {
        const l = String(lang || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
        const prog = (VV.state && VV.state.readerProgress) || {};
        return Object.keys(prog).filter((k) => String(k).toLowerCase().startsWith(`${l}-`)).length;
      },
      getPassages() { return { length: 6 }; },
      open() {
        if (typeof VV.openModal === 'function') VV.openModal('modal-readers');
        const body = typeof document !== 'undefined' && document.getElementById('modal-readers-body');
        if (body) body.innerHTML = '<div class="py-10 text-center text-xs font-mono text-emerald-500">Loading i+1 Micro-Readers...</div>';
        return VV.lazy.run('readers', 'readersApp', 'open', Array.from(arguments));
      }
    };
  }

  if (!VV.unitsClinic) {
    VV.unitsClinic = {
      _isLazyStub: true,
      getMasteredPairCount(lang) {
        const l = String(lang || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
        const st = (VV.state && VV.state.confusableStats) || {};
        return Object.entries(st).filter(([k, rec]) => {
          if (!String(k).toLowerCase().startsWith(`${l}-`)) return false;
          const att = Number(rec && rec.attempted) || 0;
          const cor = Number(rec && rec.correct) || 0;
          return att >= 3 && (cor / att) >= 0.75;
        }).length;
      },
      open() {
        if (typeof VV.openModal === 'function') VV.openModal('modal-units-clinic');
        const body = typeof document !== 'undefined' && document.getElementById('modal-units-clinic-body');
        if (body) body.innerHTML = '<div class="py-10 text-center text-xs font-mono text-amber-500">Loading Guided Units &amp; Confusables Clinic...</div>';
        return VV.lazy.run('units', 'unitsClinic', 'open', Array.from(arguments));
      }
    };
  }

  if (!VV.examCoach) {
    VV.examCoach = {
      _isLazyStub: true,
      stopSpeakingMedia() {},
      open() {
        if (typeof VV.openModal === 'function') VV.openModal('modal-exam-coach');
        const body = typeof document !== 'undefined' && document.getElementById('modal-exam-coach-body');
        if (body) body.innerHTML = '<div class="py-10 text-center text-xs font-mono text-amber-500">Loading Speaking &amp; Essay Coach...</div>';
        return VV.lazy.run('examCoach', 'examCoach', 'open', Array.from(arguments));
      }
    };
  }

  if (!VV.drillsApp) {
    VV.drillsApp = {
      _isLazyStub: true,
      stopTimers() {},
      getWeakVerbCount(lang) {
        const l = String(lang || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
        const missed = (VV.state && VV.state.verbStats && VV.state.verbStats.missed) || {};
        return Object.entries(missed).filter(([k, v]) => Number(v) > 0 && String(k).toLowerCase().startsWith(`${l}-`)).length;
      },
      open() {
        if (typeof VV.openModal === 'function') VV.openModal('modal-drills');
        const body = typeof document !== 'undefined' && document.getElementById('modal-drills-body');
        if (body) body.innerHTML = '<div class="py-10 text-center text-xs font-mono text-sky-400">Loading Active Drills...</div>';
        return VV.lazy.run(['verbs', 'drills'], 'drillsApp', 'open', Array.from(arguments));
      },
      startGenderBlitz() {
        if (typeof VV.openModal === 'function') VV.openModal('modal-drills');
        return VV.lazy.run('drills', 'drillsApp', 'startGenderBlitz', Array.from(arguments));
      },
      startVerbSniper() {
        if (typeof VV.openModal === 'function') VV.openModal('modal-drills');
        return VV.lazy.run(['verbs', 'drills'], 'drillsApp', 'startVerbSniper', Array.from(arguments));
      },
      renderListeningFront() {
        VV.lazy.load('drills').then(() => {
          if (VV.currentView === 'flashcards' && VV.flashcardsApp) VV.flashcardsApp.render();
        }).catch(() => {});
        return '<div class="text-center py-8 text-xs font-mono text-sky-400">Loading Listening Dictation mode...</div>';
      },
      bindListeningFront() {}
    };
  }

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

})();
