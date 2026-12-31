/* VerbaVia - State, Exact DB Mastered Counting, Bidirectional Supabase Sync & Deferred Checkpoint */
(function (global) {
  'use strict';

  const VV = (global.VV = global.VV || {});
  VV.STORAGE_KEY = 'verbavia_v3_state';
  VV.EXAM_DRAFT_KEY = 'verbavia_v3_exam_draft';
  VV.CHECKPOINT_DRAFT_KEY = 'verbavia_v3_checkpoint_draft';
  VV.CHECKPOINT_TARGET = 25;
  VV.GOOD_TO_QUALIFY = 3;

  VV.SUPABASE_CONFIG = {
    url: 'https://juuleztmjieiypiewaat.supabase.co',
    anonKey: 'sb_publishable_lyPFseYyzIZtgRUz1LUFXw_0Gw6x_ex',
    table: 'verbavia_progress'
  };

  VV.LANG_META = {
    fr: {
      code: 'fr', name: 'French', native: 'Fran\u00e7ais', bcp47: 'fr-FR',
      levels: ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'], examSystem: 'DELF / DALF',
      finalTitle: 'Ma\u00eetre de la Langue',
      diacritics: ['\u00e9', '\u00e8', '\u00ea', '\u00eb', '\u00e0', '\u00e2', '\u00e7', '\u0153', '\u00f9', '\u00fb', '\u00ee', '\u00ef', '\u00f4']
    },
    de: {
      code: 'de', name: 'German', native: 'Deutsch', bcp47: 'de-DE',
      levels: ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'], examSystem: 'Goethe-Zertifikat',
      finalTitle: 'Meister der Sprache',
      diacritics: ['\u00e4', '\u00f6', '\u00fc', '\u00df', '\u00c4', '\u00d6', '\u00dc']
    },
    es: {
      code: 'es', name: 'Spanish', native: 'Espa\u00f1ol', bcp47: 'es-ES',
      levels: ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'], examSystem: 'DELE',
      finalTitle: 'Maestro del Idioma',
      diacritics: ['\u00e1', '\u00e9', '\u00ed', '\u00f3', '\u00fa', '\u00fc', '\u00f1', '\u00bf', '\u00a1']
    }
  };

  VV.ALL_DIACRITICS = [
    '\u00e9', '\u00e8', '\u00ea', '\u00eb', '\u00e7', '\u0153', '\u00e0', '\u00f9',
    '\u00e4', '\u00f6', '\u00fc', '\u00df', '\u00e1', '\u00ed', '\u00f3', '\u00fa',
    '\u00f1', '\u00bf', '\u00a1'
  ];

  const _listeners = {};
  VV.on = function (event, fn) {
    if (!_listeners[event]) _listeners[event] = [];
    _listeners[event].push(fn);
  };
  VV.emit = function (event, payload) {
    (_listeners[event] || []).forEach((fn) => {
      try { fn(payload); } catch (err) { console.error('[VV event]', event, err); }
    });
  };

  VV.todayISO = function () {
    const d = new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  };

  VV.formatHHMM = function (dateInput) {
    const d = dateInput ? new Date(dateInput) : new Date();
    if (Number.isNaN(d.getTime())) return '';
    return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
  };

  VV.escapeHtml = function (str) {
    const amp = String.fromCharCode(38);
    return String(str == null ? '' : str)
      .replace(/&/g, amp + 'amp;')
      .replace(/</g, amp + 'lt;')
      .replace(/>/g, amp + 'gt;')
      .replace(/"/g, amp + 'quot;')
      .replace(/'/g, amp + '#39;');
  };

  VV.stripDiacritics = function (str) {
    return String(str || '')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/\u0153/gi, 'oe')
      .replace(/\u00e6/gi, 'ae')
      .replace(/\u00df/g, 'ss');
  };

  VV.gradeTypedText = function (userInput, expected) {
    const clean = (s) => String(s || '').trim().toLowerCase().replace(/\s+/g, ' ').replace(/[\u2018\u2019]/g, "'");
    const u = clean(userInput);
    const e = clean(expected);
    if (!u || !e) return { exact: false, asciiMatch: false };
    if (u === e) return { exact: true, asciiMatch: true };
    return { exact: false, asciiMatch: VV.stripDiacritics(u) === VV.stripDiacritics(e) };
  };

  VV.isB1Plus = function (level) {
    return ['B1', 'B2', 'C1', 'C2'].includes(String(level || '').toUpperCase());
  };

  VV.genderMeta = function (gender, article) {
    const g = String(gender || '').toLowerCase();
    const art = article ? `${article} ` : '';
    if (g === 'm' || g === 'masc') return { cls: 'gender-m', tag: 'MASC', full: `${art}(m.)` };
    if (g === 'f' || g === 'fem') return { cls: 'gender-f', tag: 'FEM', full: `${art}(f.)` };
    if (g === 'n' || g === 'neut') return { cls: 'gender-n', tag: 'NEUT', full: `${art}(n.)` };
    if (g === 'pl' || g === 'plural') return { cls: 'gender-pl', tag: 'PL', full: `${art}(pl.)` };
    return { cls: 'gender-none', tag: g ? g.toUpperCase() : 'EXPR', full: article || '' };
  };

  /* Canonical Card ID Normalization & Exact DB Validation */
  const CARD_ID_RE = /^(fr|de|es)-(a1|a2|b1|b2|c1|c2)-(\d{1,5})$/i;
  const STATUS_RANK = { new: 0, recovery: 1, learning: 2, pending: 3, mastered: 4 };

  VV.canonicalCardId = function (id) {
    const m = CARD_ID_RE.exec(String(id || '').trim());
    if (!m) return String(id || '').trim();
    const num = parseInt(m[3], 10);
    if (!Number.isFinite(num) || num <= 0) return String(id || '').trim();
    return `${m[1].toLowerCase()}-${m[2].toLowerCase()}-${String(num).padStart(4, '0')}`;
  };

  VV.parseCardId = function (id) {
    const m = CARD_ID_RE.exec(String(id || '').trim());
    if (!m) return null;
    const num = parseInt(m[3], 10);
    if (!Number.isFinite(num) || num <= 0) return null;
    return {
      lang: m[1].toLowerCase(),
      level: m[2].toUpperCase(),
      index: num,
      canonical: `${m[1].toLowerCase()}-${m[2].toLowerCase()}-${String(num).padStart(4, '0')}`
    };
  };

  VV.isValidIdInManifest = function (id, manifest) {
    const parsed = VV.parseCardId(id);
    if (!parsed) return false;
    if (!manifest) return true;
    const maxCount = Number(manifest[parsed.lang] && manifest[parsed.lang][parsed.level]);
    if (!Number.isFinite(maxCount) || maxCount <= 0) return false;
    return parsed.index >= 1 && parsed.index <= maxCount;
  };

  VV.getCardReps = function (rec) {
    if (!rec || typeof rec !== 'object') return 0;
    const sumCounts = (Number(rec.goodCount) || 0) + (Number(rec.againCount) || 0) + (Number(rec.hardCount) || 0);
    const base = Math.max(Number(rec.reps) || 0, Number(rec.seen) || 0, sumCounts);
    // Checkpoint-verified mastered cards carry at least GOOD_TO_QUALIFY + 1 effective reps
    if (rec.status === 'mastered') return Math.max(base, VV.GOOD_TO_QUALIFY + 1);
    return base;
  };

  function pickBetterCardRecord(a, b) {
    if (!a) return b ? { ...b } : null;
    if (!b) return { ...a };
    const aReps = VV.getCardReps(a);
    const bReps = VV.getCardReps(b);
    const aTs = Math.max(Date.parse(a.lastRated || 0) || 0, Date.parse(a.lastReviewedAt || 0) || 0);
    const bTs = Math.max(Date.parse(b.lastRated || 0) || 0, Date.parse(b.lastReviewedAt || 0) || 0);
    const aRank = STATUS_RANK[a.status] ?? 0;
    const bRank = STATUS_RANK[b.status] ?? 0;

    let winner, loser, winReps;
    if (aReps !== bReps) {
      if (aReps > bReps) { winner = a; loser = b; winReps = aReps; }
      else { winner = b; loser = a; winReps = bReps; }
    } else if (aTs !== bTs) {
      if (aTs > bTs) { winner = a; loser = b; winReps = aReps; }
      else { winner = b; loser = a; winReps = bReps; }
    } else {
      if (aRank >= bRank) { winner = a; loser = b; winReps = aReps; }
      else { winner = b; loser = a; winReps = bReps; }
    }

    const out = { ...winner, reps: winReps };
    if (!out.memo && loser.memo) out.memo = loser.memo;
    if (out.fluent === undefined && loser.fluent) { out.fluent = true; if (!out.fluentAt && loser.fluentAt) out.fluentAt = loser.fluentAt; }
    if (out.status === 'mastered' && !out.nextReviewAt && loser.nextReviewAt) {
      out.nextReviewAt = loser.nextReviewAt;
      if (!out.intervalDays && loser.intervalDays) out.intervalDays = loser.intervalDays;
      if (!out.ease && loser.ease) out.ease = loser.ease;
    }
    if ((Number(loser.lapses) || 0) > (Number(out.lapses) || 0)) out.lapses = Number(loser.lapses);
    return out;
  }

  VV.reconcileSrsDatabase = function (manifest) {
    if (!VV.state || !VV.state.srs) return false;
    const oldSrs = VV.state.srs;
    const cleanSrs = {};
    let changed = false;

    Object.entries(oldSrs).forEach(([rawId, rec]) => {
      if (!rec || typeof rec !== 'object') { changed = true; return; }
      const parsed = VV.parseCardId(rawId);
      if (!parsed) { changed = true; return; }
      if (manifest && !VV.isValidIdInManifest(parsed.canonical, manifest)) {
        changed = true;
        return;
      }
      const key = parsed.canonical;
      if (key !== rawId) changed = true;
      const prev = cleanSrs[key];
      if (!prev) {
        cleanSrs[key] = rec;
      } else {
        changed = true;
        cleanSrs[key] = pickBetterCardRecord(prev, rec);
      }
    });

    const oldPool = Array.isArray(VV.state.checkpointPool) ? VV.state.checkpointPool : [];
    const mappedPool = oldPool.map((id) => VV.canonicalCardId(id));
    if (mappedPool.join('|') !== oldPool.join('|')) changed = true;

    if (changed) {
      VV.state.srs = cleanSrs;
      VV.state.checkpointPool = mappedPool;
    }
    return changed;
  };

  /* Web Audio SFX */
  VV.sfx = {
    ctx: null,
    getCtx() {
      const AC = global.AudioContext || global.webkitAudioContext;
      if (!AC) return null;
      if (!this.ctx) this.ctx = new AC();
      if (this.ctx.state === 'suspended') this.ctx.resume().catch(() => {});
      return this.ctx;
    },
    tone(freq, offset, dur, type, vol, endFreq) {
      const ctx = this.getCtx();
      if (!ctx) return;
      const t0 = ctx.currentTime + (offset || 0);
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = type || 'sine';
      osc.frequency.setValueAtTime(freq, t0);
      if (endFreq) osc.frequency.exponentialRampToValueAtTime(endFreq, t0 + dur);
      gain.gain.setValueAtTime(0.0001, t0);
      gain.gain.exponentialRampToValueAtTime(vol || 0.07, t0 + 0.012);
      gain.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(t0);
      osc.stop(t0 + dur + 0.02);
    },
    play(name) {
      if (VV.state && VV.state.prefs && VV.state.prefs.sfxEnabled === false) return;
      try {
        if (name === 'flip') this.tone(310, 0, 0.055, 'triangle', 0.045, 510);
        else if (name === 'click') this.tone(560, 0, 0.035, 'sine', 0.038, 640);
        else if (name === 'good') { this.tone(523.25, 0, 0.07, 'sine', 0.06); this.tone(659.25, 0.05, 0.10, 'sine', 0.065); }
        else if (name === 'queue') { this.tone(523.25, 0, 0.08, 'sine', 0.065); this.tone(659.25, 0.06, 0.08, 'sine', 0.065); this.tone(783.99, 0.12, 0.14, 'triangle', 0.07); }
        else if (name === 'hard') this.tone(392, 0, 0.085, 'triangle', 0.055, 345);
        else if (name === 'again') { this.tone(240, 0, 0.085, 'sawtooth', 0.04, 195); this.tone(185, 0.085, 0.12, 'sawtooth', 0.04, 150); }
        else if (name === 'mastered') { this.tone(523.25, 0, 0.10, 'sine', 0.07); this.tone(659.25, 0.065, 0.10, 'sine', 0.07); this.tone(783.99, 0.13, 0.13, 'sine', 0.075); this.tone(1046.5, 0.20, 0.24, 'triangle', 0.08); }
        else if (name === 'correct') { this.tone(587.33, 0, 0.07, 'sine', 0.065); this.tone(880, 0.055, 0.14, 'sine', 0.07); }
        else if (name === 'wrong') { this.tone(220, 0, 0.11, 'triangle', 0.065, 175); this.tone(175, 0.10, 0.14, 'triangle', 0.055, 145); }
        else if (name === 'fanfare') { this.tone(523.25, 0, 0.11, 'triangle', 0.075); this.tone(659.25, 0.085, 0.11, 'triangle', 0.075); this.tone(783.99, 0.17, 0.14, 'triangle', 0.08); this.tone(1046.5, 0.27, 0.34, 'sine', 0.09); }
      } catch (_err) {}
    }
  };

  /* State Persistence & Bidirectional Full-State Merge */
  function createDefaultState() {
    const today = VV.todayISO();
    return {
      lang: 'fr',
      levelByLang: { fr: 'A1', de: 'A1', es: 'A1' },
      theme: 'dark',
      prefs: {
        showIPA: true, showGender: true, maskArticles: false,
        immersionB1Plus: true, listeningMode: false, sfxEnabled: true, batchSize: 20, speechRate: 1.0, dailyReviewCap: 0
      },
      srs: {},
      checkpointCounter: 0,
      checkpointPool: [],
      errorLog: [],
      xp: 0,
      verbStats: {
        attempted: 0, correct: 0,
        byLang: { fr: { attempted: 0, correct: 0 }, de: { attempted: 0, correct: 0 }, es: { attempted: 0, correct: 0 } },
        missed: {},
        missedUpdatedAt: {}
      },
      examHistory: [],
      bestExamScores: {},
      streak: { count: 1, lastActiveDate: today, daysActive: [today] },
      dailyReviews: {},
      migrations: { v7d: true },
      errorLogGate: {},
      errorLogStats: { graduated: 0, day1Passed: 0, relapses: 0 },
      drillStats: { genderBest: { fr: 0, de: 0, es: 0 }, sniperBest: { fr: 0, de: 0, es: 0 } },
      readerQueue: [],
      readerQueueMeta: {},
      readerProgress: {},
      speakingHistory: [],
      writingHistory: [],
      confusableStats: {},
      shadowStats: { sessions: 0, highPasses: 0, byLang: { fr: 0, de: 0, es: 0 } },
      dailyReviewStats: { clearedTotal: 0, inboxZeroDays: 0, lastZeroDate: null },
      updatedAt: null
    };
  }

  function mergeState(saved) {
    const base = createDefaultState();
    if (!saved || typeof saved !== 'object') return base;
    const vs = saved.verbStats || {};
    const vbl = vs.byLang || {};
    return {
      ...base,
      ...saved,
      levelByLang: { ...base.levelByLang, ...(saved.levelByLang || {}) },
      prefs: { ...base.prefs, ...(saved.prefs || {}) },
      srs: { ...(saved.srs || {}) },
      checkpointPool: Array.isArray(saved.checkpointPool) ? saved.checkpointPool : [],
      errorLog: Array.isArray(saved.errorLog) ? saved.errorLog : [],
      xp: Number(saved.xp) || 0,
      verbStats: {
        ...base.verbStats, ...vs,
        byLang: {
          fr: { ...base.verbStats.byLang.fr, ...(vbl.fr || {}) },
          de: { ...base.verbStats.byLang.de, ...(vbl.de || {}) },
          es: { ...base.verbStats.byLang.es, ...(vbl.es || {}) }
        },
        missed: { ...(vs.missed || {}) },
        missedUpdatedAt: { ...(vs.missedUpdatedAt && typeof vs.missedUpdatedAt === 'object' ? vs.missedUpdatedAt : {}) }
      },
      examHistory: Array.isArray(saved.examHistory) ? saved.examHistory : [],
      bestExamScores: { ...(saved.bestExamScores || {}) },
      streak: { ...base.streak, ...(saved.streak || {}) },
      dailyReviews: { ...(saved.dailyReviews || {}) },
      migrations: { v7d: true, ...(saved.migrations && typeof saved.migrations === 'object' ? saved.migrations : {}) },
      errorLogGate: (saved.errorLogGate && typeof saved.errorLogGate === 'object' && !Array.isArray(saved.errorLogGate))
        ? { ...saved.errorLogGate }
        : ((saved.errorLog && typeof saved.errorLog === 'object' && !Array.isArray(saved.errorLog)) ? { ...saved.errorLog } : {}),
      errorLogStats: { ...base.errorLogStats, ...(saved.errorLogStats && typeof saved.errorLogStats === 'object' ? saved.errorLogStats : {}) },
      drillStats: {
        genderBest: { ...base.drillStats.genderBest, ...((saved.drillStats && saved.drillStats.genderBest) || {}) },
        sniperBest: { ...base.drillStats.sniperBest, ...((saved.drillStats && saved.drillStats.sniperBest) || {}) }
      },
      readerQueue: Array.isArray(saved.readerQueue) ? saved.readerQueue.slice(0, 60) : [],
      readerQueueMeta: (saved.readerQueueMeta && typeof saved.readerQueueMeta === 'object' && !Array.isArray(saved.readerQueueMeta)) ? { ...saved.readerQueueMeta } : {},
      readerProgress: (saved.readerProgress && typeof saved.readerProgress === 'object') ? { ...saved.readerProgress } : {},
      speakingHistory: Array.isArray(saved.speakingHistory) ? saved.speakingHistory.slice(0, 40) : [],
      writingHistory: Array.isArray(saved.writingHistory) ? saved.writingHistory.slice(0, 40) : [],
      confusableStats: (saved.confusableStats && typeof saved.confusableStats === 'object') ? { ...saved.confusableStats } : {},
      shadowStats: {
        ...base.shadowStats,
        ...(saved.shadowStats && typeof saved.shadowStats === 'object' ? saved.shadowStats : {}),
        byLang: { ...base.shadowStats.byLang, ...((saved.shadowStats && saved.shadowStats.byLang) || {}) }
      },
      dailyReviewStats: { ...base.dailyReviewStats, ...(saved.dailyReviewStats && typeof saved.dailyReviewStats === 'object' ? saved.dailyReviewStats : {}) }
    };
  }

  VV.isStateEmpty = function (st) {
    if (!st || typeof st !== 'object') return true;
    const hasSrs = Object.keys(st.srs || {}).length > 0;
    const hasExams = Array.isArray(st.examHistory) && st.examHistory.length > 0;
    const hasVerbs = Number(st.verbStats && st.verbStats.attempted) > 0;
    const hasReviews = Object.values(st.dailyReviews || {}).some((n) => Number(n) > 0);
    const hasErrors = (Array.isArray(st.errorLog) && st.errorLog.length > 0) || (st.errorLogGate && Object.keys(st.errorLogGate).length > 0);
    const hasExtras = Boolean(
      Object.values((st.drillStats && st.drillStats.genderBest) || {}).some((n) => Number(n) > 0)
      || Object.values((st.drillStats && st.drillStats.sniperBest) || {}).some((n) => Number(n) > 0)
      || (Array.isArray(st.readerQueue) && st.readerQueue.length > 0)
      || (st.readerProgress && Object.keys(st.readerProgress).length > 0)
      || (Array.isArray(st.speakingHistory) && st.speakingHistory.length > 0)
      || (Array.isArray(st.writingHistory) && st.writingHistory.length > 0)
      || (st.confusableStats && Object.keys(st.confusableStats).length > 0)
      || Number(st.shadowStats && st.shadowStats.sessions) > 0
      || Number(st.errorLogStats && (st.errorLogStats.graduated || st.errorLogStats.day1Passed || st.errorLogStats.relapses)) > 0
      || Number(st.dailyReviewStats && st.dailyReviewStats.clearedTotal) > 0
    );
    return !(hasSrs || hasExams || hasVerbs || hasReviews || hasErrors || hasExtras);
  };

  function calcStreakFromDays(daysActive) {
    const valid = Array.from(new Set((daysActive || []).filter((d) => /^\d{4}-\d{2}-\d{2}$/.test(String(d))))).sort();
    if (!valid.length) return { count: 1, lastActiveDate: VV.todayISO(), daysActive: [VV.todayISO()] };
    const latest = valid[valid.length - 1];
    let run = 1;
    for (let i = valid.length - 1; i > 0; i--) {
      const diff = Math.round((new Date(`${valid[i]}T00:00:00`) - new Date(`${valid[i - 1]}T00:00:00`)) / 86400000);
      if (diff === 1) run += 1;
      else break;
    }
    return { count: run, lastActiveDate: latest, daysActive: valid.slice(-90) };
  }

  function progressFingerprint(st) {
    const normSrs = {};
    Object.keys(st.srs || {}).sort().forEach((k) => {
      const r = st.srs[k];
      if (!r) return;
      normSrs[k] = [r.status, VV.getCardReps(r), r.goodCount || 0, r.recoveryLeft || 0, r.lastRated || '', r.memo || '', r.nextReviewAt || '', Boolean(r.fluent)];
    });
    const normDaily = {};
    Object.keys(st.dailyReviews || {}).sort().forEach((d) => { normDaily[d] = Number(st.dailyReviews[d]) || 0; });
    const normBest = {};
    Object.keys(st.bestExamScores || {}).sort().forEach((k) => {
      const b = st.bestExamScores[k];
      if (b) normBest[k] = [b.pct, b.passed, b.date];
    });
    const normMissed = {};
    Object.keys((st.verbStats && st.verbStats.missed) || {}).sort().forEach((k) => {
      normMissed[k] = Number(st.verbStats.missed[k]) || 0;
    });
    return JSON.stringify({
      srs: normSrs,
      errorLogGate: Object.keys(st.errorLogGate || {}).sort().map((k) => {
        const e = st.errorLogGate[k] || {};
        return [k, e.stage || '', e.dueDate || '', Number(e.failCount) || 0];
      }),
      errorLogStats: st.errorLogStats || {},
      drillStats: st.drillStats || {},
      readerQueue: (Array.isArray(st.readerQueue) ? st.readerQueue.slice().sort() : []),
      readerProgress: Object.keys(st.readerProgress || {}).sort().map((k) => [k, (st.readerProgress[k] && st.readerProgress[k].score) || 0]),
      speakingHistory: (Array.isArray(st.speakingHistory) ? st.speakingHistory.map((x) => (x && x.id) || '') : []),
      writingHistory: (Array.isArray(st.writingHistory) ? st.writingHistory.map((x) => (x && x.id) || '') : []),
      confusableStats: Object.keys(st.confusableStats || {}).sort().map((k) => [k, (st.confusableStats[k] && st.confusableStats[k].attempted) || 0, (st.confusableStats[k] && st.confusableStats[k].correct) || 0]),
      shadowStats: st.shadowStats || {},
      dailyReviewStats: st.dailyReviewStats || {},
      verbMissed: Object.keys((st.verbStats && st.verbStats.missed) || {}).sort().map((k) => [k, Number(st.verbStats.missed[k]) || 0]),
      xp: Number(st.xp) || 0,
      daily: normDaily,
      streak: st.streak && st.streak.daysActive ? st.streak.daysActive.slice().sort() : [],
      verbs: st.verbStats ? [st.verbStats.byLang, normMissed] : null,
      exams: (st.examHistory || []).length,
      best: normBest,
      errors: (st.errorLog || []).length
    });
  }

  VV.mergeFullStates = function (localRaw, remoteRaw, manifest) {
    const loc = mergeState(localRaw);
    const rem = mergeState(remoteRaw);
    const localEmpty = VV.isStateEmpty(loc);
    const remoteEmpty = VV.isStateEmpty(rem);

    // 1. Merge SRS bidirectionally (higher reps wins; newer lastRated breaks ties; preserves 3x Good / 1x Best)
    const locSrs = {};
    Object.entries(loc.srs || {}).forEach(([rawId, rec]) => {
      const p = VV.parseCardId(rawId);
      if (!p || !rec || typeof rec !== 'object') return;
      if (manifest && !VV.isValidIdInManifest(p.canonical, manifest)) return;
      locSrs[p.canonical] = pickBetterCardRecord(locSrs[p.canonical], rec);
    });
    const remSrs = {};
    Object.entries(rem.srs || {}).forEach(([rawId, rec]) => {
      const p = VV.parseCardId(rawId);
      if (!p || !rec || typeof rec !== 'object') return;
      if (manifest && !VV.isValidIdInManifest(p.canonical, manifest)) return;
      remSrs[p.canonical] = pickBetterCardRecord(remSrs[p.canonical], rec);
    });

    const mergedSrs = {};
    const allCardIds = new Set([...Object.keys(locSrs), ...Object.keys(remSrs)]);
    allCardIds.forEach((id) => {
      mergedSrs[id] = pickBetterCardRecord(locSrs[id], remSrs[id]);
    });

    // 2. Rebuild checkpointPool strictly from mergedSrs cards STILL 'pending' (zero stale checkpoint inflation)
    const pendingSeen = new Set();
    const mergedPool = [];
    const candidateOrder = []
      .concat(Array.isArray(rem.checkpointPool) ? rem.checkpointPool : [])
      .concat(Array.isArray(loc.checkpointPool) ? loc.checkpointPool : [])
      .concat(Object.keys(mergedSrs));

    candidateOrder.forEach((rawId) => {
      const id = VV.canonicalCardId(rawId);
      const rec = mergedSrs[id];
      if (rec && rec.status === 'pending' && !pendingSeen.has(id)) {
        pendingSeen.add(id);
        mergedPool.push(id);
      }
    });

    // 3. Merge Error Logs (deduplicated, newest first, capped at 200)
    const errMap = new Map();
    [].concat(rem.errorLog || [], loc.errorLog || []).forEach((item) => {
      if (!item || typeof item !== 'object') return;
      const k = item.id || `${VV.canonicalCardId(item.cardId || '')}|${item.date || item.ts || ''}|${item.type || ''}`;
      const prev = errMap.get(k);
      if (!prev || (Date.parse(item.ts || item.date || 0) || 0) >= (Date.parse(prev.ts || prev.date || 0) || 0)) {
        errMap.set(k, item);
      }
    });
    const mergedErrorLog = Array.from(errMap.values())
      .sort((a, b) => (Date.parse(b.ts || b.date || 0) || 0) - (Date.parse(a.ts || a.date || 0) || 0))
      .slice(0, 200);

    // 4. Merge Per-Language Verb Stats & Missed Map
    const mergedByLang = {};
    let totVerbAtt = 0;
    let totVerbCor = 0;
    ['fr', 'de', 'es'].forEach((l) => {
      const la = Number(loc.verbStats.byLang[l] && loc.verbStats.byLang[l].attempted) || 0;
      const ra = Number(rem.verbStats.byLang[l] && rem.verbStats.byLang[l].attempted) || 0;
      const lc = Number(loc.verbStats.byLang[l] && loc.verbStats.byLang[l].correct) || 0;
      const rc = Number(rem.verbStats.byLang[l] && rem.verbStats.byLang[l].correct) || 0;
      const att = Math.max(la, ra);
      const cor = Math.min(att, Math.max(lc, rc));
      mergedByLang[l] = { attempted: att, correct: cor };
      totVerbAtt += att;
      totVerbCor += cor;
    });
    const mergedMissed = {};
    const mergedMissedTs = {};
    const lMissedMap = (loc.verbStats && loc.verbStats.missed) || {};
    const rMissedMap = (rem.verbStats && rem.verbStats.missed) || {};
    const lMissedTsMap = (loc.verbStats && loc.verbStats.missedUpdatedAt) || {};
    const rMissedTsMap = (rem.verbStats && rem.verbStats.missedUpdatedAt) || {};
    const allMissedKeys = new Set([
      ...Object.keys(lMissedMap),
      ...Object.keys(rMissedMap),
      ...Object.keys(lMissedTsMap),
      ...Object.keys(rMissedTsMap)
    ]);
    allMissedKeys.forEach((k) => {
      const lHasTs = Boolean(lMissedTsMap[k]);
      const rHasTs = Boolean(rMissedTsMap[k]);
      const lTs = Date.parse(lMissedTsMap[k] || 0) || 0;
      const rTs = Date.parse(rMissedTsMap[k] || 0) || 0;
      const lVal = Number(lMissedMap[k]) || 0;
      const rVal = Number(rMissedMap[k]) || 0;
      let val;
      if (lHasTs || rHasTs) {
        if (lTs > rTs) { val = lVal; mergedMissedTs[k] = lMissedTsMap[k]; }
        else if (rTs > lTs) { val = rVal; mergedMissedTs[k] = rMissedTsMap[k]; }
        else { val = Math.min(lVal, rVal); mergedMissedTs[k] = lMissedTsMap[k] || rMissedTsMap[k]; }
      } else {
        val = Math.max(lVal, rVal);
      }
      if (val > 0) mergedMissed[k] = val;
    });

    // 5. Merge Exam History & Best Exam Scores
    const examMap = new Map();
    [].concat(loc.examHistory || [], rem.examHistory || []).forEach((e) => {
      if (!e || !e.examId) return;
      const k = `${e.examId}|${e.date || ''}|${e.totalScore}|${e.listeningPct}|${e.readingPct}|${e.writingPct}`;
      if (!examMap.has(k)) examMap.set(k, e);
    });
    const mergedExamHistory = Array.from(examMap.values())
      .sort((a, b) => String(b.date || '').localeCompare(String(a.date || '')))
      .slice(0, 60);

    const mergedBest = {};
    const allBestIds = new Set([
      ...Object.keys(loc.bestExamScores || {}),
      ...Object.keys(rem.bestExamScores || {})
    ]);
    allBestIds.forEach((eid) => {
      const lb = loc.bestExamScores[eid];
      const rb = rem.bestExamScores[eid];
      if (!lb) mergedBest[eid] = rb;
      else if (!rb) mergedBest[eid] = lb;
      else if (lb.passed && !rb.passed) mergedBest[eid] = lb;
      else if (rb.passed && !lb.passed) mergedBest[eid] = rb;
      else mergedBest[eid] = (Number(lb.pct) || 0) >= (Number(rb.pct) || 0) ? lb : rb;
    });

    // 6. Merge Daily Reviews, Streak & XP
    const mergedDaily = {};
    const allDates = new Set([
      ...Object.keys(loc.dailyReviews || {}),
      ...Object.keys(rem.dailyReviews || {})
    ]);
    allDates.forEach((d) => {
      mergedDaily[d] = Math.max(Number(loc.dailyReviews[d]) || 0, Number(rem.dailyReviews[d]) || 0);
    });

    const activeDaysUnion = []
      .concat(!localEmpty && loc.streak && loc.streak.daysActive ? loc.streak.daysActive : [])
      .concat(!remoteEmpty && rem.streak && rem.streak.daysActive ? rem.streak.daysActive : [])
      .concat(Object.keys(mergedDaily).filter((d) => mergedDaily[d] > 0));
    const computedStreak = calcStreakFromDays(activeDaysUnion);
    const maxStreakCount = Math.max(
      computedStreak.count,
      computedStreak.lastActiveDate === (loc.streak && loc.streak.lastActiveDate) ? (Number(loc.streak.count) || 1) : 1,
      computedStreak.lastActiveDate === (rem.streak && rem.streak.lastActiveDate) ? (Number(rem.streak.count) || 1) : 1
    );
    const mergedStreak = {
      count: maxStreakCount,
      lastActiveDate: computedStreak.lastActiveDate,
      daysActive: computedStreak.daysActive
    };

    const mergedXp = Math.max(Number(loc.xp) || 0, Number(rem.xp) || 0);

    // 6b. Merge readerQueue with add/remove tombstones (pruned after 45d)
    const mergedReaderQueueMeta = {};
    const lRqMeta = (loc.readerQueueMeta && typeof loc.readerQueueMeta === 'object') ? loc.readerQueueMeta : {};
    const rRqMeta = (rem.readerQueueMeta && typeof rem.readerQueueMeta === 'object') ? rem.readerQueueMeta : {};
    const rqCutoff = Date.now() - 45 * 86400000;
    new Set([...Object.keys(lRqMeta), ...Object.keys(rRqMeta)]).forEach((id) => {
      const le = lRqMeta[id], re = rRqMeta[id];
      const lTs = Date.parse((le && le.ts) || 0) || 0;
      const rTs = Date.parse((re && re.ts) || 0) || 0;
      const pick = lTs >= rTs ? le : re;
      if (!pick) return;
      if (pick.action === 'remove' && Math.max(lTs, rTs) < rqCutoff) return;
      mergedReaderQueueMeta[id] = pick;
    });
    const mergedReaderQueue = Array.from(new Set([].concat(loc.readerQueue || [], rem.readerQueue || [])))
      .filter((id) => {
        const m = mergedReaderQueueMeta[id];
        return !(m && m.action === 'remove');
      })
      .slice(0, 60);

    // Preserve local device view/prefs unless local is completely fresh and remote has data
    const useRemoteUi = localEmpty && !remoteEmpty;
    const merged = {
      ...loc,
      lang: useRemoteUi ? rem.lang : loc.lang,
      levelByLang: useRemoteUi ? { ...rem.levelByLang } : { ...rem.levelByLang, ...loc.levelByLang },
      theme: useRemoteUi ? rem.theme : loc.theme,
      prefs: useRemoteUi ? { ...loc.prefs, ...rem.prefs } : { ...rem.prefs, ...loc.prefs },
      srs: mergedSrs,
      checkpointPool: mergedPool,
      checkpointCounter: mergedPool.length,
      errorLog: mergedErrorLog,
      xp: mergedXp,
      verbStats: {
        attempted: totVerbAtt,
        correct: totVerbCor,
        byLang: mergedByLang,
        missed: mergedMissed,
        missedUpdatedAt: mergedMissedTs
      },
      examHistory: mergedExamHistory,
      bestExamScores: mergedBest,
      streak: mergedStreak,
      dailyReviews: mergedDaily,
      migrations: { ...(rem.migrations || {}), ...(loc.migrations || {}), v7d: true },
      errorLogGate: (() => {
        const out = {};
        const lGate = (loc.errorLogGate && typeof loc.errorLogGate === 'object') ? loc.errorLogGate : {};
        const rGate = (rem.errorLogGate && typeof rem.errorLogGate === 'object') ? rem.errorLogGate : {};
        const keys = new Set([...Object.keys(lGate), ...Object.keys(rGate)]);
        const entryTs = (e) => Math.max(
          Date.parse((e && e.lastTestedAt) || 0) || 0,
          Date.parse((e && e.graduatedAt) || 0) || 0,
          Date.parse((e && e.loggedAt) || 0) || 0
        );
        keys.forEach((rawId) => {
          const id = VV.canonicalCardId(rawId);
          const le = lGate[rawId] || lGate[id];
          const re = rGate[rawId] || rGate[id];
          if (!le) { out[id] = { ...re, id }; return; }
          if (!re) { out[id] = { ...le, id }; return; }
          const pick = entryTs(le) >= entryTs(re) ? le : re;
          const chosen = {
            ...pick,
            id,
            failCount: Math.max(Number(le.failCount) || 0, Number(re.failCount) || 0)
          };
          out[id] = chosen;
        });
        const pruneCutoff = Date.now() - 60 * 86400000;
        Object.keys(out).forEach((k) => {
          const e = out[k];
          if (e && e.stage === 'graduated') {
            const gTs = entryTs(e);
            if (gTs > 0 && gTs < pruneCutoff) delete out[k];
          }
        });
        return out;
      })(),
      errorLogStats: {
        graduated: Math.max(Number(loc.errorLogStats && loc.errorLogStats.graduated) || 0, Number(rem.errorLogStats && rem.errorLogStats.graduated) || 0),
        day1Passed: Math.max(Number(loc.errorLogStats && loc.errorLogStats.day1Passed) || 0, Number(rem.errorLogStats && rem.errorLogStats.day1Passed) || 0),
        relapses: Math.max(Number(loc.errorLogStats && loc.errorLogStats.relapses) || 0, Number(rem.errorLogStats && rem.errorLogStats.relapses) || 0)
      },
      drillStats: {
        genderBest: {
          fr: Math.max(Number(loc.drillStats && loc.drillStats.genderBest && loc.drillStats.genderBest.fr) || 0, Number(rem.drillStats && rem.drillStats.genderBest && rem.drillStats.genderBest.fr) || 0),
          de: Math.max(Number(loc.drillStats && loc.drillStats.genderBest && loc.drillStats.genderBest.de) || 0, Number(rem.drillStats && rem.drillStats.genderBest && rem.drillStats.genderBest.de) || 0),
          es: Math.max(Number(loc.drillStats && loc.drillStats.genderBest && loc.drillStats.genderBest.es) || 0, Number(rem.drillStats && rem.drillStats.genderBest && rem.drillStats.genderBest.es) || 0)
        },
        sniperBest: {
          fr: Math.max(Number(loc.drillStats && loc.drillStats.sniperBest && loc.drillStats.sniperBest.fr) || 0, Number(rem.drillStats && rem.drillStats.sniperBest && rem.drillStats.sniperBest.fr) || 0),
          de: Math.max(Number(loc.drillStats && loc.drillStats.sniperBest && loc.drillStats.sniperBest.de) || 0, Number(rem.drillStats && rem.drillStats.sniperBest && rem.drillStats.sniperBest.de) || 0),
          es: Math.max(Number(loc.drillStats && loc.drillStats.sniperBest && loc.drillStats.sniperBest.es) || 0, Number(rem.drillStats && rem.drillStats.sniperBest && rem.drillStats.sniperBest.es) || 0)
        }
      },
      readerQueueMeta: mergedReaderQueueMeta,
      readerQueue: mergedReaderQueue,
      readerProgress: { ...(rem.readerProgress || {}), ...(loc.readerProgress || {}) },
      speakingHistory: (() => {
        const m = new Map();
        [].concat(loc.speakingHistory || [], rem.speakingHistory || []).forEach((x) => { if (x && x.id && !m.has(x.id)) m.set(x.id, x); });
        return Array.from(m.values()).sort((a, b) => String(b.date || '').localeCompare(String(a.date || ''))).slice(0, 40);
      })(),
      writingHistory: (() => {
        const m = new Map();
        [].concat(loc.writingHistory || [], rem.writingHistory || []).forEach((x) => { if (x && x.id && !m.has(x.id)) m.set(x.id, x); });
        return Array.from(m.values()).sort((a, b) => String(b.date || '').localeCompare(String(a.date || ''))).slice(0, 40);
      })(),
      confusableStats: (() => {
        const out = {};
        const ls = loc.confusableStats || {}, rs = rem.confusableStats || {};
        new Set([...Object.keys(ls), ...Object.keys(rs)]).forEach((k) => {
          const la = Number(ls[k] && ls[k].attempted) || 0, ra = Number(rs[k] && rs[k].attempted) || 0;
          const lc = Number(ls[k] && ls[k].correct) || 0, rc = Number(rs[k] && rs[k].correct) || 0;
          const att = Math.max(la, ra);
          out[k] = { attempted: att, correct: Math.min(att, Math.max(lc, rc)) };
        });
        return out;
      })(),
      shadowStats: {
        sessions: Math.max(Number(loc.shadowStats && loc.shadowStats.sessions) || 0, Number(rem.shadowStats && rem.shadowStats.sessions) || 0),
        highPasses: Math.max(Number(loc.shadowStats && loc.shadowStats.highPasses) || 0, Number(rem.shadowStats && rem.shadowStats.highPasses) || 0),
        byLang: {
          fr: Math.max(Number(loc.shadowStats && loc.shadowStats.byLang && loc.shadowStats.byLang.fr) || 0, Number(rem.shadowStats && rem.shadowStats.byLang && rem.shadowStats.byLang.fr) || 0),
          de: Math.max(Number(loc.shadowStats && loc.shadowStats.byLang && loc.shadowStats.byLang.de) || 0, Number(rem.shadowStats && rem.shadowStats.byLang && rem.shadowStats.byLang.de) || 0),
          es: Math.max(Number(loc.shadowStats && loc.shadowStats.byLang && loc.shadowStats.byLang.es) || 0, Number(rem.shadowStats && rem.shadowStats.byLang && rem.shadowStats.byLang.es) || 0)
        }
      },
      dailyReviewStats: {
        clearedTotal: Math.max(Number(loc.dailyReviewStats && loc.dailyReviewStats.clearedTotal) || 0, Number(rem.dailyReviewStats && rem.dailyReviewStats.clearedTotal) || 0),
        inboxZeroDays: Math.max(Number(loc.dailyReviewStats && loc.dailyReviewStats.inboxZeroDays) || 0, Number(rem.dailyReviewStats && rem.dailyReviewStats.inboxZeroDays) || 0),
        lastZeroDate: [loc.dailyReviewStats && loc.dailyReviewStats.lastZeroDate, rem.dailyReviewStats && rem.dailyReviewStats.lastZeroDate].filter(Boolean).sort().pop() || null
      },
      updatedAt: new Date().toISOString()
    };

    const remoteNormalized = { ...rem, srs: remSrs };
    const localHasNewerData = localEmpty
      ? false
      : (remoteEmpty ? !VV.isStateEmpty(merged) : (progressFingerprint(merged) !== progressFingerprint(remoteNormalized)));
    const localChanged = progressFingerprint(merged) !== progressFingerprint({ ...loc, srs: locSrs });

    return { merged, localHasNewerData, localChanged };
  };

  function syncCheckpointPoolInvariant() {
    const seen = new Set();
    const clean = [];
    (VV.state.checkpointPool || []).forEach((rawId) => {
      const id = VV.canonicalCardId(rawId);
      const rec = VV.state.srs[id];
      if (rec && rec.status === 'pending' && !seen.has(id)) {
        seen.add(id);
        clean.push(id);
      }
    });
    Object.entries(VV.state.srs || {}).forEach(([id, rec]) => {
      if (rec && rec.status === 'pending' && !seen.has(id)) {
        seen.add(id);
        clean.push(id);
      }
    });
    VV.state.checkpointPool = clean;
    VV.state.checkpointCounter = clean.length;
  }

  VV.loadState = function () {
    try {
      const raw = localStorage.getItem(VV.STORAGE_KEY);
      VV.state = raw ? mergeState(JSON.parse(raw)) : createDefaultState();
    } catch (_err) {
      VV.state = createDefaultState();
    }
    VV.reconcileSrsDatabase(VV.ManifestCache);
    syncCheckpointPoolInvariant();
    VV.touchStreak(false);
    return VV.state;
  };

  let _cloudTimer = null;
  VV.saveState = function (skipCloud) {
    if (!VV.state) return;
    syncCheckpointPoolInvariant();
    if (!VV.isStateEmpty(VV.state)) {
      VV.state.updatedAt = new Date().toISOString();
    }
    try { localStorage.setItem(VV.STORAGE_KEY, JSON.stringify(VV.state)); } catch (_err) {}
    VV.updateHeaderBadges();
    VV.emit('stateChange', VV.state);
    if (!skipCloud && VV.sync && VV.sync.canAutoPush()) {
      clearTimeout(_cloudTimer);
      _cloudTimer = setTimeout(() => {
        VV.sync.pushToCloud({ silent: true, reason: 'auto' });
      }, 2200);
    }
  };

  VV.touchStreak = function (shouldSave = true) {
    const today = VV.todayISO();
    const st = VV.state.streak;
    if (!Array.isArray(st.daysActive)) st.daysActive = [];
    if (st.lastActiveDate !== today) {
      const diff = Math.round((new Date(`${today}T00:00:00`) - new Date(`${st.lastActiveDate}T00:00:00`)) / 86400000);
      if (diff === 1) st.count = (st.count || 0) + 1;
      else if (diff > 1 || Number.isNaN(diff)) st.count = 1;
      st.lastActiveDate = today;
    }
    if (!st.daysActive.includes(today)) {
      st.daysActive.push(today);
      if (st.daysActive.length > 90) st.daysActive = st.daysActive.slice(-90);
    }
    if (shouldSave) VV.saveState();
  };

  VV.getLang = function () { return VV.LANG_META[VV.state && VV.state.lang] ? VV.state.lang : 'fr'; };
  VV.getLevel = function (lang) {
    const l = lang || VV.getLang();
    const levels = VV.LANG_META[l].levels;
    const cur = VV.state.levelByLang[l];
    return levels.includes(cur) ? cur : levels[0];
  };
  VV.setLang = function (lang) { if (!VV.LANG_META[lang]) return; VV.state.lang = lang; VV.saveState(true); VV.emit('langChange', lang); };
  VV.setLevel = function (level, lang) {
    const l = lang || VV.getLang();
    if (!VV.LANG_META[l].levels.includes(level)) return;
    VV.state.levelByLang[l] = level;
    VV.saveState(true);
    VV.emit('levelChange', { lang: l, level });
  };

  /* Deferred-Mastery SRS Engine (3x Good / 1x Best -> Pending -> 25-Card Checkpoint -> Mastered) */
  VV.getCardRecord = function (cardId) {
    const id = VV.canonicalCardId(cardId);
    if (VV.state.srs[id]) return VV.state.srs[id];
    return {
      status: 'new', goodCount: 0, againCount: 0, hardCount: 0,
      recoveryLeft: 0, streak: 0, seen: 0, reps: 0, lastRated: null
    };
  };

  VV.rateCard = function (rawCardId, rating) {
    const cardId = VV.canonicalCardId(rawCardId);
    if (!cardId || !['again', 'hard', 'good', 'best'].includes(rating)) return null;
    const rec = { ...VV.getCardRecord(cardId) };
    const prevStatus = rec.status;
    const prevReps = VV.getCardReps(rec);
    let newlyQueuedForCheckpoint = false;

    rec.seen = (rec.seen || 0) + 1;
    rec.reps = prevReps + 1;
    rec.lastRated = new Date().toISOString();

    if (rating === 'again') {
      rec.againCount += 1;
      rec.streak = 0;
      rec.goodCount = 0;
      rec.status = 'recovery';
      rec.recoveryLeft = 2;
      VV.state.checkpointPool = (VV.state.checkpointPool || []).filter((id) => id !== cardId);
    } else if (rating === 'hard') {
      rec.hardCount += 1;
      rec.streak = 0;
      if (prevStatus === 'new') {
        rec.status = 'learning';
      } else if (prevStatus === 'pending' || prevStatus === 'mastered') {
        rec.status = 'learning';
        rec.goodCount = VV.GOOD_TO_QUALIFY - 1;
        VV.state.checkpointPool = (VV.state.checkpointPool || []).filter((id) => id !== cardId);
      }
    } else if (rating === 'good') {
      rec.streak += 1;
      if (prevStatus === 'mastered' || prevStatus === 'pending') {
        // Already mastered or already queued: never re-count
      } else if (prevStatus === 'recovery') {
        rec.recoveryLeft = Math.max(0, (rec.recoveryLeft || 1) - 1);
        if (rec.recoveryLeft === 0) {
          rec.status = 'learning';
          rec.goodCount = 1;
        }
      } else {
        rec.goodCount = (rec.goodCount || 0) + 1;
        if (rec.goodCount >= VV.GOOD_TO_QUALIFY) {
          rec.status = 'pending';
          newlyQueuedForCheckpoint = true;
        } else {
          rec.status = 'learning';
        }
      }
    } else if (rating === 'best') {
      rec.streak += 1;
      if (prevStatus === 'mastered' || prevStatus === 'pending') {
        // Already mastered or already queued: never double-count
      } else {
        rec.status = 'pending';
        rec.goodCount = Math.max(VV.GOOD_TO_QUALIFY, rec.goodCount || 0);
        rec.recoveryLeft = 0;
        newlyQueuedForCheckpoint = true;
      }
    }

    VV.state.srs[cardId] = rec;
    if (newlyQueuedForCheckpoint && !VV.state.checkpointPool.includes(cardId)) {
      VV.state.checkpointPool.push(cardId);
    }

    const today = VV.todayISO();
    VV.state.dailyReviews[today] = (VV.state.dailyReviews[today] || 0) + 1;
    VV.state.xp = (Number(VV.state.xp) || 0) + (rating === 'best' ? 10 : rating === 'good' ? 6 : 2);
    VV.touchStreak(false);
    VV.saveState();

    if (VV.sfx) {
      if (newlyQueuedForCheckpoint) VV.sfx.play('queue');
      else if (rating === 'good') VV.sfx.play('good');
      else if (rating === 'hard') VV.sfx.play('hard');
      else if (rating === 'again') VV.sfx.play('again');
      else if (rating === 'best') VV.sfx.play('click');
    }

    const cardLang = (VV.parseCardId(cardId) || {}).lang || VV.getLang();
    const cpCount = VV.getCheckpointCount(cardLang);
    return {
      cardId,
      record: rec,
      newlyQueuedForCheckpoint,
      checkpointCount: cpCount,
      checkpointDue: cpCount >= VV.CHECKPOINT_TARGET
    };
  };

  VV.finalizeCheckpoint = function (passedIds, missedIds) {
    const now = new Date().toISOString();
    const tested = new Set();

    (passedIds || []).forEach((rawId) => {
      const id = VV.canonicalCardId(rawId);
      tested.add(id);
      const rec = { ...VV.getCardRecord(id) };
      rec.status = 'mastered';
      rec.goodCount = Math.max(VV.GOOD_TO_QUALIFY, rec.goodCount || 0);
      rec.recoveryLeft = 0;
      rec.seen = (rec.seen || 0) + 1;
      rec.reps = Math.max(VV.getCardReps(rec), VV.GOOD_TO_QUALIFY) + 1;
      rec.lastRated = now;
      VV.state.srs[id] = rec;
    });

    (missedIds || []).forEach((rawId) => {
      const id = VV.canonicalCardId(rawId);
      tested.add(id);
      const rec = { ...VV.getCardRecord(id) };
      rec.status = 'recovery';
      rec.recoveryLeft = 2;
      rec.goodCount = 0;
      rec.streak = 0;
      rec.againCount = (rec.againCount || 0) + 1;
      rec.seen = (rec.seen || 0) + 1;
      rec.reps = VV.getCardReps(rec) + 1;
      rec.lastRated = now;
      VV.state.srs[id] = rec;
    });

    VV.state.xp = (Number(VV.state.xp) || 0) + ((passedIds || []).length * 15);
    VV.state.checkpointPool = (VV.state.checkpointPool || []).filter((id) => !tested.has(VV.canonicalCardId(id)));
    VV.clearCheckpointDraft();
    VV.saveState();
  };

  VV.resetCardMastery = function (rawCardId) {
    const id = VV.canonicalCardId(rawCardId);
    if (!id) return;
    delete VV.state.srs[id];
    VV.state.checkpointPool = (VV.state.checkpointPool || []).filter((x) => VV.canonicalCardId(x) !== id);
    VV.saveState();
  };

  VV.recordVerbAttempt = function (lang, verbKey, isCorrect) {
    const vs = VV.state.verbStats;
    vs.attempted += 1;
    if (isCorrect) vs.correct += 1;
    if (vs.byLang[lang]) { vs.byLang[lang].attempted += 1; if (isCorrect) vs.byLang[lang].correct += 1; }
    if (!isCorrect && verbKey) vs.missed[verbKey] = (vs.missed[verbKey] || 0) + 1;
    const today = VV.todayISO();
    VV.state.dailyReviews[today] = (VV.state.dailyReviews[today] || 0) + 1;
    VV.state.xp = (Number(VV.state.xp) || 0) + (isCorrect ? 8 : 2);
    VV.touchStreak(false);
    VV.saveState();
  };

  VV.recordExamResult = function (result) {
    if (!result || !result.examId) return;
    VV.state.examHistory.unshift(result);
    if (VV.state.examHistory.length > 60) VV.state.examHistory = VV.state.examHistory.slice(0, 60);
    const prev = VV.state.bestExamScores[result.examId];
    if (!prev || result.pct > prev.pct || (result.passed && !prev.passed)) {
      VV.state.bestExamScores[result.examId] = {
        examId: result.examId, examCode: result.examCode, lang: result.lang, level: result.level,
        totalScore: result.totalScore, maxScore: result.maxScore, pct: result.pct, passed: result.passed,
        listeningPct: result.listeningPct, readingPct: result.readingPct, writingPct: result.writingPct, date: result.date
      };
    }
    VV.state.xp = (Number(VV.state.xp) || 0) + (result.passed ? 100 : 35);
    VV.clearExamDraft();
    VV.touchStreak(false);
    VV.saveState();
  };

  /* Deck Cache, Manifest & Exact Per-Language Counts */
  VV.DeckCache = {};
  VV.ManifestCache = null;
  VV.EMBEDDED_DECKS = VV.EMBEDDED_DECKS || { fr: {}, de: {}, es: {} };

  VV.loadDeckManifest = async function () {
    if (VV.ManifestCache) return VV.ManifestCache;
    if (location.protocol.startsWith('http')) {
      try {
        const res = await fetch('/decks/manifest.json', { cache: 'default' });
        if (res.ok && (res.headers.get('content-type') || '').includes('json')) {
          VV.ManifestCache = await res.json();
          if (VV.reconcileSrsDatabase(VV.ManifestCache)) VV.saveState(true);
          else VV.updateHeaderBadges();
          return VV.ManifestCache;
        }
      } catch (_err) {}
    }
    const fallback = {};
    Object.keys(VV.LANG_META).forEach((l) => {
      fallback[l] = {};
      VV.LANG_META[l].levels.forEach((lvl) => {
        fallback[l][lvl] = ((VV.EMBEDDED_DECKS[l] && VV.EMBEDDED_DECKS[l][lvl]) || []).length;
      });
    });
    VV.ManifestCache = fallback;
    if (VV.reconcileSrsDatabase(VV.ManifestCache)) VV.saveState(true);
    return VV.ManifestCache;
  };

  VV.getDeckCountsFast = function (lang, level, manifestTotal) {
    const l = String(lang).toLowerCase();
    const lvl = String(level).toUpperCase();
    const cacheKey = `${l}:${lvl}`;
    if (VV.DeckCache[cacheKey] && Array.isArray(VV.DeckCache[cacheKey].cards)) {
      return VV.getMasteryCounts(VV.DeckCache[cacheKey].cards);
    }
    const total = Math.max(0, Number(manifestTotal) || 0);
    let mastered = 0, pending = 0, recovery = 0, learning = 0;
    const counted = new Set();

    Object.entries((VV.state && VV.state.srs) || {}).forEach(([rawId, rec]) => {
      if (!rec) return;
      const p = VV.parseCardId(rawId);
      if (!p || p.lang !== l || p.level !== lvl) return;
      if (total > 0 && (p.index < 1 || p.index > total)) return;
      if (counted.has(p.canonical)) return;
      counted.add(p.canonical);
      if (rec.status === 'mastered') mastered += 1;
      else if (rec.status === 'pending') pending += 1;
      else if (rec.status === 'recovery') recovery += 1;
      else if (rec.status === 'learning') learning += 1;
    });

    const used = mastered + pending + recovery + learning;
    return {
      total,
      mastered: Math.min(total, mastered),
      pending: Math.min(total, pending),
      recovery: Math.min(total, recovery),
      learning: Math.min(total, learning),
      new: Math.max(0, total - used)
    };
  };

  VV.getTotalMasteredAccurate = function (lang) {
    const targetLang = lang ? String(lang).toLowerCase() : null;
    const srs = (VV.state && VV.state.srs) || {};
    const manifest = VV.ManifestCache;
    const seen = new Set();
    let count = 0;
    Object.entries(srs).forEach(([rawId, rec]) => {
      if (!rec || rec.status !== 'mastered') return;
      const p = VV.parseCardId(rawId);
      if (!p) return;
      if (targetLang && p.lang !== targetLang) return;
      if (manifest && !VV.isValidIdInManifest(p.canonical, manifest)) return;
      if (seen.has(p.canonical)) return;
      seen.add(p.canonical);
      count += 1;
    });
    return count;
  };

  VV.getCheckpointIds = function (lang) {
    const targetLang = String(lang || VV.getLang()).toLowerCase();
    const seen = new Set();
    const out = [];
    (VV.state.checkpointPool || []).forEach((rawId) => {
      const p = VV.parseCardId(rawId);
      if (!p || p.lang !== targetLang || seen.has(p.canonical)) return;
      const rec = VV.state.srs[p.canonical];
      if (rec && rec.status === 'pending') {
        seen.add(p.canonical);
        out.push(p.canonical);
      }
    });
    return out;
  };

  VV.getCheckpointCount = function (lang) {
    return VV.getCheckpointIds(lang).length;
  };

  function normalizeDeckCards(rawCards, l, lvl) {
    const seenIds = new Set();
    const out = [];
    (rawCards || []).forEach((c, idx) => {
      const id = VV.canonicalCardId(c.id || `${l}-${lvl.toLowerCase()}-${String(idx + 1).padStart(4, '0')}`);
      if (seenIds.has(id)) return;
      seenIds.add(id);
      out.push({ ...c, id, lang: l, level: lvl });
    });
    return out;
  }

  VV.loadDeck = async function (lang, level) {
    const l = String(lang || VV.getLang()).toLowerCase();
    const lvl = String(level || VV.getLevel(l)).toUpperCase();
    const key = `${l}:${lvl}`;
    if (VV.DeckCache[key]) return VV.DeckCache[key];

    if (location.protocol.startsWith('http')) {
      try {
        const res = await fetch(`/decks/${l}/${lvl.toLowerCase()}.json`, { cache: 'default' });
        if (res.ok && (res.headers.get('content-type') || '').includes('json')) {
          const parsed = await res.json();
          if (Array.isArray(parsed) && parsed.length > 0) {
            VV.DeckCache[key] = { source: 'json', cards: normalizeDeckCards(parsed, l, lvl) };
            return VV.DeckCache[key];
          }
        }
      } catch (_err) {}
    }

    const emb = (VV.EMBEDDED_DECKS[l] && VV.EMBEDDED_DECKS[l][lvl]) || [];
    VV.DeckCache[key] = { source: 'embedded', cards: normalizeDeckCards(emb, l, lvl) };
    return VV.DeckCache[key];
  };

  VV.loadAllDecksForLang = async function (lang) {
    const l = String(lang || VV.getLang()).toLowerCase();
    const levels = (VV.LANG_META[l] && VV.LANG_META[l].levels) || [];
    const res = await Promise.all(levels.map((lvl) => VV.loadDeck(l, lvl)));
    return res.flatMap((r) => r.cards);
  };

  VV.getMasteryCounts = function (cards) {
    let mastered = 0, pending = 0, recovery = 0, learning = 0, fresh = 0;
    const seen = new Set();
    (cards || []).forEach((c) => {
      const id = VV.canonicalCardId(c.id);
      if (seen.has(id)) return;
      seen.add(id);
      const st = VV.getCardRecord(id).status;
      if (st === 'mastered') mastered += 1;
      else if (st === 'pending') pending += 1;
      else if (st === 'recovery') recovery += 1;
      else if (st === 'learning') learning += 1;
      else fresh += 1;
    });
    return { total: seen.size, mastered, pending, recovery, learning, new: fresh };
  };

  /* Auto-Save Drafts */
  VV.saveExamDraft = function (draft) {
    try { localStorage.setItem(VV.EXAM_DRAFT_KEY, JSON.stringify({ ...draft, savedAt: new Date().toISOString() })); VV.refreshResumeBanner(); } catch (_err) {}
  };
  VV.loadExamDraft = function () { try { const r = localStorage.getItem(VV.EXAM_DRAFT_KEY); return r ? JSON.parse(r) : null; } catch (_err) { return null; } };
  VV.clearExamDraft = function () { localStorage.removeItem(VV.EXAM_DRAFT_KEY); VV.refreshResumeBanner(); };

  VV.saveCheckpointDraft = function (draft) {
    try { localStorage.setItem(VV.CHECKPOINT_DRAFT_KEY, JSON.stringify({ ...draft, savedAt: new Date().toISOString() })); VV.refreshResumeBanner(); } catch (_err) {}
  };
  VV.loadCheckpointDraft = function () { try { const r = localStorage.getItem(VV.CHECKPOINT_DRAFT_KEY); return r ? JSON.parse(r) : null; } catch (_err) { return null; } };
  VV.clearCheckpointDraft = function () { localStorage.removeItem(VV.CHECKPOINT_DRAFT_KEY); VV.refreshResumeBanner(); };

  VV.refreshResumeBanner = function () {
    const banner = document.getElementById('resume-banner');
    const textEl = document.getElementById('resume-banner-text');
    if (!banner || !textEl) return;
    const examDraft = VV.loadExamDraft();
    const cpDraft = VV.loadCheckpointDraft();
    if (examDraft && examDraft.examId) {
      banner.dataset.draftType = 'exam';
      textEl.textContent = `Auto-saved Canon Exam in progress: ${examDraft.examCode || examDraft.examId} (${examDraft.activeSection || 'Listening'}).`;
      banner.classList.remove('hidden');
    } else if (cpDraft && Array.isArray(cpDraft.questions)) {
      banner.dataset.draftType = 'checkpoint';
      textEl.textContent = `Auto-saved Checkpoint Quiz in progress (${cpDraft.index || 0}/${cpDraft.questions.length}) \u2014 finish to unlock Mastery.`;
      banner.classList.remove('hidden');
    } else {
      delete banner.dataset.draftType;
      banner.classList.add('hidden');
    }
  };

  /* Web Speech TTS */
  VV.tts = {
    voices: [],
    isSupported() { return typeof global.speechSynthesis !== 'undefined' && typeof global.SpeechSynthesisUtterance !== 'undefined'; },
    refreshVoices() { if (!this.isSupported()) return []; this.voices = global.speechSynthesis.getVoices() || []; return this.voices; },
    pickVoice(langCode) {
      const meta = VV.LANG_META[langCode];
      const bcp = (meta ? meta.bcp47 : langCode || 'fr-FR').toLowerCase();
      const prefix = bcp.split('-')[0];
      const list = this.voices.length ? this.voices : this.refreshVoices();
      const match = list.filter((v) => (v.lang || '').toLowerCase().startsWith(prefix));
      if (!match.length) return null;
      const score = (v) => {
        let s = 0; const n = (v.name || '').toLowerCase(); const l = (v.lang || '').toLowerCase();
        if (l === bcp) s += 10; if (n.includes('natural') || n.includes('neural') || n.includes('online')) s += 8;
        if (n.includes('google')) s += 6; if (n.includes('microsoft')) s += 4; if (v.localService === false) s += 2;
        return s;
      };
      return match.sort((a, b) => score(b) - score(a))[0];
    },
    stop() { if (this.isSupported()) { try { global.speechSynthesis.cancel(); } catch (_err) {} } },
    speak(text, langCode, opts = {}) {
      if (!this.isSupported()) { if (opts.onError) opts.onError('Speech synthesis unavailable.'); return false; }
      const clean = String(text || '').trim();
      if (!clean) return false;
      this.stop();
      const utt = new SpeechSynthesisUtterance(clean);
      const meta = VV.LANG_META[langCode];
      utt.lang = meta ? meta.bcp47 : (langCode || 'fr-FR');
      const voice = this.pickVoice(langCode);
      if (voice) utt.voice = voice;
      utt.rate = typeof opts.rate === 'number' ? opts.rate : ((VV.state && VV.state.prefs && VV.state.prefs.speechRate) || 1.0);
      utt.pitch = typeof opts.pitch === 'number' ? opts.pitch : 1.0;
      if (opts.onStart) utt.onstart = opts.onStart;
      if (opts.onEnd) utt.onend = opts.onEnd;
      if (opts.onError) utt.onerror = (e) => opts.onError((e && e.error) || 'Audio error');
      try { global.speechSynthesis.speak(utt); return true; } catch (err) { if (opts.onError) opts.onError(err.message); return false; }
    }
  };
  if (VV.tts.isSupported()) { VV.tts.refreshVoices(); global.speechSynthesis.onvoiceschanged = () => VV.tts.refreshVoices(); }

  /* UI Utilities */
  VV.toast = function (message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;
    const palette = {
      success: 'border-emerald-500/50 bg-emerald-950/95 text-emerald-100',
      warn: 'border-amber-500/50 bg-amber-950/95 text-amber-100',
      error: 'border-rose-500/50 bg-rose-950/95 text-rose-100',
      info: 'border-slate-700 bg-slate-900/95 text-slate-100'
    };
    const el = document.createElement('div');
    el.className = `toast-item pointer-events-auto px-3.5 py-2.5 rounded-xl border text-xs font-medium shadow-xl ${palette[type] || palette.info}`;
    el.textContent = message;
    container.appendChild(el);
    setTimeout(() => { el.style.opacity = '0'; el.style.transition = 'opacity 0.25s ease'; setTimeout(() => el.remove(), 260); }, 3500);
  };

  VV.applyTheme = function (theme) {
    const t = theme === 'light' ? 'light' : 'dark';
    if (document.documentElement && document.documentElement.classList) {
      document.documentElement.classList.toggle('dark', t === 'dark');
    }
    const icon = document.getElementById('theme-icon');
    if (icon) icon.textContent = t === 'dark' ? '\u2600' : '\u263e';
    const meta = typeof document.querySelector === 'function' ? document.querySelector('meta[name="theme-color"]') : null;
    if (meta) meta.setAttribute('content', t === 'dark' ? '#0B0F19' : '#F8FAFC');
  };

  VV.toggleTheme = function () { VV.state.theme = VV.state.theme === 'dark' ? 'light' : 'dark'; VV.applyTheme(VV.state.theme); VV.saveState(true); };

  VV.toggleSfx = function () {
    VV.state.prefs.sfxEnabled = VV.state.prefs.sfxEnabled === false;
    VV.saveState(true);
    if (VV.state.prefs.sfxEnabled) { VV.sfx.play('click'); VV.toast('Sound effects enabled.', 'info'); }
    else VV.toast('Sound effects muted.', 'info');
  };

  VV.openModal = function (id) { const el = document.getElementById(id); if (el) el.classList.remove('hidden'); };
  VV.closeModal = function (id) { const el = document.getElementById(id); if (el) el.classList.add('hidden'); };
  VV.closeAllModals = function () { document.querySelectorAll('.modal-backdrop').forEach((m) => m.classList.add('hidden')); };

  VV.updateHeaderBadges = function () {
    const activeLang = VV.getLang();
    const badge = document.getElementById('nav-mastered-count');
    if (badge) badge.textContent = String(VV.getTotalMasteredAccurate(activeLang));

    document.querySelectorAll('.lang-btn').forEach((btn) => btn.classList.toggle('is-active', btn.dataset.lang === activeLang));

    const sfxBtn = document.getElementById('btn-sfx-toggle');
    const sfxIcon = document.getElementById('sfx-icon');
    if (sfxBtn && sfxIcon) {
      const on = !(VV.state && VV.state.prefs && VV.state.prefs.sfxEnabled === false);
      sfxIcon.textContent = on ? 'SFX ON' : 'MUTED';
      sfxBtn.classList.toggle('text-amber-500', on);
      sfxBtn.classList.toggle('text-slate-400', !on);
    }

    const syncBtn = document.getElementById('btn-sync-modal');
    const dot = document.getElementById('sync-dot');
    const lbl = document.getElementById('sync-label');
    if (dot && lbl) {
      const st = VV.sync && VV.sync.status;
      if (VV.sync && VV.sync.user) {
        if (st && st.state === 'error') {
          dot.className = 'w-2 h-2 rounded-full bg-rose-500';
          lbl.textContent = 'Sync Err';
          if (syncBtn) {
            syncBtn.title = st.message || 'Cloud sync error';
            syncBtn.className = 'shrink-0 whitespace-nowrap px-3 py-1.5 rounded-lg text-xs font-bold border border-rose-500/50 bg-rose-500/15 text-rose-500 hover:bg-rose-500/25 transition flex items-center gap-1.5';
          }
        } else if (st && st.state === 'syncing') {
          dot.className = 'w-2 h-2 rounded-full bg-amber-400 animate-pulse';
          lbl.textContent = 'Syncing';
          if (syncBtn) syncBtn.className = 'shrink-0 whitespace-nowrap px-3 py-1.5 rounded-lg text-xs font-bold border border-amber-500/45 bg-amber-500/15 text-amber-500 transition flex items-center gap-1.5';
        } else {
          dot.className = 'w-2 h-2 rounded-full bg-emerald-400';
          lbl.textContent = 'Synced';
          if (syncBtn) {
            syncBtn.title = (st && st.message) || 'Cloud sync active';
            syncBtn.className = 'shrink-0 whitespace-nowrap px-3 py-1.5 rounded-lg text-xs font-bold border border-emerald-500/45 bg-emerald-500/15 text-emerald-600 dark:text-emerald-300 hover:bg-emerald-500/25 transition flex items-center gap-1.5';
          }
        }
      } else if (VV.SUPABASE_CONFIG.url && VV.SUPABASE_CONFIG.anonKey) {
        dot.className = 'w-2 h-2 rounded-full bg-slate-950';
        lbl.textContent = 'Sign In';
        if (syncBtn) syncBtn.className = 'shrink-0 whitespace-nowrap px-3 py-1.5 rounded-lg text-xs font-bold border border-amber-500/60 bg-amber-500 text-slate-950 hover:bg-amber-400 transition flex items-center gap-1.5 shadow-sm';
      } else {
        dot.className = 'w-2 h-2 rounded-full bg-slate-400';
        lbl.textContent = 'Backup';
        if (syncBtn) syncBtn.className = 'shrink-0 whitespace-nowrap px-2.5 py-1.5 rounded-lg text-xs font-semibold border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 hover:border-indigo-500/60 transition flex items-center gap-1.5';
      }
    }
  };

  /* --------------------------------------------------------------------------
   * HARDENED BIDIRECTIONAL SUPABASE CLOUD SYNC ENGINE
   * -------------------------------------------------------------------------- */
  VV.sync = {
    client: null,
    user: null,
    pendingEmail: '',
    hydratedUserId: null,
    applyingRemote: false,
    lastSyncAt: 0,
    _inflight: null,
    _listenersBound: false,
    status: {
      state: 'idle', // 'idle' | 'syncing' | 'ok' | 'error'
      message: '',
      lastSyncedAt: null,
      syncedCards: 0,
      lastError: ''
    },

    hasKeys() {
      return Boolean(
        VV.SUPABASE_CONFIG.url && VV.SUPABASE_CONFIG.anonKey &&
        !VV.SUPABASE_CONFIG.url.includes('YOUR-PROJECT')
      );
    },

    isConfigured() {
      return Boolean(this.hasKeys() && global.supabase && typeof global.supabase.createClient === 'function');
    },

    ensureClient() {
      if (this.client) return this.client;
      if (!this.isConfigured()) return null;
      this.client = global.supabase.createClient(VV.SUPABASE_CONFIG.url, VV.SUPABASE_CONFIG.anonKey, {
        auth: {
          persistSession: true,
          autoRefreshToken: true,
          detectSessionInUrl: true,
          storageKey: 'verbavia-sb-auth'
        }
      });
      return this.client;
    },

    async resolveUser() {
      const client = this.ensureClient();
      if (!client) return null;
      try {
        const { data, error } = await client.auth.getSession();
        if (error) {
          this.setStatus('error', this.formatSupabaseError(error, 'Session'));
          return null;
        }
        const sessionUser = (data && data.session && data.session.user) || null;
        this.user = sessionUser;
        if (!sessionUser) this.hydratedUserId = null;
        return sessionUser;
      } catch (err) {
        this.setStatus('error', `Session check failed: ${err.message || err}`);
        return null;
      }
    },

    canAutoPush() {
      return Boolean(
        this.client &&
        this.user &&
        this.hydratedUserId === this.user.id &&
        !this.applyingRemote &&
        !this._inflight
      );
    },

    formatSupabaseError(err, action) {
      if (!err) return `${action || 'Sync'} failed`;
      const code = err.code || err.status || '';
      const msg = err.message || String(err);
      const hint = err.hint ? ` (${err.hint})` : '';
      return `${action || 'Sync'} error${code ? ` [${code}]` : ''}: ${msg}${hint}`;
    },

    setStatus(state, message, extra = {}) {
      this.status = {
        ...this.status,
        state,
        message: message || '',
        lastError: state === 'error' ? (message || '') : '',
        ...extra
      };
      VV.updateHeaderBadges();
      const modal = document.getElementById('modal-sync');
      if (modal && !modal.classList.contains('hidden')) {
        this.renderModal();
      }
    },

    refreshActiveUI() {
      VV.updateHeaderBadges();
      VV.refreshResumeBanner();
      if (VV.currentView === 'home' && typeof VV.renderHome === 'function') {
        VV.renderHome();
      } else if (VV.currentView === 'flashcards' && VV.flashcardsApp) {
        VV.flashcardsApp.open();
      } else if (VV.currentView === 'all-cards' && VV.explorerApp) {
        VV.explorerApp.render();
      } else if (VV.currentView === 'verbs' && VV.verbsApp) {
        VV.verbsApp.render();
      } else if (VV.currentView === 'grammar' && VV.grammarApp) {
        VV.grammarApp.render();
      } else if (VV.currentView === 'analytics' && VV.analyticsApp) {
        VV.analyticsApp.render();
      } else if (VV.currentView === 'exams' && VV.examsApp && VV.examsApp.mode === 'catalog') {
        VV.examsApp.renderCatalog();
      }
      const masteryModal = document.getElementById('modal-mastery');
      if (masteryModal && !masteryModal.classList.contains('hidden') && VV.masteryApp) {
        VV.masteryApp.render();
      }
    },

    async init() {
      if (!this.hasKeys()) return;
      const client = this.ensureClient();
      if (!client) {
        this.setStatus('error', 'Supabase SDK failed to load from CDN. Check internet connection or ad-blocker.');
        return;
      }

      if (!this._listenersBound) {
        this._listenersBound = true;
        client.auth.onAuthStateChange((event, session) => {
          const nextUser = (session && session.user) || null;
          const prevId = this.user ? this.user.id : null;
          this.user = nextUser;
          if (!nextUser) {
            this.hydratedUserId = null;
            this.setStatus('idle', '');
            return;
          }
          if (VV.router && typeof VV.router.cleanAuthUrl === 'function') {
            VV.router.cleanAuthUrl();
          }
          VV.updateHeaderBadges();
          if (event === 'SIGNED_IN' || event === 'INITIAL_SESSION' || prevId !== nextUser.id) {
            if (this.hydratedUserId !== nextUser.id) {
              this.syncNow({ silent: event === 'INITIAL_SESSION', reason: event.toLowerCase() });
            }
          }
        });

        document.addEventListener('visibilitychange', () => {
          if (document.visibilityState === 'visible' && this.user) {
            if (Date.now() - this.lastSyncAt >= 45000) {
              this.syncNow({ silent: true, reason: 'visibility' });
            }
          }
        });

        global.addEventListener('online', () => {
          if (this.user) {
            this.syncNow({ silent: true, reason: 'online' });
          }
        });
      }

      const user = await this.resolveUser();
      if (user) {
        if (VV.router && typeof VV.router.cleanAuthUrl === 'function') {
          VV.router.cleanAuthUrl();
        }
        await this.syncNow({ silent: true, reason: 'boot' });
      }
    },

    // Bidirectional Sync: Pull -> Merge -> Persist Locally (Push Suppressed) -> Re-render -> Push Converged Snapshot
    async syncNow(opts) {
      const options = (opts && typeof opts === 'object' && !opts.target) ? opts : {};
      const silent = Boolean(options.silent);
      const forcePush = Boolean(options.forcePush);

      if (this._inflight) {
        try { await this._inflight; } catch (_err) {}
        if (!forcePush) return true;
      }

      const run = async () => {
        const client = this.ensureClient();
        if (!client) {
          const msg = this.hasKeys()
            ? 'Supabase client unavailable (SDK not loaded).'
            : 'Supabase URL / Publishable Key not configured.';
          this.setStatus('error', msg);
          if (!silent) VV.toast(msg, 'error');
          return false;
        }

        const user = await this.resolveUser();
        if (!user) {
          const msg = 'Not signed in. Sign in with your email code to sync.';
          this.setStatus('idle', msg);
          if (!silent) VV.toast(msg, 'warn');
          return false;
        }

        this.setStatus('syncing', 'Syncing with Supabase...');

        // Ensure manifest is loaded so card ID reconciliation is exact
        try { await VV.loadDeckManifest(); } catch (_err) {}

        // Step 1: Pull cloud row FIRST (never overwrite cloud with an empty device)
        const { data, error: pullErr } = await client
          .from(VV.SUPABASE_CONFIG.table)
          .select('payload, updated_at')
          .eq('user_id', user.id)
          .maybeSingle();

        if (pullErr) {
          const errMsg = this.formatSupabaseError(pullErr, 'Cloud pull');
          console.error('[VV Sync Error]', pullErr);
          this.setStatus('error', errMsg);
          if (!silent) VV.toast(errMsg, 'error');
          return false;
        }

        // First cloud pull succeeded for this user.id -> safe to unlock auto-push after apply
        const remotePayload = (data && data.payload && typeof data.payload === 'object') ? data.payload : null;
        const { merged, localHasNewerData, localChanged } = VV.mergeFullStates(VV.state, remotePayload, VV.ManifestCache);

        // Step 2: Persist merged state locally with cloud push suppressed
        this.applyingRemote = true;
        try {
          VV.state = merged;
          VV.reconcileSrsDatabase(VV.ManifestCache);
          VV.applyTheme(VV.state.theme);
          VV.saveState(true);
        } finally {
          this.applyingRemote = false;
        }

        this.hydratedUserId = user.id;

        // Step 3: Immediately refresh UI/HUD/metrics
        if (localChanged || !silent) {
          this.refreshActiveUI();
        }

        // Step 4: Push converged snapshot back ONLY if local added data OR user clicked Sync Now
        // Never push a completely empty state over an existing cloud row
        const shouldPush = (localHasNewerData || (forcePush && (!remotePayload || !VV.isStateEmpty(VV.state))));
        if (shouldPush) {
          const { error: pushErr } = await client
            .from(VV.SUPABASE_CONFIG.table)
            .upsert(
              { user_id: user.id, payload: VV.state, updated_at: new Date().toISOString() },
              { onConflict: 'user_id' }
            ).select('updated_at');
          if (pushErr) {
            const errMsg = this.formatSupabaseError(pushErr, 'Cloud push');
            console.error('[VV Sync Error]', pushErr);
            this.setStatus('error', errMsg);
            if (!silent) VV.toast(errMsg, 'error');
            return false;
          }
        }

        const nowIso = new Date().toISOString();
        const cardCount = Object.keys(VV.state.srs || {}).length;
        const masteredNow = VV.getTotalMasteredAccurate(VV.getLang()); const okText = `Synced ${masteredNow.toLocaleString()} ${VV.getLang().toUpperCase()} mastered (${cardCount.toLocaleString()} tracked) \u00b7 ${VV.formatHHMM(nowIso)}`;
        this.lastSyncAt = Date.now();
        this.setStatus('ok', okText, { lastSyncedAt: nowIso, syncedCards: cardCount });
        if (!silent) VV.toast(okText, 'success');
        return true;
      };

      this._inflight = run();
      try {
        return await this._inflight;
      } finally {
        this._inflight = null;
      }
    },

    async pushToCloud(opts) {
      const silent = typeof opts === 'boolean' ? opts : Boolean(opts && opts.silent);
      const client = this.ensureClient();
      if (!client) return false;
      const user = await this.resolveUser();
      if (!user) return false;

      // Guard: NEVER push before first cloud pull completes for this user.id
      if (this.hydratedUserId !== user.id) {
        return this.syncNow({ silent, forcePush: !silent, reason: 'pre-push-hydrate' });
      }
      if (VV.isStateEmpty(VV.state)) return false;

      const { error } = await client
        .from(VV.SUPABASE_CONFIG.table)
        .upsert(
          { user_id: user.id, payload: VV.state, updated_at: new Date().toISOString() },
          { onConflict: 'user_id' }
        ).select('updated_at');

      if (error) {
        const errMsg = this.formatSupabaseError(error, 'Cloud push');
        console.error('[VV Sync Error]', error);
        this.setStatus('error', errMsg);
        if (!silent) VV.toast(errMsg, 'error');
        return false;
      }

      const nowIso = new Date().toISOString();
      const cardCount = Object.keys(VV.state.srs || {}).length;
      const masteredNow = VV.getTotalMasteredAccurate(VV.getLang()); const okText = `Synced ${masteredNow.toLocaleString()} ${VV.getLang().toUpperCase()} mastered (${cardCount.toLocaleString()} tracked) \u00b7 ${VV.formatHHMM(nowIso)}`;
      this.lastSyncAt = Date.now();
      this.setStatus('ok', okText, { lastSyncedAt: nowIso, syncedCards: cardCount });
      if (!silent) VV.toast(okText, 'success');
      return true;
    },

    async pullFromCloud(opts) {
      const silent = typeof opts === 'boolean' ? opts : Boolean(opts && opts.silent);
      return this.syncNow({ silent, forcePush: false, reason: 'pull' });
    },

    async sendOtp(email) {
      const client = this.ensureClient();
      if (!client) return VV.toast('Supabase client unavailable. Check configuration or internet.', 'error');
      const clean = String(email || '').trim();
      if (!clean.includes('@')) return VV.toast('Enter a valid email address.', 'warn');
      const { error } = await client.auth.signInWithOtp({
        email: clean,
        options: {
          shouldCreateUser: true,
          emailRedirectTo: `${global.location.origin}/`
        }
      });
      if (error) {
        const msg = this.formatSupabaseError(error, 'OTP send');
        this.setStatus('error', msg);
        return VV.toast(msg, 'error');
      }
      this.pendingEmail = clean;
      this.setStatus('idle', `Sign-in link & code sent to ${clean}`);
      VV.toast(`Check ${clean} for your sign-in link or code.`, 'success');
      this.renderModal();
    },

    async verifyOtp(token) {
      const client = this.ensureClient();
      if (!client || !this.pendingEmail) return;
      const code = String(token || '').replace(/\D/g, '');
      if (code.length < 6) return VV.toast('Enter the verification code from your email.', 'warn');
      const { data, error } = await client.auth.verifyOtp({ email: this.pendingEmail, token: code, type: 'email' });
      if (error) {
        const msg = this.formatSupabaseError(error, 'OTP verify');
        this.setStatus('error', msg);
        return VV.toast(msg, 'error');
      }
      this.user = (data && data.user) || (data && data.session && data.session.user) || null;
      this.hydratedUserId = null;
      this.pendingEmail = '';
      VV.updateHeaderBadges();
      this.renderModal();
      // Always hydrate + merge from cloud FIRST before any push
      await this.syncNow({ silent: false, forcePush: false, reason: 'otp' });
    },

    async signOut() {
      const client = this.ensureClient();
      if (client) await client.auth.signOut();
      this.user = null;
      this.hydratedUserId = null;
      this.pendingEmail = '';
      this.setStatus('idle', '');
      VV.toast('Signed out. Local progress remains saved.', 'info');
      this.renderModal();
    },

    exportJson() {
      const blob = new Blob([JSON.stringify(VV.state, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a'); a.href = url; a.download = `verbavia-backup-${VV.todayISO()}.json`;
      document.body.appendChild(a); a.click(); a.remove(); URL.revokeObjectURL(url);
      VV.toast('Downloaded JSON backup.', 'success');
    },

    importJsonFile(file) {
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        try {
          const parsed = JSON.parse(String(reader.result || '{}'));
          if (!parsed || typeof parsed !== 'object' || !parsed.srs) throw new Error('Missing VerbaVia progress keys.');
          VV.state = mergeState(parsed);
          VV.reconcileSrsDatabase(VV.ManifestCache);
          VV.applyTheme(VV.state.theme);
          VV.saveState();
          this.refreshActiveUI();
          VV.toast('Progress backup restored & verified.', 'success');
          this.renderModal();
        } catch (err) { VV.toast(`Invalid backup: ${err.message}`, 'error'); }
      };
      reader.readAsText(file);
    },

    renderModal() {
      const body = document.getElementById('modal-sync-body');
      if (!body) return;
      const configured = this.isConfigured();
      const st = this.status || { state: 'idle', message: '' };
      let authBlock = '';

      if (this.user) {
        const statusColor = st.state === 'error'
          ? 'border-rose-500/40 bg-rose-500/10 text-rose-500'
          : (st.state === 'syncing'
            ? 'border-amber-500/40 bg-amber-500/10 text-amber-500'
            : 'border-emerald-500/35 bg-emerald-500/10 text-emerald-700 dark:text-emerald-300');
        const statusText = st.message || `Signed in \u00b7 ${Object.keys(VV.state.srs || {}).length.toLocaleString()} cards local`;

        authBlock = `
          <div class="rounded-xl border border-emerald-500/35 bg-emerald-500/5 p-4 space-y-3">
            <div class="flex items-center justify-between gap-2">
              <div class="text-xs font-semibold text-emerald-700 dark:text-emerald-300 truncate">${VV.escapeHtml(this.user.email)}</div>
              <span class="text-[10px] font-mono text-slate-400">Cross-Device Active</span>
            </div>
            <div id="sync-status-line" class="rounded-lg border px-3 py-2 text-xs font-mono break-words ${statusColor}">
              ${VV.escapeHtml(statusText)}
            </div>
            <div class="flex flex-wrap items-center gap-2">
              <button type="button" id="sync-btn-now" ${st.state === 'syncing' ? 'disabled' : ''} class="px-3.5 py-1.5 rounded-lg text-xs font-bold bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white transition">
                ${st.state === 'syncing' ? 'Syncing...' : 'Sync Now'}
              </button>
              <button type="button" id="sync-btn-signout" class="px-3 py-1.5 rounded-lg text-xs font-semibold text-rose-500 hover:bg-rose-500/10 ml-auto transition">Sign Out</button>
            </div>
          </div>`;
      } else if (configured && this.pendingEmail) {
        authBlock = `
          <div class="rounded-xl border border-slate-200 dark:border-slate-700 p-4 space-y-3">
            <div class="text-xs font-semibold uppercase tracking-wider text-amber-500">Check Your Email</div>
            <p class="text-xs text-slate-600 dark:text-slate-300">Click the sign-in link sent to <strong>${VV.escapeHtml(this.pendingEmail)}</strong>, or enter the verification code below:</p>
            ${st.state === 'error' ? `<div class="rounded-lg border border-rose-500/40 bg-rose-500/10 px-3 py-2 text-xs font-mono text-rose-500">${VV.escapeHtml(st.message)}</div>` : ''}
            <div class="flex gap-2">
              <input id="sync-otp-input" type="text" inputmode="numeric" maxlength="10" placeholder="Enter code" class="flex-1 px-3 py-2 rounded-lg text-sm font-mono bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700" />
              <button type="button" id="sync-btn-verify" class="px-4 py-2 rounded-lg text-xs font-bold bg-amber-500 text-slate-950">Verify</button>
            </div>
            <button type="button" id="sync-btn-reset-email" class="text-[11px] text-slate-400 hover:underline">Change email</button>
          </div>`;
      } else if (configured) {
        authBlock = `
          <div class="rounded-xl border border-slate-200 dark:border-slate-700 p-4 space-y-3">
            <div class="text-xs font-semibold uppercase tracking-wider text-amber-500">Sign In & Cloud Sync</div>
            <p class="text-xs text-slate-500 dark:text-slate-400">Sign in with the same email on laptop & mobile to merge and sync all FR, DE, and ES progress automatically.</p>
            ${st.state === 'error' ? `<div class="rounded-lg border border-rose-500/40 bg-rose-500/10 px-3 py-2 text-xs font-mono text-rose-500">${VV.escapeHtml(st.message)}</div>` : ''}
            <div class="flex gap-2">
              <input id="sync-email-input" type="email" placeholder="you@example.com" class="flex-1 px-3 py-2 rounded-lg text-sm bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700" />
              <button type="button" id="sync-btn-send" class="px-4 py-2 rounded-lg text-xs font-bold bg-indigo-600 text-white">Send Sign-In Email</button>
            </div>
          </div>`;
      } else {
        authBlock = `
          <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-900/60 p-4 text-xs text-slate-600 dark:text-slate-300 space-y-1.5">
            <div class="font-semibold text-slate-800 dark:text-slate-100">${this.hasKeys() ? 'Supabase SDK Offline / Blocked' : 'Local-First Mode Active'}</div>
            <p>${this.hasKeys() ? 'Could not load @supabase/supabase-js from CDN. Check internet connection or reload.' : 'Add your Supabase URL and Publishable Key in js/state.js to enable cross-device sync.'}</p>
          </div>`;
      }

      body.innerHTML = `
        ${authBlock}
        <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-4 space-y-3">
          <div class="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">Manual JSON Backup</div>
          <div class="flex flex-wrap items-center gap-2">
            <button type="button" id="sync-btn-export" class="px-3.5 py-2 rounded-lg text-xs font-bold bg-slate-900 text-white dark:bg-slate-100 dark:text-slate-950">Export .JSON</button>
            <label class="px-3.5 py-2 rounded-lg text-xs font-semibold border border-slate-300 dark:border-slate-700 cursor-pointer">Import .JSON<input id="sync-file-import" type="file" accept="application/json,.json" class="hidden" /></label>
          </div>
          <p class="text-[11px] text-slate-500 dark:text-slate-400">
            ${VV.LANG_META[VV.getLang()].name} mastered: <strong class="font-mono">${VV.getTotalMasteredAccurate(VV.getLang())}</strong>
            · FR ${VV.getTotalMasteredAccurate('fr')} / DE ${VV.getTotalMasteredAccurate('de')} / ES ${VV.getTotalMasteredAccurate('es')}
            · Tracked: <strong class="font-mono">${Object.keys(VV.state.srs || {}).length}</strong>
          </p>
        </div>`;

      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      bind('sync-btn-send', () => this.sendOtp(document.getElementById('sync-email-input')?.value));
      bind('sync-btn-verify', () => this.verifyOtp(document.getElementById('sync-otp-input')?.value));
      bind('sync-btn-reset-email', () => { this.pendingEmail = ''; this.setStatus('idle', ''); this.renderModal(); });
      bind('sync-btn-now', () => this.syncNow({ silent: false, forcePush: true, reason: 'manual' }));
      bind('sync-btn-signout', () => this.signOut());
      bind('sync-btn-export', () => this.exportJson());
      const fileIn = document.getElementById('sync-file-import');
      if (fileIn) fileIn.onchange = (e) => { const f = e.target.files && e.target.files[0]; if (f) this.importJsonFile(f); };
    }
  };

  VV.loadState();
  document.addEventListener('DOMContentLoaded', () => {
    VV.applyTheme(VV.state.theme);
    VV.updateHeaderBadges();
    VV.refreshResumeBanner();
    VV.sync.init();

    const themeBtn = document.getElementById('btn-theme-toggle');
    if (themeBtn) themeBtn.addEventListener('click', () => VV.toggleTheme());
    const sfxBtn = document.getElementById('btn-sfx-toggle');
    if (sfxBtn) sfxBtn.addEventListener('click', () => VV.toggleSfx());
    const syncBtn = document.getElementById('btn-sync-modal');
    if (syncBtn) syncBtn.addEventListener('click', () => { VV.sync.renderModal(); VV.openModal('modal-sync'); });

    document.querySelectorAll('.lang-btn').forEach((btn) => btn.addEventListener('click', () => { VV.sfx.play('click'); VV.setLang(btn.dataset.lang); }));
    document.querySelectorAll('[data-close-modal]').forEach((btn) => btn.addEventListener('click', () => VV.closeModal(btn.dataset.closeModal)));
    document.querySelectorAll('.modal-backdrop').forEach((b) => b.addEventListener('click', (e) => { if (e.target === b) b.classList.add('hidden'); }));
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') VV.closeAllModals(); });
  });
})(window);

/* === VERBAVIA V4 CLOUD SYNC PARITY PATCH === */
(function () {
  const VV = window.VV;
  if (!VV || !VV.sync || VV.sync._v4Patched) return;
  VV.sync._v4Patched = true;

  const sync = VV.sync;
  sync.cloudDiag = sync.cloudDiag || null;
  sync.lastError = sync.lastError || '';
  sync._dirty = false;
  sync._lastFocusSyncAt = 0;

  function getTable() {
    return (VV.SUPABASE_CONFIG && VV.SUPABASE_CONFIG.table) || 'verbavia_progress';
  }

  function getClient() {
    if (sync.client) return sync.client;
    if (sync.sb) return sync.sb;
    if (window.supabase && typeof window.supabase.createClient === 'function' && VV.SUPABASE_CONFIG) {
      sync.client = window.supabase.createClient(VV.SUPABASE_CONFIG.url, VV.SUPABASE_CONFIG.anonKey, {
        auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true }
      });
      return sync.client;
    }
    return null;
  }

  async function resolveUser() {
    if (sync.user && sync.user.id) return sync.user;
    const client = getClient();
    if (!client || !client.auth) return null;
    try {
      const { data } = await client.auth.getSession();
      if (data && data.session && data.session.user) {
        sync.user = data.session.user;
        return sync.user;
      }
    } catch (err) {
      sync.lastError = (err && err.message) || String(err);
    }
    return null;
  }

  function formatErr(err) {
    if (!err) return '';
    const code = err.code ? `[${err.code}] ` : '';
    const msg = err.message || err.error_description || String(err);
    return `${code}${msg}`.trim();
  }

  function formatClock(iso) {
    if (!iso) return 'Never';
    try {
      const d = new Date(iso);
      if (Number.isNaN(d.getTime())) return String(iso);
      const hh = String(d.getHours()).padStart(2, '0');
      const mm = String(d.getMinutes()).padStart(2, '0');
      const mon = String(d.getMonth() + 1).padStart(2, '0');
      const day = String(d.getDate()).padStart(2, '0');
      return `${mon}/${day} ${hh}:${mm}`;
    } catch (_e) {
      return String(iso);
    }
  }

  function isModalOpen() {
    const m = document.getElementById('modal-sync');
    return Boolean(m && m.classList && !m.classList.contains('hidden'));
  }

  function summarizePayload(payload) {
    const srs = (payload && payload.srs && typeof payload.srs === 'object') ? payload.srs : {};
    const byLang = { fr: 0, de: 0, es: 0 };
    let mastered = 0;
    let pending = 0;
    let tracked = 0;
    Object.entries(srs).forEach(([id, rec]) => {
      if (!rec || typeof rec !== 'object') return;
      tracked += 1;
      if (rec.status === 'mastered') {
        mastered += 1;
        const pfx = String(id).slice(0, 2).toLowerCase();
        if (pfx in byLang) byLang[pfx] += 1;
      } else if (rec.status === 'pending') {
        pending += 1;
      }
    });
    const xp = Number(payload && payload.xp) || 0;
    const streak = Number(payload && payload.streak && payload.streak.count) || 0;
    const exams = Array.isArray(payload && payload.examHistory) ? payload.examHistory.length : 0;
    return { mastered, pending, tracked, byLang, xp, streak, exams };
  }

  sync.summarizePayload = summarizePayload;
  sync.getLocalSummary = function () {
    return summarizePayload(VV.state);
  };

  function isPayloadEmpty(payload) {
    if (typeof VV.isStateEmpty === 'function') {
      try { return VV.isStateEmpty(payload); } catch (_e) {}
    }
    const s = summarizePayload(payload);
    return s.tracked === 0 && s.xp === 0 && s.exams === 0;
  }

  // Wrap VV.saveState to track dirty state for pagehide flush
  if (typeof VV.saveState === 'function' && !VV.saveState._v4Wrapped) {
    const origSave = VV.saveState;
    VV.saveState = function (skipCloudPush) {
      if (!skipCloudPush) sync._dirty = true;
      return origSave.apply(this, arguments);
    };
    VV.saveState._v4Wrapped = true;
  }

  // Wrap setStatus to capture lastError cleanly
  const origSetStatus = typeof sync.setStatus === 'function' ? sync.setStatus.bind(sync) : null;
  sync.setStatus = function (state, text) {
    sync.lastStatusText = text || '';
    if (state === 'error' && text) sync.lastError = String(text);
    if (state === 'synced') sync.lastError = '';
    if (origSetStatus) return origSetStatus(state, text);
  };

  sync.inspectCloud = async function () {
    const client = getClient();
    const user = await resolveUser();
    if (!client || !user) return null;
    try {
      const { data, error } = await client
        .from(getTable())
        .select('payload, updated_at')
        .eq('user_id', user.id)
        .maybeSingle();
      if (error) {
        const msg = formatErr(error);
        sync.lastError = msg;
        console.error('[VV Sync Inspect Error]', error);
        sync.cloudDiag = {
          exists: false,
          fetchedAt: new Date().toISOString(),
          updatedAt: null,
          summary: null,
          error: msg
        };
        return sync.cloudDiag;
      }
      const hasRow = Boolean(data && data.payload && typeof data.payload === 'object');
      sync.cloudDiag = {
        exists: hasRow,
        fetchedAt: new Date().toISOString(),
        updatedAt: (data && data.updated_at) || null,
        summary: hasRow ? summarizePayload(data.payload) : summarizePayload({}),
        error: ''
      };
      return sync.cloudDiag;
    } catch (err) {
      const msg = formatErr(err);
      sync.lastError = msg;
      console.error('[VV Sync Inspect Exception]', err);
      sync.cloudDiag = { exists: false, fetchedAt: new Date().toISOString(), updatedAt: null, summary: null, error: msg };
      return sync.cloudDiag;
    }
  };

  sync.forcePushToCloud = async function (opts) {
    const client = getClient();
    const user = await resolveUser();
    if (!client || !user) {
      VV.toast('Sign in first to push progress to Cloud.', 'warn');
      return { ok: false, reason: 'not_signed_in' };
    }
    const localSummary = sync.getLocalSummary();
    if (isPayloadEmpty(VV.state) && !(opts && opts.allowEmpty)) {
      const msg = 'Blocked empty-device overwrite: this device has 0 tracked cards. Use "Replace Device With Cloud" instead.';
      sync.lastError = msg;
      VV.toast(msg, 'warn');
      if (isModalOpen()) sync.renderModal();
      return { ok: false, reason: 'empty_local_blocked' };
    }

    sync.setStatus('syncing', 'Pushing this device to Cloud...');
    const nowIso = new Date().toISOString();
    VV.state.updatedAt = nowIso;
    VV.saveState(true);

    try {
      const { data, error } = await client
        .from(getTable())
        .upsert(
          { user_id: user.id, payload: VV.state, updated_at: nowIso },
          { onConflict: 'user_id' }
        )
        .select('updated_at');

      if (error) {
        const msg = formatErr(error);
        console.error('[VV Force Push Error]', error);
        sync.setStatus('error', `Push failed: ${msg}`);
        VV.toast(`Cloud push failed: ${msg}`, 'error');
        if (isModalOpen()) sync.renderModal();
        return { ok: false, error };
      }

      if (Array.isArray(data) && data.length === 0) {
        const msg = 'Supabase returned 0 rows (check RLS INSERT/UPDATE policy on verbavia_progress).';
        console.error('[VV Force Push RLS]', msg);
        sync.setStatus('error', msg);
        VV.toast(msg, 'error');
        if (isModalOpen()) sync.renderModal();
        return { ok: false, reason: 'rls_zero_rows' };
      }

      sync._dirty = false;
      const confirmedAt = (Array.isArray(data) && data[0] && data[0].updated_at) || nowIso;
      sync.cloudDiag = {
        exists: true,
        fetchedAt: nowIso,
        updatedAt: confirmedAt,
        summary: localSummary,
        error: ''
      };
      const lang = typeof VV.getLang === 'function' ? VV.getLang() : 'fr';
      const langMastered = localSummary.byLang[lang] || 0;
      sync.setStatus('synced', `Pushed ${langMastered} ${lang.toUpperCase()} mastered (${localSummary.tracked} tracked) \u00b7 ${formatClock(confirmedAt)}`);
      VV.toast(`Cloud updated from this device (${localSummary.mastered} mastered, ${localSummary.tracked} tracked).`, 'success');
      if (isModalOpen()) sync.renderModal();
      return { ok: true, updatedAt: confirmedAt, summary: localSummary };
    } catch (err) {
      const msg = formatErr(err);
      console.error('[VV Force Push Exception]', err);
      sync.setStatus('error', `Push failed: ${msg}`);
      VV.toast(`Cloud push failed: ${msg}`, 'error');
      if (isModalOpen()) sync.renderModal();
      return { ok: false, error: err };
    }
  };

  sync.forcePullFromCloud = async function () {
    const client = getClient();
    const user = await resolveUser();
    if (!client || !user) {
      VV.toast('Sign in first to restore from Cloud.', 'warn');
      return { ok: false, reason: 'not_signed_in' };
    }

    sync.setStatus('syncing', 'Replacing device state from Cloud...');
    try {
      const { data, error } = await client
        .from(getTable())
        .select('payload, updated_at')
        .eq('user_id', user.id)
        .maybeSingle();

      if (error) {
        const msg = formatErr(error);
        console.error('[VV Force Pull Error]', error);
        sync.setStatus('error', `Pull failed: ${msg}`);
        VV.toast(`Cloud pull failed: ${msg}`, 'error');
        if (isModalOpen()) sync.renderModal();
        return { ok: false, error };
      }

      if (!data || !data.payload || typeof data.payload !== 'object' || isPayloadEmpty(data.payload)) {
        const msg = 'No saved progress found in Cloud for this account yet. Push from your PC first.';
        sync.lastError = msg;
        sync.setStatus('idle', 'Cloud backup is empty');
        VV.toast(msg, 'warn');
        if (isModalOpen()) sync.renderModal();
        return { ok: false, reason: 'empty_cloud' };
      }

      const incoming = JSON.parse(JSON.stringify(data.payload));
      const base = (typeof VV.createDefaultState === 'function')
        ? VV.createDefaultState()
        : {
            lang: (VV.state && VV.state.lang) || 'fr',
            levelByLang: { fr: 'A1', de: 'A1', es: 'A1' },
            theme: (VV.state && VV.state.theme) || 'dark',
            sfx: true,
            prefs: (VV.state && VV.state.prefs) || {},
            srs: {},
            streak: { count: 1, lastDate: null, daysActive: [] },
            xp: 0,
            dailyReviews: {},
            verbStats: { attempted: 0, correct: 0, byLang: {}, missed: {} },
            examHistory: [],
            bestExamScores: {}
          };

      const nextState = (typeof VV.normalizeState === 'function')
        ? VV.normalizeState(incoming)
        : Object.assign(base, incoming, {
            prefs: Object.assign({}, base.prefs || {}, incoming.prefs || {}),
            levelByLang: Object.assign({}, base.levelByLang || {}, incoming.levelByLang || {}),
            srs: (incoming.srs && typeof incoming.srs === 'object') ? incoming.srs : {},
            streak: Object.assign({}, base.streak || {}, incoming.streak || {}),
            dailyReviews: (incoming.dailyReviews && typeof incoming.dailyReviews === 'object') ? incoming.dailyReviews : {},
            verbStats: Object.assign({ attempted: 0, correct: 0, byLang: {}, missed: {} }, incoming.verbStats || {}),
            examHistory: Array.isArray(incoming.examHistory) ? incoming.examHistory : [],
            bestExamScores: (incoming.bestExamScores && typeof incoming.bestExamScores === 'object') ? incoming.bestExamScores : {},
            migrations: Object.assign({ v7d: true }, (incoming.migrations && typeof incoming.migrations === 'object') ? incoming.migrations : {}),
            errorLogGate: (incoming.errorLogGate && typeof incoming.errorLogGate === 'object' && !Array.isArray(incoming.errorLogGate)) ? incoming.errorLogGate : {},
            errorLogStats: Object.assign({ graduated: 0, day1Passed: 0, relapses: 0 }, (incoming.errorLogStats && typeof incoming.errorLogStats === 'object') ? incoming.errorLogStats : {}),
            readerQueue: Array.isArray(incoming.readerQueue) ? incoming.readerQueue.slice(0, 60) : [],
            readerQueueMeta: (incoming.readerQueueMeta && typeof incoming.readerQueueMeta === 'object') ? incoming.readerQueueMeta : {}
          });
      if (!nextState.migrations || typeof nextState.migrations !== 'object') nextState.migrations = {};
      nextState.migrations.v7d = true;

      nextState.updatedAt = data.updated_at || nextState.updatedAt || new Date().toISOString();
      VV.state = nextState;
      sync._dirty = false;
      VV.saveState(true);
      if (typeof VV.applyTheme === 'function') VV.applyTheme(VV.state.theme);

      const remoteSummary = summarizePayload(VV.state);
      sync.cloudDiag = {
        exists: true,
        fetchedAt: new Date().toISOString(),
        updatedAt: data.updated_at || nextState.updatedAt,
        summary: remoteSummary,
        error: ''
      };
      const lang = typeof VV.getLang === 'function' ? VV.getLang() : 'fr';
      const langMastered = remoteSummary.byLang[lang] || 0;
      sync.setStatus('synced', `Restored ${langMastered} ${lang.toUpperCase()} mastered (${remoteSummary.tracked} tracked) \u00b7 ${formatClock(data.updated_at)}`);
      if (typeof sync.refreshActiveUI === 'function') sync.refreshActiveUI();
      VV.toast(`Device mirrored from Cloud (${remoteSummary.mastered} mastered, ${remoteSummary.tracked} tracked).`, 'success');
      if (isModalOpen()) sync.renderModal();
      return { ok: true, updatedAt: data.updated_at, summary: remoteSummary };
    } catch (err) {
      const msg = formatErr(err);
      console.error('[VV Force Pull Exception]', err);
      sync.setStatus('error', `Pull failed: ${msg}`);
      VV.toast(`Cloud pull failed: ${msg}`, 'error');
      if (isModalOpen()) sync.renderModal();
      return { ok: false, error: err };
    }
  };

  // Wrap syncNow so cloudDiag + modal stay in sync after every normal Smart Merge
  const origSyncNow = typeof sync.syncNow === 'function' ? sync.syncNow.bind(sync) : null;
  if (origSyncNow) {
    sync.syncNow = async function () {
      const res = await origSyncNow.apply(sync, arguments);
      sync._dirty = false;
      if (sync.user) {
        await sync.inspectCloud();
        if (isModalOpen()) sync.renderModal();
      }
      return res;
    };
  }

  // Wrap init to add TOKEN_REFRESHED, throttled focus auto-pull & pagehide dirty flush
  const origInit = typeof sync.init === 'function' ? sync.init.bind(sync) : null;
  if (origInit) {
    sync.init = async function () {
      const res = await origInit.apply(sync, arguments);
      if (!sync._v4ListenersAttached) {
        sync._v4ListenersAttached = true;

        const client = getClient();
        if (client && client.auth && typeof client.auth.onAuthStateChange === 'function') {
          client.auth.onAuthStateChange((event, session) => {
            if (event === 'TOKEN_REFRESHED' && session && session.user) {
              sync.user = session.user;
              if (sync._dirty && typeof sync.syncNow === 'function') {
                sync.syncNow({ silent: true });
              }
            }
          });
        }

        if (typeof window.addEventListener === 'function') {
          window.addEventListener('focus', () => {
            const now = Date.now();
            if (!sync.user || now - sync._lastFocusSyncAt < 20000) return;
            sync._lastFocusSyncAt = now;
            if (typeof sync.syncNow === 'function') sync.syncNow({ silent: true });
          });

          window.addEventListener('pagehide', () => {
            if (sync._dirty && sync.user && typeof sync.pushToCloud === 'function') {
              try { sync.pushToCloud({ silent: true }); } catch (_e) {}
            }
          });
        }
      }
      return res;
    };
  }

  // Upgrade signed-in Account modal with VakYatra V4 Diagnostics & PC-to-Mobile Mirror Controls
  const origRenderModal = typeof sync.renderModal === 'function' ? sync.renderModal.bind(sync) : null;
  sync.renderModal = function () {
    if (!sync.user) {
      return origRenderModal ? origRenderModal() : undefined;
    }
    const body = document.getElementById('modal-sync-body');
    if (!body) return;

    const uid = String(sync.user.id || '');
    const shortUid = uid ? `${uid.slice(0, 8)}\u2026${uid.slice(-4)}` : 'unknown';
    const loc = sync.getLocalSummary();
    const diag = sync.cloudDiag;
    const rem = diag && diag.summary ? diag.summary : null;
    const staleDiag = !diag || !diag.fetchedAt || (Date.now() - new Date(diag.fetchedAt).getTime() > 12000);

    const cloudHtml = rem
      ? `<div class="font-serif text-lg font-bold text-emerald-500">${rem.mastered.toLocaleString()} mastered</div>
         <div class="text-[11px] font-mono text-slate-400">${rem.tracked.toLocaleString()} tracked · FR ${rem.byLang.fr} / DE ${rem.byLang.de} / ES ${rem.byLang.es}</div>
         <div class="text-[10px] font-mono text-slate-400">Updated: ${VV.escapeHtml(formatClock(diag.updatedAt))}</div>`
      : `<div class="text-xs font-mono text-slate-400 py-1">${diag && diag.error ? 'Cloud read error' : 'Checking cloud backup...'}</div>`;

    const mismatchBanner = (rem && Math.abs(loc.mastered - rem.mastered) > 0)
      ? `<div class="rounded-xl border border-amber-500/35 bg-amber-500/10 px-3 py-2 text-[11px] text-amber-600 dark:text-amber-300">
           Difference detected: Device has <strong>${loc.mastered}</strong> mastered vs. Cloud <strong>${rem.mastered}</strong>. Use <strong>Sync Now</strong> to merge, or use the Mirror buttons below to force PC → Mobile.
         </div>`
      : '';

    const errorBanner = sync.lastError
      ? `<div class="rounded-xl border border-rose-500/40 bg-rose-500/10 px-3 py-2 text-[11px] font-mono text-rose-500 break-words">
           Last Sync Error: ${VV.escapeHtml(sync.lastError)}
         </div>`
      : '';

    body.innerHTML = `
      <div class="space-y-3.5 text-xs">
        <div class="rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-3 flex flex-wrap items-center justify-between gap-2">
          <div class="min-w-0">
            <div class="text-[10px] font-mono uppercase tracking-wider text-emerald-500 font-bold">Signed In · Cloud Sync V4</div>
            <div class="font-semibold text-sm truncate">${VV.escapeHtml(sync.user.email || 'Account')}</div>
          </div>
          <span title="${VV.escapeHtml(uid)}" class="px-2 py-1 rounded-lg bg-slate-900/10 dark:bg-slate-950/70 font-mono text-[10px] text-slate-500 dark:text-slate-300">UID: ${VV.escapeHtml(shortUid)}</span>
        </div>

        <div id="sync-diag-box" class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
          <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/60 p-3 space-y-0.5">
            <div class="text-[10px] font-mono uppercase tracking-wider text-slate-400">This Device</div>
            <div class="font-serif text-lg font-bold text-amber-500">${loc.mastered.toLocaleString()} mastered</div>
            <div class="text-[11px] font-mono text-slate-400">${loc.tracked.toLocaleString()} tracked · FR ${loc.byLang.fr} / DE ${loc.byLang.de} / ES ${loc.byLang.es}</div>
            <div class="text-[10px] font-mono text-slate-400">Streak ${loc.streak}d · ${loc.xp.toLocaleString()} XP</div>
          </div>
          <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/60 p-3 space-y-0.5">
            <div class="flex items-center justify-between">
              <span class="text-[10px] font-mono uppercase tracking-wider text-slate-400">Cloud Backup</span>
              <button type="button" id="sync-btn-refresh-diag" class="text-[10px] font-mono text-indigo-400 hover:underline">Refresh</button>
            </div>
            ${cloudHtml}
          </div>
        </div>

        ${mismatchBanner}
        ${errorBanner}

        <div id="sync-status-line" class="text-[11px] font-mono text-slate-500 dark:text-slate-400 px-1">
          ${VV.escapeHtml(sync.lastStatusText || 'Ready to sync across laptop and mobile.')}
        </div>

        <div class="space-y-2">
          <button type="button" id="sync-btn-now" class="w-full py-2.5 px-4 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400 transition">
            Sync Now (Smart Bidirectional Merge)
          </button>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
            <button type="button" id="sync-btn-force-push" class="py-2.5 px-3 rounded-xl text-xs font-bold border border-indigo-500/45 bg-indigo-500/10 text-indigo-500 dark:text-indigo-300 hover:bg-indigo-500/20 transition">
              Push This Device → Cloud
            </button>
            <button type="button" id="sync-btn-force-pull" class="py-2.5 px-3 rounded-xl text-xs font-bold border border-emerald-500/45 bg-emerald-500/10 text-emerald-600 dark:text-emerald-300 hover:bg-emerald-500/20 transition">
              Replace Device With Cloud
            </button>
          </div>
        </div>

        <div class="pt-3 border-t border-slate-200 dark:border-slate-800 flex flex-wrap items-center justify-between gap-2">
          <div class="flex items-center gap-2">
            <button type="button" id="sync-btn-export" class="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Export JSON</button>
            <label class="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition cursor-pointer">
              Import JSON
              <input id="sync-file-import" type="file" accept="application/json" class="hidden" />
            </label>
          </div>
          <button type="button" id="sync-btn-signout" class="px-3 py-1.5 rounded-lg text-rose-500 border border-rose-500/35 hover:bg-rose-500/10 transition font-semibold">Sign Out</button>
        </div>
      </div>`;

    const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
    bind('sync-btn-now', () => sync.syncNow({ manual: true }));
    bind('sync-btn-force-push', () => sync.forcePushToCloud());
    bind('sync-btn-force-pull', () => sync.forcePullFromCloud());
    bind('sync-btn-refresh-diag', async () => { await sync.inspectCloud(); sync.renderModal(); });
    bind('sync-btn-export', () => sync.exportJson && sync.exportJson());
    bind('sync-btn-signout', () => sync.signOut && sync.signOut());
    const imp = document.getElementById('sync-file-import');
    if (imp) imp.onchange = (e) => { const f = e.target.files && e.target.files[0]; if (f && sync.importJsonFile) sync.importJsonFile(f); };

    if (staleDiag && !sync._inspectingDiag) {
      sync._inspectingDiag = true;
      sync.inspectCloud().finally(() => {
        sync._inspectingDiag = false;
        if (isModalOpen()) sync.renderModal();
      });
    }
  };
})();
