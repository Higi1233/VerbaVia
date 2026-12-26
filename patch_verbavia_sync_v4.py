#!/usr/bin/env python3
r"""
VerbaVia Cloud Sync V4 Parity Patch (Matches VakYatra V4)
- Chains .select('updated_at') on Supabase upserts to catch silent RLS rejections.
- Adds Push This Device -> Cloud (forcePushToCloud) & Replace Device With Cloud (forcePullFromCloud).
- Adds live Local vs. Cloud diagnostics + User UID + explicit error surfacing in Account modal.
- Adds TOKEN_REFRESHED handler, throttled focus auto-pull, and pagehide dirty flush.
- Bumps index.html & sw.js cache version to 20261226v4sync and runs 6 Node.js unit tests.
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
STATE_PATH = ROOT / "js" / "state.js"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261226v4sync"

V4_MARKER = "/* === VERBAVIA V4 CLOUD SYNC PARITY PATCH === */"

V4_JS_BLOCK = r'''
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
            bestExamScores: (incoming.bestExamScores && typeof incoming.bestExamScores === 'object') ? incoming.bestExamScores : {}
          });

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
'''


def patch_state_js():
    st = STATE_PATH.read_text(encoding="utf-8")

    # 1. Strip previous V4 patch if re-running so script is 100% idempotent
    if V4_MARKER in st:
        st = st[:st.index(V4_MARKER)].rstrip() + "\n"

    # 2. Chain .select('updated_at') on existing .upsert(..., { onConflict: 'user_id' }) calls
    upsert_pat = re.compile(
        r"(\.upsert\([\s\S]*?onConflict\s*:\s*['\"]user_id['\"]\s*\}\s*\))(?!\s*\.select\()"
    )
    st, n_up = upsert_pat.subn(lambda m: m.group(1) + ".select('updated_at')", st)
    print(f"[OK] Chained .select('updated_at') on {n_up} existing upsert call(s) in js/state.js")

    # 3. Append V4 parity patch cleanly
    st = st.rstrip() + "\n\n" + V4_JS_BLOCK.lstrip()
    STATE_PATH.write_text(st, encoding="utf-8", newline="\n")
    print("[OK] Appended VerbaVia V4 Cloud Sync parity block to js/state.js")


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


V4_UNIT_TEST_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('V4 SYNC TEST FAILED: ' + m); };

const store = {};
global.localStorage = {
  getItem: (k) => (k in store ? store[k] : null),
  setItem: (k, v) => { store[k] = String(v); },
  removeItem: (k) => { delete store[k]; }
};
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;

let modalBodyHtml = '';
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: (id) => {
    if (id === 'modal-sync-body') return { set innerHTML(v) { modalBodyHtml = v; }, get innerHTML() { return modalBodyHtml; } };
    if (id === 'modal-sync') return { classList: { contains: () => false } };
    return null;
  }
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;
VV.toast = () => {};

// Mock Supabase table backend with toggleable RLS error
let cloudRow = null;
let forceRlsError = false;
let upsertSelectCalled = false;

const mockClient = {
  auth: {
    getSession: async () => ({ data: { session: { user: VV.sync.user } } }),
    onAuthStateChange: () => ({ data: { subscription: { unsubscribe: () => {} } } })
  },
  from: (table) => {
    assert(table === 'verbavia_progress', 'Unexpected table: ' + table);
    return {
      select: () => ({
        eq: () => ({
          maybeSingle: async () => {
            if (forceRlsError) return { data: null, error: { code: '42501', message: 'permission denied' } };
            return { data: cloudRow, error: null };
          }
        })
      }),
      upsert: (row, opts) => {
        assert(opts && opts.onConflict === 'user_id', 'Missing onConflict: user_id');
        return {
          select: async () => {
            upsertSelectCalled = true;
            if (forceRlsError) return { data: null, error: { code: '42501', message: 'permission denied' } };
            cloudRow = { user_id: row.user_id, payload: JSON.parse(JSON.stringify(row.payload)), updated_at: row.updated_at };
            return { data: [{ updated_at: row.updated_at }], error: null };
          }
        };
      }
    };
  }
};

VV.sync.client = mockClient;
VV.sync.user = { id: 'a1b2c3d4-9999-4000-8000-112233445566', email: 'test@example.com' };

(async () => {
  // Test 1: Empty device blocked from forcePushToCloud()
  VV.state.srs = {};
  VV.state.xp = 0;
  VV.state.examHistory = [];
  const blocked = await VV.sync.forcePushToCloud();
  assert(blocked.ok === false && blocked.reason === 'empty_local_blocked', 'Empty local push should be blocked');

  // Test 2: PC with progress pushes cleanly via forcePushToCloud() with .select() confirmation
  VV.state.srs = {
    'fr-a1-0001': { status: 'mastered', goodCount: 3, reps: 4 },
    'fr-a1-0002': { status: 'mastered', goodCount: 3, reps: 4 },
    'de-a1-0001': { status: 'learning', goodCount: 1, reps: 1 }
  };
  VV.state.xp = 350;
  const pushed = await VV.sync.forcePushToCloud();
  assert(pushed.ok === true && upsertSelectCalled === true, 'forcePushToCloud failed or did not chain .select()');
  assert(cloudRow && Object.keys(cloudRow.payload.srs).length === 3, 'Cloud row did not store 3 SRS items');

  // Test 3: Mobile device with stale/empty state mirrors Cloud cleanly via forcePullFromCloud()
  VV.state.srs = { 'es-a1-0001': { status: 'learning', goodCount: 1, reps: 1 } };
  VV.state.xp = 10;
  const pulled = await VV.sync.forcePullFromCloud();
  assert(pulled.ok === true, 'forcePullFromCloud failed');
  assert(VV.state.xp === 350 && VV.state.srs['fr-a1-0001'].status === 'mastered' && !VV.state.srs['es-a1-0001'], 'Device was not cleanly replaced by Cloud backup');

  // Test 4: inspectCloud() returns accurate per-language diagnostics
  const diag = await VV.sync.inspectCloud();
  assert(diag && diag.exists && diag.summary.mastered === 2 && diag.summary.byLang.fr === 2 && diag.summary.tracked === 3, 'inspectCloud diagnostics mismatch');

  // Test 5: Signed-in modal renders UID, Local vs Cloud counts & both V4 Mirror buttons
  VV.sync.renderModal();
  assert(modalBodyHtml.includes('UID: a1b2c3d4'), 'Missing UID diagnostic in Account modal');
  assert(modalBodyHtml.includes('Push This Device'), 'Missing Push This Device -> Cloud button');
  assert(modalBodyHtml.includes('Replace Device With Cloud'), 'Missing Replace Device With Cloud button');
  assert(modalBodyHtml.includes('This Device') && modalBodyHtml.includes('Cloud Backup'), 'Missing Local vs Cloud diagnostics box');

  // Test 6: RLS 42501 error is surfaced in lastError and rendered visibly in modal
  forceRlsError = true;
  const rlsFail = await VV.sync.forcePushToCloud();
  assert(rlsFail.ok === false && VV.sync.lastError.includes('42501'), 'RLS 42501 error was swallowed');
  VV.sync.renderModal();
  assert(modalBodyHtml.includes('42501'), 'RLS error not shown visibly in modal');

  // Test 7: Auth token URL guard still active in app-core.js
  global.location.hash = '#access_token=abc&type=magiclink';
  assert(VV.router.hasAuthTokens() === true, 'Magic link auth token guard broken');
  global.location.hash = '';

  console.log('[PASS] All 7 VerbaVia V4 Cloud Sync unit tests PASSED!');
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/data-vocab.js", "js/data-verbs.js", "js/data-exams.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", V4_UNIT_TEST_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"V4 unit tests failed:\n{ut.stderr}")


def main():
    patch_state_js()
    bump_caches()
    verify_all()
    print(f"\n=== VERBAVIA V4 CLOUD SYNC PATCH VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()