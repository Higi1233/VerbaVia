#!/usr/bin/env python3
r"""
VerbaVia Batch 11A: Unified Daily Review & Practice Engine (js/daily-review.js)
- Merges Periodic Maintenance + Active Practice into a single VocabularyFast-style clear-to-zero
  cross-level (A1-C2) daily queue with 7-day forecast, +/-15% interval fuzzing, configurable daily cap,
  and Fluent (365d+) graduation.
- Stage-escalating modalities (Audio/Masked-Article -> Beginner-Trap Cloze -> Typed Recall -> 5s Reflex/Shadowing)
  with 1-click Fast Cards toggle, >8s Slow Recall auto-cap, same-session micro-recovery, and zero
  double-testing with Batch 10A Error Log Gate.
- De-clutters the Home Hub into a 2-tier layout (Primary Daily Loop + collapsible Skill Labs) and
  syncs fluent/dailyReviewStats cleanly via Supabase V4.
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
DAILY_JS = ROOT / "js" / "daily-review.js"
STATE_JS = ROOT / "js" / "state.js"
CORE_JS = ROOT / "js" / "app-core.js"
INDEX_HTML = ROOT / "index.html"
SW_JS = ROOT / "sw.js"
CACHE_TAG = "20261231b11a"


DAILY_REVIEW_CODE = r'''/* VerbaVia Batch 11A: Unified Daily Review & Practice Engine (Global A1-C2 Clear-to-Zero Queue) */
(function () {
  const VV = (window.VV = window.VV || {});
  if (VV.dailyReview && VV.dailyReview._v11a) return;

  const LADDER = [3, 7, 21, 60, 150, 365];
  const FAST_MS = 3500;
  const SLOW_MS = 8000;
  const REFLEX_MS = 5000;

  function pad2(n) { return String(n).padStart(2, '0'); }

  function localDateISO(ms) {
    const d = Number.isFinite(ms) ? new Date(ms) : new Date();
    return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
  }

  function startOfLocalDayMs(ms) {
    const d = Number.isFinite(ms) ? new Date(ms) : new Date();
    return new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
  }

  function endOfLocalDayMs(ms) {
    return startOfLocalDayMs(ms) + 86400000 - 1;
  }

  function weekdayShort(ms) {
    const names = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
    return names[new Date(ms).getDay()] || '';
  }

  function canonId(id) {
    return typeof VV.canonicalCardId === 'function' ? VV.canonicalCardId(id) : String(id || '');
  }

  function stripDiacritics(s) {
    return typeof VV.stripDiacritics === 'function'
      ? VV.stripDiacritics(s)
      : String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  }

  function normTyped(s) {
    return String(s || '')
      .trim()
      .toLowerCase()
      .replace(/[\u2019\u2018`]/g, "'")
      .replace(/[.,!?;:\u00a1\u00bf"()]/g, '')
      .replace(/\s+/g, ' ');
  }

  function fuzzDays(days, noFuzz) {
    const base = Math.max(1, Number(days) || 1);
    if (noFuzz || base <= 2) return Math.round(base);
    const factor = 0.85 + Math.random() * 0.30;
    return Math.max(1, Math.round(base * factor));
  }

  function nextLadderStep(curDays) {
    const d = Number(curDays) || 0;
    for (let i = 0; i < LADDER.length; i++) {
      if (LADDER[i] > d) return LADDER[i];
    }
    return 365;
  }

  function ensureDailyStats() {
    if (!VV.state) VV.state = {};
    if (!VV.state.dailyReviewStats || typeof VV.state.dailyReviewStats !== 'object') {
      VV.state.dailyReviewStats = { clearedTotal: 0, inboxZeroDays: 0, lastZeroDate: null };
    }
    if (!VV.state.prefs || typeof VV.state.prefs !== 'object') VV.state.prefs = {};
    if (VV.state.prefs.dailyReviewCap === undefined) VV.state.prefs.dailyReviewCap = 0;
    return VV.state.dailyReviewStats;
  }

  // Deterministic effective due timestamp for any active (non-fluent) mastered card
  function effectiveDueMs(rec, nowMs) {
    const now = Number.isFinite(nowMs) ? nowMs : Date.now();
    if (!rec || rec.status !== 'mastered' || rec.fluent) return null;
    if (rec.nextReviewAt) {
      const ts = Date.parse(rec.nextReviewAt);
      if (Number.isFinite(ts)) return ts;
    }
    // Unscheduled mastered card: due tomorrow if mastered today, due now if mastered earlier
    const lr = Date.parse(rec.lastRated || 0);
    if (Number.isFinite(lr) && lr > 0) {
      if (startOfLocalDayMs(lr) >= startOfLocalDayMs(now)) {
        return startOfLocalDayMs(now) + 86400000;
      }
      return lr + 86400000;
    }
    return now - 60000;
  }

  function interleaveEntries(sortedEntries) {
    const pool = (sortedEntries || []).slice();
    const out = [];
    let lastLevel = '';
    let lastIdx = -999;

    while (pool.length) {
      let pickIdx = 0;
      if (out.length > 0) {
        // Look ahead up to 10 high-risk items for a card from a different level or non-adjacent index
        const limit = Math.min(pool.length, 10);
        for (let i = 0; i < limit; i++) {
          const cand = pool[i];
          const diffLvl = cand.level !== lastLevel;
          const farIdx = Math.abs(cand.index - lastIdx) > 3;
          if (diffLvl || farIdx) {
            pickIdx = i;
            break;
          }
        }
      }
      const chosen = pool.splice(pickIdx, 1)[0];
      out.push(chosen);
      lastLevel = chosen.level;
      lastIdx = chosen.index;
    }
    return out;
  }

  VV.dailyReview = {
    _v11a: true,
    LADDER,
    FAST_MS,
    SLOW_MS,
    REFLEX_MS,

    mode: 'smart', // 'smart' | 'fast_cards'
    lang: 'fr',
    _opening: false,
    _active: false,
    _done: false,
    _items: [],
    _idx: 0,
    _shownAt: 0,
    _revealed: false,
    _answered: false,
    _picked: null,
    _typedVal: '',
    _typedEval: null, // { status: 'exact'|'accent_warn'|'wrong', expected }
    _lastFeedback: null,
    _reflexTimer: null,
    _reflexElapsed: 0,
    _summary: { cleared: 0, fast: 0, slow: 0, missed: 0, fluentNow: 0, xpEarned: 0 },
    _vocabDict: {},
    _masteredSet: null,
    _labsExpanded: false,

    getDailyCap() {
      ensureDailyStats();
      const cap = Number(VV.state.prefs.dailyReviewCap) || 0;
      return cap > 0 ? cap : 0;
    },

    setDailyCap(cap) {
      ensureDailyStats();
      const n = Math.max(0, Number(cap) || 0);
      VV.state.prefs.dailyReviewCap = n;
      if (typeof VV.saveState === 'function') VV.saveState();
      return n;
    },

    getDueEntries(lang, nowMs, opts) {
      const targetLang = String(lang || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
      const now = Number.isFinite(nowMs) ? nowMs : Date.now();
      const endToday = endOfLocalDayMs(now);
      const srs = (VV.state && VV.state.srs) || {};
      const due = [];

      Object.entries(srs).forEach(([rawId, rec]) => {
        if (!rec || rec.status !== 'mastered' || rec.fluent) return;
        const p = typeof VV.parseCardId === 'function' ? VV.parseCardId(rawId) : null;
        if (!p || p.lang !== targetLang) return;
        const dMs = effectiveDueMs(rec, now);
        if (dMs === null || dMs > endToday) return;

        const intervalDays = Math.max(1, Number(rec.intervalDays) || 3);
        const overdueDays = Math.max(0, (now - dMs) / 86400000);
        const lapses = Number(rec.lapses) || 0;
        const risk = (overdueDays / intervalDays) * 10 + lapses * 2.5 + (10 / intervalDays);

        due.push({
          id: p.canonical,
          lang: p.lang,
          level: p.level,
          index: p.index,
          rec,
          dueMs: dMs,
          intervalDays,
          lapses,
          risk
        });
      });

      due.sort((a, b) => b.risk - a.risk || a.dueMs - b.dueMs);
      const interleaved = interleaveEntries(due);

      const ignoreCap = Boolean(opts && opts.ignoreCap);
      const cap = ignoreCap ? 0 : this.getDailyCap();
      return cap > 0 ? interleaved.slice(0, cap) : interleaved;
    },

    getForecast(lang, nowMs) {
      const targetLang = String(lang || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
      const now = Number.isFinite(nowMs) ? nowMs : Date.now();
      const day0 = startOfLocalDayMs(now);
      const srs = (VV.state && VV.state.srs) || {};

      const counts = [0, 0, 0, 0, 0, 0, 0];
      let totalActiveMastered = 0;
      let fluentCount = 0;

      Object.entries(srs).forEach(([rawId, rec]) => {
        if (!rec || rec.status !== 'mastered') return;
        const p = typeof VV.parseCardId === 'function' ? VV.parseCardId(rawId) : null;
        if (!p || p.lang !== targetLang) return;
        if (rec.fluent) {
          fluentCount += 1;
          return;
        }
        totalActiveMastered += 1;
        const dMs = effectiveDueMs(rec, now);
        if (dMs === null) return;
        const diffDays = Math.floor((startOfLocalDayMs(dMs) - day0) / 86400000);
        if (diffDays <= 0) counts[0] += 1;
        else if (diffDays >= 1 && diffDays <= 6) counts[diffDays] += 1;
      });

      const days = counts.map((count, offset) => {
        const ms = day0 + offset * 86400000;
        return {
          offset,
          iso: localDateISO(ms),
          label: offset === 0 ? 'Today' : (offset === 1 ? 'Tmrw' : weekdayShort(ms)),
          count
        };
      });

      const cap = this.getDailyCap();
      const dueTodayRaw = counts[0];
      const dueToday = cap > 0 ? Math.min(dueTodayRaw, cap) : dueTodayRaw;

      return {
        lang: targetLang,
        dueToday,
        dueTodayRaw,
        cap,
        totalActiveMastered,
        fluentCount,
        totalMastered: totalActiveMastered + fluentCount,
        days
      };
    },

    chooseModality(entry, card, hasCloze, excludeModality) {
      if (this.mode === 'fast_cards') return 'audio_card';
      const iv = Math.max(1, Number((entry && entry.intervalDays) || (entry && entry.rec && entry.rec.intervalDays) || 3));
      let preferred = 'audio_card';
      if (iv <= 4) preferred = 'audio_card';
      else if (iv <= 16) preferred = hasCloze ? 'cloze_trap' : 'typed_recall';
      else if (iv <= 75) preferred = 'typed_recall';
      else preferred = 'reflex_check';

      if (excludeModality && preferred === excludeModality) {
        if (excludeModality === 'cloze_trap') return 'typed_recall';
        if (excludeModality === 'typed_recall') return hasCloze ? 'cloze_trap' : 'audio_card';
        return hasCloze ? 'cloze_trap' : 'typed_recall';
      }
      return preferred;
    },

    gradeTypedInput(rawInput, card) {
      const expectedWord = String((card && card.word) || '').trim();
      const art = String((card && card.article) || '').trim();
      const expectedFull = art
        ? (art === "l'" ? `l'${expectedWord}` : `${art} ${expectedWord}`)
        : expectedWord;

      const userN = normTyped(rawInput);
      if (!userN) return { status: 'wrong', expected: expectedFull };

      const targets = [normTyped(expectedFull), normTyped(expectedWord)];
      if (targets.includes(userN)) return { status: 'exact', expected: expectedFull };

      const userPlain = stripDiacritics(userN);
      if (targets.map(stripDiacritics).includes(userPlain)) {
        return { status: 'accent_warn', expected: expectedFull };
      }
      return { status: 'wrong', expected: expectedFull };
    },

    buildReviewItem(entry, card, sameLangPool, quizBank, masteredSet, vocabDict, excludeModality) {
      const lang = String((card && card.lang) || entry.lang || 'fr').toLowerCase();
      let clozeData = null;

      if (card && VV.checkpointApp && typeof VV.checkpointApp.pickBestClozeCandidate === 'function' && VV.clozeTraps) {
        const cz = VV.checkpointApp.pickBestClozeCandidate(card, quizBank || {}, masteredSet || new Set(), vocabDict || {});
        if (cz && cz.clozeSentence && cz.clozeAnswer && cz.clozeSentence !== '_______') {
          const trap = VV.clozeTraps.buildOptions(lang, card, cz.clozeAnswer, cz.forcedObjective || '', {
            masteredCards: [],
            sourceCards: sameLangPool || [],
            poolSample: sameLangPool || []
          });
          if (trap && Array.isArray(trap.options) && trap.options.length >= 2) {
            clozeData = {
              clozeSentence: cz.clozeSentence,
              answer: cz.clozeAnswer,
              options: trap.options,
              objective: trap.objective,
              objectiveLabel: trap.objectiveLabel || 'Context Cloze',
              example: cz.tx,
              exampleEn: cz.en
            };
          }
        }
      }

      const modality = this.chooseModality(entry, card, Boolean(clozeData), excludeModality);
      const maskedWord = (card && card.pos === 'noun' && card.article)
        ? `[___] ${card.word}`
        : ((card && card.word) || entry.id);

      let typedHintCloze = '';
      if (card && card.example && card.word) {
        const esc = String(card.word).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        typedHintCloze = String(card.example).replace(new RegExp(esc, 'i'), '_______');
      }

      return {
        entry,
        card: card || { id: entry.id, lang, level: entry.level, word: entry.id, pos: '', meaning: '', example: '', exampleEn: '' },
        lang,
        modality,
        maskedWord,
        cloze: clozeData,
        typedHintCloze,
        isRecoveryRetry: Boolean(excludeModality)
      };
    },

    scheduleAfterRating(cardId, rating, elapsedMs, opts) {
      const cid = canonId(cardId);
      const now = (opts && Number.isFinite(opts.nowMs)) ? opts.nowMs : Date.now();
      const noFuzz = Boolean(opts && opts.noFuzz);
      const isRecoveryRetry = Boolean(opts && opts.isRecoveryRetry);
      const elapsed = Number.isFinite(elapsedMs) ? elapsedMs : 3000;

      return (typeof VV.batchSave === 'function' ? VV.batchSave : (fn) => fn)(() => {
        if (!VV.state.srs || typeof VV.state.srs !== 'object') VV.state.srs = {};
        const rec = { ...(VV.state.srs[cid] || { status: 'mastered', goodCount: 3, reps: 4 }) };
        const prevInterval = Math.max(1, Number(rec.intervalDays) || 3);
        const prevEase = Number(rec.ease) || 2.5;
        const prevLapses = Number(rec.lapses) || 0;

        // Hesitation auto-cap: >8s correct recall caps Good/Easy down to Hard
        let effectiveRating = rating;
        let slowCapped = false;
        const isFast = elapsed <= FAST_MS;
        if ((rating === 'good' || rating === 'easy') && elapsed > SLOW_MS) {
          effectiveRating = 'hard';
          slowCapped = true;
        }

        rec.seen = (Number(rec.seen) || 0) + 1;
        rec.reps = (typeof VV.getCardReps === 'function' ? VV.getCardReps(rec) : (Number(rec.reps) || 0)) + 1;
        rec.lastRated = new Date(now).toISOString();
        rec.lastReviewedAt = rec.lastRated;
        rec.lastLatencyMs = Math.round(elapsed);

        let nextDays = prevInterval;
        let graduatedFluent = false;
        let loggedErrorGate = false;

        if (effectiveRating === 'again') {
          rec.status = 'mastered';
          rec.lapses = prevLapses + 1;
          rec.againCount = (Number(rec.againCount) || 0) + 1;
          rec.streak = 0;
          rec.ease = Math.max(1.3, +(prevEase - 0.2).toFixed(2));
          rec.intervalDays = 2;
          rec.fluent = false;
          if (rec.lapses >= 4) rec.leech = true;
          // Push regular review to +2d so tomorrow's Mandatory Day+1 Error Log Gate handles it with ZERO double-testing!
          nextDays = 2;
          rec.nextReviewAt = new Date(startOfLocalDayMs(now) + 2 * 86400000).toISOString();
          VV.state.srs[cid] = rec;

          if (!isRecoveryRetry && VV.errorLogGate && typeof VV.errorLogGate.logError === 'function') {
            VV.errorLogGate.logError(cid, 'daily_review_miss', localDateISO(now));
            loggedErrorGate = true;
          }
        } else if (effectiveRating === 'hard') {
          rec.status = 'mastered';
          rec.hardCount = (Number(rec.hardCount) || 0) + 1;
          rec.ease = Math.max(1.3, +(prevEase - 0.1).toFixed(2));
          const rawDays = Math.min(30, Math.max(2, Math.round(prevInterval * 0.7)));
          nextDays = fuzzDays(rawDays, noFuzz);
          rec.intervalDays = nextDays;
          rec.nextReviewAt = new Date(startOfLocalDayMs(now) + nextDays * 86400000).toISOString();
          VV.state.srs[cid] = rec;
        } else if (effectiveRating === 'easy') {
          rec.status = 'mastered';
          rec.streak = (Number(rec.streak) || 0) + 1;
          rec.ease = Math.min(3.0, +(prevEase + 0.15).toFixed(2));
          if (prevInterval >= 150 && prevLapses === 0 && elapsed <= 4500 && !isRecoveryRetry) {
            rec.fluent = true;
            rec.fluentAt = rec.lastRated;
            rec.intervalDays = 365;
            rec.nextReviewAt = null;
            nextDays = 365;
            graduatedFluent = true;
          } else {
            const rawDays = Math.min(365, Math.round(nextLadderStep(prevInterval) * 1.35));
            nextDays = fuzzDays(rawDays, noFuzz);
            rec.intervalDays = nextDays;
            rec.nextReviewAt = new Date(startOfLocalDayMs(now) + nextDays * 86400000).toISOString();
          }
          VV.state.srs[cid] = rec;
        } else {
          // 'good'
          rec.status = 'mastered';
          rec.streak = (Number(rec.streak) || 0) + 1;
          rec.ease = Math.min(2.8, +(prevEase + 0.03).toFixed(2));
          if (prevInterval >= 180 && prevLapses === 0 && elapsed <= 5500 && !isRecoveryRetry) {
            rec.fluent = true;
            rec.fluentAt = rec.lastRated;
            rec.intervalDays = 365;
            rec.nextReviewAt = null;
            nextDays = 365;
            graduatedFluent = true;
          } else {
            const rawDays = isRecoveryRetry ? 3 : nextLadderStep(prevInterval);
            nextDays = fuzzDays(rawDays, noFuzz);
            rec.intervalDays = nextDays;
            rec.nextReviewAt = new Date(startOfLocalDayMs(now) + nextDays * 86400000).toISOString();
          }
          VV.state.srs[cid] = rec;
        }

        // Update XP, daily review counter & stats
        const stats = ensureDailyStats();
        if (!isRecoveryRetry) {
          stats.clearedTotal = (Number(stats.clearedTotal) || 0) + 1;
          if (typeof VV.recordDailyReview === 'function') VV.recordDailyReview();
          if (VV.state) VV.state.xp = (Number(VV.state.xp) || 0) + (effectiveRating === 'again' ? 2 : 5);
        }
        if (typeof VV.saveState === 'function') VV.saveState();

        return {
          cardId: cid,
          requestedRating: rating,
          effectiveRating,
          slowCapped,
          isFast,
          nextDays,
          graduatedFluent,
          loggedErrorGate,
          rec
        };
      });
    },

    unburnCard(cardId) {
      const cid = canonId(cardId);
      const rec = VV.state && VV.state.srs && VV.state.srs[cid];
      if (!rec || !rec.fluent) return false;
      rec.fluent = false;
      rec.fluentAt = null;
      rec.intervalDays = 7;
      rec.nextReviewAt = new Date(Date.now()).toISOString();
      rec.lastRated = new Date().toISOString();
      if (typeof VV.saveState === 'function') VV.saveState();
      return true;
    },

    stopReflexTimer() {
      if (this._reflexTimer) {
        clearInterval(this._reflexTimer);
        this._reflexTimer = null;
      }
    },

    startReflexTimer() {
      this.stopReflexTimer();
      this._reflexElapsed = 0;
      const item = this._items[this._idx];
      if (!item || item.modality !== 'reflex_check' || this._revealed || this._answered) return;
      this._reflexTimer = setInterval(() => {
        this._reflexElapsed = Date.now() - this._shownAt;
        const bar = typeof document !== 'undefined' && document.getElementById('dr-reflex-bar');
        const lbl = typeof document !== 'undefined' && document.getElementById('dr-reflex-sec');
        const rem = Math.max(0, REFLEX_MS - this._reflexElapsed);
        if (bar) bar.style.width = `${Math.round((rem / REFLEX_MS) * 100)}%`;
        if (lbl) lbl.textContent = rem > 0 ? `${(rem / 1000).toFixed(1)}s` : 'Slow';
        if (rem <= 0) this.stopReflexTimer();
      }, 100);
    },

    async open(langOverride, modeOverride) {
      if (this._opening) return;
      // Enforce Mandatory Error Log Gate first if any Day+1/Day+3 retests are due
      if (VV.errorLogGate && VV.errorLogGate.getDueEntries().length > 0) {
        VV.errorLogGate.enforceGate();
        return;
      }

      this.lang = String(langOverride || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
      if (modeOverride === 'smart' || modeOverride === 'fast_cards') this.mode = modeOverride;

      if (typeof VV.openModal === 'function') VV.openModal('modal-daily-review');
      const dueEntries = this.getDueEntries(this.lang);

      if (!dueEntries.length) {
        this._active = false;
        this._done = true;
        this._items = [];
        this._summary = { cleared: 0, fast: 0, slow: 0, missed: 0, fluentNow: 0, xpEarned: 0 };
        this.render();
        return;
      }

      this._opening = true;
      const body = typeof document !== 'undefined' && document.getElementById('modal-daily-review-body');
      if (body) {
        body.innerHTML = `<div class="py-10 text-center text-xs font-mono text-amber-500">Building interleaved review queue (${dueEntries.length} cards)...</div>`;
      }

      try {
        const levelsNeeded = new Set(['A1']);
        dueEntries.forEach((e) => levelsNeeded.add(e.level));
        const lvlList = Array.from(levelsNeeded);

        const [loadedDecks, quizBank] = await Promise.all([
          Promise.all(lvlList.map((lv) => (typeof VV.loadDeck === 'function' ? VV.loadDeck(this.lang, lv).catch(() => ({ cards: [] })) : Promise.resolve({ cards: [] })))),
          (VV.checkpointApp && typeof VV.checkpointApp.loadQuizBank === 'function')
            ? VV.checkpointApp.loadQuizBank(this.lang).catch(() => ({}))
            : Promise.resolve({})
        ]);

        const byId = {};
        const pool = [];
        loadedDecks.forEach((d) => {
          (d && d.cards ? d.cards : []).forEach((c) => {
            if (!c || !c.id) return;
            byId[c.id] = c;
            pool.push(c);
          });
        });

        let masteredSet = new Set();
        let vocabDict = {};
        if (VV.checkpointApp && typeof VV.checkpointApp.buildVocabAndMastered === 'function') {
          const vm = VV.checkpointApp.buildVocabAndMastered(this.lang, pool);
          masteredSet = vm.masteredSet;
          vocabDict = vm.vocabDict;
        }
        this._masteredSet = masteredSet;
        this._vocabDict = vocabDict;
        this._poolCache = pool;
        this._quizBankCache = quizBank;

        this._items = dueEntries.map((entry) => this.buildReviewItem(entry, byId[entry.id] || null, pool, quizBank, masteredSet, vocabDict, null));
        this._idx = 0;
        this._active = true;
        this._done = false;
        this._revealed = false;
        this._answered = false;
        this._picked = null;
        this._typedVal = '';
        this._typedEval = null;
        this._lastFeedback = null;
        this._summary = { cleared: 0, fast: 0, slow: 0, missed: 0, fluentNow: 0, xpEarned: 0 };
        this._shownAt = Date.now();
      } finally {
        this._opening = false;
      }

      this.render();
      this.autoPlayAudioIfStage1();
      this.startReflexTimer();
    },

    autoPlayAudioIfStage1() {
      const item = this._items[this._idx];
      if (!item || item.modality !== 'audio_card' || this._revealed || this._answered) return;
      if (VV.tts && item.card && item.card.word && VV.state && VV.state.prefs && VV.state.prefs.listeningMode) {
        VV.tts.speak(item.card.word, item.lang);
      }
    },

    revealCard() {
      if (!this._active || this._done || this._revealed) return;
      this.stopReflexTimer();
      this._revealElapsedMs = Date.now() - this._shownAt;
      this._revealed = true;
      this.render();
    },

    requeueMicroRecovery(item) {
      if (!item || item.isRecoveryRetry) return;
      const retryItem = this.buildReviewItem(
        item.entry,
        item.card,
        this._poolCache || [],
        this._quizBankCache || {},
        this._masteredSet,
        this._vocabDict,
        item.modality
      );
      const insertAt = Math.min(this._items.length, this._idx + 4);
      this._items.splice(insertAt, 0, retryItem);
    },

    commitGrade(rating, elapsedOverride) {
      const item = this._items[this._idx];
      if (!item || this._answered) return null;
      this.stopReflexTimer();

      const elapsed = Number.isFinite(elapsedOverride)
        ? elapsedOverride
        : (Number.isFinite(this._revealElapsedMs) ? this._revealElapsedMs : (Date.now() - this._shownAt));

      const res = this.scheduleAfterRating(item.entry.id, rating, elapsed, {
        isRecoveryRetry: item.isRecoveryRetry
      });

      this._answered = true;
      this._revealed = true;
      if (!item.isRecoveryRetry) {
        this._summary.cleared += 1;
        this._summary.xpEarned += (res.effectiveRating === 'again' ? 2 : 5);
        if (res.effectiveRating === 'again') this._summary.missed += 1;
        else if (res.slowCapped) this._summary.slow += 1;
        else if (res.isFast) this._summary.fast += 1;
        if (res.graduatedFluent) this._summary.fluentNow += 1;
      }

      if (res.effectiveRating === 'again') {
        this.requeueMicroRecovery(item);
        if (VV.sfx) VV.sfx.play('wrong');
      } else {
        if (VV.sfx) VV.sfx.play(res.graduatedFluent ? 'mastered' : 'correct');
      }

      this._lastFeedback = res;
      this.render();
      return res;
    },

    submitClozeChoice(choice) {
      const item = this._items[this._idx];
      if (!item || !item.cloze || this._answered) return;
      this._picked = choice;
      const elapsed = Date.now() - this._shownAt;
      const ok = String(choice || '').trim().toLowerCase() === String(item.cloze.answer || '').trim().toLowerCase();
      const rating = ok ? (elapsed <= FAST_MS ? 'easy' : 'good') : 'again';
      this.commitGrade(rating, elapsed);
    },

    submitTypedRecall(rawText) {
      const item = this._items[this._idx];
      if (!item || this._answered) return;
      this._typedVal = String(rawText || '');
      const ev = this.gradeTypedInput(this._typedVal, item.card);
      this._typedEval = ev;
      const elapsed = Date.now() - this._shownAt;
      const rating = ev.status === 'exact'
        ? (elapsed <= 4500 ? 'easy' : 'good')
        : (ev.status === 'accent_warn' ? 'hard' : 'again');
      this.commitGrade(rating, elapsed);
    },

    nextItem() {
      this.stopReflexTimer();
      if (typeof VV.stopAllAudio === 'function') VV.stopAllAudio();
      this._idx += 1;
      this._revealed = false;
      this._answered = false;
      this._picked = null;
      this._typedVal = '';
      this._typedEval = null;
      this._lastFeedback = null;
      this._revealElapsedMs = null;

      if (this._idx >= this._items.length) {
        this._done = true;
        this._active = false;
        // Award +25 XP Inbox Zero bonus once per day when queue hits 0
        const rem = this.getForecast(this.lang).dueToday;
        const stats = ensureDailyStats();
        const today = localDateISO();
        if (rem === 0 && this._summary.cleared > 0 && stats.lastZeroDate !== today) {
          stats.inboxZeroDays = (Number(stats.inboxZeroDays) || 0) + 1;
          stats.lastZeroDate = today;
          if (VV.state) VV.state.xp = (Number(VV.state.xp) || 0) + 25;
          this._summary.xpEarned += 25;
          this._summary.hitInboxZero = true;
          if (typeof VV.saveState === 'function') VV.saveState();
          if (VV.sfx) VV.sfx.play('mastered');
        }
        this.render();
        return;
      }

      this._shownAt = Date.now();
      this.render();
      this.autoPlayAudioIfStage1();
      this.startReflexTimer();
    },

    renderForecastStripHtml(fc, compact) {
      return `
        <div class="grid grid-cols-7 gap-1 ${compact ? 'text-[10px]' : 'text-[11px]'} font-mono">
          ${fc.days.map((d) => {
            const isToday = d.offset === 0;
            const cls = isToday
              ? (d.count > 0 ? 'border-amber-500/50 bg-amber-500/15 text-amber-500 font-bold' : 'border-emerald-500/40 bg-emerald-500/10 text-emerald-500 font-bold')
              : 'border-slate-200 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-950/60 text-slate-500 dark:text-slate-400';
            return `<div class="rounded-lg border px-1 py-1.5 text-center ${cls}"><div class="text-[9px] uppercase opacity-75">${d.label}</div><div class="mt-0.5">${d.count}</div></div>`;
          }).join('')}
        </div>`;
    },

    render() {
      const body = typeof document !== 'undefined' && document.getElementById('modal-daily-review-body');
      const titleEl = typeof document !== 'undefined' && document.getElementById('modal-daily-review-title');
      const subEl = typeof document !== 'undefined' && document.getElementById('modal-daily-review-sub');
      if (!body) return;

      const meta = (VV.LANG_META && VV.LANG_META[this.lang]) || { name: this.lang.toUpperCase() };
      const fc = this.getForecast(this.lang);
      if (titleEl) titleEl.textContent = `${meta.name} Unified Daily Review & Practice`;
      if (subEl) subEl.textContent = `${fc.totalActiveMastered} active mastered · ${fc.fluentCount} Fluent (retired) · ${fc.dueToday} remaining today`;

      // DONE / INBOX ZERO SCREEN
      if (this._done || !this._items.length) {
        const s = this._summary;
        body.innerHTML = `
          <div class="space-y-4 py-2">
            <div class="text-center space-y-2 py-2">
              <div class="text-[11px] font-mono uppercase tracking-widest text-emerald-500 font-bold">${s.cleared > 0 ? 'Daily Review Session Complete' : 'All Caught Up'}</div>
              <div class="font-serif text-3xl font-bold text-emerald-500">${fc.dueToday === 0 ? 'Inbox Zero — 0 Due Today' : `${s.cleared} Cleared (${fc.dueToday} Remaining)`}</div>
              ${s.cleared > 0 ? `<p class="text-xs text-slate-500 dark:text-slate-400">+${s.xpEarned} XP${s.hitInboxZero ? ' (includes +25 XP Inbox Zero bonus!)' : ''}${s.fluentNow > 0 ? ` · ${s.fluentNow} word(s) graduated to Fluent!` : ''}</p>` : '<p class="text-xs text-slate-500 dark:text-slate-400">Master more words through Flashcards & Checkpoints to grow your compounding daily review stream.</p>'}
            </div>

            ${s.cleared > 0 ? `
              <div class="grid grid-cols-4 gap-2 text-center text-xs">
                <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">FAST</div><div class="font-bold text-emerald-500 mt-0.5">${s.fast}</div></div>
                <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">SLOW CAP</div><div class="font-bold text-amber-500 mt-0.5">${s.slow}</div></div>
                <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">MISSED</div><div class="font-bold text-rose-400 mt-0.5">${s.missed}</div></div>
                <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">FLUENT</div><div class="font-bold text-indigo-400 mt-0.5">${fc.fluentCount}</div></div>
              </div>` : ''}

            <div class="space-y-1.5">
              <div class="flex items-center justify-between text-[11px] font-mono text-slate-400">
                <span>7-DAY UPCOMING REVIEW FORECAST</span>
                <label class="flex items-center gap-1.5">Cap:
                  <select id="dr-cap-select" class="rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-1.5 py-0.5 text-[11px]">
                    <option value="0" ${fc.cap === 0 ? 'selected' : ''}>Unlimited</option>
                    <option value="50" ${fc.cap === 50 ? 'selected' : ''}>50 / day</option>
                    <option value="100" ${fc.cap === 100 ? 'selected' : ''}>100 / day</option>
                    <option value="150" ${fc.cap === 150 ? 'selected' : ''}>150 / day</option>
                  </select>
                </label>
              </div>
              ${this.renderForecastStripHtml(fc, false)}
            </div>

            <div class="flex items-center justify-center gap-2 pt-1">
              ${fc.dueToday > 0 ? '<button type="button" id="dr-btn-continue" class="px-4 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950">Review Next Wave →</button>' : ''}
              <button type="button" id="dr-btn-close-done" class="px-4 py-2 rounded-xl text-xs font-bold border border-slate-300 dark:border-slate-700 hover:border-amber-500">Done</button>
            </div>
          </div>`;

        const capSel = document.getElementById('dr-cap-select');
        if (capSel) capSel.onchange = () => { this.setDailyCap(Number(capSel.value)); this.render(); };
        const contBtn = document.getElementById('dr-btn-continue');
        if (contBtn) contBtn.onclick = () => this.open(this.lang);
        const closeDone = document.getElementById('dr-btn-close-done');
        if (closeDone) closeDone.onclick = () => {
          if (typeof VV.closeModal === 'function') VV.closeModal('modal-daily-review');
          if (VV.currentView === 'home' && typeof VV.renderHome === 'function') VV.renderHome();
        };
        return;
      }

      // ACTIVE REVIEW ITEM
      const item = this._items[this._idx];
      const card = item.card;
      const pct = Math.round(((this._idx + (this._answered ? 1 : 0)) / Math.max(1, this._items.length)) * 100);
      const cardFullWord = card.article ? (card.article === "l'" ? `l'${card.word}` : `${card.article} ${card.word}`) : card.word;

      const stageMeta = {
        audio_card: { lbl: 'Stage 1 · Audio & Gender', cls: 'bg-sky-500/15 text-sky-400 border-sky-500/40' },
        cloze_trap: { lbl: `Stage 2 · ${(item.cloze && item.cloze.objectiveLabel) || 'Context Cloze'}`, cls: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/40' },
        typed_recall: { lbl: 'Stage 3 · Active Typed Recall', cls: 'bg-indigo-500/15 text-indigo-400 border-indigo-500/40' },
        reflex_check: { lbl: 'Stage 4 · 5s Reflex Check', cls: 'bg-amber-500/15 text-amber-400 border-amber-500/40' }
      }[item.modality] || { lbl: 'Daily Review', cls: 'bg-slate-500/15 text-slate-400 border-slate-500/40' };

      const topBar = `
        <div class="space-y-2">
          <div class="flex flex-wrap items-center justify-between gap-2 text-xs">
            <div class="flex flex-wrap items-center gap-1.5 font-mono">
              <span class="px-2 py-0.5 rounded border text-[10px] font-bold ${stageMeta.cls}">${VV.escapeHtml(stageMeta.lbl)}</span>
              <span class="px-1.5 py-0.5 rounded bg-slate-200 dark:bg-slate-800 text-[10px] font-bold uppercase">${VV.escapeHtml(item.entry.level)} · ${item.entry.intervalDays}d</span>
              ${item.isRecoveryRetry ? '<span class="px-1.5 py-0.5 rounded bg-rose-500/20 text-rose-400 text-[10px] font-bold">MICRO-RECOVERY</span>' : ''}
            </div>
            <div class="flex items-center gap-2 font-mono text-[11px]">
              <button type="button" id="dr-toggle-mode" class="px-2 py-0.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 text-[10px]">${this.mode === 'smart' ? 'Mode: Smart Mix' : 'Mode: Fast Cards'}</button>
              <span class="text-slate-400"><strong class="text-amber-500">${this._idx + 1}</strong>/${this._items.length}</span>
            </div>
          </div>
          <div class="h-1.5 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
            <div class="h-full bg-gradient-to-r from-amber-500 to-emerald-500 transition-all duration-200" style="width:${pct}%"></div>
          </div>
        </div>`;

      let stageBody = '';

      if (item.modality === 'cloze_trap' && item.cloze) {
        const renderedCloze = (VV.checkpointApp && typeof VV.checkpointApp.renderClozeWithTooltips === 'function')
          ? VV.checkpointApp.renderClozeWithTooltips(
              item.cloze.clozeSentence,
              item.lang,
              this._masteredSet,
              this._vocabDict,
              item.cloze.objective === 'article_gender' ? card.word : ''
            )
          : { html: VV.escapeHtml(item.cloze.clozeSentence), tooltipCount: 0 };

        stageBody = `
          <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/75 p-4 space-y-2">
            <div class="flex items-center justify-between text-[10px] font-mono">
              <span class="uppercase text-emerald-500 font-bold">${VV.escapeHtml(item.cloze.objectiveLabel)}</span>
              ${renderedCloze.tooltipCount > 0 ? '<span class="text-amber-500/90">Hover/tap dotted words</span>' : ''}
            </div>
            <p class="font-serif text-lg sm:text-xl font-bold leading-relaxed">${renderedCloze.html}</p>
            <p class="text-xs italic text-slate-500 dark:text-slate-400">${VV.escapeHtml(item.cloze.exampleEn || '')}</p>
          </div>
          <div class="grid grid-cols-2 gap-2">
            ${item.cloze.options.map((opt, oi) => {
              let cls = 'border-slate-200 dark:border-slate-700 hover:border-amber-500';
              if (this._answered) {
                if (opt.toLowerCase() === String(item.cloze.answer).toLowerCase()) cls = 'border-emerald-500 bg-emerald-500/15 text-emerald-500 font-bold';
                else if (opt === this._picked) cls = 'border-rose-500 bg-rose-500/15 text-rose-500';
                else cls = 'opacity-45 border-slate-200 dark:border-slate-800';
              }
              return `<button type="button" data-dr-opt="${VV.escapeHtml(opt)}" ${this._answered ? 'disabled' : ''} class="p-3 rounded-xl border text-center text-sm font-semibold transition ${cls}"><span class="hidden sm:inline text-[10px] font-mono opacity-55 mr-1.5">${oi + 1}.</span>${VV.escapeHtml(opt)}</button>`;
            }).join('')}
          </div>`;
      } else if (item.modality === 'typed_recall') {
        stageBody = `
          <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/75 p-4 space-y-2">
            <div class="text-[10px] font-mono uppercase text-indigo-400 font-bold">Type the ${meta.name} ${VV.escapeHtml(card.pos || 'word')}${card.article ? ' (+ article optional)' : ''}</div>
            <p class="font-serif text-xl sm:text-2xl font-bold text-amber-500">${VV.escapeHtml(card.meaning || '')}</p>
            ${item.typedHintCloze ? `<p class="text-xs text-slate-600 dark:text-slate-300">${VV.escapeHtml(item.typedHintCloze)}</p>` : ''}
            ${card.exampleEn ? `<p class="text-xs italic text-slate-500 dark:text-slate-400">${VV.escapeHtml(card.exampleEn)}</p>` : ''}
          </div>
          ${!this._answered ? `
            <form id="dr-typed-form" class="flex gap-2">
              <input id="dr-typed-input" type="text" autocomplete="off" spellcheck="false" placeholder="Type in ${VV.escapeHtml(meta.name)}..." class="flex-1 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-3.5 py-2.5 text-sm font-semibold focus:outline-none focus:border-amber-500" />
              <button type="submit" class="px-4 py-2.5 rounded-xl text-xs font-bold bg-indigo-600 text-white hover:bg-indigo-500">Check</button>
              <button type="button" id="dr-btn-giveup" class="px-3 py-2.5 rounded-xl text-xs border border-slate-300 dark:border-slate-700 text-slate-400 hover:text-rose-400">Show</button>
            </form>` : ''}`;
      } else {
        // Stage 1 (audio_card) OR Stage 4 (reflex_check)
        const isReflex = item.modality === 'reflex_check';
        stageBody = `
          <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/75 p-5 space-y-3 text-center">
            ${isReflex && !this._revealed ? `
              <div class="space-y-1">
                <div class="flex items-center justify-between text-[10px] font-mono text-amber-500"><span>5-SECOND REFLEX WINDOW</span><span id="dr-reflex-sec">5.0s</span></div>
                <div class="h-1.5 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden"><div id="dr-reflex-bar" class="h-full bg-amber-500 transition-all duration-100" style="width:100%"></div></div>
              </div>` : ''}
            <div class="text-[10px] font-mono uppercase tracking-wider text-slate-400">${VV.escapeHtml(card.pos || 'word')}</div>
            <div class="font-serif text-2xl sm:text-3xl font-bold">${VV.escapeHtml(this._revealed ? cardFullWord : item.maskedWord)}</div>
            ${card.ipa && this._revealed ? `<div class="text-xs font-mono text-slate-400">${VV.escapeHtml(card.ipa)}</div>` : ''}
            <div class="flex items-center justify-center gap-2 pt-1">
              <button type="button" id="dr-btn-spk" class="px-3 py-1 rounded-lg text-xs border border-slate-300 dark:border-slate-700 hover:border-amber-500">Audio</button>
              <button type="button" id="dr-btn-spk-slow" class="px-2.5 py-1 rounded-lg text-xs font-mono border border-slate-300 dark:border-slate-700 hover:border-indigo-500">0.75x</button>
            </div>
            ${this._revealed ? `
              <div class="pt-3 mt-2 border-t border-slate-200 dark:border-slate-800 space-y-1.5 text-left">
                <div class="font-serif text-lg font-bold text-amber-500 text-center">${VV.escapeHtml(card.meaning || '')}</div>
                ${card.example ? `<p class="text-sm text-slate-700 dark:text-slate-200">${VV.highlightWordInExample ? VV.highlightWordInExample(card.example, card.word) : VV.escapeHtml(card.example)}</p>` : ''}
                ${card.exampleEn ? `<p class="text-xs italic text-slate-500 dark:text-slate-400">${VV.escapeHtml(card.exampleEn)}</p>` : ''}
                ${card.explanation ? `<p class="text-[11px] text-amber-500/90">${VV.escapeHtml(card.explanation)}</p>` : ''}
                ${(item.entry.rec && item.entry.rec.memo) ? `<p class="text-[11px] text-indigo-400">Note: ${VV.escapeHtml(item.entry.rec.memo)}</p>` : ''}
              </div>` : `
              <div class="pt-2">
                <button type="button" id="dr-btn-reveal" class="px-6 py-2.5 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400">Reveal Meaning (Space)</button>
              </div>`}
          </div>
          ${this._revealed && !this._answered ? `
            <div class="grid grid-cols-4 gap-2 text-xs">
              <button type="button" data-dr-grade="again" class="py-2.5 px-2 rounded-xl border border-rose-500/50 bg-rose-500/10 text-rose-400 font-bold hover:bg-rose-500/20">1. Again<div class="text-[10px] font-mono opacity-75">Day+1</div></button>
              <button type="button" data-dr-grade="hard" class="py-2.5 px-2 rounded-xl border border-amber-500/50 bg-amber-500/10 text-amber-500 font-bold hover:bg-amber-500/20">2. Hard<div class="text-[10px] font-mono opacity-75">~${Math.max(2, Math.round(item.entry.intervalDays * 0.7))}d</div></button>
              <button type="button" data-dr-grade="good" class="py-2.5 px-2 rounded-xl border border-emerald-500/50 bg-emerald-500/10 text-emerald-500 font-bold hover:bg-emerald-500/20">3. Good<div class="text-[10px] font-mono opacity-75">~${nextLadderStep(item.entry.intervalDays)}d</div></button>
              <button type="button" data-dr-grade="easy" class="py-2.5 px-2 rounded-xl border border-indigo-500/50 bg-indigo-500/10 text-indigo-400 font-bold hover:bg-indigo-500/20">4. Easy<div class="text-[10px] font-mono opacity-75">${item.entry.intervalDays >= 150 && item.entry.lapses === 0 ? 'Fluent!' : `~${Math.min(365, Math.round(nextLadderStep(item.entry.intervalDays) * 1.35))}d`}</div></button>
            </div>` : ''}`;
      }

      // FEEDBACK BANNER AFTER ANSWER/GRADE
      const fb = this._lastFeedback;
      let feedbackHtml = '';
      if (this._answered && fb) {
        const isMiss = fb.effectiveRating === 'again';
        const tone = fb.graduatedFluent
          ? 'border-indigo-500/50 bg-indigo-500/15 text-indigo-300'
          : (isMiss ? 'border-rose-500/40 bg-rose-500/10 text-rose-400' : (fb.slowCapped ? 'border-amber-500/40 bg-amber-500/10 text-amber-400' : 'border-emerald-500/40 bg-emerald-500/10 text-emerald-400'));
        const headline = fb.graduatedFluent
          ? 'Graduated to Fluent! Retired from daily reviews.'
          : (isMiss
              ? 'Missed — Micro-Recovery queued in 3 cards & Day+1 Gate scheduled for tomorrow.'
              : (fb.slowCapped
                  ? `Slow Recall (${(fb.rec.lastLatencyMs / 1000).toFixed(1)}s) — Capped at Hard · Next review in ${fb.nextDays}d.`
                  : `Cleared (${(fb.rec.lastLatencyMs / 1000).toFixed(1)}s${fb.isFast ? ' · Fast Reflex' : ''}) — Next review in ${fb.nextDays}d.`));

        feedbackHtml = `
          <div class="rounded-xl border ${tone} p-3.5 space-y-1.5 text-xs">
            <div class="font-bold">${VV.escapeHtml(headline)}</div>
            ${this._typedEval ? `<div class="text-slate-600 dark:text-slate-300">Expected: <strong class="font-serif text-sm">${VV.escapeHtml(this._typedEval.expected)}</strong>${this._typedEval.status === 'accent_warn' ? ' <span class="text-amber-500">(watch accents!)</span>' : ''}</div>` : ''}
            ${item.modality === 'cloze_trap' || item.modality === 'typed_recall' ? `
              <div class="pt-1 border-t border-slate-200/40 dark:border-slate-800 space-y-0.5 text-slate-700 dark:text-slate-200">
                <div class="font-serif text-sm font-bold">${VV.escapeHtml(cardFullWord)} <span class="font-sans text-xs font-normal text-slate-400">— ${VV.escapeHtml(card.meaning || '')}</span></div>
                ${card.example ? `<p>${VV.highlightWordInExample ? VV.highlightWordInExample(card.example, card.word) : VV.escapeHtml(card.example)}</p>` : ''}
              </div>` : ''}
          </div>
          <div class="flex items-center justify-between gap-2">
            <div class="flex items-center gap-1.5">
              ${card.example || cardFullWord ? '<button type="button" id="dr-fb-spk" class="px-3 py-1.5 rounded-xl text-xs border border-slate-300 dark:border-slate-700 hover:border-amber-500">Audio</button>' : ''}
            </div>
            <button type="button" id="dr-btn-next" class="px-5 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white hover:bg-indigo-500">${this._idx + 1 >= this._items.length ? 'Finish Session' : 'Next Card \u2192'}</button>
          </div>`;
      }

      body.innerHTML = `<div class="space-y-3.5">${topBar}${stageBody}${feedbackHtml}</div>`;

      // Bindings
      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      bind('dr-toggle-mode', () => {
        this.mode = this.mode === 'smart' ? 'fast_cards' : 'smart';
        this.open(this.lang, this.mode);
      });
      bind('dr-btn-reveal', () => this.revealCard());
      bind('dr-btn-next', () => this.nextItem());
      bind('dr-btn-giveup', () => this.submitTypedRecall(''));

      const spkText = this._revealed ? (card.example || cardFullWord) : cardFullWord;
      bind('dr-btn-spk', () => { if (VV.tts) VV.tts.speak(spkText, item.lang); });
      bind('dr-btn-spk-slow', () => { if (VV.speakSlow) VV.speakSlow(spkText, item.lang); });
      bind('dr-fb-spk', () => { if (VV.tts) VV.tts.speak(card.example || cardFullWord, item.lang); });

      document.querySelectorAll('[data-dr-opt]').forEach((b) => {
        b.onclick = () => this.submitClozeChoice(b.dataset.drOpt);
      });
      document.querySelectorAll('[data-dr-grade]').forEach((b) => {
        b.onclick = () => this.commitGrade(b.dataset.drGrade);
      });

      const form = document.getElementById('dr-typed-form');
      const inp = document.getElementById('dr-typed-input');
      if (form && inp) {
        form.onsubmit = (e) => { e.preventDefault(); this.submitTypedRecall(inp.value); };
        setTimeout(() => { try { inp.focus(); } catch (_e) {} }, 10);
      }
    }
  };

  /* -------------------------------------------------------------------------
   * 2-TIER DE-CLUTTERED HOME HUB UPGRADE (Primary Daily Loop + Skill Labs)
   * ------------------------------------------------------------------------- */
  function renderTwoTierHomeHub() {
    const homeEl = typeof document !== 'undefined' && document.getElementById('view-home');
    if (!homeEl) return;
    const oldHub = document.getElementById('vv-home-daily-hub');
    if (oldHub && oldHub.remove) oldHub.remove();

    const lang = typeof VV.getLang === 'function' ? VV.getLang() : 'fr';
    const level = typeof VV.getLevel === 'function' ? VV.getLevel(lang) : 'A1';
    const meta = (VV.LANG_META && VV.LANG_META[lang]) || { name: lang.toUpperCase() };
    const fc = VV.dailyReview.getForecast(lang);
    const gateCounts = VV.errorLogGate ? VV.errorLogGate.getCounts() : { due: 0, totalActive: 0 };
    const cpCount = typeof VV.getCheckpointCount === 'function' ? VV.getCheckpointCount(lang) : 0;
    const leechCount = VV.retention && typeof VV.retention.getLeechIds === 'function' ? VV.retention.getLeechIds(lang).length : 0;
    const confMastered = VV.unitsClinic && typeof VV.unitsClinic.getMasteredPairCount === 'function' ? VV.unitsClinic.getMasteredPairCount(lang) : 0;

    const hub = document.createElement('section');
    hub.id = 'vv-home-daily-hub';
    hub.className = 'mb-5 rounded-2xl border border-amber-500/35 bg-white dark:bg-editorial-card p-4 sm:p-5 shadow-sm space-y-3.5';

    const reviewBtnCls = fc.dueToday > 0
      ? 'bg-gradient-to-r from-amber-500 to-orange-500 text-slate-950 font-bold shadow-md hover:brightness-105'
      : 'border border-emerald-500/45 bg-emerald-500/10 text-emerald-500 font-bold hover:bg-emerald-500/20';

    hub.innerHTML = `
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div>
          <div class="text-[10px] font-mono uppercase tracking-widest text-amber-500 font-bold">${VV.escapeHtml(meta.name)} Daily Study Loop</div>
          <div class="text-xs text-slate-500 dark:text-slate-400 mt-0.5">${fc.totalActiveMastered.toLocaleString()} active mastered · ${fc.fluentCount.toLocaleString()} Fluent · Level ${VV.escapeHtml(level)}</div>
        </div>
        <div class="flex flex-wrap items-center gap-2">
          ${gateCounts.due > 0 ? `<button type="button" id="vv-btn-home-errlog" class="px-3.5 py-2 rounded-xl text-xs font-bold bg-rose-500 text-white animate-pulse">Mandatory Gate (${gateCounts.due} Due)</button>` : ''}
          <button type="button" id="vv-btn-home-daily-review" class="px-4 py-2 rounded-xl text-xs transition ${reviewBtnCls}">
            ${fc.dueToday > 0 ? `Daily Review & Practice (${fc.dueToday} Due) \u2192` : 'Daily Review: All Caught Up \u2713'}
          </button>
          <button type="button" id="vv-btn-home-learn" class="px-3.5 py-2 rounded-xl text-xs font-bold border border-indigo-500/45 bg-indigo-500/10 text-indigo-500 dark:text-indigo-300 hover:bg-indigo-500/20 transition">
            Learn ${VV.escapeHtml(level)} →
          </button>
          ${cpCount > 0 ? `<button type="button" id="vv-btn-home-cp" class="px-3.5 py-2 rounded-xl text-xs font-bold border border-emerald-500/45 bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20 transition">Checkpoint (${cpCount}/25)</button>` : ''}
        </div>
      </div>

      ${VV.dailyReview.renderForecastStripHtml(fc, true)}

      <div class="pt-1 border-t border-slate-200/70 dark:border-slate-800">
        <button type="button" id="vv-btn-toggle-labs" class="flex items-center justify-between w-full text-left text-[11px] font-mono uppercase tracking-wider text-slate-500 dark:text-slate-400 hover:text-amber-500 py-1">
          <span>Skill Labs & Clinics (Units, Readers, Drills, Speaking, Confusables, Errors)</span>
          <span>${VV.dailyReview._labsExpanded ? '\u25b2 Hide' : '\u25bc Open'}</span>
        </button>
        <div id="vv-home-labs-drawer" class="${VV.dailyReview._labsExpanded ? 'flex' : 'hidden'} flex-wrap items-center gap-2 pt-2">
          <button type="button" id="vv-btn-home-units" class="px-3 py-1.5 rounded-xl text-xs font-semibold border border-teal-500/40 bg-teal-500/10 text-teal-500 dark:text-teal-300 hover:bg-teal-500/20">Guided A1-A2 Units</button>
          <button type="button" id="vv-btn-home-drills" class="px-3 py-1.5 rounded-xl text-xs font-semibold border border-sky-500/40 bg-sky-500/10 text-sky-500 dark:text-sky-300 hover:bg-sky-500/20">Gender & Verb Drills</button>
          <button type="button" id="vv-btn-home-readers" class="px-3 py-1.5 rounded-xl text-xs font-semibold border border-emerald-500/40 bg-emerald-500/10 text-emerald-500 dark:text-emerald-300 hover:bg-emerald-500/20">Micro-Readers</button>
          <button type="button" id="vv-btn-home-exam-coach" class="px-3 py-1.5 rounded-xl text-xs font-semibold border border-amber-500/40 bg-amber-500/10 text-amber-500 dark:text-amber-300 hover:bg-amber-500/20">Speaking & Essay Lab</button>
          <button type="button" id="vv-btn-home-confusables" class="px-3 py-1.5 rounded-xl text-xs font-semibold border border-rose-500/40 bg-rose-500/10 text-rose-500 dark:text-rose-300 hover:bg-rose-500/20">Confusables (${confMastered}/8)</button>
          <button type="button" id="vv-btn-home-leech" class="px-3 py-1.5 rounded-xl text-xs font-semibold border border-purple-500/40 bg-purple-500/10 text-purple-400 hover:bg-purple-500/20">Leech Clinic (${leechCount})</button>
          ${gateCounts.due === 0 ? `<button type="button" id="vv-btn-home-errlog" class="px-3 py-1.5 rounded-xl text-xs font-semibold border border-amber-500/40 bg-amber-500/10 text-amber-500 dark:text-amber-300 hover:bg-amber-500/20">Error Log (${gateCounts.totalActive})</button>` : ''}
        </div>
      </div>`;

    if (typeof homeEl.prepend === 'function') homeEl.prepend(hub);

    const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
    bind('vv-btn-home-daily-review', () => VV.dailyReview.open(lang));
    bind('vv-btn-home-learn', () => {
      const slug = VV.router && typeof VV.router.slugFor === 'function' ? VV.router.slugFor(lang) : 'french';
      if (VV.router) VV.router.navigate(`/${slug}/${String(level).toLowerCase()}`);
      else if (VV.flashcardsApp) VV.flashcardsApp.open();
    });
    bind('vv-btn-home-cp', () => { if (VV.checkpointApp) VV.checkpointApp.start(); });
    bind('vv-btn-home-errlog', () => { if (VV.errorLogGate) VV.errorLogGate.openInspector(lang); });
    bind('vv-btn-home-units', () => { if (VV.unitsClinic) VV.unitsClinic.open('units', lang); });
    bind('vv-btn-home-drills', () => { if (VV.drillsApp) VV.drillsApp.open('blitz', lang); });
    bind('vv-btn-home-readers', () => { if (VV.readersApp) VV.readersApp.open(lang); });
    bind('vv-btn-home-exam-coach', () => { if (VV.examCoach) VV.examCoach.open('speaking', lang, level); });
    bind('vv-btn-home-confusables', () => { if (VV.unitsClinic) VV.unitsClinic.open('confusables', lang); });
    bind('vv-btn-home-leech', () => { if (VV.retention && VV.retention.leechClinic) VV.retention.leechClinic.open(lang); });
    bind('vv-btn-toggle-labs', () => {
      VV.dailyReview._labsExpanded = !VV.dailyReview._labsExpanded;
      const drawer = document.getElementById('vv-home-labs-drawer');
      if (drawer && drawer.classList) {
        drawer.classList.toggle('hidden', !VV.dailyReview._labsExpanded);
        drawer.classList.toggle('flex', VV.dailyReview._labsExpanded);
      }
      const btn = document.getElementById('vv-btn-toggle-labs');
      if (btn && btn.lastElementChild) btn.lastElementChild.textContent = VV.dailyReview._labsExpanded ? '\u25b2 Hide' : '\u25bc Open';
    });
  }

  // Upgrade VV.injectHomeBeginnerHub cleanly with the 2-tier layout
  VV.injectHomeBeginnerHub = renderTwoTierHomeHub;

  // Auto un-burn Fluent words if user re-queues them from a Micro-Reader
  if (VV.readersApp && typeof VV.readersApp.queueCardForFlashcards === 'function' && !VV.readersApp.queueCardForFlashcards._v11aWrapped) {
    const origQ = VV.readersApp.queueCardForFlashcards.bind(VV.readersApp);
    VV.readersApp.queueCardForFlashcards = function (card) {
      if (card && card.id) VV.dailyReview.unburnCard(card.id);
      return origQ(card);
    };
    VV.readersApp.queueCardForFlashcards._v11aWrapped = true;
  }

  // Extend VV.stopAllAudio() to stop the 5s reflex timer
  if (typeof VV.stopAllAudio === 'function' && !VV.stopAllAudio._v11aWrapped) {
    const origStop = VV.stopAllAudio;
    VV.stopAllAudio = function () {
      VV.dailyReview.stopReflexTimer();
      return origStop.apply(this, arguments);
    };
    VV.stopAllAudio._v11aWrapped = true;
  }

  // Keyboard shortcuts + backdrop close inside #modal-daily-review
  if (typeof document !== 'undefined' && document.addEventListener) {
    document.addEventListener('click', (e) => {
      if (e && e.target && e.target.id === 'modal-daily-review') {
        VV.dailyReview.stopReflexTimer();
        if (typeof VV.closeModal === 'function') VV.closeModal('modal-daily-review');
      }
    });
  }

  if (typeof window !== 'undefined' && window.addEventListener) {
    window.addEventListener('keydown', (e) => {
      const modal = typeof document !== 'undefined' && document.getElementById('modal-daily-review');
      const isOpen = modal && modal.classList && !modal.classList.contains('hidden');
      if (!isOpen) return;

      const dr = VV.dailyReview;
      const tag = (e.target && e.target.tagName) ? String(e.target.tagName).toUpperCase() : '';
      const isTyping = tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT';

      if (e.key === 'Escape') {
        dr.stopReflexTimer();
        if (typeof VV.closeModal === 'function') VV.closeModal('modal-daily-review');
        return;
      }
      if (!dr._active || dr._done) return;
      if (isTyping) return;

      const item = dr._items[dr._idx];
      if (!item) return;

      if (dr._answered && (e.key === 'Enter' || e.key === ' ')) {
        e.preventDefault();
        dr.nextItem();
        return;
      }

      if (item.modality === 'cloze_trap' && item.cloze && !dr._answered && ['1', '2', '3', '4'].includes(e.key)) {
        const opt = item.cloze.options[Number(e.key) - 1];
        if (opt !== undefined) {
          e.preventDefault();
          dr.submitClozeChoice(opt);
        }
        return;
      }

      if (item.modality === 'audio_card' || item.modality === 'reflex_check') {
        if (!dr._revealed && e.key === ' ') {
          e.preventDefault();
          dr.revealCard();
        } else if (dr._revealed && !dr._answered && ['1', '2', '3', '4'].includes(e.key)) {
          e.preventDefault();
          const map = { '1': 'again', '2': 'hard', '3': 'good', '4': 'easy' };
          dr.commitGrade(map[e.key]);
        }
      }
    });
  }
})();
'''


DAILY_MODAL_HTML = """  <!-- BATCH 11A: Unified Daily Review & Practice Modal -->
  <div id="modal-daily-review" role="dialog" aria-modal="true" aria-labelledby="modal-daily-review-title" class="hidden fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-3 sm:p-4">
    <div class="w-full max-w-2xl max-h-[92vh] flex flex-col rounded-2xl border border-amber-500/45 bg-white dark:bg-editorial-card shadow-2xl overflow-hidden">
      <div class="px-5 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between gap-2 shrink-0 bg-amber-500/[0.05]">
        <div class="min-w-0">
          <h2 id="modal-daily-review-title" class="font-serif text-lg font-bold truncate">Unified Daily Review & Practice</h2>
          <p id="modal-daily-review-sub" class="text-[11px] text-slate-500 dark:text-slate-400 truncate">Cross-level mastered review stream with stage-escalating practice.</p>
        </div>
        <button type="button" data-close-modal="modal-daily-review" class="px-2.5 py-1 rounded-lg text-sm text-slate-400 hover:text-amber-500 shrink-0">×</button>
      </div>
      <div id="modal-daily-review-body" class="p-4 sm:p-5 overflow-y-auto flex-1"></div>
    </div>
  </div>"""


def write_daily_review_js():
    DAILY_JS.write_text(DAILY_REVIEW_CODE.lstrip(), encoding="utf-8", newline="\n")
    print(f"[OK] Wrote js/daily-review.js ({DAILY_JS.stat().st_size / 1024:.1f} KB)")


def patch_state_js():
    st = STATE_JS.read_text(encoding="utf-8")

    # 1. Add dailyReviewCap: 0 to prefs
    old_prefs = "immersionB1Plus: true, listeningMode: false, sfxEnabled: true, batchSize: 20, speechRate: 1.0"
    new_prefs = "immersionB1Plus: true, listeningMode: false, sfxEnabled: true, batchSize: 20, speechRate: 1.0, dailyReviewCap: 0"
    if "dailyReviewCap:" not in st:
        if old_prefs not in st:
            raise RuntimeError("Could not locate prefs line in js/state.js")
        st = st.replace(old_prefs, new_prefs, 1)

    # 2. Preserve fluent & fluentAt in pickBetterCardRecord()
    old_pick_memo = "    if (!out.memo && loser.memo) out.memo = loser.memo;"
    new_pick_memo = (
        old_pick_memo
        + "\n    if (out.fluent === undefined && loser.fluent) { out.fluent = true; if (!out.fluentAt && loser.fluentAt) out.fluentAt = loser.fluentAt; }"
    )
    if "out.fluent === undefined" not in st:
        if old_pick_memo not in st:
            raise RuntimeError("Could not locate memo preservation in pickBetterCardRecord()")
        st = st.replace(old_pick_memo, new_pick_memo, 1)

    # 3. Add dailyReviewStats to createDefaultState, mergeState, isStateEmpty, progressFingerprint & mergeFullStates
    old_sh_def = "      shadowStats: { sessions: 0, highPasses: 0, byLang: { fr: 0, de: 0, es: 0 } },"
    new_sh_def = (
        old_sh_def
        + "\n      dailyReviewStats: { clearedTotal: 0, inboxZeroDays: 0, lastZeroDate: null },"
    )
    if "dailyReviewStats:" not in st:
        if old_sh_def not in st:
            raise RuntimeError("Could not locate shadowStats in createDefaultState()")
        st = st.replace(old_sh_def, new_sh_def, 1)

    old_sh_merge = "        byLang: { ...base.shadowStats.byLang, ...((saved.shadowStats && saved.shadowStats.byLang) || {}) }\n      }"
    new_sh_merge = (
        old_sh_merge
        + ",\n      dailyReviewStats: { ...base.dailyReviewStats, ...(saved.dailyReviewStats && typeof saved.dailyReviewStats === 'object' ? saved.dailyReviewStats : {}) }"
    )
    if "saved.dailyReviewStats" not in st:
        if old_sh_merge not in st:
            raise RuntimeError("Could not locate shadowStats in mergeState()")
        st = st.replace(old_sh_merge, new_sh_merge, 1)

    old_empty_end = "      || Number(st.errorLogStats && (st.errorLogStats.graduated || st.errorLogStats.day1Passed || st.errorLogStats.relapses)) > 0"
    new_empty_end = (
        old_empty_end
        + "\n      || Number(st.dailyReviewStats && st.dailyReviewStats.clearedTotal) > 0"
    )
    if "st.dailyReviewStats && st.dailyReviewStats.clearedTotal" not in st:
        if old_empty_end not in st:
            raise RuntimeError("Could not locate hasExtras end in isStateEmpty()")
        st = st.replace(old_empty_end, new_empty_end, 1)

    old_fp_srs = "normSrs[k] = [r.status, VV.getCardReps(r), r.goodCount || 0, r.recoveryLeft || 0, r.lastRated || '', r.memo || '', r.nextReviewAt || ''];"
    new_fp_srs = "normSrs[k] = [r.status, VV.getCardReps(r), r.goodCount || 0, r.recoveryLeft || 0, r.lastRated || '', r.memo || '', r.nextReviewAt || '', Boolean(r.fluent)];"
    if "Boolean(r.fluent)" not in st:
        if old_fp_srs not in st:
            raise RuntimeError("Could not locate normSrs in progressFingerprint()")
        st = st.replace(old_fp_srs, new_fp_srs, 1)

    old_fp_sh = "      shadowStats: st.shadowStats || {},"
    new_fp_sh = old_fp_sh + "\n      dailyReviewStats: st.dailyReviewStats || {},"
    if "dailyReviewStats: st.dailyReviewStats" not in st:
        if old_fp_sh not in st:
            raise RuntimeError("Could not locate shadowStats in progressFingerprint()")
        st = st.replace(old_fp_sh, new_fp_sh, 1)

    old_mfs_tail = "          es: Math.max(Number(loc.shadowStats && loc.shadowStats.byLang && loc.shadowStats.byLang.es) || 0, Number(rem.shadowStats && rem.shadowStats.byLang && rem.shadowStats.byLang.es) || 0)\n        }\n      },"
    new_mfs_tail = (
        old_mfs_tail
        + """
      dailyReviewStats: {
        clearedTotal: Math.max(Number(loc.dailyReviewStats && loc.dailyReviewStats.clearedTotal) || 0, Number(rem.dailyReviewStats && rem.dailyReviewStats.clearedTotal) || 0),
        inboxZeroDays: Math.max(Number(loc.dailyReviewStats && loc.dailyReviewStats.inboxZeroDays) || 0, Number(rem.dailyReviewStats && rem.dailyReviewStats.inboxZeroDays) || 0),
        lastZeroDate: [loc.dailyReviewStats && loc.dailyReviewStats.lastZeroDate, rem.dailyReviewStats && rem.dailyReviewStats.lastZeroDate].filter(Boolean).sort().pop() || null
      },"""
    )
    if "clearedTotal: Math.max(" not in st:
        if old_mfs_tail not in st:
            raise RuntimeError("Could not locate shadowStats tail in mergeFullStates()")
        st = st.replace(old_mfs_tail, new_mfs_tail, 1)

    STATE_JS.write_text(st, encoding="utf-8", newline="\n")
    print("[OK] Patched js/state.js (dailyReviewCap, fluent sync & dailyReviewStats)")


def patch_app_core_js():
    core = CORE_JS.read_text(encoding="utf-8")

    if "fc-btn-daily-review" not in core:
        old_hdr = "${(VV.errorLogGate && VV.errorLogGate.getCounts().totalActive > 0) ? `<button type=\"button\" id=\"fc-btn-errlog\" class=\"px-2.5 py-1.5 rounded-lg text-xs font-bold border border-amber-500/45 bg-amber-500/10 text-amber-500 hover:bg-amber-500/20 transition\">Errors (${VV.errorLogGate.getCounts().totalActive})</button>` : ''}"
        new_hdr = (
            "${(VV.dailyReview && VV.dailyReview.getForecast(VV.getLang()).dueToday > 0) ? `<button type=\"button\" id=\"fc-btn-daily-review\" class=\"px-2.5 py-1.5 rounded-lg text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400 transition\">Review (${VV.dailyReview.getForecast(VV.getLang()).dueToday})</button>` : ''}\n            "
            + old_hdr
        )
        if old_hdr not in core:
            raise RuntimeError("Could not locate fc-btn-errlog in js/app-core.js")
        core = core.replace(old_hdr, new_hdr, 1)

        old_bind = "bind('fc-btn-errlog', () => { if (VV.errorLogGate) VV.errorLogGate.openInspector(VV.getLang()); });"
        new_bind = (
            "bind('fc-btn-daily-review', () => { if (VV.dailyReview) VV.dailyReview.open(VV.getLang()); });\n      "
            + old_bind
        )
        if old_bind not in core:
            raise RuntimeError("Could not locate fc-btn-errlog binding in js/app-core.js")
        core = core.replace(old_bind, new_bind, 1)

        CORE_JS.write_text(core, encoding="utf-8", newline="\n")
        print("[OK] Patched js/app-core.js (Review (N) pill in Flashcards header)")


def wire_index_and_sw():
    html = INDEX_HTML.read_text(encoding="utf-8")

    if 'id="modal-daily-review"' not in html:
        anchor = "  <!-- BATCH 10A: Mandatory Next-Day Error Log Retention Gate Modal (UI-Locked when Due) -->"
        if anchor not in html:
            raise RuntimeError("Could not locate modal-error-gate anchor in index.html")
        html = html.replace(anchor, DAILY_MODAL_HTML + "\n\n" + anchor, 1)

    if "daily-review.js" not in html:
        tag = f'<script defer src="/js/daily-review.js?v={CACHE_TAG}"></script>'
        html, n = re.subn(
            r'(<script(?:\s+defer)?\s+src="/js/error-log-gate\.js(?:\?v=[\w.-]+)?"></script>)',
            lambda m: m.group(1) + "\n  " + tag,
            html,
            count=1,
        )
        if n != 1:
            raise RuntimeError("Could not locate /js/error-log-gate.js script tag in index.html")

    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_JS.read_text(encoding="utf-8")
    if "/js/daily-review.js" not in sw:
        sw = sw.replace(
            "'/js/error-log-gate.js",
            f"'/js/daily-review.js?v={CACHE_TAG}',\n  '/js/error-log-gate.js",
            1,
        )
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_JS.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Wired js/daily-review.js & #modal-daily-review into index.html & sw.js ({CACHE_TAG})")


E2E_11A_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 11A QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;
global.speechSynthesis = { cancel: () => {}, getVoices: () => [], addEventListener: () => {} };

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
      textContent: '', dataset: {}, style: {},
      classList: { contains: () => true, toggle: () => {}, add: () => {}, remove: () => {} },
      appendChild: () => {}, removeChild: () => {}, focus: () => {}
    };
  }
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/id-migration-v7d.js');
require('C:/VerbaVia/js/retention-engine.js');
require('C:/VerbaVia/js/data-vocab.js');
require('C:/VerbaVia/js/data-verbs.js');
require('C:/VerbaVia/js/verb-conjugator.js');
require('C:/VerbaVia/js/active-drills.js');
require('C:/VerbaVia/js/graded-readers.js');
require('C:/VerbaVia/js/exam-coach.js');
require('C:/VerbaVia/js/units-confusables.js');
require('C:/VerbaVia/js/shadowing-coach.js');
require('C:/VerbaVia/js/cloze-traps.js');
require('C:/VerbaVia/js/app-core.js');
require('C:/VerbaVia/js/error-log-gate.js');
require('C:/VerbaVia/js/daily-review.js');

const VV = global.VV;
const dr = VV.dailyReview;
VV.refreshResumeBanner = () => {};

const frA1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/a1.json', 'utf8'));
const frA2 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/a2.json', 'utf8'));
VV.loadDeck = async (_l, lv) => ({ source: 'json', level: lv, cards: lv === 'A1' ? frA1 : (lv === 'A2' ? frA2 : []) });
VV.checkpointApp.loadQuizBank = async () => ({});

const NOW = new Date(2026, 11, 31, 11, 0, 0).getTime(); // Dec 31, 2026 11:00 local
const YEST = new Date(2026, 11, 30, 11, 0, 0).toISOString();
const TMRW = new Date(2027, 0, 1, 11, 0, 0).toISOString();
const IN3D = new Date(2027, 0, 3, 11, 0, 0).toISOString();

VV.state.srs = {
  'fr-a1-0001': { status: 'mastered', reps: 4, intervalDays: 3, nextReviewAt: YEST, lapses: 0, lastRated: YEST },
  'fr-a1-0002': { status: 'mastered', reps: 5, intervalDays: 7, nextReviewAt: YEST, lapses: 0, lastRated: YEST },
  'fr-a2-0005': { status: 'mastered', reps: 6, intervalDays: 21, nextReviewAt: YEST, lapses: 1, lastRated: YEST },
  'fr-a1-0003': { status: 'mastered', reps: 9, intervalDays: 180, nextReviewAt: YEST, lapses: 0, lastRated: YEST },
  'fr-a1-0004': { status: 'mastered', reps: 8, intervalDays: 365, fluent: true, fluentAt: YEST, nextReviewAt: null, lapses: 0 },
  'fr-a1-0005': { status: 'mastered', reps: 4, intervalDays: 3, nextReviewAt: TMRW, lapses: 0, lastRated: YEST },
  'fr-a1-0006': { status: 'mastered', reps: 4, intervalDays: 7, nextReviewAt: IN3D, lapses: 0, lastRated: YEST }
};
VV.state.errorLogGate = {};

// 1. Global A1+A2 due queue & 7-day forecast exclude Fluent & future cards
const due = dr.getDueEntries('fr', NOW);
assert(due.length === 4, `Expected 4 due mastered cards (excluding fluent & future), got ${due.length}`);
const fc = dr.getForecast('fr', NOW);
assert(fc.dueToday === 4 && fc.fluentCount === 1 && fc.totalActiveMastered === 6 && fc.days[1].count === 1 && fc.days[3].count === 1,
  `Forecast mismatch: ${JSON.stringify(fc)}`);

// 2. Daily Cap respects prefs.dailyReviewCap
dr.setDailyCap(2);
assert(dr.getDueEntries('fr', NOW).length === 2, 'Daily cap of 2 was not respected');
dr.setDailyCap(0);

// 3. Stage-Escalating Retrieval picks all 4 modalities across interval ladder + Fast Cards override
assert(dr.chooseModality({ intervalDays: 3 }, frA1[0], true) === 'audio_card', 'Stage 1 should be audio_card');
assert(dr.chooseModality({ intervalDays: 7 }, frA1[1], true) === 'cloze_trap', 'Stage 2 should be cloze_trap');
assert(dr.chooseModality({ intervalDays: 21 }, frA2[4], true) === 'typed_recall', 'Stage 3 should be typed_recall');
assert(dr.chooseModality({ intervalDays: 180 }, frA1[2], true) === 'reflex_check', 'Stage 4 should be reflex_check');
dr.mode = 'fast_cards';
assert(dr.chooseModality({ intervalDays: 21 }, frA2[4], true) === 'audio_card', 'fast_cards override failed');
dr.mode = 'smart';

// 4. Typed recall grading (exact, accent_warn, wrong)
const maison = frA1.find(c => c.id === 'fr-a1-0002');
assert(dr.gradeTypedInput(maison.word, maison).status === 'exact', 'Exact typed recall failed');
assert(dr.gradeTypedInput('garé', { word: 'gare', article: 'la' }).status === 'accent_warn', 'Accent warning failed');
assert(dr.gradeTypedInput('completely wrong', maison).status === 'wrong', 'Wrong typed recall failed');

// 5. Slow Recall (>8s) caps Good at Hard; Hard does NOT double-log into mandatory errorLogGate
const slowRes = dr.scheduleAfterRating('fr-a1-0002', 'good', 9500, { nowMs: NOW, noFuzz: true });
assert(slowRes.slowCapped === true && slowRes.effectiveRating === 'hard' && slowRes.nextDays === 5, `Slow cap failed: ${JSON.stringify(slowRes)}`);
assert(!VV.state.errorLogGate['fr-a1-0002'], 'Hard/Slow rating must NOT double-trigger mandatory next-day Error Log Gate');

// 6. Miss (Again) logs Day+1 Error Log Gate AND sets nextReviewAt to +2d (zero double-testing tomorrow)
const missRes = dr.scheduleAfterRating('fr-a1-0001', 'again', 3000, { nowMs: NOW, noFuzz: true });
assert(missRes.loggedErrorGate === true && missRes.nextDays === 2, `Miss scheduling failed: ${JSON.stringify(missRes)}`);
assert(VV.state.errorLogGate['fr-a1-0001'] && VV.state.errorLogGate['fr-a1-0001'].stage === 'day1', 'Miss did not log Day+1 Error Log Gate');

// 7. Fluent graduation at interval >= 180d + fast recall + 0 lapses + Cloud Sync & Reader un-burn
const fluRes = dr.scheduleAfterRating('fr-a1-0003', 'good', 2200, { nowMs: NOW, noFuzz: true });
assert(fluRes.graduatedFluent === true && VV.state.srs['fr-a1-0003'].fluent === true, `Fluent graduation failed: ${JSON.stringify(fluRes)}`);

// Verify cloud merge detects dailyReviewStats & preserves fluent flag
const remoteBefore = JSON.parse(JSON.stringify(VV.state));
remoteBefore.srs['fr-a1-0003'].fluent = false;
remoteBefore.dailyReviewStats.clearedTotal = 0;
const merged = VV.mergeFullStates(VV.state, remoteBefore, null);
assert(merged.localHasNewerData === true && merged.merged.srs['fr-a1-0003'].fluent === true, 'Fluent flag or dailyReviewStats failed cloud sync merge');

// Un-burn via Micro-Reader re-queue
VV.readersApp.queueCardForFlashcards(frA1.find(c => c.id === 'fr-a1-0003'));
assert(VV.state.srs['fr-a1-0003'].fluent === false, 'Re-queueing from Micro-Reader did not un-burn Fluent card');

// 8. 2-Tier Home Hub renders Primary Daily Loop, 7-day forecast & collapsible Skill Labs drawer
VV.injectHomeBeginnerHub();
const hubHtml = homePrepended[homePrepended.length - 1].innerHTML;
assert(hubHtml.includes('vv-btn-home-daily-review') && hubHtml.includes('vv-btn-toggle-labs') && hubHtml.includes('vv-home-labs-drawer'),
  '2-Tier Home Hub missing primary daily review button or collapsible Skill Labs drawer');

console.log('[PASS] Batch 11A QA PASSED: Global A1-C2 queue, 7-day forecast, Daily Cap, 4-stage retrieval, >8s Slow Cap, Zero-Double-Test Gate handoff, Fluent graduation + sync + un-burn & 2-Tier Home Hub verified!');
process.exit(0);
'''


def verify_all():
    for rel in (
        "sw.js", "js/state.js", "js/app-core.js", "js/error-log-gate.js", "js/daily-review.js"
    ):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_11A_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 11A E2E failed:\n{ut.stderr}")


def main():
    write_daily_review_js()
    patch_state_js()
    patch_app_core_js()
    wire_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 11A COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()