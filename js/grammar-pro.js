/* VerbaVia Batch 14A: Interactive CEFR A1-C2 Grammar Studio & Per-Lesson Seamless Rule Scrollers */
(function () {
  const VV = (window.VV = window.VV || {});
  if (VV.grammarPro && VV.grammarPro._v14a) return;

  function esc(s) {
    return typeof VV.escapeHtml === 'function'
      ? VV.escapeHtml(s)
      : String(s == null ? '' : s)
          .replace(/&/g, '&amp;')
          .replace(/</g, '&lt;')
          .replace(/>/g, '&gt;')
          .replace(/"/g, '&quot;');
  }

  function levelGroup(lv) {
    const u = String(lv || 'A1').toUpperCase();
    if (u.startsWith('C')) return 'C1-C2';
    if (u.startsWith('B2')) return 'B2';
    if (u.startsWith('B1')) return 'B1';
    if (u.startsWith('A2')) return 'A2';
    return 'A1';
  }

  function levelBadgeCls(lv) {
    const u = String(lv || 'A1').toUpperCase();
    if (u.startsWith('A1')) return 'bg-emerald-500/15 text-emerald-500 border-emerald-500/35';
    if (u.startsWith('A2')) return 'bg-teal-500/15 text-teal-400 border-teal-500/35';
    if (u.startsWith('B1')) return 'bg-sky-500/15 text-sky-400 border-sky-500/35';
    if (u.startsWith('B2')) return 'bg-indigo-500/15 text-indigo-400 border-indigo-500/35';
    return 'bg-amber-500/15 text-amber-500 border-amber-500/35';
  }

  function shuffleArr(arr) {
    const out = (arr || []).slice();
    for (let i = out.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      const tmp = out[i]; out[i] = out[j]; out[j] = tmp;
    }
    return out;
  }

  function prefersReducedMotion() {
    try {
      return typeof window !== 'undefined' && typeof window.matchMedia === 'function'
        && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    } catch (_e) { return false; }
  }

  // Fallback adapter: converts legacy VV.GRAMMAR_DATA[lang].modules into Grammar Pro lesson objects
  function adaptLegacyLessons(lang) {
    const legacy = VV.GRAMMAR_DATA && VV.GRAMMAR_DATA[lang];
    const mods = (legacy && Array.isArray(legacy.modules)) ? legacy.modules : [];
    const ticker = (VV.RULE_TICKER && VV.RULE_TICKER[lang]) || [];
    return mods.map((m, idx) => {
      const rules = (m.rows || []).map((r) => ({
        tag: m.title.split(' ')[0] || 'Rule',
        rule: `${r[0] || ''}: ${r[1] || ''}`,
        ex: r[2] || r[1] || '',
        en: r[3] || ''
      }));
      if (idx === 0 && ticker.length) {
        ticker.slice(0, 12).forEach((t) => {
          const parts = t.split(':');
          rules.push({ tag: (parts[0] || 'Rule').trim(), rule: parts.slice(1).join(':').trim() || t, ex: '', en: '' });
        });
      }
      return {
        id: m.id || `${lang}-legacy-${idx}`,
        level: idx === 0 ? 'A1' : (idx === 1 ? 'A2' : 'B1'),
        category: 'Core Structure',
        title: m.title,
        summary: m.summary,
        rules,
        headers: m.headers || [],
        rows: m.rows || [],
        traps: [],
        checks: []
      };
    });
  }

  VV.grammarPro = {
    _v14a: true,
    levelFilter: 'ALL',
    query: '',
    ipaOpen: false,
    globalAutoScroll: !prefersReducedMotion(),
    _pausedById: {},
    _expandedById: {},
    _shuffledOrder: {},
    _quizState: {},
    _rafId: null,
    _scrollBoxes: [],
    _lastTickMs: 0,

    getLessons(lang) {
      const l = String(lang || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
      const pro = VV.GRAMMAR_PRO_DATA && VV.GRAMMAR_PRO_DATA[l];
      if (pro && Array.isArray(pro.lessons) && pro.lessons.length) return pro.lessons;
      return adaptLegacyLessons(l);
    },

    getMetaTitle(lang) {
      const l = String(lang || 'fr').toLowerCase();
      const pro = VV.GRAMMAR_PRO_DATA && VV.GRAMMAR_PRO_DATA[l];
      if (pro && pro.title) return pro.title;
      const leg = VV.GRAMMAR_DATA && VV.GRAMMAR_DATA[l];
      if (leg && leg.title) return leg.title;
      const m = VV.LANG_META && VV.LANG_META[l];
      return `${(m && m.name) || l.toUpperCase()} Grammar Studio`;
    },

    stopAllRuleScrolls() {
      if (this._rafId && typeof cancelAnimationFrame === 'function') {
        cancelAnimationFrame(this._rafId);
      }
      this._rafId = null;
      this._scrollBoxes = [];
    },

    startRuleScrollLoop() {
      this.stopAllRuleScrolls();
      if (!this.globalAutoScroll || typeof requestAnimationFrame !== 'function' || typeof document === 'undefined') return;

      const nodes = Array.from(document.querySelectorAll('[data-gram-scroll]'));
      if (!nodes.length) return;

      this._scrollBoxes = nodes.map((el) => {
        const lid = el.dataset.gramScroll;
        const box = { el, lid, hovering: false, pausedByUser: Boolean(this._pausedById[lid]), acc: 0 };
        if (typeof el.addEventListener === 'function') {
          el.addEventListener('mouseenter', () => { box.hovering = true; });
          el.addEventListener('mouseleave', () => { box.hovering = false; });
          el.addEventListener('touchstart', () => { box.hovering = true; }, { passive: true });
          el.addEventListener('touchend', () => { setTimeout(() => { box.hovering = false; }, 1400); }, { passive: true });
        }
        return box;
      });

      this._lastTickMs = Date.now();
      const SPEED_PX_PER_SEC = 24;

      const step = () => {
        if (VV.currentView !== 'grammar' || !this.globalAutoScroll) {
          this.stopAllRuleScrolls();
          return;
        }
        const now = Date.now();
        const dt = Math.min(0.1, Math.max(0.008, (now - this._lastTickMs) / 1000));
        this._lastTickMs = now;

        this._scrollBoxes.forEach((b) => {
          if (b.hovering || b.pausedByUser || this._expandedById[b.lid]) return;
          const el = b.el;
          if (!el || !el.firstElementChild) return;
          const setH = el.firstElementChild.offsetHeight || 0;
          if (setH <= 10 || el.scrollHeight <= el.clientHeight + 6) return;
          b.acc += SPEED_PX_PER_SEC * dt;
          if (b.acc >= 1) {
            const px = Math.floor(b.acc);
            b.acc -= px;
            el.scrollTop += px;
            if (el.scrollTop >= setH) el.scrollTop -= setH;
          }
        });

        this._rafId = requestAnimationFrame(step);
      };

      this._rafId = requestAnimationFrame(step);
    },

    renderRuleRowsHtml(rules, lang) {
      return rules.map((r) => `
        <div class="flex items-start justify-between gap-2.5 py-2 px-3 border-b last:border-b-0 border-slate-200/60 dark:border-slate-800/80 text-xs">
          <div class="min-w-0 flex-1 space-y-0.5">
            <div class="flex flex-wrap items-center gap-1.5">
              <span class="px-1.5 py-0.5 rounded bg-indigo-500/12 text-indigo-500 dark:text-indigo-300 font-mono text-[9px] font-bold uppercase">${esc(r.tag || 'Rule')}</span>
              <span class="font-semibold text-slate-800 dark:text-slate-100 leading-snug">${esc(r.rule || '')}</span>
            </div>
            ${r.ex ? `<div class="text-[11px] text-amber-600 dark:text-amber-300 font-medium leading-snug">${esc(r.ex)}${r.en ? ` <span class="text-slate-500 dark:text-slate-400 font-normal italic">— ${esc(r.en)}</span>` : ''}</div>` : ''}
          </div>
          ${r.ex ? `<button type="button" data-gram-speak="${esc(r.ex)}" class="shrink-0 mt-0.5 px-2 py-1 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 text-[10px]" title="Pronounce example">\u25b6</button>` : ''}
        </div>`).join('');
    },

    render() {
      this.stopAllRuleScrolls();
      const root = typeof document !== 'undefined' && document.getElementById('view-grammar');
      if (!root) return;

      const lang = typeof VV.getLang === 'function' ? VV.getLang() : 'fr';
      const meta = (VV.LANG_META && VV.LANG_META[lang]) || { name: lang.toUpperCase() };
      const sounds = (VV.PHONETICS_DATA && VV.PHONETICS_DATA[lang]) || [];
      const allLessons = this.getLessons(lang);
      const totalRulesAll = allLessons.reduce((sum, l) => sum + ((l.rules && l.rules.length) || 0), 0);
      const totalChecksAll = allLessons.reduce((sum, l) => sum + ((l.checks && l.checks.length) || 0), 0);
      const q = String(this.query || '').trim().toLowerCase();

      const filteredLessons = allLessons.filter((l) => {
        if (this.levelFilter !== 'ALL' && levelGroup(l.level) !== this.levelFilter) return false;
        if (!q) return true;
        const hay = [
          l.title, l.summary, l.category, l.level,
          ...(l.rules || []).map((r) => `${r.tag} ${r.rule} ${r.ex} ${r.en}`),
          ...(l.traps || []),
          ...(l.rows || []).map((row) => row.join(' '))
        ].join(' ').toLowerCase();
        return hay.includes(q);
      });

      const levelCounts = { ALL: allLessons.length, A1: 0, A2: 0, B1: 0, B2: 0, 'C1-C2': 0 };
      allLessons.forEach((l) => {
        const g = levelGroup(l.level);
        if (levelCounts[g] !== undefined) levelCounts[g] += 1;
      });

      const soundCards = sounds.map((s) => `
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 space-y-2.5">
          <div class="flex items-center justify-between gap-2">
            <span class="font-mono text-base font-bold text-amber-500">${esc(s.ipa)}</span>
            <span class="text-xs font-semibold">${esc(s.label)}</span>
          </div>
          <p class="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">${esc(s.tip)}</p>
          <div class="flex flex-wrap gap-1.5 pt-1">
            ${(s.pairs || []).map((p) => `<button type="button" data-phon-speak="${esc(p.word)}" class="px-2.5 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 hover:border-amber-500 text-left transition"><div class="text-xs font-bold">${esc(p.word)} <span class="font-mono font-normal text-indigo-400">${esc(p.ipa)}</span></div><div class="text-[10px] text-slate-400">${esc(p.en)}</div></button>`).join('')}
          </div>
        </div>`).join('');

      const jumpChips = filteredLessons.map((l, idx) => `
        <button type="button" data-gram-jump="gram-lesson-${esc(l.id)}" class="shrink-0 px-2.5 py-1 rounded-lg text-[11px] font-semibold border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/60 hover:border-amber-500 text-slate-700 dark:text-slate-200 transition">
          <span class="font-mono text-[9px] text-amber-500 mr-1">${esc(l.level)}</span>${idx + 1}. ${esc(l.title.replace(/^\d+\.\s*/, ''))}
        </button>`).join('');

      const lessonCards = filteredLessons.map((l, idx) => {
        const lid = l.id;
        const baseRules = l.rules || [];
        const order = this._shuffledOrder[lid];
        const orderedRules = (Array.isArray(order) && order.length === baseRules.length)
          ? order.map((i) => baseRules[i])
          : baseRules;
        const visibleRules = q
          ? orderedRules.filter((r) => `${r.tag} ${r.rule} ${r.ex} ${r.en}`.toLowerCase().includes(q))
          : orderedRules;
        const rulesToShow = visibleRules.length ? visibleRules : orderedRules;

        const isExpanded = Boolean(this._expandedById[lid]);
        const isPaused = Boolean(this._pausedById[lid]) || !this.globalAutoScroll;
        const shouldClone = !isExpanded && !isPaused && rulesToShow.length > 3;
        const ruleRowsHtml = this.renderRuleRowsHtml(rulesToShow, lang);

        const trapsHtml = (l.traps && l.traps.length) ? `
          <div class="mx-4 sm:mx-5 my-3 rounded-xl border border-rose-500/30 bg-rose-500/[0.06] p-3.5 space-y-1.5">
            <div class="text-[10px] font-mono uppercase tracking-wider text-rose-400 font-bold">Exam Traps &amp; Common Mistakes</div>
            <ul class="space-y-1 text-xs text-slate-700 dark:text-slate-200 list-disc pl-4">
              ${l.traps.map((t) => `<li>${esc(t)}</li>`).join('')}
            </ul>
          </div>` : '';

        const checksHtml = (l.checks && l.checks.length) ? `
          <div class="mx-4 sm:mx-5 mb-4 rounded-xl border border-emerald-500/30 bg-emerald-500/[0.05] p-3.5 space-y-3">
            <div class="text-[10px] font-mono uppercase tracking-wider text-emerald-500 font-bold">Quick Self-Check (${l.checks.length})</div>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
              ${l.checks.map((ck, ci) => {
                const qKey = `${lid}:${ci}`;
                const picked = this._quizState[qKey];
                const answered = picked !== undefined;
                const ok = answered && String(picked).toLowerCase() === String(ck.ans).toLowerCase();
                return `
                  <div class="rounded-lg border border-slate-200/80 dark:border-slate-800 bg-white/80 dark:bg-slate-950/60 p-3 space-y-2 text-xs">
                    <div class="font-semibold text-slate-800 dark:text-slate-100 leading-snug">${ci + 1}. ${esc(ck.q)}</div>
                    <div class="flex flex-wrap gap-1.5">
                      ${(ck.opts || []).map((opt) => {
                        let cls = 'border-slate-300 dark:border-slate-700 hover:border-amber-500';
                        if (answered) {
                          if (String(opt).toLowerCase() === String(ck.ans).toLowerCase()) cls = 'border-emerald-500 bg-emerald-500/15 text-emerald-500 font-bold';
                          else if (opt === picked) cls = 'border-rose-500 bg-rose-500/15 text-rose-400';
                          else cls = 'opacity-45 border-slate-200 dark:border-slate-800';
                        }
                        return `<button type="button" data-gram-ck="${esc(qKey)}" data-gram-opt="${esc(opt)}" ${answered ? 'disabled' : ''} class="px-2.5 py-1 rounded-lg border text-[11px] font-semibold transition ${cls}">${esc(opt)}</button>`;
                      }).join('')}
                    </div>
                    ${answered ? `<div class="text-[11px] ${ok ? 'text-emerald-500' : 'text-rose-400'}"><strong>${ok ? 'Correct!' : `Answer: ${esc(ck.ans)}`}</strong> — ${esc(ck.why || '')}</div>` : ''}
                  </div>`;
              }).join('')}
            </div>
          </div>` : '';

        return `
          <article id="gram-lesson-${esc(lid)}" class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card overflow-hidden shadow-sm">
            <div class="p-4 sm:p-5 border-b border-slate-200 dark:border-slate-800 flex flex-wrap items-start justify-between gap-2">
              <div class="space-y-1 min-w-0">
                <div class="flex flex-wrap items-center gap-1.5">
                  <span class="px-2 py-0.5 rounded border font-mono text-[10px] font-bold ${levelBadgeCls(l.level)}">${esc(l.level)}</span>
                  <span class="text-[10px] font-mono uppercase tracking-wider text-slate-400">${esc(l.category || 'Grammar')} · Lesson ${idx + 1}</span>
                </div>
                <h3 class="font-serif text-lg sm:text-xl font-bold">${esc(l.title)}</h3>
                <p class="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">${esc(l.summary)}</p>
              </div>
              <span class="px-2.5 py-1 rounded-lg bg-amber-500/10 text-amber-500 font-mono text-[10px] font-bold shrink-0">${baseRules.length} rules</span>
            </div>

            ${rulesToShow.length ? `
              <div class="mx-4 sm:mx-5 mt-3.5 rounded-xl border border-indigo-500/30 bg-slate-50/90 dark:bg-slate-950/70 overflow-hidden">
                <div class="flex flex-wrap items-center justify-between gap-1.5 px-3 py-1.5 border-b border-slate-200/70 dark:border-slate-800 bg-indigo-500/[0.06]">
                  <span class="text-[10px] font-mono font-bold uppercase tracking-wider text-indigo-500 dark:text-indigo-300">Scrolling Rule Stream (${rulesToShow.length} rules · hover/tap to pause)</span>
                  <div class="flex items-center gap-1">
                    <button type="button" data-gram-toggle-loop="${esc(lid)}" class="px-2 py-0.5 rounded text-[10px] font-semibold border ${!isPaused && !isExpanded ? 'border-emerald-500/45 bg-emerald-500/15 text-emerald-500' : 'border-slate-300 dark:border-slate-700 text-slate-400'}">${!isPaused && !isExpanded ? 'Loop ON' : 'Paused'}</button>
                    <button type="button" data-gram-shuffle="${esc(lid)}" class="px-2 py-0.5 rounded text-[10px] font-semibold border border-indigo-500/35 text-indigo-500 dark:text-indigo-300 hover:bg-indigo-500/15">Shuffle</button>
                    <button type="button" data-gram-expand="${esc(lid)}" class="px-2 py-0.5 rounded text-[10px] font-semibold border border-amber-500/45 text-amber-500 hover:bg-amber-500/15">${isExpanded ? 'Compact Scroll' : 'Read All'}</button>
                  </div>
                </div>
                <div data-gram-scroll="${esc(lid)}" class="vv-gram-rule-scroll ${isExpanded ? 'is-expanded' : ''}">
                  <div class="vv-gram-rule-set">${ruleRowsHtml}</div>
                  ${shouldClone ? `<div class="vv-gram-rule-set" aria-hidden="true">${ruleRowsHtml}</div>` : ''}
                </div>
              </div>` : ''}

            ${(l.headers && l.headers.length && l.rows && l.rows.length) ? `
              <div class="overflow-x-auto mt-3.5 border-t border-slate-200/70 dark:border-slate-800">
                <table class="w-full text-left min-w-[540px]">
                  <thead class="bg-slate-50 dark:bg-slate-900/70 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400">
                    <tr>${l.headers.map((h) => `<th class="py-2.5 px-4">${esc(h)}</th>`).join('')}</tr>
                  </thead>
                  <tbody class="text-xs">
                    ${l.rows.map((r) => `
                      <tr class="border-t border-slate-200/70 dark:border-slate-800">
                        ${r.map((cell, ci) => `<td class="py-2.5 px-4 ${ci === 0 ? 'font-semibold text-amber-600 dark:text-amber-400' : ''}">${esc(cell)}</td>`).join('')}
                      </tr>`).join('')}
                  </tbody>
                </table>
              </div>` : ''}

            ${trapsHtml}
            ${checksHtml}
          </article>`;
      }).join('');

      root.innerHTML = `
        <div class="space-y-4">
          <div class="flex flex-wrap items-end justify-between gap-2">
            <div>
              <p class="text-xs font-mono uppercase tracking-widest text-amber-500">Phonetics &amp; Complete CEFR A1–C2 Grammar Studio</p>
              <h1 class="font-serif text-2xl sm:text-3xl font-bold">${esc(this.getMetaTitle(lang))}</h1>
              <p class="text-xs text-slate-500 dark:text-slate-400 mt-1">${allLessons.length} structured lessons · ${totalRulesAll} scrolling grammar rules · ${totalChecksAll} inline self-checks · ${sounds.length} IPA minimal-pair drills</p>
            </div>
            <div class="flex flex-wrap items-center gap-1.5">
              <button type="button" id="gram-btn-global-scroll" class="px-3 py-1.5 rounded-xl text-xs font-bold border ${this.globalAutoScroll ? 'border-emerald-500/45 bg-emerald-500/15 text-emerald-500' : 'border-slate-300 dark:border-slate-700 text-slate-400'}">Auto-Scroll All: ${this.globalAutoScroll ? 'ON' : 'OFF'}</button>
              <button type="button" id="gram-btn-toggle-ipa" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-indigo-500/45 bg-indigo-500/10 text-indigo-400 hover:bg-indigo-500/20">${this.ipaOpen ? 'Hide IPA Board ▲' : `IPA Sound Board (${sounds.length}) ▼`}</button>
            </div>
          </div>

          <div class="${this.ipaOpen ? 'block' : 'hidden'} space-y-2.5">
            <h2 class="font-serif text-lg font-bold">Clickable IPA Sound Board &amp; Minimal Pairs</h2>
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">${soundCards}</div>
          </div>

          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-3.5 sm:p-4 space-y-3 shadow-sm">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="flex flex-wrap items-center gap-1.5">
                ${['ALL', 'A1', 'A2', 'B1', 'B2', 'C1-C2'].map((lv) => {
                  const active = this.levelFilter === lv;
                  const lbl = lv === 'ALL' ? `All (${levelCounts.ALL})` : `${lv} (${levelCounts[lv] || 0})`;
                  return `<button type="button" data-gram-lvl="${lv}" class="px-2.5 py-1.5 rounded-lg text-xs font-semibold border transition ${active ? 'border-amber-500 bg-amber-500 text-slate-950 font-bold' : 'border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-300 hover:border-amber-500/50'}">${lbl}</button>`;
                }).join('')}
              </div>
              <input id="gram-search-input" type="search" value="${esc(this.query)}" placeholder="Search rules (e.g., subjunctive, passive, si, dont)..." class="w-full sm:w-72 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 px-3 py-1.5 text-xs focus:outline-none focus:border-amber-500" />
            </div>
            ${jumpChips ? `<div class="flex items-center gap-1.5 overflow-x-auto no-scrollbar pt-1 border-t border-slate-200/70 dark:border-slate-800">${jumpChips}</div>` : ''}
          </div>

          <div class="space-y-4">
            ${lessonCards || '<div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-8 text-center text-sm text-slate-400">No grammar rules match your current filter. Try clearing the search box.</div>'}
          </div>
        </div>`;

      // Bindings
      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      bind('gram-btn-global-scroll', () => {
        this.globalAutoScroll = !this.globalAutoScroll;
        this.render();
      });
      bind('gram-btn-toggle-ipa', () => {
        this.ipaOpen = !this.ipaOpen;
        this.render();
      });

      const inp = document.getElementById('gram-search-input');
      if (inp) {
        inp.oninput = () => {
          this.query = inp.value;
          const pos = inp.selectionStart;
          this.render();
          const nextInp = document.getElementById('gram-search-input');
          if (nextInp) {
            try { nextInp.focus(); if (pos !== null) nextInp.setSelectionRange(pos, pos); } catch (_e) {}
          }
        };
      }

      document.querySelectorAll('[data-phon-speak]').forEach((b) => {
        b.onclick = () => { if (VV.tts) VV.tts.speak(b.dataset.phonSpeak, lang); };
      });
      document.querySelectorAll('[data-gram-speak]').forEach((b) => {
        b.onclick = () => { if (VV.tts) VV.tts.speak(b.dataset.gramSpeak, lang); };
      });
      document.querySelectorAll('[data-gram-lvl]').forEach((b) => {
        b.onclick = () => { this.levelFilter = b.dataset.gramLvl || 'ALL'; this.render(); };
      });
      document.querySelectorAll('[data-gram-jump]').forEach((b) => {
        b.onclick = () => {
          const target = document.getElementById(b.dataset.gramJump);
          if (target && typeof target.scrollIntoView === 'function') {
            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
          }
        };
      });
      document.querySelectorAll('[data-gram-toggle-loop]').forEach((b) => {
        b.onclick = () => {
          const lid = b.dataset.gramToggleLoop;
          if (!this.globalAutoScroll) this.globalAutoScroll = true;
          this._expandedById[lid] = false;
          this._pausedById[lid] = !this._pausedById[lid];
          this.render();
        };
      });
      document.querySelectorAll('[data-gram-shuffle]').forEach((b) => {
        b.onclick = () => {
          const lid = b.dataset.gramShuffle;
          const lesson = allLessons.find((x) => x.id === lid);
          if (lesson && lesson.rules) {
            this._shuffledOrder[lid] = shuffleArr(lesson.rules.map((_, i) => i));
          }
          this.render();
        };
      });
      document.querySelectorAll('[data-gram-expand]').forEach((b) => {
        b.onclick = () => {
          const lid = b.dataset.gramExpand;
          this._expandedById[lid] = !this._expandedById[lid];
          this.render();
        };
      });
      document.querySelectorAll('[data-gram-ck]').forEach((b) => {
        b.onclick = () => {
          const key = b.dataset.gramCk;
          const opt = b.dataset.gramOpt;
          if (this._quizState[key] !== undefined) return;
          this._quizState[key] = opt;
          const [lid, ciStr] = key.split(':');
          const lesson = allLessons.find((x) => x.id === lid);
          const ck = lesson && lesson.checks && lesson.checks[Number(ciStr)];
          if (ck) {
            const ok = String(opt).toLowerCase() === String(ck.ans).toLowerCase();
            if (ok && VV.state) {
              VV.state.xp = (Number(VV.state.xp) || 0) + 5;
              if (typeof VV.saveState === 'function') VV.saveState();
            }
            if (VV.sfx) VV.sfx.play(ok ? 'correct' : 'wrong');
          }
          this.render();
        };
      });

      this.startRuleScrollLoop();
    }
  };
})();
