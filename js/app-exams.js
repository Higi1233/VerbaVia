/* VerbaVia v3.0 - Phase 6B: Canon Exam Runner, Heuristic Writing Grader, Trap Autopsy & SVG Diplomas */
(function (global) {
  'use strict';

  const VV = (global.VV = global.VV || {});

  VV.examsApp = {
    mode: 'catalog',
    untimedPref: false,
    activeExam: null,
    untimed: false,
    remainingSec: 0,
    timerId: null,
    activeSection: 'listening',
    answers: {},
    playsUsed: {},
    playingTrackId: null,
    fallbackTrackId: null,
    fallbackSec: 0,
    fallbackInterval: null,
    writingText: '',
    checkedItems: {},
    lastReport: null,
    autopsyFilter: 'all',
    writingCalibration: 0,
    candidateName: '',

    onViewEnter() {
      if (this.mode === 'runner' && this.activeExam) {
        this.showPane('runner');
        this.renderRunner();
      } else if (this.mode === 'report' && this.lastReport) {
        this.showPane('report');
        this.renderReport();
      } else {
        this.mode = 'catalog';
        this.showPane('catalog');
        if (VV.router) VV.router.syncViewUrl('exams');
        this.renderCatalog();
      }
    },

    onLangChange() {
      if (this.mode === 'catalog') {
        this.renderCatalog();
      }
    },

    showPane(pane) {
      ['catalog', 'runner', 'report'].forEach((p) => {
        const el = document.getElementById(`exams-${p}`);
        if (el) el.classList.toggle('hidden', p !== pane);
      });
    },

    stopTimers() {
      if (this.timerId) { clearInterval(this.timerId); this.timerId = null; }
      if (this.fallbackInterval) { clearInterval(this.fallbackInterval); this.fallbackInterval = null; }
      this.fallbackTrackId = null;
      this.playingTrackId = null;
      if (VV.tts) VV.tts.stop();
    },

    formatClock(sec) {
      const s = Math.max(0, Math.floor(sec));
      const m = Math.floor(s / 60);
      const r = s % 60;
      return `${String(m).padStart(2, '0')}:${String(r).padStart(2, '0')}`;
    },

    countWords(text) {
      const clean = String(text || '').trim();
      if (!clean) return 0;
      return clean.split(/\s+/).filter(Boolean).length;
    },

    /* CATALOG VIEW */
    renderCatalog() {
      const root = document.getElementById('exams-catalog');
      if (!root) return;
      const lang = VV.getLang();
      const meta = VV.LANG_META[lang];
      const pack = (VV.CANON_EXAMS && VV.CANON_EXAMS[lang]) || {};

      const ruleText = {
        fr: 'DELF/DALF Rule: 25 pts/section (75 pts total, no Speaking). Pass requires >= 50% total AND >= 5/25 in every section.',
        de: 'Goethe Modular Rule: 100 pts/module. Pass requires >= 60/100 in Listening, Reading, and Writing individually.',
        es: 'DELE APTO Rule: 25 pts/section (75 pts total, no Speaking). Pass requires >= 15/25 (60%) in every section.'
      }[lang];

      const cardsHtml = meta.levels.map((lvl) => {
        const ex = pack[lvl];
        if (!ex) return '';
        const best = VV.state.bestExamScores && VV.state.bestExamScores[ex.id];
        const lCount = ex.listening.tracks.reduce((s, t) => s + t.questions.length, 0);
        const rCount = ex.reading.passages.reduce((s, p) => s + p.questions.length, 0);
        const hasSinglePlay = ex.listening.tracks.some((t) => t.maxPlays === 1);

        return `
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-5 flex flex-col justify-between gap-4 shadow-sm hover:border-amber-500/50 transition">
            <div class="space-y-2.5">
              <div class="flex items-start justify-between gap-2">
                <div>
                  <div class="text-[11px] font-mono text-amber-500 font-bold">${VV.escapeHtml(ex.authority)}</div>
                  <h2 class="font-serif text-xl font-bold">${VV.escapeHtml(ex.code)}</h2>
                </div>
                <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-rose-500/15 text-rose-500 border border-rose-500/30">${VV.escapeHtml(ex.hardeningLabel)}</span>
              </div>
              <div class="flex flex-wrap gap-1.5 text-[10px] font-mono">
                <span class="px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-900">${ex.durationMin} min</span>
                <span class="px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-900">L:${lCount}Q · R:${rCount}Q · W:${ex.writing.minWords}-${ex.writing.maxWords}w</span>
                ${ex.immersion ? '<span class="px-2 py-0.5 rounded bg-indigo-500/15 text-indigo-400">100% Immersion</span>' : ''}
                ${hasSinglePlay ? '<span class="px-2 py-0.5 rounded bg-amber-500/15 text-amber-500">1-Play Audio</span>' : ''}
              </div>
              ${best ? `
                <div class="rounded-xl bg-slate-50 dark:bg-slate-950/70 border border-slate-200 dark:border-slate-800 px-3 py-2 text-xs flex items-center justify-between">
                  <span>Best: <strong class="font-mono">${best.pct}%</strong> (L ${best.listeningPct}% / R ${best.readingPct}% / W ${best.writingPct}%)</span>
                  <span class="font-bold ${best.passed ? 'text-emerald-500' : 'text-amber-500'}">${best.passed ? 'PASSED' : 'RETRY'}</span>
                </div>` : ''}
            </div>
            <button type="button" data-start-canon="${lvl}" class="w-full py-2.5 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400 transition">
              Launch ${VV.escapeHtml(ex.code)} Mock →
            </button>
          </div>`;
      }).join('');

      root.innerHTML = `
        <div class="flex flex-wrap items-end justify-between gap-4">
          <div>
            <p class="text-xs font-mono uppercase tracking-widest text-amber-500">Official Format · +0.5 CEFR Hardened · Listening · Reading · Writing (No Speaking)</p>
            <h1 class="font-serif text-2xl sm:text-3xl font-bold">${VV.escapeHtml(meta.examSystem)} Canon Mock Studio</h1>
          </div>
          <label class="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card text-xs font-semibold cursor-pointer">
            <input type="checkbox" id="canon-untimed-toggle" ${this.untimedPref ? 'checked' : ''} class="accent-amber-500" />
            <span>Untimed Practice Mode</span>
          </label>
        </div>

        <div class="rounded-xl border border-indigo-500/30 bg-indigo-500/10 px-4 py-3 text-xs text-indigo-800 dark:text-indigo-200">
          ${VV.escapeHtml(ruleText)} Auto-saves on every answer, audio play, and keystroke.
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          ${cardsHtml}
        </div>
      `;

      const tog = document.getElementById('canon-untimed-toggle');
      if (tog) tog.onchange = () => { this.untimedPref = tog.checked; };

      document.querySelectorAll('[data-start-canon]').forEach((b) => {
        b.onclick = () => this.startExam(lang, b.dataset.startCanon);
      });
    },

    /* START / RESUME / AUTO-SAVE */
    startExam(lang, level, draft) {
      const ex = VV.CANON_EXAMS && VV.CANON_EXAMS[lang] && VV.CANON_EXAMS[lang][level];
      if (!ex) return VV.toast('Exam definition not found.', 'error');

      this.stopTimers();
      this.activeExam = ex;
      this.mode = 'runner';

      if (draft && draft.examId === ex.id) {
        this.untimed = Boolean(draft.untimed);
        this.remainingSec = typeof draft.remainingSec === 'number' ? draft.remainingSec : ex.durationMin * 60;
        this.activeSection = draft.activeSection || 'listening';
        this.answers = { ...(draft.answers || {}) };
        this.playsUsed = { ...(draft.playsUsed || {}) };
        this.writingText = String(draft.writingText || '');
        this.checkedItems = { ...(draft.checkedItems || {}) };
      } else {
        this.untimed = this.untimedPref;
        this.remainingSec = ex.durationMin * 60;
        this.activeSection = 'listening';
        this.answers = {};
        this.playsUsed = {};
        this.writingText = '';
        this.checkedItems = {};
      }

      this.persistDraft();
      this.startCountdown();
      this.showPane('runner');
      if (VV.router) VV.router.syncExamUrl(ex.lang, ex.level);
      this.renderRunner();
    },

    resumeDraft() {
      const draft = VV.loadExamDraft();
      if (!draft || !draft.lang || !draft.level) return;
      if (VV.getLang() !== draft.lang) VV.setLang(draft.lang);
      this.startExam(draft.lang, draft.level, draft);
      VV.toast(`Resumed ${draft.examCode}.`, 'info');
    },

    persistDraft() {
      if (!this.activeExam) return;
      VV.saveExamDraft({
        examId: this.activeExam.id,
        examCode: this.activeExam.code,
        lang: this.activeExam.lang,
        level: this.activeExam.level,
        untimed: this.untimed,
        remainingSec: this.remainingSec,
        activeSection: this.activeSection,
        answers: this.answers,
        playsUsed: this.playsUsed,
        writingText: this.writingText,
        checkedItems: this.checkedItems
      });
    },

    startCountdown() {
      if (this.untimed) return;
      this.timerId = setInterval(() => {
        this.remainingSec -= 1;
        const el = document.getElementById('canon-timer-display');
        if (el) el.textContent = this.formatClock(this.remainingSec);
        if (this.remainingSec % 15 === 0) this.persistDraft();
        if (this.remainingSec <= 0) {
          this.stopTimers();
          VV.toast('Time expired! Grading your Canon Exam now.', 'warn');
          this.gradeActiveExam();
        }
      }, 1000);
    },

    /* LISTENING PLAYBACK & TIMED SCRIPT FALLBACK */
    playTrack(trackId) {
      const ex = this.activeExam;
      if (!ex) return;
      const track = ex.listening.tracks.find((t) => t.id === trackId);
      if (!track) return;

      if (this.playingTrackId === trackId) {
        VV.tts.stop();
        this.playingTrackId = null;
        this.renderRunner();
        return;
      }

      const used = this.playsUsed[trackId] || 0;
      if (used >= track.maxPlays) {
        VV.toast('Maximum official plays reached for this track.', 'warn');
        return;
      }

      this.playsUsed[trackId] = used + 1;
      this.playingTrackId = trackId;
      this.persistDraft();
      this.renderRunner();

      const started = VV.tts.speak(track.transcript, ex.lang, {
        rate: ex.listening.speechRate || 1.0,
        onEnd: () => {
          this.playingTrackId = null;
          this.renderRunner();
        },
        onError: () => {
          this.playingTrackId = null;
          VV.toast('Browser TTS unavailable \u2014 use Timed Script Fallback.', 'warn');
          this.renderRunner();
        }
      });
      if (!started) {
        this.playingTrackId = null;
        this.renderRunner();
      }
    },

    triggerTimedScript(trackId) {
      const ex = this.activeExam;
      if (!ex) return;
      const track = ex.listening.tracks.find((t) => t.id === trackId);
      if (!track) return;

      const used = this.playsUsed[trackId] || 0;
      if (used >= track.maxPlays) {
        VV.toast('No plays remaining for this track.', 'warn');
        return;
      }

      if (this.fallbackInterval) clearInterval(this.fallbackInterval);
      VV.tts.stop();
      this.playingTrackId = null;
      this.playsUsed[trackId] = used + 1;
      this.fallbackTrackId = trackId;
      this.fallbackSec = 35;
      this.persistDraft();
      this.renderRunner();

      this.fallbackInterval = setInterval(() => {
        this.fallbackSec -= 1;
        const badge = document.getElementById(`fallback-clock-${trackId}`);
        if (badge) badge.textContent = `${this.fallbackSec}s`;
        if (this.fallbackSec <= 0) {
          clearInterval(this.fallbackInterval);
          this.fallbackInterval = null;
          this.fallbackTrackId = null;
          this.renderRunner();
        }
      }, 1000);
    },

    /* RUNNER VIEW */
    renderQuestionCard(qObj, idx) {
      const chosen = this.answers[qObj.id];
      const typeLabel = { mcq: 'MCQ', vf: 'V/F/NM', match: 'MATCH', cloze: 'CLOZE' }[qObj.type] || 'Q';
      const optsHtml = qObj.options.map((opt, oi) => {
        const selected = chosen === oi;
        const cls = selected
          ? 'border-amber-500 bg-amber-500/15 text-amber-700 dark:text-amber-200 font-bold'
          : 'border-slate-200 dark:border-slate-700 hover:border-amber-500/60';
        return `
          <button type="button" data-eq-id="${VV.escapeHtml(qObj.id)}" data-eq-opt="${oi}"
            class="w-full p-3 rounded-xl border text-left text-xs transition flex items-center gap-2.5 ${cls}">
            <span class="w-5 h-5 rounded-md border border-current/30 flex items-center justify-center font-mono text-[10px] shrink-0">${String.fromCharCode(65 + oi)}</span>
            <span>${VV.escapeHtml(opt)}</span>
          </button>`;
      }).join('');

      return `
        <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-950/50 p-4 space-y-3">
          <div class="flex items-start justify-between gap-2">
            <p class="text-sm font-semibold leading-snug"><span class="font-mono text-amber-500 mr-1.5">Q${idx + 1}.</span>${VV.escapeHtml(qObj.prompt)}</p>
            <span class="px-1.5 py-0.5 rounded text-[10px] font-mono bg-slate-200/80 dark:bg-slate-800 text-slate-500 shrink-0">${typeLabel}</span>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">${optsHtml}</div>
        </div>`;
    },

    renderRunner() {
      const root = document.getElementById('exams-runner');
      const ex = this.activeExam;
      if (!root || !ex) return;

      const lQs = ex.listening.tracks.flatMap((t) => t.questions);
      const rQs = ex.reading.passages.flatMap((p) => p.questions);
      const lDone = lQs.filter((q) => this.answers[q.id] !== undefined).length;
      const rDone = rQs.filter((q) => this.answers[q.id] !== undefined).length;
      const wWords = this.countWords(this.writingText);

      let sectionBody = '';

      if (this.activeSection === 'listening') {
        sectionBody = `
          <div class="rounded-xl border border-sky-500/30 bg-sky-500/10 p-4 text-xs text-sky-900 dark:text-sky-200">
            <strong>${VV.escapeHtml(ex.listening.title)}</strong> · ${VV.escapeHtml(ex.listening.instructions)}
            <span class="ml-2 font-mono opacity-80">Speech Rate: ${ex.listening.speechRate}x</span>
          </div>
          ${ex.listening.tracks.map((tr) => {
            const used = this.playsUsed[tr.id] || 0;
            const left = Math.max(0, tr.maxPlays - used);
            const isPlaying = this.playingTrackId === tr.id;
            const isFallback = this.fallbackTrackId === tr.id;
            return `
              <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-5 space-y-4">
                <div class="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-slate-200 dark:border-slate-800">
                  <div>
                    <h3 class="font-serif text-lg font-bold">${VV.escapeHtml(tr.title)}</h3>
                    <div class="text-[11px] font-mono text-slate-400">Official Cap: ${used}/${tr.maxPlays} used (${left} left)</div>
                  </div>
                  <div class="flex flex-wrap items-center gap-2">
                    <button type="button" data-play-track="${VV.escapeHtml(tr.id)}" ${!isPlaying && left <= 0 ? 'disabled' : ''}
                      class="px-4 py-2 rounded-xl text-xs font-bold ${isPlaying ? 'bg-rose-600 text-white' : 'bg-indigo-600 text-white hover:bg-indigo-500'} disabled:opacity-40 transition">
                      ${isPlaying ? 'Stop Audio' : `Play Audio (${left} left)`}
                    </button>
                    <button type="button" data-fallback-track="${VV.escapeHtml(tr.id)}" ${left <= 0 || isFallback ? 'disabled' : ''}
                      class="px-3 py-2 rounded-xl text-xs font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 disabled:opacity-40 transition">
                      No-Audio Timed Script (35s)
                    </button>
                  </div>
                </div>
                ${isFallback ? `
                  <div class="rounded-xl border border-amber-500/45 bg-amber-500/10 p-4 space-y-2">
                    <div class="flex items-center justify-between text-xs font-mono font-bold text-amber-600 dark:text-amber-300">
                      <span>TIMED SCRIPT FALLBACK (AUTO-HIDES)</span>
                      <span id="fallback-clock-${VV.escapeHtml(tr.id)}">${this.fallbackSec}s</span>
                    </div>
                    <p class="text-sm leading-relaxed">${VV.escapeHtml(tr.transcript)}</p>
                  </div>` : ''}
                <div class="space-y-3">
                  ${tr.questions.map((qObj, qi) => this.renderQuestionCard(qObj, qi)).join('')}
                </div>
              </div>`;
          }).join('')}
        `;
      } else if (this.activeSection === 'reading') {
        sectionBody = `
          <div class="rounded-xl border border-indigo-500/30 bg-indigo-500/10 p-4 text-xs text-indigo-900 dark:text-indigo-200">
            <strong>${VV.escapeHtml(ex.reading.title)}</strong> · ${VV.escapeHtml(ex.reading.instructions)}
          </div>
          ${ex.reading.passages.map((ps) => `
            <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-5 space-y-4">
              <div class="flex items-center justify-between gap-2">
                <h3 class="font-serif text-lg font-bold">${VV.escapeHtml(ps.title)}</h3>
                <span class="px-2 py-0.5 rounded text-[10px] font-mono bg-amber-500/15 text-amber-500">${VV.escapeHtml(ps.genre)}</span>
              </div>
              <div class="rounded-xl border-l-4 border-amber-500 bg-slate-50 dark:bg-slate-950/70 p-4 text-sm leading-relaxed">
                ${VV.escapeHtml(ps.text)}
              </div>
              <div class="space-y-3">
                ${ps.questions.map((qObj, qi) => this.renderQuestionCard(qObj, qi)).join('')}
              </div>
            </div>`).join('')}
        `;
      } else {
        const w = ex.writing;
        const meta = VV.LANG_META[ex.lang];
        const ratio = Math.min(100, Math.round((wWords / w.minWords) * 100));
        const inRange = wWords >= w.minWords && wWords <= w.maxWords;
        const barColor = inRange ? 'bg-emerald-500' : (wWords > w.maxWords ? 'bg-amber-500' : 'bg-indigo-500');
        const rangeLabel = inRange ? 'On Target' : (wWords < w.minWords ? `${w.minWords - wWords} words under min` : `${wWords - w.maxWords} words over max`);

        const diacriticsHtml = meta.diacritics.map((ch) =>
          `<button type="button" data-w-diacritic="${VV.escapeHtml(ch)}" class="diacritic-key border border-slate-300 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 hover:bg-amber-500 hover:text-slate-950">${VV.escapeHtml(ch)}</button>`
        ).join('');

        const checklistHtml = w.checklist.map((item, idx) => `
          <label class="flex items-start gap-2.5 text-xs cursor-pointer">
            <input type="checkbox" data-w-check="${idx}" ${this.checkedItems[idx] ? 'checked' : ''} class="mt-0.5 accent-emerald-500" />
            <span class="${this.checkedItems[idx] ? 'line-through opacity-60' : ''}">${VV.escapeHtml(item)}</span>
          </label>`).join('');

        sectionBody = `
          <div class="grid grid-cols-1 lg:grid-cols-3 gap-5">
            <div class="lg:col-span-2 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-5 space-y-4">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <span class="px-2.5 py-1 rounded text-[11px] font-mono font-bold bg-amber-500/15 text-amber-500">${VV.escapeHtml(w.taskType)}</span>
                <span class="text-xs font-mono">Target: <strong>${w.minWords}\u2013${w.maxWords} words</strong></span>
              </div>
              <p class="text-sm leading-relaxed rounded-xl bg-slate-50 dark:bg-slate-950/70 border border-slate-200 dark:border-slate-800 p-4">${VV.escapeHtml(w.prompt)}</p>

              <div class="flex flex-wrap items-center gap-1.5">
                <span class="text-[11px] text-slate-400 mr-1">Diacritics:</span>
                ${diacriticsHtml}
              </div>

              <textarea id="canon-writing-area" rows="12" spellcheck="false"
                placeholder="Write your response here in ${VV.escapeHtml(meta.name)}..."
                class="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 p-4 text-sm leading-relaxed outline-none focus:border-amber-500">${VV.escapeHtml(this.writingText)}</textarea>

              <div class="space-y-1.5">
                <div class="flex items-center justify-between text-xs font-mono">
                  <span id="canon-word-count">Words: <strong>${wWords}</strong> / ${w.minWords}\u2013${w.maxWords}</span>
                  <span id="canon-word-status" class="${inRange ? 'text-emerald-500 font-bold' : 'text-amber-500'}">${rangeLabel}</span>
                </div>
                <div class="h-2 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
                  <div id="canon-word-bar" class="h-full transition-all ${barColor}" style="width:${ratio}%"></div>
                </div>
              </div>
            </div>

            <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-5 space-y-4 h-fit">
              <h3 class="font-serif text-lg font-bold">Mandatory Checklist</h3>
              <div class="space-y-2.5">${checklistHtml}</div>
              <div class="pt-3 border-t border-slate-200 dark:border-slate-800 text-[11px] text-slate-500 dark:text-slate-400 space-y-1">
                <p><strong>Examiner Rubric:</strong> Task/Length (25%), Connectors (25%), Grammar Range (25%), Lexical Diversity (25%).</p>
                <p>Model answer & \u00b120% honest self-calibration unlock on your Report Card.</p>
              </div>
            </div>
          </div>
        `;
      }

      root.innerHTML = `
        <div class="rounded-2xl border border-amber-500/35 bg-white dark:bg-editorial-card p-4 flex flex-wrap items-center justify-between gap-3">
          <div class="space-y-0.5">
            <div class="flex flex-wrap items-center gap-2">
              <span class="font-serif text-lg font-bold">${VV.escapeHtml(ex.code)}</span>
              <span class="px-2 py-0.5 rounded text-[10px] font-mono bg-rose-500/15 text-rose-500">${VV.escapeHtml(ex.hardeningLabel)}</span>
              ${ex.immersion ? '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-indigo-500/15 text-indigo-400">100% Target Immersion</span>' : ''}
            </div>
            <div class="text-[11px] text-slate-400">${VV.escapeHtml(ex.authority)} · Auto-saving locally</div>
          </div>
          <div class="flex flex-wrap items-center gap-2">
            <span id="canon-timer-display" class="px-3 py-1.5 rounded-lg font-mono text-xs font-bold bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
              ${this.untimed ? 'UNTIMED' : this.formatClock(this.remainingSec)}
            </span>
            <button type="button" id="canon-btn-exit" class="px-3 py-1.5 rounded-lg text-xs font-semibold border border-slate-300 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800 transition">Save & Exit</button>
            <button type="button" id="canon-btn-submit" class="px-4 py-1.5 rounded-lg text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400 transition">Review & Submit</button>
          </div>
        </div>

        <div class="flex flex-wrap gap-2">
          ${[
            ['listening', `1. Listening (${lDone}/${lQs.length})`],
            ['reading', `2. Reading (${rDone}/${rQs.length})`],
            ['writing', `3. Writing (${wWords} words)`]
          ].map(([id, lbl]) => `
            <button type="button" data-exam-sec="${id}" class="px-4 py-2 rounded-xl text-xs font-bold border transition ${this.activeSection === id ? 'bg-indigo-600 text-white border-indigo-600' : 'bg-white dark:bg-editorial-card border-slate-200 dark:border-slate-800 hover:border-amber-500/60'}">${lbl}</button>
          `).join('')}
        </div>

        ${sectionBody}
      `;

      this.bindRunnerEvents();
    },

    bindRunnerEvents() {
      document.querySelectorAll('[data-exam-sec]').forEach((b) => {
        b.onclick = () => {
          this.activeSection = b.dataset.examSec;
          this.persistDraft();
          this.renderRunner();
        };
      });

      document.querySelectorAll('[data-eq-id]').forEach((b) => {
        b.onclick = () => {
          this.answers[b.dataset.eqId] = Number(b.dataset.eqOpt); if (VV.sfx) VV.sfx.play('click');
          this.persistDraft();
          this.renderRunner();
        };
      });

      document.querySelectorAll('[data-play-track]').forEach((b) => {
        b.onclick = () => this.playTrack(b.dataset.playTrack);
      });

      document.querySelectorAll('[data-fallback-track]').forEach((b) => {
        b.onclick = () => this.triggerTimedScript(b.dataset.fallbackTrack);
      });

      const ta = document.getElementById('canon-writing-area');
      if (ta) {
        ta.oninput = () => {
          this.writingText = ta.value;
          this.persistDraft();
          const w = this.activeExam.writing;
          const cnt = this.countWords(this.writingText);
          const inRange = cnt >= w.minWords && cnt <= w.maxWords;
          const ratio = Math.min(100, Math.round((cnt / w.minWords) * 100));
          const wc = document.getElementById('canon-word-count');
          const ws = document.getElementById('canon-word-status');
          const wb = document.getElementById('canon-word-bar');
          if (wc) wc.innerHTML = `Words: <strong>${cnt}</strong> / ${w.minWords}\u2013${w.maxWords}`;
          if (ws) {
            ws.textContent = inRange ? 'On Target' : (cnt < w.minWords ? `${w.minWords - cnt} words under min` : `${cnt - w.maxWords} words over max`);
            ws.className = inRange ? 'text-emerald-500 font-bold' : 'text-amber-500';
          }
          if (wb) {
            wb.style.width = `${ratio}%`;
            wb.className = `h-full transition-all ${inRange ? 'bg-emerald-500' : (cnt > w.maxWords ? 'bg-amber-500' : 'bg-indigo-500')}`;
          }
        };
      }

      document.querySelectorAll('[data-w-diacritic]').forEach((b) => {
        b.onclick = () => {
          const area = document.getElementById('canon-writing-area');
          if (!area) return;
          const ch = b.dataset.wDiacritic;
          const s = area.selectionStart || area.value.length;
          const e = area.selectionEnd || area.value.length;
          area.value = area.value.slice(0, s) + ch + area.value.slice(e);
          area.focus();
          area.setSelectionRange(s + ch.length, s + ch.length);
          area.dispatchEvent(new Event('input'));
        };
      });

      document.querySelectorAll('[data-w-check]').forEach((cb) => {
        cb.onchange = () => {
          this.checkedItems[cb.dataset.wCheck] = cb.checked;
          this.persistDraft();
          this.renderRunner();
        };
      });

      const btnExit = document.getElementById('canon-btn-exit');
      if (btnExit) {
        btnExit.onclick = () => {
          this.persistDraft();
          this.stopTimers();
          this.mode = 'catalog';
          this.showPane('catalog');
          if (VV.router) VV.router.syncViewUrl('exams');
          this.renderCatalog();
          VV.toast('Exam progress saved. Resume anytime from the top banner.', 'info');
        };
      }

      const btnSub = document.getElementById('canon-btn-submit');
      if (btnSub) {
        btnSub.onclick = () => {
          const ex = this.activeExam;
          const allQs = ex.listening.tracks.flatMap((t) => t.questions).concat(ex.reading.passages.flatMap((p) => p.questions));
          const unanswered = allQs.filter((q) => this.answers[q.id] === undefined).length;
          const words = this.countWords(this.writingText);
          const desc = document.getElementById('modal-confirm-desc');
          if (desc) {
            desc.textContent = `Objective items unanswered: ${unanswered}/${allQs.length}. Writing length: ${words} words (target ${ex.writing.minWords}\u2013${ex.writing.maxWords}). Submit now to grade and unlock Listening transcripts?`;
          }
          VV.openModal('modal-confirm-submit');
        };
      }
    },

    /* HEURISTIC WRITING EXAMINER & CANON GRADING */
    evaluateWriting(exam, text, checkedItems, calibrationPct) {
      const w = exam.writing;
      const words = this.countWords(text);
      const lower = String(text || '').toLowerCase();

      if (words === 0) {
        return {
          words: 0,
          rawPct: 0,
          finalPct: 0,
          score: 0,
          criteria: { task: 0, connectors: 0, grammar: 0, lexical: 0 },
          foundConnectors: [],
          foundGrammar: []
        };
      }

      let lenScore = 0;
      if (words >= w.minWords && words <= w.maxWords) lenScore = 100;
      else if (words < w.minWords) lenScore = Math.round((words / w.minWords) * 85);
      else lenScore = Math.max(60, 100 - Math.round(((words - w.maxWords) / w.maxWords) * 50));
      const checksDone = Object.values(checkedItems || {}).filter(Boolean).length;
      const checkPct = w.checklist.length ? Math.round((checksDone / w.checklist.length) * 100) : 100;
      const task = Math.round(lenScore * 0.75 + checkPct * 0.25);

      const foundConnectors = (w.expectedConnectors || []).filter((c) => lower.includes(c.toLowerCase()));
      const connectors = Math.min(100, Math.round((foundConnectors.length / Math.min(4, w.expectedConnectors.length || 1)) * 100));

      const foundGrammar = (w.grammarMarkers || []).filter((g) => lower.includes(g.toLowerCase()));
      const sentences = String(text).split(/[.!?]+/).filter((s) => s.trim().length > 4).length;
      const sentBonus = sentences >= 4 ? 25 : Math.round((sentences / 4) * 25);
      const grammar = Math.min(100, sentBonus + Math.round((foundGrammar.length / Math.min(3, w.grammarMarkers.length || 1)) * 75));

      const tokens = lower.replace(/[^a-z\u00c0-\u024f\s'-]/g, ' ').split(/\s+/).filter((t) => t.length > 2);
      const unique = new Set(tokens).size;
      const ttr = tokens.length ? unique / tokens.length : 0;
      const volumeGate = Math.min(1, words / Math.max(30, w.minWords * 0.7));
      const lexical = Math.min(100, Math.round(Math.min(1, ttr / 0.68) * 100 * volumeGate));

      const rawPct = Math.round((task + connectors + grammar + lexical) / 4);
      const finalPct = Math.max(0, Math.min(100, rawPct + (Number(calibrationPct) || 0)));
      const score = Math.round((finalPct / 100) * exam.maxPerSection * 2) / 2;

      return {
        words,
        rawPct,
        finalPct,
        score,
        criteria: { task, connectors, grammar, lexical },
        foundConnectors,
        foundGrammar
      };
    },

    computeReport(calibrationPct) {
      const ex = this.activeExam;
      const lQs = ex.listening.tracks.flatMap((t) => t.questions.map((q) => ({ ...q, section: 'Listening', sourceTitle: t.title })));
      const rQs = ex.reading.passages.flatMap((p) => p.questions.map((q) => ({ ...q, section: 'Reading', sourceTitle: p.title })));

      const scoreObj = (list) => {
        let correct = 0;
        const items = list.map((q) => {
          const userIdx = this.answers[q.id];
          const isCorrect = userIdx === q.answer;
          if (isCorrect) correct += 1;
          return { ...q, userIdx, isCorrect };
        });
        const pct = list.length ? Math.round((correct / list.length) * 100) : 0;
        const score = Math.round((pct / 100) * ex.maxPerSection * 2) / 2;
        return { correct, total: list.length, pct, score, items };
      };

      const listening = scoreObj(lQs);
      const reading = scoreObj(rQs);
      const writing = this.evaluateWriting(ex, this.writingText, this.checkedItems, calibrationPct);

      const maxTotal = ex.maxPerSection * 3;
      const totalScore = Math.round((listening.score + reading.score + writing.score) * 2) / 2;
      const totalPct = Math.round((totalScore / maxTotal) * 100);

      const elimReasons = [];
      if (listening.score < ex.minSectionScore) elimReasons.push(`Listening (${listening.score}/${ex.maxPerSection}) below ${ex.minSectionScore}`);
      if (reading.score < ex.minSectionScore) elimReasons.push(`Reading (${reading.score}/${ex.maxPerSection}) below ${ex.minSectionScore}`);
      if (writing.score < ex.minSectionScore) elimReasons.push(`Writing (${writing.score}/${ex.maxPerSection}) below ${ex.minSectionScore}`);

      let passed = false;
      if (ex.scoringMode === 'delf') {
        passed = totalPct >= ex.minTotalPct && elimReasons.length === 0;
      } else {
        passed = elimReasons.length === 0;
      }

      const verdictLabel = passed
        ? ({ fr: 'ADMIS \u2014 DIPL\u00d4ME OBTENU', de: 'BESTANDEN \u2014 ZERTIFIKAT ERREICHT', es: 'APTO \u2014 DIPLOMA OBTENIDO' }[ex.lang] || 'PASSED')
        : ({ fr: 'AJOURN\u00c9 \u2014 NON ADMIS', de: 'NICHT BESTANDEN', es: 'NO APTO' }[ex.lang] || 'NOT PASSED');

      return {
        exam: ex,
        date: VV.todayISO(),
        listening,
        reading,
        writing,
        totalScore,
        maxTotal,
        totalPct,
        passed,
        verdictLabel,
        elimReasons,
        allItems: listening.items.concat(reading.items)
      };
    },

    gradeActiveExam() {
      VV.closeModal('modal-confirm-submit');
      this.stopTimers();
      this.writingCalibration = 0;
      this.autopsyFilter = 'all';
      this.lastReport = this.computeReport(0);
      this.saveReportToHistory(this.lastReport, false); if (VV.sfx) VV.sfx.play(this.lastReport.passed ? 'fanfare' : 'wrong');
      this.mode = 'report';
      this.showPane('report');
      this.renderReport();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    },

    saveReportToHistory(rep, replaceLatest) {
      const entry = {
        examId: rep.exam.id,
        examCode: rep.exam.code,
        lang: rep.exam.lang,
        level: rep.exam.level,
        totalScore: rep.totalScore,
        maxScore: rep.maxTotal,
        pct: rep.totalPct,
        passed: rep.passed,
        listeningPct: rep.listening.pct,
        readingPct: rep.reading.pct,
        writingPct: rep.writing.finalPct,
        date: rep.date
      };
      if (replaceLatest && VV.state.examHistory.length && VV.state.examHistory[0].examId === entry.examId) {
        VV.state.examHistory[0] = entry;
        const best = VV.state.bestExamScores[entry.examId];
        if (!best || entry.pct >= best.pct || (entry.passed && !best.passed)) {
          VV.state.bestExamScores[entry.examId] = entry;
        }
        VV.saveState();
      } else {
        VV.recordExamResult(entry);
      }
    },

    /* OFFICIAL REPORT CARD + TRAP AUTOPSY + VALID XML .SVG DIPLOMA */
    downloadSvgDiploma(rep, rawName) {
      const name = String(rawName || '').trim() || 'Candidate';
      const ex = rep.exam;
      const themes = {
        fr: { bg: '#0B132B', accent: '#D4AF37', stripe1: '#0055A4', stripe2: '#FFFFFF', stripe3: '#EF4135', seal: 'R\u00c9PUBLIQUE FRAN\u00c7AISE' },
        de: { bg: '#111827', accent: '#F59E0B', stripe1: '#111111', stripe2: '#DD0000', stripe3: '#FFCE00', seal: 'GOETHE-INSTITUT MOCK' },
        es: { bg: '#1C1018', accent: '#F59E0B', stripe1: '#AA151B', stripe2: '#F1BF00', stripe3: '#AA151B', seal: 'INSTITUTO CERVANTES MOCK' }
      }[ex.lang] || { bg: '#0B0F19', accent: '#F59E0B', stripe1: '#6366F1', stripe2: '#FFFFFF', stripe3: '#F59E0B', seal: 'VERBAVIA' };

      const svg = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="760" viewBox="0 0 1100 760">',
        `<rect width="1100" height="760" fill="${themes.bg}" />`,
        `<rect x="28" y="28" width="1044" height="704" fill="none" stroke="${themes.accent}" stroke-width="3" rx="14" />`,
        `<rect x="42" y="42" width="1016" height="676" fill="none" stroke="${themes.accent}" stroke-opacity="0.35" stroke-width="1" rx="8" />`,
        `<rect x="42" y="42" width="338" height="10" fill="${themes.stripe1}" />`,
        `<rect x="380" y="42" width="340" height="10" fill="${themes.stripe2}" />`,
        `<rect x="720" y="42" width="338" height="10" fill="${themes.stripe3}" />`,
        `<text x="550" y="122" text-anchor="middle" fill="${themes.accent}" font-family="Georgia, serif" font-size="16" letter-spacing="5">${VV.escapeHtml(themes.seal)} \u00b7 VERBAVIA CANON STUDIO</text>`,
        `<text x="550" y="185" text-anchor="middle" fill="#F8FAFC" font-family="Georgia, serif" font-size="38" font-weight="bold">${VV.escapeHtml(ex.diplomaTitle)}</text>`,
        `<text x="550" y="226" text-anchor="middle" fill="#94A3B8" font-family="Arial, sans-serif" font-size="16">Hardened Mock Certification (${VV.escapeHtml(ex.hardeningLabel)} \u00b7 Listening, Reading & Writing)</text>`,
        '<text x="550" y="295" text-anchor="middle" fill="#CBD5E1" font-family="Georgia, serif" font-size="18">Awarded with distinction to</text>',
        `<text x="550" y="362" text-anchor="middle" fill="${themes.accent}" font-family="Georgia, serif" font-size="48" font-weight="bold">${VV.escapeHtml(name)}</text>`,
        `<line x1="250" y1="386" x2="850" y2="386" stroke="${themes.accent}" stroke-opacity="0.45" stroke-width="1.5" />`,
        `<text x="550" y="445" text-anchor="middle" fill="#E2E8F0" font-family="Arial, sans-serif" font-size="20" font-weight="bold">${VV.escapeHtml(rep.verdictLabel)} \u2014 ${rep.totalScore}/${rep.maxTotal} (${rep.totalPct}%)</text>`,
        `<text x="550" y="490" text-anchor="middle" fill="#94A3B8" font-family="monospace" font-size="16">Listening: ${rep.listening.score}/${ex.maxPerSection} (${rep.listening.pct}%)  |  Reading: ${rep.reading.score}/${ex.maxPerSection} (${rep.reading.pct}%)  |  Writing: ${rep.writing.score}/${ex.maxPerSection} (${rep.writing.finalPct}%)</text>`,
        `<circle cx="550" cy="590" r="46" fill="none" stroke="${themes.accent}" stroke-width="2.5" />`,
        `<text x="550" y="586" text-anchor="middle" fill="${themes.accent}" font-family="Georgia, serif" font-size="22" font-weight="bold">${VV.escapeHtml(ex.level)}</text>`,
        '<text x="550" y="608" text-anchor="middle" fill="#CBD5E1" font-family="monospace" font-size="11">VERIFIED</text>',
        `<text x="110" y="675" fill="#94A3B8" font-family="monospace" font-size="13">Date: ${VV.escapeHtml(rep.date)}</text>`,
        `<text x="990" y="675" text-anchor="end" fill="#94A3B8" font-family="monospace" font-size="13">verbavia.pages.dev \u00b7 ${VV.escapeHtml(ex.code)}</text>`,
        '</svg>'
      ].join('\n');

      const blob = new Blob([svg], { type: 'image/svg+xml;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `VerbaVia-${ex.id}-Diploma-${rep.date}.svg`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      VV.toast('Official .SVG Diploma downloaded!', 'success');
    },

    renderReport() {
      const root = document.getElementById('exams-report');
      const rep = this.lastReport;
      if (!root || !rep) return;

      const ex = rep.exam;
      const w = rep.writing;

      const filteredItems = rep.allItems.filter((it) => {
        if (this.autopsyFilter === 'wrong') return !it.isCorrect;
        if (this.autopsyFilter === 'traps') return it.isTrap;
        return true;
      });

      const autopsyHtml = filteredItems.map((it) => {
        const userAns = it.userIdx !== undefined ? it.options[it.userIdx] : '(No answer)';
        const rightAns = it.options[it.answer];
        return `
          <div class="rounded-xl border p-4 space-y-2 ${it.isCorrect ? 'border-emerald-500/30 bg-emerald-500/5' : 'border-rose-500/35 bg-rose-500/5'}">
            <div class="flex flex-wrap items-center justify-between gap-2 text-[11px] font-mono">
              <span>${VV.escapeHtml(it.section)} · ${VV.escapeHtml(it.sourceTitle)}</span>
              <div class="flex items-center gap-1.5">
                ${it.isTrap ? `<span class="px-2 py-0.5 rounded bg-amber-500/20 text-amber-600 dark:text-amber-300 font-bold">TRAP: ${VV.escapeHtml(it.trapTag)}</span>` : ''}
                <span class="font-bold ${it.isCorrect ? 'text-emerald-500' : 'text-rose-500'}">${it.isCorrect ? 'CORRECT' : 'MISSED'}</span>
              </div>
            </div>
            <div class="text-sm font-semibold">${VV.escapeHtml(it.prompt)}</div>
            <div class="text-xs space-y-0.5">
              <div>Your answer: <strong class="${it.isCorrect ? 'text-emerald-500' : 'text-rose-500'}">${VV.escapeHtml(userAns)}</strong></div>
              ${!it.isCorrect ? `<div>Official key: <strong class="text-emerald-500">${VV.escapeHtml(rightAns)}</strong></div>` : ''}
            </div>
            <p class="text-xs text-slate-600 dark:text-slate-300 border-t border-slate-200/70 dark:border-slate-800 pt-2">${VV.escapeHtml(it.explanation)}</p>
          </div>`;
      }).join('');

      const transcriptsHtml = ex.listening.tracks.map((tr) => `
        <div class="rounded-xl bg-slate-50 dark:bg-slate-950/70 border border-slate-200 dark:border-slate-800 p-4 space-y-1.5">
          <div class="text-xs font-bold text-amber-500">${VV.escapeHtml(tr.title)}</div>
          <p class="text-xs leading-relaxed text-slate-700 dark:text-slate-300">${VV.escapeHtml(tr.transcript)}</p>
        </div>`).join('');

      root.innerHTML = `
        <div class="rounded-2xl border p-6 sm:p-8 space-y-5 ${rep.passed ? 'border-emerald-500/45 bg-emerald-500/10' : 'border-rose-500/45 bg-rose-500/10'}">
          <div class="flex flex-wrap items-start justify-between gap-4">
            <div class="space-y-1">
              <div class="text-xs font-mono uppercase tracking-widest ${rep.passed ? 'text-emerald-500' : 'text-rose-500'}">${VV.escapeHtml(ex.code)} · Official Report Card</div>
              <h1 class="font-serif text-3xl font-bold">${VV.escapeHtml(rep.verdictLabel)}</h1>
              <p class="text-xs text-slate-600 dark:text-slate-300">
                Total Score: <strong class="font-mono text-sm">${rep.totalScore} / ${rep.maxTotal} (${rep.totalPct}%)</strong>
                ${rep.elimReasons.length ? ` · <span class="text-rose-500 font-semibold">Threshold Alert: ${VV.escapeHtml(rep.elimReasons.join(' | '))}</span>` : ''}
              </p>
            </div>
            <div class="flex flex-wrap gap-2">
              <button type="button" id="rep-btn-catalog" class="px-4 py-2 rounded-xl text-xs font-bold border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900">Back to Canon Exams</button>
              <button type="button" id="rep-btn-analytics" class="px-4 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white">View Readiness Analytics</button>
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
            ${[
              ['Listening', rep.listening.score, rep.listening.pct, `${rep.listening.correct}/${rep.listening.total} correct`],
              ['Reading', rep.reading.score, rep.reading.pct, `${rep.reading.correct}/${rep.reading.total} correct`],
              ['Writing (Heuristic)', w.score, w.finalPct, `${w.words} words (${this.writingCalibration >= 0 ? '+' : ''}${this.writingCalibration}% cal.)`]
            ].map(([name, sc, p, sub]) => {
              const ok = sc >= ex.minSectionScore;
              return `
                <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-white/90 dark:bg-editorial-card p-4">
                  <div class="flex items-center justify-between text-xs">
                    <span class="font-bold">${name}</span>
                    <span class="font-mono ${ok ? 'text-emerald-500' : 'text-rose-500'}">${ok ? 'PASS' : `< ${ex.minSectionScore}`}</span>
                  </div>
                  <div class="font-serif text-2xl font-bold mt-1">${sc} <span class="text-xs font-mono text-slate-400">/ ${ex.maxPerSection} (${p}%)</span></div>
                  <div class="text-[11px] text-slate-400 mt-0.5">${sub}</div>
                </div>`;
            }).join('')}
          </div>

          ${rep.passed ? `
            <div class="rounded-xl border border-amber-500/40 bg-white/90 dark:bg-slate-950/70 p-4 flex flex-wrap items-center gap-3">
              <input id="rep-diploma-name" type="text" value="${VV.escapeHtml(this.candidateName)}" placeholder="Candidate Name on Diploma" class="flex-1 min-w-[200px] px-3 py-2 rounded-lg text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700" />
              <button type="button" id="rep-btn-diploma" class="px-4 py-2 rounded-lg text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400 transition">Download Official .SVG Diploma</button>
            </div>` : ''}
        </div>

        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-6 space-y-4">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <h2 class="font-serif text-xl font-bold">Writing Heuristic Examiner & Honest Calibration</h2>
            <span class="text-xs font-mono text-amber-500">Raw Heuristic: ${w.rawPct}% → Calibrated: ${w.finalPct}%</span>
          </div>
          <div class="grid grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
            ${[
              ['Task & Length', w.criteria.task],
              ['Connectors', w.criteria.connectors],
              ['Grammar Range', w.criteria.grammar],
              ['Lexical Diversity', w.criteria.lexical]
            ].map(([lbl, val]) => `
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-3 space-y-1.5">
                <div class="flex justify-between"><span>${lbl}</span><strong class="font-mono">${val}%</strong></div>
                <div class="h-1.5 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden"><div class="h-full bg-amber-500" style="width:${val}%"></div></div>
              </div>`).join('')}
          </div>

          <div class="rounded-xl bg-slate-50 dark:bg-slate-950/70 border border-slate-200 dark:border-slate-800 p-4 space-y-2">
            <div class="flex items-center justify-between text-xs">
              <label for="rep-cal-slider" class="font-semibold">Self-Calibration Adjustment (\u00b120% after comparing with Model Answer):</label>
              <span class="font-mono font-bold text-amber-500">${this.writingCalibration >= 0 ? '+' : ''}${this.writingCalibration}%</span>
            </div>
            <input id="rep-cal-slider" type="range" min="-20" max="20" step="5" value="${this.writingCalibration}" class="w-full accent-amber-500" />
          </div>

          <details class="rounded-xl border border-slate-200 dark:border-slate-800 p-4">
            <summary class="text-xs font-bold cursor-pointer text-indigo-500">Compare with Official-Grade Model Answer (${ex.code})</summary>
            <div class="mt-3 pt-3 border-t border-slate-200 dark:border-slate-800 whitespace-pre-line text-sm leading-relaxed text-slate-700 dark:text-slate-200">${VV.escapeHtml(ex.writing.modelAnswer)}</div>
          </details>
        </div>

        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-6 space-y-4">
          <div class="flex flex-wrap items-center justify-between gap-3">
            <h2 class="font-serif text-xl font-bold">Trap Autopsy & Unlocked Transcripts</h2>
            <div class="flex items-center gap-1.5">
              ${[['all', 'All'], ['wrong', 'Incorrect Only'], ['traps', 'Traps']].map(([f, lbl]) => `
                <button type="button" data-autopsy-filter="${f}" class="px-3 py-1 rounded-lg text-xs font-bold transition ${this.autopsyFilter === f ? 'bg-amber-500 text-slate-950' : 'bg-slate-100 dark:bg-slate-900'}">${lbl}</button>
              `).join('')}
            </div>
          </div>

          <details class="rounded-xl border border-sky-500/30 bg-sky-500/5 p-4">
            <summary class="text-xs font-bold cursor-pointer text-sky-500">View Unlocked Listening Transcripts (${ex.listening.tracks.length} audio documents)</summary>
            <div class="mt-3 space-y-3">${transcriptsHtml}</div>
          </details>

          <div class="space-y-3">
            ${autopsyHtml || '<p class="text-xs text-slate-400 text-center py-4">Zero items in this filter.</p>'}
          </div>
        </div>
      `;

      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      bind('rep-btn-catalog', () => {
        this.mode = 'catalog';
        this.showPane('catalog');
        if (VV.router) VV.router.syncViewUrl('exams');
        this.renderCatalog();
      });
      bind('rep-btn-analytics', () => VV.switchView('analytics'));

      const nameInp = document.getElementById('rep-diploma-name');
      if (nameInp) nameInp.oninput = () => { this.candidateName = nameInp.value; };
      bind('rep-btn-diploma', () => this.downloadSvgDiploma(rep, this.candidateName));

      const slider = document.getElementById('rep-cal-slider');
      if (slider) {
        slider.onchange = () => {
          this.writingCalibration = Number(slider.value);
          this.lastReport = this.computeReport(this.writingCalibration);
          this.saveReportToHistory(this.lastReport, true);
          this.renderReport();
        };
      }

      document.querySelectorAll('[data-autopsy-filter]').forEach((b) => {
        b.onclick = () => {
          this.autopsyFilter = b.dataset.autopsyFilter;
          this.renderReport();
        };
      });
    }
  };

  function bindExamConfirmModal() {
    const btn = document.getElementById('btn-confirm-grade-exam');
    if (btn) {
      btn.addEventListener('click', () => VV.examsApp.gradeActiveExam());
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', bindExamConfirmModal);
  } else {
    bindExamConfirmModal();
  }
})(window);