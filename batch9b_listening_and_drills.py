#!/usr/bin/env python3
r"""
VerbaVia Batch 9B: Listening-First Dictation + 60s Gender Article Blitz + Weak-Verb Sniper
- Creates js/active-drills.js containing:
    1. Listening-First Dictation front-face UI & fuzzy dictation grader for VV.flashcardsApp.
    2. 60-Second Gender Article Blitz (FR le/la, DE der/die/das, ES el/la) with combos,
       studied-noun prioritization, synced high scores & missed-noun review.
    3. 10-Round Weak-Verb Sniper pulling from VV.state.verbStats.missed + core irregulars,
       with Core/All tenses toggle, Typed or 4-Choices mode, and automatic Watchlist healing.
- Patches js/app-core.js, index.html (#modal-drills + script tag), and sw.js (20261228b9b).
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
DRILLS_JS = ROOT / "js" / "active-drills.js"
CORE_PATH = ROOT / "js" / "app-core.js"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261228b9b"


ACTIVE_DRILLS_CODE = r'''/* VerbaVia Batch 9B: Listening-First Dictation, 60s Gender Blitz & Weak-Verb Sniper */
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
          this._snHealed += 1;
        }
        if (VV.sfx) VV.sfx.play('correct');
      } else {
        vs.missed[q.missedKey] = (Number(vs.missed[q.missedKey]) || 0) + 1;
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
'''


DRILLS_MODAL_HTML = """  <!-- BATCH 9B: Active Skill Drills Modal (60s Gender Blitz & Weak-Verb Sniper) -->
  <div id="modal-drills" class="hidden fixed inset-0 z-50 bg-slate-950/75 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="w-full max-w-lg rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-editorial-card shadow-2xl overflow-hidden">
      <div class="px-5 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between gap-2">
        <div>
          <h2 id="modal-drills-title" class="font-serif text-lg font-bold">Active Skill Drill</h2>
          <p id="modal-drills-sub" class="text-[11px] text-slate-500 dark:text-slate-400">Fast recall drills powered by your decks.</p>
        </div>
        <button type="button" data-close-modal="modal-drills" class="px-2.5 py-1 rounded-lg text-sm text-slate-400 hover:text-amber-500">×</button>
      </div>
      <div id="modal-drills-body" class="p-5"></div>
    </div>
  </div>"""


def write_active_drills():
    DRILLS_JS.write_text(ACTIVE_DRILLS_CODE.lstrip(), encoding="utf-8", newline="\n")
    print(f"[OK] Wrote js/active-drills.js ({DRILLS_JS.stat().st_size / 1024:.1f} KB)")


def patch_app_core():
    core = CORE_PATH.read_text(encoding="utf-8")

    # 1. Delegate front-face body to VV.drillsApp.renderListeningFront when prefs.listeningMode is active
    if "renderListeningFront" not in core:
        old_front = """                <div class="text-center space-y-2.5 sm:space-y-3 py-5 sm:py-8">
                  <div class="font-serif text-3xl sm:text-5xl font-bold tracking-tight break-words">${displayArticle}${VV.escapeHtml(card.word)}</div>
                  ${prefs.showIPA && card.ipa ? `<div class="font-mono text-xs sm:text-sm text-indigo-500 dark:text-indigo-300">${VV.escapeHtml(card.ipa)}</div>` : ''}
                  ${posLabel ? `<div class="text-[11px] font-mono uppercase tracking-[0.2em] text-slate-400">${VV.escapeHtml(posLabel)}</div>` : ''}
                  <div class="pt-1.5">
                    <div class="inline-flex items-center gap-1.5"><button type="button" id="fc-btn-speak-front" class="px-4 py-2 rounded-full text-xs font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Pronounce (${meta.bcp47})</button><button type="button" id="fc-btn-speak-front-slow" class="px-3 py-2 rounded-full text-xs font-mono border border-slate-300 dark:border-slate-700 hover:border-indigo-500 text-indigo-500 dark:text-indigo-300 transition" title="Slow 0.75x">0.75x</button></div>
                  </div>
                </div>"""

        new_front = """                ${(prefs.listeningMode && VV.drillsApp && typeof VV.drillsApp.renderListeningFront === 'function')
                  ? VV.drillsApp.renderListeningFront(card, meta, posLabel)
                  : `<div class="text-center space-y-2.5 sm:space-y-3 py-5 sm:py-8">
                  <div class="font-serif text-3xl sm:text-5xl font-bold tracking-tight break-words">${displayArticle}${VV.escapeHtml(card.word)}</div>
                  ${prefs.showIPA && card.ipa ? `<div class="font-mono text-xs sm:text-sm text-indigo-500 dark:text-indigo-300">${VV.escapeHtml(card.ipa)}</div>` : ''}
                  ${posLabel ? `<div class="text-[11px] font-mono uppercase tracking-[0.2em] text-slate-400">${VV.escapeHtml(posLabel)}</div>` : ''}
                  <div class="pt-1.5">
                    <div class="inline-flex items-center gap-1.5"><button type="button" id="fc-btn-speak-front" class="px-4 py-2 rounded-full text-xs font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Pronounce (${meta.bcp47})</button><button type="button" id="fc-btn-speak-front-slow" class="px-3 py-2 rounded-full text-xs font-mono border border-slate-300 dark:border-slate-700 hover:border-indigo-500 text-indigo-500 dark:text-indigo-300 transition" title="Slow 0.75x">0.75x</button></div>
                  </div>
                </div>`}"""
        if old_front not in core:
            raise RuntimeError("Could not locate flashcard front-face block in js/app-core.js")
        core = core.replace(old_front, new_front, 1)

    # 2. Add Listening Dictation toggle to flashcard study toolbar + bindListeningFront in bindEvents()
    if 'data-pref="listeningMode"' not in core:
        old_pref = '<label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="immersionB1Plus" ${prefs.immersionB1Plus ? \'checked\' : \'\'} class="accent-indigo-500" /><span>B1+ Immersion</span></label>'
        new_pref = (
            old_pref + "\n"
            '              <label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="listeningMode" ${prefs.listeningMode ? \'checked\' : \'\'} class="accent-sky-500" /><span>Listening Dictation</span></label>'
        )
        if old_pref not in core:
            raise RuntimeError("Could not locate immersionB1Plus checkbox in js/app-core.js")
        core = core.replace(old_pref, new_pref, 1)

    if "bindListeningFront" not in core:
        old_memo_bind = "if (VV.retention && typeof VV.retention.bindCardMemoUI === 'function') VV.retention.bindCardMemoUI(card, () => this.render());"
        new_memo_bind = (
            old_memo_bind + "\n"
            "      if (VV.drillsApp && typeof VV.drillsApp.bindListeningFront === 'function') VV.drillsApp.bindListeningFront(card, () => this.render());"
        )
        if old_memo_bind not in core:
            raise RuntimeError("Could not locate bindCardMemoUI line in js/app-core.js")
        core = core.replace(old_memo_bind, new_memo_bind, 1)

    # 3. Add Active Skill Drills strip (60s Gender Blitz & Weak-Verb Sniper) to Home Daily Study Hub
    if "vv-btn-home-gblitz" not in core:
        old_picker_slot = "      ${pickerHtml}\n    `;"
        new_picker_slot = """      <div class="mt-3 pt-3 border-t border-slate-200/70 dark:border-slate-800 flex flex-wrap items-center justify-between gap-2">
        <span class="text-[10px] font-mono uppercase tracking-widest text-slate-400 font-bold">Active Skill Drills</span>
        <div class="flex flex-wrap items-center gap-2">
          <button type="button" id="vv-btn-home-gblitz" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-sky-500/45 bg-sky-500/10 text-sky-500 dark:text-sky-300 hover:bg-sky-500/20 transition">
            60s Gender Blitz${(VV.state && VV.state.drillStats && VV.state.drillStats.genderBest && VV.state.drillStats.genderBest[lang]) ? ` (Best ${VV.state.drillStats.genderBest[lang]})` : ''}
          </button>
          <button type="button" id="vv-btn-home-vsniper" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-indigo-500/45 bg-indigo-500/10 text-indigo-500 dark:text-indigo-300 hover:bg-indigo-500/20 transition">
            Weak-Verb Sniper${(VV.drillsApp && VV.drillsApp.getWeakVerbCount(lang) > 0) ? ` (${VV.drillsApp.getWeakVerbCount(lang)})` : ''}
          </button>
        </div>
      </div>
      ${pickerHtml}
    `;"""
        if old_picker_slot not in core:
            raise RuntimeError("Could not locate ${pickerHtml} in injectHomeBeginnerHub()")
        core = core.replace(old_picker_slot, new_picker_slot, 1)

        old_leech_bind = "const lBtn = document.getElementById('vv-btn-home-leech');\n    if (lBtn) lBtn.onclick = () => { if (VV.leechClinic) VV.leechClinic.start(lang); };"
        new_leech_bind = (
            old_leech_bind + "\n\n"
            "    const gbBtn = document.getElementById('vv-btn-home-gblitz');\n"
            "    if (gbBtn) gbBtn.onclick = () => { if (VV.drillsApp) VV.drillsApp.startGenderBlitz(lang); };\n\n"
            "    const vsBtn = document.getElementById('vv-btn-home-vsniper');\n"
            "    if (vsBtn) vsBtn.onclick = () => { if (VV.drillsApp) VV.drillsApp.startVerbSniper(lang); };"
        )
        if old_leech_bind not in core:
            raise RuntimeError("Could not locate vv-btn-home-leech listener in injectHomeBeginnerHub()")
        core = core.replace(old_leech_bind, new_leech_bind, 1)

    # 4. Add Sniper launch button inside Analytics Weak Verbs Watchlist
    if "ana-btn-verb-sniper" not in core:
        old_wv_hdr = '<a href="/${slug}/verbs" data-vv-link="/${slug}/verbs" class="text-xs font-bold text-amber-500 hover:underline">Drill →</a>'
        new_wv_hdr = '<div class="flex items-center gap-2"><button type="button" id="ana-btn-verb-sniper" class="px-2.5 py-1 rounded-lg text-[11px] font-bold bg-indigo-500/15 text-indigo-400 hover:bg-indigo-500 hover:text-white transition">Sniper</button>' + old_wv_hdr + '</div>'
        if old_wv_hdr in core:
            core = core.replace(old_wv_hdr, new_wv_hdr, 1)
            core = core.replace(
                "document.querySelectorAll('[data-ana-exam]').forEach((b) => {",
                "const snBtn = document.getElementById('ana-btn-verb-sniper');\n      if (snBtn) snBtn.onclick = () => { if (VV.drillsApp) VV.drillsApp.startVerbSniper(lang); };\n      document.querySelectorAll('[data-ana-exam]').forEach((b) => {",
                1,
            )

    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Patched js/app-core.js (Listening Dictation front, Home Active Drills bar & Analytics Sniper button)")


def wire_index_and_sw():
    html = INDEX_PATH.read_text(encoding="utf-8")

    if 'id="modal-drills"' not in html:
        if 'id="modal-leech-clinic"' in html:
            html = html.replace(
                "  <!-- BATCH 9A: Leech Clinic Typed Active-Recall Modal -->",
                DRILLS_MODAL_HTML + "\n\n  <!-- BATCH 9A: Leech Clinic Typed Active-Recall Modal -->",
                1,
            )
        else:
            html = html.replace("</body>", DRILLS_MODAL_HTML + "\n</body>", 1)

    if "active-drills.js" not in html:
        tag = f'<script src="/js/active-drills.js?v={CACHE_TAG}"></script>'
        html, n = re.subn(
            r'(<script\s+src="/js/verb-conjugator\.js(?:\?v=[\w.-]+)?"></script>)',
            lambda m: m.group(1) + "\n  " + tag,
            html,
            count=1,
        )
        if n != 1:
            raise RuntimeError("Could not locate /js/verb-conjugator.js script tag in index.html")

    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_PATH.read_text(encoding="utf-8")
    if "/js/active-drills.js" not in sw:
        sw = sw.replace(
            "'/js/verb-conjugator.js",
            f"'/js/active-drills.js?v={CACHE_TAG}',\n  '/js/verb-conjugator.js",
            1,
        )
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Wired js/active-drills.js & #modal-drills into index.html & sw.js ({CACHE_TAG})")


E2E_9B_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 9B QA FAILED: ' + m); };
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
  createElement: (tag) => ({ tagName: tag.toUpperCase(), id: '', className: '', innerHTML: '', textContent: '', style: {}, classList: { add: () => {}, remove: () => {}, toggle: () => {} }, remove: () => {} }),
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
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;
const dr = VV.drillsApp;

// 1. Listening-First Dictation mode hides written word on front face & grades dictation
VV.state.prefs.listeningMode = true;
const frCard = { id: 'fr-a1-0005', lang: 'fr', level: 'A1', word: 'problème', pos: 'noun', gender: 'm', article: 'le', ipa: '/pʁɔ.blɛm/', meaning: 'problem', example: 'Le problème est simple.', exampleEn: 'The problem is simple.' };
VV.flashcardsApp.queue = [frCard];
VV.flashcardsApp.index = 0;
VV.flashcardsApp.totalDeckCards = 800;
VV.flashcardsApp.flipped = false;
VV.flashcardsApp.render();

const fcHtml = rendered['view-flashcards'] || '';
assert(fcHtml.includes('Listening-First Dictation') && fcHtml.includes('id="fc-dict-input"'), 'Listening Dictation front UI did not render');
const frontHtml = fcHtml.split('card-back')[0];
assert(!frontHtml.includes('/pʁɔ.blɛm/') && !frontHtml.includes('problème'), 'Front face should hide word and IPA in Listening Dictation mode');
assert(dr.gradeDictation(frCard, 'le problème') === 'exact', 'Exact dictation grading failed');
assert(dr.gradeDictation(frCard, 'probleme') === 'close', 'Accent-tolerant dictation grading failed');
assert(dr.gradeDictation(frCard, 'bonjour') === 'wrong', 'Wrong dictation should fail');

// 2. 60-Second Gender Article Blitz (prioritizes studied nouns, excludes plural, updates high score & XP)
VV.state.srs = { 'fr-a1-0005': { status: 'mastered', goodCount: 3, reps: 4 } };
VV.loadDeck = async () => ({
  source: 'json',
  cards: [
    frCard,
    { id: 'fr-a1-0006', lang: 'fr', level: 'A1', word: 'maison', pos: 'noun', gender: 'f', article: 'la', meaning: 'house' },
    { id: 'fr-a1-0007', lang: 'fr', level: 'A1', word: 'gens', pos: 'noun', gender: 'pl', article: 'les', meaning: 'people' }
  ]
});

(async () => {
  await dr.startGenderBlitz('fr');
  assert(dr._gbPool.length === 2, 'Plural noun should be excluded from Gender Blitz, got ' + dr._gbPool.length);
  assert(dr._gbPool[0].id === 'fr-a1-0005', 'Studied noun should be prioritized first in Gender Blitz');
  dr.answerGender('m'); // correct for problème
  dr.answerGender('m'); // wrong for maison (should be 'f')
  assert(dr._gbScore === 1 && dr._gbMissed.length === 1, 'Gender Blitz scoring/missed tracking failed');
  dr.finishGenderBlitz();
  assert(VV.state.drillStats.genderBest.fr === 1, 'Gender Blitz personal best did not persist');
  assert((rendered['modal-drills-body'] || '').includes('maison'), 'Missed noun missing from Gender Blitz recap');

  // 3. Weak-Verb Sniper targets verbStats.missed & heals Watchlist upon correct answer
  VV.state.verbStats = { attempted: 1, correct: 0, byLang: { fr: { attempted: 1, correct: 0 } }, missed: { 'fr-aller:Passé composé': 2 } };
  await dr.startVerbSniper('fr', 'core');
  assert(dr._snQuestions.length === 10, 'Expected 10 Weak-Verb Sniper questions, got ' + dr._snQuestions.length);
  const firstQ = dr._snQuestions[0];
  assert(firstQ.verb === 'aller' && firstQ.isWeak === true, 'Weak verb from Watchlist was not prioritized first');
  // Submit exact answer (including optional (e) stripped form) -> heals miss count 2 -> 1
  dr.submitSniper(firstQ.answer);
  assert(dr._snVerdict === 'exact' && dr._snHealed === 1, 'Correct weak-verb recall did not heal Watchlist');
  assert(VV.state.verbStats.missed['fr-aller:Passé composé'] === 1, 'Watchlist miss count did not decrement from 2 to 1');

  // 4. Home Daily Study Hub renders both Active Skill Drills buttons
  VV.injectHomeBeginnerHub();
  const hubHtml = homePrepended[homePrepended.length - 1].innerHTML;
  assert(hubHtml.includes('vv-btn-home-gblitz') && hubHtml.includes('vv-btn-home-vsniper'), 'Home Hub missing Active Skill Drills buttons');
  assert(hubHtml.includes('Best 1'), 'Home Hub missing synced Gender Blitz best score');

  dr.stopTimers();
  console.log('[PASS] Batch 9B QA PASSED: Listening Dictation, 60s Gender Blitz, Weak-Verb Sniper (with Watchlist healing) & Home Hub verified!');
  process.exit(0);
})().catch((e) => { dr.stopTimers(); console.error(e); process.exit(1); });
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/retention-engine.js", "js/active-drills.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_9B_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 9B E2E failed:\n{ut.stderr}")


def main():
    write_active_drills()
    patch_app_core()
    wire_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 9B COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()