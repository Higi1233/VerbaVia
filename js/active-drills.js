/* VerbaVia Batch 9B: Listening-First Dictation, 60s Gender Blitz & Weak-Verb Sniper */
(function () {
  const VV = (window.VV = window.VV || {});
  if (VV.drillsApp && VV.drillsApp._v9b) return;

  const CORE_VERBS = {
    fr: [
      { word: '\u00eatre', meaning: 'to be' }, { word: 'avoir', meaning: 'to have' },
      { word: 'aller', meaning: 'to go' }, { word: 'faire', meaning: 'to do, to make' },
      { word: 'pouvoir', meaning: 'to be able to, can' }, { word: 'vouloir', meaning: 'to want' },
      { word: 'devoir', meaning: 'must, to have to' }, { word: 'savoir', meaning: 'to know (fact)' },
      { word: 'venir', meaning: 'to come' }, { word: 'prendre', meaning: 'to take' },
      { word: 'voir', meaning: 'to see' }, { word: 'dire', meaning: 'to say, to tell' }
    ],
    de: [
      { word: 'sein', meaning: 'to be' }, { word: 'haben', meaning: 'to have' },
      { word: 'werden', meaning: 'to become' }, { word: 'k\u00f6nnen', meaning: 'can, to be able to' },
      { word: 'm\u00fcssen', meaning: 'must, to have to' }, { word: 'gehen', meaning: 'to go' },
      { word: 'machen', meaning: 'to do, to make' }, { word: 'kommen', meaning: 'to come' }
    ],
    es: [
      { word: 'ser', meaning: 'to be (essence)' }, { word: 'estar', meaning: 'to be (state/place)' },
      { word: 'haber', meaning: 'to have (auxiliary)' }, { word: 'ir', meaning: 'to go' },
      { word: 'tener', meaning: 'to have' }, { word: 'hacer', meaning: 'to do, to make' }
    ]
  };

  const CORE_TENSES = {
    fr: new Set(['Pr\u00e9sent', 'Pass\u00e9 compos\u00e9', 'Imparfait', 'Futur simple', 'Conditionnel pr\u00e9sent', 'Subjonctif pr\u00e9sent']),
    de: new Set(['Pr\u00e4sens', 'Pr\u00e4teritum', 'Perfekt', 'Futur I', 'Konjunktiv II Pr\u00e4teritum']),
    es: new Set(['Presente', 'Pret\u00e9rito indefinido', 'Pret\u00e9rito imperfecto', 'Futuro simple', 'Condicional simple', 'Subjuntivo presente'])
  };

  function shuffle(arr) {
    const a = (arr || []).slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      const t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  function normText(s) {
    return String(s || '').trim().toLowerCase().replace(/\u2019/g, "'").replace(/[.,!?;:\u00bf\u00a1]/g, '').replace(/\s+/g, ' ');
  }

  function stripAccents(s) {
    return typeof VV.stripDiacritics === 'function'
      ? VV.stripDiacritics(s)
      : String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  }

  function levenshtein(a, b) {
    const s = String(a || ''), t = String(b || '');
    const m = s.length, n = t.length;
    if (!m) return n;
    if (!n) return m;
    const dp = Array.from({ length: n + 1 }, (_, j) => j);
    for (let i = 1; i <= m; i++) {
      let prev = dp[0];
      dp[0] = i;
      for (let j = 1; j <= n; j++) {
        const tmp = dp[j];
        dp[j] = s[i - 1] === t[j - 1] ? prev : 1 + Math.min(prev, dp[j], dp[j - 1]);
        prev = tmp;
      }
    }
    return dp[n];
  }

  function accentChars(lang) {
    if (lang === 'de') return ['\u00e4', '\u00f6', '\u00fc', '\u00df', '\u00c4', '\u00d6', '\u00dc'];
    if (lang === 'es') return ['\u00e1', '\u00e9', '\u00ed', '\u00f3', '\u00fa', '\u00f1', '\u00fc'];
    return ['\u00e9', '\u00e8', '\u00ea', '\u00e0', '\u00e7', '\u00f9', '\u00f4', '\u00ee', '\u0153'];
  }

  function ensureDrillStats() {
    if (!VV.state) VV.state = {};
    if (!VV.state.drillStats || typeof VV.state.drillStats !== 'object') {
      VV.state.drillStats = { genderBest: { fr: 0, de: 0, es: 0 }, sniperBest: { fr: 0, de: 0, es: 0 } };
    }
    if (!VV.state.drillStats.genderBest) VV.state.drillStats.genderBest = { fr: 0, de: 0, es: 0 };
    if (!VV.state.drillStats.sniperBest) VV.state.drillStats.sniperBest = { fr: 0, de: 0, es: 0 };
    return VV.state.drillStats;
  }

  function ensureVerbStats(lang) {
    if (!VV.state) VV.state = {};
    if (!VV.state.verbStats || typeof VV.state.verbStats !== 'object') {
      VV.state.verbStats = { attempted: 0, correct: 0, byLang: {}, missed: {} };
    }
    if (!VV.state.verbStats.byLang) VV.state.verbStats.byLang = {};
    if (!VV.state.verbStats.byLang[lang]) VV.state.verbStats.byLang[lang] = { attempted: 0, correct: 0 };
    if (!VV.state.verbStats.missed) VV.state.verbStats.missed = {};
    if (!VV.state.verbStats.missedUpdatedAt || typeof VV.state.verbStats.missedUpdatedAt !== 'object') VV.state.verbStats.missedUpdatedAt = {};
    return VV.state.verbStats;
  }

  function genderButtonsFor(lang) {
    if (lang === 'de') {
      return [
        { key: 'm', num: '1', label: 'der', sub: 'Masculine', cls: 'border-sky-500/45 bg-sky-500/10 hover:bg-sky-500/20 text-sky-500 dark:text-sky-300' },
        { key: 'f', num: '2', label: 'die', sub: 'Feminine', cls: 'border-rose-500/45 bg-rose-500/10 hover:bg-rose-500/20 text-rose-500 dark:text-rose-300' },
        { key: 'n', num: '3', label: 'das', sub: 'Neuter', cls: 'border-emerald-500/45 bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-500 dark:text-emerald-300' }
      ];
    }
    if (lang === 'es') {
      return [
        { key: 'm', num: '1', label: 'el / un', sub: 'Masculine', cls: 'border-sky-500/45 bg-sky-500/10 hover:bg-sky-500/20 text-sky-500 dark:text-sky-300' },
        { key: 'f', num: '2', label: 'la / una', sub: 'Feminine', cls: 'border-rose-500/45 bg-rose-500/10 hover:bg-rose-500/20 text-rose-500 dark:text-rose-300' }
      ];
    }
    return [
      { key: 'm', num: '1', label: 'le / un', sub: 'Masculine', cls: 'border-sky-500/45 bg-sky-500/10 hover:bg-sky-500/20 text-sky-500 dark:text-sky-300' },
      { key: 'f', num: '2', label: 'la / une', sub: 'Feminine', cls: 'border-rose-500/45 bg-rose-500/10 hover:bg-rose-500/20 text-rose-500 dark:text-rose-300' }
    ];
  }

  function canonicalSingularGender(card) {
    const g = String((card && card.gender) || '').trim().toLowerCase();
    const a = String((card && card.article) || '').trim().toLowerCase();
    const lang = String((card && card.lang) || 'fr').toLowerCase();
    if (g === 'pl' || g === 'plural' || a === 'les' || a === 'los' || a === 'las') return '';
    if (g === 'm' || g === 'masc' || a === 'le' || a === 'der' || a === 'el') return 'm';
    if (g === 'f' || g === 'fem' || a === 'la') return 'f';
    if (lang === 'de' && (g === 'n' || g === 'neut' || a === 'das')) return 'n';
    if (lang === 'de' && a === 'die') return 'f';
    return '';
  }

  // Split a conjugated form string from VV.verbConjugator into { prompt, answer, variants }
  function splitConjugationItem(lang, item) {
    const raw = String((item && item.form) || '').trim();
    const tense = String((item && item.tense) || '').trim();
    let prompt = '';
    let answer = raw;

    if (lang === 'fr') {
      const mQueElide = raw.match(/^(qu'(?:il\/elle|ils\/elles))\s+(.+)$/i);
      const mQueJ = raw.match(/^(que\s+j')(.+)$/i);
      const mQue = raw.match(/^(que\s+(?:je|tu|nous|vous))\s+(.+)$/i);
      const mJ = raw.match(/^(j')(.+)$/i);
      const mSubj = raw.match(/^(je|tu|il\/elle|nous|vous|ils\/elles)\s+(.+)$/i);
      const mImp = raw.match(/^(.+?)\s*(\((?:tu|nous|vous)\))$/i);
      if (mQueElide) { prompt = mQueElide[1]; answer = mQueElide[2]; }
      else if (mQueJ) { prompt = mQueJ[1]; answer = mQueJ[2]; }
      else if (mQue) { prompt = mQue[1]; answer = mQue[2]; }
      else if (mJ) { prompt = mJ[1]; answer = mJ[2]; }
      else if (mSubj) { prompt = mSubj[1]; answer = mSubj[2]; }
      else if (mImp) { prompt = mImp[2]; answer = mImp[1]; }
      else { prompt = tense; answer = raw; }
    } else if (lang === 'de') {
      const mSubj = raw.match(/^(ich|du|er\/sie\/es|wir|ihr|sie\/Sie)\s+(.+)$/);
      const mImp = raw.match(/^(.+?)\s*(\((?:du|ihr)\))$/i);
      if (mSubj) { prompt = mSubj[1]; answer = mSubj[2]; }
      else if (mImp) { prompt = mImp[2]; answer = mImp[1]; }
      else { prompt = tense; answer = raw; }
    } else if (lang === 'es') {
      const mSubj = raw.match(/^(yo|t\u00fa|\u00e9l\/ella|nosotros|vosotros|ellos\/ellas)\s+(.+)$/i);
      const mImp = raw.match(/^(.+?)\s*(\((?:t\u00fa|Ud\.|nosotros|vosotros|Uds\.)\))$/i);
      if (mSubj) { prompt = mSubj[1]; answer = mSubj[2]; }
      else if (mImp) { prompt = mImp[2]; answer = mImp[1]; }
      else { prompt = tense; answer = raw; }
    }

    // Expand optional French agreement markers like allé(e) or allé(e)s into clean accepted variants
    const expandOptional = (str) => {
      const set = new Set();
      const s = String(str || '').trim();
      set.add(s);
      if (s.includes('(e)s')) {
        set.add(s.replace(/\(e\)s/g, 's'));
        set.add(s.replace(/\(e\)s/g, 'es'));
      }
      if (s.includes('(e)')) {
        set.add(s.replace(/\(e\)/g, ''));
        set.add(s.replace(/\(e\)/g, 'e'));
      }
      return Array.from(set);
    };

    const variants = new Set();
    expandOptional(answer).forEach((v) => variants.add(normText(v)));
    expandOptional(raw).forEach((v) => variants.add(normText(v)));
    // Also accept single-pronoun full forms (e.g. "il est", "elle est", "er ist", "él es")
    if (prompt.includes('/')) {
      const pref = prompt.startsWith("qu'") ? "qu'" : '';
      const cleanP = prompt.replace(/^qu'/, '');
      cleanP.split('/').forEach((singleP) => {
        expandOptional(answer).forEach((v) => variants.add(normText(`${pref}${singleP} ${v}`)));
      });
    } else if (prompt && !prompt.startsWith('(') && prompt !== tense) {
      const sep = prompt.endsWith("'") ? '' : ' ';
      expandOptional(answer).forEach((v) => variants.add(normText(`${prompt}${sep}${v}`)));
    }

    const displayAnswer = answer.replace(/\(e\)/g, '');
    return { tense, prompt: prompt || tense, answer: displayAnswer, rawAnswer: answer, variants: Array.from(variants).filter(Boolean) };
  }

  VV.drillsApp = {
    _v9b: true,
    mode: null, // 'gender' | 'sniper'

    // Listening-first flashcard dictation state
    _dictCardId: '',
    _dictVal: '',
    _dictVerdict: '', // '' | 'exact' | 'close' | 'wrong'
    _lastAutoSpokenId: '',

    // Gender Blitz state
    _gbLang: 'fr',
    _gbPool: [],
    _gbIdx: 0,
    _gbTimeLeft: 60,
    _gbTimer: null,
    _gbScore: 0,
    _gbAttempted: 0,
    _gbStreak: 0,
    _gbMaxStreak: 0,
    _gbMissed: [],
    _gbLastFlash: '',
    _gbAutoAudio: false,
    _gbDone: false,

    // Weak-Verb Sniper state
    _snLang: 'fr',
    _snScope: 'core', // 'core' | 'all'
    _snChoiceMode: false,
    _snQuestions: [],
    _snIdx: 0,
    _snTyped: '',
    _snAnswered: false,
    _snVerdict: '',
    _snCorrect: 0,
    _snHealed: 0,
    _snDone: false,

    /* -----------------------------------------------------------------------
     * 1. LISTENING-FIRST DICTATION (FLASHCARD FRONT FACE)
     * ----------------------------------------------------------------------- */
    gradeDictation(card, rawInput) {
      const user = normText(rawInput);
      if (!user || !card) return 'wrong';
      const bare = normText(card.word);
      const withArt = card.article
        ? normText(card.article === "l'" ? `l'${card.word}` : `${card.article} ${card.word}`)
        : bare;
      const exNorm = card.example ? normText(card.example) : '';

      if (user === bare || user === withArt || (exNorm && user === exNorm)) return 'exact';

      const uPlain = stripAccents(user);
      const bPlain = stripAccents(bare);
      const aPlain = stripAccents(withArt);
      if (uPlain === bPlain || uPlain === aPlain) return 'close';
      if (bare.length >= 5 && (levenshtein(uPlain, bPlain) <= 1 || levenshtein(uPlain, aPlain) <= 1)) return 'close';
      return 'wrong';
    },

    renderListeningFront(card, meta, posLabel) {
      if (!card) return '';
      if (this._dictCardId !== card.id) {
        this._dictCardId = card.id;
        this._dictVal = '';
        this._dictVerdict = '';
      }

      const accBtns = accentChars(card.lang).map((ch) =>
        `<button type="button" data-fc-dict-acc="${VV.escapeHtml(ch)}" class="px-2 py-0.5 rounded-md text-[11px] font-mono border border-slate-300 dark:border-slate-700 hover:border-amber-500">${VV.escapeHtml(ch)}</button>`
      ).join('');

      let feedbackHtml = '';
      if (this._dictVerdict) {
        const ok = this._dictVerdict === 'exact' || this._dictVerdict === 'close';
        const msg = this._dictVerdict === 'exact'
          ? 'Exact match! Flip card to review full context.'
          : (this._dictVerdict === 'close'
            ? `Accepted (watch accents): ${card.article ? card.article + ' ' : ''}${card.word}`
            : `Written form: ${card.article ? card.article + ' ' : ''}${card.word}`);
        feedbackHtml = `<div class="text-xs font-semibold px-3 py-1.5 rounded-lg ${ok ? 'bg-emerald-500/15 text-emerald-500' : 'bg-rose-500/15 text-rose-400'}">${VV.escapeHtml(msg)}</div>`;
      }

      return `
        <div class="text-center space-y-3 py-3 sm:py-5">
          <div class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-sky-500/15 text-sky-500 dark:text-sky-300 text-[10px] font-mono uppercase tracking-widest font-bold">
            Listening-First Dictation ${posLabel ? '· ' + VV.escapeHtml(posLabel) : ''}
          </div>
          <div class="flex flex-wrap items-center justify-center gap-2 pt-1">
            <button type="button" id="fc-btn-speak-front" class="px-4 py-2.5 rounded-full text-xs font-bold bg-sky-500 text-slate-950 hover:bg-sky-400 transition">Listen Word (${VV.escapeHtml(meta.bcp47)})</button>
            <button type="button" id="fc-btn-speak-front-slow" class="px-3 py-2.5 rounded-full text-xs font-mono border border-sky-500/45 text-sky-500 dark:text-sky-300 hover:bg-sky-500/10 transition">0.75x</button>
            ${card.example ? '<button type="button" id="fc-btn-listen-ex-front" class="px-3.5 py-2.5 rounded-full text-xs font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Hear Example</button>' : ''}
          </div>
          <div data-no-flip="1" class="max-w-md mx-auto pt-1 space-y-2">
            <div class="flex items-center gap-1.5">
              <input id="fc-dict-input" type="text" value="${VV.escapeHtml(this._dictVal)}" placeholder="Type what you hear (optional)..." class="flex-1 min-w-0 px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700" />
              <button type="button" id="fc-btn-dict-check" class="px-3.5 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400 shrink-0">Check</button>
            </div>
            <div class="flex flex-wrap justify-center gap-1">${accBtns}</div>
            ${feedbackHtml}
          </div>
        </div>`;
    },

    bindListeningFront(card, rerender) {
      if (!card || !VV.state || !VV.state.prefs || !VV.state.prefs.listeningMode) return;
      if (VV.flashcardsApp && VV.flashcardsApp.flipped) return;

      // Auto-speak once when arriving on a new card in Listening Mode
      const speakKey = `${card.id}`;
      if (this._lastAutoSpokenId !== speakKey) {
        this._lastAutoSpokenId = speakKey;
        if (VV.tts && typeof VV.tts.speak === 'function') {
          try { VV.tts.speak(card.article ? `${card.article} ${card.word}` : card.word, card.lang); } catch (_e) {}
        }
      }

      const exBtn = document.getElementById('fc-btn-listen-ex-front');
      if (exBtn) {
        exBtn.onclick = (e) => {
          if (e && e.stopPropagation) e.stopPropagation();
          if (card.example && VV.tts) VV.tts.speak(card.example, card.lang);
        };
      }

      const inp = document.getElementById('fc-dict-input');
      const runCheck = () => {
        const val = inp ? inp.value : this._dictVal;
        this._dictVal = val;
        this._dictVerdict = this.gradeDictation(card, val);
        if (VV.sfx) VV.sfx.play(this._dictVerdict === 'wrong' ? 'wrong' : 'correct');
        rerender();
      };

      if (inp) {
        inp.oninput = () => { this._dictVal = inp.value; };
        inp.onkeydown = (e) => {
          if (e && e.stopPropagation) e.stopPropagation();
          if (e && e.key === 'Enter' && inp.value.trim()) runCheck();
        };
      }
      const ck = document.getElementById('fc-btn-dict-check');
      if (ck) ck.onclick = (e) => { if (e && e.stopPropagation) e.stopPropagation(); runCheck(); };

      document.querySelectorAll('[data-fc-dict-acc]').forEach((b) => {
        b.onclick = (e) => {
          if (e && e.stopPropagation) e.stopPropagation();
          this._dictVal = (this._dictVal || '') + b.dataset.fcDictAcc;
          rerender();
          const el = document.getElementById('fc-dict-input');
          if (el && typeof el.focus === 'function') el.focus();
        };
      });
    },

    /* -----------------------------------------------------------------------
     * 2. 60-SECOND GENDER ARTICLE BLITZ
     * ----------------------------------------------------------------------- */
    stopTimers() {
      if (this._gbTimer) {
        clearInterval(this._gbTimer);
        this._gbTimer = null;
      }
      if (this._kbBound && typeof window !== 'undefined' && window.removeEventListener) {
        window.removeEventListener('keydown', this._kbBound);
        this._kbBound = null;
      }
    },

    setModalHeader(title, subtitle) {
      const t = document.getElementById('modal-drills-title');
      const s = document.getElementById('modal-drills-sub');
      if (t) t.textContent = title;
      if (s) s.textContent = subtitle;
    },

    async startGenderBlitz(langOverride) {
      this.stopTimers();
      const lang = String(langOverride || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
      const activeLvl = typeof VV.getLevel === 'function' ? VV.getLevel(lang) : 'A1';
      const decks = Array.from(new Set([activeLvl, 'A1', 'A2']));
      const loaded = await Promise.all(decks.map((lv) => VV.loadDeck(lang, lv)));

      const seenIds = new Set();
      const studiedNouns = [];
      const freshNouns = [];

      loaded.forEach((d) => {
        (d.cards || []).forEach((c) => {
          if (!c || seenIds.has(c.id)) return;
          seenIds.add(c.id);
          if (String(c.pos || '').toLowerCase() !== 'noun') return;
          const gKey = canonicalSingularGender(c);
          if (!gKey) return;
          const item = Object.assign({}, c, { _gKey: gKey });
          const rec = typeof VV.getCardRecord === 'function' ? VV.getCardRecord(c.id) : { status: 'new' };
          if (rec && rec.status && rec.status !== 'new') studiedNouns.push(item);
          else freshNouns.push(item);
        });
      });

      // Prioritize studied nouns first, then fill with A1/A2 nouns
      const pool = shuffle(studiedNouns).concat(shuffle(freshNouns));
      if (!pool.length) {
        if (typeof VV.toast === 'function') VV.toast('No singular nouns loaded for Gender Blitz.', 'warn');
        return;
      }

      this.mode = 'gender';
      this._gbLang = lang;
      this._gbPool = pool;
      this._gbIdx = 0;
      this._gbTimeLeft = 60;
      this._gbScore = 0;
      this._gbAttempted = 0;
      this._gbStreak = 0;
      this._gbMaxStreak = 0;
      this._gbMissed = [];
      this._gbLastFlash = '';
      this._gbDone = false;

      const meta = (VV.LANG_META && VV.LANG_META[lang]) || { name: lang.toUpperCase() };
      this.setModalHeader(`60s ${meta.name} Gender Blitz`, 'Tap the matching grammatical gender before the clock hits zero (Keys 1-3).');
      if (typeof VV.openModal === 'function') VV.openModal('modal-drills');

      // Attach keyboard shortcuts 1 / 2 / 3 while blitz is active
      if (typeof window !== 'undefined' && window.addEventListener) {
        this._kbBound = (e) => {
          if (this.mode !== 'gender' || this._gbDone) return;
          const modal = document.getElementById('modal-drills');
          if (modal && modal.classList && modal.classList.contains('hidden')) { this.stopTimers(); return; }
          if (e.key === '1') this.answerGender('m');
          else if (e.key === '2') this.answerGender('f');
          else if (e.key === '3' && this._gbLang === 'de') this.answerGender('n');
        };
        window.addEventListener('keydown', this._kbBound);
      }

      this._gbTimer = setInterval(() => {
        const modal = document.getElementById('modal-drills');
        if (modal && modal.classList && modal.classList.contains('hidden')) {
          this.stopTimers();
          return;
        }
        this._gbTimeLeft -= 1;
        if (this._gbTimeLeft <= 0) {
          this._gbTimeLeft = 0;
          this.finishGenderBlitz();
        } else {
          const tEl = document.getElementById('gb-timer-val');
          if (tEl) tEl.textContent = `${this._gbTimeLeft}s`;
          const bar = document.getElementById('gb-timer-bar');
          if (bar && bar.style) bar.style.width = `${Math.round((this._gbTimeLeft / 60) * 100)}%`;
        }
      }, 1000);

      this.renderGenderBlitz();
    },

    answerGender(choiceKey) {
      if (this.mode !== 'gender' || this._gbDone || !this._gbPool.length) return;
      const card = this._gbPool[this._gbIdx % this._gbPool.length];
      this._gbAttempted += 1;
      const ok = choiceKey === card._gKey;

      if (ok) {
        this._gbScore += 1;
        this._gbStreak += 1;
        if (this._gbStreak > this._gbMaxStreak) this._gbMaxStreak = this._gbStreak;
        this._gbLastFlash = 'ok';
        if (VV.sfx) VV.sfx.play('correct');
      } else {
        this._gbStreak = 0;
        this._gbLastFlash = `no:${card.article || choiceKey} ${card.word}`;
        if (!this._gbMissed.some((m) => m.id === card.id)) this._gbMissed.push(card);
        if (VV.sfx) VV.sfx.play('wrong');
      }

      this._gbIdx += 1;
      const nextCard = this._gbPool[this._gbIdx % this._gbPool.length];
      if (this._gbAutoAudio && nextCard && VV.tts) {
        VV.tts.speak(nextCard.word, nextCard.lang);
      }
      this.renderGenderBlitz();
    },

    finishGenderBlitz() {
      this.stopTimers();
      this._gbDone = true;
      const stats = ensureDrillStats();
      const prevBest = Number(stats.genderBest[this._gbLang] || 0);
      if (this._gbScore > prevBest) stats.genderBest[this._gbLang] = this._gbScore;
      const xpEarned = this._gbScore * 2 + (this._gbMaxStreak >= 10 ? 15 : 0);
      if (VV.state) VV.state.xp = (Number(VV.state.xp) || 0) + xpEarned;
      if (typeof VV.saveState === 'function') VV.saveState();
      this.renderGenderBlitz();
    },

    renderGenderBlitz() {
      const body = document.getElementById('modal-drills-body');
      if (!body) return;
      const stats = ensureDrillStats();
      const best = Number(stats.genderBest[this._gbLang] || 0);

      if (this._gbDone) {
        const acc = this._gbAttempted ? Math.round((this._gbScore / this._gbAttempted) * 100) : 0;
        const missedHtml = this._gbMissed.length
          ? `<div class="text-left space-y-1.5 max-h-44 overflow-y-auto pt-2 border-t border-slate-200 dark:border-slate-800">
               <div class="text-[10px] font-mono uppercase tracking-wider text-rose-400 font-bold">Missed Nouns (${this._gbMissed.length})</div>
               ${this._gbMissed.slice(0, 12).map((c) => {
                 const gCls = VV.genderTextClass ? VV.genderTextClass(c.gender, c.article) : 'text-amber-500';
                 return `<div class="flex items-center justify-between text-xs py-1 border-b last:border-b-0 border-slate-200/50 dark:border-slate-800/70">
                   <span class="font-semibold"><span class="${gCls} mr-1">${VV.escapeHtml(c.article || c._gKey)}</span>${VV.escapeHtml(c.word)}</span>
                   <span class="text-slate-400 truncate max-w-[55%]">${VV.escapeHtml(c.meaning)}</span>
                 </div>`;
               }).join('')}
             </div>`
          : '<div class="text-xs text-emerald-500 font-semibold">Flawless round — zero missed genders!</div>';

        body.innerHTML = `
          <div class="text-center space-y-4 py-2">
            <div class="text-[11px] font-mono uppercase tracking-widest text-amber-500 font-bold">60-Second Blitz Complete</div>
            <div class="font-serif text-4xl font-bold text-amber-500">${this._gbScore} <span class="text-lg font-normal text-slate-400">correct</span></div>
            <div class="grid grid-cols-3 gap-2 text-xs">
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] text-slate-400 font-mono">ACCURACY</div><div class="font-bold mt-0.5">${acc}%</div></div>
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] text-slate-400 font-mono">MAX STREAK</div><div class="font-bold mt-0.5">${this._gbMaxStreak}</div></div>
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] text-slate-400 font-mono">BEST (${this._gbLang.toUpperCase()})</div><div class="font-bold text-emerald-500 mt-0.5">${best}</div></div>
            </div>
            ${missedHtml}
            <div class="flex items-center justify-center gap-2 pt-1">
              <button type="button" id="gb-btn-again" class="px-5 py-2.5 rounded-xl text-xs font-bold bg-amber-500 text-slate-950">Play Again</button>
              <button type="button" id="gb-btn-close" class="px-4 py-2.5 rounded-xl text-xs border border-slate-300 dark:border-slate-700">Close</button>
            </div>
          </div>`;

        const ag = document.getElementById('gb-btn-again');
        if (ag) ag.onclick = () => this.startGenderBlitz(this._gbLang);
        const cl = document.getElementById('gb-btn-close');
        if (cl) cl.onclick = () => { this.stopTimers(); if (typeof VV.closeModal === 'function') VV.closeModal('modal-drills'); if (VV.currentView === 'home' && VV.renderHome) VV.renderHome(); };
        return;
      }

      const card = this._gbPool[this._gbIdx % this._gbPool.length];
      const btns = genderButtonsFor(this._gbLang);
      const flashHtml = this._gbLastFlash === 'ok'
        ? '<span class="text-emerald-500 font-bold">Correct!</span>'
        : (this._gbLastFlash.startsWith('no:')
          ? `<span class="text-rose-400 font-bold">Missed → ${VV.escapeHtml(this._gbLastFlash.slice(3))}</span>`
          : '<span class="text-slate-400">Pick the article</span>');

      body.innerHTML = `
        <div class="space-y-4">
          <div class="space-y-1.5">
            <div class="flex items-center justify-between text-xs font-mono">
              <span id="gb-timer-val" class="text-amber-500 font-bold text-sm">${this._gbTimeLeft}s</span>
              <span>Score: <strong class="text-emerald-400">${this._gbScore}</strong> · Streak: <strong class="text-indigo-400">${this._gbStreak}</strong> · Best: ${best}</span>
            </div>
            <div class="h-1.5 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
              <div id="gb-timer-bar" class="h-full bg-gradient-to-r from-amber-500 to-rose-500 transition-all duration-300" style="width:${Math.round((this._gbTimeLeft / 60) * 100)}%"></div>
            </div>
          </div>

          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/75 p-6 text-center space-y-2">
            <div class="text-[11px] font-mono">${flashHtml}</div>
            <div class="font-serif text-3xl sm:text-4xl font-bold tracking-tight">
              <span class="px-2 py-0.5 rounded bg-amber-500/15 text-amber-500 font-mono text-xl mr-2">[___]</span>${VV.escapeHtml(card.word)}
            </div>
            <div class="text-xs text-slate-500 dark:text-slate-400">${VV.escapeHtml(card.meaning)}</div>
            <div class="pt-1">
              <button type="button" id="gb-btn-speak" class="px-3 py-1 rounded-full text-[11px] border border-slate-300 dark:border-slate-700 hover:border-amber-500">Audio</button>
            </div>
          </div>

          <div class="grid ${btns.length === 3 ? 'grid-cols-3' : 'grid-cols-2'} gap-2.5">
            ${btns.map((b) => `
              <button type="button" data-gb-pick="${b.key}" class="min-h-[60px] p-3 rounded-xl border font-bold transition active:scale-[0.98] ${b.cls}">
                <div class="text-base"><span class="hidden sm:inline text-[11px] opacity-60 mr-1">${b.num}·</span>${VV.escapeHtml(b.label)}</div>
                <div class="text-[10px] font-mono opacity-80">${VV.escapeHtml(b.sub)}</div>
              </button>`).join('')}
          </div>

          <div class="flex items-center justify-between text-xs pt-1">
            <label class="inline-flex items-center gap-1.5 text-slate-400 cursor-pointer">
              <input id="gb-auto-audio" type="checkbox" ${this._gbAutoAudio ? 'checked' : ''} class="accent-amber-500" />
              <span>Auto-pronounce nouns</span>
            </label>
            <button type="button" id="gb-btn-finish" class="text-slate-400 hover:text-amber-500 font-mono text-[11px]">Finish Early</button>
          </div>
        </div>`;

      document.querySelectorAll('[data-gb-pick]').forEach((b) => { b.onclick = () => this.answerGender(b.dataset.gbPick); });
      const spk = document.getElementById('gb-btn-speak');
      if (spk) spk.onclick = () => { if (VV.tts) VV.tts.speak(card.word, card.lang); };
      const aa = document.getElementById('gb-auto-audio');
      if (aa) aa.onchange = () => { this._gbAutoAudio = aa.checked; };
      const fin = document.getElementById('gb-btn-finish');
      if (fin) fin.onclick = () => this.finishGenderBlitz();
    },

    /* -----------------------------------------------------------------------
     * 3. WEAK-VERB SNIPER (TARGETS verbStats.missed + CORE IRREGULARS)
     * ----------------------------------------------------------------------- */
    getWeakVerbCount(lang) {
      const prefix = String(lang || 'fr').toLowerCase() + '-';
      const missed = (VV.state && VV.state.verbStats && VV.state.verbStats.missed) || {};
      return Object.entries(missed).filter(([k, n]) => Number(n) > 0 && k.toLowerCase().startsWith(prefix)).length;
    },

    buildSniperQuestions(lang, scope, extraDeckVerbs) {
      if (!VV.verbConjugator || typeof VV.verbConjugator.getAllForms !== 'function') return [];
      const l = String(lang || 'fr').toLowerCase();
      const missedMap = (VV.state && VV.state.verbStats && VV.state.verbStats.missed) || {};
      const meaningLookup = {};
      (CORE_VERBS[l] || []).forEach((v) => { meaningLookup[v.word.toLowerCase()] = v.meaning; });
      (extraDeckVerbs || []).forEach((c) => {
        if (c && c.word) meaningLookup[String(c.word).toLowerCase()] = String(c.meaning || '').split(';')[0];
      });

      const targets = [];
      const seenKey = new Set();

      // 1. Pull weak verbs directly from VV.state.verbStats.missed for this language
      const missedEntries = Object.entries(missedMap)
        .filter(([k, n]) => Number(n) > 0 && k.toLowerCase().startsWith(`${l}-`))
        .sort((a, b) => Number(b[1]) - Number(a[1]));

      missedEntries.forEach(([k, n]) => {
        const body = k.replace(new RegExp(`^${l}-`, 'i'), '');
        const parts = body.split(':');
        const verb = (parts[0] || '').trim().toLowerCase();
        const prefTense = (parts[1] || '').trim().toLowerCase();
        if (!verb) return;
        const forms = VV.verbConjugator.getAllForms(l, verb) || [];
        if (!forms.length) return;
        const pool = prefTense
          ? forms.filter((f) => f.tense.toLowerCase().includes(prefTense))
          : (scope === 'core' ? forms.filter((f) => CORE_TENSES[l] && CORE_TENSES[l].has(f.tense)) : forms);
        const chosen = shuffle(pool.length ? pool : forms)[0];
        if (!chosen) return;
        const sig = `${verb}|${chosen.tense}|${chosen.form}`;
        if (!seenKey.has(sig)) {
          seenKey.add(sig);
          targets.push({ verb, meaning: meaningLookup[verb] || '', item: chosen, missedKey: k, missCount: Number(n), isWeak: true });
        }
      });

      // 2. Pad up to 10 prompts with core irregulars + studied deck verbs
      const fallbackPool = shuffle((CORE_VERBS[l] || []).concat(shuffle(extraDeckVerbs || []).slice(0, 12)));
      let guard = 0;
      while (targets.length < 10 && fallbackPool.length && guard < 60) {
        guard += 1;
        const vObj = fallbackPool[guard % fallbackPool.length];
        const verb = String(vObj.word || '').trim().toLowerCase();
        if (!verb || verb.includes(' ')) continue;
        const forms = VV.verbConjugator.getAllForms(l, verb) || [];
        if (!forms.length) continue;
        const pool = scope === 'core' ? forms.filter((f) => CORE_TENSES[l] && CORE_TENSES[l].has(f.tense)) : forms;
        const chosen = shuffle(pool.length ? pool : forms)[0];
        if (!chosen) continue;
        const sig = `${verb}|${chosen.tense}|${chosen.form}`;
        if (seenKey.has(sig)) continue;
        seenKey.add(sig);
        targets.push({
          verb,
          meaning: vObj.meaning || meaningLookup[verb] || '',
          item: chosen,
          missedKey: `${l}-${verb}:${chosen.tense}`,
          missCount: Number(missedMap[`${l}-${verb}:${chosen.tense}`] || 0),
          isWeak: false
        });
      }

      return targets.slice(0, 10).map((t) => {
        const parsed = splitConjugationItem(l, t.item);
        const allVerbForms = VV.verbConjugator.getAllForms(l, t.verb) || [];
        const dists = [];
        const seenAns = new Set([normText(parsed.answer)]);
        shuffle(allVerbForms).forEach((f) => {
          if (dists.length >= 3) return;
          const sp = splitConjugationItem(l, f);
          const n = normText(sp.answer);
          if (n && !seenAns.has(n)) {
            seenAns.add(n);
            dists.push(sp.answer);
          }
        });
        return {
          lang: l,
          verb: t.verb,
          meaning: t.meaning,
          tense: parsed.tense,
          prompt: parsed.prompt,
          answer: parsed.answer,
          fullForm: t.item.form,
          variants: parsed.variants,
          choices: shuffle([parsed.answer, ...dists]),
          missedKey: t.missedKey,
          missCount: t.missCount,
          isWeak: t.isWeak
        };
      });
    },

    gradeSniperAnswer(q, rawInput) {
      const user = normText(rawInput);
      if (!user || !q) return 'wrong';
      if ((q.variants || []).includes(user)) return 'exact';
      const uPlain = stripAccents(user);
      if ((q.variants || []).some((v) => stripAccents(v) === uPlain)) return 'close';
      return 'wrong';
    },

    async startVerbSniper(langOverride, scopeOverride) {
      this.stopTimers();
      const lang = String(langOverride || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
      const scope = scopeOverride || this._snScope || 'core';

      let deckVerbs = [];
      try {
        const dA1 = await VV.loadDeck(lang, 'A1');
        deckVerbs = (dA1.cards || []).filter((c) => String(c.pos || '').toLowerCase() === 'verb' && !String(c.word || '').includes(' '));
      } catch (_e) {}

      const qs = this.buildSniperQuestions(lang, scope, deckVerbs);
      if (!qs.length) {
        if (typeof VV.toast === 'function') VV.toast('Verb conjugator not available.', 'error');
        return;
      }

      this.mode = 'sniper';
      this._snLang = lang;
      this._snScope = scope;
      this._snQuestions = qs;
      this._snIdx = 0;
      this._snTyped = '';
      this._snAnswered = false;
      this._snVerdict = '';
      this._snCorrect = 0;
      this._snHealed = 0;
      this._snDone = false;

      const meta = (VV.LANG_META && VV.LANG_META[lang]) || { name: lang.toUpperCase() };
      const weakN = qs.filter((q) => q.isWeak).length;
      this.setModalHeader(
        `${meta.name} Weak-Verb Sniper`,
        weakN ? `Targeting ${weakN} weak verb(s) from your Watchlist + core irregulars.` : '10 targeted conjugation reps to sharpen verb reflexes.'
      );
      if (typeof VV.openModal === 'function') VV.openModal('modal-drills');
      this.renderVerbSniper();
    },

    submitSniper(valOverride) {
      if (this.mode !== 'sniper' || this._snAnswered || this._snDone) return;
      const q = this._snQuestions[this._snIdx];
      if (!q) return;
      const val = valOverride !== undefined ? valOverride : this._snTyped;
      if (!String(val || '').trim()) return;

      const verdict = this.gradeSniperAnswer(q, val);
      this._snTyped = String(val);
      this._snAnswered = true;
      this._snVerdict = verdict;

      const vs = ensureVerbStats(this._snLang);
      vs.attempted = (Number(vs.attempted) || 0) + 1;
      vs.byLang[this._snLang].attempted = (Number(vs.byLang[this._snLang].attempted) || 0) + 1;

      if (verdict === 'exact' || verdict === 'close') {
        this._snCorrect += 1;
        vs.correct = (Number(vs.correct) || 0) + 1;
        vs.byLang[this._snLang].correct = (Number(vs.byLang[this._snLang].correct) || 0) + 1;
        if (VV.state) VV.state.xp = (Number(VV.state.xp) || 0) + 10;
        // Heal Weak Verbs Watchlist entry
        if (q.missedKey && Number(vs.missed[q.missedKey] || 0) > 0) {
          vs.missed[q.missedKey] = Number(vs.missed[q.missedKey]) - 1;
          if (vs.missed[q.missedKey] <= 0) delete vs.missed[q.missedKey];
          vs.missedUpdatedAt[q.missedKey] = new Date().toISOString();
          this._snHealed += 1;
        }
        if (VV.sfx) VV.sfx.play('correct');
      } else {
        vs.missed[q.missedKey] = (Number(vs.missed[q.missedKey]) || 0) + 1;
        vs.missedUpdatedAt[q.missedKey] = new Date().toISOString();
        if (VV.sfx) VV.sfx.play('wrong');
      }

      if (typeof VV.saveState === 'function') VV.saveState();
      this.renderVerbSniper();
    },

    nextSniper() {
      this._snIdx += 1;
      this._snTyped = '';
      this._snAnswered = false;
      this._snVerdict = '';
      if (this._snIdx >= this._snQuestions.length) {
        this._snDone = true;
        const stats = ensureDrillStats();
        const pct = Math.round((this._snCorrect / Math.max(1, this._snQuestions.length)) * 100);
        if (pct > Number(stats.sniperBest[this._snLang] || 0)) {
          stats.sniperBest[this._snLang] = pct;
          if (typeof VV.saveState === 'function') VV.saveState();
        }
      }
      this.renderVerbSniper();
    },

    renderVerbSniper() {
      const body = document.getElementById('modal-drills-body');
      if (!body) return;

      if (this._snDone) {
        const total = this._snQuestions.length || 1;
        const pct = Math.round((this._snCorrect / total) * 100);
        body.innerHTML = `
          <div class="text-center py-4 space-y-4">
            <div class="text-[11px] font-mono uppercase tracking-widest text-indigo-400 font-bold">Weak-Verb Sniper Complete</div>
            <div class="font-serif text-4xl font-bold ${pct >= 70 ? 'text-emerald-500' : 'text-amber-500'}">${this._snCorrect}/${total} (${pct}%)</div>
            <p class="text-xs text-slate-500 dark:text-slate-400">
              ${this._snHealed > 0 ? `<strong class="text-emerald-500">${this._snHealed}</strong> Weak Verbs Watchlist miss(es) healed!` : 'Missed conjugations were logged to your Weak Verbs Watchlist for targeted review.'}
            </p>
            <div class="flex items-center justify-center gap-2">
              <button type="button" id="sn-btn-again" class="px-5 py-2.5 rounded-xl text-xs font-bold bg-indigo-600 text-white">Another 10 Reps</button>
              <button type="button" id="sn-btn-close" class="px-4 py-2.5 rounded-xl text-xs border border-slate-300 dark:border-slate-700">Close</button>
            </div>
          </div>`;
        const ag = document.getElementById('sn-btn-again');
        if (ag) ag.onclick = () => this.startVerbSniper(this._snLang, this._snScope);
        const cl = document.getElementById('sn-btn-close');
        if (cl) cl.onclick = () => { if (typeof VV.closeModal === 'function') VV.closeModal('modal-drills'); if (VV.currentView === 'analytics' && VV.analyticsApp) VV.analyticsApp.render(); };
        return;
      }

      const q = this._snQuestions[this._snIdx];
      if (!q) return;

      const accBtns = accentChars(q.lang).map((ch) =>
        `<button type="button" data-sn-acc="${VV.escapeHtml(ch)}" class="px-2.5 py-1 rounded-lg text-xs font-mono border border-slate-300 dark:border-slate-700 hover:border-amber-500">${VV.escapeHtml(ch)}</button>`
      ).join('');

      const inputUi = this._snChoiceMode
        ? `<div class="grid grid-cols-2 gap-2">${q.choices.map((opt) => {
            let cls = 'border-slate-200 dark:border-slate-700 hover:border-indigo-500';
            if (this._snAnswered) {
              if (normText(opt) === normText(q.answer)) cls = 'border-emerald-500 bg-emerald-500/15 text-emerald-500 font-bold';
              else if (normText(opt) === normText(this._snTyped)) cls = 'border-rose-500 bg-rose-500/15 text-rose-500';
              else cls = 'opacity-45 border-slate-200 dark:border-slate-800';
            }
            return `<button type="button" data-sn-choice="${VV.escapeHtml(opt)}" ${this._snAnswered ? 'disabled' : ''} class="p-3 rounded-xl border text-center text-sm font-semibold transition ${cls}">${VV.escapeHtml(opt)}</button>`;
          }).join('')}</div>`
        : `<div class="space-y-2">
             <input id="sn-type-input" type="text" value="${VV.escapeHtml(this._snTyped)}" ${this._snAnswered ? 'disabled' : ''} placeholder="Type conjugated form (pronoun optional)..." class="w-full px-3.5 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700 text-sm" />
             <div class="flex flex-wrap gap-1.5">${accBtns}</div>
           </div>`;

      const fbHtml = this._snAnswered
        ? `<div class="rounded-xl border ${this._snVerdict === 'wrong' ? 'border-rose-500/40 bg-rose-500/10' : 'border-emerald-500/40 bg-emerald-500/10'} p-3.5 space-y-1 text-xs">
             <div class="font-bold ${this._snVerdict === 'wrong' ? 'text-rose-500' : 'text-emerald-500'}">
               ${this._snVerdict === 'exact' ? 'Exact!' : (this._snVerdict === 'close' ? 'Accepted (watch accents)' : 'Missed — logged to Weak Verbs Watchlist')}
             </div>
             <div class="font-serif text-base font-bold text-slate-800 dark:text-slate-100">${VV.escapeHtml(q.fullForm)}</div>
           </div>`
        : '';

      body.innerHTML = `
        <div class="space-y-3.5">
          <div class="flex flex-wrap items-center justify-between gap-2 text-xs font-mono text-slate-400">
            <span class="text-indigo-400 font-bold">Rep ${this._snIdx + 1}/${this._snQuestions.length} · Score ${this._snCorrect}</span>
            <div class="flex items-center gap-1.5">
              <button type="button" id="sn-btn-scope" class="px-2 py-0.5 rounded border border-slate-300 dark:border-slate-700 text-[10px] hover:border-indigo-500">${this._snScope === 'core' ? 'Core Tenses' : 'All Tenses'}</button>
              <button type="button" id="sn-btn-mode" class="px-2 py-0.5 rounded border border-slate-300 dark:border-slate-700 text-[10px] hover:border-amber-500">${this._snChoiceMode ? 'Type Mode' : '4 Choices'}</button>
            </div>
          </div>

          <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/75 p-4 space-y-2 text-center">
            <div class="flex items-center justify-center gap-1.5">
              <span class="px-2 py-0.5 rounded bg-indigo-500/15 text-indigo-400 font-mono text-[10px] font-bold uppercase">${VV.escapeHtml(q.tense)}</span>
              ${q.isWeak ? `<span class="px-2 py-0.5 rounded bg-rose-500/15 text-rose-400 font-mono text-[10px] font-bold">WEAK (${q.missCount}x)</span>` : ''}
            </div>
            <div class="font-serif text-2xl sm:text-3xl font-bold">${VV.escapeHtml(q.verb)}</div>
            ${q.meaning ? `<div class="text-xs text-slate-500 dark:text-slate-400">${VV.escapeHtml(q.meaning)}</div>` : ''}
            <div class="pt-1 font-mono text-sm">
              <span class="text-amber-500 font-bold">${VV.escapeHtml(q.prompt)}</span> <span class="text-slate-400">→</span> <span class="px-2 py-0.5 rounded bg-amber-500/15 text-amber-500">_______</span>
            </div>
          </div>

          ${inputUi}
          ${fbHtml}

          <div class="flex items-center justify-between gap-2 pt-1">
            ${!this._snAnswered
              ? `<button type="button" id="sn-btn-skip" class="px-3 py-2 rounded-xl text-xs border border-slate-300 dark:border-slate-700">Reveal</button>
                 ${!this._snChoiceMode ? `<button type="button" id="sn-btn-check" ${this._snTyped.trim() ? '' : 'disabled'} class="px-5 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 disabled:opacity-40">Check Form</button>` : '<span></span>'}`
              : `<button type="button" id="sn-btn-audio" class="px-3 py-2 rounded-xl text-xs border border-slate-300 dark:border-slate-700">Play Audio</button>
                 <button type="button" id="sn-btn-next" class="px-5 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white">${this._snIdx + 1 >= this._snQuestions.length ? 'Finish Sniper' : 'Next Verb \u2192'}</button>`}
          </div>
        </div>`;

      const inp = document.getElementById('sn-type-input');
      if (inp) {
        inp.oninput = () => {
          this._snTyped = inp.value;
          const ck = document.getElementById('sn-btn-check');
          if (ck) ck.disabled = !this._snTyped.trim();
        };
        inp.onkeydown = (e) => {
          if (e && e.stopPropagation) e.stopPropagation();
          if (e && e.key === 'Enter' && this._snTyped.trim() && !this._snAnswered) this.submitSniper();
        };
        if (!this._snAnswered && typeof inp.focus === 'function') inp.focus();
      }
      document.querySelectorAll('[data-sn-acc]').forEach((b) => {
        b.onclick = () => { this._snTyped = (this._snTyped || '') + b.dataset.snAcc; this.renderVerbSniper(); };
      });
      document.querySelectorAll('[data-sn-choice]').forEach((b) => {
        b.onclick = () => this.submitSniper(b.dataset.snChoice);
      });

      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      bind('sn-btn-scope', () => this.startVerbSniper(this._snLang, this._snScope === 'core' ? 'all' : 'core'));
      bind('sn-btn-mode', () => { this._snChoiceMode = !this._snChoiceMode; this.renderVerbSniper(); });
      bind('sn-btn-check', () => this.submitSniper());
      bind('sn-btn-skip', () => this.submitSniper('__skip__'));
      bind('sn-btn-audio', () => { if (VV.tts) VV.tts.speak(q.fullForm.replace(/\([^)]*\)/g, ''), q.lang); });
      bind('sn-btn-next', () => this.nextSniper());
    }
  };

  if (typeof document !== 'undefined' && document.addEventListener) {
    document.addEventListener('click', (e) => {
      if (e && e.target && e.target.closest && e.target.closest('[data-close-modal="modal-drills"]')) {
        VV.drillsApp.stopTimers();
      }
    });
  }
})();
