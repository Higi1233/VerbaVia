#!/usr/bin/env python3
r"""
VerbaVia Batch 10A: Mandatory Next-Day Error Log Gate (Day+1 -> Day+3 -> Graduation)
- Creates js/error-log-gate.js:
    * Logs cards rated Again/Hard or missed in Checkpoints into VV.state.errorLog at Day+1 (local date +1d).
    * Enforces a UI-locked modal (#modal-error-gate) on login, tab wake, cloud pull, and Flashcards open
      whenever any Error Log entries are due (dueDate <= local today).
    * Pass Day+1 -> advances to Day+3 (+3d, +10 XP).
    * Pass Day+3 -> graduates out of Error Log (+15 XP).
    * Fail Day+1 or Day+3 -> relapses to Day+1 (tomorrow) + queues mandatory 2x Recovery in VV.state.srs.
    * Synchronous zero-freeze UI powered by VV.clozeTraps + unlocked Inspector view when 0 cards are due.
- Patches js/app-core.js (Home Daily Hub & Flashcards Error Log button), index.html, and sw.js (20261228b10a).
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
GATE_JS = ROOT / "js" / "error-log-gate.js"
CORE_PATH = ROOT / "js" / "app-core.js"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261228b10a"


ERROR_LOG_GATE_CODE = r'''/* VerbaVia Batch 10A: Mandatory Next-Day Error Log Gate (Day+1 -> Day+3 -> Graduation) */
(function () {
  const VV = (window.VV = window.VV || {});
  if (VV.errorLogGate && VV.errorLogGate._v10a) return;

  function pad2(n) {
    return String(n).padStart(2, '0');
  }

  function localTodayISO(dateObj) {
    const d = dateObj instanceof Date ? dateObj : new Date();
    return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
  }

  function addLocalDays(isoStr, days) {
    const m = String(isoStr || '').match(/^(\d{4})-(\d{2})-(\d{2})$/);
    const base = m
      ? new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]))
      : new Date();
    base.setDate(base.getDate() + Number(days || 0));
    return localTodayISO(base);
  }

  function daysBetweenISO(fromISO, toISO) {
    const p = (s) => {
      const m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})$/);
      return m ? Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3])) : 0;
    };
    return Math.round((p(toISO) - p(fromISO)) / 86400000);
  }

  function canonId(id) {
    return typeof VV.canonicalCardId === 'function' ? VV.canonicalCardId(id) : String(id || '');
  }

  function shuffle(arr) {
    const a = (arr || []).slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      const t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  function ensureErrorLogState() {
    if (!VV.state) VV.state = {};
    if (!VV.state.errorLog || typeof VV.state.errorLog !== 'object') VV.state.errorLog = {};
    if (!VV.state.errorLogStats || typeof VV.state.errorLogStats !== 'object') {
      VV.state.errorLogStats = { graduated: 0, day1Passed: 0, relapses: 0 };
    }
    return { log: VV.state.errorLog, stats: VV.state.errorLogStats };
  }

  function parseCardMetaFromId(id) {
    const parts = String(id || '').split('-');
    return {
      lang: (parts[0] || 'fr').toLowerCase(),
      level: (parts[1] || 'a1').toUpperCase()
    };
  }

  VV.errorLogGate = {
    _v10a: true,
    _locked: false,
    _mode: 'inspector', // 'gate' | 'inspector' | 'done'
    _opening: false,
    _questions: [],
    _qIdx: 0,
    _picked: null,
    _answered: false,
    _lastOutcome: null, // { ok, title, detail, card, nextStage }
    _summary: { total: 0, passedDay1: 0, graduated: 0, relapsed: 0 },
    _vocabDictByLang: {},
    _masteredByLang: {},
    _todayOverride: null,

    todayISO(override) {
      return override || this._todayOverride || localTodayISO();
    },

    addLocalDays,

    isLocked() {
      return Boolean(this._locked && this.getDueEntries().length > 0);
    },

    logError(cardId, reason, todayOverride) {
      const cid = canonId(cardId);
      if (!cid) return null;
      const { log } = ensureErrorLogState();
      const today = this.todayISO(todayOverride);
      const dueDate = addLocalDays(today, 1);
      const meta = parseCardMetaFromId(cid);
      const prev = log[cid];

      log[cid] = {
        id: cid,
        lang: (prev && prev.lang) || meta.lang,
        level: (prev && prev.level) || meta.level,
        stage: 'day1',
        dueDate,
        failCount: (Number(prev && prev.failCount) || 0) + 1,
        lastReason: String(reason || 'again'),
        loggedAt: new Date().toISOString()
      };

      if (typeof VV.saveState === 'function') VV.saveState();
      return log[cid];
    },

    getActiveEntries(langFilter) {
      const { log } = ensureErrorLogState();
      const lf = langFilter ? String(langFilter).toLowerCase() : '';
      return Object.values(log).filter((e) => {
        if (!e || !e.id) return false;
        if (lf && String(e.lang || '').toLowerCase() !== lf) return false;
        return e.stage === 'day1' || e.stage === 'day3';
      });
    },

    getDueEntries(langFilter, todayOverride) {
      const today = this.todayISO(todayOverride);
      return this.getActiveEntries(langFilter)
        .filter((e) => e.dueDate && String(e.dueDate) <= today)
        .sort((a, b) => {
          // Day+1 urgent retests first, then Day+3, then highest failCount
          if (a.stage !== b.stage) return a.stage === 'day1' ? -1 : 1;
          if (a.dueDate !== b.dueDate) return String(a.dueDate).localeCompare(String(b.dueDate));
          return (Number(b.failCount) || 0) - (Number(a.failCount) || 0);
        });
    },

    getCounts(langFilter, todayOverride) {
      const today = this.todayISO(todayOverride);
      const { stats } = ensureErrorLogState();
      const active = this.getActiveEntries(langFilter);
      let due = 0, day1 = 0, day3 = 0;
      active.forEach((e) => {
        if (e.dueDate && String(e.dueDate) <= today) due += 1;
        if (e.stage === 'day1') day1 += 1;
        else if (e.stage === 'day3') day3 += 1;
      });
      return {
        due,
        totalActive: active.length,
        day1,
        day3,
        graduated: Number(stats.graduated || 0)
      };
    },

    buildQuestionForEntry(entry, card, sameLangPool, quizBank, masteredSet, vocabDict) {
      const lang = String((card && card.lang) || entry.lang || 'fr').toLowerCase();
      const cp = VV.checkpointApp;

      // 1. Prefer crisp Context Cloze using Batch 9G VV.clozeTraps (zero-lag 4 choices + beginner traps)
      if (card && cp && typeof cp.pickBestClozeCandidate === 'function' && VV.clozeTraps) {
        const cz = cp.pickBestClozeCandidate(card, quizBank || {}, masteredSet || new Set(), vocabDict || {});
        if (cz && cz.clozeSentence && cz.clozeAnswer && cz.clozeSentence !== '_______') {
          const trap = VV.clozeTraps.buildOptions(lang, card, cz.clozeAnswer, cz.forcedObjective || '', {
            masteredCards: [],
            sourceCards: sameLangPool || [],
            poolSample: sameLangPool || []
          });
          if (trap && Array.isArray(trap.options) && trap.options.length >= 2) {
            return {
              entry,
              card,
              lang,
              kind: 'cloze',
              objective: trap.objective,
              objectiveLabel: trap.objectiveLabel || 'Context Recall',
              clozeSentence: cz.clozeSentence,
              example: cz.tx,
              exampleEn: cz.en,
              answer: cz.clozeAnswer,
              options: trap.options
            };
          }
        }
      }

      // 2. Fallback: Direct Meaning -> Target Word Recall MCQ with same-POS / same-gender distractors
      const labelFor = (c) => (c.article ? `${c.article} ${c.word}` : c.word);
      const ans = card ? labelFor(card) : entry.id;
      const dists = [];
      const seen = new Set([String(ans).toLowerCase()]);
      const pool = shuffle(sameLangPool || []);

      const tryPool = (matchPos, matchGender) => {
        for (const cand of pool) {
          if (dists.length >= 3) break;
          if (!cand || cand.id === entry.id) continue;
          if (matchPos && card && card.pos && cand.pos !== card.pos) continue;
          if (matchGender && card && card.gender && cand.gender !== card.gender) continue;
          const lbl = labelFor(cand);
          if (!lbl || seen.has(lbl.toLowerCase())) continue;
          seen.add(lbl.toLowerCase());
          dists.push(lbl);
        }
      };
      tryPool(true, true);
      tryPool(true, false);
      tryPool(false, false);

      return {
        entry,
        card: card || { id: entry.id, lang, level: entry.level, word: entry.id, pos: '', meaning: 'Recall card', example: '', exampleEn: '' },
        lang,
        kind: 'meaning_mcq',
        objective: 'direct_recall',
        objectiveLabel: 'Direct Recall',
        clozeSentence: '',
        example: (card && card.example) || '',
        exampleEn: (card && card.exampleEn) || '',
        answer: ans,
        options: shuffle([ans, ...dists])
      };
    },

    async loadCardsAndBuildQuestions(dueEntries) {
      const decksToLoad = new Set();
      const langs = new Set();
      dueEntries.forEach((e) => {
        const l = String(e.lang || 'fr').toLowerCase();
        const lv = String(e.level || 'A1').toUpperCase();
        langs.add(l);
        decksToLoad.add(`${l}:${lv}`);
        decksToLoad.add(`${l}:A1`);
      });

      const deckList = Array.from(decksToLoad);
      const langList = Array.from(langs);

      const [loadedDecks, loadedBanks] = await Promise.all([
        Promise.all(deckList.map((k) => {
          const [l, lv] = k.split(':');
          return typeof VV.loadDeck === 'function' ? VV.loadDeck(l, lv).catch(() => ({ cards: [] })) : Promise.resolve({ cards: [] });
        })),
        Promise.all(langList.map((l) => {
          return (VV.checkpointApp && typeof VV.checkpointApp.loadQuizBank === 'function')
            ? VV.checkpointApp.loadQuizBank(l).catch(() => ({}))
            : Promise.resolve({});
        }))
      ]);

      const byId = {};
      const byLang = {};
      loadedDecks.forEach((d) => {
        (d && d.cards ? d.cards : []).forEach((c) => {
          if (!c || !c.id) return;
          byId[c.id] = c;
          if (!byLang[c.lang]) byLang[c.lang] = [];
          byLang[c.lang].push(c);
        });
      });

      const bankByLang = {};
      langList.forEach((l, i) => { bankByLang[l] = loadedBanks[i] || {}; });

      this._vocabDictByLang = {};
      this._masteredByLang = {};
      langList.forEach((l) => {
        if (VV.checkpointApp && typeof VV.checkpointApp.buildVocabAndMastered === 'function') {
          const res = VV.checkpointApp.buildVocabAndMastered(l, byLang[l] || []);
          this._masteredByLang[l] = res.masteredSet;
          this._vocabDictByLang[l] = res.vocabDict;
        } else {
          this._masteredByLang[l] = new Set();
          this._vocabDictByLang[l] = {};
        }
      });

      return dueEntries.map((entry) => {
        const card = byId[entry.id] || null;
        const l = String((card && card.lang) || entry.lang || 'fr').toLowerCase();
        return this.buildQuestionForEntry(
          entry,
          card,
          byLang[l] || [],
          bankByLang[l] || {},
          this._masteredByLang[l],
          this._vocabDictByLang[l]
        );
      });
    },

    async startMandatoryGate(todayOverride) {
      if (this._opening) return true;
      const due = this.getDueEntries(null, todayOverride);
      if (!due.length) {
        this._locked = false;
        return false;
      }

      this._opening = true;
      this._locked = true;
      this._mode = 'gate';
      this._qIdx = 0;
      this._picked = null;
      this._answered = false;
      this._lastOutcome = null;
      this._summary = { total: due.length, passedDay1: 0, graduated: 0, relapsed: 0 };

      if (typeof VV.openModal === 'function') VV.openModal('modal-error-gate');
      const body = document.getElementById('modal-error-gate-body');
      if (body) {
        body.innerHTML = `<div class="py-10 text-center text-xs font-mono text-amber-500">Loading ${due.length} mandatory Error Log retest${due.length === 1 ? '' : 's'}...</div>`;
      }
      this.syncHeaderLockUI();

      try {
        this._questions = await this.loadCardsAndBuildQuestions(due);
      } finally {
        this._opening = false;
      }

      this.render();
      return true;
    },

    enforceGate(todayOverride) {
      const due = this.getDueEntries(null, todayOverride);
      if (!due.length) {
        this._locked = false;
        return false;
      }
      // If modal is already open in active gate mode, keep it locked and visible
      const modal = typeof document !== 'undefined' && document.getElementById('modal-error-gate');
      const isHidden = !modal || !modal.classList || modal.classList.contains('hidden');
      if (this._locked && !isHidden && this._mode === 'gate') return true;
      this.startMandatoryGate(todayOverride);
      return true;
    },

    openInspector(langFilter) {
      // If ANY due items exist, immediately enforce the mandatory gate instead of showing an unlocked inspector
      if (this.getDueEntries().length > 0) {
        return this.startMandatoryGate();
      }
      this._locked = false;
      this._mode = 'inspector';
      this._inspectorLang = langFilter || '';
      if (typeof VV.openModal === 'function') VV.openModal('modal-error-gate');
      this.render();
      return false;
    },

    // Synchronous zero-freeze answer handler
    submitAnswer(choice, todayOverride) {
      if (this._mode !== 'gate' || this._answered) return null;
      const q = this._questions[this._qIdx];
      if (!q) return null;

      this._picked = choice;
      this._answered = true;

      const ok = String(choice || '').trim().toLowerCase() === String(q.answer || '').trim().toLowerCase();
      const today = this.todayISO(todayOverride);
      const { log, stats } = ensureErrorLogState();
      const cid = q.entry.id;
      const entry = log[cid] || q.entry;
      const prevStage = entry.stage || 'day1';

      if (ok) {
        if (prevStage === 'day1') {
          const nextDue = addLocalDays(today, 3);
          entry.stage = 'day3';
          entry.dueDate = nextDue;
          entry.lastTestedAt = new Date().toISOString();
          entry.passedDay1At = entry.lastTestedAt;
          log[cid] = entry;
          stats.day1Passed = (Number(stats.day1Passed) || 0) + 1;
          this._summary.passedDay1 += 1;
          if (VV.state) VV.state.xp = (Number(VV.state.xp) || 0) + 10;
          this._lastOutcome = {
            ok: true,
            nextStage: 'day3',
            title: 'Day+1 Cleared! Promoted to Day+3 Final Graduation',
            detail: `Scheduled for final verification in 3 days (${nextDue}) · +10 XP.`
          };
        } else {
          // Day+3 Final Graduation!
          delete log[cid];
          stats.graduated = (Number(stats.graduated) || 0) + 1;
          this._summary.graduated += 1;
          if (VV.state) VV.state.xp = (Number(VV.state.xp) || 0) + 15;
          this._lastOutcome = {
            ok: true,
            nextStage: 'graduated',
            title: 'Graduated from Error Log!',
            detail: 'Passed both Day+1 and Day+3 verification gates · +15 XP.'
          };
        }
        if (VV.sfx) VV.sfx.play(prevStage === 'day3' ? 'mastered' : 'correct');
      } else {
        // Relapse -> Reset to Day+1 (tomorrow) AND queue mandatory 2x Recovery
        const nextDue = addLocalDays(today, 1);
        entry.stage = 'day1';
        entry.dueDate = nextDue;
        entry.failCount = (Number(entry.failCount) || 0) + 1;
        entry.relapses = (Number(entry.relapses) || 0) + 1;
        entry.lastTestedAt = new Date().toISOString();
        log[cid] = entry;
        stats.relapses = (Number(stats.relapses) || 0) + 1;
        this._summary.relapsed += 1;

        if (!VV.state.srs || typeof VV.state.srs !== 'object') VV.state.srs = {};
        const rec = VV.state.srs[cid] || { status: 'recovery', goodCount: 0, recoveryLeft: 2, reps: 0 };
        rec.status = 'recovery';
        rec.recoveryLeft = 2;
        rec.nextReviewAt = null;
        VV.state.srs[cid] = rec;
        if (VV.retention && typeof VV.retention.recordLapse === 'function') {
          VV.retention.recordLapse(cid);
        }

        this._lastOutcome = {
          ok: false,
          nextStage: 'day1',
          title: `Relapsed — Reset to Day+1 (${nextDue}) & Queued 2x Recovery`,
          detail: 'This card has been pushed to your 2x Recovery queue today and scheduled for another Day+1 retest tomorrow.'
        };
        if (VV.sfx) VV.sfx.play('wrong');
      }

      // Immediately persist so refreshing mid-gate never loses cleared cards
      if (typeof VV.saveState === 'function') VV.saveState();
      // Unlock state flag as soon as all due cards have been resolved
      if (this.getDueEntries(null, todayOverride).length === 0) {
        this._locked = false;
      }

      this.render();
      return this._lastOutcome;
    },

    nextQuestion() {
      if (!this._answered) return;
      this._qIdx += 1;
      this._picked = null;
      this._answered = false;
      this._lastOutcome = null;
      if (this._qIdx >= this._questions.length) {
        this._mode = 'done';
        this._locked = this.getDueEntries().length > 0;
      }
      this.render();
    },

    syncHeaderLockUI() {
      const closeBtn = typeof document !== 'undefined' && document.getElementById('modal-error-gate-close');
      const titleEl = typeof document !== 'undefined' && document.getElementById('modal-error-gate-title');
      const subEl = typeof document !== 'undefined' && document.getElementById('modal-error-gate-sub');

      const locked = this.isLocked();
      if (closeBtn && closeBtn.classList) {
        closeBtn.classList.toggle('hidden', locked);
      }
      if (titleEl) {
        titleEl.textContent = locked
          ? 'Mandatory Error Log Retention Gate'
          : (this._mode === 'done' ? 'Retention Gate Cleared' : 'Error Log Schedule (Day+1 / Day+3)');
      }
      if (subEl) {
        subEl.textContent = locked
          ? 'Clear all due Day+1 and Day+3 retests to unlock flashcards and new decks.'
          : 'Missed cards enter Day+1 retest, advance to Day+3 graduation, and relapse into 2x Recovery on failure.';
      }
    },

    render() {
      this.syncHeaderLockUI();
      const body = typeof document !== 'undefined' && document.getElementById('modal-error-gate-body');
      if (!body) return;

      // 1. UNLOCKED INSPECTOR MODE
      if (this._mode === 'inspector') {
        const today = this.todayISO();
        const counts = this.getCounts();
        const entries = this.getActiveEntries().sort((a, b) => String(a.dueDate).localeCompare(String(b.dueDate)));

        const listHtml = entries.length
          ? `<div class="space-y-1.5 max-h-72 overflow-y-auto pr-1">${entries.map((e) => {
              const dLeft = daysBetweenISO(today, e.dueDate);
              const when = dLeft <= 0 ? 'Due now' : (dLeft === 1 ? 'Due tomorrow' : `Due in ${dLeft}d`);
              const stCls = e.stage === 'day3'
                ? 'bg-indigo-500/15 text-indigo-400 border-indigo-500/40'
                : 'bg-amber-500/15 text-amber-500 border-amber-500/40';
              return `
                <div class="flex items-center justify-between gap-2 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/60 px-3 py-2 text-xs">
                  <div class="flex items-center gap-2 min-w-0">
                    <span class="px-1.5 py-0.5 rounded bg-slate-200 dark:bg-slate-800 font-mono text-[10px] font-bold uppercase">${VV.escapeHtml(e.lang)} ${VV.escapeHtml(e.level)}</span>
                    <span class="font-mono text-slate-700 dark:text-slate-200 truncate">${VV.escapeHtml(e.id)}</span>
                    <span class="text-[10px] text-rose-400 font-mono">${Number(e.failCount || 1)}x</span>
                  </div>
                  <div class="flex items-center gap-1.5 shrink-0">
                    <span class="px-1.5 py-0.5 rounded border font-mono text-[10px] font-bold ${stCls}">${e.stage === 'day3' ? 'DAY+3' : 'DAY+1'}</span>
                    <span class="font-mono text-[10px] text-slate-400">${when}</span>
                  </div>
                </div>`;
            }).join('')}</div>`
          : '<div class="py-8 text-center text-xs text-slate-400">Your Error Log is completely clear. Cards rated <strong>Again</strong> / <strong>Hard</strong> or missed in Checkpoints will automatically queue here for next-day verification.</div>';

        body.innerHTML = `
          <div class="space-y-4">
            <div class="grid grid-cols-4 gap-2 text-center text-xs">
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">DUE TODAY</div><div class="font-bold text-emerald-500 mt-0.5">${counts.due}</div></div>
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">DAY+1</div><div class="font-bold text-amber-500 mt-0.5">${counts.day1}</div></div>
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">DAY+3</div><div class="font-bold text-indigo-400 mt-0.5">${counts.day3}</div></div>
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">GRADUATED</div><div class="font-bold text-emerald-500 mt-0.5">${counts.graduated}</div></div>
            </div>
            ${listHtml}
          </div>`;
        return;
      }

      // 2. GATE COMPLETE SCREEN
      if (this._mode === 'done') {
        const s = this._summary;
        body.innerHTML = `
          <div class="text-center py-4 space-y-4">
            <div class="text-[11px] font-mono uppercase tracking-widest text-emerald-500 font-bold">Mandatory Gate Unlocked</div>
            <div class="font-serif text-3xl font-bold text-emerald-500">${s.total} Retest${s.total === 1 ? '' : 's'} Cleared</div>
            <div class="grid grid-cols-3 gap-2 text-xs max-w-md mx-auto">
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">TO DAY+3</div><div class="font-bold text-indigo-400 mt-0.5">${s.passedDay1}</div></div>
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">GRADUATED</div><div class="font-bold text-emerald-500 mt-0.5">${s.graduated}</div></div>
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">RELAPSED (2x)</div><div class="font-bold text-rose-400 mt-0.5">${s.relapsed}</div></div>
            </div>
            <p class="text-xs text-slate-500 dark:text-slate-400">
              ${s.relapsed > 0 ? 'Relapsed cards have been reset to Day+1 (tomorrow) and placed in your 2x Recovery queue.' : 'Flawless clearance — your decks are unlocked for today!'}
            </p>
            <button type="button" id="eg-btn-unlock-done" class="px-5 py-2.5 rounded-xl text-xs font-bold bg-emerald-500 text-slate-950 hover:bg-emerald-400">Unlock Decks & Continue</button>
          </div>`;
        const btn = document.getElementById('eg-btn-unlock-done');
        if (btn) btn.onclick = () => {
          this._locked = false;
          if (typeof VV.closeModal === 'function') VV.closeModal('modal-error-gate', true);
          if (VV.currentView === 'flashcards' && VV.flashcardsApp) VV.flashcardsApp.open();
          else if (VV.currentView === 'home' && typeof VV.renderHome === 'function') VV.renderHome();
        };
        return;
      }

      // 3. ACTIVE MANDATORY GATE QUESTION (INSTANT ZERO-FREEZE UI)
      const q = this._questions[this._qIdx];
      if (!q) {
        this._mode = 'done';
        this._locked = false;
        return this.render();
      }

      const stageBadge = q.entry.stage === 'day3'
        ? '<span class="px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-400 border border-indigo-500/40 font-mono text-[10px] font-bold">DAY+3 FINAL GRADUATION</span>'
        : '<span class="px-2 py-0.5 rounded bg-amber-500/20 text-amber-500 border border-amber-500/40 font-mono text-[10px] font-bold">DAY+1 RETEST</span>';
      const langBadge = `<span class="px-2 py-0.5 rounded bg-slate-200 dark:bg-slate-800 font-mono text-[10px] font-bold uppercase">${VV.escapeHtml(q.lang)} ${VV.escapeHtml(q.entry.level)}</span>`;
      const failBadge = Number(q.entry.failCount || 1) >= 2
        ? `<span class="px-2 py-0.5 rounded bg-rose-500/15 text-rose-400 font-mono text-[10px] font-bold">${Number(q.entry.failCount)}x MISSED</span>`
        : '';

      const pct = Math.round(((this._qIdx + (this._answered ? 1 : 0)) / Math.max(1, this._questions.length)) * 100);
      let promptHtml = '';

      if (q.kind === 'cloze') {
        const renderedCloze = (VV.checkpointApp && typeof VV.checkpointApp.renderClozeWithTooltips === 'function')
          ? VV.checkpointApp.renderClozeWithTooltips(
              q.clozeSentence,
              q.lang,
              this._masteredByLang[q.lang],
              this._vocabDictByLang[q.lang],
              q.objective === 'article_gender' ? (q.card && q.card.word) : ''
            )
          : { html: VV.escapeHtml(q.clozeSentence), tooltipCount: 0 };

        promptHtml = `
          <div class="rounded-xl bg-slate-50 dark:bg-slate-950/75 border border-slate-200 dark:border-slate-800 p-4 space-y-2 overflow-visible">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span class="text-[10px] font-mono uppercase tracking-wider text-emerald-500 font-bold">${VV.escapeHtml(q.objectiveLabel)}</span>
              ${renderedCloze.tooltipCount > 0 ? '<span class="text-[10px] font-mono text-amber-500/90">Hover/tap dotted words for meanings</span>' : ''}
            </div>
            <p class="font-serif text-lg sm:text-xl font-bold leading-relaxed">${renderedCloze.html}</p>
            <p class="text-xs italic text-slate-500 dark:text-slate-400">${VV.escapeHtml(q.exampleEn)}</p>
          </div>`;
      } else {
        promptHtml = `
          <div class="rounded-xl bg-slate-50 dark:bg-slate-950/75 border border-slate-200 dark:border-slate-800 p-4 space-y-2">
            <span class="text-[10px] font-mono uppercase tracking-wider text-amber-500 font-bold">Select the matching ${q.lang.toUpperCase()} ${VV.escapeHtml((q.card && q.card.pos) || 'word')}</span>
            <p class="font-serif text-xl sm:text-2xl font-bold text-amber-500">${VV.escapeHtml((q.card && q.card.meaning) || '')}</p>
            ${q.exampleEn ? `<p class="text-xs italic text-slate-500 dark:text-slate-400">${VV.escapeHtml(q.exampleEn)}</p>` : ''}
          </div>`;
      }

      const optsHtml = `<div class="grid grid-cols-2 gap-2">${q.options.map((opt, oi) => {
        let cls = 'border-slate-200 dark:border-slate-700 hover:border-amber-500';
        if (this._answered) {
          if (opt.toLowerCase() === String(q.answer).toLowerCase()) cls = 'border-emerald-500 bg-emerald-500/15 text-emerald-500 font-bold';
          else if (opt === this._picked) cls = 'border-rose-500 bg-rose-500/15 text-rose-500';
          else cls = 'opacity-45 border-slate-200 dark:border-slate-800';
        }
        return `<button type="button" data-eg-opt="${VV.escapeHtml(opt)}" ${this._answered ? 'disabled' : ''} class="p-3 rounded-xl border text-center text-sm font-semibold transition ${cls}"><span class="hidden sm:inline text-[10px] font-mono opacity-55 mr-1.5">${oi + 1}.</span>${VV.escapeHtml(opt)}</button>`;
      }).join('')}</div>`;

      const out = this._lastOutcome;
      const cardLabel = q.card ? (q.card.article ? `${q.card.article} ${q.card.word}` : q.card.word) : '';
      const fbHtml = (this._answered && out)
        ? `<div class="rounded-xl border ${out.ok ? 'border-emerald-500/40 bg-emerald-500/10' : 'border-rose-500/40 bg-rose-500/10'} p-3.5 space-y-1.5 text-xs">
             <div class="font-bold ${out.ok ? 'text-emerald-500' : 'text-rose-500'}">${VV.escapeHtml(out.title)}</div>
             <p class="text-slate-600 dark:text-slate-300">${VV.escapeHtml(out.detail)}</p>
             <div class="pt-1 border-t border-slate-200/50 dark:border-slate-800 space-y-0.5">
               <div class="font-serif text-sm font-bold">${VV.escapeHtml(cardLabel)} <span class="font-sans text-xs font-normal text-slate-400">— ${VV.escapeHtml((q.card && q.card.meaning) || '')}</span></div>
               ${q.example ? `<p class="text-slate-700 dark:text-slate-200">${VV.highlightWordInExample ? VV.highlightWordInExample(q.example, q.card && q.card.word) : VV.escapeHtml(q.example)}</p>` : ''}
               ${(q.card && q.card.explanation) ? `<p class="text-[11px] text-amber-500/90">${VV.escapeHtml(q.card.explanation)}</p>` : ''}
             </div>
           </div>`
        : '';

      body.innerHTML = `
        <div class="space-y-3.5">
          <div class="space-y-1.5">
            <div class="flex flex-wrap items-center justify-between gap-2 text-xs font-mono">
              <div class="flex flex-wrap items-center gap-1.5">${stageBadge}${langBadge}${failBadge}</div>
              <span class="text-slate-400">Item <strong class="text-amber-500">${this._qIdx + 1}/${this._questions.length}</strong></span>
            </div>
            <div class="h-1.5 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
              <div class="h-full bg-gradient-to-r from-amber-500 to-emerald-500 transition-all duration-200" style="width:${pct}%"></div>
            </div>
          </div>

          ${promptHtml}
          ${optsHtml}
          ${fbHtml}

          <div class="flex items-center justify-between gap-2 pt-1">
            <div class="flex items-center gap-1.5">
              ${q.example || cardLabel ? '<button type="button" id="eg-btn-audio" class="px-3 py-2 rounded-xl text-xs border border-slate-300 dark:border-slate-700 hover:border-amber-500">Audio</button><button type="button" id="eg-btn-audio-slow" class="px-2.5 py-2 rounded-xl text-xs font-mono border border-slate-300 dark:border-slate-700 hover:border-indigo-500">0.75x</button>' : ''}
            </div>
            ${this._answered
              ? `<button type="button" id="eg-btn-next" class="px-5 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white hover:bg-indigo-500">${this._qIdx + 1 >= this._questions.length ? 'Finish & Unlock' : 'Next Retest \u2192'}</button>`
              : '<span class="text-[11px] font-mono text-slate-400">Select an answer (keys 1-4)</span>'}
          </div>
        </div>`;

      document.querySelectorAll('[data-eg-opt]').forEach((b) => {
        b.onclick = () => this.submitAnswer(b.dataset.egOpt);
      });
      const speakTarget = this._answered ? (q.example || cardLabel) : (q.kind === 'cloze' ? q.clozeSentence.replace(/_______/g, '...') : '');
      const aud = document.getElementById('eg-btn-audio');
      if (aud) aud.onclick = () => { if (VV.tts && speakTarget) VV.tts.speak(speakTarget, q.lang); };
      const audSlow = document.getElementById('eg-btn-audio-slow');
      if (audSlow) audSlow.onclick = () => { if (VV.speakSlow && speakTarget) VV.speakSlow(speakTarget, q.lang); };
      const nxt = document.getElementById('eg-btn-next');
      if (nxt) nxt.onclick = () => this.nextQuestion();
    }
  };

  /* -------------------------------------------------------------------------
   * HOOKS: LOGGING, UI LOCK GUARD, FLASHCARDS GATE, SYNC PULL & NEXT-DAY WAKE
   * ------------------------------------------------------------------------- */

  // 1. Hook VV.rateCard (Again & Hard enter Day+1 Error Log)
  if (typeof VV.rateCard === 'function' && !VV.rateCard._v10aWrapped) {
    const origRateCard = VV.rateCard;
    VV.rateCard = function (cardId, rating) {
      const res = origRateCard.apply(this, arguments);
      if (rating === 'again' || rating === 'hard') {
        VV.errorLogGate.logError(cardId, rating);
      }
      return res;
    };
    VV.rateCard._v10aWrapped = true;
  }

  // 2. Hook VV.retention.rateMasteredCard (Again & Hard on Mastered Maintenance also enter Day+1 Error Log)
  if (VV.retention && typeof VV.retention.rateMasteredCard === 'function' && !VV.retention.rateMasteredCard._v10aWrapped) {
    const origRateM = VV.retention.rateMasteredCard.bind(VV.retention);
    VV.retention.rateMasteredCard = function (id, rating, nowMs) {
      const res = origRateM(id, rating, nowMs);
      if (rating === 'again' || rating === 'hard') {
        VV.errorLogGate.logError(id, `maintenance_${rating}`);
      }
      return res;
    };
    VV.retention.rateMasteredCard._v10aWrapped = true;
  }

  // 3. Hook VV.finalizeCheckpoint (Missed checkpoint cards enter Day+1 Error Log)
  if (typeof VV.finalizeCheckpoint === 'function' && !VV.finalizeCheckpoint._v10aWrapped) {
    const origFin = VV.finalizeCheckpoint;
    VV.finalizeCheckpoint = function (passedIds, missedIds) {
      const out = origFin.apply(this, arguments);
      (missedIds || []).forEach((id) => VV.errorLogGate.logError(id, 'checkpoint_miss'));
      return out;
    };
    VV.finalizeCheckpoint._v10aWrapped = true;
  }

  // 4. Guard VV.closeModal so #modal-error-gate CANNOT be bypassed while locked
  if (typeof VV.closeModal === 'function' && !VV.closeModal._v10aWrapped) {
    const origClose = VV.closeModal;
    VV.closeModal = function (id, force) {
      if (id === 'modal-error-gate' && !force && VV.errorLogGate.isLocked()) {
        if (typeof VV.toast === 'function') VV.toast('Clear all due Error Log retests to unlock VerbaVia.', 'warn');
        return;
      }
      return origClose.apply(this, arguments);
    };
    VV.closeModal._v10aWrapped = true;
  }

  // 5. Block progression to Flashcards if any Error Log cards are due for retest
  if (VV.flashcardsApp && typeof VV.flashcardsApp.open === 'function' && !VV.flashcardsApp.open._v10aWrapped) {
    const origOpen = VV.flashcardsApp.open.bind(VV.flashcardsApp);
    VV.flashcardsApp.open = async function () {
      if (VV.errorLogGate.getDueEntries().length > 0) {
        VV.errorLogGate.enforceGate();
        return;
      }
      return origOpen.apply(this, arguments);
    };
    VV.flashcardsApp.open._v10aWrapped = true;
  }

  // 6. Re-check gate after cloud pulls
  if (VV.sync && !VV.sync._v10aHooked) {
    VV.sync._v10aHooked = true;
    ['syncNow', 'forcePullFromCloud'].forEach((fnName) => {
      if (typeof VV.sync[fnName] === 'function') {
        const orig = VV.sync[fnName].bind(VV.sync);
        VV.sync[fnName] = async function () {
          const out = await orig.apply(VV.sync, arguments);
          setTimeout(() => VV.errorLogGate.enforceGate(), 80);
          return out;
        };
      }
    });
  }

  // 7. Capture-phase keyboard handler: block Escape while locked & support 1-4 / Enter inside gate
  if (typeof window !== 'undefined' && window.addEventListener) {
    window.addEventListener('keydown', (e) => {
      const gate = VV.errorLogGate;
      const modal = typeof document !== 'undefined' && document.getElementById('modal-error-gate');
      const isOpen = modal && modal.classList && !modal.classList.contains('hidden');
      if (!isOpen) return;

      if (e.key === 'Escape' && gate.isLocked()) {
        e.preventDefault();
        e.stopImmediatePropagation();
        if (typeof VV.toast === 'function') VV.toast('Mandatory gate active — finish due retests to unlock.', 'warn');
        return;
      }

      if (gate._mode === 'gate') {
        const q = gate._questions[gate._qIdx];
        if (!q) return;
        if (!gate._answered && ['1', '2', '3', '4'].includes(e.key)) {
          const idx = Number(e.key) - 1;
          if (q.options[idx] !== undefined) {
            e.preventDefault();
            e.stopImmediatePropagation();
            gate.submitAnswer(q.options[idx]);
          }
        } else if (gate._answered && e.key === 'Enter') {
          e.preventDefault();
          e.stopImmediatePropagation();
          gate.nextQuestion();
        }
      }
    }, true);
  }

  // 8. Auto-enforce mandatory gate on next-day login AND overnight PWA tab wake
  if (typeof document !== 'undefined' && document.addEventListener) {
    document.addEventListener('DOMContentLoaded', () => {
      setTimeout(() => VV.errorLogGate.enforceGate(), 250);
    });
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible') {
        VV.errorLogGate.enforceGate();
      }
    });
  }
})();
'''


ERROR_GATE_MODAL_HTML = """  <!-- BATCH 10A: Mandatory Next-Day Error Log Retention Gate Modal (UI-Locked when Due) -->
  <div id="modal-error-gate" data-lockable="1" class="hidden fixed inset-0 z-50 bg-slate-950/85 backdrop-blur-sm flex items-center justify-center p-3 sm:p-4">
    <div class="w-full max-w-xl max-h-[90vh] flex flex-col rounded-2xl border border-amber-500/50 bg-white dark:bg-editorial-card shadow-2xl overflow-hidden">
      <div class="px-5 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between gap-2 shrink-0 bg-amber-500/[0.06]">
        <div class="min-w-0">
          <h2 id="modal-error-gate-title" class="font-serif text-lg font-bold truncate">Mandatory Error Log Retention Gate</h2>
          <p id="modal-error-gate-sub" class="text-[11px] text-slate-500 dark:text-slate-400 truncate">Clear all due Day+1 and Day+3 retests to unlock decks.</p>
        </div>
        <button type="button" id="modal-error-gate-close" data-close-modal="modal-error-gate" class="px-2.5 py-1 rounded-lg text-sm text-slate-400 hover:text-amber-500 shrink-0">×</button>
      </div>
      <div id="modal-error-gate-body" class="p-4 sm:p-5 overflow-y-auto flex-1"></div>
    </div>
  </div>"""


def write_gate_js():
    GATE_JS.write_text(ERROR_LOG_GATE_CODE.lstrip(), encoding="utf-8", newline="\n")
    print(f"[OK] Wrote js/error-log-gate.js ({GATE_JS.stat().st_size / 1024:.1f} KB)")


def patch_app_core():
    core = CORE_PATH.read_text(encoding="utf-8")

    # 1. Add Error Log Schedule / Gate quick button to Home Daily Study Hub
    if "vv-btn-home-errlog" not in core:
        old_cf_btn = """          <button type="button" id="vv-btn-home-confusables" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-rose-500/45 bg-rose-500/10 text-rose-500 dark:text-rose-300 hover:bg-rose-500/20 transition">
            Confusables Clinic${VV.unitsClinic ? ` (${VV.unitsClinic.getMasteredPairCount(lang)}/8)` : ''}
          </button>"""
        new_cf_btn = (
            old_cf_btn + "\n"
            """          <button type="button" id="vv-btn-home-errlog" class="px-3 py-1.5 rounded-xl text-xs font-bold border ${(VV.errorLogGate && VV.errorLogGate.getCounts().due > 0) ? 'border-rose-500 bg-rose-500 text-white animate-pulse' : 'border-amber-500/45 bg-amber-500/10 text-amber-500 dark:text-amber-300 hover:bg-amber-500/20'} transition">
            ${(VV.errorLogGate && VV.errorLogGate.getCounts().due > 0) ? `Mandatory Gate (${VV.errorLogGate.getCounts().due} Due)` : `Error Log (${VV.errorLogGate ? VV.errorLogGate.getCounts().totalActive : 0})`}
          </button>"""
        )
        if old_cf_btn not in core:
            raise RuntimeError("Could not locate vv-btn-home-confusables in js/app-core.js")
        core = core.replace(old_cf_btn, new_cf_btn, 1)

        old_cf_bind = "const cfBtn = document.getElementById('vv-btn-home-confusables');\n    if (cfBtn) cfBtn.onclick = () => { if (VV.unitsClinic) VV.unitsClinic.open('confusables', lang); };"
        new_cf_bind = (
            old_cf_bind + "\n\n"
            "    const egBtn = document.getElementById('vv-btn-home-errlog');\n"
            "    if (egBtn) egBtn.onclick = () => { if (VV.errorLogGate) VV.errorLogGate.openInspector(lang); };"
        )
        if old_cf_bind not in core:
            raise RuntimeError("Could not locate vv-btn-home-confusables listener in js/app-core.js")
        core = core.replace(old_cf_bind, new_cf_bind, 1)

    # 2. Add compact Error Log badge to Flashcards header
    if "fc-btn-errlog" not in core:
        old_units_btn = """            ${this.activeUnit ? `<button type="button" id="fc-btn-exit-unit" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-amber-500/60 bg-amber-500/15 text-amber-500 hover:bg-amber-500/25 transition">${VV.escapeHtml(this.activeUnit.title)} ×</button>` : '<button type="button" id="fc-btn-units" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-sky-500/45 bg-sky-500/10 text-sky-500 dark:text-sky-300 hover:bg-sky-500/20 transition">Units</button>'}"""
        new_units_btn = (
            """            ${(VV.errorLogGate && VV.errorLogGate.getCounts().totalActive > 0) ? `<button type="button" id="fc-btn-errlog" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-amber-500/45 bg-amber-500/10 text-amber-500 hover:bg-amber-500/20 transition">Errors (${VV.errorLogGate.getCounts().totalActive})</button>` : ''}\n"""
            + old_units_btn
        )
        if old_units_btn not in core:
            raise RuntimeError("Could not locate fc-btn-units in js/app-core.js")
        core = core.replace(old_units_btn, new_units_btn, 1)

        old_units_bind = "bind('fc-btn-units', () => { if (VV.unitsClinic) VV.unitsClinic.open('units', VV.getLang()); });"
        new_units_bind = (
            "bind('fc-btn-errlog', () => { if (VV.errorLogGate) VV.errorLogGate.openInspector(VV.getLang()); });\n"
            "      " + old_units_bind
        )
        if old_units_bind not in core:
            raise RuntimeError("Could not locate fc-btn-units binding in js/app-core.js")
        core = core.replace(old_units_bind, new_units_bind, 1)

    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Patched js/app-core.js (Home Daily Hub & Flashcards Error Log controls)")


def wire_index_and_sw():
    html = INDEX_PATH.read_text(encoding="utf-8")

    if 'id="modal-error-gate"' not in html:
        if 'id="modal-units-clinic"' in html:
            html = html.replace(
                "  <!-- BATCH 9E: Guided A1-A2 Thematic Units & Confusable Pairs Clinic Modal -->",
                ERROR_GATE_MODAL_HTML + "\n\n  <!-- BATCH 9E: Guided A1-A2 Thematic Units & Confusable Pairs Clinic Modal -->",
                1,
            )
        else:
            html = html.replace("</body>", ERROR_GATE_MODAL_HTML + "\n</body>", 1)

    # Load error-log-gate.js AFTER app-core.js & all other /js/*.js scripts so it cleanly wraps rateCard, closeModal, flashcardsApp.open, and sync
    if "error-log-gate.js" not in html:
        tag = f'<script src="/js/error-log-gate.js?v={CACHE_TAG}"></script>'
        matches = list(re.finditer(r'<script\s+src="/js/[^"]+"></script>', html))
        if not matches:
            raise RuntimeError("Could not locate /js/*.js script tags in index.html")
        last = matches[-1]
        html = html[: last.end()] + "\n  " + tag + html[last.end() :]

    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_PATH.read_text(encoding="utf-8")
    if "/js/error-log-gate.js" not in sw:
        sw = sw.replace(
            "'/js/cloze-traps.js",
            f"'/js/error-log-gate.js?v={CACHE_TAG}',\n  '/js/cloze-traps.js",
            1,
        )
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Wired js/error-log-gate.js & #modal-error-gate into index.html & sw.js ({CACHE_TAG})")


E2E_10A_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 10A QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;

const rendered = {};
const modalOpenState = { 'modal-error-gate': false };
const closeBtnClasses = new Set();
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
    if (id === 'modal-error-gate') {
      return {
        classList: {
          contains: (c) => c === 'hidden' ? !modalOpenState['modal-error-gate'] : false,
          add: (c) => { if (c === 'hidden') modalOpenState['modal-error-gate'] = false; },
          remove: (c) => { if (c === 'hidden') modalOpenState['modal-error-gate'] = true; },
          toggle: (c, v) => { if (c === 'hidden') modalOpenState['modal-error-gate'] = !v; }
        }
      };
    }
    if (id === 'modal-error-gate-close') {
      return {
        classList: {
          toggle: (c, v) => { if (v) closeBtnClasses.add(c); else closeBtnClasses.delete(c); }
        }
      };
    }
    return {
      set innerHTML(v) { rendered[id] = v; },
      get innerHTML() { return rendered[id] || ''; },
      textContent: '',
      dataset: {},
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
require('C:/VerbaVia/js/units-confusables.js');
require('C:/VerbaVia/js/shadowing-coach.js');
require('C:/VerbaVia/js/cloze-traps.js');
require('C:/VerbaVia/js/app-core.js');
require('C:/VerbaVia/js/error-log-gate.js');
const VV = global.VV;
const gate = VV.errorLogGate;

const frA1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/a1.json', 'utf8'));
VV.loadDeck = async () => ({ source: 'json', level: 'A1', cards: frA1 });
VV.checkpointApp.loadQuizBank = async () => ({});
VV.refreshResumeBanner = () => {};

const DAY0 = '2026-12-28';
const DAY1 = '2026-12-29';
const DAY4 = '2027-01-01'; // 3 days after DAY1

(async () => {
  // 1. Logging triggers: Again, Hard & Checkpoint miss -> Day+1; Good -> NOT logged
  gate._todayOverride = DAY0;
  VV.state.srs = {};
  VV.state.errorLog = {};
  VV.state.errorLogStats = { graduated: 0, day1Passed: 0, relapses: 0 };
  VV.state.xp = 100;

  VV.rateCard('fr-a1-0005', 'again');
  VV.rateCard('fr-a1-0006', 'hard');
  VV.rateCard('fr-a1-0007', 'good');
  VV.finalizeCheckpoint(['fr-a1-0008'], ['fr-a1-0009']);

  assert(VV.state.errorLog['fr-a1-0005'] && VV.state.errorLog['fr-a1-0005'].stage === 'day1' && VV.state.errorLog['fr-a1-0005'].dueDate === DAY1, 'Again did not log Day+1');
  assert(VV.state.errorLog['fr-a1-0006'] && VV.state.errorLog['fr-a1-0006'].stage === 'day1' && VV.state.errorLog['fr-a1-0006'].dueDate === DAY1, 'Hard did not log Day+1');
  assert(!VV.state.errorLog['fr-a1-0007'], 'Good rating must NOT enter Error Log');
  assert(VV.state.errorLog['fr-a1-0009'] && VV.state.errorLog['fr-a1-0009'].stage === 'day1', 'Checkpoint miss did not enter Error Log');
  assert(gate.getDueEntries(null, DAY0).length === 0, 'Nothing should be due on Day 0');
  assert(gate.enforceGate(DAY0) === false, 'Gate must NOT lock on Day 0');

  // 2. Next Day (DAY1): Mandatory gate triggers, blocks Flashcards & blocks closeModal!
  gate._todayOverride = DAY1;
  assert(gate.getDueEntries(null, DAY1).length === 3, 'Expected 3 due Error Log items on Day+1');

  // Attempting to open Flashcards while due items exist must trigger gate & NOT populate flashcards queue
  VV.flashcardsApp.queue = [];
  await VV.flashcardsApp.open();
  await new Promise((r) => setTimeout(r, 20));
  assert(VV.flashcardsApp.queue.length === 0, 'Flashcards progression was NOT blocked while Error Log gate was due!');
  assert(gate.isLocked() === true && modalOpenState['modal-error-gate'] === true, 'Mandatory gate modal did not lock open');
  assert(closeBtnClasses.has('hidden'), 'Close button X must be hidden while gate is locked');

  // Trying to dismiss modal while locked must fail
  VV.closeModal('modal-error-gate');
  assert(modalOpenState['modal-error-gate'] === true, 'closeModal bypassed locked Error Log gate!');

  // 3. Process all 3 Day+1 items: pass #1 (Day+1 -> Day+3), fail #2 (Relapse -> Day+1 tomorrow + 2x Recovery), pass #3 (Day+1 -> Day+3)
  assert(gate._questions.length === 3, 'Expected 3 built gate questions');
  const q0 = gate._questions[0];
  const q1 = gate._questions[1];
  const q2 = gate._questions[2];

  // Pass q0 -> Day+3 (DAY4) + 10 XP
  const out0 = gate.submitAnswer(q0.answer, DAY1);
  assert(out0.ok === true && out0.nextStage === 'day3', 'Day+1 pass did not promote to Day+3');
  assert(VV.state.errorLog[q0.entry.id].stage === 'day3' && VV.state.errorLog[q0.entry.id].dueDate === DAY4, 'Day+3 dueDate mismatch');
  gate.nextQuestion();

  // Fail q1 -> Relapse to Day+1 (2026-12-30) + mandatory 2x Recovery
  const wrongOpt = q1.options.find((o) => o.toLowerCase() !== String(q1.answer).toLowerCase()) || '__wrong__';
  const out1 = gate.submitAnswer(wrongOpt, DAY1);
  assert(out1.ok === false && out1.nextStage === 'day1', 'Day+1 fail did not relapse to Day+1');
  assert(VV.state.errorLog[q1.entry.id].dueDate === '2026-12-30', 'Relapsed card dueDate should be tomorrow (2026-12-30)');
  assert(VV.state.srs[q1.entry.id].status === 'recovery' && VV.state.srs[q1.entry.id].recoveryLeft === 2, 'Relapse did not queue 2x Recovery!');
  gate.nextQuestion();

  // Pass q2 -> Day+3 (DAY4) -> Gate unlocks!
  const out2 = gate.submitAnswer(q2.answer, DAY1);
  assert(out2.ok === true && out2.nextStage === 'day3', 'q2 Day+1 pass failed');
  assert(gate.isLocked() === false, 'Gate should unlock once all Day+1 items are cleared');
  gate.nextQuestion();
  assert(gate._mode === 'done', 'Gate should enter done summary screen');
  VV.closeModal('modal-error-gate');
  assert(modalOpenState['modal-error-gate'] === false, 'Modal should close cleanly once unlocked');

  // 4. Jump to DAY4 (Day+3 Graduation): Pass q0 -> Graduated (+15 XP), Fail q2 -> Relapse to Day+1 + 2x Recovery!
  gate._todayOverride = DAY4;
  // Clear q1's earlier relapse date so we test strictly the 2 Day+3 items on DAY4
  VV.state.errorLog[q1.entry.id].dueDate = '2027-01-10';
  await gate.startMandatoryGate(DAY4);
  assert(gate._questions.length === 2, 'Expected 2 Day+3 final graduation items on DAY4, got ' + gate._questions.length);

  const xpBeforeGrad = Number(VV.state.xp);
  const gq0 = gate._questions[0];
  const gOut0 = gate.submitAnswer(gq0.answer, DAY4);
  assert(gOut0.ok === true && gOut0.nextStage === 'graduated', 'Day+3 pass did not graduate card');
  assert(!VV.state.errorLog[gq0.entry.id], 'Graduated card should be removed from active errorLog');
  assert(VV.state.errorLogStats.graduated === 1 && VV.state.xp === xpBeforeGrad + 15, 'Graduation counter or +15 XP failed');
  gate.nextQuestion();

  const gq1 = gate._questions[1];
  const gOut1 = gate.submitAnswer('__wrong__', DAY4);
  assert(gOut1.ok === false && VV.state.errorLog[gq1.entry.id].stage === 'day1' && VV.state.errorLog[gq1.entry.id].dueDate === '2027-01-02', 'Day+3 relapse did not reset to Day+1');
  assert(VV.state.srs[gq1.entry.id].status === 'recovery' && VV.state.srs[gq1.entry.id].recoveryLeft === 2, 'Day+3 relapse did not queue 2x Recovery');

  // 5. Home Hub displays Error Log / Mandatory Gate control
  VV.injectHomeBeginnerHub();
  const hubHtml = homePrepended[homePrepended.length - 1].innerHTML;
  assert(hubHtml.includes('vv-btn-home-errlog'), 'Home Hub missing Error Log button');

  console.log('[PASS] Batch 10A QA PASSED: Again/Hard/Checkpoint logging, Next-Day UI-locked gate, Day+1 -> Day+3 -> Graduation (+15 XP), Relapse -> 2x Recovery & Home Hub verified!');
  process.exit(0);
})().catch((e) => { console.error(e); process.exit(1); });
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/retention-engine.js", "js/cloze-traps.js", "js/error-log-gate.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_10A_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 10A E2E failed:\n{ut.stderr}")


def main():
    write_gate_js()
    patch_app_core()
    wire_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 10A COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()