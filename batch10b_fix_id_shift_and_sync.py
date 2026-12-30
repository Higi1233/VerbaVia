#!/usr/bin/env python3
r"""
VerbaVia Batch 10B: Stop Repeated v7d ID Shifting & Preserve Batch 9A-10A State Across Reloads/Cloud Sync
1. Defuses js/id-migration-v7d.js into a permanent no-op marker (migrations.v7d = true) so mastered
   card IDs are NEVER shifted onto other cards again (also removes 440 KB of dead migration map).
2. Moves Batch 10A retention gate storage to dedicated VV.state.errorLogGate (resolving the Array vs.
   Object collision with legacy VV.state.errorLog = []) and marks graduated items with tombstones.
3. Updates js/state.js (pickBetterCardRecord, createDefaultState, mergeState, isStateEmpty,
   progressFingerprint, mergeFullStates, forcePullFromCloud) to preserve migrations and all
   Batch 9A-10A fields across local reloads and Supabase bidirectional merges.
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
MIG_JS = ROOT / "js" / "id-migration-v7d.js"
STATE_JS = ROOT / "js" / "state.js"
GATE_JS = ROOT / "js" / "error-log-gate.js"
INDEX_HTML = ROOT / "index.html"
SW_JS = ROOT / "sw.js"
CACHE_TAG = "20261230b10b"


SAFE_MIGRATION_STUB = r'''/* VerbaVia Batch 10B: Completed v7d Migration Guard (Permanent No-Op — Prevents Double ID Remapping) */
(function () {
  const VV = (window.VV = window.VV || {});
  VV.ID_MIGRATION_V7D = {};

  VV.applyV7dMigration = function (stateObj) {
    if (!stateObj || typeof stateObj !== 'object') return 0;
    if (!stateObj.migrations || typeof stateObj.migrations !== 'object') stateObj.migrations = {};
    stateObj.migrations.v7d = true;
    return 0;
  };

  if (VV.state) {
    if (!VV.state.migrations || typeof VV.state.migrations !== 'object') VV.state.migrations = {};
    VV.state.migrations.v7d = true;
  }
})();
'''


def patch_migration_stub():
    MIG_JS.write_text(SAFE_MIGRATION_STUB.lstrip(), encoding="utf-8", newline="\n")
    print(f"[OK] Replaced js/id-migration-v7d.js with permanent no-op guard ({MIG_JS.stat().st_size} bytes)")


def patch_error_log_gate_js():
    txt = GATE_JS.read_text(encoding="utf-8")

    old_ensure = """  function ensureErrorLogState() {
    if (!VV.state) VV.state = {};
    if (!VV.state.errorLog || typeof VV.state.errorLog !== 'object') VV.state.errorLog = {};
    if (!VV.state.errorLogStats || typeof VV.state.errorLogStats !== 'object') {
      VV.state.errorLogStats = { graduated: 0, day1Passed: 0, relapses: 0 };
    }
    return { log: VV.state.errorLog, stats: VV.state.errorLogStats };
  }"""

    new_ensure = """  function ensureErrorLogState() {
    if (!VV.state) VV.state = {};
    if (!VV.state.errorLogGate || typeof VV.state.errorLogGate !== 'object' || Array.isArray(VV.state.errorLogGate)) {
      VV.state.errorLogGate = {};
    }
    // One-time rescue if pre-10B entries were stored as a plain object on VV.state.errorLog
    if (VV.state.errorLog && typeof VV.state.errorLog === 'object' && !Array.isArray(VV.state.errorLog)) {
      Object.entries(VV.state.errorLog).forEach(([k, v]) => {
        if (v && typeof v === 'object' && v.stage && !VV.state.errorLogGate[k]) {
          VV.state.errorLogGate[k] = v;
        }
      });
      VV.state.errorLog = [];
    }
    if (!VV.state.errorLogStats || typeof VV.state.errorLogStats !== 'object') {
      VV.state.errorLogStats = { graduated: 0, day1Passed: 0, relapses: 0 };
    }
    return { log: VV.state.errorLogGate, stats: VV.state.errorLogStats };
  }"""

    if "VV.state.errorLogGate" not in txt:
        if old_ensure not in txt:
            raise RuntimeError("Could not locate ensureErrorLogState() in js/error-log-gate.js")
        txt = txt.replace(old_ensure, new_ensure, 1)

    # Record a graduated tombstone instead of deleting the key so cloud merge never resurrects a graduated card
    old_grad = """          // Day+3 Final Graduation!
          delete log[cid];
          stats.graduated = (Number(stats.graduated) || 0) + 1;"""

    new_grad = """          // Day+3 Final Graduation (keep tombstone timestamp so cloud sync never resurrects it)
          const gradTs = new Date().toISOString();
          entry.stage = 'graduated';
          entry.dueDate = null;
          entry.graduatedAt = gradTs;
          entry.lastTestedAt = gradTs;
          log[cid] = entry;
          stats.graduated = (Number(stats.graduated) || 0) + 1;"""

    if "entry.stage = 'graduated';" not in txt:
        if old_grad not in txt:
            raise RuntimeError("Could not locate Day+3 graduation block in js/error-log-gate.js")
        txt = txt.replace(old_grad, new_grad, 1)

    GATE_JS.write_text(txt, encoding="utf-8", newline="\n")
    print("[OK] Patched js/error-log-gate.js (dedicated VV.state.errorLogGate + graduation tombstones)")


def patch_state_js():
    st = STATE_JS.read_text(encoding="utf-8")

    # 1. Upgrade pickBetterCardRecord to preserve personal memo & maintenance metadata across cloud merges
    old_pick = """  function pickBetterCardRecord(a, b) {
    if (!a) return b ? { ...b } : null;
    if (!b) return { ...a };
    const aReps = VV.getCardReps(a);
    const bReps = VV.getCardReps(b);
    if (aReps !== bReps) return aReps > bReps ? { ...a, reps: aReps } : { ...b, reps: bReps };

    const aTs = Date.parse(a.lastRated || 0) || 0;
    const bTs = Date.parse(b.lastRated || 0) || 0;
    if (aTs !== bTs) return aTs > bTs ? { ...a, reps: aReps } : { ...b, reps: bReps };

    const aRank = STATUS_RANK[a.status] ?? 0;
    const bRank = STATUS_RANK[b.status] ?? 0;
    return aRank >= bRank ? { ...a, reps: aReps } : { ...b, reps: bReps };
  }"""

    new_pick = """  function pickBetterCardRecord(a, b) {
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
    if (out.status === 'mastered' && !out.nextReviewAt && loser.nextReviewAt) {
      out.nextReviewAt = loser.nextReviewAt;
      if (!out.intervalDays && loser.intervalDays) out.intervalDays = loser.intervalDays;
      if (!out.ease && loser.ease) out.ease = loser.ease;
    }
    if ((Number(loser.lapses) || 0) > (Number(out.lapses) || 0)) out.lapses = Number(loser.lapses);
    return out;
  }"""

    if "if (!out.memo && loser.memo)" not in st:
        if old_pick not in st:
            raise RuntimeError("Could not locate pickBetterCardRecord in js/state.js")
        st = st.replace(old_pick, new_pick, 1)

    # 2. Add migrations & Batch 9A-10A fields to createDefaultState, mergeState & isStateEmpty
    old_def = """      streak: { count: 1, lastActiveDate: today, daysActive: [today] },
      dailyReviews: {},
      updatedAt: null
    };
  }"""

    new_def = """      streak: { count: 1, lastActiveDate: today, daysActive: [today] },
      dailyReviews: {},
      migrations: { v7d: true },
      errorLogGate: {},
      errorLogStats: { graduated: 0, day1Passed: 0, relapses: 0 },
      drillStats: { genderBest: { fr: 0, de: 0, es: 0 }, sniperBest: { fr: 0, de: 0, es: 0 } },
      readerQueue: [],
      readerProgress: {},
      speakingHistory: [],
      writingHistory: [],
      confusableStats: {},
      shadowStats: { sessions: 0, highPasses: 0, byLang: { fr: 0, de: 0, es: 0 } },
      updatedAt: null
    };
  }"""

    if "errorLogGate: {}," not in st:
        if old_def not in st:
            raise RuntimeError("Could not locate createDefaultState tail in js/state.js")
        st = st.replace(old_def, new_def, 1)

    old_merge = """      streak: { ...base.streak, ...(saved.streak || {}) },
      dailyReviews: { ...(saved.dailyReviews || {}) }
    };
  }"""

    new_merge = """      streak: { ...base.streak, ...(saved.streak || {}) },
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
      readerProgress: (saved.readerProgress && typeof saved.readerProgress === 'object') ? { ...saved.readerProgress } : {},
      speakingHistory: Array.isArray(saved.speakingHistory) ? saved.speakingHistory.slice(0, 40) : [],
      writingHistory: Array.isArray(saved.writingHistory) ? saved.writingHistory.slice(0, 40) : [],
      confusableStats: (saved.confusableStats && typeof saved.confusableStats === 'object') ? { ...saved.confusableStats } : {},
      shadowStats: {
        ...base.shadowStats,
        ...(saved.shadowStats && typeof saved.shadowStats === 'object' ? saved.shadowStats : {}),
        byLang: { ...base.shadowStats.byLang, ...((saved.shadowStats && saved.shadowStats.byLang) || {}) }
      }
    };
  }"""

    if "saved.errorLogGate && typeof saved.errorLogGate" not in st:
        if old_merge not in st:
            raise RuntimeError("Could not locate mergeState tail in js/state.js")
        st = st.replace(old_merge, new_merge, 1)

    old_empty = "    const hasErrors = Array.isArray(st.errorLog) && st.errorLog.length > 0;\n    return !(hasSrs || hasExams || hasVerbs || hasReviews || hasErrors);"
    new_empty = "    const hasErrors = (Array.isArray(st.errorLog) && st.errorLog.length > 0) || (st.errorLogGate && Object.keys(st.errorLogGate).length > 0);\n    return !(hasSrs || hasExams || hasVerbs || hasReviews || hasErrors);"
    if "st.errorLogGate && Object.keys(st.errorLogGate)" not in st:
        if old_empty not in st:
            raise RuntimeError("Could not locate isStateEmpty error check in js/state.js")
        st = st.replace(old_empty, new_empty, 1)

    # 3. Include memo, nextReviewAt & errorLogGate inside progressFingerprint so cloud sync detects Batch 9A-10A edits
    old_fp_srs = "normSrs[k] = [r.status, VV.getCardReps(r), r.goodCount || 0, r.recoveryLeft || 0, r.lastRated || ''];"
    new_fp_srs = "normSrs[k] = [r.status, VV.getCardReps(r), r.goodCount || 0, r.recoveryLeft || 0, r.lastRated || '', r.memo || '', r.nextReviewAt || ''];"
    if "r.nextReviewAt || ''" not in st:
        if old_fp_srs not in st:
            raise RuntimeError("Could not locate normSrs line in progressFingerprint")
        st = st.replace(old_fp_srs, new_fp_srs, 1)

    old_fp_obj = "      srs: normSrs,"
    new_fp_obj = (
        "      srs: normSrs,\n"
        "      errorLogGate: Object.keys(st.errorLogGate || {}).sort().map((k) => {\n"
        "        const e = st.errorLogGate[k] || {};\n"
        "        return [k, e.stage || '', e.dueDate || '', Number(e.failCount) || 0];\n"
        "      }),"
    )
    if "errorLogGate: Object.keys(st.errorLogGate" not in st:
        if old_fp_obj not in st:
            raise RuntimeError("Could not locate srs: normSrs in progressFingerprint")
        st = st.replace(old_fp_obj, new_fp_obj, 1)

    # 4. Merge migrations + errorLogGate + Batch 9A-9F fields cleanly inside mergeFullStates()
    old_merged_tail = """      streak: mergedStreak,
      dailyReviews: mergedDaily,
      updatedAt: new Date().toISOString()
    };"""

    new_merged_tail = """      streak: mergedStreak,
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
          out[id] = {
            ...pick,
            id,
            failCount: Math.max(Number(le.failCount) || 0, Number(re.failCount) || 0)
          };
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
      readerQueue: Array.from(new Set([].concat(loc.readerQueue || [], rem.readerQueue || []))).slice(0, 60),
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
      updatedAt: new Date().toISOString()
    };"""

    if "migrations: { ...(rem.migrations || {}), ...(loc.migrations || {}), v7d: true }," not in st:
        if old_merged_tail not in st:
            raise RuntimeError("Could not locate merged object tail in mergeFullStates")
        st = st.replace(old_merged_tail, new_merged_tail, 1)

    # 5. Ensure forcePullFromCloud always preserves migrations.v7d = true & Batch 9A-10A fields
    old_fpull = """            examHistory: Array.isArray(incoming.examHistory) ? incoming.examHistory : [],
            bestExamScores: (incoming.bestExamScores && typeof incoming.bestExamScores === 'object') ? incoming.bestExamScores : {}
          });"""

    new_fpull = """            examHistory: Array.isArray(incoming.examHistory) ? incoming.examHistory : [],
            bestExamScores: (incoming.bestExamScores && typeof incoming.bestExamScores === 'object') ? incoming.bestExamScores : {},
            migrations: Object.assign({ v7d: true }, (incoming.migrations && typeof incoming.migrations === 'object') ? incoming.migrations : {}),
            errorLogGate: (incoming.errorLogGate && typeof incoming.errorLogGate === 'object' && !Array.isArray(incoming.errorLogGate)) ? incoming.errorLogGate : {},
            errorLogStats: Object.assign({ graduated: 0, day1Passed: 0, relapses: 0 }, (incoming.errorLogStats && typeof incoming.errorLogStats === 'object') ? incoming.errorLogStats : {})
          });
      if (!nextState.migrations || typeof nextState.migrations !== 'object') nextState.migrations = {};
      nextState.migrations.v7d = true;"""

    if "nextState.migrations.v7d = true;" not in st:
        if old_fpull not in st:
            raise RuntimeError("Could not locate forcePullFromCloud nextState block in js/state.js")
        st = st.replace(old_fpull, new_fpull, 1)

    STATE_JS.write_text(st, encoding="utf-8", newline="\n")
    print("[OK] Patched js/state.js (preserved migrations.v7d, errorLogGate & all Batch 9A-10A sync fields)")


def bump_caches():
    html = INDEX_HTML.read_text(encoding="utf-8")
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_JS.read_text(encoding="utf-8")
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_JS.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Bumped index.html & sw.js cache version to verbavia-{CACHE_TAG}")


E2E_10B_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 10B QA FAILED: ' + m); };
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  body: { contains: () => true },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: () => ({ innerHTML: '', textContent: '', dataset: {}, style: {}, classList: { contains: () => true, toggle: () => {}, add: () => {}, remove: () => {} }, appendChild: () => {}, removeChild: () => {} })
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/id-migration-v7d.js');
require('C:/VerbaVia/js/retention-engine.js');
require('C:/VerbaVia/js/data-vocab.js');
require('C:/VerbaVia/js/data-verbs.js');
require('C:/VerbaVia/js/verb-conjugator.js');
require('C:/VerbaVia/js/app-core.js');
require('C:/VerbaVia/js/error-log-gate.js');
const VV = global.VV;
VV.refreshResumeBanner = () => {};

// TEST 1: Mastered A1 cards MUST NEVER shift onto other IDs or revert to 'new' after reload / migration / cloud merge
const testIds = ['fr-a1-0034', 'fr-a1-0035', 'fr-a1-0039', 'fr-a1-0250', 'fr-a1-0300', 'fr-a1-0500'];
VV.state.srs = {};
VV.finalizeCheckpoint(testIds, []);
VV.applyV7dMigration(VV.state);

// Simulate cloud merge with an older cloud state missing migrations.v7d
const olderCloud = { srs: { 'fr-a1-0001': { status: 'mastered', reps: 4, goodCount: 3, lastRated: '2026-12-20T00:00:00Z' } }, xp: 50 };
const merged1 = VV.mergeFullStates(VV.state, olderCloud, null).merged;
VV.state = merged1;
VV.applyV7dMigration(VV.state);

// Simulate full localStorage reload
VV.saveState(true);
VV.loadState();
VV.applyV7dMigration(VV.state);

testIds.forEach((id) => {
  const rec = VV.getCardRecord(id);
  assert(rec.status === 'mastered', `Card ${id} shifted or reverted to ${rec.status}!`);
});
assert(!VV.state.srs['fr-b1-1234'], 'Legacy v7d map leaked fr-a1-0034 into fr-b1-1234!');
assert(VV.state.migrations && VV.state.migrations.v7d === true, 'migrations.v7d flag did not persist');

// TEST 2: Batch 10A errorLogGate survives reload (loadState/mergeState) AND cloud merge (NOT wiped to [])
VV.errorLogGate._todayOverride = '2026-12-30';
VV.rateCard('fr-a1-0410', 'again');
VV.rateCard('fr-a1-0411', 'hard');
VV.saveState(true);
VV.loadState();

assert(Array.isArray(VV.state.errorLog), 'Legacy VV.state.errorLog must remain an array');
assert(VV.state.errorLogGate['fr-a1-0410'] && VV.state.errorLogGate['fr-a1-0410'].stage === 'day1', 'errorLogGate lost Again entry on reload!');
assert(VV.state.errorLogGate['fr-a1-0411'] && VV.state.errorLogGate['fr-a1-0411'].stage === 'day1', 'errorLogGate lost Hard entry on reload!');
assert(VV.errorLogGate.getDueEntries(null, '2026-12-31').length === 2, 'Next-day mandatory gate did not see 2 due entries after reload!');

// Cloud merge with graduation tombstone on local vs active day3 on remote -> stays graduated!
const localWithGrad = JSON.parse(JSON.stringify(VV.state));
localWithGrad.errorLogGate['fr-a1-0410'] = { id: 'fr-a1-0410', lang: 'fr', level: 'A1', stage: 'graduated', dueDate: null, graduatedAt: '2027-01-03T10:00:00Z', lastTestedAt: '2027-01-03T10:00:00Z', failCount: 1 };
const remoteStale = {
  srs: {},
  errorLogGate: { 'fr-a1-0410': { id: 'fr-a1-0410', lang: 'fr', level: 'A1', stage: 'day3', dueDate: '2027-01-03', lastTestedAt: '2026-12-31T10:00:00Z', failCount: 1 } }
};
const mergedGate = VV.mergeFullStates(localWithGrad, remoteStale, null).merged;
assert(mergedGate.errorLogGate['fr-a1-0410'].stage === 'graduated', 'Graduated errorLogGate card resurrected during cloud merge!');

// TEST 3: Batch 9A personal memo & Maintenance schedule survive cloud merge
VV.retention.setMemo('fr-a1-0034', 'My custom memory hook');
const remNoMemo = { srs: { 'fr-a1-0034': { status: 'mastered', reps: 4, goodCount: 3, lastRated: '2026-12-30T23:59:59Z' } } };
const mergedMemo = VV.mergeFullStates(VV.state, remNoMemo, null).merged;
assert(mergedMemo.srs['fr-a1-0034'].memo === 'My custom memory hook', 'Personal mnemonic note was lost during cloud merge!');
assert(Boolean(mergedMemo.srs['fr-a1-0034'].nextReviewAt), 'Mastered Maintenance nextReviewAt was lost during cloud merge!');

console.log('[PASS] Batch 10B QA PASSED: Zero ID shifting across reloads/cloud sync, errorLogGate & graduation tombstones preserved, memos & maintenance schedules synced!');
process.exit(0);
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/id-migration-v7d.js", "js/retention-engine.js", "js/error-log-gate.js", "js/app-core.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_10B_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 10B E2E failed:\n{ut.stderr}")


def main():
    patch_migration_stub()
    patch_error_log_gate_js()
    patch_state_js()
    bump_caches()
    verify_all()
    print(f"\n=== BATCH 10B COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()