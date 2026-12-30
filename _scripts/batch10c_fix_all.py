#!/usr/bin/env python3
r"""
VerbaVia Batch 10C: Fix-All Stabilization Patch (verbavia-20261230b10c)
1. Sync & State Integrity (js/state.js, js/active-drills.js, js/graded-readers.js):
   - listeningMode: false in createDefaultState().prefs
   - Full progressFingerprint() covering Batch 9A-10A fields
   - Timestamped verbStats.missedUpdatedAt (healed weak verbs stay healed across sync)
   - readerQueueMeta add/remove tombstones (pruned after 45d)
   - errorLogGate graduated tombstone pruning (60d)
2. Cross-Batch Polish (js/error-log-gate.js, js/retention-engine.js, js/app-core.js, js/graded-readers.js):
   - VV.batchSave(fn) collapsing triple saveState() calls per rating into 1 write
   - Leech Clinic cure advances errorLogGate via creditExternalCure()
   - Deterministic cloze objective hash (card.id + failCount)
   - Readable word/meaning hydration in Error Log Inspector + offline Defer Until Online guard
   - Dynamic C1/C2 deck load in Micro-Readers + VV._pendingFocusCardId (replaces 30ms timeout)
   - Shared VV.stopAllAudio() hooked into VV.openModal & VV.switchView + unlocked modal backdrop close
   - Async TTS voiceschanged pre-warming
3. Perf, Offline & A11y (index.html, sw.js):
   - defer on local /js/*.js (when safe from inline VV usage)
   - role="dialog" aria-modal="true" aria-labelledby on all 6 Batch 9A-10A modals
   - Explicit offline quiz-bank-*.json caching verification in sw.js
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
STATE_JS = ROOT / "js" / "state.js"
RET_JS = ROOT / "js" / "retention-engine.js"
DRILLS_JS = ROOT / "js" / "active-drills.js"
READERS_JS = ROOT / "js" / "graded-readers.js"
GATE_JS = ROOT / "js" / "error-log-gate.js"
CORE_JS = ROOT / "js" / "app-core.js"
INDEX_HTML = ROOT / "index.html"
SW_JS = ROOT / "sw.js"
CACHE_TAG = "20261230b10c"


def patch_state_js():
    st = STATE_JS.read_text(encoding="utf-8")

    # 1. Add listeningMode: false to createDefaultState().prefs
    old_prefs = "immersionB1Plus: true, sfxEnabled: true, batchSize: 20, speechRate: 1.0"
    new_prefs = "immersionB1Plus: true, listeningMode: false, sfxEnabled: true, batchSize: 20, speechRate: 1.0"
    if "listeningMode:" not in st:
        if old_prefs not in st:
            raise RuntimeError("Could not locate prefs in js/state.js")
        st = st.replace(old_prefs, new_prefs, 1)

    # 2. Add missedUpdatedAt to createDefaultState & mergeState verbStats
    old_vs_def = "        missed: {}\n      },"
    new_vs_def = "        missed: {},\n        missedUpdatedAt: {}\n      },"
    if "missedUpdatedAt:" not in st:
        if old_vs_def not in st:
            raise RuntimeError("Could not locate verbStats.missed in createDefaultState")
        st = st.replace(old_vs_def, new_vs_def, 1)

    old_vs_merge = "        missed: { ...(vs.missed || {}) }\n      },"
    new_vs_merge = (
        "        missed: { ...(vs.missed || {}) },\n"
        "        missedUpdatedAt: { ...(vs.missedUpdatedAt && typeof vs.missedUpdatedAt === 'object' ? vs.missedUpdatedAt : {}) }\n"
        "      },"
    )
    if "vs.missedUpdatedAt" not in st:
        if old_vs_merge not in st:
            raise RuntimeError("Could not locate verbStats.missed in mergeState")
        st = st.replace(old_vs_merge, new_vs_merge, 1)

    # 3. Add readerQueueMeta to createDefaultState & mergeState
    old_rq_def = "      readerQueue: [],"
    new_rq_def = "      readerQueue: [],\n      readerQueueMeta: {},"
    if "readerQueueMeta:" not in st:
        if old_rq_def not in st:
            raise RuntimeError("Could not locate readerQueue in createDefaultState")
        st = st.replace(old_rq_def, new_rq_def, 1)

    old_rq_merge = "      readerQueue: Array.isArray(saved.readerQueue) ? saved.readerQueue.slice(0, 60) : [],"
    new_rq_merge = (
        old_rq_merge
        + "\n      readerQueueMeta: (saved.readerQueueMeta && typeof saved.readerQueueMeta === 'object' && !Array.isArray(saved.readerQueueMeta)) ? { ...saved.readerQueueMeta } : {},"
    )
    if "saved.readerQueueMeta" not in st:
        if old_rq_merge not in st:
            raise RuntimeError("Could not locate readerQueue in mergeState")
        st = st.replace(old_rq_merge, new_rq_merge, 1)

    # 4. Complete progressFingerprint() for Batch 9A-10A keys
    old_fp_pat = re.compile(
        r"(      errorLogGate: Object\.keys\(st\.errorLogGate \|\| \{\}\)\.sort\(\)\.map\(\(k\) => \{\n"
        r"        const e = st\.errorLogGate\[k\] \|\| \{\};\n"
        r"        return \[k, e\.stage \|\| '', e\.dueDate \|\| '', Number\(e\.failCount\) \|\| 0\];\n"
        r"      \}\),)"
    )
    if "drillStats: st.drillStats" not in st:
        fp_extra = (
            r"\1"
            "\n      errorLogStats: st.errorLogStats || {},"
            "\n      drillStats: st.drillStats || {},"
            "\n      readerQueue: (Array.isArray(st.readerQueue) ? st.readerQueue.slice().sort() : []),"
            "\n      readerProgress: Object.keys(st.readerProgress || {}).sort().map((k) => [k, (st.readerProgress[k] && st.readerProgress[k].score) || 0]),"
            "\n      speakingHistory: (Array.isArray(st.speakingHistory) ? st.speakingHistory.map((x) => (x && x.id) || '') : []),"
            "\n      writingHistory: (Array.isArray(st.writingHistory) ? st.writingHistory.map((x) => (x && x.id) || '') : []),"
            "\n      confusableStats: Object.keys(st.confusableStats || {}).sort().map((k) => [k, (st.confusableStats[k] && st.confusableStats[k].attempted) || 0, (st.confusableStats[k] && st.confusableStats[k].correct) || 0]),"
            "\n      shadowStats: st.shadowStats || {},"
            "\n      verbMissed: Object.keys((st.verbStats && st.verbStats.missed) || {}).sort().map((k) => [k, Number(st.verbStats.missed[k]) || 0]),"
        )
        st, n = old_fp_pat.subn(fp_extra, st, count=1)
        if n != 1:
            raise RuntimeError("Could not locate errorLogGate block inside progressFingerprint()")

    # 5. Timestamp-aware merge for verbStats.missed (so healed weak verbs never resurrect)
    old_missed_merge = """    const mergedMissed = {};
    const allMissedKeys = new Set([
      ...Object.keys((loc.verbStats && loc.verbStats.missed) || {}),
      ...Object.keys((rem.verbStats && rem.verbStats.missed) || {})
    ]);
    allMissedKeys.forEach((k) => {
      mergedMissed[k] = Math.max(
        Number(loc.verbStats.missed[k]) || 0,
        Number(rem.verbStats.missed[k]) || 0
      );
    });"""

    new_missed_merge = """    const mergedMissed = {};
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
    });"""

    if "const mergedMissedTs = {};" not in st:
        if old_missed_merge not in st:
            raise RuntimeError("Could not locate mergedMissed block in js/state.js")
        st = st.replace(old_missed_merge, new_missed_merge, 1)

    st = st.replace(
        "        missed: mergedMissed\n      },",
        "        missed: mergedMissed,\n        missedUpdatedAt: mergedMissedTs\n      },",
        1,
    ) if "missedUpdatedAt: mergedMissedTs" not in st else st

    # 6. Prune errorLogGate graduated tombstones older than 60 days inside mergeFullStates()
    old_eg_merge_end = """          out[id] = {
            ...pick,
            id,
            failCount: Math.max(Number(le.failCount) || 0, Number(re.failCount) || 0)
          };
        });
        return out;"""

    new_eg_merge_end = """          const chosen = {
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
        return out;"""

    if "pruneCutoff = Date.now() - 60 * 86400000" not in st:
        if old_eg_merge_end not in st:
            raise RuntimeError("Could not locate errorLogGate merge end in js/state.js")
        st = st.replace(old_eg_merge_end, new_eg_merge_end, 1)

    # 7. Tombstone-aware readerQueue merge (so popped cards stop resurrecting across devices)
    old_rq_merged = "      readerQueue: Array.from(new Set([].concat(loc.readerQueue || [], rem.readerQueue || []))).slice(0, 60),"
    new_rq_merged = (
        "      readerQueueMeta: mergedReaderQueueMeta,\n"
        "      readerQueue: mergedReaderQueue,"
    )
    if "mergedReaderQueueMeta" not in st:
        if old_rq_merged not in st:
            raise RuntimeError("Could not locate readerQueue merge line in js/state.js")
        helper_rq = """    // 6b. Merge readerQueue with add/remove tombstones (pruned after 45d)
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

    // Preserve local device view/prefs"""
        anchor_ui = "    // Preserve local device view/prefs"
        if anchor_ui not in st:
            raise RuntimeError("Could not locate ui preservation anchor in mergeFullStates()")
        st = st.replace(anchor_ui, helper_rq, 1)
        st = st.replace(old_rq_merged, new_rq_merged, 1)

    # 8. Check forcePullFromCloud preserves Batch 9A-10C extra keys in fallback branch
    if "readerQueueMeta:" not in st[st.find("sync.forcePullFromCloud"):]:
        old_fp_tail = "            errorLogStats: Object.assign({ graduated: 0, day1Passed: 0, relapses: 0 }, (incoming.errorLogStats && typeof incoming.errorLogStats === 'object') ? incoming.errorLogStats : {})"
        new_fp_tail = (
            old_fp_tail
            + ",\n            readerQueue: Array.isArray(incoming.readerQueue) ? incoming.readerQueue.slice(0, 60) : []"
            + ",\n            readerQueueMeta: (incoming.readerQueueMeta && typeof incoming.readerQueueMeta === 'object') ? incoming.readerQueueMeta : {}"
        )
        if old_fp_tail in st:
            st = st.replace(old_fp_tail, new_fp_tail, 1)

    STATE_JS.write_text(st, encoding="utf-8", newline="\n")
    print("[OK] Patched js/state.js (listeningMode, full fingerprint, missedUpdatedAt, readerQueueMeta, 60d tombstone prune)")


def patch_active_drills_js():
    txt = DRILLS_JS.read_text(encoding="utf-8")

    old_ens = "    if (!VV.state.verbStats.missed) VV.state.verbStats.missed = {};"
    new_ens = (
        old_ens
        + "\n    if (!VV.state.verbStats.missedUpdatedAt || typeof VV.state.verbStats.missedUpdatedAt !== 'object') VV.state.verbStats.missedUpdatedAt = {};"
    )
    if "missedUpdatedAt" not in txt:
        if old_ens not in txt:
            raise RuntimeError("Could not locate ensureVerbStats missed line in js/active-drills.js")
        txt = txt.replace(old_ens, new_ens, 1)

        old_heal = """        if (q.missedKey && Number(vs.missed[q.missedKey] || 0) > 0) {
          vs.missed[q.missedKey] = Number(vs.missed[q.missedKey]) - 1;
          if (vs.missed[q.missedKey] <= 0) delete vs.missed[q.missedKey];
          this._snHealed += 1;
        }"""
        new_heal = """        if (q.missedKey && Number(vs.missed[q.missedKey] || 0) > 0) {
          vs.missed[q.missedKey] = Number(vs.missed[q.missedKey]) - 1;
          if (vs.missed[q.missedKey] <= 0) delete vs.missed[q.missedKey];
          vs.missedUpdatedAt[q.missedKey] = new Date().toISOString();
          this._snHealed += 1;
        }"""
        if old_heal not in txt:
            raise RuntimeError("Could not locate Weak-Verb Sniper heal block in js/active-drills.js")
        txt = txt.replace(old_heal, new_heal, 1)

        old_miss = "        vs.missed[q.missedKey] = (Number(vs.missed[q.missedKey]) || 0) + 1;"
        new_miss = (
            old_miss
            + "\n        vs.missedUpdatedAt[q.missedKey] = new Date().toISOString();"
        )
        if old_miss not in txt:
            raise RuntimeError("Could not locate Weak-Verb Sniper miss line in js/active-drills.js")
        txt = txt.replace(old_miss, new_miss, 1)

    DRILLS_JS.write_text(txt, encoding="utf-8", newline="\n")
    print("[OK] Patched js/active-drills.js (timestamped Weak-Verb Sniper heals & misses)")


def patch_graded_readers_js():
    txt = READERS_JS.read_text(encoding="utf-8")

    # 1. readerQueueMeta add/remove tombstones
    if "readerQueueMeta" not in txt:
        old_er = """  function ensureReaderState() {
    if (!VV.state) VV.state = {};
    if (!Array.isArray(VV.state.readerQueue)) VV.state.readerQueue = [];
    if (!VV.state.readerProgress || typeof VV.state.readerProgress !== 'object') VV.state.readerProgress = {};
    return { queue: VV.state.readerQueue, progress: VV.state.readerProgress };
  }"""
        new_er = """  function ensureReaderState() {
    if (!VV.state) VV.state = {};
    if (!Array.isArray(VV.state.readerQueue)) VV.state.readerQueue = [];
    if (!VV.state.readerQueueMeta || typeof VV.state.readerQueueMeta !== 'object') VV.state.readerQueueMeta = {};
    if (!VV.state.readerProgress || typeof VV.state.readerProgress !== 'object') VV.state.readerProgress = {};
    return { queue: VV.state.readerQueue, meta: VV.state.readerQueueMeta, progress: VV.state.readerProgress };
  }"""
        if old_er not in txt:
            raise RuntimeError("Could not locate ensureReaderState in js/graded-readers.js")
        txt = txt.replace(old_er, new_er, 1)

        old_q = "      const { queue } = ensureReaderState();\n      const cid = String(card.id);\n      if (!queue.includes(cid)) {\n        queue.unshift(cid);\n        if (queue.length > 60) queue.length = 60;\n      }"
        new_q = (
            "      const { queue, meta } = ensureReaderState();\n"
            "      const cid = String(card.id);\n"
            "      if (!queue.includes(cid)) {\n"
            "        queue.unshift(cid);\n"
            "        if (queue.length > 60) queue.length = 60;\n"
            "      }\n"
            "      meta[cid] = { action: 'add', ts: new Date().toISOString() };"
        )
        if old_q not in txt:
            raise RuntimeError("Could not locate queueCardForFlashcards in js/graded-readers.js")
        txt = txt.replace(old_q, new_q, 1)

        old_rem = "      const { queue } = ensureReaderState();\n      const cid = String(cardId || '');\n      const idx = queue.indexOf(cid);\n      if (idx >= 0) {\n        queue.splice(idx, 1);\n        if (typeof VV.saveState === 'function') VV.saveState();\n        return true;\n      }"
        new_rem = (
            "      const { queue, meta } = ensureReaderState();\n"
            "      const cid = String(cardId || '');\n"
            "      const idx = queue.indexOf(cid);\n"
            "      if (idx >= 0) {\n"
            "        queue.splice(idx, 1);\n"
            "        meta[cid] = { action: 'remove', ts: new Date().toISOString() };\n"
            "        if (typeof VV.saveState === 'function') VV.saveState();\n"
            "        return true;\n"
            "      }"
        )
        if old_rem not in txt:
            raise RuntimeError("Could not locate removeFromReaderQueue in js/graded-readers.js")
        txt = txt.replace(old_rem, new_rem, 1)

    # 2. Store loadedLevels on langCtxCache and dynamically load C1/C2 deck inside selectPassage()
    if "loadedLevels" not in txt:
        txt = txt.replace(
            "const ctx = { lang: l, masteredSet, vocabDict, cardByToken };",
            "const ctx = { lang: l, masteredSet, vocabDict, cardByToken, loadedLevels: Array.from(decksToLoad) };",
            1,
        )
        old_sel = """    selectPassage(pid) {
      this.activePassageId = pid;
      this.selectedWord = null;
      this.showTranslation = false;
      this.quizAnswers = {};
      this.quizSubmitted = false;
      if (typeof window !== 'undefined' && window.speechSynthesis) {
        try { window.speechSynthesis.cancel(); } catch (_e) {}
      }
      this.render(this._langCtxCache[this.lang]);
    },"""
        new_sel = """    async selectPassage(pid) {
      this.activePassageId = pid;
      this.selectedWord = null;
      this.showTranslation = false;
      this.quizAnswers = {};
      this.quizSubmitted = false;
      if (typeof VV.stopAllAudio === 'function') VV.stopAllAudio();
      else if (typeof window !== 'undefined' && window.speechSynthesis) {
        try { window.speechSynthesis.cancel(); } catch (_e) {}
      }
      const ctx = this._langCtxCache[this.lang];
      const passage = this.getPassages(this.lang).find((x) => x.id === pid);
      if (ctx && passage && passage.level && Array.isArray(ctx.loadedLevels) && !ctx.loadedLevels.includes(passage.level)) {
        try {
          const extra = await VV.loadDeck(this.lang, passage.level);
          (extra && extra.cards ? extra.cards : []).forEach((c) => {
            if (!c || !c.word) return;
            const wl = String(c.word).trim().toLowerCase();
            if (wl && !ctx.cardByToken[wl]) ctx.cardByToken[wl] = c;
          });
          ctx.loadedLevels.push(passage.level);
        } catch (_e) {}
      }
      this.render(this._langCtxCache[this.lang]);
    },"""
        if old_sel not in txt:
            raise RuntimeError("Could not locate selectPassage in js/graded-readers.js")
        txt = txt.replace(old_sel, new_sel, 1)

    # 3. Replace fragile 30ms setTimeout race with VV._pendingFocusCardId
    old_jump = """          if (VV.router) VV.router.navigate(`/${slug}/${String(sw.card.level || 'a1').toLowerCase()}`);
          if (VV.flashcardsApp && typeof VV.flashcardsApp.open === 'function') {
            setTimeout(() => VV.flashcardsApp.open(sw.card.id), 30);
          }"""
    new_jump = """          VV._pendingFocusCardId = sw.card.id;
          if (VV.router) VV.router.navigate(`/${slug}/${String(sw.card.level || 'a1').toLowerCase()}`);
          else if (VV.flashcardsApp && typeof VV.flashcardsApp.open === 'function') VV.flashcardsApp.open(sw.card.id);"""
    if "VV._pendingFocusCardId" not in txt:
        if old_jump not in txt:
            raise RuntimeError("Could not locate rdr-btn-study-now jump in js/graded-readers.js")
        txt = txt.replace(old_jump, new_jump, 1)

    READERS_JS.write_text(txt, encoding="utf-8", newline="\n")
    print("[OK] Patched js/graded-readers.js (readerQueueMeta tombstones, C1/C2 deck load, race-free Study Now)")


def patch_retention_engine_js():
    txt = RET_JS.read_text(encoding="utf-8")
    anchor = "          if (VV.state) VV.state.xp = (Number(VV.state.xp) || 0) + 20;\n          if (typeof VV.saveState === 'function') VV.saveState();"
    repl = (
        "          if (VV.state) VV.state.xp = (Number(VV.state.xp) || 0) + 20;\n"
        "          if (VV.errorLogGate && typeof VV.errorLogGate.creditExternalCure === 'function') VV.errorLogGate.creditExternalCure(cid);\n"
        "          if (typeof VV.saveState === 'function') VV.saveState();"
    )
    if "creditExternalCure" not in txt:
        if anchor not in txt:
            raise RuntimeError("Could not locate leechClinic cure block in js/retention-engine.js")
        txt = txt.replace(anchor, repl, 1)
    RET_JS.write_text(txt, encoding="utf-8", newline="\n")
    print("[OK] Patched js/retention-engine.js (Leech Clinic cure advances Error Log Gate)")


def patch_app_core_js():
    core = CORE_JS.read_text(encoding="utf-8")

    # 1. Deterministic cloze objective hash (card.id + errorLogGate failCount) instead of Math.random() < 0.42
    old_want = "const wantArticleTrap = String((card && card.pos) || '').toLowerCase() === 'noun' && Math.random() < 0.42;"
    new_want = """const wantArticleTrap = (() => {
        if (String((card && card.pos) || '').toLowerCase() !== 'noun') return false;
        const gateEntry = (VV.state && VV.state.errorLogGate && VV.state.errorLogGate[card.id]) || null;
        const seedStr = `${card.id}:${Number((gateEntry && gateEntry.failCount) || 0)}`;
        let h = 2166136261;
        for (let i = 0; i < seedStr.length; i++) { h ^= seedStr.charCodeAt(i); h = Math.imul(h, 16777619); }
        return (Math.abs(h) % 100) < 42;
      })();"""
    if "seedStr = `${card.id}:" not in core:
        if old_want not in core:
            raise RuntimeError("Could not locate wantArticleTrap in js/app-core.js")
        core = core.replace(old_want, new_want, 1)

    # 2. Consume VV._pendingFocusCardId cleanly inside VV.flashcardsApp.open()
    old_focus = "      let list = baseCards.slice();\n      if (focusCardId) this.filter = 'all';"
    new_focus = (
        "      if (!focusCardId && VV._pendingFocusCardId) {\n"
        "        focusCardId = VV._pendingFocusCardId;\n"
        "        VV._pendingFocusCardId = null;\n"
        "      }\n"
        "      let list = baseCards.slice();\n"
        "      if (focusCardId) this.filter = 'all';"
    )
    if "VV._pendingFocusCardId" not in core:
        if old_focus not in core:
            raise RuntimeError("Could not locate focusCardId block in VV.flashcardsApp.open()")
        core = core.replace(old_focus, new_focus, 1)

    CORE_JS.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Patched js/app-core.js (deterministic cloze objective hash & pendingFocusCardId)")


def patch_error_log_gate_js():
    txt = GATE_JS.read_text(encoding="utf-8")

    # 1. Add _cardCache & _offlineBlocked fields
    if "_cardCache: {}," not in txt:
        txt = txt.replace(
            "_todayOverride: null,",
            "_todayOverride: null,\n    _cardCache: {},\n    _offlineBlocked: false,",
            1,
        )

    # 2. Add creditExternalCure() for Leech Clinic integration
    if "creditExternalCure(" not in txt:
        cure_fn = """    creditExternalCure(cardId, todayOverride) {
      const cid = canonId(cardId);
      const { log, stats } = ensureErrorLogState();
      const entry = log[cid];
      if (!entry || (entry.stage !== 'day1' && entry.stage !== 'day3')) return null;
      const today = this.todayISO(todayOverride);
      const nowIso = new Date().toISOString();
      if (entry.stage === 'day1') {
        entry.stage = 'day3';
        entry.dueDate = addLocalDays(today, 3);
        entry.lastTestedAt = nowIso;
        entry.passedDay1At = nowIso;
        stats.day1Passed = (Number(stats.day1Passed) || 0) + 1;
        log[cid] = entry;
      } else {
        entry.stage = 'graduated';
        entry.dueDate = null;
        entry.graduatedAt = nowIso;
        entry.lastTestedAt = nowIso;
        stats.graduated = (Number(stats.graduated) || 0) + 1;
        log[cid] = entry;
      }
      if (this.getDueEntries(null, todayOverride).length === 0) this._locked = false;
      if (typeof VV.saveState === 'function') VV.saveState();
      return entry;
    },

    todayISO(override) {"""
        txt = txt.replace("    todayISO(override) {", cure_fn, 1)

    # 3. Offline soft-lock safety net inside startMandatoryGate()
    old_smg = """      try {
        this._questions = await this.loadCardsAndBuildQuestions(due);
      } finally {
        this._opening = false;
      }"""
    new_smg = """      this._offlineBlocked = false;
      try {
        this._questions = await this.loadCardsAndBuildQuestions(due);
        const allMissing = this._questions.length > 0 && this._questions.every((q) => q.card && q.card.word === q.entry.id);
        const isOffline = (typeof navigator !== 'undefined' && navigator.onLine === false);
        if (allMissing && isOffline) {
          this._offlineBlocked = true;
          this._locked = false;
        }
      } finally {
        this._opening = false;
      }"""
    if "_offlineBlocked = true" not in txt:
        if old_smg not in txt:
            raise RuntimeError("Could not locate startMandatoryGate try block in js/error-log-gate.js")
        txt = txt.replace(old_smg, new_smg, 1)

    # 4. Async word/meaning hydration inside openInspector()
    old_insp = """    openInspector(langFilter) {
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
    },"""

    new_insp = """    async hydrateInspectorCards(entries) {
      if (typeof VV.loadDeck !== 'function') return;
      const needed = new Set();
      (entries || []).forEach((e) => {
        if (e && e.id && !this._cardCache[e.id]) {
          needed.add(`${String(e.lang || 'fr').toLowerCase()}:${String(e.level || 'A1').toUpperCase()}`);
        }
      });
      if (!needed.size) return;
      const decks = await Promise.all(Array.from(needed).map((k) => {
        const [l, lv] = k.split(':');
        return VV.loadDeck(l, lv).catch(() => ({ cards: [] }));
      }));
      decks.forEach((d) => {
        (d && d.cards ? d.cards : []).forEach((c) => {
          if (c && c.id) this._cardCache[c.id] = c;
        });
      });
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
      const active = this.getActiveEntries();
      if (active.length) {
        this.hydrateInspectorCards(active).then(() => {
          if (this._mode === 'inspector') this.render();
        }).catch(() => {});
      }
      return false;
    },"""
    if "hydrateInspectorCards" not in txt:
        if old_insp not in txt:
            raise RuntimeError("Could not locate openInspector in js/error-log-gate.js")
        txt = txt.replace(old_insp, new_insp, 1)

    # Render hydrated word + meaning in Inspector rows
    old_insp_row = """                    <span class="font-mono text-slate-700 dark:text-slate-200 truncate">${VV.escapeHtml(e.id)}</span>"""
    new_insp_row = """                    <span class="text-slate-700 dark:text-slate-200 truncate">${(() => {
                      const c = this._cardCache && this._cardCache[e.id];
                      if (!c) return `<span class="font-mono">${VV.escapeHtml(e.id)}</span>`;
                      const lbl = c.article ? `${c.article} ${c.word}` : c.word;
                      const m = c.meaning ? ` <span class="text-slate-400 font-normal">— ${VV.escapeHtml(String(c.meaning).split(';')[0])}</span>` : '';
                      return `<strong class="font-serif">${VV.escapeHtml(lbl)}</strong>${m}`;
                    })()}</span>"""
    if "this._cardCache && this._cardCache[e.id]" not in txt:
        if old_insp_row not in txt:
            raise RuntimeError("Could not locate inspector row span in js/error-log-gate.js")
        txt = txt.replace(old_insp_row, new_insp_row, 1)

    # Render offline Defer Until Online screen inside render()
    old_done_check = "      // 2. GATE COMPLETE SCREEN"
    offline_render = """      // 1b. OFFLINE SOFT-LOCK GUARD
      if (this._mode === 'gate' && this._offlineBlocked) {
        body.innerHTML = `
          <div class="text-center py-6 space-y-3">
            <div class="text-xs font-mono uppercase tracking-widest text-amber-500 font-bold">Offline — Deck Data Unavailable</div>
            <p class="text-xs text-slate-500 dark:text-slate-400">Your device is offline and the deck files for ${this._questions.length} due retest(s) are not cached yet. Reconnect to clear your Error Log gate.</p>
            <button type="button" id="eg-btn-defer-offline" class="px-5 py-2.5 rounded-xl text-xs font-bold bg-amber-500 text-slate-950">Defer Until Online</button>
          </div>`;
        const db = document.getElementById('eg-btn-defer-offline');
        if (db) db.onclick = () => { this._locked = false; this._offlineBlocked = false; if (typeof VV.closeModal === 'function') VV.closeModal('modal-error-gate', true); };
        return;
      }

      // 2. GATE COMPLETE SCREEN"""
    if "eg-btn-defer-offline" not in txt:
        if old_done_check not in txt:
            raise RuntimeError("Could not locate GATE COMPLETE SCREEN anchor in js/error-log-gate.js")
        txt = txt.replace(old_done_check, offline_render, 1)

    # 5. Append Batch 10C runtime upgrades: VV.batchSave, VV.stopAllAudio, modal backdrop guard, TTS voice pre-warm
    if "_v10cPolish" not in txt:
        polish_tail = r'''
  /* === BATCH 10C: Save Batching, Unified Audio Stop, Backdrop Guard & TTS Pre-Warm === */
  VV._v10cPolish = true;

  // 1. Coalesce multiple saveState() calls inside a single rating/checkpoint into 1 write
  if (typeof VV.saveState === 'function' && !VV.saveState._v10cBatched) {
    const _origSave = VV.saveState;
    let _batchDepth = 0;
    let _batchDirty = false;
    let _batchSkipCloud = true;

    VV.batchSave = function (fn) {
      _batchDepth += 1;
      try {
        return fn();
      } finally {
        _batchDepth -= 1;
        if (_batchDepth === 0 && _batchDirty) {
          const skip = _batchSkipCloud;
          _batchDirty = false;
          _batchSkipCloud = true;
          _origSave.call(VV, skip);
        }
      }
    };

    VV.saveState = function (skipCloudPush) {
      if (_batchDepth > 0) {
        _batchDirty = true;
        _batchSkipCloud = _batchSkipCloud && Boolean(skipCloudPush);
        return;
      }
      return _origSave.call(VV, skipCloudPush);
    };
    VV.saveState._v10cBatched = true;
  } else if (typeof VV.batchSave !== 'function') {
    VV.batchSave = function (fn) { return fn(); };
  }

  // Wrap rateCard, rateMasteredCard & finalizeCheckpoint in VV.batchSave -> 1 write per action
  if (typeof VV.rateCard === 'function' && !VV.rateCard._v10cBatched) {
    const _r = VV.rateCard;
    VV.rateCard = function () { return VV.batchSave(() => _r.apply(this, arguments)); };
    VV.rateCard._v10cBatched = true;
  }
  if (VV.retention && typeof VV.retention.rateMasteredCard === 'function' && !VV.retention.rateMasteredCard._v10cBatched) {
    const _rm = VV.retention.rateMasteredCard.bind(VV.retention);
    VV.retention.rateMasteredCard = function () { return VV.batchSave(() => _rm.apply(VV.retention, arguments)); };
    VV.retention.rateMasteredCard._v10cBatched = true;
  }
  if (typeof VV.finalizeCheckpoint === 'function' && !VV.finalizeCheckpoint._v10cBatched) {
    const _fc = VV.finalizeCheckpoint;
    VV.finalizeCheckpoint = function () { return VV.batchSave(() => _fc.apply(this, arguments)); };
    VV.finalizeCheckpoint._v10cBatched = true;
  }

  // 2. Shared VV.stopAllAudio() controller wired to openModal & switchView
  VV.stopAllAudio = function () {
    if (typeof window !== 'undefined' && window.speechSynthesis) {
      try { window.speechSynthesis.cancel(); } catch (_e) {}
    }
    if (VV.shadowing && typeof VV.shadowing.stop === 'function') {
      try { VV.shadowing.stop(); } catch (_e) {}
    }
    if (VV.drillsApp && typeof VV.drillsApp.stopTimers === 'function') {
      try { VV.drillsApp.stopTimers(); } catch (_e) {}
    }
    if (VV.examCoach && typeof VV.examCoach.stopSpeakingMedia === 'function') {
      try { VV.examCoach.stopSpeakingMedia(); } catch (_e) {}
    }
  };

  if (typeof VV.openModal === 'function' && !VV.openModal._v10cWrapped) {
    const _om = VV.openModal;
    VV.openModal = function (id) {
      VV.stopAllAudio();
      return _om.apply(this, arguments);
    };
    VV.openModal._v10cWrapped = true;
  }
  if (typeof VV.switchView === 'function' && !VV.switchView._v10cWrapped) {
    const _sv = VV.switchView;
    VV.switchView = function () {
      VV.stopAllAudio();
      return _sv.apply(this, arguments);
    };
    VV.switchView._v10cWrapped = true;
  }

  // 3. Backdrop click closes unlocked Batch 9A-10A modals (never bypasses locked #modal-error-gate)
  if (typeof document !== 'undefined' && document.addEventListener) {
    const CLOSABLE_MODALS = ['modal-leech-clinic', 'modal-drills', 'modal-readers', 'modal-exam-coach', 'modal-units-clinic', 'modal-error-gate'];
    document.addEventListener('click', (e) => {
      if (!e || !e.target || !e.target.id) return;
      if (!CLOSABLE_MODALS.includes(e.target.id)) return;
      if (e.target.id === 'modal-error-gate' && VV.errorLogGate.isLocked()) return;
      if (typeof VV.closeModal === 'function') VV.closeModal(e.target.id);
    });

    // 4. Async TTS voiceschanged pre-warming so first FR/DE/ES audio plays in the right voice
    const warmVoices = () => {
      if (typeof window !== 'undefined' && window.speechSynthesis && typeof window.speechSynthesis.getVoices === 'function') {
        try { window.speechSynthesis.getVoices(); } catch (_e) {}
      }
    };
    warmVoices();
    if (typeof window !== 'undefined' && window.speechSynthesis && typeof window.speechSynthesis.addEventListener === 'function') {
      try { window.speechSynthesis.addEventListener('voiceschanged', warmVoices); } catch (_e) {}
    }
  }
'''
        last_close = txt.rfind("})();")
        if last_close < 0:
            raise RuntimeError("Could not locate closing IIFE in js/error-log-gate.js")
        txt = txt[:last_close] + polish_tail + txt[last_close:]

    GATE_JS.write_text(txt, encoding="utf-8", newline="\n")
    print("[OK] Patched js/error-log-gate.js (batchSave, creditExternalCure, Inspector words, offline guard, stopAllAudio, backdrop close & TTS pre-warm)")


def patch_index_and_sw():
    html = INDEX_HTML.read_text(encoding="utf-8")

    # 1. Check inline scripts for synchronous VV usage before adding defer to local /js/*.js
    inline_scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, re.S)
    inline_uses_vv = any(re.search(r"\bVV\b", body) for body in inline_scripts)
    if not inline_uses_vv:
        def add_defer(m):
            tag = m.group(0)
            if " defer" in tag:
                return tag
            return tag.replace("<script ", "<script defer ", 1)
        html, n_def = re.subn(r'<script\s+src="/js/[^"]+"></script>', add_defer, html)
        print(f"[OK] Added defer to {n_def} local /js/*.js script tags in index.html")
    else:
        print("[WARN] Inline script references VV — kept script tags blocking for safety")

    # 2. Add role="dialog" aria-modal="true" aria-labelledby="..." to all 6 Batch 9A-10A modals
    modal_a11y = [
        ("modal-leech-clinic", "modal-leech-clinic-title"),
        ("modal-drills", "modal-drills-title"),
        ("modal-readers", "modal-readers-title"),
        ("modal-exam-coach", "modal-exam-coach-title"),
        ("modal-units-clinic", "modal-units-clinic-title"),
        ("modal-error-gate", "modal-error-gate-title"),
    ]
    for mid, label_id in modal_a11y:
        pat = re.compile(rf'<div\s+id="{re.escape(mid)}"([^>]*)>')
        m = pat.search(html)
        if not m:
            continue
        attrs = m.group(1)
        add = ""
        if 'role="dialog"' not in attrs:
            add += ' role="dialog"'
        if "aria-modal=" not in attrs:
            add += ' aria-modal="true"'
        if "aria-labelledby=" not in attrs:
            add += f' aria-labelledby="{label_id}"'
        if add:
            html = html[: m.start()] + f'<div id="{mid}"{add}{attrs}>' + html[m.end() :]

    # Ensure Leech Clinic h2 has matching id="modal-leech-clinic-title"
    if 'id="modal-leech-clinic-title"' not in html:
        html = html.replace(
            '<h2 class="font-serif text-lg font-bold">Leech Clinic</h2>',
            '<h2 id="modal-leech-clinic-title" class="font-serif text-lg font-bold">Leech Clinic</h2>',
            1,
        )

    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")
    print("[OK] Added dialog ARIA attributes to Batch 9A-10A modals in index.html")

    # 3. Verify & ensure sw.js caches quiz-bank-{fr,de,es}.json offline
    sw = SW_JS.read_text(encoding="utf-8")
    has_decks_prefix = bool(re.search(r"startsWith\(['\"]/decks/['\"]\)|includes\(['\"]/decks/['\"]\)", sw))
    if not has_decks_prefix and "quiz-bank-fr.json" not in sw:
        sw = sw.replace(
            "'/decks/manifest.json'",
            "'/decks/manifest.json',\n  '/decks/quiz-bank-fr.json',\n  '/decks/quiz-bank-de.json',\n  '/decks/quiz-bank-es.json'",
            1,
        )
        print("[OK] Added explicit quiz-bank-{fr,de,es}.json entries to sw.js")
    else:
        print(f"[OK] sw.js already covers /decks/quiz-bank-*.json offline (decksPrefix={has_decks_prefix})")

    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_JS.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Bumped cache tag to verbavia-{CACHE_TAG}")


E2E_10C_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 10C QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;
let cancelledTts = 0;
global.speechSynthesis = { cancel: () => { cancelledTts += 1; }, getVoices: () => [], addEventListener: () => {} };

const rendered = {};
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  body: { contains: () => true },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  createElement: () => ({ tagName: 'DIV', id: '', className: '', innerHTML: '', textContent: '', style: {}, classList: { add: () => {}, remove: () => {}, toggle: () => {} }, querySelector: () => null, remove: () => {} }),
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: (id) => ({
    set innerHTML(v) { rendered[id] = v; },
    get innerHTML() { return rendered[id] || ''; },
    textContent: '', dataset: {}, style: {},
    classList: { contains: () => true, toggle: () => {}, add: () => {}, remove: () => {} },
    appendChild: () => {}, removeChild: () => {}, focus: () => {}
  })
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
const VV = global.VV;
VV.refreshResumeBanner = () => {};

// 1. listeningMode present in default prefs
VV.saveState = VV.saveState;
delete store[VV.STORAGE_KEY];
VV.loadState();
assert(VV.state.prefs.listeningMode === false, 'listeningMode missing from createDefaultState().prefs');

// 2. progressFingerprint detects Batch 9B-9F changes (no longer ignored by syncNow)
const base = JSON.parse(JSON.stringify(VV.state));
const remWithDrill = JSON.parse(JSON.stringify(base));
remWithDrill.drillStats.genderBest.fr = 18;
assert(VV.mergeFullStates(remWithDrill, base, null).localHasNewerData === true, 'drillStats edit was NOT detected by progressFingerprint!');

const remWithReader = JSON.parse(JSON.stringify(base));
remWithReader.readerProgress['fr-r-a1'] = { completedAt: '2026-12-30T10:00:00Z', score: 2, total: 2 };
assert(VV.mergeFullStates(remWithReader, base, null).localHasNewerData === true, 'readerProgress edit on empty remote was NOT detected!');
const nonEmptyRemote = JSON.parse(JSON.stringify(base));
nonEmptyRemote.srs = { 'fr-a1-0001': { status: 'mastered', reps: 4, goodCount: 3, lastRated: '2026-12-30T08:00:00Z' } };
const locWithDrill = JSON.parse(JSON.stringify(nonEmptyRemote));
locWithDrill.drillStats.genderBest.fr = 18;
assert(VV.mergeFullStates(locWithDrill, nonEmptyRemote, null).localHasNewerData === true, 'drillStats edit on non-empty remote was NOT detected by progressFingerprint!');

// 3. Timestamped verbStats.missed prevents healed weak verb resurrection
const locHealed = JSON.parse(JSON.stringify(base));
locHealed.verbStats.missed = {};
locHealed.verbStats.missedUpdatedAt = { 'fr-aller:Passé composé': '2026-12-30T12:00:00Z' };
const remOldMiss = JSON.parse(JSON.stringify(base));
remOldMiss.verbStats.missed = { 'fr-aller:Passé composé': 2 };
remOldMiss.verbStats.missedUpdatedAt = {};
const mVerb = VV.mergeFullStates(locHealed, remOldMiss, null).merged;
assert(!mVerb.verbStats.missed['fr-aller:Passé composé'], 'Healed weak verb resurrected during cloud merge!');

// 4. readerQueueMeta removal tombstone prevents popped reader card resurrection
const locPopped = JSON.parse(JSON.stringify(base));
locPopped.readerQueue = [];
locPopped.readerQueueMeta = { 'fr-a1-0010': { action: 'remove', ts: new Date().toISOString() } };
const remStillQueued = JSON.parse(JSON.stringify(base));
remStillQueued.readerQueue = ['fr-a1-0010'];
remStillQueued.readerQueueMeta = {};
const mRq = VV.mergeFullStates(locPopped, remStillQueued, null).merged;
assert(!mRq.readerQueue.includes('fr-a1-0010'), 'Popped readerQueue card resurrected during cloud merge!');

// 5. 60-day errorLogGate graduated tombstone pruning
const oldIso = new Date(Date.now() - 75 * 86400000).toISOString();
const recentIso = new Date(Date.now() - 10 * 86400000).toISOString();
const locGate = JSON.parse(JSON.stringify(base));
locGate.errorLogGate = {
  'fr-a1-0001': { id: 'fr-a1-0001', lang: 'fr', level: 'A1', stage: 'graduated', graduatedAt: oldIso, lastTestedAt: oldIso, failCount: 1 },
  'fr-a1-0002': { id: 'fr-a1-0002', lang: 'fr', level: 'A1', stage: 'graduated', graduatedAt: recentIso, lastTestedAt: recentIso, failCount: 1 },
  'fr-a1-0003': { id: 'fr-a1-0003', lang: 'fr', level: 'A1', stage: 'day1', dueDate: '2026-12-31', loggedAt: oldIso, failCount: 1 }
};
const mGate = VV.mergeFullStates(locGate, base, null).merged;
assert(!mGate.errorLogGate['fr-a1-0001'], '75-day-old graduated tombstone was NOT pruned');
assert(mGate.errorLogGate['fr-a1-0002'] && mGate.errorLogGate['fr-a1-0003'], 'Recent tombstone or active entry was wrongly pruned');

// 6. Single-write coalescing: VV.rateCard('again') writes localStorage EXACTLY 1 time
let writeCount = 0;
const origSet = global.localStorage.setItem;
global.localStorage.setItem = (k, v) => { if (k === VV.STORAGE_KEY) writeCount += 1; return origSet(k, v); };
VV.rateCard('fr-a1-0055', 'again');
global.localStorage.setItem = origSet;
assert(writeCount === 1, `Expected 1 localStorage write for Again rating, got ${writeCount}`);

// 7. Leech Clinic cure advances Error Log Gate entry day1 -> day3
VV.state.errorLogGate['fr-a1-0055'] = { id: 'fr-a1-0055', lang: 'fr', level: 'A1', stage: 'day1', dueDate: '2026-12-31', failCount: 3 };
const cured = VV.errorLogGate.creditExternalCure('fr-a1-0055', '2026-12-30');
assert(cured && cured.stage === 'day3', 'creditExternalCure did not advance day1 -> day3');

// 8. VV.stopAllAudio() cancels TTS & stops shadowing/timers/media cleanly
let stoppedSh = false, stoppedDr = false, stoppedEc = false;
VV.shadowing.stop = () => { stoppedSh = true; };
VV.drillsApp.stopTimers = () => { stoppedDr = true; };
VV.examCoach.stopSpeakingMedia = () => { stoppedEc = true; };
VV.stopAllAudio();
assert(cancelledTts >= 1 && stoppedSh && stoppedDr && stoppedEc, 'VV.stopAllAudio() missed a media controller');

// 9. All 10 modals in index.html carry role="dialog" & aria-modal="true"
const html = fs.readFileSync('C:/VerbaVia/index.html', 'utf8');
['modal-mastery','modal-checkpoint','modal-sync','modal-confirm-submit','modal-error-gate','modal-units-clinic','modal-exam-coach','modal-readers','modal-drills','modal-leech-clinic'].forEach((mid) => {
  const m = html.match(new RegExp(`<div\\s+id="${mid}"[^>]*>`));
  assert(m && m[0].includes('role="dialog"') && m[0].includes('aria-modal="true"'), `Modal ${mid} missing dialog ARIA attributes`);
});

console.log('[PASS] Batch 10C QA PASSED: prefs.listeningMode, full fingerprint, timestamped verb heals & readerQueue tombstones, 60d pruning, 1-write save batching, Leech->Gate credit, stopAllAudio & 10/10 ARIA modals verified!');
process.exit(0);
'''


def verify_all():
    for rel in (
        "sw.js", "js/state.js", "js/id-migration-v7d.js", "js/retention-engine.js",
        "js/active-drills.js", "js/graded-readers.js", "js/exam-coach.js",
        "js/units-confusables.js", "js/shadowing-coach.js", "js/cloze-traps.js",
        "js/error-log-gate.js", "js/app-core.js", "js/app-exams.js"
    ):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_10C_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 10C E2E failed:\n{ut.stderr}")


def main():
    patch_state_js()
    patch_active_drills_js()
    patch_graded_readers_js()
    patch_retention_engine_js()
    patch_app_core_js()
    patch_error_log_gate_js()
    patch_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 10C COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()