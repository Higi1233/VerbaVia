#!/usr/bin/env python3
r"""
VerbaVia Batch 8B:
  1. Seamless Infinite Auto-Scroll Loop for the Verb Conjugation Scrollbox (FR 96 / DE 78 / ES 96)
     with pause-on-hover/touch/wheel + Loop ON/Paused toggle + zero background CPU when unflipped.
  2. 0.75x Slow Audio buttons on Flashcard Front, Back Word & Example sentences.
  3. Consistent Gender Color-Coding (Blue=Masc, Rose=Fem, Emerald=Neut, Violet=Plural) across Flashcards & Explorer.
  4. Home Daily Goal Ring, 1-Tap Continue Session CTA & 15-Second Beginner Path Picker.
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
CSS_PATH = ROOT / "css" / "app.css"
CORE_PATH = ROOT / "js" / "app-core.js"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261227b8b"


# ---------------------------------------------------------------------------
# 1. PATCH css/app.css (GENDER COLOR CODING + SMOOTH LOOP SCROLL MASK)
# ---------------------------------------------------------------------------
BATCH8B_CSS = """
/* === BATCH 8B: Gender Color-Coding & Auto-Scroll Fade Mask === */
.vv-g-m { color: #38bdf8; }
.vv-g-f { color: #fb7185; }
.vv-g-n { color: #34d399; }
.vv-g-pl { color: #a78bfa; }
html:not(.dark) .vv-g-m { color: #0284c7; }
html:not(.dark) .vv-g-f { color: #e11d48; }
html:not(.dark) .vv-g-n { color: #059669; }
html:not(.dark) .vv-g-pl { color: #7c3aed; }

.vv-card-accent-m { border-top: 3px solid rgba(56, 189, 248, 0.75) !important; }
.vv-card-accent-f { border-top: 3px solid rgba(251, 113, 133, 0.75) !important; }
.vv-card-accent-n { border-top: 3px solid rgba(52, 211, 153, 0.75) !important; }
.vv-card-accent-pl { border-top: 3px solid rgba(167, 139, 250, 0.75) !important; }

.vv-conj-scroll {
  scroll-behavior: auto !important;
  mask-image: linear-gradient(to bottom, transparent 0%, black 7%, black 93%, transparent 100%);
  -webkit-mask-image: linear-gradient(to bottom, transparent 0%, black 7%, black 93%, transparent 100%);
}
"""


def patch_css():
    css = CSS_PATH.read_text(encoding="utf-8")
    marker = "/* === BATCH 8B: Gender Color-Coding"
    if marker in css:
        css = css[:css.index(marker)].rstrip() + "\n" + BATCH8B_CSS.lstrip()
    else:
        css = css.rstrip() + "\n\n" + BATCH8B_CSS.lstrip()
    CSS_PATH.write_text(css, encoding="utf-8", newline="\n")
    print("[OK] Patched css/app.css (Gender color-coding & conjugation loop fade mask)")


# ---------------------------------------------------------------------------
# 2. PATCH js/app-core.js
# ---------------------------------------------------------------------------
HOME_BEGINNER_HUB_IIFE = r'''
/* === BATCH 8B: BEGINNER ONBOARDING, DAILY GOAL RING & GENDER HELPERS === */
(function () {
  const VV = window.VV;
  if (!VV || VV._b8bLoaded) return;
  VV._b8bLoaded = true;

  VV.genderKey = function (gender, article) {
    const g = String(gender || '').trim().toLowerCase();
    const a = String(article || '').trim().toLowerCase();
    if (g === 'm' || g === 'masc' || a === 'le' || a === 'der' || a === 'el') return 'm';
    if (g === 'f' || g === 'fem' || a === 'la') return 'f';
    if (g === 'n' || g === 'neut' || a === 'das') return 'n';
    if (g === 'pl' || g === 'plural' || a === 'les' || a === 'los' || a === 'las') return 'pl';
    if (a === 'die') return g === 'pl' ? 'pl' : 'f';
    return '';
  };

  VV.genderTextClass = function (gender, article) {
    const k = VV.genderKey(gender, article);
    return k ? `vv-g-${k}` : 'text-slate-400';
  };

  VV.genderCardAccentClass = function (gender, article) {
    const k = VV.genderKey(gender, article);
    return k ? `vv-card-accent-${k}` : '';
  };

  const TRACKS = {
    beginner: {
      label: 'Total Beginner (A1)',
      short: 'Beginner A1',
      desc: 'Start at A1 with color-coded genders, slow audio hints & 15 cards/day.',
      level: 'A1',
      dailyGoal: 15,
      prefs: { showIPA: true, showGender: true, maskArticles: false, immersionB1Plus: false, batchSize: 20 }
    },
    intermediate: {
      label: 'Intermediate (B1)',
      short: 'Intermediate B1',
      desc: 'Build fluency at B1 with 25 reviews/day & sentence checkpoints.',
      level: 'B1',
      dailyGoal: 25,
      prefs: { showIPA: true, showGender: true, maskArticles: false, immersionB1Plus: false, batchSize: 20 }
    },
    exam: {
      label: 'Exam Prep (B2+)',
      short: 'Exam Prep B2+',
      desc: 'DELF/Goethe/DELE mode with masked articles, B1+ immersion & 35/day.',
      level: 'B2',
      dailyGoal: 35,
      prefs: { showIPA: true, showGender: true, maskArticles: true, immersionB1Plus: true, batchSize: 50 }
    }
  };

  VV.applyOnboardingTrack = function (trackKey, launchStudy) {
    const t = TRACKS[trackKey];
    if (!t || !VV.state) return;
    VV.state.prefs = Object.assign({}, VV.state.prefs || {}, t.prefs, {
      onboardingTrack: trackKey,
      dailyGoal: t.dailyGoal
    });
    const lang = typeof VV.getLang === 'function' ? VV.getLang() : 'fr';
    if (typeof VV.setLevel === 'function') VV.setLevel(t.level, lang);
    if (typeof VV.saveState === 'function') VV.saveState();
    VV._showTrackPicker = false;
    if (typeof VV.toast === 'function') VV.toast(`Path set to ${t.label} (${lang.toUpperCase()} ${t.level})`, 'success');
    if (launchStudy && VV.router) {
      VV.router.navigate(`/${VV.router.slugFor(lang)}/${t.level.toLowerCase()}`);
    } else if (typeof VV.renderHome === 'function') {
      VV.renderHome();
    }
  };

  function injectHomeBeginnerHub() {
    const home = document.getElementById('view-home');
    if (!home) return;

    const existing = document.getElementById('vv-home-daily-hub');
    if (existing && existing.parentNode) existing.parentNode.removeChild(existing);

    const lang = typeof VV.getLang === 'function' ? VV.getLang() : 'fr';
    const level = typeof VV.getLevel === 'function' ? VV.getLevel(lang) : 'A1';
    const meta = (VV.LANG_META && VV.LANG_META[lang]) || { name: 'French' };
    const slug = (VV.router && typeof VV.router.slugFor === 'function') ? VV.router.slugFor(lang) : 'french';
    const prefs = (VV.state && VV.state.prefs) || {};

    const todayISO = typeof VV.todayISO === 'function' ? VV.todayISO() : new Date().toISOString().slice(0, 10);
    const todayDone = Number((VV.state && VV.state.dailyReviews && VV.state.dailyReviews[todayISO]) || 0);
    const dailyGoal = Number(prefs.dailyGoal || 20);
    const goalPct = Math.min(100, Math.round((todayDone / Math.max(1, dailyGoal)) * 100));
    const goalMet = todayDone >= dailyGoal;
    const radius = 25;
    const circ = 2 * Math.PI * radius;
    const dashOffset = (circ * (1 - goalPct / 100)).toFixed(1);

    const cpCount = typeof VV.getCheckpointCount === 'function' ? VV.getCheckpointCount(lang) : 0;
    const cpTarget = Number(VV.CHECKPOINT_TARGET || 25);
    const streak = Number((VV.state && VV.state.streak && VV.state.streak.count) || 1);
    const trackedCount = VV.state && VV.state.srs ? Object.keys(VV.state.srs).length : 0;

    const activeTrack = prefs.onboardingTrack && TRACKS[prefs.onboardingTrack] ? TRACKS[prefs.onboardingTrack] : null;
    const showPicker = Boolean(VV._showTrackPicker) || (!activeTrack && trackedCount === 0);

    const pickerHtml = showPicker
      ? `<div id="vv-onboarding-picker" class="mt-3 pt-3 border-t border-slate-200/70 dark:border-slate-800 space-y-2.5">
           <div class="flex items-center justify-between gap-2">
             <span class="text-[11px] font-mono uppercase tracking-wider text-amber-500 font-bold">Quick Start · Pick Your Learning Path</span>
             ${(activeTrack || trackedCount > 0) ? '<button type="button" id="vv-btn-hide-picker" class="text-[11px] text-slate-400 hover:text-amber-500">Close</button>' : ''}
           </div>
           <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
             ${Object.entries(TRACKS).map(([key, tr]) => {
               const sel = prefs.onboardingTrack === key ? 'border-amber-500 bg-amber-500/10' : 'border-slate-200 dark:border-slate-800 hover:border-amber-500/60';
               return `
                 <button type="button" data-vv-track="${key}" class="p-3 rounded-xl border text-left transition space-y-1 ${sel}">
                   <div class="text-xs font-bold text-slate-900 dark:text-slate-100">${VV.escapeHtml(tr.label)}</div>
                   <div class="text-[11px] text-slate-500 dark:text-slate-400 leading-snug">${VV.escapeHtml(tr.desc)}</div>
                 </button>`;
             }).join('')}
           </div>
         </div>`
      : '';

    const hub = document.createElement('section');
    hub.id = 'vv-home-daily-hub';
    hub.className = 'rounded-2xl border border-amber-500/35 bg-white dark:bg-editorial-card p-4 sm:p-5 shadow-sm mb-5';
    hub.innerHTML = `
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div class="flex items-center gap-3.5">
          <div class="relative w-16 h-16 shrink-0 flex items-center justify-center">
            <svg class="w-16 h-16 -rotate-90" viewBox="0 0 64 64" aria-hidden="true">
              <circle cx="32" cy="32" r="${radius}" fill="none" stroke="currentColor" stroke-width="5" class="text-slate-200 dark:text-slate-800"></circle>
              <circle cx="32" cy="32" r="${radius}" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round"
                stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${dashOffset}"
                class="${goalMet ? 'text-emerald-500' : 'text-amber-500'} transition-all duration-500"></circle>
            </svg>
            <div class="absolute inset-0 flex flex-col items-center justify-center leading-none">
              <span class="font-mono text-xs font-bold ${goalMet ? 'text-emerald-500' : 'text-amber-500'}">${todayDone}/${dailyGoal}</span>
              <span class="text-[9px] text-slate-400 mt-0.5">today</span>
            </div>
          </div>
          <div class="space-y-1 min-w-0">
            <div class="flex flex-wrap items-center gap-1.5">
              <span class="text-[10px] font-mono uppercase tracking-widest text-amber-500 font-bold">Daily Study Hub</span>
              <span class="px-1.5 py-0.5 rounded bg-amber-500/15 text-amber-500 font-mono text-[10px] font-bold">${streak}d Streak</span>
              <button type="button" id="vv-btn-toggle-picker" class="px-2 py-0.5 rounded border border-slate-300 dark:border-slate-700 text-[10px] font-mono text-slate-500 dark:text-slate-300 hover:border-amber-500">
                ${activeTrack ? VV.escapeHtml(activeTrack.short) : 'Pick Path'} ▾
              </button>
            </div>
            <div class="font-serif text-lg sm:text-xl font-bold leading-tight">
              ${goalMet ? 'Daily goal hit! Keep your momentum going.' : `Continue ${VV.escapeHtml(meta.name)} ${VV.escapeHtml(level)}`}
            </div>
            <div class="flex flex-wrap items-center gap-2 text-[11px] text-slate-500 dark:text-slate-400">
              <span>Checkpoint: <strong class="text-indigo-400">${cpCount}/${cpTarget}</strong></span>
              <span>·</span>
              <label class="inline-flex items-center gap-1">
                <span>Goal:</span>
                <select id="vv-daily-goal-sel" class="px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-900 border border-slate-300 dark:border-slate-700 text-[11px] font-mono">
                  ${[10, 15, 20, 30, 50].map((g) => `<option value="${g}" ${dailyGoal === g ? 'selected' : ''}>${g}/day</option>`).join('')}
                </select>
              </label>
            </div>
          </div>
        </div>
        <div class="flex flex-wrap sm:flex-nowrap items-center gap-2 shrink-0">
          <button type="button" id="vv-btn-continue-session" class="flex-1 sm:flex-none px-4 py-2.5 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400 transition whitespace-nowrap">
            Continue ${VV.escapeHtml(meta.name)} ${VV.escapeHtml(level)} →
          </button>
          ${cpCount > 0 ? `<button type="button" id="vv-btn-home-cp" class="px-3.5 py-2.5 rounded-xl text-xs font-bold border border-indigo-500/45 bg-indigo-500/10 text-indigo-400 hover:bg-indigo-500/20 transition whitespace-nowrap">Sentence Quiz (${cpCount})</button>` : ''}
        </div>
      </div>
      ${pickerHtml}
    `;

    if (typeof home.prepend === 'function') {
      home.prepend(hub);
    } else if (home.firstChild) {
      home.insertBefore(hub, home.firstChild);
    } else {
      home.appendChild(hub);
    }

    const contBtn = document.getElementById('vv-btn-continue-session');
    if (contBtn) contBtn.onclick = () => { if (VV.router) VV.router.navigate(`/${slug}/${level.toLowerCase()}`); };

    const cpBtn = document.getElementById('vv-btn-home-cp');
    if (cpBtn) cpBtn.onclick = () => { if (VV.checkpointApp) VV.checkpointApp.start(); };

    const goalSel = document.getElementById('vv-daily-goal-sel');
    if (goalSel) {
      goalSel.onchange = () => {
        if (!VV.state.prefs) VV.state.prefs = {};
        VV.state.prefs.dailyGoal = Number(goalSel.value) || 20;
        if (typeof VV.saveState === 'function') VV.saveState();
        injectHomeBeginnerHub();
      };
    }

    const tgl = document.getElementById('vv-btn-toggle-picker');
    if (tgl) tgl.onclick = () => { VV._showTrackPicker = !showPicker; injectHomeBeginnerHub(); };

    const hideBtn = document.getElementById('vv-btn-hide-picker');
    if (hideBtn) hideBtn.onclick = () => { VV._showTrackPicker = false; injectHomeBeginnerHub(); };

    document.querySelectorAll('[data-vv-track]').forEach((b) => {
      b.onclick = () => VV.applyOnboardingTrack(b.dataset.vvTrack, false);
    });
  }

  VV.injectHomeBeginnerHub = injectHomeBeginnerHub;

  if (typeof VV.renderHome === 'function' && !VV.renderHome._b8bWrapped) {
    const origRenderHome = VV.renderHome;
    VV.renderHome = function () {
      const res = origRenderHome.apply(this, arguments);
      if (res && typeof res.then === 'function') {
        return res.then((v) => { injectHomeBeginnerHub(); return v; });
      }
      injectHomeBeginnerHub();
      return res;
    };
    VV.renderHome._b8bWrapped = true;
  }

  if (typeof document !== 'undefined' && document.addEventListener) {
    document.addEventListener('DOMContentLoaded', () => {
      setTimeout(() => {
        const home = document.getElementById('view-home');
        if (home && home.innerHTML && !document.getElementById('vv-home-daily-hub')) {
          injectHomeBeginnerHub();
        }
      }, 60);
    });
  }
})();
'''


def patch_app_core():
    core = CORE_PATH.read_text(encoding="utf-8")

    # Strip previous Batch 8B appended block if re-running (idempotent)
    b8b_marker = "/* === BATCH 8B: BEGINNER ONBOARDING"
    if b8b_marker in core:
        core = core[:core.index(b8b_marker)].rstrip() + "\n"

    # 1. Add conjAutoScroll + _conjLoopRaf state flags to VV.flashcardsApp
    if "conjAutoScroll:" not in core:
        old_state = "conjRandomOrder: true, _conjCacheKey: '', _conjList: [],"
        new_state = "conjRandomOrder: true, conjAutoScroll: true, _conjLoopRaf: null, _conjCacheKey: '', _conjList: [],"
        if old_state not in core:
            raise RuntimeError("Could not locate conjRandomOrder state line in js/app-core.js")
        core = core.replace(old_state, new_state, 1)

    # 2. Add stopConjAutoScroll() & startConjAutoScroll() + hook into flip() and step()
    if "startConjAutoScroll()" not in core:
        old_flip = """    flip() {
      if (!this.currentCard()) return;
      this.flipped = !this.flipped;
      if (VV.sfx) VV.sfx.play('flip');
      const inner = document.getElementById('fc-card-inner');
      if (inner) inner.classList.toggle('is-flipped', this.flipped);
    },"""
        new_flip = """    stopConjAutoScroll() {
      if (this._conjLoopRaf && typeof cancelAnimationFrame === 'function') {
        cancelAnimationFrame(this._conjLoopRaf);
      }
      this._conjLoopRaf = null;
    },

    startConjAutoScroll() {
      this.stopConjAutoScroll();
      if (!this.conjAutoScroll || !this.flipped) return;
      const box = document.getElementById('fc-conj-scroll');
      if (!box || typeof requestAnimationFrame !== 'function') return;

      let paused = false;
      let resumeAt = 0;
      let lastTs = 0;
      let frac = 0;

      const nowMs = () => (typeof performance !== 'undefined' && performance.now ? performance.now() : Date.now());
      if (typeof box.addEventListener === 'function' && !box._vvLoopBound) {
        box._vvLoopBound = true;
        box.addEventListener('mouseenter', () => { paused = true; }, { passive: true });
        box.addEventListener('mouseleave', () => { paused = false; }, { passive: true });
        box.addEventListener('touchstart', () => { paused = true; }, { passive: true });
        box.addEventListener('touchend', () => { paused = false; resumeAt = nowMs() + 2000; }, { passive: true });
        box.addEventListener('touchcancel', () => { paused = false; resumeAt = nowMs() + 2000; }, { passive: true });
        box.addEventListener('wheel', () => { resumeAt = nowMs() + 2000; }, { passive: true });
      }

      const tick = (ts) => {
        if (!this.conjAutoScroll || !this.flipped) {
          this._conjLoopRaf = null;
          return;
        }
        if (typeof document !== 'undefined' && document.body && typeof document.body.contains === 'function' && !document.body.contains(box)) {
          this._conjLoopRaf = null;
          return;
        }
        if (VV.currentView && VV.currentView !== 'flashcards') {
          this._conjLoopRaf = null;
          return;
        }
        if (!lastTs) lastTs = ts;
        const dt = Math.min(100, Math.max(0, ts - lastTs));
        lastTs = ts;

        const firstSet = typeof box.querySelector === 'function' ? box.querySelector('.vv-conj-set') : null;
        const loopHeight = (firstSet && firstSet.offsetHeight > 0) ? firstSet.offsetHeight : (box.scrollHeight / 2);

        if (!paused && ts >= resumeAt && loopHeight > 10 && box.scrollHeight > box.clientHeight + 2) {
          frac += (dt * 28) / 1000;
          if (frac >= 1) {
            const px = Math.floor(frac);
            frac -= px;
            box.scrollTop += px;
            if (box.scrollTop >= loopHeight) {
              box.scrollTop -= loopHeight;
            }
          }
        }
        this._conjLoopRaf = requestAnimationFrame(tick);
      };
      this._conjLoopRaf = requestAnimationFrame(tick);
    },

    flip() {
      if (!this.currentCard()) return;
      this.flipped = !this.flipped;
      if (VV.sfx) VV.sfx.play('flip');
      const inner = document.getElementById('fc-card-inner');
      if (inner) inner.classList.toggle('is-flipped', this.flipped);
      if (this.flipped) this.startConjAutoScroll();
      else this.stopConjAutoScroll();
    },"""
        if old_flip not in core:
            raise RuntimeError("Could not locate flip() in VV.flashcardsApp")
        core = core.replace(old_flip, new_flip, 1)

    # Ensure render() stops any previous loop cleanly before rebuilding DOM
    old_render_head = """    render() {
      const root = document.getElementById('view-flashcards');"""
    new_render_head = """    render() {
      this.stopConjAutoScroll();
      const root = document.getElementById('view-flashcards');"""
    if "this.stopConjAutoScroll();\n      const root = document.getElementById('view-flashcards');" not in core:
        if old_render_head not in core:
            raise RuntimeError("Could not locate render() head in VV.flashcardsApp")
        core = core.replace(old_render_head, new_render_head, 1)

    # 3. Replace conjBlockHtml builder with seamless looping dual-track + Loop ON/Paused button
    conj_pat = re.compile(
        r"        // Full randomized conjugation vertical scroll[\s\S]*?(?=\n        const meaningBlock = showEnglish)"
    )
    new_conj_block = r'''        // Full randomized conjugation vertical scroll on seamless loop inside Meaning segment (FR/DE/ES)
        let conjBlockHtml = '';
        if ((posLabel === 'VERB' || String(card.gender || '').toLowerCase() === 'verb') && VV.verbConjugator) {
          const cKey = `${card.id}:${this.conjRandomOrder ? 'R' : 'O'}`;
          if (this._conjCacheKey !== cKey) {
            this._conjCacheKey = cKey;
            this._conjList = this.conjRandomOrder
              ? VV.verbConjugator.getRandomizedForms(card.lang, card.word)
              : VV.verbConjugator.getAllForms(card.lang, card.word);
          }
          const conjItems = this._conjList || [];
          if (conjItems.length) {
            const rows = conjItems.map((it) => `
              <div class="flex items-center justify-between gap-2 py-1.5 px-2.5 border-b last:border-b-0 border-slate-200/60 dark:border-slate-800/80 text-xs">
                <span class="font-medium text-slate-800 dark:text-slate-100 truncate">${VV.escapeHtml(it.form)}</span>
                <div class="flex items-center gap-1.5 shrink-0">
                  <span class="px-1.5 py-0.5 rounded bg-indigo-500/10 text-indigo-500 dark:text-indigo-300 font-mono text-[9px]">${VV.escapeHtml(it.tense)}</span>
                  <button type="button" data-conj-speak="${VV.escapeHtml(it.form)}" class="px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-700 hover:border-amber-500 text-[10px]" title="Pronounce">\u25b6</button>
                </div>
              </div>`).join('');
            const loopBtnCls = this.conjAutoScroll
              ? 'border-emerald-500/45 bg-emerald-500/15 text-emerald-500'
              : 'border-slate-300 dark:border-slate-700 text-slate-400';
            conjBlockHtml = `
              <div id="fc-conj-box" data-no-flip="1" class="mt-2.5 rounded-xl border border-indigo-500/30 bg-slate-50/90 dark:bg-slate-950/70 overflow-hidden">
                <div class="flex flex-wrap items-center justify-between gap-1.5 px-2.5 py-1.5 border-b border-slate-200/70 dark:border-slate-800 bg-indigo-500/[0.06]">
                  <span class="text-[10px] font-mono font-bold uppercase tracking-wider text-indigo-500 dark:text-indigo-300">Conjugations (${conjItems.length} · ${this.conjRandomOrder ? 'Randomized' : 'Ordered'})</span>
                  <div class="flex items-center gap-1">
                    <button type="button" id="fc-btn-conj-loop" class="px-2 py-0.5 rounded text-[10px] font-semibold border ${loopBtnCls}">${this.conjAutoScroll ? 'Loop ON' : 'Paused'}</button>
                    <button type="button" id="fc-btn-conj-shuffle" class="px-2 py-0.5 rounded text-[10px] font-semibold border border-indigo-500/35 text-indigo-500 dark:text-indigo-300 hover:bg-indigo-500/15">Shuffle</button>
                    <button type="button" id="fc-btn-conj-mode" class="px-2 py-0.5 rounded text-[10px] font-mono border border-slate-300 dark:border-slate-700 text-slate-500 dark:text-slate-300">${this.conjRandomOrder ? 'Order' : 'Random'}</button>
                  </div>
                </div>
                <div id="fc-conj-scroll" class="vv-conj-scroll">
                  <div class="vv-conj-set">${rows}</div>
                  ${this.conjAutoScroll ? `<div class="vv-conj-set" aria-hidden="true">${rows}</div>` : ''}
                </div>
              </div>`;
          }
        }
'''
    core, n_cj = conj_pat.subn(lambda _m: new_conj_block, core, count=1)
    if n_cj != 1:
        raise RuntimeError("Could not locate conjBlockHtml builder in js/app-core.js")

    # 4. Color-code noun articles & card top accent on Flashcards (Blue=M, Rose=F, Emerald=N, Violet=PL)
    core = core.replace(
        '<span class="text-slate-400 mr-1.5 font-normal">${VV.escapeHtml(card.article)}</span>',
        '<span class="${VV.genderTextClass ? VV.genderTextClass(card.gender, card.article) : \'text-slate-400\'} mr-1.5 font-semibold">${VV.escapeHtml(card.article)}</span>',
    )
    core = core.replace(
        '<span class="text-slate-400 font-normal mr-1">${VV.escapeHtml(card.article)}</span>',
        '<span class="${VV.genderTextClass ? VV.genderTextClass(card.gender, card.article) : \'text-slate-400\'} font-semibold mr-1">${VV.escapeHtml(card.article)}</span>',
    )
    core = core.replace(
        '<div class="card-face rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-editorial-card p-4 sm:p-8 shadow-lg">',
        '<div class="card-face ${prefs.showGender && !(prefs.maskArticles && !this.flipped) && VV.genderCardAccentClass ? VV.genderCardAccentClass(card.gender, card.article) : \'\'} rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-editorial-card p-4 sm:p-8 shadow-lg">',
    )
    # Color-code Explorer articles too
    core = core.replace(
        '<span class="font-normal text-slate-400">${VV.escapeHtml(c.article)} </span>',
        '<span class="font-semibold ${VV.genderTextClass ? VV.genderTextClass(c.gender, c.article) : \'text-slate-400\'}">${VV.escapeHtml(c.article)} </span>',
    )

    # 5. Add 0.75x Slow Audio buttons to Flashcard Front, Back Word & Example sentences
    if "fc-btn-speak-front-slow" not in core:
        old_front_spk = '<button type="button" id="fc-btn-speak-front" class="px-4 py-2 rounded-full text-xs font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Pronounce (${meta.bcp47})</button>'
        new_front_spk = (
            '<div class="inline-flex items-center gap-1.5">'
            + old_front_spk
            + '<button type="button" id="fc-btn-speak-front-slow" class="px-3 py-2 rounded-full text-xs font-mono border border-slate-300 dark:border-slate-700 hover:border-indigo-500 text-indigo-500 dark:text-indigo-300 transition" title="Slow 0.75x">0.75x</button>'
            + '</div>'
        )
        if old_front_spk not in core:
            raise RuntimeError("Could not locate fc-btn-speak-front button")
        core = core.replace(old_front_spk, new_front_spk, 1)

    if "fc-btn-speak-ex-slow" not in core:
        old_ex_spk = '<button type="button" id="fc-btn-speak-ex" class="px-2.5 py-1.5 rounded-lg text-[11px] font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Play <span class="hidden sm:inline">Example (E)</span></button>'
        new_ex_spk = (
            '<div class="flex items-center gap-1">'
            + old_ex_spk
            + '<button type="button" id="fc-btn-speak-ex-slow" class="px-2 py-1.5 rounded-lg text-[11px] font-mono border border-slate-300 dark:border-slate-700 hover:border-indigo-500 text-indigo-500 dark:text-indigo-300 transition" title="Slow 0.75x">0.75x</button>'
            + '</div>'
        )
        if old_ex_spk not in core:
            raise RuntimeError("Could not locate fc-btn-speak-ex button")
        core = core.replace(old_ex_spk, new_ex_spk, 1)

    if "fc-btn-speak-word-back-slow" not in core:
        old_wb_spk = '<button type="button" id="fc-btn-speak-word-back" class="px-2.5 py-1.5 rounded-lg text-[11px] font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Audio <span class="hidden sm:inline">(A)</span></button>'
        new_wb_spk = (
            '<div class="flex items-center gap-1">'
            + old_wb_spk
            + '<button type="button" id="fc-btn-speak-word-back-slow" class="px-2 py-1.5 rounded-lg text-[11px] font-mono border border-slate-300 dark:border-slate-700 hover:border-indigo-500 text-indigo-500 dark:text-indigo-300 transition" title="Slow 0.75x">0.75x</button>'
            + '</div>'
        )
        if old_wb_spk not in core:
            raise RuntimeError("Could not locate fc-btn-speak-word-back button")
        core = core.replace(old_wb_spk, new_wb_spk, 1)

    # 6. Wire Loop toggle, Slow Audio buttons & auto-start loop inside bindEvents()
    if "fc-btn-conj-loop" not in core[core.find("bindEvents()"):]:
        anchor_bind = "bind('fc-btn-conj-shuffle', () => { this._conjCacheKey = ''; this.conjRandomOrder = true; this.render(); });"
        extra_bind = (
            "bind('fc-btn-speak-front-slow', () => { if (card && VV.speakSlow) VV.speakSlow(card.article ? `${card.article} ${card.word}` : card.word, card.lang); });\n"
            "      bind('fc-btn-speak-word-back-slow', () => { if (card && VV.speakSlow) VV.speakSlow(card.article ? `${card.article} ${card.word}` : card.word, card.lang); });\n"
            "      bind('fc-btn-speak-ex-slow', () => { if (card && card.example && VV.speakSlow) VV.speakSlow(card.example, card.lang); });\n"
            "      bind('fc-btn-conj-loop', () => { this.conjAutoScroll = !this.conjAutoScroll; this.render(); });\n"
            "      " + anchor_bind
        )
        if anchor_bind not in core:
            raise RuntimeError("Could not locate fc-btn-conj-shuffle binding in bindEvents()")
        core = core.replace(anchor_bind, extra_bind, 1)

    if "if (this.flipped && this.conjAutoScroll) this.startConjAutoScroll();" not in core:
        end_bind = "document.querySelectorAll('[data-fc-rate]').forEach((b) => { b.onclick = () => this.rate(b.dataset.fcRate); });"
        if end_bind not in core:
            raise RuntimeError("Could not locate data-fc-rate binding in bindEvents()")
        core = core.replace(
            end_bind,
            end_bind + "\n      if (this.flipped && this.conjAutoScroll) this.startConjAutoScroll();",
            1,
        )

    # 7. Append Batch 8B Beginner Hub & Gender Helpers IIFE cleanly
    core = core.rstrip() + "\n\n" + HOME_BEGINNER_HUB_IIFE.lstrip()
    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Upgraded js/app-core.js (Auto-scroll loop, 0.75x Slow Audio, Gender colors, Beginner Home Hub)")


def bump_caches():
    html = INDEX_PATH.read_text(encoding="utf-8")
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_PATH.read_text(encoding="utf-8")
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Bumped index.html & sw.js cache version to verbavia-{CACHE_TAG}")


E2E_8B_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 8B QA FAILED: ' + m); };
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;

// Controllable rAF mock to test real auto-scroll advancement & seamless wraparound
let nextRafId = 1;
const rafQueue = new Map();
global.requestAnimationFrame = (fn) => { const id = nextRafId++; rafQueue.set(id, fn); return id; };
global.cancelAnimationFrame = (id) => { rafQueue.delete(id); };

const rendered = {};
const scrollBoxMock = {
  scrollTop: 0,
  scrollHeight: 400,
  clientHeight: 160,
  querySelector: () => ({ offsetHeight: 200 }),
  addEventListener: () => {}
};
const homePrepended = [];
const homeStub = {
  innerHTML: '<div>hero</div>',
  prepend: (el) => { homePrepended.push(el); }
};
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  body: { contains: () => true },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  createElement: (tag) => ({ tagName: tag.toUpperCase(), id: '', className: '', innerHTML: '', textContent: '', style: {}, classList: { add: () => {}, remove: () => {}, toggle: () => {} }, remove: () => {} }),
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: (id) => {
    if (id === 'fc-conj-scroll') return scrollBoxMock;
    if (id === 'view-home') return homeStub;
    if (id === 'vv-home-daily-hub') return null;
    return {
      set innerHTML(v) { rendered[id] = v; },
      get innerHTML() { return rendered[id] || ''; },
      classList: { toggle: () => {}, add: () => {}, remove: () => {} }, appendChild: () => {}, removeChild: () => {}
    };
  }
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/data-vocab.js');
require('C:/VerbaVia/js/data-verbs.js');
require('C:/VerbaVia/js/verb-conjugator.js');
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;
VV.currentView = 'flashcards';

// 1. Verb card renders duplicated .vv-conj-set tracks + Loop ON + 0.75x slow audio buttons
VV.flashcardsApp.queue = [{
  id: 'fr-a1-0050', lang: 'fr', level: 'A1', word: 'être', pos: 'verb', gender: 'verb', article: '',
  ipa: '/ɛtʁ/', meaning: 'to be', senses: ['to exist'],
  example: 'Vous devez être plus clairs.', exampleEn: 'You must be clearer.', explanation: 'Core irregular verb.'
}];
VV.flashcardsApp.index = 0;
VV.flashcardsApp.totalDeckCards = 800;
VV.flashcardsApp.flipped = false;
VV.flashcardsApp.render();

const fcHtml = rendered['view-flashcards'] || '';
assert(fcHtml.includes('id="fc-conj-scroll"') && fcHtml.includes('Loop ON'), 'Missing loop scroll container or toggle');
const setMatches = fcHtml.match(/class="vv-conj-set"/g) || [];
assert(setMatches.length === 2, 'Expected 2 .vv-conj-set blocks for seamless loop, got ' + setMatches.length);
assert(fcHtml.includes('fc-btn-speak-front-slow') && fcHtml.includes('fc-btn-speak-ex-slow') && fcHtml.includes('fc-btn-speak-word-back-slow'), 'Missing 0.75x slow audio buttons');
assert(rafQueue.size === 0, 'Auto-scroll must NOT burn CPU while card is on front face');

// 2. Flip to back -> rAF starts, advances scrollTop, and wraps seamlessly at loopHeight=200
VV.flashcardsApp.flip();
assert(VV.flashcardsApp.flipped === true && rafQueue.size === 1, 'Auto-scroll did not start upon flip()');
let simTs = 1000;
for (let step = 0; step < 120; step++) {
  const entries = Array.from(rafQueue.entries());
  rafQueue.clear();
  simTs += 100;
  entries.forEach(([_id, fn]) => fn(simTs));
}
assert(scrollBoxMock.scrollTop > 0 && scrollBoxMock.scrollTop < 200, 'Seamless wraparound failed; scrollTop=' + scrollBoxMock.scrollTop);

// 3. Flip back to front -> stops rAF cleanly
VV.flashcardsApp.flip();
assert(rafQueue.size === 0, 'Auto-scroll did not stop when flipped back to front');

// 4. Gender color-coding verification (FR/DE/ES)
assert(VV.genderTextClass('m', 'le') === 'vv-g-m', 'Masculine color class failed');
assert(VV.genderTextClass('f', 'la') === 'vv-g-f', 'Feminine color class failed');
assert(VV.genderTextClass('n', 'das') === 'vv-g-n', 'Neuter color class failed');
assert(VV.genderCardAccentClass('n', 'das') === 'vv-card-accent-n', 'Card accent class failed');

// 5. Beginner Home Hub + Onboarding Track application
VV.state.srs = {};
VV.state.prefs.onboardingTrack = '';
VV.injectHomeBeginnerHub();
assert(homePrepended.length >= 1, 'Daily hub was not prepended to #view-home');
const hubHtml = homePrepended[homePrepended.length - 1].innerHTML;
assert(hubHtml.includes('Daily Study Hub') && hubHtml.includes('vv-btn-continue-session'), 'Missing Daily Study Hub or Continue button');
assert(hubHtml.includes('vv-onboarding-picker') && hubHtml.includes('Total Beginner (A1)'), 'Onboarding picker missing for fresh learner');

VV.applyOnboardingTrack('beginner', false);
assert(VV.state.prefs.onboardingTrack === 'beginner' && VV.state.prefs.dailyGoal === 15 && VV.state.prefs.maskArticles === false, 'Onboarding beginner track did not configure prefs');

console.log('[PASS] Batch 8B QA PASSED: Seamless verb auto-scroll loop, 0.75x slow audio, gender colors & Beginner Home Hub verified!');
process.exit(0);
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/verb-conjugator.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_8B_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 8B E2E failed:\n{ut.stderr}")


def main():
    patch_css()
    patch_app_core()
    bump_caches()
    verify_all()
    print(f"\n=== BATCH 8B COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()