#!/usr/bin/env python3
r"""
VerbaVia Batch 9A: Mastered Decay Reviews (FSRS-Lite), Leech Clinic & Personal Mnemonics
- Creates js/retention-engine.js:
    * FSRS-Lite expanding intervals (3d -> 7d -> 21d -> 60d -> 120d -> 180d) for Mastered cards.
    * Deterministic 1-7d staggered seeding for legacy mastered cards (no Day-1 overdue flood).
    * Automatic Leech tagging (lapses >= 3) + Typed-Recall Leech Clinic modal with accent bar & fuzzy match.
    * Personal Mnemonic Notes stored in VV.state.srs[id].memo (auto-synced via Supabase V4).
- Wires Maintenance & Leeches filters, live interval previews, and mnemonic editor into js/app-core.js.
- Adds #modal-leech-clinic + script tag to index.html and bumps sw.js to verbavia-20261228b9a.
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
RETENTION_JS = ROOT / "js" / "retention-engine.js"
CORE_PATH = ROOT / "js" / "app-core.js"
CSS_PATH = ROOT / "css" / "app.css"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261228b9a"


RETENTION_ENGINE_CODE = r'''/* VerbaVia Batch 9A: FSRS-Lite Mastered Decay Reviews, Leech Clinic & Personal Mnemonics */
(function () {
  const VV = (window.VV = window.VV || {});
  if (VV.retention && VV.retention._v9a) return;

  const DAY_MS = 86400000;
  const BASE_STEPS = [3, 7, 21, 60, 120, 180];
  const LEECH_THRESHOLD = 3;

  function canonId(id) {
    return typeof VV.canonicalCardId === 'function' ? VV.canonicalCardId(id) : String(id || '');
  }

  function ensureRecord(id) {
    const cid = canonId(id);
    if (!VV.state) VV.state = { srs: {} };
    if (!VV.state.srs || typeof VV.state.srs !== 'object') VV.state.srs = {};
    let rec = VV.state.srs[cid];
    if (!rec || typeof rec !== 'object') {
      const base = typeof VV.getCardRecord === 'function' ? VV.getCardRecord(cid) : { status: 'new', goodCount: 0, recoveryLeft: 0, reps: 0 };
      rec = Object.assign({ status: 'new', goodCount: 0, recoveryLeft: 0, reps: 0 }, base);
      VV.state.srs[cid] = rec;
    }
    return rec;
  }

  function hashOffsetDays(id) {
    const s = String(id || '');
    let h = 2166136261;
    for (let i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    // Deterministically stagger legacy mastered cards across 1..7 days so Day 1 is gentle & cross-device identical
    return (Math.abs(h) % 7) + 1;
  }

  function computeNextStep(rec, rating) {
    const curInt = Math.max(1, Number(rec && rec.intervalDays) || 3);
    const curEase = Math.min(2.8, Math.max(1.3, Number(rec && rec.ease) || 2.3));

    if (rating === 'again') {
      return { days: 1, ease: Math.max(1.3, +(curEase - 0.2).toFixed(2)), dropToRecovery: true };
    }
    if (rating === 'hard') {
      const days = Math.max(2, Math.min(90, Math.round(curInt * 0.7)));
      return { days, ease: Math.max(1.3, +(curEase - 0.15).toFixed(2)), dropToRecovery: false };
    }
    if (rating === 'good') {
      const nextStep = BASE_STEPS.find((d) => d > curInt);
      const scaled = Math.round(curInt * curEase);
      const days = nextStep ? Math.min(180, Math.max(nextStep, Math.min(scaled, nextStep + 14))) : Math.min(180, Math.max(curInt + 15, scaled));
      return { days, ease: Math.min(2.8, +(curEase + 0.05).toFixed(2)), dropToRecovery: false };
    }
    // 'best'
    const nextStep = BASE_STEPS.find((d) => d > curInt) || Math.round(curInt * curEase);
    const days = Math.min(180, Math.max(curInt + 4, Math.round(nextStep * 1.35)));
    return { days, ease: Math.min(2.8, +(curEase + 0.15).toFixed(2)), dropToRecovery: false };
  }

  function formatDaysShort(days) {
    const d = Math.max(0, Math.round(days));
    if (d <= 0) return 'Today';
    if (d < 30) return `${d}d`;
    const mo = +(d / 30).toFixed(1);
    return `${mo % 1 === 0 ? Math.round(mo) : mo}mo`;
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

  function normTyped(s) {
    return String(s || '').trim().toLowerCase().replace(/\u2019/g, "'").replace(/\s+/g, ' ');
  }

  function stripAccents(s) {
    return typeof VV.stripDiacritics === 'function'
      ? VV.stripDiacritics(s)
      : String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  }

  VV.retention = {
    _v9a: true,
    LEECH_THRESHOLD,
    _memoEditingId: null,

    seedLegacyMastered(nowMs) {
      const now = Number(nowMs) || Date.now();
      const srs = (VV.state && VV.state.srs) || {};
      let seeded = 0;
      Object.entries(srs).forEach(([id, rec]) => {
        if (!rec || typeof rec !== 'object') return;
        if (rec.status === 'mastered' && !rec.nextReviewAt) {
          const offsetDays = hashOffsetDays(id);
          rec.intervalDays = Math.max(3, Number(rec.intervalDays) || 3);
          rec.ease = Number(rec.ease) || 2.3;
          rec.nextReviewAt = new Date(now + offsetDays * DAY_MS).toISOString();
          seeded += 1;
        }
        if (Number(rec.lapses || 0) >= LEECH_THRESHOLD && rec.leech !== true && rec.leechCured !== true) {
          rec.leech = true;
        }
      });
      if (seeded > 0 && typeof VV.saveState === 'function') {
        VV.saveState(true);
      }
      return seeded;
    },

    initMasteredSchedule(id, nowMs) {
      const now = Number(nowMs) || Date.now();
      const rec = ensureRecord(id);
      rec.intervalDays = 3;
      rec.ease = Math.min(2.8, Math.max(1.8, Number(rec.ease) || 2.3));
      rec.lastReviewedAt = new Date(now).toISOString();
      rec.nextReviewAt = new Date(now + 3 * DAY_MS).toISOString();
      rec.leech = false;
      return rec;
    },

    isMaintenanceDue(rec, nowMs) {
      if (!rec || rec.status !== 'mastered') return false;
      if (!rec.nextReviewAt) return false;
      const t = Date.parse(rec.nextReviewAt);
      if (Number.isNaN(t)) return false;
      return t <= (Number(nowMs) || Date.now());
    },

    daysUntilReview(rec, nowMs) {
      if (!rec || rec.status !== 'mastered' || !rec.nextReviewAt) return null;
      const t = Date.parse(rec.nextReviewAt);
      if (Number.isNaN(t)) return null;
      const diff = t - (Number(nowMs) || Date.now());
      return diff <= 0 ? 0 : Math.ceil(diff / DAY_MS);
    },

    isLeech(rec) {
      return Boolean(rec && rec.leech === true);
    },

    recordLapse(id) {
      const rec = ensureRecord(id);
      rec.lapses = (Number(rec.lapses) || 0) + 1;
      if (rec.lapses >= LEECH_THRESHOLD) {
        rec.leech = true;
        rec.leechCured = false;
      }
      return rec;
    },

    previewIntervals(rec) {
      const h = computeNextStep(rec, 'hard');
      const g = computeNextStep(rec, 'good');
      const b = computeNextStep(rec, 'best');
      return {
        again: '2x Recovery',
        hard: `Keep · ${formatDaysShort(h.days)}`,
        good: `Next · ${formatDaysShort(g.days)}`,
        best: `Boost · ${formatDaysShort(b.days)}`
      };
    },

    formatMasteredBadge(rec, nowMs) {
      if (!rec || rec.status !== 'mastered') return '';
      const d = this.daysUntilReview(rec, nowMs);
      if (d === 0) {
        return '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-amber-500/20 text-amber-500 border border-amber-500/40 font-bold">MAINTENANCE DUE</span>';
      }
      if (typeof d === 'number' && d > 0) {
        return `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-emerald-500/15 text-emerald-400">MASTERED · ${formatDaysShort(d)}</span>`;
      }
      return '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-emerald-500/15 text-emerald-400">MASTERED</span>';
    },

    rateMasteredCard(id, rating, nowMs) {
      const now = Number(nowMs) || Date.now();
      const rec = ensureRecord(id);
      const step = computeNextStep(rec, rating);
      rec.reps = (Number(rec.reps) || 0) + 1;
      rec.lastReviewedAt = new Date(now).toISOString();
      rec.ease = step.ease;

      // Update daily review count + XP cleanly
      if (VV.state) {
        const today = typeof VV.todayISO === 'function' ? VV.todayISO() : new Date(now).toISOString().slice(0, 10);
        if (!VV.state.dailyReviews || typeof VV.state.dailyReviews !== 'object') VV.state.dailyReviews = {};
        VV.state.dailyReviews[today] = (Number(VV.state.dailyReviews[today]) || 0) + 1;
        VV.state.xp = (Number(VV.state.xp) || 0) + (rating === 'again' ? 2 : (rating === 'best' ? 12 : 8));
      }

      if (step.dropToRecovery) {
        rec.status = 'recovery';
        rec.recoveryLeft = 2;
        rec.intervalDays = 1;
        rec.nextReviewAt = null;
        this.recordLapse(id);
      } else {
        rec.status = 'mastered';
        rec.intervalDays = step.days;
        rec.nextReviewAt = new Date(now + step.days * DAY_MS).toISOString();
        rec.leech = false;
      }

      if (typeof VV.saveState === 'function') VV.saveState();
      return { record: rec, nextDays: step.days, dropped: step.dropToRecovery };
    },

    getMemo(id) {
      const rec = typeof VV.getCardRecord === 'function' ? VV.getCardRecord(id) : null;
      return String((rec && rec.memo) || '').trim();
    },

    setMemo(id, text) {
      const rec = ensureRecord(id);
      const clean = String(text || '').trim().slice(0, 220);
      if (clean) rec.memo = clean;
      else delete rec.memo;
      if (typeof VV.saveState === 'function') VV.saveState();
      return clean;
    },

    getLangRetentionCounts(lang, nowMs) {
      const now = Number(nowMs) || Date.now();
      const prefix = String(lang || 'fr').toLowerCase() + '-';
      const srs = (VV.state && VV.state.srs) || {};
      let maintenanceDue = 0;
      let leeches = 0;
      Object.entries(srs).forEach(([id, rec]) => {
        if (!id.toLowerCase().startsWith(prefix) || !rec || typeof rec !== 'object') return;
        if (this.isMaintenanceDue(rec, now)) maintenanceDue += 1;
        if (this.isLeech(rec)) leeches += 1;
      });
      return { maintenanceDue, leeches };
    },

    getDeckRetentionCounts(cards, nowMs) {
      const now = Number(nowMs) || Date.now();
      let maintenanceDue = 0;
      let leeches = 0;
      (cards || []).forEach((c) => {
        const rec = typeof VV.getCardRecord === 'function' ? VV.getCardRecord(c.id) : null;
        if (this.isMaintenanceDue(rec, now)) maintenanceDue += 1;
        if (this.isLeech(rec)) leeches += 1;
      });
      return { maintenanceDue, leeches };
    },

    renderCardMemoHtml(card) {
      if (!card) return '';
      const cid = canonId(card.id);
      const memo = this.getMemo(cid);
      const editing = this._memoEditingId === cid;

      if (editing) {
        return `
          <div id="fc-memo-box" data-no-flip="1" class="rounded-xl border border-sky-500/35 bg-sky-500/[0.06] px-3 py-2.5 space-y-2">
            <div class="text-[10px] font-mono uppercase tracking-widest text-sky-500 dark:text-sky-400 font-bold">My Mnemonic / Memory Hook</div>
            <input id="fc-memo-input" type="text" maxlength="220" value="${VV.escapeHtml(memo)}" placeholder="Add a personal cue, association, or false-friend warning..." class="w-full px-3 py-2 rounded-lg text-xs bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-700" />
            <div class="flex items-center justify-end gap-1.5">
              ${memo ? '<button type="button" id="fc-btn-memo-clear" class="px-2.5 py-1 rounded-lg text-[11px] text-rose-500 border border-rose-500/35 hover:bg-rose-500/10">Delete</button>' : ''}
              <button type="button" id="fc-btn-memo-cancel" class="px-2.5 py-1 rounded-lg text-[11px] border border-slate-300 dark:border-slate-700">Cancel</button>
              <button type="button" id="fc-btn-memo-save" class="px-3 py-1 rounded-lg text-[11px] font-bold bg-sky-500 text-slate-950 hover:bg-sky-400">Save Note</button>
            </div>
          </div>`;
      }

      if (memo) {
        return `
          <div id="fc-memo-box" data-no-flip="1" class="rounded-xl border border-sky-500/30 bg-sky-500/[0.06] px-3 py-2 flex items-start justify-between gap-2">
            <div class="space-y-0.5 min-w-0">
              <div class="text-[10px] font-mono uppercase tracking-widest text-sky-500 dark:text-sky-400 font-bold">My Mnemonic</div>
              <p class="text-xs text-slate-700 dark:text-slate-200 leading-relaxed break-words">${VV.escapeHtml(memo)}</p>
            </div>
            <button type="button" id="fc-btn-memo-edit" class="shrink-0 px-2 py-1 rounded-md text-[10px] font-mono border border-sky-500/35 text-sky-500 dark:text-sky-300 hover:bg-sky-500/15">Edit</button>
          </div>`;
      }

      return `
        <div id="fc-memo-box" data-no-flip="1" class="flex justify-end">
          <button type="button" id="fc-btn-memo-edit" class="px-2.5 py-1 rounded-lg text-[11px] font-mono text-sky-500 dark:text-sky-400 border border-dashed border-sky-500/40 hover:bg-sky-500/10 transition">+ Add personal mnemonic note</button>
        </div>`;
    },

    bindCardMemoUI(card, rerender) {
      if (!card) return;
      const cid = canonId(card.id);
      const editBtn = document.getElementById('fc-btn-memo-edit');
      if (editBtn) {
        editBtn.onclick = (e) => {
          if (e && e.stopPropagation) e.stopPropagation();
          this._memoEditingId = cid;
          rerender();
          const inp = document.getElementById('fc-memo-input');
          if (inp && typeof inp.focus === 'function') inp.focus();
        };
      }
      const inp = document.getElementById('fc-memo-input');
      if (inp) {
        inp.onkeydown = (e) => {
          if (e && e.stopPropagation) e.stopPropagation();
          if (e && e.key === 'Enter') {
            this.setMemo(cid, inp.value);
            this._memoEditingId = null;
            if (typeof VV.toast === 'function') VV.toast('Mnemonic note saved & queued for Cloud Sync.', 'success');
            rerender();
          } else if (e && e.key === 'Escape') {
            this._memoEditingId = null;
            rerender();
          }
        };
      }
      const saveBtn = document.getElementById('fc-btn-memo-save');
      if (saveBtn) {
        saveBtn.onclick = (e) => {
          if (e && e.stopPropagation) e.stopPropagation();
          const val = inp ? inp.value : '';
          this.setMemo(cid, val);
          this._memoEditingId = null;
          if (typeof VV.toast === 'function') VV.toast('Mnemonic note saved & queued for Cloud Sync.', 'success');
          rerender();
        };
      }
      const cancelBtn = document.getElementById('fc-btn-memo-cancel');
      if (cancelBtn) {
        cancelBtn.onclick = (e) => {
          if (e && e.stopPropagation) e.stopPropagation();
          this._memoEditingId = null;
          rerender();
        };
      }
      const clearBtn = document.getElementById('fc-btn-memo-clear');
      if (clearBtn) {
        clearBtn.onclick = (e) => {
          if (e && e.stopPropagation) e.stopPropagation();
          this.setMemo(cid, '');
          this._memoEditingId = null;
          if (typeof VV.toast === 'function') VV.toast('Mnemonic note deleted.', 'info');
          rerender();
        };
      }
    }
  };

  /* -------------------------------------------------------------------------
   * LEECH CLINIC (TYPED ACTIVE-RECALL DRILL TO CURE STUBBORN CARDS)
   * ------------------------------------------------------------------------- */
  VV.leechClinic = {
    queue: [],
    streaks: {},
    index: 0,
    typedVal: '',
    showHint: false,
    answered: false,
    lastStatus: '', // 'exact' | 'close' | 'wrong'
    curedCount: 0,

    accentChars(lang) {
      if (lang === 'de') return ['\u00e4', '\u00f6', '\u00fc', '\u00df', '\u00c4', '\u00d6', '\u00dc'];
      if (lang === 'es') return ['\u00e1', '\u00e9', '\u00ed', '\u00f3', '\u00fa', '\u00f1', '\u00fc'];
      return ['\u00e9', '\u00e8', '\u00ea', '\u00e0', '\u00e7', '\u00f9', '\u00f4', '\u00ee', '\u0153'];
    },

    gradeTyped(card, rawInput) {
      const user = normTyped(rawInput);
      const bare = normTyped(card.word);
      const withArt = card.article ? normTyped(card.article === "l'" ? `l'${card.word}` : `${card.article} ${card.word}`) : bare;

      if (!user) return 'wrong';
      if (user === bare || user === withArt) return 'exact';

      const userPlain = stripAccents(user);
      const barePlain = stripAccents(bare);
      const artPlain = stripAccents(withArt);
      if (userPlain === barePlain || userPlain === artPlain) return 'close';

      // Allow 1-character typo for words >= 5 chars
      if (bare.length >= 5 && (levenshtein(userPlain, barePlain) <= 1 || levenshtein(userPlain, artPlain) <= 1)) {
        return 'close';
      }
      return 'wrong';
    },

    async start(langOverride) {
      const lang = String(langOverride || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
      const srs = (VV.state && VV.state.srs) || {};
      const leechIds = Object.entries(srs)
        .filter(([id, rec]) => id.toLowerCase().startsWith(`${lang}-`) && VV.retention.isLeech(rec))
        .sort((a, b) => (Number(b[1].lapses) || 0) - (Number(a[1].lapses) || 0))
        .slice(0, 15)
        .map(([id]) => id);

      if (!leechIds.length) {
        if (typeof VV.toast === 'function') VV.toast('No leech cards right now! Cards enter the Clinic after 3+ lapses.', 'info');
        return;
      }

      const decks = new Set();
      leechIds.forEach((id) => {
        const parts = String(id).split('-');
        if (parts.length >= 2) decks.add(`${parts[0]}:${parts[1].toUpperCase()}`);
      });

      const loaded = await Promise.all(Array.from(decks).map((k) => { const [l, lv] = k.split(':'); return VV.loadDeck(l, lv); }));
      const byId = {};
      loaded.forEach((d) => (d.cards || []).forEach((c) => { byId[c.id] = c; }));

      this.queue = leechIds.map((id) => byId[id]).filter(Boolean);
      if (!this.queue.length) {
        if (typeof VV.toast === 'function') VV.toast('Could not load leech cards.', 'error');
        return;
      }

      this.streaks = {};
      this.index = 0;
      this.typedVal = '';
      this.showHint = false;
      this.answered = false;
      this.lastStatus = '';
      this.curedCount = 0;

      if (typeof VV.openModal === 'function') VV.openModal('modal-leech-clinic');
      this.render();
    },

    check() {
      const card = this.queue[this.index];
      if (!card || this.answered) return;
      const verdict = this.gradeTyped(card, this.typedVal);
      this.answered = true;
      this.lastStatus = verdict;

      const cid = canonId(card.id);
      if (verdict === 'exact' || verdict === 'close') {
        this.streaks[cid] = (this.streaks[cid] || 0) + 1;
        if (VV.sfx) VV.sfx.play('correct');
        if (this.streaks[cid] >= 2) {
          const rec = ensureRecord(cid);
          rec.leech = false;
          rec.leechCured = true;
          rec.recoveryLeft = 0;
          if (rec.status === 'recovery') rec.status = 'learning';
          if (VV.state) VV.state.xp = (Number(VV.state.xp) || 0) + 20;
          if (typeof VV.saveState === 'function') VV.saveState();
          this.curedCount += 1;
        }
      } else {
        this.streaks[cid] = 0;
        if (VV.sfx) VV.sfx.play('wrong');
      }
      this.render();
    },

    next() {
      const card = this.queue[this.index];
      if (!card) return;
      const cid = canonId(card.id);
      const isCured = (this.streaks[cid] || 0) >= 2;

      if (isCured) {
        this.queue.splice(this.index, 1);
      } else {
        // Re-queue 2 slots ahead so the user actively recalls it again to earn the 2nd streak
        this.queue.splice(this.index, 1);
        const targetPos = Math.min(this.queue.length, this.index + 2);
        this.queue.splice(targetPos, 0, card);
      }
      if (this.index >= this.queue.length) this.index = 0;
      this.typedVal = '';
      this.showHint = false;
      this.answered = false;
      this.lastStatus = '';
      this.render();
    },

    render() {
      const body = document.getElementById('modal-leech-clinic-body');
      if (!body) return;

      if (!this.queue.length) {
        body.innerHTML = `
          <div class="text-center py-6 space-y-3">
            <div class="text-xs font-mono uppercase tracking-widest text-emerald-500 font-bold">Leech Clinic Complete</div>
            <div class="font-serif text-3xl font-bold text-emerald-500">${this.curedCount} Cured</div>
            <p class="text-xs text-slate-500 dark:text-slate-400">Every stubborn word passed 2 consecutive typed recalls and earned +20 XP.</p>
            <button type="button" id="lc-btn-done" class="px-5 py-2.5 rounded-xl text-xs font-bold bg-amber-500 text-slate-950">Back to Study</button>
          </div>`;
        const done = document.getElementById('lc-btn-done');
        if (done) done.onclick = () => {
          if (typeof VV.closeModal === 'function') VV.closeModal('modal-leech-clinic');
          if (VV.currentView === 'flashcards' && VV.flashcardsApp) VV.flashcardsApp.open();
          else if (VV.currentView === 'home' && typeof VV.renderHome === 'function') VV.renderHome();
        };
        return;
      }

      const card = this.queue[this.index];
      const cid = canonId(card.id);
      const rec = typeof VV.getCardRecord === 'function' ? VV.getCardRecord(cid) : { lapses: 3 };
      const streak = this.streaks[cid] || 0;
      const memo = VV.retention.getMemo(cid);
      const hintText = card.word ? `${card.article ? card.article + ' ' : ''}${card.word[0]}${'_'.repeat(Math.max(1, card.word.length - 1))} (${card.word.length} letters)` : '';
      const accBtns = this.accentChars(card.lang).map((ch) =>
        `<button type="button" data-lc-accent="${VV.escapeHtml(ch)}" class="px-2.5 py-1 rounded-lg text-xs font-mono border border-slate-300 dark:border-slate-700 hover:border-amber-500">${VV.escapeHtml(ch)}</button>`
      ).join('');

      const verdictHtml = this.answered
        ? `<div class="rounded-xl border ${this.lastStatus === 'wrong' ? 'border-rose-500/40 bg-rose-500/10' : 'border-emerald-500/40 bg-emerald-500/10'} p-3.5 space-y-1.5 text-xs">
             <div class="font-bold ${this.lastStatus === 'wrong' ? 'text-rose-500' : 'text-emerald-500'}">
               ${this.lastStatus === 'exact' ? (streak >= 2 ? 'Cured! 2/2 exact recalls.' : 'Exact match! 1 more recall to cure.') : (this.lastStatus === 'close' ? `Accepted (watch accents/spelling) — ${streak}/2` : 'Not quite — study the answer and retry soon')}
             </div>
             <div class="font-serif text-lg font-bold">${card.article ? `<span class="text-amber-500 mr-1">${VV.escapeHtml(card.article)}</span>` : ''}${VV.escapeHtml(card.word)}</div>
             ${card.example ? `<p class="text-slate-700 dark:text-slate-200">${VV.highlightWordInExample ? VV.highlightWordInExample(card.example, card.word) : VV.escapeHtml(card.example)}</p>` : ''}
             ${card.exampleEn ? `<p class="italic text-slate-500 dark:text-slate-400">${VV.escapeHtml(card.exampleEn)}</p>` : ''}
           </div>`
        : '';

      body.innerHTML = `
        <div class="space-y-3.5">
          <div class="flex items-center justify-between text-xs font-mono text-slate-400">
            <span class="text-rose-400 font-bold">Leech Clinic · ${this.queue.length} remaining</span>
            <span>Streak: <strong class="text-emerald-400">${streak}/2</strong> · ${Number(rec.lapses || 3)} lapses</span>
          </div>
          <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/75 p-4 space-y-2">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[10px] font-mono uppercase tracking-widest text-amber-500 font-bold">Type the ${String(card.lang || 'fr').toUpperCase()} ${VV.escapeHtml(card.pos || 'word')}</span>
              <button type="button" id="lc-btn-hint" class="px-2 py-0.5 rounded text-[10px] font-mono border border-slate-300 dark:border-slate-700 hover:border-amber-500">${this.showHint ? 'Hide Hint' : 'Letter Hint'}</button>
            </div>
            <div class="font-serif text-xl sm:text-2xl font-bold text-amber-500">${VV.escapeHtml(card.meaning)}</div>
            ${this.showHint ? `<div class="font-mono text-xs text-indigo-400">${VV.escapeHtml(hintText)}</div>` : ''}
            ${memo ? `<div class="text-xs text-sky-400 pt-1 border-t border-slate-200/60 dark:border-slate-800"><strong>Your Note:</strong> ${VV.escapeHtml(memo)}</div>` : ''}
          </div>
          <div class="space-y-2">
            <input id="lc-type-input" type="text" value="${VV.escapeHtml(this.typedVal)}" ${this.answered ? 'disabled' : ''} placeholder="Type target word (article optional)..." class="w-full px-3.5 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700 text-sm" />
            <div class="flex flex-wrap gap-1.5">${accBtns}</div>
          </div>
          ${verdictHtml}
          <div class="flex items-center justify-between gap-2 pt-1">
            ${!this.answered
              ? `<button type="button" id="lc-btn-audio" class="px-3 py-2 rounded-xl text-xs border border-slate-300 dark:border-slate-700">Hear Audio</button>
                 <button type="button" id="lc-btn-check" ${this.typedVal.trim() ? '' : 'disabled'} class="px-5 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 disabled:opacity-40">Check Word</button>`
              : `<button type="button" id="lc-btn-audio" class="px-3 py-2 rounded-xl text-xs border border-slate-300 dark:border-slate-700">Play Audio</button>
                 <button type="button" id="lc-btn-next" class="px-5 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white">Next →</button>`}
          </div>
        </div>`;

      const inp = document.getElementById('lc-type-input');
      if (inp) {
        inp.oninput = () => {
          this.typedVal = inp.value;
          const ck = document.getElementById('lc-btn-check');
          if (ck) ck.disabled = !this.typedVal.trim();
        };
        inp.onkeydown = (e) => {
          if (e && e.stopPropagation) e.stopPropagation();
          if (e && e.key === 'Enter' && this.typedVal.trim() && !this.answered) this.check();
        };
        if (!this.answered && typeof inp.focus === 'function') inp.focus();
      }
      document.querySelectorAll('[data-lc-accent]').forEach((b) => {
        b.onclick = () => {
          this.typedVal = (this.typedVal || '') + b.dataset.lcAccent;
          this.render();
        };
      });
      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      bind('lc-btn-hint', () => { this.showHint = !this.showHint; this.render(); });
      bind('lc-btn-audio', () => { if (VV.tts) VV.tts.speak(card.article ? `${card.article} ${card.word}` : card.word, card.lang); });
      bind('lc-btn-check', () => this.check());
      bind('lc-btn-next', () => this.next());
    }
  };

  /* -------------------------------------------------------------------------
   * HOOK VV.rateCard & VV.finalizeCheckpoint (ZERO BREAKING CHANGES)
   * ------------------------------------------------------------------------- */
  if (typeof VV.rateCard === 'function' && !VV.rateCard._v9aWrapped) {
    const origRateCard = VV.rateCard;
    VV.rateCard = function (cardId, rating) {
      const res = origRateCard.apply(this, arguments);
      if (rating === 'again' && res && res.record) {
        VV.retention.recordLapse(cardId);
        if (typeof VV.saveState === 'function') VV.saveState();
      }
      return res;
    };
    VV.rateCard._v9aWrapped = true;
  }

  if (typeof VV.finalizeCheckpoint === 'function' && !VV.finalizeCheckpoint._v9aWrapped) {
    const origFinalize = VV.finalizeCheckpoint;
    VV.finalizeCheckpoint = function (passedIds, missedIds) {
      const out = origFinalize.apply(this, arguments);
      (passedIds || []).forEach((id) => VV.retention.initMasteredSchedule(id));
      (missedIds || []).forEach((id) => VV.retention.recordLapse(id));
      if (typeof VV.saveState === 'function') VV.saveState();
      return out;
    };
    VV.finalizeCheckpoint._v9aWrapped = true;
  }

  // Seed legacy mastered cards smoothly on boot
  VV.retention.seedLegacyMastered();
})();
'''


LEECH_MODAL_HTML = """  <!-- BATCH 9A: Leech Clinic Typed Active-Recall Modal -->
  <div id="modal-leech-clinic" class="hidden fixed inset-0 z-50 bg-slate-950/75 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="w-full max-w-lg rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-editorial-card shadow-2xl overflow-hidden">
      <div class="px-5 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between gap-2">
        <div>
          <h2 class="font-serif text-lg font-bold">Leech Clinic</h2>
          <p class="text-[11px] text-slate-500 dark:text-slate-400">Type each stubborn word twice in a row to lock it into memory.</p>
        </div>
        <button type="button" data-close-modal="modal-leech-clinic" class="px-2.5 py-1 rounded-lg text-sm text-slate-400 hover:text-amber-500">×</button>
      </div>
      <div id="modal-leech-clinic-body" class="p-5"></div>
    </div>
  </div>"""


def write_retention_engine():
    RETENTION_JS.write_text(RETENTION_ENGINE_CODE.lstrip(), encoding="utf-8", newline="\n")
    print(f"[OK] Wrote js/retention-engine.js ({RETENTION_JS.stat().st_size / 1024:.1f} KB)")


def patch_app_core():
    core = CORE_PATH.read_text(encoding="utf-8")

    # 1. Store _lastDeckCards & support 'maintenance' + 'leeches' filters in VV.flashcardsApp.open()
    if "this.filter === 'maintenance'" not in core:
        old_open = """      this.deckSource = deck.source;
      this.totalDeckCards = deck.cards.length;

      let list = deck.cards.slice();
      if (focusCardId) this.filter = 'all';

      if (this.filter === 'due') {
        list = list.filter((c) => { const st = VV.getCardRecord(c.id).status; return st !== 'mastered' && st !== 'pending'; });
      } else if (this.filter === 'pending') {
        list = list.filter((c) => VV.getCardRecord(c.id).status === 'pending');
      } else if (this.filter === 'recovery') {
        list = list.filter((c) => VV.getCardRecord(c.id).status === 'recovery');
      } else if (this.filter === 'mastered') {
        list = list.filter((c) => VV.getCardRecord(c.id).status === 'mastered');
      }

      if (!focusCardId) {
        const rank = { recovery: 0, learning: 1, new: 2, pending: 3, mastered: 4 };
        list.sort((a, b) => (rank[VV.getCardRecord(a.id).status] ?? 2) - (rank[VV.getCardRecord(b.id).status] ?? 2));
      }"""

        new_open = """      this.deckSource = deck.source;
      this.totalDeckCards = deck.cards.length;
      this._lastDeckCards = deck.cards;

      let list = deck.cards.slice();
      if (focusCardId) this.filter = 'all';

      if (this.filter === 'due') {
        list = list.filter((c) => { const st = VV.getCardRecord(c.id).status; return st !== 'mastered' && st !== 'pending'; });
      } else if (this.filter === 'maintenance') {
        list = list.filter((c) => VV.retention && VV.retention.isMaintenanceDue(VV.getCardRecord(c.id)));
      } else if (this.filter === 'leeches') {
        list = list.filter((c) => VV.retention && VV.retention.isLeech(VV.getCardRecord(c.id)));
      } else if (this.filter === 'pending') {
        list = list.filter((c) => VV.getCardRecord(c.id).status === 'pending');
      } else if (this.filter === 'recovery') {
        list = list.filter((c) => VV.getCardRecord(c.id).status === 'recovery');
      } else if (this.filter === 'mastered') {
        list = list.filter((c) => VV.getCardRecord(c.id).status === 'mastered');
      }

      if (!focusCardId) {
        if (this.filter === 'maintenance') {
          list.sort((a, b) => (Date.parse(VV.getCardRecord(a.id).nextReviewAt || 0) || 0) - (Date.parse(VV.getCardRecord(b.id).nextReviewAt || 0) || 0));
        } else if (this.filter === 'leeches') {
          list.sort((a, b) => (Number(VV.getCardRecord(b.id).lapses) || 0) - (Number(VV.getCardRecord(a.id).lapses) || 0));
        } else {
          const rank = { recovery: 0, learning: 1, new: 2, pending: 3, mastered: 4 };
          list.sort((a, b) => (rank[VV.getCardRecord(a.id).status] ?? 2) - (rank[VV.getCardRecord(b.id).status] ?? 2));
        }
      }"""
        if old_open not in core:
            raise RuntimeError("Could not locate filter block in VV.flashcardsApp.open()")
        core = core.replace(old_open, new_open, 1)

    # 2. Handle FSRS-Lite maintenance grading in VV.flashcardsApp.rate()
    if "VV.retention.rateMasteredCard" not in core:
        old_rate = """    rate(rating) {
      const card = this.currentCard();
      if (!card) return;
      const res = VV.rateCard(card.id, rating);
      if (!res) return;"""

        new_rate = """    rate(rating) {
      const card = this.currentCard();
      if (!card) return;

      const curRec = VV.getCardRecord(card.id);
      if (curRec.status === 'mastered' && VV.retention && typeof VV.retention.rateMasteredCard === 'function') {
        const mRes = VV.retention.rateMasteredCard(card.id, rating);
        if (mRes.dropped) {
          VV.toast('Forgotten mastered card moved to 2x Recovery.', 'warn');
        } else {
          VV.toast(`Maintenance logged — next review in ${mRes.nextDays}d.`, 'success');
        }
        if (this.filter === 'maintenance' || (this.filter === 'mastered' && mRes.dropped)) {
          this.queue.splice(this.index, 1);
        } else {
          this.index += 1;
        }
        if (this.queue.length > 0 && this.index < this.queue.length) {
          this.flipped = false;
          this.peekEn = false;
          this.render();
        } else {
          VV.toast('Maintenance review complete!', 'success');
          this.open();
        }
        return;
      }

      const res = VV.rateCard(card.id, rating);
      if (!res) return;"""
        if old_rate not in core:
            raise RuntimeError("Could not locate rate(rating) in VV.flashcardsApp")
        core = core.replace(old_rate, new_rate, 1)

    # 3. Add Maintenance & Leeches filter pills + Leech Clinic button in VV.flashcardsApp.render()
    if "id: 'maintenance'" not in core:
        old_fdefs = """      const filterDefs = [
        { id: 'due', label: 'Due' },
        { id: 'pending', label: 'Pending Quiz' },
        { id: 'recovery', label: '2x Recovery' },
        { id: 'mastered', label: 'Mastered' },
        { id: 'all', label: 'All' }
      ];"""

        new_fdefs = """      const retCounts = (VV.retention && typeof VV.retention.getDeckRetentionCounts === 'function')
        ? VV.retention.getDeckRetentionCounts(this._lastDeckCards || this.queue)
        : { maintenanceDue: 0, leeches: 0 };
      const filterDefs = [
        { id: 'due', label: 'Due' },
        { id: 'maintenance', label: retCounts.maintenanceDue ? `Maintenance (${retCounts.maintenanceDue})` : 'Maintenance' },
        { id: 'leeches', label: retCounts.leeches ? `Leeches (${retCounts.leeches})` : 'Leeches' },
        { id: 'pending', label: 'Pending Quiz' },
        { id: 'recovery', label: '2x Recovery' },
        { id: 'mastered', label: 'Mastered' },
        { id: 'all', label: 'All' }
      ];"""
        if old_fdefs not in core:
            raise RuntimeError("Could not locate filterDefs in VV.flashcardsApp.render()")
        core = core.replace(old_fdefs, new_fdefs, 1)

    # 4. Upgrade statusBadge (Mastered decay interval + Leech tag), Memo box & live interval previews on rating buttons
    if "renderCardMemoHtml" not in core:
        old_status = """          mastered: '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-emerald-500/15 text-emerald-400">MASTERED</span>'
        }[rec.status] || '';"""
        new_status = """          mastered: (VV.retention && VV.retention.formatMasteredBadge) ? VV.retention.formatMasteredBadge(rec) : '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-emerald-500/15 text-emerald-400">MASTERED</span>'
        }[rec.status] || '';
        const leechBadge = (VV.retention && VV.retention.isLeech(rec))
          ? `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-rose-500/20 text-rose-400 border border-rose-500/40 font-bold">LEECH (${Number(rec.lapses || 3)}x)</span>`
          : '';
        const memoBlock = (VV.retention && typeof VV.retention.renderCardMemoHtml === 'function')
          ? VV.retention.renderCardMemoHtml(card)
          : '';
        const rSub = (rec.status === 'mastered' && VV.retention && typeof VV.retention.previewIntervals === 'function')
          ? VV.retention.previewIntervals(rec)
          : { again: '2x Recovery', hard: 'Keep Learning', good: '3x → Quiz', best: '1x → Quiz' };"""
        if old_status not in core:
            raise RuntimeError("Could not locate statusBadge mastered entry in VV.flashcardsApp.render()")
        core = core.replace(old_status, new_status, 1)

        core = core.replace(
            "${statusBadge}\n                    ${frontGenderTag}",
            "${statusBadge}\n                    ${leechBadge}\n                    ${frontGenderTag}",
            1,
        )
        core = core.replace(
            "                  ${explBlock}\n                </div>",
            "                  ${explBlock}\n                  ${memoBlock}\n                </div>",
            1,
        )
        core = core.replace('<div class="text-[10px] opacity-80">2x Recovery</div>', '<div class="text-[10px] opacity-80">${rSub.again}</div>', 1)
        core = core.replace('<div class="text-[10px] opacity-80">Keep Learning</div>', '<div class="text-[10px] opacity-80">${rSub.hard}</div>', 1)
        core = core.replace('<div class="text-[10px] opacity-80">3x → Quiz</div>', '<div class="text-[10px] opacity-80">${rSub.good}</div>', 1)
        core = core.replace('<div class="text-[10px] opacity-80">1x → Quiz</div>', '<div class="text-[10px] opacity-80">${rSub.best}</div>', 1)

    # 5. Add Leech Clinic launch button in Flashcards header when leeches > 0 + bind memo & clinic in bindEvents()
    if "fc-btn-leech-clinic" not in core:
        old_cp_btn = """            <button type="button" id="fc-btn-checkpoint" class="px-3 py-1.5 rounded-lg text-xs font-bold border border-amber-500/45 bg-amber-500/10 text-amber-600 dark:text-amber-300 hover:bg-amber-500/20 transition">
              Quiz: ${cpCount}/${VV.CHECKPOINT_TARGET}
            </button>"""
        new_cp_btn = """            ${retCounts.leeches > 0 ? `<button type="button" id="fc-btn-leech-clinic" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-rose-500/45 bg-rose-500/10 text-rose-400 hover:bg-rose-500/20 transition">Clinic (${retCounts.leeches})</button>` : ''}
            <button type="button" id="fc-btn-checkpoint" class="px-3 py-1.5 rounded-lg text-xs font-bold border border-amber-500/45 bg-amber-500/10 text-amber-600 dark:text-amber-300 hover:bg-amber-500/20 transition">
              Quiz: ${cpCount}/${VV.CHECKPOINT_TARGET}
            </button>"""
        if old_cp_btn not in core:
            raise RuntimeError("Could not locate fc-btn-checkpoint in VV.flashcardsApp.render()")
        core = core.replace(old_cp_btn, new_cp_btn, 1)

        old_bind_cp = "bind('fc-btn-checkpoint', () => VV.checkpointApp.start());"
        new_bind_cp = (
            old_bind_cp + "\n"
            "      bind('fc-btn-leech-clinic', () => { if (VV.leechClinic) VV.leechClinic.start(VV.getLang()); });\n"
            "      if (VV.retention && typeof VV.retention.bindCardMemoUI === 'function') VV.retention.bindCardMemoUI(card, () => this.render());"
        )
        core = core.replace(old_bind_cp, new_bind_cp, 1)

    # 6. Add Maintenance Due & Leech Clinic quick-launch buttons to Home Daily Study Hub
    if "vv-btn-home-maint" not in core:
        old_hub_cp = "${cpCount > 0 ? `<button type=\"button\" id=\"vv-btn-home-cp\" class=\"px-3.5 py-2.5 rounded-xl text-xs font-bold border border-indigo-500/45 bg-indigo-500/10 text-indigo-400 hover:bg-indigo-500/20 transition whitespace-nowrap\">Sentence Quiz (${cpCount})</button>` : ''}"
        new_hub_cp = (
            old_hub_cp + "\n"
            "          ${(VV.retention && VV.retention.getLangRetentionCounts(lang).maintenanceDue > 0) ? `<button type=\"button\" id=\"vv-btn-home-maint\" class=\"px-3 py-2.5 rounded-xl text-xs font-bold border border-emerald-500/45 bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20 transition whitespace-nowrap\">Maintenance (${VV.retention.getLangRetentionCounts(lang).maintenanceDue})</button>` : ''}\n"
            "          ${(VV.retention && VV.retention.getLangRetentionCounts(lang).leeches > 0) ? `<button type=\"button\" id=\"vv-btn-home-leech\" class=\"px-3 py-2.5 rounded-xl text-xs font-bold border border-rose-500/45 bg-rose-500/10 text-rose-400 hover:bg-rose-500/20 transition whitespace-nowrap\">Leech Clinic (${VV.retention.getLangRetentionCounts(lang).leeches})</button>` : ''}"
        )
        if old_hub_cp not in core:
            raise RuntimeError("Could not locate vv-btn-home-cp in injectHomeBeginnerHub()")
        core = core.replace(old_hub_cp, new_hub_cp, 1)

        old_hub_bind = "const cpBtn = document.getElementById('vv-btn-home-cp');\n    if (cpBtn) cpBtn.onclick = () => { if (VV.checkpointApp) VV.checkpointApp.start(); };"
        new_hub_bind = (
            old_hub_bind + "\n\n"
            "    const mBtn = document.getElementById('vv-btn-home-maint');\n"
            "    if (mBtn) mBtn.onclick = () => { if (VV.flashcardsApp) VV.flashcardsApp.filter = 'maintenance'; if (VV.router) VV.router.navigate(`/${slug}/${level.toLowerCase()}`); };\n\n"
            "    const lBtn = document.getElementById('vv-btn-home-leech');\n"
            "    if (lBtn) lBtn.onclick = () => { if (VV.leechClinic) VV.leechClinic.start(lang); };"
        )
        if old_hub_bind not in core:
            raise RuntimeError("Could not locate vv-btn-home-cp listener in injectHomeBeginnerHub()")
        core = core.replace(old_hub_bind, new_hub_bind, 1)

    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Patched js/app-core.js (Maintenance & Leech filters, FSRS grading, Mnemonic UI & Home Hub)")


def wire_index_and_sw():
    html = INDEX_PATH.read_text(encoding="utf-8")

    # 1. Inject #modal-leech-clinic if missing
    if 'id="modal-leech-clinic"' not in html:
        if 'id="vv-mobile-dock"' in html:
            html = html.replace(
                "  <!-- BATCH 6: Mobile Safe-Area Bottom Navigation Dock -->",
                LEECH_MODAL_HTML + "\n\n  <!-- BATCH 6: Mobile Safe-Area Bottom Navigation Dock -->",
                1,
            )
        else:
            html = html.replace("</body>", LEECH_MODAL_HTML + "\n</body>", 1)

    # 2. Load /js/retention-engine.js right after /js/id-migration-v7d.js (or /js/state.js)
    if "retention-engine.js" not in html:
        tag = f'<script src="/js/retention-engine.js?v={CACHE_TAG}"></script>'
        if "id-migration-v7d.js" in html:
            html = re.sub(
                r'(<script\s+src="/js/id-migration-v7d\.js(?:\?v=[\w.-]+)?"></script>)',
                lambda m: m.group(1) + "\n  " + tag,
                html,
                count=1,
            )
        else:
            html = re.sub(
                r'(<script\s+src="/js/state\.js(?:\?v=[\w.-]+)?"></script>)',
                lambda m: m.group(1) + "\n  " + tag,
                html,
                count=1,
            )

    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_PATH.read_text(encoding="utf-8")
    if "/js/retention-engine.js" not in sw:
        sw = sw.replace(
            "'/js/state.js",
            f"'/js/retention-engine.js?v={CACHE_TAG}',\n  '/js/state.js",
            1,
        )
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Wired js/retention-engine.js & #modal-leech-clinic into index.html & sw.js ({CACHE_TAG})")


E2E_9A_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 9A QA FAILED: ' + m); };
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
      classList: { toggle: () => {}, add: () => {}, remove: () => {} },
      appendChild: () => {}, removeChild: () => {}, focus: () => {}
    };
  }
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/retention-engine.js');
require('C:/VerbaVia/js/data-vocab.js');
require('C:/VerbaVia/js/data-verbs.js');
require('C:/VerbaVia/js/verb-conjugator.js');
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;
const ret = VV.retention;

const NOW = Date.parse('2026-12-28T12:00:00Z');
const DAY = 86400000;

// 1. Legacy mastered cards stagger cleanly across 1..7 days (0 overdue flood on Day 1)
VV.state.srs = {};
for (let i = 1; i <= 20; i++) {
  VV.state.srs[`fr-a1-${String(i).padStart(4, '0')}`] = { status: 'mastered', goodCount: 3, reps: 4 };
}
const seeded = ret.seedLegacyMastered(NOW);
assert(seeded === 20, 'Expected 20 seeded legacy mastered cards, got ' + seeded);
const uniqueDays = new Set();
for (let i = 1; i <= 20; i++) {
  const rec = VV.state.srs[`fr-a1-${String(i).padStart(4, '0')}`];
  const d = ret.daysUntilReview(rec, NOW);
  assert(d >= 1 && d <= 7, 'Staggered offset out of 1..7d range: ' + d);
  uniqueDays.add(d);
}
assert(uniqueDays.size >= 4, 'Expected staggered distribution across multiple days');

// 2. FSRS-Lite progression: 3d -> 7d -> 21d -> 60d (Good), accelerated on Best, drops on Again
const rec1 = ret.initMasteredSchedule('fr-a1-0001', NOW);
assert(rec1.intervalDays === 3, 'Initial mastered interval must be 3d');
const rGood1 = ret.rateMasteredCard('fr-a1-0001', 'good', NOW + 3 * DAY);
assert(rGood1.record.status === 'mastered' && rGood1.nextDays >= 7, 'Expected >=7d after first Good, got ' + rGood1.nextDays);
const rGood2 = ret.rateMasteredCard('fr-a1-0001', 'good', NOW + 11 * DAY);
assert(rGood2.nextDays >= 21, 'Expected >=21d after second Good, got ' + rGood2.nextDays);
const rBest = ret.rateMasteredCard('fr-a1-0001', 'best', NOW + 35 * DAY);
assert(rBest.nextDays > rGood2.nextDays, 'Best should accelerate interval');
const rAgain = ret.rateMasteredCard('fr-a1-0001', 'again', NOW + 100 * DAY);
assert(rAgain.dropped === true && rAgain.record.status === 'recovery' && rAgain.record.lapses === 1, 'Again on mastered card must drop to 2x Recovery and log lapse');

// 3. Auto-leech at 3 lapses + Leech Clinic typed cure (2x consecutive recalls)
ret.recordLapse('fr-a1-0001'); // 2
ret.recordLapse('fr-a1-0001'); // 3 -> leech!
assert(ret.isLeech(VV.state.srs['fr-a1-0001']) === true, 'Card should become leech at 3 lapses');

const mockCard = { id: 'fr-a1-0001', lang: 'fr', level: 'A1', word: 'maison', pos: 'noun', gender: 'f', article: 'la', meaning: 'house', example: 'La maison est grande.', exampleEn: 'The house is big.', explanation: 'Fem noun.' };
assert(VV.leechClinic.gradeTyped(mockCard, 'maison') === 'exact', 'Exact match failed');
assert(VV.leechClinic.gradeTyped(mockCard, 'la maison') === 'exact', 'With-article match failed');
assert(VV.leechClinic.gradeTyped(mockCard, 'maizon') === 'close', '1-char typo tolerance failed');
assert(VV.leechClinic.gradeTyped(mockCard, 'chat') === 'wrong', 'Wrong answer should fail');

VV.leechClinic.queue = [mockCard];
VV.leechClinic.streaks = {};
VV.leechClinic.index = 0;
VV.leechClinic.curedCount = 0;
VV.leechClinic.typedVal = 'maison';
VV.leechClinic.answered = false;
VV.leechClinic.check();
assert(VV.leechClinic.streaks['fr-a1-0001'] === 1 && ret.isLeech(VV.state.srs['fr-a1-0001']) === true, '1 recall should not cure leech yet');
VV.leechClinic.answered = false;
VV.leechClinic.typedVal = 'la maison';
VV.leechClinic.check();
assert(VV.leechClinic.curedCount === 1 && ret.isLeech(VV.state.srs['fr-a1-0001']) === false, '2 consecutive recalls must cure leech');

// 4. Personal Mnemonic saves into VV.state.srs[id].memo and renders inside Flashcard back
ret.setMemo('fr-a1-0002', 'Think of masonry -> maison = house');
assert(ret.getMemo('fr-a1-0002').includes('masonry'), 'Memo did not persist in VV.state.srs');

// Force fr-a1-0002 overdue for Maintenance filter check
VV.state.srs['fr-a1-0002'].nextReviewAt = new Date(Date.now() - 2 * DAY).toISOString();
VV.state.srs['fr-a1-0003'].lapses = 4;
VV.state.srs['fr-a1-0003'].leech = true;

VV.flashcardsApp.queue = [{ id: 'fr-a1-0002', lang: 'fr', level: 'A1', word: 'maison', pos: 'noun', gender: 'f', article: 'la', meaning: 'house', example: 'La maison est grande.', exampleEn: 'The house is big.', explanation: 'Fem noun.' }];
VV.flashcardsApp._lastDeckCards = [
  VV.flashcardsApp.queue[0],
  { id: 'fr-a1-0003', lang: 'fr', level: 'A1', word: 'temps', pos: 'noun', gender: 'm', article: 'le', meaning: 'time', example: 'Le temps passe.', exampleEn: 'Time passes.' }
];
VV.flashcardsApp.index = 0;
VV.flashcardsApp.totalDeckCards = 800;
VV.flashcardsApp.flipped = true;
VV.flashcardsApp.render();
const fcHtml = rendered['view-flashcards'] || '';
assert(fcHtml.includes('id="fc-memo-box"') && fcHtml.includes('Think of masonry'), 'Mnemonic box not rendered on flashcard back');
assert(fcHtml.includes('MAINTENANCE DUE'), 'Overdue mastered badge missing');
assert(fcHtml.includes('Maintenance (1)') && fcHtml.includes('Leeches (1)'), 'Maintenance/Leeches filter pills missing counts');
assert(fcHtml.includes('fc-btn-leech-clinic'), 'Leech Clinic header button missing');

// 5. Home Daily Study Hub displays Maintenance & Leech Clinic quick buttons
VV.injectHomeBeginnerHub();
const hubHtml = homePrepended[homePrepended.length - 1].innerHTML;
assert(hubHtml.includes('vv-btn-home-maint') && hubHtml.includes('vv-btn-home-leech'), 'Home hub missing Maintenance / Leech Clinic quick buttons');

console.log('[PASS] Batch 9A QA PASSED: FSRS-Lite decay schedule, 1-7d legacy stagger, Leech Clinic 2x typed cure, Personal Mnemonics & Home Hub verified!');
process.exit(0);
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/retention-engine.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_9A_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 9A E2E failed:\n{ut.stderr}")


def main():
    write_retention_engine()
    patch_app_core()
    wire_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 9A COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()