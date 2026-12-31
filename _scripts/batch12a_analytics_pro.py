#!/usr/bin/env python3
r"""
VerbaVia Batch 12A: Analytics Dashboard Expansion (js/analytics-pro.js)
- Wraps VV.analyticsApp.render() (sync & async safe) to inject full Batch 9A-11C telemetry:
  1. 7-Day Review Forecast bar chart + inline Daily Cap selector + Inbox Zero stats
  2. Retention Maturity ladder (Stage 1-4 + Fluent 365d+) & Recall Speed latency metrics
  3. Error Log Gate health (Due / Day+1 / Day+3 / Graduated / Relapses / Retention %)
  4. 28-Day Activity Heatmap from VV.state.dailyReviews
  5. Skill Labs & Exam Coach telemetry grid (Drills, Readers, Confusables, Shadowing, Speaking/Writing)
  6. Cross-language FR / DE / ES comparison strip with 1-click switch
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
ANALYTICS_JS = ROOT / "js" / "analytics-pro.js"
INDEX_HTML = ROOT / "index.html"
SW_JS = ROOT / "sw.js"
CACHE_TAG = "20261231b12a"


ANALYTICS_PRO_CODE = r'''/* VerbaVia Batch 12A: Analytics Pro Telemetry Layer (Forecast, Retention Stages, Error Gate, Heatmap & Skill Labs) */
(function () {
  const VV = (window.VV = window.VV || {});
  if (VV.analyticsPro && VV.analyticsPro._v12a) return;

  function pad2(n) { return String(n).padStart(2, '0'); }

  function localDateISO(ms) {
    const d = Number.isFinite(ms) ? new Date(ms) : new Date();
    return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
  }

  function startOfLocalDayMs(ms) {
    const d = Number.isFinite(ms) ? new Date(ms) : new Date();
    return new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
  }

  function esc(s) {
    return typeof VV.escapeHtml === 'function'
      ? VV.escapeHtml(s)
      : String(s == null ? '' : s)
          .replace(/&/g, '&amp;')
          .replace(/</g, '&lt;')
          .replace(/>/g, '&gt;')
          .replace(/"/g, '&quot;');
  }

  function pctStr(num, den) {
    if (!den || den <= 0) return '—';
    return `${Math.round((num / den) * 100)}%`;
  }

  function collectSnapshot(lang, nowMs) {
    const targetLang = String(lang || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
    const now = Number.isFinite(nowMs) ? nowMs : Date.now();
    const st = VV.state || {};
    const srs = st.srs || {};

    // 1. Forecast & Daily Review stats
    const forecast = (VV.dailyReview && typeof VV.dailyReview.getForecast === 'function')
      ? VV.dailyReview.getForecast(targetLang, now)
      : { lang: targetLang, dueToday: 0, dueTodayRaw: 0, cap: 0, totalActiveMastered: 0, fluentCount: 0, totalMastered: 0, days: [] };
    const drStats = st.dailyReviewStats || { clearedTotal: 0, inboxZeroDays: 0, lastZeroDate: null };

    // 2. SRS Retention Stages, Status Breakdown & Recall Latency
    const stages = { s1: 0, s2: 0, s3: 0, s4: 0, fluent: 0 };
    const statuses = { mastered: 0, pending: 0, recovery: 0, learning: 0 };
    let memoCount = 0;
    let leechCount = 0;
    let latCount = 0;
    let latSum = 0;
    let fastCount = 0;
    let slowCount = 0;

    Object.entries(srs).forEach(([rawId, rec]) => {
      if (!rec || typeof rec !== 'object') return;
      const p = typeof VV.parseCardId === 'function' ? VV.parseCardId(rawId) : null;
      if (!p || p.lang !== targetLang) return;

      if (rec.memo && String(rec.memo).trim()) memoCount += 1;
      if (VV.retention && typeof VV.retention.isLeech === 'function' && VV.retention.isLeech(rec)) leechCount += 1;

      if (rec.status === 'mastered') {
        statuses.mastered += 1;
        if (rec.fluent) {
          stages.fluent += 1;
        } else {
          const iv = Math.max(1, Number(rec.intervalDays) || 3);
          if (iv <= 4) stages.s1 += 1;
          else if (iv <= 16) stages.s2 += 1;
          else if (iv <= 75) stages.s3 += 1;
          else stages.s4 += 1;
        }
      } else if (rec.status === 'pending') {
        statuses.pending += 1;
      } else if (rec.status === 'recovery') {
        statuses.recovery += 1;
      } else if (rec.status === 'learning') {
        statuses.learning += 1;
      }

      const lat = Number(rec.lastLatencyMs);
      if (Number.isFinite(lat) && lat > 0 && lat < 120000) {
        latCount += 1;
        latSum += lat;
        if (lat <= 3500) fastCount += 1;
        else if (lat > 8000) slowCount += 1;
      }
    });

    const avgLatencySec = latCount > 0 ? (latSum / latCount / 1000) : null;

    // 3. Error Log Gate per-language & lifetime stats
    const todayIso = localDateISO(now);
    const gateMap = (st.errorLogGate && typeof st.errorLogGate === 'object') ? st.errorLogGate : {};
    const gateLang = { due: 0, day1: 0, day3: 0, graduatedRecent: 0 };
    let gateGlobalDue = 0;

    Object.entries(gateMap).forEach(([rawId, e]) => {
      if (!e || typeof e !== 'object') return;
      const p = typeof VV.parseCardId === 'function' ? VV.parseCardId(rawId) : null;
      const eLang = String(e.lang || (p && p.lang) || '').toLowerCase();
      const isDue = (e.stage === 'day1' || e.stage === 'day3') && e.dueDate && String(e.dueDate) <= todayIso;
      if (isDue) gateGlobalDue += 1;
      if (eLang !== targetLang) return;
      if (isDue) gateLang.due += 1;
      if (e.stage === 'day1') gateLang.day1 += 1;
      else if (e.stage === 'day3') gateLang.day3 += 1;
      else if (e.stage === 'graduated') gateLang.graduatedRecent += 1;
    });

    const gateStats = st.errorLogStats || { graduated: 0, day1Passed: 0, relapses: 0 };
    const gradNum = Number(gateStats.graduated) || 0;
    const d1Num = Number(gateStats.day1Passed) || 0;
    const relNum = Number(gateStats.relapses) || 0;
    const gateRetRate = (gradNum + relNum) > 0
      ? pctStr(gradNum, gradNum + relNum)
      : ((d1Num + relNum) > 0 ? pctStr(d1Num, d1Num + relNum) : '—');

    // 4. 28-Day Review Activity Heatmap
    const dailyMap = st.dailyReviews || {};
    const day0 = startOfLocalDayMs(now);
    const heatmap = [];
    let last7Total = 0;
    let last28Active = 0;
    let peakDayCount = 0;

    for (let i = 27; i >= 0; i--) {
      const ms = day0 - i * 86400000;
      const iso = localDateISO(ms);
      const count = Math.max(0, Number(dailyMap[iso]) || 0);
      if (i < 7) last7Total += count;
      if (count > 0) last28Active += 1;
      if (count > peakDayCount) peakDayCount = count;
      heatmap.push({ iso, count, isToday: i === 0 });
    }

    // 5. Skill Labs & Exam Coach stats
    const drillStats = st.drillStats || {};
    const genderBest = Number(drillStats.genderBest && drillStats.genderBest[targetLang]) || 0;
    const sniperBest = Number(drillStats.sniperBest && drillStats.sniperBest[targetLang]) || 0;

    const missedVerbsMap = (st.verbStats && st.verbStats.missed) || {};
    const weakVerbsRemaining = Object.entries(missedVerbsMap).filter(([k, v]) => {
      return Number(v) > 0 && String(k).toLowerCase().startsWith(`${targetLang}-`);
    }).length;

    const readerProg = st.readerProgress || {};
    const readerTotal = (VV.readersApp && typeof VV.readersApp.getPassages === 'function')
      ? (VV.readersApp.getPassages(targetLang).length || 6)
      : 6;
    const readerDone = Object.keys(readerProg).filter((k) => String(k).toLowerCase().startsWith(`${targetLang}-`)).length;
    const readerQueued = (Array.isArray(st.readerQueue) ? st.readerQueue : []).filter((id) => {
      return String(id).toLowerCase().startsWith(`${targetLang}-`);
    }).length;

    const confMastered = (VV.unitsClinic && typeof VV.unitsClinic.getMasteredPairCount === 'function')
      ? VV.unitsClinic.getMasteredPairCount(targetLang)
      : 0;
    let confAtt = 0;
    let confCor = 0;
    Object.entries(st.confusableStats || {}).forEach(([k, v]) => {
      if (!String(k).toLowerCase().startsWith(`${targetLang}-`)) return;
      confAtt += Number(v && v.attempted) || 0;
      confCor += Number(v && v.correct) || 0;
    });

    const shadow = st.shadowStats || { sessions: 0, highPasses: 0, byLang: {} };
    const shadowLangSessions = Number(shadow.byLang && shadow.byLang[targetLang]) || 0;
    const shadowGlobalSessions = Number(shadow.sessions) || 0;
    const shadowHighPasses = Number(shadow.highPasses) || 0;

    const speakAll = Array.isArray(st.speakingHistory) ? st.speakingHistory : [];
    const speakLang = speakAll.filter((x) => !x || !x.lang || String(x.lang).toLowerCase() === targetLang);
    const writeAll = Array.isArray(st.writingHistory) ? st.writingHistory : [];
    const writeLang = writeAll.filter((x) => !x || !x.lang || String(x.lang).toLowerCase() === targetLang);

    // 6. Cross-Language Snapshot (FR / DE / ES)
    const crossLang = ['fr', 'de', 'es'].map((l) => {
      const f = (VV.dailyReview && typeof VV.dailyReview.getForecast === 'function')
        ? VV.dailyReview.getForecast(l, now)
        : { dueToday: 0, totalActiveMastered: 0, fluentCount: 0, totalMastered: 0 };
      const meta = (VV.LANG_META && VV.LANG_META[l]) || { name: l.toUpperCase() };
      return {
        lang: l,
        name: meta.name,
        activeMastered: f.totalActiveMastered,
        fluent: f.fluentCount,
        totalMastered: f.totalMastered,
        dueToday: f.dueToday
      };
    });

    return {
      lang: targetLang,
      forecast,
      drStats,
      stages,
      statuses,
      memoCount,
      leechCount,
      latency: { count: latCount, avgSec: avgLatencySec, fastPct: pctStr(fastCount, latCount), slowPct: pctStr(slowCount, latCount) },
      gate: { lang: gateLang, globalDue: gateGlobalDue, graduated: gradNum, day1Passed: d1Num, relapses: relNum, retentionRate: gateRetRate },
      heatmap: { days: heatmap, last7Total, last28Active, peakDayCount },
      labs: {
        genderBest,
        sniperBest,
        weakVerbsRemaining,
        readerDone,
        readerTotal,
        readerQueued,
        confMastered,
        confAccuracy: pctStr(confCor, confAtt),
        shadowLangSessions,
        shadowGlobalSessions,
        shadowPassRate: pctStr(shadowHighPasses, shadowGlobalSessions),
        speakCount: speakLang.length,
        speakLatest: speakLang[0] || null,
        writeCount: writeLang.length,
        writeLatest: writeLang[0] || null
      },
      crossLang
    };
  }

  function heatColor(count) {
    if (count <= 0) return 'bg-slate-200/80 dark:bg-slate-800/90';
    if (count < 10) return 'bg-emerald-500/30';
    if (count < 25) return 'bg-emerald-500/55';
    if (count < 50) return 'bg-emerald-500/80';
    return 'bg-amber-500';
  }

  function renderHtml(snap) {
    const meta = (VV.LANG_META && VV.LANG_META[snap.lang]) || { name: snap.lang.toUpperCase() };
    const fc = snap.forecast;
    const maxBar = Math.max(1, ...fc.days.map((d) => Number(d.count) || 0));
    const totalM = Math.max(1, snap.statuses.mastered);

    const stageRows = [
      { lbl: 'Stage 1 · Audio & Gender (≤4d)', val: snap.stages.s1, cls: 'bg-sky-500' },
      { lbl: 'Stage 2 · Context Cloze (5–16d)', val: snap.stages.s2, cls: 'bg-emerald-500' },
      { lbl: 'Stage 3 · Typed Recall (17–75d)', val: snap.stages.s3, cls: 'bg-indigo-500' },
      { lbl: 'Stage 4 · 5s Reflex (76–364d)', val: snap.stages.s4, cls: 'bg-amber-500' },
      { lbl: 'Fluent · Retired (365d+)', val: snap.stages.fluent, cls: 'bg-violet-500' }
    ];

    const forecastBars = fc.days.map((d) => {
      const hPct = d.count > 0 ? Math.max(14, Math.round((d.count / maxBar) * 100)) : 4;
      const isToday = d.offset === 0;
      const barCls = isToday
        ? (d.count > 0 ? 'bg-gradient-to-t from-amber-500 to-orange-400' : 'bg-emerald-500/70')
        : 'bg-indigo-500/70 dark:bg-indigo-400/75';
      return `
        <div class="flex flex-col items-center justify-end gap-1 h-28">
          <span class="text-[10px] font-mono ${isToday ? 'text-amber-500 font-bold' : 'text-slate-500 dark:text-slate-400'}">${d.count}</span>
          <div class="w-full max-w-[34px] flex-1 flex items-end justify-center">
            <div class="w-full rounded-t-lg transition-all ${barCls}" style="height:${hPct}%"></div>
          </div>
          <span class="text-[10px] font-mono uppercase ${isToday ? 'text-amber-500 font-bold' : 'text-slate-400'}">${esc(d.label)}</span>
        </div>`;
    }).join('');

    const heatCells = snap.heatmap.days.map((d) => {
      const ring = d.isToday ? 'ring-2 ring-amber-500' : '';
      return `<div title="${esc(d.iso)}: ${d.count} reviews" class="h-5 rounded-md ${heatColor(d.count)} ${ring} transition"></div>`;
    }).join('');

    const crossCards = snap.crossLang.map((c) => {
      const active = c.lang === snap.lang;
      const cls = active
        ? 'border-amber-500/60 bg-amber-500/[0.08]'
        : 'border-slate-200 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-950/60 hover:border-amber-500/40';
      return `
        <button type="button" data-ap-switch-lang="${esc(c.lang)}" class="text-left rounded-xl border p-3 transition ${cls}">
          <div class="flex items-center justify-between gap-2">
            <span class="font-serif font-bold text-sm">${esc(c.name)}</span>
            <span class="px-1.5 py-0.5 rounded text-[10px] font-mono font-bold ${c.dueToday > 0 ? 'bg-amber-500/20 text-amber-500' : 'bg-emerald-500/15 text-emerald-500'}">${c.dueToday > 0 ? `${c.dueToday} due` : '0 due'}</span>
          </div>
          <div class="mt-1.5 flex items-center gap-3 text-[11px] font-mono text-slate-500 dark:text-slate-400">
            <span><strong class="text-slate-800 dark:text-slate-100">${c.activeMastered.toLocaleString()}</strong> active</span>
            <span><strong class="text-violet-400">${c.fluent.toLocaleString()}</strong> fluent</span>
          </div>
        </button>`;
    }).join('');

    return `
      <div class="space-y-4">
        <!-- Row 1: Cross-Language Overview -->
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5">${crossCards}</div>

        <!-- Row 2: 7-Day Review Forecast + Retention Maturity Ladder -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div class="rounded-2xl border border-amber-500/35 bg-white dark:bg-editorial-card p-4 sm:p-5 space-y-3.5 shadow-sm">
            <div class="flex flex-wrap items-start justify-between gap-2">
              <div>
                <div class="text-[10px] font-mono uppercase tracking-widest text-amber-500 font-bold">Unified Daily Review · 7-Day Forecast</div>
                <div class="text-xs text-slate-500 dark:text-slate-400 mt-0.5">${esc(meta.name)}: <strong class="text-slate-800 dark:text-slate-100">${fc.dueToday}</strong> due today · <strong class="text-emerald-500">${Number(snap.drStats.inboxZeroDays) || 0}</strong> Inbox Zero days · ${Number(snap.drStats.clearedTotal || 0).toLocaleString()} cleared</div>
              </div>
              <div class="flex items-center gap-1.5">
                <select id="ap-cap-select" aria-label="Daily review cap" class="rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-2 py-1 text-[11px] font-mono">
                  <option value="0" ${fc.cap === 0 ? 'selected' : ''}>Cap: Unlimited</option>
                  <option value="50" ${fc.cap === 50 ? 'selected' : ''}>Cap: 50/day</option>
                  <option value="100" ${fc.cap === 100 ? 'selected' : ''}>Cap: 100/day</option>
                  <option value="150" ${fc.cap === 150 ? 'selected' : ''}>Cap: 150/day</option>
                </select>
                <button type="button" id="ap-btn-daily-review" class="px-3 py-1 rounded-lg text-xs font-bold ${fc.dueToday > 0 ? 'bg-amber-500 text-slate-950 hover:bg-amber-400' : 'border border-emerald-500/45 bg-emerald-500/10 text-emerald-500'}">
                  ${fc.dueToday > 0 ? `Review (${fc.dueToday}) →` : 'All Caught Up ✓'}
                </button>
              </div>
            </div>
            <div class="grid grid-cols-7 gap-2 pt-1">${forecastBars}</div>
          </div>

          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 sm:p-5 space-y-3 shadow-sm">
            <div class="flex flex-wrap items-start justify-between gap-2">
              <div>
                <div class="text-[10px] font-mono uppercase tracking-widest text-indigo-400 font-bold">Retention Maturity &amp; Recall Speed</div>
                <div class="text-xs text-slate-500 dark:text-slate-400 mt-0.5">${snap.statuses.mastered.toLocaleString()} mastered · ${snap.statuses.pending} pending quiz · ${snap.statuses.recovery} in 2× recovery</div>
              </div>
              <div class="flex items-center gap-1.5 text-[11px] font-mono">
                <span class="px-2 py-0.5 rounded-lg border border-slate-200 dark:border-slate-800">Avg: <strong>${snap.latency.avgSec !== null ? `${snap.latency.avgSec.toFixed(1)}s` : '—'}</strong></span>
                <span class="px-2 py-0.5 rounded-lg border border-emerald-500/35 bg-emerald-500/10 text-emerald-500">Fast: <strong>${snap.latency.fastPct}</strong></span>
                <span class="px-2 py-0.5 rounded-lg border border-amber-500/35 bg-amber-500/10 text-amber-500">Slow: <strong>${snap.latency.slowPct}</strong></span>
              </div>
            </div>
            <div class="space-y-2">
              ${stageRows.map((r) => {
                const wPct = snap.statuses.mastered > 0 ? Math.round((r.val / totalM) * 100) : 0;
                return `
                  <div class="space-y-1">
                    <div class="flex items-center justify-between text-[11px]">
                      <span class="text-slate-600 dark:text-slate-300">${r.lbl}</span>
                      <span class="font-mono text-slate-500 dark:text-slate-400"><strong class="text-slate-800 dark:text-slate-100">${r.val.toLocaleString()}</strong> (${wPct}%)</span>
                    </div>
                    <div class="h-1.5 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
                      <div class="h-full rounded-full ${r.cls}" style="width:${wPct}%"></div>
                    </div>
                  </div>`;
              }).join('')}
            </div>
            <div class="flex flex-wrap items-center justify-between gap-2 pt-1 border-t border-slate-200/70 dark:border-slate-800 text-[11px]">
              <span class="text-slate-500 dark:text-slate-400">Personal mnemonics saved: <strong class="text-indigo-400">${snap.memoCount}</strong></span>
              <button type="button" id="ap-btn-leech" class="px-2.5 py-1 rounded-lg font-semibold border ${snap.leechCount > 0 ? 'border-rose-500/45 bg-rose-500/10 text-rose-400 hover:bg-rose-500/20' : 'border-slate-300 dark:border-slate-700 text-slate-400'}">Leeches (${snap.leechCount}) →</button>
            </div>
          </div>
        </div>

        <!-- Row 3: Error Log Gate Health + 28-Day Review Activity Heatmap -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 sm:p-5 space-y-3 shadow-sm">
            <div class="flex items-center justify-between gap-2">
              <div>
                <div class="text-[10px] font-mono uppercase tracking-widest text-rose-400 font-bold">Error Log Retention Gate (Day+1 / Day+3)</div>
                <div class="text-xs text-slate-500 dark:text-slate-400 mt-0.5">Graduation retention rate: <strong class="text-emerald-500">${snap.gate.retentionRate}</strong></div>
              </div>
              <button type="button" id="ap-btn-errlog" class="px-3 py-1.5 rounded-lg text-xs font-bold ${snap.gate.globalDue > 0 ? 'bg-rose-500 text-white' : 'border border-amber-500/45 bg-amber-500/10 text-amber-500 hover:bg-amber-500/20'}">
                ${snap.gate.globalDue > 0 ? `Clear Gate (${snap.gate.globalDue})` : 'Inspect Log →'}
              </button>
            </div>
            <div class="grid grid-cols-4 gap-2 text-center">
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">DUE NOW</div><div class="text-lg font-bold ${snap.gate.lang.due > 0 ? 'text-rose-400' : 'text-emerald-500'}">${snap.gate.lang.due}</div></div>
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">DAY+1 / +3</div><div class="text-lg font-bold text-amber-500">${snap.gate.lang.day1} / ${snap.gate.lang.day3}</div></div>
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">GRADUATED</div><div class="text-lg font-bold text-emerald-500">${snap.gate.graduated}</div></div>
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5"><div class="text-[10px] font-mono text-slate-400">RELAPSES</div><div class="text-lg font-bold text-rose-400">${snap.gate.relapses}</div></div>
            </div>
          </div>

          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 sm:p-5 space-y-3 shadow-sm">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div>
                <div class="text-[10px] font-mono uppercase tracking-widest text-emerald-500 font-bold">28-Day Consistency Heatmap</div>
                <div class="text-xs text-slate-500 dark:text-slate-400 mt-0.5"><strong class="text-slate-800 dark:text-slate-100">${snap.heatmap.last28Active}/28</strong> active days · 7d volume: <strong>${snap.heatmap.last7Total.toLocaleString()}</strong> · Peak: <strong>${snap.heatmap.peakDayCount}</strong></div>
              </div>
              <div class="flex items-center gap-1 text-[10px] font-mono text-slate-400">
                <span>Less</span>
                <span class="w-3 h-3 rounded bg-slate-200/80 dark:bg-slate-800"></span>
                <span class="w-3 h-3 rounded bg-emerald-500/30"></span>
                <span class="w-3 h-3 rounded bg-emerald-500/65"></span>
                <span class="w-3 h-3 rounded bg-amber-500"></span>
                <span>More</span>
              </div>
            </div>
            <div class="grid grid-cols-14 gap-1.5" style="grid-template-columns:repeat(14,minmax(0,1fr))">${heatCells}</div>
          </div>
        </div>

        <!-- Row 4: Skill Labs & Exam Coach Telemetry -->
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 sm:p-5 space-y-3 shadow-sm">
          <div class="text-[10px] font-mono uppercase tracking-widest text-sky-400 font-bold">${esc(meta.name)} Skill Labs &amp; Output Telemetry</div>
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-2.5 text-xs">
            <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-3 flex flex-col justify-between gap-2">
              <div>
                <div class="text-[10px] font-mono uppercase text-sky-400 font-bold">Active Drills</div>
                <div class="mt-1 space-y-0.5 text-slate-600 dark:text-slate-300">
                  <div>Gender Blitz Best: <strong class="text-amber-500">${snap.labs.genderBest}</strong></div>
                  <div>Verb Sniper Best: <strong class="text-emerald-500">${snap.labs.sniperBest}</strong></div>
                  <div>Weak Verbs Left: <strong>${snap.labs.weakVerbsRemaining}</strong></div>
                </div>
              </div>
              <button type="button" id="ap-btn-drills" class="w-full py-1.5 rounded-lg text-[11px] font-semibold border border-sky-500/40 bg-sky-500/10 text-sky-400 hover:bg-sky-500/20">Open Drills →</button>
            </div>

            <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-3 flex flex-col justify-between gap-2">
              <div>
                <div class="text-[10px] font-mono uppercase text-emerald-400 font-bold">i+1 Micro-Readers</div>
                <div class="mt-1 space-y-0.5 text-slate-600 dark:text-slate-300">
                  <div>Completed: <strong class="text-emerald-500">${snap.labs.readerDone}/${snap.labs.readerTotal}</strong></div>
                  <div>Queued to Cards: <strong class="text-sky-400">${snap.labs.readerQueued}</strong></div>
                </div>
              </div>
              <button type="button" id="ap-btn-readers" class="w-full py-1.5 rounded-lg text-[11px] font-semibold border border-emerald-500/40 bg-emerald-500/10 text-emerald-400 hover:bg-emerald-500/20">Open Readers →</button>
            </div>

            <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-3 flex flex-col justify-between gap-2">
              <div>
                <div class="text-[10px] font-mono uppercase text-rose-400 font-bold">Confusables Clinic</div>
                <div class="mt-1 space-y-0.5 text-slate-600 dark:text-slate-300">
                  <div>Pairs Mastered: <strong class="text-amber-500">${snap.labs.confMastered}/8</strong></div>
                  <div>Clinic Accuracy: <strong>${snap.labs.confAccuracy}</strong></div>
                </div>
              </div>
              <button type="button" id="ap-btn-confusables" class="w-full py-1.5 rounded-lg text-[11px] font-semibold border border-rose-500/40 bg-rose-500/10 text-rose-400 hover:bg-rose-500/20">Open Clinic →</button>
            </div>

            <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-3 flex flex-col justify-between gap-2">
              <div>
                <div class="text-[10px] font-mono uppercase text-teal-400 font-bold">Shadowing Coach</div>
                <div class="mt-1 space-y-0.5 text-slate-600 dark:text-slate-300">
                  <div>${esc(meta.name)} Takes: <strong class="text-teal-400">${snap.labs.shadowLangSessions}</strong></div>
                  <div>High-Pass Rate: <strong>${snap.labs.shadowPassRate}</strong></div>
                  <div class="text-[10px] text-slate-400">All langs: ${snap.labs.shadowGlobalSessions}</div>
                </div>
              </div>
              <button type="button" id="ap-btn-units" class="w-full py-1.5 rounded-lg text-[11px] font-semibold border border-teal-500/40 bg-teal-500/10 text-teal-400 hover:bg-teal-500/20">Guided Units →</button>
            </div>

            <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-3 flex flex-col justify-between gap-2">
              <div>
                <div class="text-[10px] font-mono uppercase text-amber-400 font-bold">Speaking &amp; Essay</div>
                <div class="mt-1 space-y-0.5 text-slate-600 dark:text-slate-300">
                  <div>Speaking Mocks: <strong class="text-amber-500">${snap.labs.speakCount}</strong></div>
                  <div>Graded Essays: <strong class="text-indigo-400">${snap.labs.writeCount}</strong></div>
                  ${snap.labs.writeLatest && snap.labs.writeLatest.score !== undefined ? `<div class="text-[10px] text-slate-400">Last essay: ${esc(snap.labs.writeLatest.score)}/25</div>` : ''}
                </div>
              </div>
              <button type="button" id="ap-btn-exam-coach" class="w-full py-1.5 rounded-lg text-[11px] font-semibold border border-amber-500/40 bg-amber-500/10 text-amber-500 hover:bg-amber-500/20">Exam Coach →</button>
            </div>
          </div>
        </div>
      </div>`;
  }

  VV.analyticsPro = {
    _v12a: true,
    _seq: 0,
    collectSnapshot,
    renderHtml,

    inject(langOverride) {
      const root = typeof document !== 'undefined' && document.getElementById('view-analytics');
      if (!root) return null;

      const old = document.getElementById('vv-analytics-pro');
      if (old && typeof old.remove === 'function') old.remove();

      const lang = String(langOverride || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
      const level = typeof VV.getLevel === 'function' ? VV.getLevel(lang) : 'A1';
      const snap = collectSnapshot(lang);

      const box = document.createElement('section');
      box.id = 'vv-analytics-pro';
      box.className = 'my-4';
      box.innerHTML = renderHtml(snap);

      if (typeof root.insertBefore === 'function' && root.children && root.children.length > 0) {
        root.insertBefore(box, root.children[0].nextSibling || null);
      } else if (typeof root.appendChild === 'function') {
        root.appendChild(box);
      }

      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      bind('ap-btn-daily-review', () => { if (VV.dailyReview) VV.dailyReview.open(lang); });
      bind('ap-btn-errlog', () => { if (VV.errorLogGate) VV.errorLogGate.openInspector(lang); });
      bind('ap-btn-drills', () => { if (VV.drillsApp) VV.drillsApp.open('blitz', lang); });
      bind('ap-btn-readers', () => { if (VV.readersApp) VV.readersApp.open(lang); });
      bind('ap-btn-confusables', () => { if (VV.unitsClinic) VV.unitsClinic.open('confusables', lang); });
      bind('ap-btn-units', () => { if (VV.unitsClinic) VV.unitsClinic.open('units', lang); });
      bind('ap-btn-exam-coach', () => { if (VV.examCoach) VV.examCoach.open('speaking', lang, level); });
      bind('ap-btn-leech', () => {
        if (VV.leechClinic && typeof VV.leechClinic.start === 'function') VV.leechClinic.start(lang);
        else if (VV.retention && VV.retention.leechClinic && typeof VV.retention.leechClinic.open === 'function') VV.retention.leechClinic.open(lang);
      });

      const capSel = document.getElementById('ap-cap-select');
      if (capSel) {
        capSel.onchange = () => {
          if (VV.dailyReview) VV.dailyReview.setDailyCap(Number(capSel.value));
          this.inject(lang);
        };
      }

      if (typeof box.querySelectorAll === 'function') {
        box.querySelectorAll('[data-ap-switch-lang]').forEach((b) => {
          b.onclick = () => {
            if (typeof VV.setLang === 'function') VV.setLang(b.dataset.apSwitchLang);
          };
        });
      }

      return snap;
    }
  };

  // Wrap VV.analyticsApp.render() (supports both sync and async implementations safely)
  if (VV.analyticsApp && typeof VV.analyticsApp.render === 'function' && !VV.analyticsApp.render._v12aWrapped) {
    const origRender = VV.analyticsApp.render.bind(VV.analyticsApp);
    VV.analyticsApp.render = function () {
      const mySeq = ++VV.analyticsPro._seq;
      const out = origRender.apply(VV.analyticsApp, arguments);
      if (out && typeof out.then === 'function') {
        return out.then((val) => {
          if (mySeq === VV.analyticsPro._seq) VV.analyticsPro.inject();
          return val;
        });
      }
      if (mySeq === VV.analyticsPro._seq) VV.analyticsPro.inject();
      return out;
    };
    VV.analyticsApp.render._v12aWrapped = true;
  }
})();
'''


def write_analytics_pro_js():
    ANALYTICS_JS.write_text(ANALYTICS_PRO_CODE.lstrip(), encoding="utf-8", newline="\n")
    print(f"[OK] Wrote js/analytics-pro.js ({ANALYTICS_JS.stat().st_size / 1024:.1f} KB)")


def wire_index_and_sw():
    html = INDEX_HTML.read_text(encoding="utf-8")

    if "analytics-pro.js" not in html:
        tag = f'<script defer src="/js/analytics-pro.js?v={CACHE_TAG}"></script>'
        html, n = re.subn(
            r'(<script(?:\s+defer)?\s+src="/js/daily-review\.js(?:\?v=[\w.-]+)?"></script>)',
            lambda m: m.group(1) + "\n  " + tag,
            html,
            count=1,
        )
        if n != 1:
            raise RuntimeError("Could not locate /js/daily-review.js script tag in index.html")

    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_JS.read_text(encoding="utf-8")
    if "/js/analytics-pro.js" not in sw:
        sw = sw.replace(
            "'/js/daily-review.js",
            f"'/js/analytics-pro.js?v={CACHE_TAG}',\n  '/js/daily-review.js",
            1,
        )
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_JS.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Wired js/analytics-pro.js into index.html & sw.js ({CACHE_TAG})")


E2E_12A_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 12A QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/analytics', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;
global.addEventListener = () => {};
global.removeEventListener = () => {};
global.matchMedia = () => ({ matches: false, addEventListener: () => {}, removeEventListener: () => {} });
global.scrollTo = () => {};
global.requestAnimationFrame = () => 0;
global.cancelAnimationFrame = () => {};
global.speechSynthesis = { cancel: () => {}, getVoices: () => [], addEventListener: () => {} };

let injectedBox = null;
const analyticsRoot = {
  innerHTML: '',
  children: [{ nextSibling: null }],
  insertBefore: (el) => { injectedBox = el; },
  appendChild: (el) => { injectedBox = el; }
};

global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  body: { contains: () => true },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  createElement: (tag) => ({
    tagName: tag.toUpperCase(), id: '', className: '', innerHTML: '', textContent: '', style: {},
    classList: { add: () => {}, remove: () => {}, toggle: () => {} },
    querySelector: () => null, querySelectorAll: () => [], remove: () => {}
  }),
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: (id) => {
    if (id === 'view-analytics') return analyticsRoot;
    if (id === 'vv-analytics-pro') return injectedBox;
    return {
      innerHTML: '', textContent: '', dataset: {}, style: {}, scrollTop: 0,
      classList: { contains: () => true, toggle: () => {}, add: () => {}, remove: () => {} },
      appendChild: () => {}, removeChild: () => {}, querySelectorAll: () => [], addEventListener: () => {}
    };
  }
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/id-migration-v7d.js');
require('C:/VerbaVia/js/retention-engine.js');
require('C:/VerbaVia/js/data-vocab.js');
require('C:/VerbaVia/js/data-verbs.js');
require('C:/VerbaVia/js/verb-conjugator.js');
require('C:/VerbaVia/js/conj-translator.js');
require('C:/VerbaVia/js/active-drills.js');
require('C:/VerbaVia/js/graded-readers.js');
require('C:/VerbaVia/js/exam-coach.js');
require('C:/VerbaVia/js/units-confusables.js');
require('C:/VerbaVia/js/shadowing-coach.js');
require('C:/VerbaVia/js/cloze-traps.js');
require('C:/VerbaVia/js/app-core.js');
require('C:/VerbaVia/js/error-log-gate.js');
require('C:/VerbaVia/js/daily-review.js');
require('C:/VerbaVia/js/analytics-pro.js');

const VV = global.VV;
const NOW = new Date(2026, 11, 31, 14, 0, 0).getTime();
const YEST = new Date(2026, 11, 30, 10, 0, 0).toISOString();
const TMRW = new Date(2027, 0, 1, 10, 0, 0).toISOString();

VV.state.lang = 'fr';
VV.state.srs = {
  'fr-a1-0001': { status: 'mastered', reps: 4, intervalDays: 3, nextReviewAt: YEST, lastLatencyMs: 2400, memo: 'Hook 1' },
  'fr-a1-0002': { status: 'mastered', reps: 5, intervalDays: 10, nextReviewAt: TMRW, lastLatencyMs: 9200 },
  'fr-a1-0003': { status: 'mastered', reps: 6, intervalDays: 30, nextReviewAt: TMRW, lastLatencyMs: 3100, lapses: 4, leech: true },
  'fr-a1-0004': { status: 'mastered', reps: 8, intervalDays: 120, nextReviewAt: TMRW, lastLatencyMs: 2900 },
  'fr-a1-0005': { status: 'mastered', reps: 10, intervalDays: 365, fluent: true, nextReviewAt: null },
  'fr-a1-0006': { status: 'pending', reps: 3 },
  'fr-a1-0007': { status: 'recovery', reps: 2, recoveryLeft: 2 },
  'de-a1-0001': { status: 'mastered', reps: 4, intervalDays: 3, nextReviewAt: YEST }
};
VV.state.dailyReviewStats = { clearedTotal: 142, inboxZeroDays: 6, lastZeroDate: '2026-12-30' };
VV.state.errorLogGate = {
  'fr-a1-0010': { id: 'fr-a1-0010', lang: 'fr', level: 'A1', stage: 'day1', dueDate: '2026-12-31', failCount: 1 },
  'fr-a1-0011': { id: 'fr-a1-0011', lang: 'fr', level: 'A1', stage: 'day3', dueDate: '2027-01-03', failCount: 1 }
};
VV.state.errorLogStats = { graduated: 9, day1Passed: 12, relapses: 1 };
VV.state.dailyReviews = { '2026-12-31': 32, '2026-12-30': 48, '2026-12-29': 15 };
VV.state.drillStats = { genderBest: { fr: 24, de: 11, es: 0 }, sniperBest: { fr: 16, de: 0, es: 0 } };
VV.state.verbStats.missed = { 'fr-savoir:Imparfait': 2, 'de-gehen:Präteritum': 1 };
VV.state.readerProgress = { 'fr-r-a1': { score: 2, total: 2 }, 'fr-r-a2': { score: 2, total: 2 } };
VV.state.readerQueue = ['fr-a1-0099', 'de-a1-0012'];
VV.state.confusableStats = { 'fr-c1': { attempted: 10, correct: 9 } };
VV.state.shadowStats = { sessions: 20, highPasses: 17, byLang: { fr: 14, de: 4, es: 2 } };
VV.state.speakingHistory = [{ id: 's1', lang: 'fr', date: '2026-12-30' }];
VV.state.writingHistory = [{ id: 'w1', lang: 'fr', score: 21, date: '2026-12-30' }];

// TEST 1: Snapshot accuracy across all 6 telemetry groups
const snap = VV.analyticsPro.collectSnapshot('fr', NOW);
assert(snap.stages.s1 === 1 && snap.stages.s2 === 1 && snap.stages.s3 === 1 && snap.stages.s4 === 1 && snap.stages.fluent === 1,
  `Stage breakdown mismatch: ${JSON.stringify(snap.stages)}`);
assert(snap.statuses.mastered === 5 && snap.statuses.pending === 1 && snap.statuses.recovery === 1, 'Status breakdown mismatch');
assert(snap.memoCount === 1 && snap.leechCount === 1, `Memo/leech mismatch: memo=${snap.memoCount} leech=${snap.leechCount}`);
assert(snap.latency.fastPct === '75%' && snap.latency.slowPct === '25%', `Latency pct mismatch: ${JSON.stringify(snap.latency)}`);
assert(snap.gate.lang.due === 1 && snap.gate.lang.day1 === 1 && snap.gate.lang.day3 === 1 && snap.gate.retentionRate === '90%',
  `Error gate telemetry mismatch: ${JSON.stringify(snap.gate)}`);
assert(snap.heatmap.days.length === 28 && snap.heatmap.last7Total === 95 && snap.heatmap.last28Active === 3 && snap.heatmap.peakDayCount === 48,
  `Heatmap mismatch: ${JSON.stringify(snap.heatmap)}`);
assert(snap.labs.genderBest === 24 && snap.labs.sniperBest === 16 && snap.labs.weakVerbsRemaining === 1, 'Drills stats mismatch');
assert(snap.labs.readerDone === 2 && snap.labs.readerQueued === 1, 'Reader stats mismatch');
assert(snap.labs.confAccuracy === '90%' && snap.labs.shadowLangSessions === 14 && snap.labs.shadowPassRate === '85%', 'Clinic/Shadow stats mismatch');
assert(snap.labs.speakCount === 1 && snap.labs.writeCount === 1 && snap.labs.writeLatest.score === 21, 'Exam coach stats mismatch');
assert(snap.crossLang.length === 3 && snap.crossLang[1].lang === 'de' && snap.crossLang[1].dueToday === 1, 'Cross-lang strip mismatch');

// TEST 2: Live VV.analyticsApp.render() hook injects #vv-analytics-pro cleanly
(async () => {
  await Promise.resolve(VV.analyticsApp.render());
  assert(injectedBox && injectedBox.id === 'vv-analytics-pro', 'VV.analyticsApp.render() did not inject #vv-analytics-pro');
  const h = injectedBox.innerHTML;
  assert(h.includes('7-Day Forecast') && h.includes('Retention Maturity') && h.includes('28-Day Consistency Heatmap') && h.includes('90%') && h.includes('ap-cap-select'),
    'Rendered Analytics Pro HTML missing expected telemetry panels');

  const idxHtml = fs.readFileSync('C:/VerbaVia/index.html', 'utf8');
  assert(idxHtml.includes('/js/analytics-pro.js?v=20261231b12a'), 'index.html missing analytics-pro.js');
  const swTxt = fs.readFileSync('C:/VerbaVia/sw.js', 'utf8');
  assert(swTxt.includes('/js/analytics-pro.js?v=20261231b12a') && swTxt.includes('verbavia-20261231b12a'), 'sw.js missing analytics-pro.js or cache tag');

  console.log('[PASS] Batch 12A QA PASSED: 7-day forecast, 5-stage retention ladder, latency stats, Error Log Gate health, 28-day heatmap, Skill Labs grid & live VV.analyticsApp.render() hook verified!');
  process.exit(0);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
'''


def verify_all():
    for rel in ("sw.js", "js/analytics-pro.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_12A_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 12A E2E failed:\n{ut.stderr}")


def main():
    write_analytics_pro_js()
    wire_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 12A COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()