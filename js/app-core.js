/* VerbaVia - Core UI (Deferred-Mastery Checkpoint Workflow, Pending Queue, A1-C2 Scale) */
(function (global) {
  'use strict';

  const VV = (global.VV = global.VV || {});
  VV.currentView = 'home';

  VV.renderTicker = function () {
    const track = document.getElementById('rule-ticker-track');
    if (!track) return;
    const lang = VV.getLang();
    const tips = (VV.RULE_TICKER && VV.RULE_TICKER[lang]) || [];
    if (!tips.length) return;
    track.innerHTML = tips.concat(tips).map((t) =>
      `<span class="inline-flex items-center gap-2"><span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span>${VV.escapeHtml(t)}</span>`
    ).join('');
  };

  VV.switchView = function (viewName, arg) {
    const allowed = ['home', 'flashcards', 'all-cards', 'verbs', 'grammar', 'exams', 'analytics'];
    const target = allowed.includes(viewName) ? viewName : 'home';
    VV.currentView = target;
    if (VV.tts) VV.tts.stop();

    allowed.forEach((v) => {
      const el = document.getElementById(`view-${v}`);
      if (el) el.classList.toggle('hidden', v !== target);
    });
    document.querySelectorAll('.nav-btn').forEach((btn) => btn.classList.toggle('is-active', btn.dataset.view === target));

    if (target === 'home') VV.renderHome();
    else if (target === 'flashcards') VV.flashcardsApp.open(arg);
    else if (target === 'all-cards') VV.explorerApp.render();
    else if (target === 'verbs' && VV.verbsApp) VV.verbsApp.render();
    else if (target === 'grammar') VV.grammarApp.render();
    else if (target === 'exams' && VV.examsApp) VV.examsApp.onViewEnter();
    else if (target === 'analytics') VV.analyticsApp.render();

    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  /* HOME DASHBOARD */
  VV.renderHome = async function () {
    const root = document.getElementById('view-home');
    if (!root) return;
    const lang = VV.getLang();
    const meta = VV.LANG_META[lang];
    const manifest = await VV.loadDeckManifest();
    const langMan = (manifest && manifest[lang]) || {};

    let totAll = 0, totMastered = 0, totPending = 0, totRecovery = 0;
    const levelCards = meta.levels.map((lvl) => {
      const fb = ((VV.EMBEDDED_DECKS[lang] && VV.EMBEDDED_DECKS[lang][lvl]) || []).length;
      const stats = VV.getDeckCountsFast(lang, lvl, Number(langMan[lvl]) || fb);
      totAll += stats.total; totMastered += stats.mastered; totPending += stats.pending; totRecovery += stats.recovery;

      const lvlPct = stats.total ? Math.round((stats.mastered / stats.total) * 100) : 0;
      const examObj = VV.CANON_EXAMS && VV.CANON_EXAMS[lang] && VV.CANON_EXAMS[lang][lvl];
      const best = VV.state.bestExamScores && VV.state.bestExamScores[`${lang}-${lvl}`];
      const immTag = VV.isB1Plus(lvl)
        ? '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-indigo-500/15 text-indigo-500 border border-indigo-500/30">B1+ Immersion</span>'
        : '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-slate-500/15 text-slate-400">Guided</span>';

      const rightBtn = examObj
        ? `<button type="button" data-home-exam="${lvl}" class="px-3 py-2 rounded-xl text-xs font-bold border border-amber-500/45 text-amber-600 dark:text-amber-400 hover:bg-amber-500/10 transition">Canon Mock</button>`
        : `<button type="button" data-home-browse="${lvl}" class="px-3 py-2 rounded-xl text-xs font-bold border border-slate-300 dark:border-slate-700 hover:border-indigo-500 transition">Browse Deck</button>`;

      return `
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-5 flex flex-col justify-between gap-4 shadow-sm hover:border-amber-500/50 transition">
          <div class="space-y-2">
            <div class="flex items-center justify-between gap-2">
              <div class="flex items-center gap-2">
                <span class="font-serif text-2xl font-bold">${lvl}</span>
                <span class="text-xs font-mono text-slate-500 dark:text-slate-400">${examObj ? VV.escapeHtml(examObj.code) : `${meta.name} Lexicon`}</span>
              </div>
              ${immTag}
            </div>
            <div class="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
              <span>${stats.mastered.toLocaleString()} / ${stats.total.toLocaleString()} mastered</span>
              <span class="font-mono font-bold ${lvlPct >= 80 ? 'text-emerald-500' : 'text-amber-500'}">${lvlPct}%</span>
            </div>
            <div class="h-2 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
              <div class="h-full rounded-full bg-gradient-to-r from-amber-500 to-emerald-500" style="width:${lvlPct}%"></div>
            </div>
            <div class="flex flex-wrap items-center gap-2 text-[11px] pt-1">
              ${stats.pending > 0 ? `<span class="px-2 py-0.5 rounded bg-amber-500/15 text-amber-500 font-semibold">${stats.pending} Pending Quiz</span>` : ''}
              ${stats.recovery > 0 ? `<span class="px-2 py-0.5 rounded bg-rose-500/15 text-rose-500 font-semibold">${stats.recovery} Recovery</span>` : (stats.pending === 0 ? '<span class="text-slate-400">0 in Recovery</span>' : '')}
              ${best ? `<span class="ml-auto font-mono ${best.passed ? 'text-emerald-500' : 'text-amber-500'}">Best Mock: ${best.pct}%</span>` : ''}
            </div>
          </div>
          <div class="grid grid-cols-2 gap-2 pt-2 border-t border-slate-200/70 dark:border-slate-800">
            <button type="button" data-home-study="${lvl}" class="px-3 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white hover:bg-indigo-500 transition">Study Deck</button>
            ${rightBtn}
          </div>
        </div>`;
    });

    const pct = totAll ? Math.round((totMastered / totAll) * 100) : 0;
    const streak = (VV.state && VV.state.streak && VV.state.streak.count) || 1;
    const verbStats = (VV.state && VV.state.verbStats && VV.state.verbStats.byLang[lang]) || { attempted: 0, correct: 0 };
    const verbPct = verbStats.attempted ? Math.round((verbStats.correct / verbStats.attempted) * 100) : 0;

    root.innerHTML = `
      <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-gradient-to-br from-white via-white to-amber-50/40 dark:from-editorial-card dark:via-editorial-card dark:to-indigo-950/30 p-6 sm:p-8 shadow-sm">
        <div class="flex flex-wrap items-start justify-between gap-6">
          <div class="space-y-3 max-w-2xl">
            <div class="inline-flex items-center gap-2 px-2.5 py-1 rounded-full text-[11px] font-mono bg-amber-500/15 text-amber-600 dark:text-amber-400 border border-amber-500/30">
              <span>${VV.escapeHtml(meta.name)} (${VV.escapeHtml(meta.native)})</span>
              <span>·</span>
              <span>A1\u2013C2</span>
              <span>·</span>
              <span>${totAll.toLocaleString()} Cards</span>
            </div>
            <h1 class="font-serif text-3xl sm:text-4xl font-bold tracking-tight">Master European Languages to C2 Fluency</h1>
            <p class="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              Frequency-ranked A1\u2013C2 flashcards with noun gender masking, IPA phonetics, verb conjugation drills, and hardened ${VV.escapeHtml(meta.examSystem)} mocks. Cards qualify via <strong>1x Best</strong> or <strong>3x Good</strong> and earn <strong>Mastered</strong> only after passing the 25-Card Checkpoint Quiz.
            </p>
            <div class="flex flex-wrap gap-2.5 pt-2">
              <button type="button" id="home-btn-study" class="px-5 py-2.5 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400 transition">Continue ${VV.getLevel(lang)} Flashcards →</button>
              <button type="button" id="home-btn-verbs" class="px-4 py-2.5 rounded-xl text-xs font-bold bg-indigo-600 text-white hover:bg-indigo-500 transition">Verb Conjugation Studio</button>
              <button type="button" id="home-btn-exams" class="px-4 py-2.5 rounded-xl text-xs font-bold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Canon Mock Exams</button>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-3 w-full sm:w-auto min-w-[260px]">
            <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-slate-950/60 p-3.5">
              <div class="text-[11px] text-slate-500 dark:text-slate-400">Verified Mastered</div>
              <div class="font-serif text-2xl font-bold text-emerald-500">${pct}%</div>
              <div class="text-[10px] font-mono text-slate-400">${totMastered.toLocaleString()}/${totAll.toLocaleString()}</div>
            </div>
            <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-slate-950/60 p-3.5">
              <div class="text-[11px] text-slate-500 dark:text-slate-400">Checkpoint Queue</div>
              <div class="font-serif text-2xl font-bold text-amber-500">${VV.state.checkpointCounter}/${VV.CHECKPOINT_TARGET}</div>
              <div class="text-[10px] font-mono text-slate-400">${totPending} pending in ${lang.toUpperCase()}</div>
            </div>
            <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-slate-950/60 p-3.5">
              <div class="text-[11px] text-slate-500 dark:text-slate-400">Study Streak</div>
              <div class="font-serif text-2xl font-bold text-amber-500">${streak}d</div>
              <div class="text-[10px] font-mono text-slate-400">${totRecovery} in 2x Recovery</div>
            </div>
            <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-slate-950/60 p-3.5">
              <div class="text-[11px] text-slate-500 dark:text-slate-400">Verb Drills</div>
              <div class="font-serif text-2xl font-bold text-indigo-400">${verbPct}%</div>
              <div class="text-[10px] font-mono text-slate-400">${verbStats.attempted} reps</div>
            </div>
          </div>
        </div>
      </div>

      <div class="space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <h2 class="font-serif text-xl font-bold">CEFR Tracks (A1\u2013C2) \u2014 ${VV.escapeHtml(meta.name)}</h2>
          <span class="text-xs text-slate-500 dark:text-slate-400">1x Best or 3x Good → 25-Card Checkpoint → Mastered</span>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">${levelCards.join('')}</div>
      </div>
    `;

    const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
    bind('home-btn-study', () => VV.switchView('flashcards'));
    bind('home-btn-verbs', () => VV.switchView('verbs'));
    bind('home-btn-exams', () => VV.switchView('exams'));
    document.querySelectorAll('[data-home-study]').forEach((b) => { b.onclick = () => { VV.setLevel(b.dataset.homeStudy, lang); VV.switchView('flashcards'); }; });
    document.querySelectorAll('[data-home-exam]').forEach((b) => { b.onclick = () => { VV.setLevel(b.dataset.homeExam, lang); VV.switchView('exams'); if (VV.examsApp) VV.examsApp.startExam(lang, b.dataset.homeExam); }; });
    document.querySelectorAll('[data-home-browse]').forEach((b) => { b.onclick = () => { VV.explorerApp.levelFilter = b.dataset.homeBrowse; VV.explorerApp.page = 1; VV.switchView('all-cards'); }; });
  };

  /* FLASHCARD STUDIO */
  VV.flashcardsApp = {
    filter: 'due', queue: [], totalDeckCards: 0, index: 0, flipped: false, peekEn: false, deckSource: 'embedded',

    async open(focusCardId) {
      const root = document.getElementById('view-flashcards');
      if (root && !this.queue.length) root.innerHTML = '<div class="py-16 text-center text-xs font-mono text-slate-400">Loading CEFR deck...</div>';
      const lang = VV.getLang();
      const level = VV.getLevel(lang);
      const deck = await VV.loadDeck(lang, level);
      this.deckSource = deck.source;
      this.totalDeckCards = deck.cards.length;

      let list = deck.cards.slice();
      if (focusCardId) this.filter = 'all';

      // 'due' excludes both verified 'mastered' AND 'pending' (already waiting for the checkpoint quiz)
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
      }

      const batchSize = Number(VV.state.prefs.batchSize || 20);
      if (focusCardId) {
        const targetIdx = list.findIndex((c) => c.id === focusCardId);
        if (targetIdx >= 0 && batchSize > 0 && list.length > batchSize) {
          const sliceStart = Math.max(0, targetIdx - Math.floor(batchSize / 2));
          list = list.slice(sliceStart, sliceStart + batchSize);
        }
      } else if (batchSize > 0 && list.length > batchSize) {
        list = list.slice(0, batchSize);
      }

      this.queue = list;
      this.index = focusCardId ? Math.max(0, this.queue.findIndex((c) => c.id === focusCardId)) : 0;
      this.flipped = false;
      this.peekEn = false;
      this.render();
    },

    shuffleQueue() {
      for (let i = this.queue.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        const tmp = this.queue[i]; this.queue[i] = this.queue[j]; this.queue[j] = tmp;
      }
      this.index = 0; this.flipped = false; this.peekEn = false;
      if (VV.sfx) VV.sfx.play('click');
      this.render();
      VV.toast('Current batch shuffled.', 'info');
    },

    currentCard() { return this.queue[this.index] || null; },

    flip() {
      if (!this.currentCard()) return;
      this.flipped = !this.flipped;
      if (VV.sfx) VV.sfx.play('flip');
      const inner = document.getElementById('fc-card-inner');
      if (inner) inner.classList.toggle('is-flipped', this.flipped);
    },

    step(delta) {
      if (!this.queue.length) return;
      this.index = (this.index + delta + this.queue.length) % this.queue.length;
      this.flipped = false; this.peekEn = false;
      if (VV.sfx) VV.sfx.play('click');
      this.render();
    },

    rate(rating) {
      const card = this.currentCard();
      if (!card) return;
      const res = VV.rateCard(card.id, rating);
      if (!res) return;

      if (rating === 'again') {
        const insertAt = Math.min(this.queue.length, this.index + 3);
        this.queue.splice(insertAt, 0, card);
        VV.toast('Queued for 2x Recovery (reappears in 2 cards).', 'warn');
      } else if (res.newlyQueuedForCheckpoint) {
        VV.toast(`Queued for Checkpoint (${res.checkpointCount}/${VV.CHECKPOINT_TARGET}): ${card.word}`, 'success');
      } else if (rating === 'good' && res.record.status === 'learning') {
        VV.toast(`Progress: ${res.record.goodCount}/${VV.GOOD_TO_QUALIFY} Good toward Checkpoint`, 'info');
      }

      if (this.index < this.queue.length - 1) {
        this.index += 1;
        this.flipped = false;
        this.peekEn = false;
        this.render();
      } else {
        VV.toast('Batch complete! Loading next due batch...', 'success');
        this.open();
      }

      if (res.checkpointDue) {
        VV.checkpointApp.start();
      }
    },

    render() {
      const root = document.getElementById('view-flashcards');
      if (!root) return;

      const lang = VV.getLang();
      const level = VV.getLevel(lang);
      const meta = VV.LANG_META[lang];
      const prefs = VV.state.prefs;
      const card = this.currentCard();
      const cpCount = VV.state.checkpointCounter || 0;

      const levelPills = meta.levels.map((lvl) => {
        const active = lvl === level ? 'bg-amber-500 text-slate-950 font-bold' : 'bg-slate-100 dark:bg-slate-900 text-slate-600 dark:text-slate-300 hover:border-amber-500/50';
        return `<button type="button" data-fc-level="${lvl}" class="px-3 py-1.5 rounded-lg text-xs border border-slate-200 dark:border-slate-800 transition ${active}">${lvl}</button>`;
      }).join('');

      const filterPills = [
        { id: 'due', label: 'Due' },
        { id: 'pending', label: 'Pending Quiz' },
        { id: 'recovery', label: '2x Recovery' },
        { id: 'mastered', label: 'Mastered' },
        { id: 'all', label: 'All' }
      ].map((f) => {
        const active = this.filter === f.id ? 'bg-indigo-600 text-white font-bold' : 'bg-slate-100 dark:bg-slate-900 text-slate-600 dark:text-slate-300';
        return `<button type="button" data-fc-filter="${f.id}" class="px-2.5 py-1 rounded-lg text-xs transition ${active}">${f.label}</button>`;
      }).join('');

      let cardHtml = '';
      if (!card) {
        cardHtml = `
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-10 text-center space-y-3">
            <h2 class="font-serif text-2xl font-bold">No cards match this filter</h2>
            <p class="text-sm text-slate-500 dark:text-slate-400">${cpCount > 0 ? `You have ${cpCount} card(s) waiting in your Checkpoint Queue.` : 'Try switching filters or selecting another CEFR level (A1\u2013C2).'}</p>
            <div class="flex justify-center gap-2">
              <button type="button" id="fc-btn-reset-filter" class="px-4 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white">Show All Cards</button>
              ${cpCount > 0 ? '<button type="button" id="fc-btn-start-cp-empty" class="px-4 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950">Take Checkpoint Quiz Now</button>' : ''}
            </div>
          </div>`;
      } else {
        const rec = VV.getCardRecord(card.id);
        const gm = VV.genderMeta(card.gender, card.article);
        const hasArticle = Boolean(card.article);
        const isImmersion = prefs.immersionB1Plus && VV.isB1Plus(level);
        const displayArticle = hasArticle
          ? (prefs.maskArticles && !this.flipped
            ? '<span class="px-2 py-0.5 rounded bg-amber-500/20 text-amber-500 font-mono text-xl mr-1.5">[___]</span>'
            : `<span class="text-slate-400 mr-1.5">${VV.escapeHtml(card.article)}</span>`)
          : '';

        const statusBadge = {
          new: '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-slate-500/15 text-slate-400">NEW</span>',
          learning: `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-indigo-500/15 text-indigo-400">LEARNING (${rec.goodCount}/${VV.GOOD_TO_QUALIFY})</span>`,
          recovery: `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-rose-500/15 text-rose-400">2x RECOVERY (${rec.recoveryLeft} left)</span>`,
          pending: '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-amber-500/20 text-amber-500 border border-amber-500/35">PENDING CHECKPOINT</span>',
          mastered: '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-emerald-500/15 text-emerald-400">MASTERED</span>'
        }[rec.status] || '';

        const genderTag = prefs.showGender
          ? (prefs.maskArticles && hasArticle && !this.flipped
            ? '<span class="gender-badge gender-none">GENDER MASKED</span>'
            : `<span class="gender-badge ${gm.cls}">${VV.escapeHtml(gm.tag)}</span>`)
          : '';

        const backMeaning = (!isImmersion || this.peekEn)
          ? `<div class="font-serif text-2xl sm:text-3xl font-bold text-amber-500">${VV.escapeHtml(card.meaning)}</div>`
          : `<div class="flex flex-wrap items-center gap-2"><span class="text-xs font-mono px-2.5 py-1 rounded-lg bg-indigo-500/15 text-indigo-400 border border-indigo-500/30">B1+ Immersion Active</span><button type="button" id="fc-btn-peek-en" class="px-3 py-1 rounded-lg text-xs font-bold bg-amber-500/20 text-amber-500 hover:bg-amber-500/30 transition">Peek EN</button></div>`;

        const backExampleEn = (!isImmersion || this.peekEn) && card.exampleEn
          ? `<p class="text-xs text-slate-500 dark:text-slate-400 italic">${VV.escapeHtml(card.exampleEn)}</p>` : '';

        cardHtml = `
          <div class="card-scene max-w-3xl mx-auto">
            <div id="fc-card-inner" class="card-inner ${this.flipped ? 'is-flipped' : ''}">
              <div class="card-face rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-editorial-card p-6 sm:p-8 shadow-lg">
                <div class="flex flex-wrap items-center justify-between gap-2">
                  <div class="flex items-center gap-2">
                    <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-amber-500/15 text-amber-500">${lang.toUpperCase()} ${level}</span>
                    ${statusBadge}
                    ${genderTag}
                  </div>
                  <span class="text-xs font-mono text-slate-400">Batch ${this.index + 1}/${this.queue.length} · Deck ${this.totalDeckCards.toLocaleString()}</span>
                </div>

                <div class="text-center space-y-3 py-6">
                  <div class="font-serif text-3xl sm:text-5xl font-bold tracking-tight">${displayArticle}${VV.escapeHtml(card.word)}</div>
                  ${prefs.showIPA && card.ipa ? `<div class="font-mono text-sm text-indigo-500 dark:text-indigo-300">${VV.escapeHtml(card.ipa)}</div>` : ''}
                  <div class="text-xs uppercase tracking-widest text-slate-400">${VV.escapeHtml(card.pos || '')}</div>
                  <div class="pt-2"><button type="button" id="fc-btn-speak-front" class="px-3.5 py-1.5 rounded-full text-xs font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Pronounce (${meta.bcp47})</button></div>
                </div>

                <div class="text-center text-[11px] text-slate-400">Click card or press <kbd class="px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono">Space</kbd> to flip</div>
              </div>

              <div class="card-face card-back rounded-2xl border border-amber-500/45 bg-white dark:bg-editorial-card p-6 sm:p-8 shadow-lg">
                <div class="flex flex-wrap items-center justify-between gap-2">
                  <div class="flex items-center gap-2">
                    <span class="font-bold text-sm">${hasArticle ? `${VV.escapeHtml(card.article)} ` : ''}${VV.escapeHtml(card.word)}</span>
                    <span class="gender-badge ${gm.cls}">${VV.escapeHtml(gm.tag)}</span>
                    ${prefs.showIPA && card.ipa ? `<span class="font-mono text-xs text-slate-400">${VV.escapeHtml(card.ipa)}</span>` : ''}
                  </div>
                  ${card.example ? '<button type="button" id="fc-btn-speak-ex" class="px-3 py-1 rounded-lg text-xs font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Play Example</button>' : ''}
                </div>

                <div class="space-y-4 my-auto py-3">
                  ${backMeaning}
                  ${card.example ? `<div class="rounded-xl bg-slate-50 dark:bg-slate-950/75 border border-slate-200 dark:border-slate-800 p-4 space-y-1.5"><p class="text-sm font-medium leading-relaxed">${VV.escapeHtml(card.example)}</p>${backExampleEn}</div>` : ''}
                  ${card.note ? `<div class="text-xs text-slate-600 dark:text-slate-300 border-l-2 border-amber-500 pl-3"><strong>Note:</strong> ${VV.escapeHtml(card.note)}</div>` : ''}
                </div>

                <div class="text-center text-[11px] text-slate-400">Rate recall below (Keys <kbd class="px-1 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono">1</kbd>\u2013<kbd class="px-1 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono">4</kbd>)</div>
              </div>
            </div>
          </div>

          <div class="max-w-3xl mx-auto space-y-3">
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
              <button type="button" data-fc-rate="again" class="p-3 rounded-xl border border-rose-500/40 bg-rose-500/10 hover:bg-rose-500/20 text-rose-600 dark:text-rose-300 transition text-center">
                <div class="text-xs font-bold">1 · Again</div>
                <div class="text-[10px] opacity-80">2x Recovery Queue</div>
              </button>
              <button type="button" data-fc-rate="hard" class="p-3 rounded-xl border border-amber-500/40 bg-amber-500/10 hover:bg-amber-500/20 text-amber-600 dark:text-amber-300 transition text-center">
                <div class="text-xs font-bold">2 · Hard</div>
                <div class="text-[10px] opacity-80">Keep in Learning</div>
              </button>
              <button type="button" data-fc-rate="good" class="p-3 rounded-xl border border-indigo-500/40 bg-indigo-500/10 hover:bg-indigo-500/20 text-indigo-600 dark:text-indigo-300 transition text-center">
                <div class="text-xs font-bold">3 · Good</div>
                <div class="text-[10px] opacity-80">3x Good → Checkpoint</div>
              </button>
              <button type="button" data-fc-rate="best" class="p-3 rounded-xl border border-emerald-500/40 bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-600 dark:text-emerald-300 transition text-center">
                <div class="text-xs font-bold">4 · Best</div>
                <div class="text-[10px] opacity-80">1x Best → Checkpoint</div>
              </button>
            </div>
            <div class="flex flex-wrap items-center justify-between gap-2 text-xs">
              <div class="flex items-center gap-2">
                <button type="button" id="fc-btn-prev" class="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">← Prev</button>
                <button type="button" id="fc-btn-next" class="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Next →</button>
                <button type="button" id="fc-btn-shuffle" class="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-indigo-500 transition">Shuffle</button>
              </div>
              <span class="text-[11px] text-slate-400">Shortcuts: Space Flip · A Audio · G Mask Articles</span>
            </div>
          </div>`;
      }

      root.innerHTML = `
        <div class="flex flex-wrap items-end justify-between gap-3">
          <div>
            <p class="text-xs font-mono uppercase tracking-widest text-amber-500">3D Flashcard Studio</p>
            <h1 class="font-serif text-2xl sm:text-3xl font-bold">${VV.escapeHtml(meta.name)} ${level} Deck (${this.totalDeckCards.toLocaleString()} words)</h1>
          </div>
          <div class="flex flex-wrap items-center gap-2">
            <span class="px-2.5 py-1 rounded-lg text-[11px] font-mono border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card">
              Source: ${this.deckSource === 'json' ? 'Static JSON' : 'Embedded Starter'}
            </span>
            <button type="button" id="fc-btn-checkpoint" class="px-3 py-1.5 rounded-lg text-xs font-bold border border-amber-500/45 bg-amber-500/10 text-amber-600 dark:text-amber-300 hover:bg-amber-500/20 transition">
              Checkpoint: ${cpCount}/${VV.CHECKPOINT_TARGET}
            </button>
          </div>
        </div>

        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 space-y-3">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div class="flex flex-wrap items-center gap-1.5">${levelPills}</div>
            <div class="flex flex-wrap items-center gap-1.5">${filterPills}</div>
          </div>
          <div class="flex flex-wrap items-center gap-4 pt-2 border-t border-slate-200/70 dark:border-slate-800 text-xs">
            <label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="showIPA" ${prefs.showIPA ? 'checked' : ''} class="accent-amber-500" /><span>IPA</span></label>
            <label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="showGender" ${prefs.showGender ? 'checked' : ''} class="accent-amber-500" /><span>Gender Tags</span></label>
            <label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="maskArticles" ${prefs.maskArticles ? 'checked' : ''} class="accent-amber-500" /><span>Mask Articles</span></label>
            <label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="immersionB1Plus" ${prefs.immersionB1Plus ? 'checked' : ''} class="accent-indigo-500" /><span>B1+ Immersion</span></label>
            <div class="ml-auto flex items-center gap-1.5">
              <span class="text-slate-400">Batch:</span>
              <select id="fc-batch-size" class="px-2 py-1 rounded-md bg-slate-100 dark:bg-slate-900 border border-slate-300 dark:border-slate-700 text-xs">
                ${[20, 50, 100, 250].map((n) => `<option value="${n}" ${Number(prefs.batchSize) === n ? 'selected' : ''}>${n}</option>`).join('')}
              </select>
            </div>
          </div>
        </div>

        ${cardHtml}
      `;

      this.bindEvents();
    },

    bindEvents() {
      document.querySelectorAll('[data-fc-level]').forEach((b) => { b.onclick = () => { VV.setLevel(b.dataset.fcLevel); this.open(); }; });
      document.querySelectorAll('[data-fc-filter]').forEach((b) => { b.onclick = () => { this.filter = b.dataset.fcFilter; this.open(); }; });
      document.querySelectorAll('[data-pref]').forEach((cb) => { cb.onchange = () => { VV.state.prefs[cb.dataset.pref] = cb.checked; VV.saveState(); this.render(); }; });
      const batchSel = document.getElementById('fc-batch-size');
      if (batchSel) batchSel.onchange = () => { VV.state.prefs.batchSize = Number(batchSel.value); VV.saveState(); this.open(); };
      const inner = document.getElementById('fc-card-inner');
      if (inner) inner.onclick = (e) => { if (!e.target.closest('button')) this.flip(); };

      const card = this.currentCard();
      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      bind('fc-btn-speak-front', () => { if (card) VV.tts.speak(card.article ? `${card.article} ${card.word}` : card.word, card.lang); });
      bind('fc-btn-speak-ex', () => { if (card && card.example) VV.tts.speak(card.example, card.lang); });
      bind('fc-btn-peek-en', () => { this.peekEn = true; this.render(); });
      bind('fc-btn-prev', () => this.step(-1));
      bind('fc-btn-next', () => this.step(1));
      bind('fc-btn-shuffle', () => this.shuffleQueue());
      bind('fc-btn-reset-filter', () => { this.filter = 'all'; this.open(); });
      bind('fc-btn-start-cp-empty', () => VV.checkpointApp.start());
      bind('fc-btn-checkpoint', () => VV.checkpointApp.start());
      document.querySelectorAll('[data-fc-rate]').forEach((b) => { b.onclick = () => this.rate(b.dataset.fcRate); });
    }
  };

  /* 25-CARD CHECKPOINT QUIZ (ONLY Gateway to 'mastered' Status) */
  VV.checkpointApp = {
    questions: [], index: 0, passedIds: [], missedIds: [], answered: false, chosen: null,

    async start(resumeDraft) {
      if (resumeDraft && Array.isArray(resumeDraft.questions) && resumeDraft.questions.length) {
        this.questions = resumeDraft.questions;
        this.index = resumeDraft.index || 0;
        this.passedIds = Array.isArray(resumeDraft.passedIds) ? resumeDraft.passedIds : [];
        this.missedIds = Array.isArray(resumeDraft.missedIds) ? resumeDraft.missedIds : [];
        this.answered = false;
        this.chosen = null;
        VV.openModal('modal-checkpoint');
        this.render();
        return;
      }

      const target = VV.CHECKPOINT_TARGET;
      const pendingIds = (VV.state.checkpointPool || [])
        .filter((id) => VV.getCardRecord(id).status === 'pending')
        .slice(0, target);

      if (!pendingIds.length) {
        VV.toast('No cards ready for Checkpoint yet. Rate cards Best (1x) or Good (3x) first.', 'warn');
        return;
      }

      // Load every deck referenced by pendingIds so multi-level / multi-language queues work cleanly
      const decksToLoad = new Set([`${VV.getLang()}:${VV.getLevel()}`]);
      pendingIds.forEach((id) => {
        const parts = String(id).split('-');
        if (parts.length >= 2 && VV.LANG_META[parts[0]]) {
          decksToLoad.add(`${parts[0]}:${parts[1].toUpperCase()}`);
        }
      });

      const loaded = await Promise.all(
        Array.from(decksToLoad).map((k) => { const [l, lv] = k.split(':'); return VV.loadDeck(l, lv); })
      );
      const cardsByLang = {};
      const byId = {};
      loaded.forEach((d) => {
        d.cards.forEach((c) => {
          byId[c.id] = c;
          if (!cardsByLang[c.lang]) cardsByLang[c.lang] = [];
          cardsByLang[c.lang].push(c);
        });
      });

      const sourceCards = pendingIds.map((id) => byId[id]).filter(Boolean);
      if (!sourceCards.length) {
        VV.toast('Pending checkpoint cards could not be resolved in current decks.', 'error');
        return;
      }

      this.questions = sourceCards.map((card) => {
        const sameLangPool = cardsByLang[card.lang] || sourceCards;
        const distractors = [];
        const seen = new Set([card.meaning]);
        let tries = 0;
        while (distractors.length < 3 && tries < 80 && sameLangPool.length > 3) {
          const cand = sameLangPool[Math.floor(Math.random() * sameLangPool.length)];
          if (cand && cand.id !== card.id && cand.meaning && !seen.has(cand.meaning)) {
            seen.add(cand.meaning);
            distractors.push(cand.meaning);
          }
          tries += 1;
        }
        const options = [card.meaning, ...distractors].sort(() => Math.random() - 0.5);
        return {
          cardId: card.id,
          word: card.article ? `${card.article} ${card.word}` : card.word,
          ipa: card.ipa || '',
          answer: card.meaning,
          options
        };
      });

      this.index = 0; this.passedIds = []; this.missedIds = []; this.answered = false; this.chosen = null;
      VV.saveCheckpointDraft({ questions: this.questions, index: 0, passedIds: [], missedIds: [] });
      VV.openModal('modal-checkpoint');
      this.render();
    },

    choose(opt) {
      if (this.answered) return;
      const q = this.questions[this.index];
      if (!q) return;
      this.answered = true;
      this.chosen = opt;
      if (opt === q.answer) {
        this.passedIds.push(q.cardId);
        if (VV.sfx) VV.sfx.play('correct');
      } else {
        this.missedIds.push(q.cardId);
        if (VV.sfx) VV.sfx.play('wrong');
      }
      VV.saveCheckpointDraft({ questions: this.questions, index: this.index, passedIds: this.passedIds, missedIds: this.missedIds });
      this.render();
    },

    next() {
      this.index += 1;
      this.answered = false;
      this.chosen = null;
      if (this.index < this.questions.length) {
        VV.saveCheckpointDraft({ questions: this.questions, index: this.index, passedIds: this.passedIds, missedIds: this.missedIds });
      }
      this.render();
    },

    render() {
      const body = document.getElementById('modal-checkpoint-body');
      if (!body) return;

      if (this.index >= this.questions.length) {
        const total = this.questions.length || 1;
        const passedCount = this.passedIds.length;
        const missedCount = this.missedIds.length;
        const pct = Math.round((passedCount / total) * 100);

        // Finalize: passed cards become 'mastered'; missed cards go to 2x Recovery (NOT mastered)
        VV.finalizeCheckpoint(this.passedIds, this.missedIds);
        if (VV.sfx) VV.sfx.play(passedCount > 0 ? 'mastered' : 'wrong');

        body.innerHTML = `
          <div class="text-center py-4 space-y-4">
            <div class="font-serif text-4xl font-bold ${pct >= 70 ? 'text-emerald-500' : 'text-amber-500'}">${pct}%</div>
            <div class="text-sm font-semibold">
              <span class="text-emerald-500">${passedCount} verified → Mastered</span>
              ${missedCount ? ` · <span class="text-rose-500">${missedCount} missed → 2x Recovery</span>` : ''}
            </div>
            <p class="text-xs text-slate-500 dark:text-slate-400">
              Only cards recalled accurately in this checkpoint have been promoted to Mastered.
            </p>
            <button type="button" id="cp-btn-done" class="px-5 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950">Continue Studying</button>
          </div>`;
        const done = document.getElementById('cp-btn-done');
        if (done) {
          done.onclick = () => {
            VV.closeModal('modal-checkpoint');
            if (VV.currentView === 'flashcards') VV.flashcardsApp.open();
            else if (VV.currentView === 'home') VV.renderHome();
          };
        }
        return;
      }

      const q = this.questions[this.index];
      const optsHtml = q.options.map((opt) => {
        let cls = 'border-slate-200 dark:border-slate-700 hover:border-amber-500';
        if (this.answered) {
          if (opt === q.answer) cls = 'border-emerald-500 bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 font-bold';
          else if (opt === this.chosen) cls = 'border-rose-500 bg-rose-500/15 text-rose-600 dark:text-rose-300';
          else cls = 'border-slate-200 dark:border-slate-800 opacity-50';
        }
        return `<button type="button" data-cp-opt="${VV.escapeHtml(opt)}" ${this.answered ? 'disabled' : ''} class="w-full p-3 rounded-xl border text-left text-xs font-medium transition ${cls}">${VV.escapeHtml(opt)}</button>`;
      }).join('');

      body.innerHTML = `
        <div class="flex items-center justify-between text-xs text-slate-400 font-mono">
          <span>Card ${this.index + 1} / ${this.questions.length}</span>
          <span>Verified: ${this.passedIds.length}</span>
        </div>
        <div class="rounded-xl bg-slate-50 dark:bg-slate-950/70 border border-slate-200 dark:border-slate-800 p-5 text-center space-y-1">
          <div class="font-serif text-2xl font-bold">${VV.escapeHtml(q.word)}</div>
          ${q.ipa ? `<div class="font-mono text-xs text-indigo-400">${VV.escapeHtml(q.ipa)}</div>` : ''}
        </div>
        <div class="space-y-2">${optsHtml}</div>
        ${this.answered ? '<div class="flex justify-end pt-2"><button type="button" id="cp-btn-next" class="px-4 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white">Next →</button></div>' : ''}
      `;
      document.querySelectorAll('[data-cp-opt]').forEach((b) => { b.onclick = () => this.choose(b.dataset.cpOpt); });
      const nxt = document.getElementById('cp-btn-next');
      if (nxt) nxt.onclick = () => this.next();
    }
  };

  /* ALL-CARD EXPLORER */
  VV.explorerApp = {
    query: '', levelFilter: 'A1', statusFilter: 'ALL', genderFilter: 'ALL',
    page: 1, pageSize: 50, debounceTimer: null,

    async render() {
      const root = document.getElementById('view-all-cards');
      if (!root) return;
      const lang = VV.getLang();
      const meta = VV.LANG_META[lang];
      if (this.levelFilter !== 'ALL' && !meta.levels.includes(this.levelFilter)) this.levelFilter = meta.levels[0];

      root.innerHTML = '<div class="py-12 text-center text-xs font-mono text-slate-400">Loading lexicon...</div>';
      const all = this.levelFilter === 'ALL' ? await VV.loadAllDecksForLang(lang) : (await VV.loadDeck(lang, this.levelFilter)).cards;

      const q = this.query.trim().toLowerCase();
      const qPlain = VV.stripDiacritics(q);
      const filtered = all.filter((c) => {
        const st = VV.getCardRecord(c.id).status;
        if (this.statusFilter !== 'ALL' && st !== this.statusFilter) return false;
        if (this.genderFilter !== 'ALL' && String(c.gender || '').toLowerCase() !== this.genderFilter) return false;
        if (q) {
          const hay = `${c.word} ${c.article || ''} ${c.meaning}`.toLowerCase();
          if (!hay.includes(q) && !VV.stripDiacritics(hay).includes(qPlain)) return false;
        }
        return true;
      });

      const totalPages = Math.max(1, Math.ceil(filtered.length / this.pageSize));
      if (this.page > totalPages) this.page = totalPages;
      const start = (this.page - 1) * this.pageSize;
      const slice = filtered.slice(start, start + this.pageSize);

      const rowsHtml = slice.map((c) => {
        const rec = VV.getCardRecord(c.id);
        const gm = VV.genderMeta(c.gender, c.article);
        const stColor = { mastered: 'text-emerald-500', pending: 'text-amber-500', recovery: 'text-rose-500', learning: 'text-indigo-400', new: 'text-slate-400' }[rec.status] || 'text-slate-400';
        return `
          <tr class="border-t border-slate-200/70 dark:border-slate-800 hover:bg-slate-50/70 dark:hover:bg-slate-900/50 transition">
            <td class="py-3 px-3">
              <div class="flex items-center gap-2"><span class="font-bold text-sm">${c.article ? `${VV.escapeHtml(c.article)} ` : ''}${VV.escapeHtml(c.word)}</span><span class="gender-badge ${gm.cls}">${VV.escapeHtml(gm.tag)}</span></div>
              ${c.ipa ? `<div class="font-mono text-[11px] text-slate-400">${VV.escapeHtml(c.ipa)}</div>` : ''}
            </td>
            <td class="py-3 px-3 text-xs">${VV.escapeHtml(c.meaning)}</td>
            <td class="py-3 px-3 text-xs font-mono">${c.level}</td>
            <td class="py-3 px-3 text-xs font-mono font-bold uppercase ${stColor}">${rec.status === 'pending' ? 'PENDING QUIZ' : rec.status}</td>
            <td class="py-3 px-3 text-right whitespace-nowrap space-x-1">
              <button type="button" data-exp-speak="${VV.escapeHtml(c.article ? `${c.article} ${c.word}` : c.word)}" class="px-2 py-1 rounded text-[11px] border border-slate-300 dark:border-slate-700 hover:border-amber-500">Audio</button>
              <button type="button" data-exp-jump="${VV.escapeHtml(c.id)}" data-exp-lvl="${c.level}" class="px-2 py-1 rounded text-[11px] bg-indigo-600/15 text-indigo-500 hover:bg-indigo-600 hover:text-white transition">Study</button>
            </td>
          </tr>`;
      }).join('');

      root.innerHTML = `
        <div class="flex flex-wrap items-end justify-between gap-3">
          <div><p class="text-xs font-mono uppercase tracking-widest text-amber-500">All-Card Explorer</p><h1 class="font-serif text-2xl sm:text-3xl font-bold">${VV.escapeHtml(meta.name)} ${this.levelFilter === 'ALL' ? 'Full A1\u2013C2' : this.levelFilter} (${filtered.length.toLocaleString()} / ${all.length.toLocaleString()})</h1></div>
          <div class="text-xs font-mono text-slate-400">Page ${this.page} / ${totalPages} (50/page)</div>
        </div>
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <input id="exp-search" type="search" value="${VV.escapeHtml(this.query)}" placeholder="Search word or meaning..." class="px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700" />
          <select id="exp-level" class="px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700">
            ${meta.levels.map((l) => `<option value="${l}" ${this.levelFilter === l ? 'selected' : ''}>Level ${l}</option>`).join('')}
            <option value="ALL" ${this.levelFilter === 'ALL' ? 'selected' : ''}>All Levels (A1\u2013C2)</option>
          </select>
          <select id="exp-status" class="px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700">
            ${[['ALL', 'All SRS States'], ['new', 'New'], ['learning', 'Learning'], ['recovery', '2x Recovery'], ['pending', 'Pending Quiz'], ['mastered', 'Mastered']].map(([v, lbl]) => `<option value="${v}" ${this.statusFilter === v ? 'selected' : ''}>${lbl}</option>`).join('')}
          </select>
          <select id="exp-gender" class="px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700">
            ${[['ALL', 'All Genders / POS'], ['m', 'Masculine'], ['f', 'Feminine'], ['n', 'Neuter'], ['verb', 'Verbs'], ['adj', 'Adjectives'], ['adv', 'Adverbs']].map(([v, lbl]) => `<option value="${v}" ${this.genderFilter === v ? 'selected' : ''}>${lbl}</option>`).join('')}
          </select>
        </div>
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card overflow-x-auto">
          <table class="w-full text-left min-w-[620px]">
            <thead class="bg-slate-50 dark:bg-slate-900/70 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400">
              <tr><th class="py-2.5 px-3">Term & Gender</th><th class="py-2.5 px-3">Meaning</th><th class="py-2.5 px-3">Level</th><th class="py-2.5 px-3">Status</th><th class="py-2.5 px-3 text-right">Actions</th></tr>
            </thead>
            <tbody>${rowsHtml || '<tr><td colspan="5" class="py-8 text-center text-xs text-slate-400">No matching cards.</td></tr>'}</tbody>
          </table>
        </div>
        ${totalPages > 1 ? `<div class="flex items-center justify-center gap-2"><button type="button" id="exp-prev" ${this.page <= 1 ? 'disabled' : ''} class="px-3 py-1.5 rounded-lg text-xs border border-slate-300 dark:border-slate-700 disabled:opacity-40">← Prev</button><span class="text-xs font-mono">${this.page} / ${totalPages}</span><button type="button" id="exp-next" ${this.page >= totalPages ? 'disabled' : ''} class="px-3 py-1.5 rounded-lg text-xs border border-slate-300 dark:border-slate-700 disabled:opacity-40">Next →</button></div>` : ''}
      `;

      const sInp = document.getElementById('exp-search');
      if (sInp) sInp.oninput = () => { clearTimeout(this.debounceTimer); const v = sInp.value; this.debounceTimer = setTimeout(() => { this.query = v; this.page = 1; this.render(); }, 220); };
      const bindSel = (id, key) => { const el = document.getElementById(id); if (el) el.onchange = () => { this[key] = el.value; this.page = 1; this.render(); }; };
      bindSel('exp-level', 'levelFilter'); bindSel('exp-status', 'statusFilter'); bindSel('exp-gender', 'genderFilter');
      const prev = document.getElementById('exp-prev'); if (prev) prev.onclick = () => { this.page -= 1; this.render(); };
      const next = document.getElementById('exp-next'); if (next) next.onclick = () => { this.page += 1; this.render(); };
      document.querySelectorAll('[data-exp-speak]').forEach((b) => { b.onclick = () => VV.tts.speak(b.dataset.expSpeak, lang); });
      document.querySelectorAll('[data-exp-jump]').forEach((b) => { b.onclick = () => { VV.setLevel(b.dataset.expLvl, lang); VV.switchView('flashcards', b.dataset.expJump); }; });
    }
  };

  /* MASTERY INSPECTOR MODAL (Includes Pending Quiz Tab) */
  VV.masteryApp = {
    tab: 'not-mastered', level: 'A1', query: '', visibleLimit: 80, debounceTimer: null,

    async open() { this.level = VV.getLevel(); this.visibleLimit = 80; VV.openModal('modal-mastery'); await this.render(); },

    async render() {
      const body = document.getElementById('modal-mastery-body');
      if (!body) return;
      const lang = VV.getLang();
      const meta = VV.LANG_META[lang];
      if (!meta.levels.includes(this.level)) this.level = meta.levels[0];
      const deck = await VV.loadDeck(lang, this.level);
      const cards = deck.cards;
      const counts = VV.getMasteryCounts(cards);
      const q = this.query.trim().toLowerCase();

      const filtered = cards.filter((c) => {
        const st = VV.getCardRecord(c.id).status;
        if (this.tab === 'not-mastered' && st === 'mastered') return false;
        if (this.tab === 'pending' && st !== 'pending') return false;
        if (this.tab === 'recovery' && st !== 'recovery') return false;
        if (this.tab === 'mastered' && st !== 'mastered') return false;
        if (q && !`${c.word} ${c.meaning}`.toLowerCase().includes(q)) return false;
        return true;
      });
      const shown = filtered.slice(0, this.visibleLimit);
      const hasMore = filtered.length > shown.length;

      const tabs = [
        { id: 'not-mastered', label: `Not Mastered (${(counts.total - counts.mastered).toLocaleString()})` },
        { id: 'pending', label: `Pending Quiz (${counts.pending})` },
        { id: 'recovery', label: `2x Recovery (${counts.recovery})` },
        { id: 'mastered', label: `Mastered (${counts.mastered})` }
      ].map((t) => `<button type="button" data-mi-tab="${t.id}" class="px-3 py-1.5 rounded-lg text-xs transition ${this.tab === t.id ? 'bg-amber-500 text-slate-950 font-bold' : 'bg-slate-100 dark:bg-slate-900 text-slate-600 dark:text-slate-300'}">${t.label}</button>`).join('');

      const listHtml = shown.map((c) => {
        const rec = VV.getCardRecord(c.id);
        const stText = rec.status === 'pending' ? 'PENDING QUIZ' : (rec.status === 'learning' ? `LEARNING (${rec.goodCount}/${VV.GOOD_TO_QUALIFY})` : rec.status.toUpperCase());
        return `
          <div class="flex flex-wrap items-center justify-between gap-2 p-3 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-900/50">
            <div>
              <div class="text-sm font-bold">${c.article ? `${VV.escapeHtml(c.article)} ` : ''}${VV.escapeHtml(c.word)} <span class="text-[10px] font-mono text-slate-400 ml-1">${c.level} · ${stText}</span></div>
              <div class="text-xs text-slate-500 dark:text-slate-400">${VV.escapeHtml(c.meaning)}</div>
            </div>
            <div class="flex items-center gap-1.5">
              <button type="button" data-mi-jump="${VV.escapeHtml(c.id)}" data-mi-lvl="${c.level}" class="px-2.5 py-1 rounded-lg text-[11px] font-semibold bg-indigo-600 text-white">Jump</button>
              ${rec.status !== 'new' ? `<button type="button" data-mi-reset="${VV.escapeHtml(c.id)}" class="px-2.5 py-1 rounded-lg text-[11px] font-semibold border border-rose-500/40 text-rose-500 hover:bg-rose-500/10">Reset</button>` : ''}
            </div>
          </div>`;
      }).join('');

      body.innerHTML = `
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="flex flex-wrap items-center gap-1.5">${tabs}</div>
          <select id="mi-level-sel" class="px-2.5 py-1.5 rounded-lg text-xs font-mono bg-slate-100 dark:bg-slate-900 border border-slate-300 dark:border-slate-700">
            ${meta.levels.map((l) => `<option value="${l}" ${this.level === l ? 'selected' : ''}>${lang.toUpperCase()} ${l}</option>`).join('')}
          </select>
        </div>
        <input id="mi-search" type="search" value="${VV.escapeHtml(this.query)}" placeholder="Filter ${counts.total.toLocaleString()} cards in ${this.level}..." class="w-full px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700" />
        <div class="text-[11px] font-mono text-slate-400">Showing ${shown.length.toLocaleString()} of ${filtered.length.toLocaleString()} matching cards</div>
        <div class="space-y-2">${listHtml || '<p class="text-center text-xs text-slate-400 py-6">No cards in this tab.</p>'}</div>
        ${hasMore ? `<button type="button" id="mi-load-more" class="w-full py-2.5 rounded-xl text-xs font-bold border border-amber-500/40 text-amber-500 hover:bg-amber-500/10 transition">Load 80 More (${(filtered.length - shown.length).toLocaleString()} remaining)</button>` : ''}
      `;

      document.querySelectorAll('[data-mi-tab]').forEach((b) => { b.onclick = () => { this.tab = b.dataset.miTab; this.visibleLimit = 80; this.render(); }; });
      const lvlSel = document.getElementById('mi-level-sel');
      if (lvlSel) lvlSel.onchange = () => { this.level = lvlSel.value; this.visibleLimit = 80; this.render(); };
      const inp = document.getElementById('mi-search');
      if (inp) inp.oninput = () => { clearTimeout(this.debounceTimer); const v = inp.value; this.debounceTimer = setTimeout(() => { this.query = v; this.visibleLimit = 80; this.render(); }, 200); };
      const more = document.getElementById('mi-load-more');
      if (more) more.onclick = () => { this.visibleLimit += 80; this.render(); };
      document.querySelectorAll('[data-mi-reset]').forEach((b) => { b.onclick = () => { VV.resetCardMastery(b.dataset.miReset); VV.toast('Card reset.', 'info'); this.render(); }; });
      document.querySelectorAll('[data-mi-jump]').forEach((b) => { b.onclick = () => { VV.closeModal('modal-mastery'); VV.setLevel(b.dataset.miLvl, lang); VV.switchView('flashcards', b.dataset.miJump); }; });
    }
  };

  /* PHONETICS & GRAMMAR LAB */
  VV.grammarApp = {
    render() {
      const root = document.getElementById('view-grammar');
      if (!root) return;
      const lang = VV.getLang();
      const meta = VV.LANG_META[lang];
      const sounds = (VV.PHONETICS_DATA && VV.PHONETICS_DATA[lang]) || [];
      const gram = (VV.GRAMMAR_DATA && VV.GRAMMAR_DATA[lang]) || { title: '', modules: [] };

      const soundCards = sounds.map((s) => `
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-5 space-y-3">
          <div class="flex items-center justify-between gap-2"><span class="font-mono text-base font-bold text-amber-500">${VV.escapeHtml(s.ipa)}</span><span class="text-xs font-semibold">${VV.escapeHtml(s.label)}</span></div>
          <p class="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">${VV.escapeHtml(s.tip)}</p>
          <div class="flex flex-wrap gap-2 pt-1">${s.pairs.map((p) => `<button type="button" data-phon-speak="${VV.escapeHtml(p.word)}" class="px-2.5 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 hover:border-amber-500 text-left transition"><div class="text-xs font-bold">${VV.escapeHtml(p.word)} <span class="font-mono font-normal text-indigo-400">${VV.escapeHtml(p.ipa)}</span></div><div class="text-[10px] text-slate-400">${VV.escapeHtml(p.en)}</div></button>`).join('')}</div>
        </div>`).join('');

      const modCards = gram.modules.map((m) => `
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card overflow-hidden">
          <div class="p-5 border-b border-slate-200 dark:border-slate-800"><h3 class="font-serif text-lg font-bold">${VV.escapeHtml(m.title)}</h3><p class="text-xs text-slate-500 dark:text-slate-400 mt-1">${VV.escapeHtml(m.summary)}</p></div>
          <div class="overflow-x-auto"><table class="w-full text-left min-w-[540px]"><thead class="bg-slate-50 dark:bg-slate-900/70 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400"><tr>${m.headers.map((h) => `<th class="py-2.5 px-4">${VV.escapeHtml(h)}</th>`).join('')}</tr></thead><tbody class="text-xs">${m.rows.map((r) => `<tr class="border-t border-slate-200/70 dark:border-slate-800">${r.map((cell, ci) => `<td class="py-2.5 px-4 ${ci === 0 ? 'font-semibold text-amber-600 dark:text-amber-400' : ''}">${VV.escapeHtml(cell)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
        </div>`).join('');

      root.innerHTML = `
        <div><p class="text-xs font-mono uppercase tracking-widest text-amber-500">Phonetics & Grammar Lab</p><h1 class="font-serif text-2xl sm:text-3xl font-bold">${VV.escapeHtml(gram.title || meta.name)}</h1></div>
        <div class="space-y-3"><h2 class="font-serif text-xl font-bold">Clickable IPA Sound Board & Minimal Pairs</h2><div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">${soundCards}</div></div>
        <div class="space-y-4"><h2 class="font-serif text-xl font-bold">Structural Grammar Reference</h2>${modCards}</div>`;
      document.querySelectorAll('[data-phon-speak]').forEach((b) => { b.onclick = () => VV.tts.speak(b.dataset.phonSpeak, lang); });
    }
  };

  /* ANALYTICS DASHBOARD */
  VV.analyticsApp = {
    async render() {
      const root = document.getElementById('view-analytics');
      if (!root) return;
      const lang = VV.getLang();
      const meta = VV.LANG_META[lang];
      const manifest = await VV.loadDeckManifest();
      const langMan = (manifest && manifest[lang]) || {};

      let totAll = 0, totMastered = 0, totPending = 0, totRecovery = 0;
      const levelRows = meta.levels.map((lvl) => {
        const fb = ((VV.EMBEDDED_DECKS[lang] && VV.EMBEDDED_DECKS[lang][lvl]) || []).length;
        const st = VV.getDeckCountsFast(lang, lvl, Number(langMan[lvl]) || fb);
        totAll += st.total; totMastered += st.mastered; totPending += st.pending; totRecovery += st.recovery;
        const p = st.total ? Math.round((st.mastered / st.total) * 100) : 0;
        return `<div class="space-y-1"><div class="flex justify-between text-xs"><span class="font-bold">${lang.toUpperCase()} ${lvl}</span><span class="font-mono text-slate-400">${st.mastered.toLocaleString()}/${st.total.toLocaleString()} (${p}%) · ${st.pending} pending · ${st.recovery} recovery</span></div><div class="h-2.5 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden"><div class="h-full rounded-full bg-gradient-to-r from-indigo-500 to-emerald-500" style="width:${p}%"></div></div></div>`;
      });

      const streak = (VV.state.streak && VV.state.streak.count) || 1;
      const verbLang = (VV.state.verbStats && VV.state.verbStats.byLang[lang]) || { attempted: 0, correct: 0 };
      const verbAcc = verbLang.attempted ? Math.round((verbLang.correct / verbLang.attempted) * 100) : 0;
      const langExams = (VV.state.examHistory || []).filter((e) => e.lang === lang);
      const avgOf = (field) => langExams.length ? Math.round(langExams.reduce((s, e) => s + (Number(e[field]) || 0), 0) / langExams.length) : 0;

      const readinessRows = meta.levels.map((lvl) => {
        const ex = VV.CANON_EXAMS && VV.CANON_EXAMS[lang] && VV.CANON_EXAMS[lang][lvl];
        if (!ex) return '';
        const best = VV.state.bestExamScores && VV.state.bestExamScores[`${lang}-${lvl}`];
        return `<tr class="border-t border-slate-200/70 dark:border-slate-800 text-xs"><td class="py-3 px-4 font-bold">${VV.escapeHtml(ex.code)}</td><td class="py-3 px-4 font-mono">${best ? `${best.listeningPct}%` : '\u2014'}</td><td class="py-3 px-4 font-mono">${best ? `${best.readingPct}%` : '\u2014'}</td><td class="py-3 px-4 font-mono">${best ? `${best.writingPct}%` : '\u2014'}</td><td class="py-3 px-4 font-mono font-bold">${best ? `${best.pct}%` : 'Not attempted'}</td><td class="py-3 px-4">${best ? (best.passed ? '<span class="px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-500 font-bold">CERTIFIED</span>' : '<span class="px-2 py-0.5 rounded bg-amber-500/15 text-amber-500 font-bold">IN PROGRESS</span>') : '<span class="text-slate-400">Pending</span>'}</td><td class="py-3 px-4 text-right"><button type="button" data-ana-exam="${lvl}" class="px-2.5 py-1 rounded-lg bg-amber-500/15 text-amber-600 dark:text-amber-400 font-bold hover:bg-amber-500 hover:text-slate-950 transition">Launch</button></td></tr>`;
      }).join('');

      root.innerHTML = `
        <div><p class="text-xs font-mono uppercase tracking-widest text-amber-500">Telemetry & Readiness</p><h1 class="font-serif text-2xl sm:text-3xl font-bold">${VV.escapeHtml(meta.name)} A1\u2013C2 Analytics</h1></div>
        <div class="grid grid-cols-2 lg:grid-cols-5 gap-3">
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4"><div class="text-xs text-slate-400">Study Streak</div><div class="font-serif text-3xl font-bold text-amber-500">${streak}d</div></div>
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4"><div class="text-xs text-slate-400">Verified Mastered</div><div class="font-serif text-2xl font-bold text-emerald-500">${totMastered.toLocaleString()}/${totAll.toLocaleString()}</div></div>
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4"><div class="text-xs text-slate-400">Pending Checkpoint</div><div class="font-serif text-3xl font-bold text-amber-500">${totPending}</div></div>
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4"><div class="text-xs text-slate-400">Verb Accuracy</div><div class="font-serif text-3xl font-bold text-indigo-400">${verbAcc}%</div></div>
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4"><div class="text-xs text-slate-400">Mocks Completed</div><div class="font-serif text-3xl font-bold">${langExams.length}</div></div>
        </div>
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-5 space-y-4"><h2 class="font-serif text-lg font-bold">CEFR Level Mastery (A1\u2013C2)</h2><div class="space-y-3">${levelRows.join('')}</div></div>
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-5 space-y-4"><h2 class="font-serif text-lg font-bold">Skill Accuracy Breakdown</h2><div class="space-y-3 text-xs">${[['Listening Avg', avgOf('listeningPct'), 'bg-sky-500'], ['Reading Avg', avgOf('readingPct'), 'bg-indigo-500'], ['Writing Avg', avgOf('writingPct'), 'bg-amber-500'], ['Verb Drills', verbAcc, 'bg-emerald-500']].map(([l, v, c]) => `<div class="space-y-1"><div class="flex justify-between"><span>${l}</span><span class="font-mono font-bold">${v}%</span></div><div class="h-2 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden"><div class="h-full ${c}" style="width:${v}%"></div></div></div>`).join('')}</div></div>
        </div>
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card overflow-x-auto">
          <div class="p-5 border-b border-slate-200 dark:border-slate-800"><h2 class="font-serif text-lg font-bold">Canon Exam Readiness Tracker</h2></div>
          <table class="w-full text-left min-w-[640px]"><thead class="bg-slate-50 dark:bg-slate-900/70 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400"><tr><th class="py-2.5 px-4">Paper</th><th class="py-2.5 px-4">Listening</th><th class="py-2.5 px-4">Reading</th><th class="py-2.5 px-4">Writing</th><th class="py-2.5 px-4">Best</th><th class="py-2.5 px-4">Status</th><th class="py-2.5 px-4 text-right">Action</th></tr></thead><tbody>${readinessRows}</tbody></table>
        </div>`;
      document.querySelectorAll('[data-ana-exam]').forEach((b) => { b.onclick = () => { VV.switchView('exams'); if (VV.examsApp) VV.examsApp.startExam(lang, b.dataset.anaExam); }; });
    }
  };

  function initCore() {
    document.querySelectorAll('.nav-btn').forEach((btn) => btn.addEventListener('click', () => { if (VV.sfx) VV.sfx.play('click'); VV.switchView(btn.dataset.view); }));
    const masteryBtn = document.getElementById('btn-mastery-modal');
    if (masteryBtn) masteryBtn.addEventListener('click', () => VV.masteryApp.open());

    const resumeBtn = document.getElementById('btn-resume-session');
    if (resumeBtn) {
      resumeBtn.addEventListener('click', () => {
        const kind = document.getElementById('resume-banner')?.dataset.draftType;
        if (kind === 'exam' && VV.examsApp) { VV.switchView('exams'); VV.examsApp.resumeDraft(); }
        else if (kind === 'checkpoint') { const d = VV.loadCheckpointDraft(); if (d) VV.checkpointApp.start(d); }
      });
    }
    const discardBtn = document.getElementById('btn-discard-session');
    if (discardBtn) {
      discardBtn.addEventListener('click', () => {
        const kind = document.getElementById('resume-banner')?.dataset.draftType;
        if (kind === 'exam') VV.clearExamDraft(); else if (kind === 'checkpoint') VV.clearCheckpointDraft();
        VV.toast('Saved session discarded.', 'info');
      });
    }

    document.addEventListener('keydown', (e) => {
      if (['INPUT', 'TEXTAREA', 'SELECT'].includes((e.target && e.target.tagName) || '')) return;
      if (Array.from(document.querySelectorAll('.modal-backdrop')).some((m) => !m.classList.contains('hidden'))) return;
      if (VV.currentView === 'flashcards') {
        if (e.code === 'Space') { e.preventDefault(); VV.flashcardsApp.flip(); }
        else if (e.key === '1') VV.flashcardsApp.rate('again');
        else if (e.key === '2') VV.flashcardsApp.rate('hard');
        else if (e.key === '3') VV.flashcardsApp.rate('good');
        else if (e.key === '4') VV.flashcardsApp.rate('best');
        else if (e.key === 'ArrowRight') VV.flashcardsApp.step(1);
        else if (e.key === 'ArrowLeft') VV.flashcardsApp.step(-1);
        else if (e.key.toLowerCase() === 'a') {
          const c = VV.flashcardsApp.currentCard();
          if (c) VV.tts.speak(c.article ? `${c.article} ${c.word}` : c.word, c.lang);
        } else if (e.key.toLowerCase() === 'g') {
          VV.state.prefs.maskArticles = !VV.state.prefs.maskArticles;
          VV.saveState(); VV.flashcardsApp.render();
        }
      }
    });

    VV.on('langChange', () => {
      VV.renderTicker();
      if (VV.currentView === 'home') VV.renderHome();
      else if (VV.currentView === 'flashcards') VV.flashcardsApp.open();
      else if (VV.currentView === 'all-cards') VV.explorerApp.render();
      else if (VV.currentView === 'grammar') VV.grammarApp.render();
      else if (VV.currentView === 'analytics') VV.analyticsApp.render();
      else if (VV.currentView === 'exams' && VV.examsApp) VV.examsApp.onLangChange();
    });

    VV.renderTicker();
    VV.refreshResumeBanner();
    VV.switchView('home');
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initCore);
  else initCore();
})(window);