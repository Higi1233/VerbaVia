/* VerbaVia - State, Exact DB Mastered Counting, SRS Reconciliation & Deferred Checkpoint */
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

  // Deduplicates legacy 3-digit IDs (fr-a1-001 -> fr-a1-0001) and drops orphan/out-of-range IDs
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
        const rNew = STATUS_RANK[rec.status] ?? 0;
        const rOld = STATUS_RANK[prev.status] ?? 0;
        if (rNew > rOld) {
          cleanSrs[key] = rec;
        } else if (rNew === rOld && Date.parse(rec.lastRated || 0) > Date.parse(prev.lastRated || 0)) {
          cleanSrs[key] = rec;
        }
      }
    });

    // Normalize checkpointPool IDs too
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

  /* State Persistence */
  function createDefaultState() {
    const today = VV.todayISO();
    return {
      lang: 'fr',
      levelByLang: { fr: 'A1', de: 'A1', es: 'A1' },
      theme: 'dark',
      prefs: {
        showIPA: true, showGender: true, maskArticles: false,
        immersionB1Plus: true, sfxEnabled: true, batchSize: 20, speechRate: 1.0
      },
      srs: {},
      checkpointCounter: 0,
      checkpointPool: [],
      verbStats: {
        attempted: 0, correct: 0,
        byLang: { fr: { attempted: 0, correct: 0 }, de: { attempted: 0, correct: 0 }, es: { attempted: 0, correct: 0 } },
        missed: {}
      },
      examHistory: [],
      bestExamScores: {},
      streak: { count: 1, lastActiveDate: today, daysActive: [today] },
      dailyReviews: {},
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
      verbStats: {
        ...base.verbStats, ...vs,
        byLang: {
          fr: { ...base.verbStats.byLang.fr, ...(vbl.fr || {}) },
          de: { ...base.verbStats.byLang.de, ...(vbl.de || {}) },
          es: { ...base.verbStats.byLang.es, ...(vbl.es || {}) }
        },
        missed: { ...(vs.missed || {}) }
      },
      examHistory: Array.isArray(saved.examHistory) ? saved.examHistory : [],
      bestExamScores: { ...(saved.bestExamScores || {}) },
      streak: { ...base.streak, ...(saved.streak || {}) },
      dailyReviews: { ...(saved.dailyReviews || {}) }
    };
  }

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
    VV.state.updatedAt = new Date().toISOString();
    try { localStorage.setItem(VV.STORAGE_KEY, JSON.stringify(VV.state)); } catch (_err) {}
    VV.updateHeaderBadges();
    VV.emit('stateChange', VV.state);
    if (!skipCloud && VV.sync && VV.sync.user) {
      clearTimeout(_cloudTimer);
      _cloudTimer = setTimeout(() => VV.sync.pushToCloud(true), 2500);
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
  VV.setLang = function (lang) { if (!VV.LANG_META[lang]) return; VV.state.lang = lang; VV.saveState(); VV.emit('langChange', lang); };
  VV.setLevel = function (level, lang) {
    const l = lang || VV.getLang();
    if (!VV.LANG_META[l].levels.includes(level)) return;
    VV.state.levelByLang[l] = level;
    VV.saveState();
    VV.emit('levelChange', { lang: l, level });
  };

  /* Deferred-Mastery SRS Engine */
  VV.getCardRecord = function (cardId) {
    const id = VV.canonicalCardId(cardId);
    if (VV.state.srs[id]) return VV.state.srs[id];
    return {
      status: 'new', goodCount: 0, againCount: 0, hardCount: 0,
      recoveryLeft: 0, streak: 0, seen: 0, lastRated: null
    };
  };

  VV.rateCard = function (rawCardId, rating) {
    const cardId = VV.canonicalCardId(rawCardId);
    if (!cardId || !['again', 'hard', 'good', 'best'].includes(rating)) return null;
    const rec = { ...VV.getCardRecord(cardId) };
    const prevStatus = rec.status;
    let newlyQueuedForCheckpoint = false;

    rec.seen = (rec.seen || 0) + 1;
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
        // Already mastered or already waiting for checkpoint: NEVER re-count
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
        // Already mastered or already queued: NEVER double-count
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
    VV.touchStreak(false);
    VV.saveState();

    if (VV.sfx) {
      if (newlyQueuedForCheckpoint) VV.sfx.play('queue');
      else if (rating === 'good') VV.sfx.play('good');
      else if (rating === 'hard') VV.sfx.play('hard');
      else if (rating === 'again') VV.sfx.play('again');
      else if (rating === 'best') VV.sfx.play('click');
    }

    return {
      cardId,
      record: rec,
      newlyQueuedForCheckpoint,
      checkpointCount: VV.getCheckpointCount((VV.parseCardId(cardId) || {}).lang || VV.getLang()),
      checkpointDue: VV.getCheckpointCount((VV.parseCardId(cardId) || {}).lang || VV.getLang()) >= VV.CHECKPOINT_TARGET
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
      rec.lastRated = now;
      VV.state.srs[id] = rec;
    });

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
    VV.clearExamDraft();
    VV.touchStreak(false);
    VV.saveState();
  };

  /* Deck Cache, Manifest & Exact Mastered Counts */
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

  // EXACT mastered count directly from loaded deck cards (or strictly validated manifest IDs)
  VV.getDeckCountsFast = function (lang, level, manifestTotal) {
    const l = String(lang).toLowerCase();
    const lvl = String(level).toUpperCase();
    const cacheKey = `${l}:${lvl}`;

    // If deck is loaded in memory, iterate the exact unique cards in the database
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
    setTimeout(() => { el.style.opacity = '0'; el.style.transition = 'opacity 0.25s ease'; setTimeout(() => el.remove(), 260); }, 3200);
  };

  VV.applyTheme = function (theme) {
    const t = theme === 'light' ? 'light' : 'dark';
    document.documentElement.classList.toggle('dark', t === 'dark');
    const icon = document.getElementById('theme-icon');
    if (icon) icon.textContent = t === 'dark' ? '\u2600' : '\u263e';
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', t === 'dark' ? '#0B0F19' : '#F8FAFC');
  };

  VV.toggleTheme = function () { VV.state.theme = VV.state.theme === 'dark' ? 'light' : 'dark'; VV.applyTheme(VV.state.theme); VV.saveState(); };

  VV.toggleSfx = function () {
    VV.state.prefs.sfxEnabled = VV.state.prefs.sfxEnabled === false;
    VV.saveState();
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
      if (VV.sync && VV.sync.user) {
        dot.className = 'w-2 h-2 rounded-full bg-emerald-400';
        lbl.textContent = 'Synced';
        if (syncBtn) syncBtn.className = 'shrink-0 whitespace-nowrap px-3 py-1.5 rounded-lg text-xs font-bold border border-emerald-500/45 bg-emerald-500/15 text-emerald-600 dark:text-emerald-300 hover:bg-emerald-500/25 transition flex items-center gap-1.5';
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

  /* Supabase Email OTP + Cloud Sync + JSON Backup */
  VV.sync = {
    client: null, user: null, pendingEmail: '',
    isConfigured() {
      return Boolean(
        VV.SUPABASE_CONFIG.url && VV.SUPABASE_CONFIG.anonKey &&
        !VV.SUPABASE_CONFIG.url.includes('YOUR-PROJECT') &&
        global.supabase && typeof global.supabase.createClient === 'function'
      );
    },
    async init() {
      if (!this.isConfigured()) return;
      try {
        this.client = global.supabase.createClient(VV.SUPABASE_CONFIG.url, VV.SUPABASE_CONFIG.anonKey);
        const { data } = await this.client.auth.getSession();
        if (data && data.session && data.session.user) { this.user = data.session.user; VV.updateHeaderBadges(); await this.pullFromCloud(true); }
        this.client.auth.onAuthStateChange((_evt, session) => { this.user = (session && session.user) || null; VV.updateHeaderBadges(); });
      } catch (_err) {}
    },
    async sendOtp(email) {
      if (!this.client) return VV.toast('Add SUPABASE_CONFIG first for Email OTP.', 'warn');
      const clean = String(email || '').trim();
      if (!clean.includes('@')) return VV.toast('Enter a valid email address.', 'warn');
      const { error } = await this.client.auth.signInWithOtp({ email: clean, options: { shouldCreateUser: true } });
      if (error) return VV.toast(error.message, 'error');
      this.pendingEmail = clean; VV.toast(`6-digit OTP sent to ${clean}.`, 'success'); this.renderModal();
    },
    async verifyOtp(token) {
      if (!this.client || !this.pendingEmail) return;
      const code = String(token || '').trim();
      if (code.length < 6) return VV.toast('Enter the 6-digit code.', 'warn');
      const { data, error } = await this.client.auth.verifyOtp({ email: this.pendingEmail, token: code, type: 'email' });
      if (error) return VV.toast(error.message, 'error');
      this.user = (data && data.user) || null; this.pendingEmail = '';
      VV.toast('Signed in with Supabase OTP.', 'success');
      await this.pullFromCloud(false); await this.pushToCloud(true); VV.updateHeaderBadges(); this.renderModal();
    },
    async signOut() {
      if (this.client) await this.client.auth.signOut();
      this.user = null; this.pendingEmail = ''; VV.updateHeaderBadges();
      VV.toast('Signed out. Local progress remains saved.', 'info'); this.renderModal();
    },
    async pushToCloud(silent = false) {
      if (!this.client || !this.user) return;
      const { error } = await this.client.from(VV.SUPABASE_CONFIG.table).upsert({ user_id: this.user.id, payload: VV.state, updated_at: new Date().toISOString() });
      if (error) { if (!silent) VV.toast(`Sync push failed: ${error.message}`, 'error'); }
      else if (!silent) VV.toast('Progress pushed to cloud.', 'success');
    },
    async pullFromCloud(silent = false) {
      if (!this.client || !this.user) return;
      const { data, error } = await this.client.from(VV.SUPABASE_CONFIG.table).select('payload, updated_at').eq('user_id', this.user.id).maybeSingle();
      if (error) { if (!silent) VV.toast('Sync pull failed: ' + error.message, 'error'); return; }
      if (data && data.payload) {
        const localEmpty = Object.keys(VV.state.srs || {}).length === 0 &&
          (VV.state.examHistory || []).length === 0 &&
          (((VV.state.verbStats && VV.state.verbStats.attempted) || 0) === 0);
        const remoteTs = Date.parse(data.payload.updatedAt || data.updated_at || 0) || 0;
        const localTs = Date.parse(VV.state.updatedAt || 0) || 0;
        if (localEmpty || remoteTs > localTs) {
          VV.state = mergeState(data.payload);
          VV.reconcileSrsDatabase(VV.ManifestCache);
          VV.applyTheme(VV.state.theme);
          VV.saveState(true);
          if (typeof VV.switchView === 'function') VV.switchView(VV.currentView || 'home', { skipPush: true });
          if (!silent) VV.toast('Restored progress from cloud.', 'success');
        } else if (!silent) {
          VV.toast('Local browser progress is already current.', 'info');
        }
      }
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
      let authBlock = '';
      if (this.user) {
        authBlock = `<div class="rounded-xl border border-emerald-500/35 bg-emerald-500/10 p-4 space-y-3"><div class="text-xs text-emerald-700 dark:text-emerald-300 font-semibold">Signed in as ${VV.escapeHtml(this.user.email)}</div><div class="flex flex-wrap gap-2"><button type="button" id="sync-btn-push" class="px-3 py-1.5 rounded-lg text-xs font-bold bg-emerald-600 text-white">Push Now</button><button type="button" id="sync-btn-pull" class="px-3 py-1.5 rounded-lg text-xs font-semibold border border-emerald-500/40">Pull Cloud</button><button type="button" id="sync-btn-signout" class="px-3 py-1.5 rounded-lg text-xs font-semibold text-rose-500 ml-auto">Sign Out</button></div></div>`;
      } else if (configured && this.pendingEmail) {
        authBlock = `<div class="rounded-xl border border-slate-200 dark:border-slate-700 p-4 space-y-3"><div class="text-xs font-semibold uppercase tracking-wider text-amber-500">Verify 6-Digit OTP</div><p class="text-xs text-slate-600 dark:text-slate-300">Code sent to <strong>${VV.escapeHtml(this.pendingEmail)}</strong></p><div class="flex gap-2"><input id="sync-otp-input" type="text" maxlength="8" placeholder="123456" class="flex-1 px-3 py-2 rounded-lg text-sm font-mono bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700" /><button type="button" id="sync-btn-verify" class="px-4 py-2 rounded-lg text-xs font-bold bg-amber-500 text-slate-950">Verify</button></div><button type="button" id="sync-btn-reset-email" class="text-[11px] text-slate-400 hover:underline">Change email</button></div>`;
      } else if (configured) {
        authBlock = `<div class="rounded-xl border border-slate-200 dark:border-slate-700 p-4 space-y-3"><div class="text-xs font-semibold uppercase tracking-wider text-amber-500">Supabase Email OTP</div><div class="flex gap-2"><input id="sync-email-input" type="email" placeholder="you@example.com" class="flex-1 px-3 py-2 rounded-lg text-sm bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700" /><button type="button" id="sync-btn-send" class="px-4 py-2 rounded-lg text-xs font-bold bg-indigo-600 text-white">Send Code</button></div></div>`;
      } else {
        authBlock = '<div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-900/60 p-4 text-xs text-slate-600 dark:text-slate-300 space-y-1.5"><div class="font-semibold text-slate-800 dark:text-slate-100">Local-First Mode Active</div><p>All verified mastery, 2x recovery queues, verb stats, and Canon Exam history auto-save locally. Add your Supabase URL and Anon Key in <code class="font-mono">js/state.js</code> anytime for OTP cloud sync.</p></div>';
      }
      body.innerHTML = `${authBlock}<div class="rounded-xl border border-slate-200 dark:border-slate-800 p-4 space-y-3"><div class="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">Manual JSON Backup</div><div class="flex flex-wrap items-center gap-2"><button type="button" id="sync-btn-export" class="px-3.5 py-2 rounded-lg text-xs font-bold bg-slate-900 text-white dark:bg-slate-100 dark:text-slate-950">Export .JSON</button><label class="px-3.5 py-2 rounded-lg text-xs font-semibold border border-slate-300 dark:border-slate-700 cursor-pointer">Import .JSON<input id="sync-file-import" type="file" accept="application/json,.json" class="hidden" /></label></div><p class="text-[11px] text-slate-500 dark:text-slate-400">${VV.LANG_META[VV.getLang()].name} mastered: <strong class="font-mono">${VV.getTotalMasteredAccurate(VV.getLang())}</strong> · FR ${VV.getTotalMasteredAccurate('fr')} / DE ${VV.getTotalMasteredAccurate('de')} / ES ${VV.getTotalMasteredAccurate('es')} · Tracked cards: <strong class="font-mono">${Object.keys(VV.state.srs).length}</strong></p></div>`;
      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      bind('sync-btn-send', () => this.sendOtp(document.getElementById('sync-email-input')?.value));
      bind('sync-btn-verify', () => this.verifyOtp(document.getElementById('sync-otp-input')?.value));
      bind('sync-btn-reset-email', () => { this.pendingEmail = ''; this.renderModal(); });
      bind('sync-btn-push', () => this.pushToCloud(false));
      bind('sync-btn-pull', () => this.pullFromCloud(false));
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