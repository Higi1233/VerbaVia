/* VerbaVia - Clean URL Router (/french/a1, /german/b2, /spanish/b1) + Luminous Editorial Homepage + Core Views */
(function (global) {
  'use strict';

  const VV = (global.VV = global.VV || {});
  VV.currentView = 'home';

  /* --------------------------------------------------------------------------
   * CLEAN URL ROUTER (Cloudflare Pages SPA: /french/a1, /german/exams/b2, ...)
   * -------------------------------------------------------------------------- */
  const LANG_TO_SLUG = { fr: 'french', de: 'german', es: 'spanish' };
  const SLUG_TO_LANG = { fr: 'fr', french: 'fr', de: 'de', german: 'de', es: 'es', spanish: 'es' };

  VV.router = {
    slugFor(lang) { return LANG_TO_SLUG[lang || VV.getLang()] || 'french'; },

    urlFor(view, opts = {}) {
      const lang = opts.lang || VV.getLang();
      const slug = this.slugFor(lang);
      const lvl = String(opts.level || VV.getLevel(lang)).toLowerCase();
      if (view === 'home') return opts.withLang ? `/${slug}` : '/';
      if (view === 'flashcards') return `/${slug}/${lvl}`;
      if (view === 'all-cards') return opts.level ? `/${slug}/${lvl}/cards` : `/${slug}/cards`;
      if (view === 'verbs') return `/${slug}/verbs`;
      if (view === 'grammar') return `/${slug}/grammar`;
      if (view === 'exams') return opts.examLevel ? `/${slug}/exams/${String(opts.examLevel).toLowerCase()}` : `/${slug}/exams`;
      if (view === 'analytics') return `/${slug}/analytics`;
      return '/';
    },

    setTitle(view, lang, level) {
      const meta = VV.LANG_META[lang || VV.getLang()];
      const map = {
        home: 'VerbaVia \u2014 European Language & Canon Exam Studio',
        flashcards: `${meta.name} ${level || VV.getLevel(meta.code)} Flashcards \u2014 VerbaVia`,
        'all-cards': `${meta.name} Lexicon Explorer \u2014 VerbaVia`,
        verbs: `${meta.name} Verb Conjugation Studio \u2014 VerbaVia`,
        grammar: `${meta.name} Phonetics & Grammar Lab \u2014 VerbaVia`,
        exams: `${meta.examSystem} Canon Mock Exams \u2014 VerbaVia`,
        analytics: `${meta.name} Telemetry & Readiness \u2014 VerbaVia`
      };
      document.title = map[view] || map.home;
    },

    hasAuthTokens() {
      const h = String((global.location && global.location.hash) || '');
      const s = String((global.location && global.location.search) || '');
      const combined = `${h}&${s}`.toLowerCase();
      return /(?:access_token|refresh_token|type=magiclink|type=recovery|type=signup|token_hash|error_description|[?&#]code=)/.test(combined);
    },

    cleanAuthUrl() {
      if (!location.protocol.startsWith('http') || !global.history || !global.history.replaceState) return;
      if (!this.hasAuthTokens()) return;
      try {
        const cleanPath = location.pathname === '/index.html' ? '/' : (location.pathname || '/');
        global.history.replaceState({ path: cleanPath }, '', cleanPath);
      } catch (_err) {}
    },

    pushPath(path, replace = false) {
      if (!location.protocol.startsWith('http') || !global.history || !global.history.pushState) return;
      // Never wipe Magic Link / PKCE auth tokens from hash or query before Supabase parses the session
      if (this.hasAuthTokens()) return;
      const clean = path.startsWith('/') ? path : `/${path}`;
      if (location.pathname === clean && !location.hash && !location.search) return;
      try {
        if (replace) global.history.replaceState({ path: clean }, '', clean);
        else global.history.pushState({ path: clean }, '', clean);
      } catch (_err) {}
    },

    syncViewUrl(view, opts = {}) {
      const lang = opts.lang || VV.getLang();
      const level = opts.level || VV.getLevel(lang);
      this.setTitle(view, lang, level);
      this.pushPath(this.urlFor(view, opts), Boolean(opts.replace));
    },

    syncExamUrl(lang, level) {
      const ex = VV.CANON_EXAMS && VV.CANON_EXAMS[lang] && VV.CANON_EXAMS[lang][level];
      document.title = `${ex ? ex.code : 'Canon Mock'} \u2014 VerbaVia`;
      this.pushPath(this.urlFor('exams', { lang, examLevel: level }), false);
    },

    parsePath(pathname) {
      const segs = String(pathname || '/')
        .replace(/\/+/g, '/')
        .replace(/^\/|\/$/g, '')
        .toLowerCase()
        .split('/')
        .filter(Boolean);

      if (!segs.length || segs[0] === 'index.html') return { view: 'home' };

      // Bare global shortcuts: /exams, /verbs, /grammar, /cards, /analytics
      if (['exams', 'verbs', 'grammar', 'cards', 'all-cards', 'analytics'].includes(segs[0])) {
        const v = segs[0] === 'cards' ? 'all-cards' : segs[0];
        return { view: v, lang: VV.getLang() };
      }

      const lang = SLUG_TO_LANG[segs[0]];
      if (!lang) return { view: 'home' };

      const rest = segs.slice(1);
      if (!rest.length) return { view: 'home', lang, scrollToTracks: true };

      const validLevels = VV.LANG_META[lang].levels;
      const upper0 = rest[0].toUpperCase();

      // /{lang}/{level}  OR  /{lang}/{level}/cards
      if (validLevels.includes(upper0)) {
        if (rest[1] === 'cards' || rest[1] === 'all-cards' || rest[1] === 'lexicon') {
          return { view: 'all-cards', lang, level: upper0 };
        }
        return { view: 'flashcards', lang, level: upper0 };
      }

      if (rest[0] === 'flashcards') {
        const lvl = rest[1] && validLevels.includes(rest[1].toUpperCase()) ? rest[1].toUpperCase() : VV.getLevel(lang);
        return { view: 'flashcards', lang, level: lvl };
      }
      if (rest[0] === 'cards' || rest[0] === 'all-cards' || rest[0] === 'lexicon') {
        return { view: 'all-cards', lang, level: 'ALL' };
      }
      if (rest[0] === 'verbs') return { view: 'verbs', lang };
      if (rest[0] === 'grammar' || rest[0] === 'phonetics') return { view: 'grammar', lang };
      if (rest[0] === 'analytics') return { view: 'analytics', lang };
      if (rest[0] === 'exams') {
        const lvl = rest[1] ? rest[1].toUpperCase() : null;
        return { view: 'exams', lang, examLevel: lvl };
      }
      return { view: 'home', lang };
    },

    navigate(path, replace = false) {
      const route = this.parsePath(path);
      if (route.lang && route.lang !== VV.getLang()) {
        VV.state.lang = route.lang;
        VV.saveState(true);
        VV.renderTicker();
      }
      if (route.level && route.level !== 'ALL') {
        VV.state.levelByLang[VV.getLang()] = route.level;
        VV.saveState(true);
      }

      if (route.view === 'all-cards' && route.level) {
        VV.explorerApp.levelFilter = route.level;
        VV.explorerApp.page = 1;
      }

      VV.switchView(route.view, { skipPush: true });

      if (route.view === 'exams' && route.examLevel && VV.examsApp) {
        const lang = VV.getLang();
        if (VV.CANON_EXAMS && VV.CANON_EXAMS[lang] && VV.CANON_EXAMS[lang][route.examLevel]) {
          VV.examsApp.startExam(lang, route.examLevel);
          this.pushPath(this.urlFor('exams', { lang, examLevel: route.examLevel }), replace);
          return;
        }
      }

      const canonical = route.view === 'home'
        ? this.urlFor('home', { lang: VV.getLang(), withLang: Boolean(route.lang) })
        : this.urlFor(route.view, { lang: VV.getLang(), level: route.level && route.level !== 'ALL' ? route.level : VV.getLevel() });

      this.setTitle(route.view, VV.getLang(), route.level && route.level !== 'ALL' ? route.level : VV.getLevel());
      this.pushPath(canonical, replace);

      if (route.scrollToTracks) {
        setTimeout(() => {
          const el = document.getElementById('home-cefr-sanctuary');
          if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 120);
      }
    }
  };

  /* --------------------------------------------------------------------------
   * RULE TICKER & VIEW SWITCHER
   * -------------------------------------------------------------------------- */
  VV.renderTicker = function () {
    const track = document.getElementById('rule-ticker-track');
    if (!track) return;
    const lang = VV.getLang();
    const tips = (VV.RULE_TICKER && VV.RULE_TICKER[lang]) || [];
    if (!tips.length) return;
    const totalChars = tips.reduce((sum, s) => sum + String(s || '').length, 0);
    const durSec = Math.max(55, Math.min(480, Math.round(totalChars * 0.085)));
    track.style.animationDuration = `${durSec}s`;
    track.innerHTML = tips.concat(tips).map((t) =>
      `<span class="inline-flex items-center gap-2"><span class="w-1.5 h-1.5 rounded-full bg-amber-500 shrink-0"></span>${VV.escapeHtml(t)}</span>`
    ).join('');
    const bar = document.getElementById('rule-ticker-bar');
    if (bar && !bar._v14Bound) {
      bar._v14Bound = true;
      bar.title = 'Click to open full CEFR A1-C2 Grammar Studio (hover to pause)';
      bar.onclick = () => {
        if (VV.currentView !== 'grammar') {
          const slug = VV.router && typeof VV.router.slugFor === 'function' ? VV.router.slugFor(VV.getLang()) : 'french';
          if (VV.router && typeof VV.router.navigate === 'function') VV.router.navigate(`/${slug}/grammar`);
          else VV.switchView('grammar');
        }
      };
    }
  };

  VV.switchView = function (viewName, arg) {
    const allowed = ['home', 'flashcards', 'all-cards', 'verbs', 'grammar', 'exams', 'analytics'];
    const target = allowed.includes(viewName) ? viewName : 'home';
    const opts = (arg && typeof arg === 'object') ? arg : { focusCardId: arg };
    VV.currentView = target;
    if (VV.tts) VV.tts.stop();
    if (target !== 'grammar' && VV.grammarPro && typeof VV.grammarPro.stopAllRuleScrolls === 'function') VV.grammarPro.stopAllRuleScrolls();

    allowed.forEach((v) => {
      const el = document.getElementById(`view-${v}`);
      if (el) el.classList.toggle('hidden', v !== target);
    });
    document.querySelectorAll('.nav-btn').forEach((btn) => btn.classList.toggle('is-active', btn.dataset.view === target));

    if (!opts.skipPush && VV.router) {
      VV.router.syncViewUrl(target, { lang: VV.getLang(), level: VV.getLevel() });
    }

    if (target === 'home') VV.renderHome();
    else if (target === 'flashcards') VV.flashcardsApp.open(opts.focusCardId);
    else if (target === 'all-cards') VV.explorerApp.render();
    else if (target === 'verbs' && VV.verbsApp) VV.verbsApp.render();
    else if (target === 'grammar') VV.grammarApp.render();
    else if (target === 'exams' && VV.examsApp) VV.examsApp.onViewEnter();
    else if (target === 'analytics') VV.analyticsApp.render();

    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  /* --------------------------------------------------------------------------
   * LUMINOUS EUROPEAN EDITORIAL HOMEPAGE (Hero + Tap-to-Illuminate + Proof Strip + Sanctuary + Bento + FAQ)
   * -------------------------------------------------------------------------- */
  const HOME_EPIGRAPHS = {
    fr: {
      quote: '\u00ab Avoir une autre langue, c\u2019est poss\u00e9der une deuxi\u00e8me \u00e2me. \u00bb',
      en: 'To have another language is to possess a second soul.',
      author: 'Charlemagne'
    },
    de: {
      quote: '\u201eWer fremde Sprachen nicht kennt, wei\u00df nichts von seiner eigenen.\u201c',
      en: 'Those who know nothing of foreign languages know nothing of their own.',
      author: 'Johann Wolfgang von Goethe'
    },
    es: {
      quote: '\u00ab El que lee mucho y anda mucho, ve mucho y sabe mucho. \u00bb',
      en: 'He who reads much and walks much, sees much and knows much.',
      author: 'Miguel de Cervantes'
    }
  };

  const HERO_SPOTLIGHTS = {
    fr: [
      { word: 'enjeu', article: "l'", gender: 'm', ipa: '/\u0251\u0303.\u0292\u00f8/', level: 'B2', pos: 'noun', meaning: 'stake, key challenge', example: "L'enjeu majeur de cette r\u00e9forme reste le financement durable.", note: 'Plural: les enjeux \u2014 cornerstone of DELF B2 / DALF C1.' },
      { word: 'en filigrane', article: '', gender: 'expr', ipa: '/\u0251\u0303 fi.li.\u0261\u0281an/', level: 'C1', pos: 'idiom', meaning: 'implicitly, between the lines', example: "Une critique acerbe appara\u00eet en filigrane dans l'\u00e9ditorial.", note: 'Literally "in watermark"; classic DALF C1 reading idiom.' },
      { word: 'quoique', article: '', gender: 'conj', ipa: '/kwa.k\u0259/', level: 'B1', pos: 'conjunction', meaning: 'although, even though', example: "Quoiqu'il soit tard, nous poursuivons la r\u00e9union.", note: 'Always triggers Subjonctif. Distinct from "quoi que" (whatever).' }
    ],
    de: [
      { word: 'Nachhaltigkeit', article: 'die', gender: 'f', ipa: '/\u02c8na\u02d0x.hal.t\u026a\u00e7.ka\u026at/', level: 'B2', pos: 'noun', meaning: 'sustainability', example: 'Nachhaltigkeit darf kein blo\u00dfes Werbeschlagwort bleiben.', note: 'All -heit / -keit nouns are 100% feminine (die).' },
      { word: 'Widerspruch', article: 'der', gender: 'm', ipa: '/\u02c8vi\u02d0.d\u0250.\u0283p\u0281\u028ax/', level: 'B2', pos: 'noun', meaning: 'contradiction, objection', example: 'Diese Aussage steht im Widerspruch zu den offiziellen Zahlen.', note: 'Collocation: im Widerspruch stehen zu + Dativ.' },
      { word: 'Voraussetzung', article: 'die', gender: 'f', ipa: '/fo.\u02c8\u0281a\u028as.z\u025b.ts\u028a\u014b/', level: 'B1', pos: 'noun', meaning: 'prerequisite, requirement', example: 'Gute Sprachkenntnisse sind eine Voraussetzung f\u00fcr das Praktikum.', note: 'All -ung nouns are strictly feminine (die).' }
    ],
    es: [
      { word: 'desequilibrio', article: 'el', gender: 'm', ipa: '/de.se.ki.\u02c8li.\u03b2\u027ejo/', level: 'B1', pos: 'noun', meaning: 'imbalance', example: 'Existe un fuerte desequilibrio entre oferta y demanda.', note: 'Frequent in DELE B1/B2 socioeconomic reading texts.' },
      { word: 'compromiso', article: 'el', gender: 'm', ipa: '/kom.p\u027eo.\u02c8mi.so/', level: 'B1', pos: 'noun', meaning: 'commitment, engagement', example: 'Cumplir este objetivo requiere un compromiso real.', note: 'False friend trap: usually "commitment", not merely "compromise".' },
      { word: 'aunque', article: '', gender: 'conj', ipa: '/\u02c8a\u028a\u014b.ke/', level: 'A2', pos: 'conjunction', meaning: 'although, even if', example: 'Saldremos a correr aunque haga fr\u00edo ma\u00f1ana.', note: 'Indicativo = known fact; Subjuntivo = hypothetical / future.' }
    ]
  };

  VV.homePreview = { index: 0, flipped: false };

  VV.renderHome = async function () {
    const root = document.getElementById('view-home');
    if (!root) return;

    const lang = VV.getLang();
    const meta = VV.LANG_META[lang];
    const slug = VV.router.slugFor(lang);
    const activeLvl = VV.getLevel(lang);
    const manifest = await VV.loadDeckManifest();

    // Global totals across all 3 languages
    let grandTotal = 0;
    const perLangTotals = {};
    ['fr', 'de', 'es'].forEach((lc) => {
      const lm = (manifest && manifest[lc]) || {};
      const sum = VV.LANG_META[lc].levels.reduce((acc, lv) => {
        const fb = ((VV.EMBEDDED_DECKS[lc] && VV.EMBEDDED_DECKS[lc][lv]) || []).length;
        return acc + (Number(lm[lv]) || fb);
      }, 0);
      perLangTotals[lc] = sum;
      grandTotal += sum;
    });

    const langMan = (manifest && manifest[lang]) || {};
    let totLang = 0, totMastered = 0, totPending = 0, totRecovery = 0;

    const levelCards = meta.levels.map((lvl) => {
      const fb = ((VV.EMBEDDED_DECKS[lang] && VV.EMBEDDED_DECKS[lang][lvl]) || []).length;
      const stats = VV.getDeckCountsFast(lang, lvl, Number(langMan[lvl]) || fb);
      totLang += stats.total; totMastered += stats.mastered; totPending += stats.pending; totRecovery += stats.recovery;

      const lvlPct = stats.total ? Math.round((stats.mastered / stats.total) * 100) : 0;
      const examObj = VV.CANON_EXAMS && VV.CANON_EXAMS[lang] && VV.CANON_EXAMS[lang][lvl];
      const best = VV.state.bestExamScores && VV.state.bestExamScores[`${lang}-${lvl}`];
      const studyHref = `/${slug}/${lvl.toLowerCase()}`;
      const browseHref = `/${slug}/${lvl.toLowerCase()}/cards`;
      const examHref = `/${slug}/exams/${lvl.toLowerCase()}`;

      const immTag = VV.isB1Plus(lvl)
        ? '<span class="px-2 py-0.5 rounded-full text-[10px] font-mono bg-indigo-500/15 text-indigo-400 border border-indigo-500/30">Immersion</span>'
        : '<span class="px-2 py-0.5 rounded-full text-[10px] font-mono bg-amber-500/10 text-amber-600 dark:text-amber-300 border border-amber-500/25">Guided</span>';

      return `
        <div class="vv-bento-card rounded-2xl border border-slate-200/90 dark:border-slate-800 bg-white dark:bg-editorial-card p-5 flex flex-col justify-between gap-4 shadow-sm hover:border-amber-500/50">
          <div class="space-y-2.5">
            <div class="flex items-center justify-between gap-2">
              <div class="flex items-baseline gap-2">
                <span class="font-serif text-2xl font-bold">${lvl}</span>
                <span class="text-[11px] font-mono text-slate-500 dark:text-slate-400">${examObj ? VV.escapeHtml(examObj.code) : `${meta.name} ${lvl}`}</span>
              </div>
              ${immTag}
            </div>
            <div class="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
              <span>${stats.mastered.toLocaleString()} / ${stats.total.toLocaleString()} mastered</span>
              <span class="font-mono font-bold ${lvlPct >= 80 ? 'text-emerald-500' : 'text-amber-500'}">${lvlPct}%</span>
            </div>
            <div class="h-1.5 rounded-full bg-slate-100 dark:bg-slate-800/90 overflow-hidden">
              <div class="h-full rounded-full bg-gradient-to-r from-amber-500 via-amber-400 to-emerald-400" style="width:${lvlPct}%"></div>
            </div>
            <div class="flex flex-wrap items-center gap-1.5 text-[11px] pt-0.5">
              <span class="font-mono text-[10px] text-slate-400">${studyHref}</span>
              ${stats.pending > 0 ? `<span class="px-1.5 py-0.5 rounded bg-amber-500/15 text-amber-500 font-semibold">${stats.pending} Pending</span>` : ''}
              ${stats.recovery > 0 ? `<span class="px-1.5 py-0.5 rounded bg-rose-500/15 text-rose-500 font-semibold">${stats.recovery} Recovery</span>` : ''}
              ${best ? `<span class="ml-auto font-mono text-[11px] ${best.passed ? 'text-emerald-500' : 'text-amber-500'}">Mock ${best.pct}%</span>` : ''}
            </div>
          </div>
          <div class="grid grid-cols-2 gap-2 pt-3 border-t border-slate-200/70 dark:border-slate-800/80">
            <a href="${studyHref}" data-vv-link="${studyHref}" class="text-center px-3 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white hover:bg-indigo-500 transition">Study ${lvl}</a>
            ${examObj
              ? `<a href="${examHref}" data-vv-link="${examHref}" class="text-center px-3 py-2 rounded-xl text-xs font-bold border border-amber-500/45 text-amber-600 dark:text-amber-400 hover:bg-amber-500/10 transition">Canon Mock</a>`
              : `<a href="${browseHref}" data-vv-link="${browseHref}" class="text-center px-3 py-2 rounded-xl text-xs font-bold border border-slate-300 dark:border-slate-700 hover:border-amber-500/60 transition">Browse Deck</a>`}
          </div>
        </div>`;
    });

    const ep = HOME_EPIGRAPHS[lang] || HOME_EPIGRAPHS.fr;
    const spotlights = HERO_SPOTLIGHTS[lang] || HERO_SPOTLIGHTS.fr;
    const spIdx = VV.homePreview.index % spotlights.length;
    const sp = spotlights[spIdx];
    const spGm = VV.genderMeta(sp.gender, sp.article);
    const streak = (VV.state && VV.state.streak && VV.state.streak.count) || 1;
    const langMasteredExact = VV.getTotalMasteredAccurate(lang); const langCpCount = VV.getCheckpointCount(lang);
    const primaryExamLvl = (VV.CANON_EXAMS && VV.CANON_EXAMS[lang] && VV.CANON_EXAMS[lang][activeLvl]) ? activeLvl : 'B1';
    const primaryExamObj = VV.CANON_EXAMS && VV.CANON_EXAMS[lang] && VV.CANON_EXAMS[lang][primaryExamLvl];
    const primaryStudyUrl = `/${slug}/${activeLvl.toLowerCase()}`;
    const primaryExamUrl = primaryExamObj ? `/${slug}/exams/${primaryExamLvl.toLowerCase()}` : `/${slug}/exams`;

    const langSwitchCards = ['fr', 'de', 'es'].map((lc) => {
      const m = VV.LANG_META[lc];
      const s = LANG_TO_SLUG[lc];
      const isCur = lc === lang;
      return `
        <a href="/${s}" data-home-lang="${lc}" class="flex-1 min-w-[170px] rounded-xl border px-4 py-3 flex items-center justify-between gap-2 transition ${isCur ? 'border-amber-500/70 bg-amber-500/10 shadow-sm' : 'border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card hover:border-amber-500/40'}">
          <div>
            <div class="text-xs font-bold ${isCur ? 'text-amber-600 dark:text-amber-400' : ''}">${VV.escapeHtml(m.name)} <span class="font-normal text-slate-400">(${VV.escapeHtml(m.native)})</span></div>
            <div class="text-[11px] font-mono text-slate-400">${perLangTotals[lc].toLocaleString()} cards · A1\u2013C2</div>
          </div>
          <span class="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-900">/${s}/a1</span>
        </a>`;
    }).join('');

    root.innerHTML = `
      <!-- 1. LUMINOUS EDITORIAL HERO WITH TAP-TO-ILLUMINATE LIVE CARD -->
      <section class="vv-hero-aura vv-hero-grid rounded-3xl border border-slate-200/90 dark:border-amber-500/20 p-6 sm:p-10 lg:p-12 shadow-xl">
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-10 items-center">
          <!-- Left Narrative -->
          <div class="lg:col-span-7 space-y-5">
            <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full text-[11px] font-mono border border-amber-500/35 bg-amber-500/10 text-amber-600 dark:text-amber-300">
              <span class="w-1.5 h-1.5 rounded-full bg-amber-400"></span>
              <span>European Language Sanctuary · French · German · Spanish</span>
            </div>

            <blockquote class="border-l-2 border-amber-500/70 pl-4 space-y-0.5">
              <p class="font-serif italic text-base sm:text-lg text-slate-800 dark:text-amber-100/95">${VV.escapeHtml(ep.quote)}</p>
              <footer class="text-[11px] text-slate-500 dark:text-slate-400">${VV.escapeHtml(ep.en)} — <span class="font-semibold text-amber-600 dark:text-amber-400">${VV.escapeHtml(ep.author)}</span></footer>
            </blockquote>

            <h1 class="font-serif text-3xl sm:text-5xl font-bold tracking-tight leading-[1.12]">
              Three European Tongues.<br />
              <span class="vv-gold-text">One Unforgiving Standard.</span>
            </h1>

            <p class="text-sm sm:text-base text-slate-600 dark:text-slate-300 leading-relaxed max-w-xl">
              Master <strong>${grandTotal.toLocaleString()} frequency-ranked cards</strong> from A1 to C2 with noun gender masking, irregular verb drills, and <strong>+0.5 CEFR hardened DELF/DALF, Goethe, and DELE mocks</strong>. Zero fluff, zero passive clicking — Mastery unlocks only after passing the 25-Card Checkpoint.
            </p>

            <div class="flex flex-wrap items-center gap-3 pt-1">
              <a href="${primaryStudyUrl}" data-vv-link="${primaryStudyUrl}" class="px-6 py-3 rounded-xl text-xs sm:text-sm font-bold bg-amber-500 text-slate-950 hover:bg-amber-400 shadow-lg shadow-amber-500/20 transition">
                Begin ${VV.escapeHtml(meta.name)} ${activeLvl} →
              </a>
              <a href="${primaryExamUrl}" data-vv-link="${primaryExamUrl}" class="px-5 py-3 rounded-xl text-xs sm:text-sm font-bold border border-slate-300 dark:border-slate-700 bg-white/70 dark:bg-slate-900/70 hover:border-amber-500/70 transition">
                ${primaryExamObj ? `Attempt ${VV.escapeHtml(primaryExamObj.code)} Mock` : `Open ${VV.escapeHtml(meta.examSystem)} Mocks`}
              </a>
              <a href="/${slug}/verbs" data-vv-link="/${slug}/verbs" class="px-4 py-3 rounded-xl text-xs font-semibold text-indigo-600 dark:text-indigo-300 hover:underline">
                Verb Drills →
              </a>
            </div>
          </div>

          <!-- Right Interactive "Tap to Illuminate" 3D Card -->
          <div class="lg:col-span-5 space-y-3">
            <div class="flex items-center justify-between text-[11px] font-mono text-slate-500 dark:text-slate-400 px-1">
              <span class="text-amber-600 dark:text-amber-400 font-semibold">TAP TO ILLUMINATE · LIVE PREVIEW</span>
              <button type="button" id="home-preview-next" class="hover:text-amber-400 transition">Next Gem (${spIdx + 1}/${spotlights.length}) →</button>
            </div>
            <div class="vv-preview-scene">
              <div id="home-preview-card" class="vv-preview-card ${VV.homePreview.flipped ? 'is-flipped' : ''}">
                <!-- Preview Front -->
                <div class="vv-preview-face rounded-2xl border border-amber-500/35 bg-white/95 dark:bg-[#131C30]/95 p-6 shadow-2xl">
                  <div class="flex items-center justify-between gap-2">
                    <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-amber-500/15 text-amber-500">${lang.toUpperCase()} ${sp.level}</span>
                    <span class="gender-badge ${spGm.cls}">${VV.escapeHtml(spGm.tag)}</span>
                  </div>
                  <div class="text-center space-y-2 py-4">
                    <div class="font-serif text-3xl sm:text-4xl font-bold tracking-tight">
                      ${sp.article ? `<span class="text-slate-400 mr-1">${VV.escapeHtml(sp.article)}</span>` : ''}${VV.escapeHtml(sp.word)}
                    </div>
                    <div class="font-mono text-xs text-indigo-500 dark:text-indigo-300">${VV.escapeHtml(sp.ipa)}</div>
                    <div class="pt-1">
                      <button type="button" id="home-preview-speak" class="px-3 py-1 rounded-full text-[11px] font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">
                        Listen (${meta.bcp47})
                      </button>
                    </div>
                  </div>
                  <div class="text-center text-[11px] font-mono text-amber-600 dark:text-amber-400/90">Tap card to reveal meaning & exam nuance</div>
                </div>
                <!-- Preview Back -->
                <div class="vv-preview-face vv-preview-back rounded-2xl border border-amber-500/60 bg-white dark:bg-[#152038] p-6 shadow-2xl">
                  <div class="flex items-center justify-between text-xs">
                    <span class="font-bold">${sp.article ? `${VV.escapeHtml(sp.article)} ` : ''}${VV.escapeHtml(sp.word)}</span>
                    <span class="font-mono text-amber-500">${sp.level}</span>
                  </div>
                  <div class="space-y-3 my-auto py-2">
                    <div class="font-serif text-2xl font-bold text-amber-500">${VV.escapeHtml(sp.meaning)}</div>
                    <p class="text-xs leading-relaxed rounded-xl bg-slate-50 dark:bg-slate-950/70 border border-slate-200 dark:border-slate-800 p-3">${VV.escapeHtml(sp.example)}</p>
                    <p class="text-[11px] text-slate-500 dark:text-slate-300 border-l-2 border-amber-500 pl-2.5">${VV.escapeHtml(sp.note)}</p>
                  </div>
                  <div class="text-center text-[10px] font-mono text-slate-400">Tap again to flip back</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 2. PROOF & LIVE TELEMETRY STRIP -->
      <section class="grid grid-cols-2 lg:grid-cols-4 gap-3">
        <div class="rounded-2xl border border-slate-200/90 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 flex items-center justify-between">
          <div>
            <div class="text-[11px] font-mono uppercase text-slate-400">${VV.escapeHtml(meta.name)} Lexicon</div>
            <div class="font-serif text-2xl font-bold">${totLang.toLocaleString()}</div>
            <div class="text-[11px] text-slate-500">A1\u2013C2 · ${grandTotal.toLocaleString()} across FR/DE/ES</div>
          </div>
          <span class="w-9 h-9 rounded-xl bg-amber-500/15 text-amber-500 font-mono text-xs font-bold flex items-center justify-center">C2</span>
        </div>
        <div class="rounded-2xl border border-slate-200/90 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 flex items-center justify-between">
          <div>
            <div class="text-[11px] font-mono uppercase text-slate-400">${VV.escapeHtml(meta.name)} Mastered</div>
            <div class="font-serif text-2xl font-bold text-emerald-500">${langMasteredExact.toLocaleString()}</div>
            <div class="text-[11px] text-slate-500">${VV.escapeHtml(meta.name)} · Checkpoint-verified</div>
          </div>
          <span class="w-9 h-9 rounded-xl bg-emerald-500/15 text-emerald-500 font-mono text-xs font-bold flex items-center justify-center">OK</span>
        </div>
        <div class="rounded-2xl border border-slate-200/90 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 flex items-center justify-between">
          <div>
            <div class="text-[11px] font-mono uppercase text-slate-400">Checkpoint Queue</div>
            <div class="font-serif text-2xl font-bold text-amber-500">${langCpCount}/${VV.CHECKPOINT_TARGET}</div>
            <div class="text-[11px] text-slate-500">1x Best or 3x Good</div>
          </div>
          <button type="button" id="home-btn-open-cp" class="px-2.5 py-1.5 rounded-lg text-[10px] font-mono font-bold bg-amber-500/15 text-amber-500 hover:bg-amber-500 hover:text-slate-950 transition">Quiz</button>
        </div>
        <div class="rounded-2xl border border-slate-200/90 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 flex items-center justify-between">
          <div>
            <div class="text-[11px] font-mono uppercase text-slate-400">Canon Mocks & Streak</div>
            <div class="font-serif text-2xl font-bold text-indigo-400">12 · ${streak}d</div>
            <div class="text-[11px] text-slate-500">DELF / Goethe / DELE</div>
          </div>
          <a href="/${slug}/exams" data-vv-link="/${slug}/exams" class="px-2.5 py-1.5 rounded-lg text-[10px] font-mono font-bold bg-indigo-500/15 text-indigo-400 hover:bg-indigo-600 hover:text-white transition">Go</a>
        </div>
      </section>

      <!-- 3. CEFR SANCTUARY TRACKS (DIRECT /french/a1 .. /spanish/c2 ROUTES) -->
      <section id="home-cefr-sanctuary" class="space-y-4">
        <div class="flex flex-wrap items-end justify-between gap-3">
          <div>
            <p class="text-[11px] font-mono uppercase tracking-widest text-amber-500">Direct CEFR Routes</p>
            <h2 class="font-serif text-2xl sm:text-3xl font-bold">Choose Your Language & Tier</h2>
          </div>
          <span class="text-xs text-slate-500 dark:text-slate-400">${VV.escapeHtml(meta.name)}: ${totMastered.toLocaleString()} / ${totLang.toLocaleString()} verified · ${totPending} pending · ${totRecovery} recovery</span>
        </div>

        <div class="flex flex-wrap gap-3">${langSwitchCards}</div>

        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          ${levelCards.join('')}
        </div>
      </section>

      <!-- 4. 6-MODULE STUDIO BENTO GRID -->
      <section class="space-y-4">
        <div>
          <p class="text-[11px] font-mono uppercase tracking-widest text-amber-500">The Studio Architecture</p>
          <h2 class="font-serif text-2xl sm:text-3xl font-bold">Six Precision Modules, Zero Distractions</h2>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <a href="${primaryStudyUrl}" data-vv-link="${primaryStudyUrl}" class="vv-bento-card lg:col-span-2 rounded-2xl border border-amber-500/30 bg-gradient-to-br from-white to-amber-50/40 dark:from-editorial-card dark:to-amber-950/20 p-6 flex flex-col justify-between gap-4 hover:border-amber-500/70">
            <div class="space-y-2">
              <span class="text-[10px] font-mono uppercase tracking-widest text-amber-500 font-bold">01 · Active Recall</span>
              <h3 class="font-serif text-2xl font-bold">3D Flashcards, Gender Masking & Deferred Mastery</h3>
              <p class="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed max-w-2xl">
                Toggle <code class="font-mono">[___]</code> article masking to drill <em>le/la</em>, <em>der/die/das</em>, and <em>el/la</em> actively. Rate <strong>Best (1x)</strong> or <strong>Good (3x)</strong> to queue cards into your 25-Card Checkpoint; only recalled cards earn Mastered status, while misses drop straight into 2x Recovery.
              </p>
            </div>
            <div class="text-xs font-bold text-amber-600 dark:text-amber-400">Open ${VV.escapeHtml(meta.name)} ${activeLvl} Deck (${primaryStudyUrl}) →</div>
          </a>

          <a href="/${slug}/exams" data-vv-link="/${slug}/exams" class="vv-bento-card rounded-2xl border border-indigo-500/30 bg-gradient-to-br from-white to-indigo-50/50 dark:from-editorial-card dark:to-indigo-950/30 p-6 flex flex-col justify-between gap-4 hover:border-indigo-400">
            <div class="space-y-2">
              <span class="text-[10px] font-mono uppercase tracking-widest text-indigo-400 font-bold">02 · Certification</span>
              <h3 class="font-serif text-xl font-bold">+0.5 CEFR Canon Mocks</h3>
              <p class="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                Authentic DELF/DALF, Goethe, and DELE mocks across Listening (official 1-play & 2-play caps), Reading, and Heuristic Writing — with Trap Autopsy and official .SVG Diplomas.
              </p>
            </div>
            <div class="text-xs font-bold text-indigo-500 dark:text-indigo-300">Open /${slug}/exams →</div>
          </a>

          <a href="/${slug}/verbs" data-vv-link="/${slug}/verbs" class="vv-bento-card rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-6 flex flex-col justify-between gap-3 hover:border-amber-500/50">
            <div class="space-y-1.5">
              <span class="text-[10px] font-mono uppercase tracking-widest text-amber-500 font-bold">03 · Morphology</span>
              <h3 class="font-serif text-xl font-bold">Irregular Verb Studio</h3>
              <p class="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">960 conjugated forms across Subjonctif, Konjunktiv II, Indefinido, and more with strict diacritic grading & Trap MCQ.</p>
            </div>
            <div class="text-xs font-bold text-amber-600 dark:text-amber-400">Drill /${slug}/verbs →</div>
          </a>

          <a href="/${slug}/grammar" data-vv-link="/${slug}/grammar" class="vv-bento-card rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-6 flex flex-col justify-between gap-3 hover:border-amber-500/50">
            <div class="space-y-1.5">
              <span class="text-[10px] font-mono uppercase tracking-widest text-amber-500 font-bold">04 · Structure & IPA</span>
              <h3 class="font-serif text-xl font-bold">Phonetics & Grammar Lab</h3>
              <p class="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">Clickable IPA minimal pairs, German 4-case matrix, French pronoun order, Spanish Ser/Estar & gender suffix heuristics.</p>
            </div>
            <div class="text-xs font-bold text-amber-600 dark:text-amber-400">Open /${slug}/grammar →</div>
          </a>

          <a href="/${slug}/cards" data-vv-link="/${slug}/cards" class="vv-bento-card rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-6 flex flex-col justify-between gap-3 hover:border-amber-500/50">
            <div class="space-y-1.5">
              <span class="text-[10px] font-mono uppercase tracking-widest text-amber-500 font-bold">05 · Full Lexicon</span>
              <h3 class="font-serif text-xl font-bold">All-Card Explorer & Telemetry</h3>
              <p class="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">Debounced search across all 17,000 words per language, gender & SRS filtering, plus Exam Readiness analytics.</p>
            </div>
            <div class="flex items-center justify-between text-xs font-bold">
              <span class="text-amber-600 dark:text-amber-400">Browse /${slug}/cards →</span>
              <span data-vv-link="/${slug}/analytics" class="text-indigo-400 hover:underline">Analytics</span>
            </div>
          </a>
        </div>
      </section>

      <!-- 5. SCHOLARLY FAQ ACCORDION -->
      <section class="rounded-3xl border border-slate-200/90 dark:border-slate-800 bg-white dark:bg-editorial-card p-6 sm:p-8 space-y-4">
        <div>
          <p class="text-[11px] font-mono uppercase tracking-widest text-amber-500">Methodology & Rules</p>
          <h2 class="font-serif text-2xl font-bold">How VerbaVia Prevents False Fluency</h2>
        </div>
        <div class="divide-y divide-slate-200/70 dark:divide-slate-800">
          <details class="vv-faq py-3.5" open>
            <summary class="flex items-center justify-between gap-3 cursor-pointer text-sm font-bold">
              <span>Why isn\u2019t a card marked \u201cMastered\u201d the moment I click Best or Good 3x?</span>
              <span class="vv-faq-chevron font-mono text-amber-500 transition-transform text-lg leading-none">+</span>
            </summary>
            <p class="mt-2.5 text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
              Recognition feels deceptively easy right after flipping a card. Clicking <strong>Best (1x)</strong> or <strong>Good (3x)</strong> places the card into <strong>Pending Quiz</strong> and adds +1 to your 25-Card Checkpoint. Only cards you recall accurately inside the checkpoint test are promoted to <strong>Mastered</strong>; missed cards reset to <strong>2x Recovery</strong>.
            </p>
          </details>
          <details class="vv-faq py-3.5">
            <summary class="flex items-center justify-between gap-3 cursor-pointer text-sm font-bold">
              <span>What does \u201c+0.5 CEFR Hardened\u201d mean on DELF, DALF, Goethe, and DELE mocks?</span>
              <span class="vv-faq-chevron font-mono text-amber-500 transition-transform text-lg leading-none">+</span>
            </summary>
            <p class="mt-2.5 text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
              Every mock follows the real authority\u2019s passing thresholds (5/25 elimination on DELF/DALF, 60/100 modular pass on Goethe, 15/25 APTO on DELE) across Listening, Reading, and Writing, while tightening distractors, negation traps, and 1-play Listening pacing so the real exam feels calmer on test day.
            </p>
          </details>
          <details class="vv-faq py-3.5">
            <summary class="flex items-center justify-between gap-3 cursor-pointer text-sm font-bold">
              <span>Can I bookmark direct URLs like /french/a1, /german/b2, or /spanish/exams/b1?</span>
              <span class="vv-faq-chevron font-mono text-amber-500 transition-transform text-lg leading-none">+</span>
            </summary>
            <p class="mt-2.5 text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
              Yes. Every language, CEFR deck (<code class="font-mono">/french/a1</code> through <code class="font-mono">/spanish/c2</code>), verb studio (<code class="font-mono">/german/verbs</code>), grammar lab (<code class="font-mono">/french/grammar</code>), and individual Canon mock (<code class="font-mono">/french/exams/b2</code>) has its own shareable URL and works with browser Back/Forward navigation.
            </p>
          </details>
          <details class="vv-faq py-3.5">
            <summary class="flex items-center justify-between gap-3 cursor-pointer text-sm font-bold">
              <span>Is VerbaVia completely free and offline-ready?</span>
              <span class="vv-faq-chevron font-mono text-amber-500 transition-transform text-lg leading-none">+</span>
            </summary>
            <p class="mt-2.5 text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
              100% free, zero ads, and installable as a PWA. Decks load on demand from static JSON and cache locally for offline sessions, while all SRS progress and exam drafts auto-save to your browser (with optional Supabase Email OTP or one-click .JSON backup).
            </p>
          </details>
        </div>
      </section>
    `;

    // Bind Hero Preview Card
    const previewCard = document.getElementById('home-preview-card');
    if (previewCard) {
      previewCard.onclick = (e) => {
        if (e.target.closest('button')) return;
        VV.homePreview.flipped = !VV.homePreview.flipped;
        if (VV.sfx) VV.sfx.play('flip');
        previewCard.classList.toggle('is-flipped', VV.homePreview.flipped);
      };
    }
    const btnSpk = document.getElementById('home-preview-speak');
    if (btnSpk) {
      btnSpk.onclick = () => VV.tts.speak(sp.article ? `${sp.article} ${sp.word}` : sp.word, lang);
    }
    const btnNextSp = document.getElementById('home-preview-next');
    if (btnNextSp) {
      btnNextSp.onclick = () => {
        VV.homePreview.index = (VV.homePreview.index + 1) % spotlights.length;
        VV.homePreview.flipped = false;
        if (VV.sfx) VV.sfx.play('click');
        VV.renderHome();
      };
    }
    const btnOpenCp = document.getElementById('home-btn-open-cp');
    if (btnOpenCp) btnOpenCp.onclick = () => VV.checkpointApp.start();

    document.querySelectorAll('[data-home-lang]').forEach((a) => {
      a.onclick = (e) => {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
        e.preventDefault();
        if (VV.sfx) VV.sfx.play('click');
        VV.homePreview.index = 0;
        VV.homePreview.flipped = false;
        VV.setLang(a.dataset.homeLang);
        if (VV.router) VV.router.pushPath(`/${LANG_TO_SLUG[a.dataset.homeLang]}`);
      };
    });
  };

  /* --------------------------------------------------------------------------
   * FLASHCARD STUDIO
   * -------------------------------------------------------------------------- */
  /* Unicode-safe word/stem highlighter for example sentences (XSS-safe) */
  VV.highlightWordInExample = function (sentence, word) {
    const raw = String(sentence || '');
    const target = String(word || '').trim();
    if (!raw) return '';
    if (!target) return VV.escapeHtml(raw);

    const isLetter = (ch) => /[A-Za-z\u00c0-\u024f\u0152\u0153\u00df]/.test(ch || '');
    const escRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

    const tryMatch = (pattern) => {
      const re = new RegExp(pattern, 'gi');
      const spans = [];
      let m;
      while ((m = re.exec(raw)) !== null) {
        const start = m.index;
        const end = start + m[0].length;
        if (!isLetter(raw[start - 1]) && !isLetter(raw[end])) {
          spans.push([start, end]);
        }
        if (m[0].length === 0) break;
      }
      return spans;
    };

    let spans = tryMatch(escRe(target));
    if (!spans.length && !target.includes(' ') && target.length >= 5) {
      const stemLen = Math.max(4, target.length - 2);
      const stem = target.slice(0, stemLen);
      spans = tryMatch(escRe(stem) + '[A-Za-z\\u00c0-\\u024f\\u0152\\u0153\\u00df]{0,6}');
    }

    if (!spans.length) return VV.escapeHtml(raw);

    let out = '';
    let cursor = 0;
    spans.forEach(([s, e]) => {
      if (s < cursor) return;
      out += VV.escapeHtml(raw.slice(cursor, s));
      out += `<mark class="vv-ex-hl">${VV.escapeHtml(raw.slice(s, e))}</mark>`;
      cursor = e;
    });
    out += VV.escapeHtml(raw.slice(cursor));
    return out;
  };

  VV.flashcardsApp = {
    filter: 'due', queue: [], totalDeckCards: 0, index: 0, flipped: false, peekEn: false,
    deckSource: 'embedded', mobileControlsOpen: false, _justSwiped: false, conjRandomOrder: true, conjAutoScroll: true, conjTenseFilter: 'ALL', conjShowEn: true, _conjLoopRaf: null, _conjCacheKey: '', _conjList: [],

    async open(focusCardId) {
      const root = document.getElementById('view-flashcards');
      if (root && !this.queue.length) root.innerHTML = '<div class="py-16 text-center text-xs font-mono text-slate-400">Loading CEFR deck...</div>';
      const lang = VV.getLang();
      const level = VV.getLevel(lang);
      const deck = await VV.loadDeck(lang, level);
      if (this.activeUnit && (focusCardId || this.activeUnit.lang !== lang || (this.activeUnit.levelSnap && this.activeUnit.levelSnap !== level))) {
        this.activeUnit = null;
      }
      const baseCards = (this.activeUnit && Array.isArray(this.activeUnit.cards) && this.activeUnit.cards.length)
        ? this.activeUnit.cards
        : deck.cards;
      this.deckSource = this.activeUnit ? 'unit' : deck.source;
      this.totalDeckCards = baseCards.length;
      this._lastDeckCards = baseCards;

      if (!focusCardId && VV._pendingFocusCardId) {
        focusCardId = VV._pendingFocusCardId;
        VV._pendingFocusCardId = null;
      }
      let list = baseCards.slice();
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
          const rq = Array.isArray(VV.state && VV.state.readerQueue) ? VV.state.readerQueue : [];
          const rqPos = (id) => { const i = rq.indexOf(id); return i >= 0 ? i : 999999; };
          list.sort((a, b) => {
            const pa = rqPos(a.id), pb = rqPos(b.id);
            if (pa !== pb) return pa - pb;
            return (rank[VV.getCardRecord(a.id).status] ?? 2) - (rank[VV.getCardRecord(b.id).status] ?? 2);
          });
        }
      }

      // Full deck mode: load all matching cards in this CEFR level with no batch slicing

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
      VV.toast('Full deck shuffled.', 'info');
    },

    currentCard() { return this.queue[this.index] || null; },

    stopConjAutoScroll() {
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
      else { this.stopConjAutoScroll(); if (VV.shadowing) VV.shadowing.stop(); }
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
      if (VV.readersApp && typeof VV.readersApp.removeFromReaderQueue === 'function') {
        VV.readersApp.removeFromReaderQueue(card.id);
      }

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
      if (!res) return;

      const cid = VV.canonicalCardId(card.id);
      const status = res.record.status;

      if (rating === 'again') {
        const alreadyAhead = this.queue.slice(this.index + 1).some((c) => VV.canonicalCardId(c.id) === cid);
        if (!alreadyAhead) {
          const insertAt = Math.min(this.queue.length, this.index + 3);
          this.queue.splice(insertAt, 0, card);
        }
        VV.toast('Queued for 2x Recovery (reappears in 2 cards).', 'warn');
        this.index += 1;
      } else if (status === 'pending' || status === 'mastered') {
        if (res.newlyQueuedForCheckpoint) {
          VV.toast(`Queued for Checkpoint (${res.checkpointCount}/${VV.CHECKPOINT_TARGET}): ${card.word}`, 'success');
        }
        if (this.filter === 'due' || this.filter === 'recovery') {
          let removedBefore = 0;
          const nextQueue = [];
          this.queue.forEach((c, idx) => {
            if (VV.canonicalCardId(c.id) === cid) {
              if (idx < this.index) removedBefore += 1;
            } else {
              nextQueue.push(c);
            }
          });
          this.queue = nextQueue;
          this.index = Math.max(0, this.index - removedBefore);
        } else {
          this.index += 1;
        }
      } else {
        if (rating === 'good' && status === 'learning') {
          VV.toast(`Progress: ${res.record.goodCount}/${VV.GOOD_TO_QUALIFY} Good toward Checkpoint`, 'info');
        }
        this.index += 1;
      }

      if (this.queue.length > 0 && this.index < this.queue.length) {
        this.flipped = false;
        this.peekEn = false;
        this.render();
      } else {
        VV.toast('All due cards complete! Refreshing deck...', 'success');
        this.open();
      }

      if (res.checkpointDue) VV.checkpointApp.start();
    },

    render() {
      this.stopConjAutoScroll();
      const root = document.getElementById('view-flashcards');
      if (!root) return;

      const lang = VV.getLang();
      const level = VV.getLevel(lang);
      const meta = VV.LANG_META[lang];
      const prefs = VV.state.prefs;
      const card = this.currentCard();
      const cpCount = VV.getCheckpointCount(lang);

      const levelPills = meta.levels.map((lvl) => {
        const active = lvl === level ? 'bg-amber-500 text-slate-950 font-bold' : 'bg-slate-100 dark:bg-slate-900 text-slate-600 dark:text-slate-300 hover:border-amber-500/50';
        return `<button type="button" data-fc-level="${lvl}" class="shrink-0 min-w-[40px] px-3 py-1.5 rounded-lg text-xs border border-slate-200 dark:border-slate-800 transition ${active}">${lvl}</button>`;
      }).join('');

      const retCounts = (VV.retention && typeof VV.retention.getDeckRetentionCounts === 'function')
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
      ];
      const activeFilterLabel = (filterDefs.find((f) => f.id === this.filter) || filterDefs[0]).label;
      const filterPills = filterDefs.map((f) => {
        const active = this.filter === f.id ? 'bg-indigo-600 text-white font-bold' : 'bg-slate-100 dark:bg-slate-900 text-slate-600 dark:text-slate-300';
        return `<button type="button" data-fc-filter="${f.id}" class="shrink-0 px-2.5 py-1.5 rounded-lg text-xs transition ${active}">${f.label}</button>`;
      }).join('');

      let cardHtml = '';
      if (!card) {
        cardHtml = `
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-6 sm:p-10 text-center space-y-3">
            <h2 class="font-serif text-xl sm:text-2xl font-bold">No cards match this filter</h2>
            <p class="text-sm text-slate-500 dark:text-slate-400">${cpCount > 0 ? `You have ${cpCount} card(s) waiting in your ${meta.name} Checkpoint Queue.` : 'Try switching filters or selecting another CEFR level (A1\u2013C2).'}</p>
            <div class="flex flex-wrap justify-center gap-2">
              <button type="button" id="fc-btn-reset-filter" class="px-4 py-2.5 rounded-xl text-xs font-bold bg-indigo-600 text-white">Show All Cards</button>
              ${cpCount > 0 ? '<button type="button" id="fc-btn-start-cp-empty" class="px-4 py-2.5 rounded-xl text-xs font-bold bg-amber-500 text-slate-950">Take Checkpoint Quiz Now</button>' : ''}
            </div>
          </div>`;
      } else {
        const rec = VV.getCardRecord(card.id);
        const gm = VV.genderMeta(card.gender, card.article);
        const hasArticle = Boolean(card.article);
        const isNounGender = ['m', 'f', 'n', 'pl', 'm/f', 'masc', 'fem', 'neut', 'plural'].includes(String(card.gender || '').toLowerCase());
        const isImmersion = prefs.immersionB1Plus && VV.isB1Plus(level);
        const showEnglish = !isImmersion || this.peekEn;
        const posLabel = String(card.pos || '').toUpperCase();
        const senses = Array.isArray(card.senses) ? card.senses.filter(Boolean) : [];
        const explText = String(card.explanation || card.note || '').trim();
        const batchPct = this.queue.length ? Math.round(((this.index + 1) / this.queue.length) * 100) : 0;

        const displayArticle = hasArticle
          ? (prefs.maskArticles && !this.flipped
            ? '<span class="px-2 py-0.5 rounded bg-amber-500/20 text-amber-500 font-mono text-lg sm:text-xl mr-1.5">[___]</span>'
            : `<span class="${VV.genderTextClass ? VV.genderTextClass(card.gender, card.article) : 'text-slate-400'} ${/['’]$/.test(card.article) ? 'mr-0' : 'mr-1.5'} font-semibold">${VV.escapeHtml(card.article)}</span>`)
          : '';

        const statusBadge = {
          new: '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-slate-500/15 text-slate-400">NEW</span>',
          learning: `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-indigo-500/15 text-indigo-400">LEARNING (${rec.goodCount}/${VV.GOOD_TO_QUALIFY})</span>`,
          recovery: `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-rose-500/15 text-rose-400">2x RECOVERY (${rec.recoveryLeft} left)</span>`,
          pending: '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-amber-500/20 text-amber-500 border border-amber-500/35">PENDING QUIZ</span>',
          mastered: (VV.retention && VV.retention.formatMasteredBadge) ? VV.retention.formatMasteredBadge(rec) : '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-emerald-500/15 text-emerald-400">MASTERED</span>'
        }[rec.status] || '';
        const leechBadge = (VV.retention && VV.retention.isLeech(rec))
          ? `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-rose-500/20 text-rose-400 border border-rose-500/40 font-bold">LEECH (${Number(rec.lapses || 3)}x)</span>`
          : '';
        const readerQueueBadge = (VV.readersApp && VV.readersApp.isQueued(card.id))
          ? '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-sky-500/20 text-sky-400 border border-sky-500/40 font-bold">FROM READER</span>'
          : '';
        const memoBlock = (VV.retention && typeof VV.retention.renderCardMemoHtml === 'function')
          ? VV.retention.renderCardMemoHtml(card)
          : '';
        const shadowBlock = (VV.shadowing && VV.shadowing.isSupported() && typeof VV.shadowing.renderCardShadowHtml === 'function')
          ? VV.shadowing.renderCardShadowHtml(card)
          : '';
        const rSub = (rec.status === 'mastered' && VV.retention && typeof VV.retention.previewIntervals === 'function')
          ? VV.retention.previewIntervals(rec)
          : { again: '2x Recovery', hard: 'Keep Learning', good: '3x → Quiz', best: '1x → Quiz' };

        const frontGenderTag = (prefs.showGender && (hasArticle || isNounGender))
          ? (prefs.maskArticles && hasArticle && !this.flipped
            ? '<span class="gender-badge gender-none">GENDER MASKED</span>'
            : `<span class="gender-badge ${gm.cls}">${VV.escapeHtml(gm.tag)}</span>`)
          : '';

        const backTag = (hasArticle || isNounGender)
          ? `<span class="gender-badge ${gm.cls}">${VV.escapeHtml(gm.tag)}</span>`
          : (posLabel ? `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-slate-500/15 text-slate-400 uppercase">${VV.escapeHtml(posLabel)}</span>` : '');

        const sensesHtml = (showEnglish && senses.length)
          ? `<div class="flex flex-wrap items-center gap-1.5 pt-1">
               <span class="text-[10px] font-mono uppercase tracking-wider text-slate-400 mr-0.5">Also:</span>
               ${senses.map((s) => `<span class="vv-sense-pill">${VV.escapeHtml(s)}</span>`).join('')}
             </div>`
          : '';

        // Full-width Sastrasvam-style scrolling verb conjugations with per-tense condition filters & English translations
        let conjBlockHtml = '';
        const isVerbCard = posLabel === 'VERB' || String(card.gender || '').toLowerCase() === 'verb';
        if (isVerbCard && (!VV.verbConjugator || VV.verbConjugator._isLazyStub) && VV.lazy && typeof VV.lazy.load === 'function') {
          conjBlockHtml = `
            <div id="fc-conj-box" data-no-flip="1" class="mt-2.5 w-full rounded-xl border border-indigo-500/30 bg-slate-50/90 dark:bg-slate-950/70 p-3 text-center text-[11px] font-mono text-indigo-400">
              Loading full verb conjugation engine...
            </div>`;
          VV.lazy.load('verbs').then(() => {
            if (VV.currentView === 'flashcards' && this.currentCard() && this.currentCard().id === card.id) {
              this._conjCacheKey = '';
              this.render();
            }
          }).catch(() => {});
        } else if (isVerbCard && VV.verbConjugator) {
          const cKey = `${card.id}:${this.conjRandomOrder ? 'R' : 'O'}`;
          if (this._conjCacheKey !== cKey) {
            this._conjCacheKey = cKey;
            this._conjOrderedList = VV.verbConjugator.getAllForms(card.lang, card.word) || [];
            this._conjList = this.conjRandomOrder
              ? (VV.verbConjugator.getRandomizedForms(card.lang, card.word) || [])
              : this._conjOrderedList;
          }
          const allOrdered = this._conjOrderedList || this._conjList || [];
          const allConjItems = this._conjList || [];
          if (allConjItems.length) {
            const tenseList = [];
            const tenseCounts = {};
            allOrdered.forEach((it) => {
              const tn = String((it && it.tense) || '').trim();
              if (!tn) return;
              if (!tenseCounts[tn]) { tenseCounts[tn] = 0; tenseList.push(tn); }
              tenseCounts[tn] += 1;
            });
            const activeTense = (this.conjTenseFilter && this.conjTenseFilter !== 'ALL' && tenseCounts[this.conjTenseFilter])
              ? this.conjTenseFilter
              : 'ALL';
            this._activeConjTense = activeTense;
            const conjItems = activeTense === 'ALL'
              ? allConjItems
              : allConjItems.filter((it) => it && it.tense === activeTense);

            const filterPillsHtml = [
              `<button type="button" data-conj-tense-filter="ALL" class="shrink-0 px-2 py-0.5 rounded-md text-[10px] font-semibold border transition ${activeTense === 'ALL' ? 'border-amber-500 bg-amber-500 text-slate-950 font-bold' : 'border-slate-300 dark:border-slate-700 text-slate-500 dark:text-slate-300 hover:border-amber-500/60'}">All (${allConjItems.length})</button>`
            ].concat(tenseList.map((tn) => {
              const on = activeTense === tn;
              const cls = on
                ? 'border-indigo-500 bg-indigo-600 text-white font-bold'
                : 'border-slate-300 dark:border-slate-700 text-slate-500 dark:text-slate-300 hover:border-indigo-400';
              return `<button type="button" data-conj-tense-filter="${VV.escapeHtml(tn)}" class="shrink-0 px-2 py-0.5 rounded-md text-[10px] font-semibold border transition ${cls}">${VV.escapeHtml(tn)} (${tenseCounts[tn]})</button>`;
            })).join('');

            const showEn = this.conjShowEn !== false;
            const rows = conjItems.map((it) => {
              const enTxt = (showEn && VV.conjTranslator && typeof VV.conjTranslator.translate === 'function')
                ? VV.conjTranslator.translate(card.lang, it.form, it.tense, card.meaning)
                : '';
              return `
              <div class="flex items-center justify-between gap-2 py-1.5 px-2.5 border-b last:border-b-0 border-slate-200/60 dark:border-slate-800/80 text-xs">
                <div class="min-w-0 flex-1 leading-tight">
                  <div class="font-semibold text-slate-800 dark:text-slate-100 truncate">${VV.escapeHtml(it.form)}</div>
                  ${enTxt ? `<div class="text-[11px] text-amber-600/90 dark:text-amber-300/85 truncate mt-0.5">${VV.escapeHtml(enTxt)}</div>` : ''}
                </div>
                <div class="flex items-center gap-1.5 shrink-0">
                  <span class="px-1.5 py-0.5 rounded bg-indigo-500/10 text-indigo-500 dark:text-indigo-300 font-mono text-[9px]">${VV.escapeHtml(it.tense)}</span>
                  <button type="button" data-conj-speak="${VV.escapeHtml(it.form)}" class="px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-700 hover:border-amber-500 text-[10px]" title="Pronounce">▶</button>${(VV.shadowing && VV.shadowing.isSupported()) ? `<button type="button" data-conj-shadow="${VV.escapeHtml(it.form)}" data-conj-tense="${VV.escapeHtml(it.tense)}" class="px-1.5 py-0.5 rounded border border-emerald-500/40 bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20 text-[10px]" title="Shadow pronunciation">🎤</button>` : ''}
                </div>
              </div>`;
            }).join('');

            const loopBtnCls = this.conjAutoScroll
              ? 'border-emerald-500/45 bg-emerald-500/15 text-emerald-500'
              : 'border-slate-300 dark:border-slate-700 text-slate-400';
            const enBtnCls = showEn
              ? 'border-amber-500/45 bg-amber-500/15 text-amber-500'
              : 'border-slate-300 dark:border-slate-700 text-slate-400';
            const shouldClone = this.conjAutoScroll && conjItems.length > 4;

            conjBlockHtml = `
              <div id="fc-conj-box" data-no-flip="1" class="mt-2.5 w-full rounded-xl border border-indigo-500/30 bg-slate-50/90 dark:bg-slate-950/70 overflow-hidden">
                <div class="flex flex-wrap items-center justify-between gap-1.5 px-2.5 py-1.5 border-b border-slate-200/70 dark:border-slate-800 bg-indigo-500/[0.06]">
                  <span class="text-[10px] font-mono font-bold uppercase tracking-wider text-indigo-500 dark:text-indigo-300">Conjugations (${conjItems.length}/${allConjItems.length} · ${this.conjRandomOrder ? 'Random' : 'Order'})</span>
                  <div class="flex flex-wrap items-center gap-1">
                    <button type="button" id="fc-btn-conj-en" class="px-1.5 py-0.5 rounded text-[10px] font-semibold border ${enBtnCls}">${showEn ? 'EN ON' : 'EN OFF'}</button>
                    <button type="button" id="fc-btn-conj-loop" class="px-1.5 py-0.5 rounded text-[10px] font-semibold border ${loopBtnCls}">${this.conjAutoScroll ? 'Loop ON' : 'Paused'}</button>
                    <button type="button" id="fc-btn-conj-shuffle" class="px-1.5 py-0.5 rounded text-[10px] font-semibold border border-indigo-500/35 text-indigo-500 dark:text-indigo-300 hover:bg-indigo-500/15">Shuffle</button>
                    <button type="button" id="fc-btn-conj-mode" class="px-1.5 py-0.5 rounded text-[10px] font-mono border border-slate-300 dark:border-slate-700 text-slate-500 dark:text-slate-300">${this.conjRandomOrder ? 'Order' : 'Random'}</button>
                    <button type="button" id="fc-btn-conj-expand" class="px-1.5 py-0.5 rounded text-[10px] font-semibold border border-amber-500/40 text-amber-500 hover:bg-amber-500/15">Expand</button>
                  </div>
                </div>
                <div id="fc-conj-filters" class="px-2.5 py-1.5 border-b border-slate-200/70 dark:border-slate-800/90 bg-white/60 dark:bg-slate-900/60 no-scrollbar">${filterPillsHtml}</div>
                <div id="fc-conj-scroll" class="vv-conj-scroll">
                  <div class="vv-conj-set">${rows}</div>
                  ${shouldClone ? `<div class="vv-conj-set" aria-hidden="true">${rows}</div>` : ''}
                </div>
              </div>`;
          }
        }

        const meaningBlock = showEnglish
          ? `<div class="space-y-1.5">
               <div class="text-[10px] font-mono uppercase tracking-widest text-slate-400">Primary Meaning</div>
               <div class="font-serif text-xl sm:text-[1.75rem] leading-snug font-bold text-amber-500">${VV.escapeHtml(card.meaning)}</div>
               ${sensesHtml}
               ${conjBlockHtml}
             </div>`
          : `<div class="rounded-xl border border-indigo-500/30 bg-indigo-500/10 p-3 flex flex-wrap items-center justify-between gap-2">
               <div class="space-y-0.5">
                 <div class="text-[11px] font-mono font-bold text-indigo-400 uppercase tracking-wider">B1+ Immersion Mode</div>
                 <div class="text-xs text-slate-500 dark:text-slate-300">Infer meaning from context below.</div>
               </div>
               <button type="button" id="fc-btn-peek-en" class="px-3.5 py-2 rounded-lg text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400 transition">Peek EN <span class="hidden sm:inline">(P)</span></button>
             </div>`;

        const exampleBlock = card.example
          ? `<div class="rounded-xl bg-slate-50 dark:bg-slate-950/80 border border-slate-200/90 dark:border-slate-800 p-3 sm:p-4 space-y-1.5">
               <div class="flex items-center justify-between gap-2">
                 <span class="text-[10px] font-mono uppercase tracking-widest text-slate-400">In Context</span>
                 <div class="flex items-center gap-1"><button type="button" id="fc-btn-speak-ex" class="px-2.5 py-1.5 rounded-lg text-[11px] font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Play <span class="hidden sm:inline">Example (E)</span></button><button type="button" id="fc-btn-speak-ex-slow" class="px-2 py-1.5 rounded-lg text-[11px] font-mono border border-slate-300 dark:border-slate-700 hover:border-indigo-500 text-indigo-500 dark:text-indigo-300 transition" title="Slow 0.75x">0.75x</button></div>
               </div>
               <p class="text-sm sm:text-[15px] font-medium leading-relaxed text-slate-800 dark:text-slate-100">${VV.highlightWordInExample(card.example, card.word)}</p>
               ${(showEnglish && card.exampleEn) ? `<p class="text-xs text-slate-500 dark:text-slate-400 italic leading-relaxed">${VV.escapeHtml(card.exampleEn)}</p>` : ''}
             </div>`
          : '';

        const explBlock = explText
          ? `<div class="rounded-xl border border-amber-500/25 bg-amber-500/[0.06] dark:bg-amber-500/[0.07] px-3 py-2 sm:px-3.5 sm:py-2.5 space-y-0.5">
               <div class="text-[10px] font-mono uppercase tracking-widest text-amber-600 dark:text-amber-400 font-bold">Grammar & Usage</div>
               <p class="text-xs text-slate-700 dark:text-slate-200 leading-relaxed">${VV.escapeHtml(explText)}</p>
             </div>`
          : '';

        cardHtml = `
          <div class="card-scene max-w-3xl mx-auto">
            <div class="h-1 rounded-full bg-slate-200/70 dark:bg-slate-800/80 overflow-hidden mb-2">
              <div class="h-full rounded-full bg-gradient-to-r from-amber-500 to-indigo-500 transition-all duration-300" style="width:${batchPct}%"></div>
            </div>
            <div id="fc-card-inner" class="card-inner ${this.flipped ? 'is-flipped' : ''}">
              <!-- FRONT FACE -->
              <div class="card-face card-front ${prefs.showGender && !(prefs.maskArticles && !this.flipped) && VV.genderCardAccentClass ? VV.genderCardAccentClass(card.gender, card.article) : ''} rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-editorial-card p-4 sm:p-8 shadow-lg">
                <div class="flex flex-wrap items-center justify-between gap-1.5">
                  <div class="flex flex-wrap items-center gap-1.5">
                    <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-amber-500/15 text-amber-500">${lang.toUpperCase()} ${level}</span>
                    ${statusBadge}
                    ${leechBadge}
                    ${readerQueueBadge}
                    ${frontGenderTag}
                  </div>
                  <span class="text-[11px] font-mono text-slate-400">${(this.index + 1).toLocaleString()}/${this.queue.length.toLocaleString()}${this.queue.length !== this.totalDeckCards ? ` <span class="hidden sm:inline">· ${this.totalDeckCards.toLocaleString()} total</span>` : ''}</span>
                </div>
                ${(prefs.listeningMode && VV.drillsApp && typeof VV.drillsApp.renderListeningFront === 'function')
                  ? VV.drillsApp.renderListeningFront(card, meta, posLabel)
                  : `<div class="text-center space-y-2.5 sm:space-y-3 py-5 sm:py-8">
                  <div class="font-serif text-3xl sm:text-5xl font-bold tracking-tight break-words">${displayArticle}${VV.escapeHtml(card.word)}</div>
                  ${prefs.showIPA && card.ipa ? `<div class="font-mono text-xs sm:text-sm text-indigo-500 dark:text-indigo-300">${VV.escapeHtml(card.ipa)}</div>` : ''}
                  ${posLabel ? `<div class="text-[11px] font-mono uppercase tracking-[0.2em] text-slate-400">${VV.escapeHtml(posLabel)}</div>` : ''}
                  <div class="pt-1.5">
                    <div class="inline-flex items-center gap-1.5"><button type="button" id="fc-btn-speak-front" class="px-4 py-2 rounded-full text-xs font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Pronounce (${meta.bcp47})</button><button type="button" id="fc-btn-speak-front-slow" class="px-3 py-2 rounded-full text-xs font-mono border border-slate-300 dark:border-slate-700 hover:border-indigo-500 text-indigo-500 dark:text-indigo-300 transition" title="Slow 0.75x">0.75x</button></div>
                  </div>
                </div>`}
                <div class="text-center text-[11px] text-slate-400">
                  <span class="sm:hidden">Tap card to flip · Swipe ←/→</span>
                  <span class="hidden sm:inline">Click card or press <kbd class="px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono">Space</kbd> to flip</span>
                </div>
              </div>

              <!-- BACK FACE -->
              <div class="card-face card-back rounded-2xl border border-amber-500/45 bg-white dark:bg-editorial-card p-4 sm:p-7 shadow-lg gap-3 sm:gap-4">
                <div class="shrink-0 flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-slate-200/70 dark:border-slate-800/80">
                  <div class="flex flex-wrap items-center gap-1.5">
                    <span class="font-serif font-bold text-base sm:text-lg">${hasArticle ? `<span class="${VV.genderTextClass ? VV.genderTextClass(card.gender, card.article) : 'text-slate-400'} font-semibold ${/['’]$/.test(card.article) ? 'mr-0' : 'mr-1'}">${VV.escapeHtml(card.article)}</span>` : ''}${VV.escapeHtml(card.word)}</span>
                    ${backTag}
                    ${prefs.showIPA && card.ipa ? `<span class="font-mono text-xs text-indigo-500 dark:text-indigo-300">${VV.escapeHtml(card.ipa)}</span>` : ''}
                  </div>
                  <div class="flex items-center gap-1"><button type="button" id="fc-btn-speak-word-back" class="px-2.5 py-1.5 rounded-lg text-[11px] font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Audio <span class="hidden sm:inline">(A)</span></button><button type="button" id="fc-btn-speak-word-back-slow" class="px-2 py-1.5 rounded-lg text-[11px] font-mono border border-slate-300 dark:border-slate-700 hover:border-indigo-500 text-indigo-500 dark:text-indigo-300 transition" title="Slow 0.75x">0.75x</button></div>
                </div>

                <div id="fc-back-scroll" class="vv-card-back-scroll space-y-3 py-1">
                  ${meaningBlock}
                  ${exampleBlock}
                  ${explBlock}
                  ${shadowBlock}
                  ${memoBlock}
                </div>

                <div class="shrink-0 text-center text-[11px] text-slate-400 pt-1 border-t border-slate-200/50 dark:border-slate-800/60">
                  <span class="sm:hidden">Tap recall rating below</span>
                  <span class="hidden sm:inline">Rate recall below (Keys <kbd class="px-1 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono">1</kbd>\u2013<kbd class="px-1 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono">4</kbd>)</span>
                </div>
              </div>
            </div>
          </div>

          <div id="fc-external-controls" class="max-w-3xl mx-auto mt-2.5 space-y-2 sm:space-y-2.5">
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 sm:gap-2.5">
              <button type="button" data-fc-rate="again" class="min-h-[54px] p-2.5 sm:p-3 rounded-xl border border-rose-500/40 bg-rose-500/10 hover:bg-rose-500/20 active:scale-[0.98] text-rose-600 dark:text-rose-300 transition text-center"><div class="text-xs font-bold"><span class="hidden sm:inline">1 · </span>Again</div><div class="text-[10px] opacity-80">${rSub.again}</div></button>
              <button type="button" data-fc-rate="hard" class="min-h-[54px] p-2.5 sm:p-3 rounded-xl border border-amber-500/40 bg-amber-500/10 hover:bg-amber-500/20 active:scale-[0.98] text-amber-600 dark:text-amber-300 transition text-center"><div class="text-xs font-bold"><span class="hidden sm:inline">2 · </span>Hard</div><div class="text-[10px] opacity-80">${rSub.hard}</div></button>
              <button type="button" data-fc-rate="good" class="min-h-[54px] p-2.5 sm:p-3 rounded-xl border border-indigo-500/40 bg-indigo-500/10 hover:bg-indigo-500/20 active:scale-[0.98] text-indigo-600 dark:text-indigo-300 transition text-center"><div class="text-xs font-bold"><span class="hidden sm:inline">3 · </span>Good</div><div class="text-[10px] opacity-80">${rSub.good}</div></button>
              <button type="button" data-fc-rate="best" class="min-h-[54px] p-2.5 sm:p-3 rounded-xl border border-emerald-500/40 bg-emerald-500/10 hover:bg-emerald-500/20 active:scale-[0.98] text-emerald-600 dark:text-emerald-300 transition text-center"><div class="text-xs font-bold"><span class="hidden sm:inline">4 · </span>Best</div><div class="text-[10px] opacity-80">${rSub.best}</div></button>
            </div>
            <div class="flex items-center justify-between gap-2 text-xs">
              <div class="flex items-center gap-1.5 sm:gap-2 w-full sm:w-auto">
                <button type="button" id="fc-btn-prev" class="flex-1 sm:flex-none px-3 py-2 sm:py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">← Prev</button>
                <button type="button" id="fc-btn-flip" class="flex-1 sm:flex-none px-3.5 py-2 sm:py-1.5 rounded-lg font-bold border border-amber-500/50 bg-amber-500/10 text-amber-600 dark:text-amber-300 hover:bg-amber-500/20 transition">${this.flipped ? 'Show Front' : 'Flip Card'}</button>
                <button type="button" id="fc-btn-next" class="flex-1 sm:flex-none px-3 py-2 sm:py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Next →</button>
                <button type="button" id="fc-btn-shuffle" class="px-3 py-2 sm:py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-indigo-500 transition">Shuffle</button>
              </div>
              <span class="hidden sm:inline text-[11px] text-slate-400">Space Flip · A Word · E Example · G Mask · P Peek</span>
            </div>
          </div>`;
      }

      root.innerHTML = `
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <p class="hidden sm:block text-xs font-mono uppercase tracking-widest text-amber-500">3D Flashcard Studio · /${VV.router.slugFor(lang)}/${level.toLowerCase()}</p>
            <h1 class="font-serif text-xl sm:text-3xl font-bold">${VV.escapeHtml(meta.name)} ${level} <span class="text-sm sm:text-xl font-normal text-slate-400">(${this.totalDeckCards.toLocaleString()})</span></h1>
          </div>
          <div class="flex items-center gap-1.5 sm:gap-2">
            <span class="hidden md:inline-block px-2.5 py-1 rounded-lg text-[11px] font-mono border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card">
              Source: ${this.deckSource === 'json' ? 'Static JSON' : 'Embedded Starter'}
            </span>
            ${(VV.dailyReview && VV.dailyReview.getForecast(VV.getLang()).dueToday > 0) ? `<button type="button" id="fc-btn-daily-review" class="px-2.5 py-1.5 rounded-lg text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400 transition">Review (${VV.dailyReview.getForecast(VV.getLang()).dueToday})</button>` : ''}
            ${(VV.errorLogGate && VV.errorLogGate.getCounts().totalActive > 0) ? `<button type="button" id="fc-btn-errlog" class="hidden sm:inline-flex px-2.5 py-1.5 rounded-lg text-xs font-bold border border-amber-500/45 bg-amber-500/10 text-amber-500 hover:bg-amber-500/20 transition">Errors (${VV.errorLogGate.getCounts().totalActive})</button>` : ''}
            ${this.activeUnit ? `<button type="button" id="fc-btn-exit-unit" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-amber-500/60 bg-amber-500/15 text-amber-500 hover:bg-amber-500/25 transition">${VV.escapeHtml(this.activeUnit.title)} ×</button>` : '<button type="button" id="fc-btn-units" class="hidden sm:inline-flex px-2.5 py-1.5 rounded-lg text-xs font-bold border border-sky-500/45 bg-sky-500/10 text-sky-500 dark:text-sky-300 hover:bg-sky-500/20 transition">Units</button>'}
            <button type="button" id="fc-btn-readers" class="hidden sm:inline-flex px-2.5 py-1.5 rounded-lg text-xs font-bold border border-emerald-500/45 bg-emerald-500/10 text-emerald-500 dark:text-emerald-300 hover:bg-emerald-500/20 transition">Read</button>
            ${retCounts.leeches > 0 ? `<button type="button" id="fc-btn-leech-clinic" class="hidden sm:inline-flex px-2.5 py-1.5 rounded-lg text-xs font-bold border border-rose-500/45 bg-rose-500/10 text-rose-400 hover:bg-rose-500/20 transition">Clinic (${retCounts.leeches})</button>` : ''}
            <button type="button" id="fc-btn-checkpoint" class="px-3 py-1.5 rounded-lg text-xs font-bold border border-amber-500/45 bg-amber-500/10 text-amber-600 dark:text-amber-300 hover:bg-amber-500/20 transition">
              Quiz: ${cpCount}/${VV.CHECKPOINT_TARGET}
            </button>
          </div>
        </div>

        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-3 sm:p-4 space-y-2.5 sm:space-y-3">
          <div class="flex items-center justify-between gap-2">
            <div class="flex items-center gap-1.5 overflow-x-auto no-scrollbar">${levelPills}</div>
            <button type="button" id="fc-btn-toggle-controls" class="sm:hidden shrink-0 px-2.5 py-1.5 rounded-lg text-[11px] font-semibold border border-slate-300 dark:border-slate-700 text-slate-600 dark:text-slate-300">
              ${this.mobileControlsOpen ? 'Hide' : `${activeFilterLabel} \u25be`}
            </button>
            <div class="hidden sm:flex flex-wrap items-center gap-1.5">${filterPills}</div>
          </div>

          <div class="${this.mobileControlsOpen ? 'block' : 'hidden sm:block'} space-y-2.5 pt-2 border-t border-slate-200/70 dark:border-slate-800 text-xs">
            <div class="flex sm:hidden items-center gap-1.5 overflow-x-auto no-scrollbar pb-1">${filterPills}</div>
            <div class="flex sm:hidden flex-wrap items-center gap-1.5 pb-1">
              ${!this.activeUnit ? '<button type="button" id="fc-btn-units-mob" class="px-2.5 py-1 rounded-lg text-[11px] font-bold border border-sky-500/40 bg-sky-500/10 text-sky-400">Units</button>' : ''}
              <button type="button" id="fc-btn-readers-mob" class="px-2.5 py-1 rounded-lg text-[11px] font-bold border border-emerald-500/40 bg-emerald-500/10 text-emerald-400">Readers</button>
              ${retCounts.leeches > 0 ? `<button type="button" id="fc-btn-leech-mob" class="px-2.5 py-1 rounded-lg text-[11px] font-bold border border-rose-500/40 bg-rose-500/10 text-rose-400">Clinic (${retCounts.leeches})</button>` : ''}
              ${(VV.errorLogGate && VV.errorLogGate.getCounts().totalActive > 0) ? `<button type="button" id="fc-btn-errlog-mob" class="px-2.5 py-1 rounded-lg text-[11px] font-bold border border-amber-500/40 bg-amber-500/10 text-amber-400">Errors (${VV.errorLogGate.getCounts().totalActive})</button>` : ''}
            </div>
            <div class="flex flex-wrap items-center gap-x-4 gap-y-2">
              <label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="showIPA" ${prefs.showIPA ? 'checked' : ''} class="accent-amber-500" /><span>IPA</span></label>
              <label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="showGender" ${prefs.showGender ? 'checked' : ''} class="accent-amber-500" /><span>Gender Tags</span></label>
              <label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="maskArticles" ${prefs.maskArticles ? 'checked' : ''} class="accent-amber-500" /><span>Mask Articles</span></label>
              <label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="immersionB1Plus" ${prefs.immersionB1Plus ? 'checked' : ''} class="accent-indigo-500" /><span>B1+ Immersion</span></label>
              <label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="listeningMode" ${prefs.listeningMode ? 'checked' : ''} class="accent-sky-500" /><span>Listening Dictation</span></label>
            </div>
          </div>
        </div>
        ${cardHtml}`;

      this.bindEvents();
    },

    bindEvents() {
      document.querySelectorAll('[data-fc-level]').forEach((b) => {
        b.onclick = () => {
          VV.setLevel(b.dataset.fcLevel);
          if (VV.router) VV.router.syncViewUrl('flashcards', { lang: VV.getLang(), level: b.dataset.fcLevel });
          this.open();
        };
      });
      document.querySelectorAll('[data-fc-filter]').forEach((b) => { b.onclick = () => { this.filter = b.dataset.fcFilter; this.open(); }; });
      document.querySelectorAll('[data-pref]').forEach((cb) => { cb.onchange = () => { VV.state.prefs[cb.dataset.pref] = cb.checked; VV.saveState(); this.render(); }; });

      const toggleCtrl = document.getElementById('fc-btn-toggle-controls');
      if (toggleCtrl) toggleCtrl.onclick = () => { this.mobileControlsOpen = !this.mobileControlsOpen; this.render(); };

      const inner = document.getElementById('fc-card-inner');
      if (inner) {
        inner.onclick = (e) => {
          if (this._justSwiped || this._justScrolled) return;
          if (!e.target.closest('button') && !e.target.closest('input') && !e.target.closest('textarea') && !e.target.closest('[data-no-flip]')) {
            this.flip();
          }
        };
        if (typeof inner.addEventListener === 'function') {
          let sx = 0, sy = 0, tracking = false, movedY = false;
          inner.addEventListener('touchstart', (e) => {
            if ((e.target && e.target.closest && e.target.closest('[data-no-flip]')) || !e.touches || e.touches.length !== 1) { tracking = false; return; }
            sx = e.touches[0].clientX;
            sy = e.touches[0].clientY;
            movedY = false;
            tracking = true;
          }, { passive: true });
          inner.addEventListener('touchmove', (e) => {
            if (!tracking || !e.touches || !e.touches.length) return;
            if (Math.abs(e.touches[0].clientY - sy) > 10) movedY = true;
          }, { passive: true });
          inner.addEventListener('touchcancel', () => { tracking = false; movedY = false; }, { passive: true });
          inner.addEventListener('touchend', (e) => {
            if (!tracking || !e.changedTouches || !e.changedTouches.length) return;
            tracking = false;
            const dx = e.changedTouches[0].clientX - sx;
            const dy = e.changedTouches[0].clientY - sy;
            if (movedY && Math.abs(dy) >= Math.abs(dx)) {
              this._justScrolled = true;
              setTimeout(() => { this._justScrolled = false; }, 220);
              return;
            }
            if (Math.abs(dx) >= 56 && Math.abs(dx) > Math.abs(dy) * 1.4) {
              this._justSwiped = true;
              setTimeout(() => { this._justSwiped = false; }, 260);
              this.step(dx < 0 ? 1 : -1);
            }
          }, { passive: true });
        }
      }

      const card = this.currentCard();
      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      const speakWord = () => { if (card) VV.tts.speak(card.article ? (/['\u2019]$/.test(card.article) ? `${card.article}${card.word}` : `${card.article} ${card.word}`) : card.word, card.lang); };
      bind('fc-btn-speak-front', speakWord);
      bind('fc-btn-speak-word-back', speakWord);
      bind('fc-btn-speak-ex', () => { if (card && card.example) VV.tts.speak(card.example, card.lang); });
      bind('fc-btn-peek-en', () => { this.peekEn = true; this.render(); });
      bind('fc-btn-prev', () => this.step(-1));
      bind('fc-btn-next', () => this.step(1));
      bind('fc-btn-shuffle', () => this.shuffleQueue());
      bind('fc-btn-reset-filter', () => { this.filter = 'all'; this.open(); });
      bind('fc-btn-start-cp-empty', () => VV.checkpointApp.start());
      bind('fc-btn-checkpoint', () => VV.checkpointApp.start());
      bind('fc-btn-leech-clinic', () => { if (VV.leechClinic) VV.leechClinic.start(VV.getLang()); });
      bind('fc-btn-readers', () => { if (VV.readersApp) VV.readersApp.open(VV.getLang()); });
      bind('fc-btn-daily-review', () => { if (VV.dailyReview) VV.dailyReview.open(VV.getLang()); });
      bind('fc-btn-errlog', () => { if (VV.errorLogGate) VV.errorLogGate.openInspector(VV.getLang()); });
      bind('fc-btn-units', () => { if (VV.unitsClinic) VV.unitsClinic.open('units', VV.getLang()); });
      bind('fc-btn-exit-unit', () => { this.activeUnit = null; this.open(); });
      if (VV.retention && typeof VV.retention.bindCardMemoUI === 'function') VV.retention.bindCardMemoUI(card, () => this.render());
      if (VV.drillsApp && typeof VV.drillsApp.bindListeningFront === 'function') VV.drillsApp.bindListeningFront(card, () => this.render());
      if (VV.shadowing && typeof VV.shadowing.bindCardShadowUI === 'function') VV.shadowing.bindCardShadowUI(card, () => this.render());
      bind('fc-btn-speak-front-slow', () => { if (card && VV.speakSlow) VV.speakSlow(card.article ? (/['\u2019]$/.test(card.article) ? `${card.article}${card.word}` : `${card.article} ${card.word}`) : card.word, card.lang); });
      bind('fc-btn-speak-word-back-slow', () => { if (card && VV.speakSlow) VV.speakSlow(card.article ? (/['\u2019]$/.test(card.article) ? `${card.article}${card.word}` : `${card.article} ${card.word}`) : card.word, card.lang); });
      bind('fc-btn-speak-ex-slow', () => { if (card && card.example && VV.speakSlow) VV.speakSlow(card.example, card.lang); });
      bind('fc-btn-conj-loop', () => { this.conjAutoScroll = !this.conjAutoScroll; this.render(); });
      bind('fc-btn-conj-shuffle', () => { this._conjCacheKey = ''; this.conjRandomOrder = true; this.render(); });
      bind('fc-btn-conj-mode', () => { this._conjCacheKey = ''; this.conjRandomOrder = !this.conjRandomOrder; this.render(); });
      document.querySelectorAll('[data-conj-speak]').forEach((b) => { b.onclick = (ev) => { ev.stopPropagation(); if (card) VV.tts.speak(b.dataset.conjSpeak, card.lang); }; });
      document.querySelectorAll('[data-fc-rate]').forEach((b) => { b.onclick = () => this.rate(b.dataset.fcRate); });
      if (this.flipped && this.conjAutoScroll) this.startConjAutoScroll();
    },

    async openConjModal(card) {
      if (!card) return;
      if ((!VV.verbConjugator || VV.verbConjugator._isLazyStub) && VV.lazy && typeof VV.lazy.load === 'function') {
        await VV.lazy.load('verbs').catch(() => {});
      }
      if (!VV.verbConjugator) return;
      const allOrdered = VV.verbConjugator.getAllForms(card.lang, card.word) || [];
      const tenseList = [];
      const tenseCounts = {};
      allOrdered.forEach((it) => {
        const tn = String((it && it.tense) || '').trim();
        if (!tn) return;
        if (!tenseCounts[tn]) { tenseCounts[tn] = 0; tenseList.push(tn); }
        tenseCounts[tn] += 1;
      });
      let modalTense = (this.conjTenseFilter && tenseCounts[this.conjTenseFilter]) ? this.conjTenseFilter : 'ALL';
      let modalShowEn = this.conjShowEn !== false;

      const renderModal = () => {
        const titleEl = document.getElementById('modal-conj-detail-title');
        const subEl = document.getElementById('modal-conj-detail-sub');
        const body = document.getElementById('modal-conj-detail-body');
        if (!body) return;
        const visible = modalTense === 'ALL' ? allOrdered : allOrdered.filter((it) => it && it.tense === modalTense);
        if (titleEl) titleEl.textContent = `${card.word} — Conjugations (${visible.length}/${allOrdered.length})`;
        if (subEl) subEl.textContent = `${card.meaning || ''} · Filter by tense/mood`;

        const pills = [
          `<button type="button" data-mc-tense="ALL" class="px-2.5 py-1 rounded-lg text-[11px] font-semibold border transition ${modalTense === 'ALL' ? 'border-amber-500 bg-amber-500 text-slate-950 font-bold' : 'border-slate-300 dark:border-slate-700 text-slate-500 dark:text-slate-300'}">All (${allOrdered.length})</button>`
        ].concat(tenseList.map((tn) => {
          const on = modalTense === tn;
          return `<button type="button" data-mc-tense="${VV.escapeHtml(tn)}" class="px-2.5 py-1 rounded-lg text-[11px] font-semibold border transition ${on ? 'border-indigo-500 bg-indigo-600 text-white font-bold' : 'border-slate-300 dark:border-slate-700 text-slate-500 dark:text-slate-300'}">${VV.escapeHtml(tn)} (${tenseCounts[tn]})</button>`;
        })).join('');

        const rows = visible.map((it) => {
          const enTxt = (modalShowEn && VV.conjTranslator)
            ? VV.conjTranslator.translate(card.lang, it.form, it.tense, card.meaning)
            : '';
          return `
            <div class="flex items-center justify-between gap-2 py-2 px-3 border-b last:border-b-0 border-slate-200/70 dark:border-slate-800 text-xs">
              <div class="min-w-0 flex-1">
                <div class="font-semibold text-sm text-slate-800 dark:text-slate-100">${VV.escapeHtml(it.form)}</div>
                ${enTxt ? `<div class="text-xs text-amber-600 dark:text-amber-300/90 mt-0.5">${VV.escapeHtml(enTxt)}</div>` : ''}
              </div>
              <div class="flex items-center gap-1.5 shrink-0">
                <span class="px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-500 dark:text-indigo-300 font-mono text-[10px]">${VV.escapeHtml(it.tense)}</span>
                <button type="button" data-mc-speak="${VV.escapeHtml(it.form)}" class="px-2 py-1 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 text-xs" title="Pronounce">▶</button>
              </div>
            </div>`;
        }).join('');

        body.innerHTML = `
          <div class="space-y-3">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="flex flex-wrap gap-1.5">${pills}</div>
              <button type="button" id="mc-btn-toggle-en" class="px-2.5 py-1 rounded-lg text-[11px] font-semibold border ${modalShowEn ? 'border-amber-500/50 bg-amber-500/15 text-amber-500' : 'border-slate-300 dark:border-slate-700 text-slate-400'}">${modalShowEn ? 'EN Translations ON' : 'EN Translations OFF'}</button>
            </div>
            <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/60 overflow-hidden">${rows}</div>
          </div>`;

        body.querySelectorAll('[data-mc-tense]').forEach((b) => {
          b.onclick = () => { modalTense = b.dataset.mcTense || 'ALL'; this.conjTenseFilter = modalTense; renderModal(); };
        });
        body.querySelectorAll('[data-mc-speak]').forEach((b) => {
          b.onclick = () => { if (VV.tts) VV.tts.speak(b.dataset.mcSpeak, card.lang); };
        });
        const enBtn = document.getElementById('mc-btn-toggle-en');
        if (enBtn) enBtn.onclick = () => { modalShowEn = !modalShowEn; this.conjShowEn = modalShowEn; renderModal(); };
      };

      if (typeof VV.openModal === 'function') VV.openModal('modal-conj-detail');
      renderModal();
    }
  };

  /* --------------------------------------------------------------------------
   * 25-CARD CHECKPOINT QUIZ (ONLY Gateway to 'mastered')
   * -------------------------------------------------------------------------- */
  /* Slow-speech helper (0.75x) compatible with existing VV.tts.speak */
  VV.speakSlow = function (text, lang) {
    if (!text) return;
    if (typeof window.speechSynthesis !== 'undefined' && typeof SpeechSynthesisUtterance !== 'undefined') {
      try {
        window.speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(String(text));
        const meta = VV.LANG_META && VV.LANG_META[lang];
        u.lang = (meta && meta.bcp47) || 'fr-FR';
        u.rate = 0.72;
        window.speechSynthesis.speak(u);
        return;
      } catch (_e) {}
    }
    if (VV.tts && typeof VV.tts.speak === 'function') VV.tts.speak(text, lang);
  };

  VV.checkpointApp = {
    MAX_SENTENCE_QUESTIONS: 10,
    _quizBankCache: {},
    _seenSentenceNorms: new Set(),
    _verbFormCache: {},

    cards: [],
    allCardIds: [],
    boards: [],
    boardIdx: 0,
    selectedLeft: null,
    wrongPair: null,
    questions: [],
    qIndex: 0,
    phase: 'match', // 'match' | 'sentences' | 'done'
    chosenTiles: [],
    chosenCloze: null,
    typedMode: false,
    typedVal: '',
    answered: false,
    lastCorrect: false,
    missedMap: {},
    sentenceCorrect: 0,
    matchMistakes: 0,
    _sessionMasteredArr: [],
    _sessionMasteredSet: null,
    _sessionVocabDict: {},

    // Fallback glosses for high-frequency function words when hovered in Fill-in-the-Blank
    CORE_GLOSS: {
      fr: {
        le: 'the (m.)', la: 'the (f.)', les: 'the (pl.)', un: 'a, one (m.)', une: 'a, one (f.)', des: 'some, of the',
        du: 'of the, some', au: 'to the, at the', aux: 'to the (pl.)', de: 'of, from', '\u00e0': 'to, at, in',
        et: 'and', ou: 'or', o\u00f9: 'where', mais: 'but', donc: 'so, therefore', car: 'because', que: 'that, what', qui: 'who, which',
        je: 'I', tu: 'you (sg.)', il: 'he, it', elle: 'she, it', on: 'we, one', nous: 'we', vous: 'you (pl./formal)', ils: 'they (m.)', elles: 'they (f.)',
        me: 'me', te: 'you', se: 'oneself', lui: 'him, her', leur: 'their, to them', y: 'there', en: 'in, of it, some',
        ce: 'this, that', cet: 'this (m.)', cette: 'this (f.)', ces: 'these, those', mon: 'my (m.)', ma: 'my (f.)', mes: 'my (pl.)',
        ton: 'your (m.)', ta: 'your (f.)', tes: 'your (pl.)', son: 'his/her (m.)', sa: 'his/her (f.)', ses: 'his/her (pl.)',
        notre: 'our', votre: 'your', nos: 'our (pl.)', vos: 'your (pl.)',
        ne: 'not (part 1)', pas: 'not', plus: 'more, no longer', tr\u00e8s: 'very', bien: 'well', aussi: 'also',
        dans: 'in, inside', sur: 'on, upon', sous: 'under', avec: 'with', sans: 'without', pour: 'for', par: 'by, through',
        chez: 'at the home of', entre: 'between', vers: 'toward', ici: 'here', l\u00e0: 'there', voici: 'here is', voil\u00e0: 'there is',
        est: 'is (\u00eatre)', suis: 'am (\u00eatre)', sont: 'are (\u00eatre)', sommes: 'are (\u00eatre)', \u00eates: 'are (\u00eatre)', \u00e9tait: 'was (\u00eatre)',
        ai: 'have (avoir)', as: 'have (avoir)', a: 'has (avoir)', avons: 'have (avoir)', avez: 'have (avoir)', ont: 'have (avoir)',
        vais: 'go (aller)', va: 'goes (aller)', fait: 'does/makes (faire)', veux: 'want (vouloir)', veut: 'wants (vouloir)',
        peux: 'can (pouvoir)', peut: 'can (pouvoir)', dois: 'must (devoir)', doit: 'must (devoir)', faut: 'must (falloir)',
        tout: 'all, everything', tous: 'all (m. pl.)', toute: 'all (f.)', toutes: 'all (f. pl.)',
        aujourd: 'today', demain: 'tomorrow', hier: 'yesterday', maintenant: 'now', toujours: 'always', jamais: 'never'
      },
      de: {
        der: 'the (m.)', die: 'the (f./pl.)', das: 'the (n.)', den: 'the (acc. m.)', dem: 'the (dat.)', des: 'of the (gen.)',
        ein: 'a, an', eine: 'a, an (f.)', einen: 'a, an (acc. m.)', einem: 'a, an (dat.)', einer: 'a, an (dat. f.)',
        kein: 'no, not a', keine: 'no, not a (f./pl.)', keinen: 'no (acc. m.)',
        ich: 'I', du: 'you (sg.)', er: 'he', sie: 'she, they, you (formal)', es: 'it', wir: 'we', ihr: 'you (pl.)', man: 'one, people',
        mich: 'me (acc.)', mir: 'to me (dat.)', dich: 'you (acc.)', dir: 'to you (dat.)', sich: 'oneself', uns: 'us', euch: 'you (pl.)',
        mein: 'my', meine: 'my (f./pl.)', dein: 'your', sein: 'his', unser: 'our',
        und: 'and', oder: 'or', aber: 'but', denn: 'because', weil: 'because', dass: 'that', wenn: 'if, when', als: 'as, than, when',
        nicht: 'not', auch: 'also', sehr: 'very', noch: 'still, yet', schon: 'already', nur: 'only', immer: 'always', nie: 'never',
        in: 'in', im: 'in the', ins: 'into the', an: 'at, on', am: 'at the', auf: 'on, onto', mit: 'with', f\u00fcr: 'for',
        von: 'from, of', vom: 'from the', zu: 'to', zum: 'to the (m./n.)', zur: 'to the (f.)', bei: 'at, near', nach: 'after, to', aus: 'out of, from',
        hier: 'here', dort: 'there', da: 'there', wo: 'where', was: 'what', wer: 'who', wie: 'how', warum: 'why',
        heute: 'today', morgen: 'tomorrow', gestern: 'yesterday', jetzt: 'now', gut: 'good, well', neu: 'new',
        bin: 'am (sein)', bist: 'are (sein)', ist: 'is (sein)', sind: 'are (sein)', war: 'was (sein)', waren: 'were (sein)',
        habe: 'have (haben)', hast: 'have (haben)', hat: 'has (haben)', haben: 'have', hatte: 'had (haben)',
        kann: 'can (k\u00f6nnen)', kannst: 'can (k\u00f6nnen)', will: 'want (wollen)', muss: 'must (m\u00fcssen)', m\u00fcssen: 'must', m\u00f6chte: 'would like'
      },
      es: {
        el: 'the (m.)', la: 'the (f.)', los: 'the (m. pl.)', las: 'the (f. pl.)', un: 'a, one (m.)', una: 'a, one (f.)', unos: 'some (m.)', unas: 'some (f.)',
        al: 'to the', del: 'of the, from the', de: 'of, from', a: 'to, at', en: 'in, on, at', con: 'with', sin: 'without',
        por: 'by, through, for', para: 'for, in order to', sobre: 'on, about', entre: 'between', hacia: 'toward',
        y: 'and', e: 'and', o: 'or', pero: 'but', porque: 'because', que: 'that, which', quien: 'who', si: 'if', s\u00ed: 'yes', no: 'no, not',
        yo: 'I', t\u00fa: 'you (sg.)', \u00e9l: 'he', ella: 'she', usted: 'you (formal)', nosotros: 'we', vosotros: 'you (pl.)', ellos: 'they (m.)', ellas: 'they (f.)',
        me: 'me', te: 'you', se: 'oneself', lo: 'it, him', le: 'to him/her', nos: 'us', les: 'to them',
        mi: 'my', mis: 'my (pl.)', tu: 'your', tus: 'your (pl.)', su: 'his/her/their', sus: 'his/her/their (pl.)',
        este: 'this (m.)', esta: 'this (f.)', esto: 'this', ese: 'that (m.)', esa: 'that (f.)', eso: 'that',
        muy: 'very', m\u00e1s: 'more', menos: 'less', mucho: 'much, a lot', poco: 'little', tambi\u00e9n: 'also', ya: 'already, now',
        aqu\u00ed: 'here', all\u00ed: 'there', d\u00f3nde: 'where', donde: 'where', qu\u00e9: 'what', qui\u00e9n: 'who', c\u00f3mo: 'how', como: 'like, as',
        hoy: 'today', ma\u00f1ana: 'tomorrow', ayer: 'yesterday', ahora: 'now', siempre: 'always', nunca: 'never', pronto: 'soon',
        soy: 'am (ser)', eres: 'are (ser)', es: 'is (ser)', somos: 'are (ser)', son: 'are (ser)', era: 'was (ser)',
        estoy: 'am (estar)', est\u00e1s: 'are (estar)', est\u00e1: 'is (estar)', est\u00e1n: 'are (estar)',
        hay: 'there is/are', tengo: 'have (tener)', tiene: 'has (tener)', tenemos: 'have (tener)',
        quiero: 'want (querer)', quiere: 'wants (querer)', puedo: 'can (poder)', puedes: 'can (poder)', puede: 'can (poder)',
        voy: 'go (ir)', va: 'goes (ir)', gusta: 'pleases / like', gustan: 'please / like (pl.)', todo: 'all, everything'
      }
    },

    tokenizeSentence(s) {
      const m = String(s || '').match(/[A-Za-z0-9\u00c0-\u024f\u0152\u0153\u00df]+(?:['\u2019-][A-Za-z0-9\u00c0-\u024f\u0152\u0153\u00df]+)*/g);
      return m ? m : [];
    },

    normalizeCompare(s) {
      return this.tokenizeSentence(s).join(' ').toLowerCase().replace(/\u2019/g, "'");
    },

    shuffle(arr) {
      const a = arr.slice();
      for (let i = a.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        const t = a[i]; a[i] = a[j]; a[j] = t;
      }
      return a;
    },

    accentChars(lang) {
      if (lang === 'de') return ['\u00e4', '\u00f6', '\u00fc', '\u00df', '\u00c4', '\u00d6', '\u00dc'];
      if (lang === 'es') return ['\u00e1', '\u00e9', '\u00ed', '\u00f3', '\u00fa', '\u00f1', '\u00fc', '\u00bf', '\u00a1'];
      return ['\u00e9', '\u00e8', '\u00ea', '\u00e0', '\u00e7', '\u00f9', '\u00f4', '\u00ee', '\u0153'];
    },

    async loadQuizBank(lang) {
      const l = String(lang || 'fr').toLowerCase();
      if (this._quizBankCache[l]) return this._quizBankCache[l];
      if (typeof fetch !== 'function') return {};
      try {
        const res = await fetch(`/decks/quiz-bank-${l}.json`);
        if (res && res.ok) {
          const data = await res.json();
          this._quizBankCache[l] = (data && typeof data === 'object') ? data : {};
          return this._quizBankCache[l];
        }
      } catch (_e) {}
      this._quizBankCache[l] = {};
      return {};
    },

    getVerbBareForms(lang, word) {
      const key = `${lang}:${String(word || '').toLowerCase()}`;
      if (this._verbFormCache[key]) return this._verbFormCache[key];
      const out = new Set();
      const wl = String(word || '').trim().toLowerCase();
      if (!wl) return out;
      out.add(wl);
      const base = wl.replace(/^(?:se\s+|s'|sich\s+)/i, '');
      if (base) out.add(base);
      if (VV.verbConjugator && typeof VV.verbConjugator.getAllForms === 'function') {
        const skip = new Set([
          'je', 'tu', 'il', 'elle', 'nous', 'vous', 'ils', 'elles', 'que', 'qu', 'en', 'me', 'te', 'se', 'toi',
          'ich', 'du', 'er', 'sie', 'es', 'wir', 'ihr', 'mich', 'dich', 'sich', 'uns', 'euch',
          'yo', 't\u00fa', '\u00e9l', 'ella', 'nosotros', 'vosotros', 'ellos', 'ellas', 'ud', 'uds', 'no', 'os'
        ]);
        const forms = VV.verbConjugator.getAllForms(lang, wl) || [];
        forms.forEach((f) => {
          const clean = String(f.form || '').replace(/\([^)]*\)/g, ' ');
          const toks = clean.toLowerCase().match(/[a-z\u00e0-\u024f\u0153\u00df]+/g) || [];
          toks.forEach((t) => {
            if (t.length >= 2 && !skip.has(t)) out.add(t);
            else if (lang === 'fr' && t === 'a') out.add(t);
          });
        });
      }
      this._verbFormCache[key] = out;
      return out;
    },

    getCardSurfaceForms(card) {
      const out = new Set();
      if (!card) return out;
      const lang = String(card.lang || 'fr').toLowerCase();
      const pos = String(card.pos || '').toLowerCase();
      const w = String(card.word || '').trim().toLowerCase();
      const art = String(card.article || '').trim().toLowerCase();
      if (!w) return out;

      out.add(w);
      if (w.includes(' ')) {
        w.split(/\s+/).forEach((part) => { if (part) out.add(part); });
      }
      if (art) {
        out.add(art);
        if (art === "l'") { out.add('le'); out.add('la'); }
      }

      if (pos === 'verb') {
        this.getVerbBareForms(lang, w).forEach((vf) => out.add(vf));
      } else if (!w.includes(' ') && w.length >= 3) {
        if (lang === 'fr') {
          out.add(w + 's');
          if (pos === 'adj' || pos === 'noun') {
            out.add(w + 'e'); out.add(w + 'es');
            if (w.endsWith('al')) out.add(w.slice(0, -2) + 'aux');
            if (w.endsWith('eau') || w.endsWith('eu')) out.add(w + 'x');
            if (w.endsWith('f')) { out.add(w.slice(0, -1) + 've'); out.add(w.slice(0, -1) + 'ves'); }
            if (w.endsWith('x')) { out.add(w.slice(0, -1) + 'se'); out.add(w.slice(0, -1) + 'ses'); }
          }
        } else if (lang === 'de') {
          if (pos === 'noun' || pos === 'adj') {
            ['e', 'en', 'n', 's', 'es', 'er'].forEach((suf) => out.add(w + suf));
          }
        } else if (lang === 'es') {
          out.add(w + 's'); out.add(w + 'es');
          if (w.endsWith('o')) { out.add(w.slice(0, -1) + 'a'); out.add(w.slice(0, -1) + 'as'); }
          if (w.endsWith('z')) out.add(w.slice(0, -1) + 'ces');
        }
      }
      return out;
    },

    buildVocabAndMastered(lang, allLangCards) {
      const masteredSet = new Set();
      const masteredCards = [];
      const vocabDict = {};

      const addDict = (tok, entry) => {
        if (!tok) return;
        const k = String(tok).toLowerCase();
        if (!vocabDict[k]) vocabDict[k] = entry;
      };

      (allLangCards || []).forEach((c) => {
        const rec = typeof VV.getCardRecord === 'function' ? VV.getCardRecord(c.id) : { status: 'new' };
        const isMastered = rec && rec.status === 'mastered';
        const shortMeaning = String(c.meaning || '').split(';')[0].trim();
        const entry = {
          word: c.article ? `${c.article} ${c.word}` : c.word,
          pos: c.pos || '',
          meaning: shortMeaning
        };
        const wl = String(c.word || '').trim().toLowerCase();
        if (wl) addDict(wl, entry);

        // Expand lightweight inflections into vocabDict for Cloze hover lookup
        const pos = String(c.pos || '').toLowerCase();
        if (wl && !wl.includes(' ')) {
          if (pos === 'noun' || pos === 'adj') {
            if (lang === 'fr') {
              addDict(wl + 's', entry); addDict(wl + 'e', entry); addDict(wl + 'es', entry);
              if (wl.endsWith('al')) addDict(wl.slice(0, -2) + 'aux', entry);
            } else if (lang === 'de') {
              ['e', 'en', 'n', 's', 'es', 'er'].forEach((s) => addDict(wl + s, entry));
            } else if (lang === 'es') {
              addDict(wl + 's', entry); addDict(wl + 'es', entry);
              if (wl.endsWith('o')) { addDict(wl.slice(0, -1) + 'a', entry); addDict(wl.slice(0, -1) + 'as', entry); }
            }
          } else if (pos === 'verb' && (isMastered || c.level === 'A1' || c.level === 'A2')) {
            this.getVerbBareForms(lang, wl).forEach((vf) => addDict(vf, entry));
          }
        }

        if (isMastered) {
          masteredCards.push(c);
          this.getCardSurfaceForms(c).forEach((sf) => masteredSet.add(sf));
        }
      });

      return { masteredSet, masteredCards, vocabDict };
    },

    isTokenCovered(rawToken, lang, allowedSet) {
      const t = String(rawToken || '').trim().toLowerCase().replace(/\u2019/g, "'");
      if (!t || /^\d+$/.test(t)) return true;
      if (allowedSet.has(t)) return true;

      if (lang === 'fr') {
        // French elisions: j'ai, l'eau, d'un, c'est, n'est, s'appelle, qu'il, m'a, t'aime
        const m = t.match(/^([jldcnsmt]|qu)'(.+)$/);
        if (m) {
          const prefMap = {
            j: ['je'], l: ['le', 'la', "l'"], d: ['de'], c: ['ce', 'cela'],
            n: ['ne'], s: ['se'], m: ['me'], t: ['te'], qu: ['que', 'qui']
          };
          const prefOk = (prefMap[m[1]] || []).some((p) => allowedSet.has(p));
          const restOk = this.isTokenCovered(m[2], lang, allowedSet);
          if (prefOk && restOk) return true;
        }
        // Standard French preposition+article contractions
        if (t === 'du' && allowedSet.has('de') && allowedSet.has('le')) return true;
        if (t === 'au' && allowedSet.has('\u00e0') && allowedSet.has('le')) return true;
        if (t === 'aux' && allowedSet.has('\u00e0') && allowedSet.has('les')) return true;
        if (t === 'des' && allowedSet.has('de') && allowedSet.has('les')) return true;
      } else if (lang === 'de') {
        const deContr = {
          im: ['in', 'dem'], am: ['an', 'dem'], zum: ['zu', 'dem'], zur: ['zu', 'der'],
          ins: ['in', 'das'], ans: ['an', 'das'], vom: ['von', 'dem'], beim: ['bei', 'dem']
        };
        if (deContr[t] && deContr[t].every((p) => allowedSet.has(p))) return true;
      } else if (lang === 'es') {
        if (t === 'al' && allowedSet.has('a') && allowedSet.has('el')) return true;
        if (t === 'del' && allowedSet.has('de') && allowedSet.has('el')) return true;
      }

      // Hyphenated compound (e.g., peut-être, aujourd'hui, est-ce)
      if (t.includes('-')) {
        const parts = t.split('-').filter(Boolean);
        if (parts.length > 1 && parts.every((p) => this.isTokenCovered(p, lang, allowedSet))) return true;
      }
      return false;
    },

    getUnknownTokens(sentence, lang, masteredSet, targetCard) {
      const allowed = new Set(masteredSet || []);
      if (targetCard) {
        this.getCardSurfaceForms(targetCard).forEach((sf) => allowed.add(sf));
      }
      const toks = this.tokenizeSentence(sentence);
      const unknowns = [];
      toks.forEach((tok) => {
        if (!this.isTokenCovered(tok, lang, allowed)) unknowns.push(tok);
      });
      return unknowns;
    },

    lookupWordGloss(rawToken, lang, vocabDict) {
      const t = String(rawToken || '').trim().toLowerCase().replace(/\u2019/g, "'");
      if (!t || /^\d+$/.test(t)) return null;
      const core = (this.CORE_GLOSS && this.CORE_GLOSS[lang]) || {};

      const tryOne = (key) => {
        if (vocabDict && vocabDict[key] && vocabDict[key].meaning) {
          const e = vocabDict[key];
          return { head: e.word || key, pos: e.pos || '', meaning: e.meaning };
        }
        if (core[key]) {
          return { head: key, pos: '', meaning: core[key] };
        }
        return null;
      };

      let hit = tryOne(t);
      if (hit) return hit;

      // French elisions (e.g. l'homme -> look up homme; j'ai -> look up ai)
      if (lang === 'fr' && t.includes("'")) {
        const parts = t.split("'");
        const root = parts[parts.length - 1];
        const rootHit = tryOne(root);
        if (rootHit) return rootHit;
      }

      // Strip basic plural/feminine suffix fallback
      if (t.length >= 4 && t.endsWith('s')) {
        hit = tryOne(t.slice(0, -1));
        if (hit) return hit;
      }
      if (t.length >= 5 && t.endsWith('es')) {
        hit = tryOne(t.slice(0, -2));
        if (hit) return hit;
      }
      return null;
    },

    findTargetHitInSentence(sentence, card) {
      const wlRaw = String((card && card.word) || '').trim();
      if (wlRaw && wlRaw.includes(' ')) {
        const esc = wlRaw.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        const re = new RegExp(`(^|[^A-Za-z\\u00c0-\\u024f\\u0152\\u0153\\u00df])(${esc})(?=$|[^A-Za-z\\u00c0-\\u024f\\u0152\\u0153\\u00df])`, 'i');
        const m = re.exec(String(sentence || ''));
        if (m && m[2]) return m[2];
      }
      const forms = this.getCardSurfaceForms(card);
      // Exclude noun article from word-target matching so e.g. 'le moteur' never blanks 'le' when testing 'moteur'
      if (card && String(card.pos || '').toLowerCase() === 'noun' && card.article) {
        const artLow = String(card.article).trim().toLowerCase();
        forms.delete(artLow);
        if (artLow === "l'") { forms.delete('le'); forms.delete('la'); }
      }
      const toks = this.tokenizeSentence(sentence);
      for (const tok of toks) {
        const tl = tok.toLowerCase().replace(/\u2019/g, "'");
        if (forms.has(tl)) return tok;
        const ap = tl.indexOf("'");
        if (ap > 0 && forms.has(tl.slice(ap + 1))) return tok.slice(ap + 1);
      }
      // Fallback: stem match for >=5 letter words
      const wl = String((card && card.word) || '').trim().toLowerCase();
      if (wl.length >= 5 && !wl.includes(' ')) {
        const stem = wl.slice(0, Math.max(4, wl.length - 2));
        const hit = toks.find((t) => t.toLowerCase().startsWith(stem));
        if (hit) return hit;
      }
      return null;
    },

    replaceWholeWordOnce(sentence, hit) {
      const raw = String(sentence || '');
      const target = String(hit || '');
      if (!raw || !target) return '';
      const isLetter = (ch) => /[A-Za-z\u00c0-\u024f\u0152\u0153\u00df]/.test(ch || '');
      const esc = target.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      const re = new RegExp(esc, 'gi');
      let m;
      while ((m = re.exec(raw)) !== null) {
        const s = m.index;
        const e = s + m[0].length;
        if (!isLetter(raw[s - 1]) && !isLetter(raw[e])) {
          return raw.slice(0, s) + '_______' + raw.slice(e);
        }
      }
      return '';
    },

    extractCleanGloss(card) {
      const raw = String((card && card.meaning) || '').split(/[;,]/)[0].trim();
      if (!raw || /[()\/]/.test(raw)) return '';
      const pos = String((card && card.pos) || '').toLowerCase();
      let g = raw;
      if (pos === 'verb') g = g.replace(/^to\s+/i, '').trim();
      if (pos === 'noun') g = g.replace(/^(?:a|an|the)\s+/i, '').trim();
      const words = g.split(/\s+/).filter(Boolean);
      if (words.length < 1 || words.length > 2) return '';
      if (!/^[a-zA-Z][a-zA-Z -]{1,22}$/.test(g)) return '';
      const blocked = new Set(['be', 'have', 'do', 'can', 'must', 'will', 'shall', 'may', 'might', 'should', 'would', 'forms', 'used', 'auxiliary', 'oneself', 'something', 'someone']);
      if (blocked.has(g.toLowerCase())) return '';
      return g.toLowerCase();
    },

    getProceduralTemplates(card) {
      const lang = String((card && card.lang) || 'fr').toLowerCase();
      const word = String((card && card.word) || '').trim();
      const pos = String((card && card.pos) || '').toLowerCase();
      const gender = String((card && card.gender) || '').toLowerCase();
      const art = String((card && card.article) || '').trim();
      const gloss = this.extractCleanGloss(card);
      if (!word || word.includes(' ') || !gloss) return [];

      if (lang === 'fr') {
        if (pos === 'noun' && art) {
          const isPl = (gender === 'pl' || art === 'les');
          const np = art === "l'" ? `l'${word}` : `${art} ${word}`;
          const deNp = art === 'le' ? `du ${word}` : (art === 'la' ? `de la ${word}` : (art === 'les' ? `des ${word}` : `de l'${word}`));
          const capNp = np.charAt(0).toUpperCase() + np.slice(1);
          return [
            [`C'est ${np}.`, `It is the ${gloss}.`],
            [`Voici ${np}.`, `Here ${isPl ? 'are' : 'is'} the ${gloss}.`],
            [`J'ai ${np}.`, `I have the ${gloss}.`],
            [`Il a ${np}.`, `He has the ${gloss}.`],
            [`Elle a ${np}.`, `She has the ${gloss}.`],
            [`Je vois ${np}.`, `I see the ${gloss}.`],
            [`Tu vois ${np} ?`, `Do you see the ${gloss}?`],
            [`O\u00f9 ${isPl ? 'sont' : 'est'} ${np} ?`, `Where ${isPl ? 'are' : 'is'} the ${gloss}?`],
            [`${capNp} ${isPl ? 'sont' : 'est'} ici.`, `The ${gloss} ${isPl ? 'are' : 'is'} here.`],
            [`J'aime ${np}.`, `I like the ${gloss}.`],
            [`Je parle ${deNp}.`, `I am talking about the ${gloss}.`],
            [`Nous cherchons ${np}.`, `We are looking for the ${gloss}.`]
          ];
        }
        if (pos === 'verb') {
          const isRefl = word.startsWith('se ') || word.startsWith("s'");
          return isRefl
            ? [
                [`On doit ${word}.`, `We must ${gloss}.`],
                [`Il faut ${word}.`, `We have to ${gloss}.`],
                [`Elle veut ${word}.`, `She wants to ${gloss}.`]
              ]
            : [
                [`Je veux ${word}.`, `I want to ${gloss}.`],
                [`Je peux ${word}.`, `I can ${gloss}.`],
                [`Je vais ${word}.`, `I am going to ${gloss}.`],
                [`Je dois ${word}.`, `I must ${gloss}.`],
                [`Il veut ${word}.`, `He wants to ${gloss}.`],
                [`Tu peux ${word} ?`, `Can you ${gloss}?`],
                [`On peut ${word}.`, `We can ${gloss}.`],
                [`Nous devons ${word}.`, `We must ${gloss}.`],
                [`Je veux ${word} ici.`, `I want to ${gloss} here.`],
                [`Je vais ${word} demain.`, `I am going to ${gloss} tomorrow.`]
              ];
        }
        if (pos === 'adj') {
          return [
            [`C'est ${word}.`, `It is ${gloss}.`],
            [`C'est tr\u00e8s ${word}.`, `It is very ${gloss}.`],
            [`Il est ${word}.`, `He is ${gloss}.`],
            [`Elle est ${word}.`, `She is ${gloss}.`],
            [`Tout est ${word}.`, `Everything is ${gloss}.`],
            [`C'est assez ${word}.`, `It is quite ${gloss}.`]
          ];
        }
        if (pos === 'adv') {
          return [
            [`Il parle ${word}.`, `He speaks ${gloss}.`],
            [`Il travaille ${word}.`, `He works ${gloss}.`],
            [`Nous parlons ${word}.`, `We speak ${gloss}.`],
            [`C'est ${word} bon.`, `It is ${gloss} good.`]
          ];
        }
      } else if (lang === 'de') {
        if (pos === 'noun' && art && ['der', 'die', 'das'].includes(art.toLowerCase())) {
          const isPl = (gender === 'pl');
          const artLow = art.toLowerCase();
          const artCap = artLow.charAt(0).toUpperCase() + artLow.slice(1);
          return [
            [`Das ${isPl ? 'sind' : 'ist'} ${artLow} ${word}.`, `That ${isPl ? 'are' : 'is'} the ${gloss}.`],
            [`Hier ${isPl ? 'sind' : 'ist'} ${artLow} ${word}.`, `Here ${isPl ? 'are' : 'is'} the ${gloss}.`],
            [`Wo ${isPl ? 'sind' : 'ist'} ${artLow} ${word}?`, `Where ${isPl ? 'are' : 'is'} the ${gloss}?`],
            [`Dort ${isPl ? 'sind' : 'ist'} ${artLow} ${word}.`, `There ${isPl ? 'are' : 'is'} the ${gloss}.`],
            [`${artCap} ${word} ${isPl ? 'sind' : 'ist'} hier.`, `The ${gloss} ${isPl ? 'are' : 'is'} here.`],
            [`${artCap} ${word} ${isPl ? 'sind' : 'ist'} gut.`, `The ${gloss} ${isPl ? 'are' : 'is'} good.`],
            [`${artCap} ${word} ${isPl ? 'sind' : 'ist'} neu.`, `The ${gloss} ${isPl ? 'are' : 'is'} new.`]
          ];
        }
        if (pos === 'verb') {
          const isRefl = word.startsWith('sich ');
          return isRefl
            ? [
                [`Man muss ${word}.`, `One must ${gloss}.`],
                [`Er will ${word}.`, `He wants to ${gloss}.`],
                [`Sie kann ${word}.`, `She can ${gloss}.`]
              ]
            : [
                [`Ich will ${word}.`, `I want to ${gloss}.`],
                [`Ich kann ${word}.`, `I can ${gloss}.`],
                [`Ich muss ${word}.`, `I must ${gloss}.`],
                [`Er will ${word}.`, `He wants to ${gloss}.`],
                [`Sie kann ${word}.`, `She can ${gloss}.`],
                [`Wir m\u00fcssen ${word}.`, `We must ${gloss}.`],
                [`Kannst du ${word}?`, `Can you ${gloss}?`],
                [`Ich m\u00f6chte ${word}.`, `I would like to ${gloss}.`]
              ];
        }
        if (pos === 'adj') {
          return [
            [`Das ist ${word}.`, `That is ${gloss}.`],
            [`Das ist sehr ${word}.`, `That is very ${gloss}.`],
            [`Es ist ${word}.`, `It is ${gloss}.`],
            [`Er ist ${word}.`, `He is ${gloss}.`],
            [`Sie ist ${word}.`, `She is ${gloss}.`],
            [`Alles ist ${word}.`, `Everything is ${gloss}.`]
          ];
        }
        if (pos === 'adv') {
          return [
            [`Er arbeitet ${word}.`, `He works ${gloss}.`],
            [`Wir sprechen ${word}.`, `We speak ${gloss}.`],
            [`Das ist ${word} gut.`, `That is ${gloss} good.`]
          ];
        }
      } else if (lang === 'es') {
        if (pos === 'noun' && art && ['el', 'la', 'los', 'las'].includes(art.toLowerCase())) {
          const isPl = (gender === 'pl' || art.toLowerCase() === 'los' || art.toLowerCase() === 'las');
          const np = `${art.toLowerCase()} ${word}`;
          return [
            [`${isPl ? 'Son' : 'Es'} ${np}.`, `It is the ${gloss}.`],
            [`Aqu\u00ed ${isPl ? 'est\u00e1n' : 'est\u00e1'} ${np}.`, `Here ${isPl ? 'are' : 'is'} the ${gloss}.`],
            [`\u00bfD\u00f3nde ${isPl ? 'est\u00e1n' : 'est\u00e1'} ${np}?`, `Where ${isPl ? 'are' : 'is'} the ${gloss}?`],
            [`Tengo ${np}.`, `I have the ${gloss}.`],
            [`Veo ${np}.`, `I see the ${gloss}.`],
            [`Quiero ${np}.`, `I want the ${gloss}.`],
            [`Necesito ${np}.`, `I need the ${gloss}.`],
            [`Me ${isPl ? 'gustan' : 'gusta'} ${np}.`, `I like the ${gloss}.`]
          ];
        }
        if (pos === 'verb') {
          const isRefl = word.endsWith('se') && word.length >= 5;
          return isRefl
            ? [
                [`Hay que ${word}.`, `One must ${gloss}.`],
                [`Hay que ${word} ahora.`, `One must ${gloss} now.`]
              ]
            : [
                [`Quiero ${word}.`, `I want to ${gloss}.`],
                [`Puedo ${word}.`, `I can ${gloss}.`],
                [`Voy a ${word}.`, `I am going to ${gloss}.`],
                [`Tengo que ${word}.`, `I have to ${gloss}.`],
                [`\u00bfPuedes ${word}?`, `Can you ${gloss}?`],
                [`Ella quiere ${word}.`, `She wants to ${gloss}.`],
                [`Podemos ${word}.`, `We can ${gloss}.`]
              ];
        }
        if (pos === 'adj') {
          return [
            [`Es ${word}.`, `It is ${gloss}.`],
            [`Es muy ${word}.`, `It is very ${gloss}.`],
            [`Todo es ${word}.`, `Everything is ${gloss}.`],
            [`\u00c9l es ${word}.`, `He is ${gloss}.`],
            [`Ella es ${word}.`, `She is ${gloss}.`]
          ];
        }
        if (pos === 'adv') {
          return [
            [`\u00c9l trabaja ${word}.`, `He works ${gloss}.`],
            [`Hablamos ${word}.`, `We speak ${gloss}.`]
          ];
        }
      }
      return [];
    },

    findMasteredOnlyFreshSentence(card, quizBank, masteredSet) {
      const lang = String(card.lang || 'fr').toLowerCase();
      const exNorm = this.normalizeCompare(card.example || '');

      // Layer 1: Fresh short (3-7 word) Tatoeba sentence where EVERY supporting word is mastered
      const bankList = (quizBank && Array.isArray(quizBank[card.id])) ? quizBank[card.id] : [];
      if (bankList.length) {
        const validBank = this.shuffle(bankList).filter(([tx, en]) => {
          const n = this.normalizeCompare(tx);
          const tLen = this.tokenizeSentence(tx).length;
          const eLen = this.tokenizeSentence(en).length;
          if (n === exNorm || tLen < 3 || tLen > 7 || eLen < 3 || eLen > 9) return false;
          return this.getUnknownTokens(tx, lang, masteredSet, card).length === 0;
        });
        const unseen = validBank.find(([tx]) => !this._seenSentenceNorms.has(this.normalizeCompare(tx)));
        const hit = unseen || validBank[0];
        if (hit) {
          this._seenSentenceNorms.add(this.normalizeCompare(hit[0]));
          return { tx: hit[0], en: hit[1], source: 'fresh_bank' };
        }
      }

      // Layer 2: Procedural beginner prompt where EVERY frame word is verified mastered
      const templates = this.getProceduralTemplates(card).filter(([tx]) => {
        const n = this.normalizeCompare(tx);
        const tLen = this.tokenizeSentence(tx).length;
        if (n === exNorm || tLen < 2 || tLen > 7) return false;
        return this.getUnknownTokens(tx, lang, masteredSet, card).length === 0;
      });
      if (templates.length) {
        const shuffled = this.shuffle(templates);
        const unseen = shuffled.find(([tx]) => !this._seenSentenceNorms.has(this.normalizeCompare(tx)));
        const hit = unseen || shuffled[0];
        this._seenSentenceNorms.add(this.normalizeCompare(hit[0]));
        return { tx: hit[0], en: hit[1], source: 'generated' };
      }

      return null;
    },

    pickBestClozeCandidate(card, quizBank, masteredSet, vocabDict) {
      const lang = String(card.lang || 'fr').toLowerCase();
      const exNorm = this.normalizeCompare(card.example || '');
      const candidates = [];

      const bankList = (quizBank && Array.isArray(quizBank[card.id])) ? quizBank[card.id] : [];
      bankList.forEach(([tx, en]) => {
        if (this.normalizeCompare(tx) !== exNorm) candidates.push({ tx, en, source: 'fresh_bank', freshBonus: 20 });
      });
      this.getProceduralTemplates(card).forEach(([tx, en]) => {
        if (this.normalizeCompare(tx) !== exNorm) candidates.push({ tx, en, source: 'generated', freshBonus: 15 });
      });
      if (card.example && card.exampleEn) {
        candidates.push({ tx: card.example, en: card.exampleEn, source: 'card_cloze', freshBonus: 0 });
      }

      const wantArticleTrap = (() => {
        if (String((card && card.pos) || '').toLowerCase() !== 'noun') return false;
        const gateEntry = (VV.state && VV.state.errorLogGate && VV.state.errorLogGate[card.id]) || null;
        const seedStr = `${card.id}:${Number((gateEntry && gateEntry.failCount) || 0)}`;
        let h = 2166136261;
        for (let i = 0; i < seedStr.length; i++) { h ^= seedStr.charCodeAt(i); h = Math.imul(h, 16777619); }
        return (Math.abs(h) % 100) < 42;
      })();
      let best = null;
      candidates.forEach((cand) => {
        let clozeSentence = '';
        let clozeAnswer = '';
        let forcedObjective = '';

        if (wantArticleTrap && VV.clozeTraps && typeof VV.clozeTraps.findArticleBlankForNoun === 'function') {
          const artBlank = VV.clozeTraps.findArticleBlankForNoun(cand.tx, card);
          if (artBlank) {
            clozeSentence = artBlank.clozeSentence;
            clozeAnswer = artBlank.clozeAnswer;
            forcedObjective = artBlank.objective;
          }
        }

        if (!clozeSentence) {
          const hit = this.findTargetHitInSentence(cand.tx, card);
          if (!hit) return;
          clozeSentence = this.replaceWholeWordOnce(cand.tx, hit);
          if (!clozeSentence) return;
          clozeAnswer = hit;
        }

        const toks = this.tokenizeSentence(cand.tx);
        const unknowns = this.getUnknownTokens(cand.tx, lang, masteredSet, card);
        let unglossable = 0;
        unknowns.forEach((u) => {
          if (!this.lookupWordGloss(u, lang, vocabDict)) unglossable += 1;
        });

        // Strongly prefer short sentences with fewest unknown & 0 unglossable words
        const score = cand.freshBonus - unknowns.length * 14 - unglossable * 30 - Math.max(0, toks.length - 7) * 5;
        if (!best || score > best.score) {
          best = {
            score,
            tx: cand.tx,
            en: cand.en,
            source: cand.source,
            clozeSentence,
            clozeAnswer,
            forcedObjective
          };
        }
      });

      return best;
    },

    renderClozeWithTooltips(clozeSentence, lang, masteredSet, vocabDict, hideArticleForWord) {
      const raw = String(clozeSentence || '');
      const segs = raw.split(/(_______|[A-Za-z\u00c0-\u024f\u0152\u0153\u00df]+(?:['\u2019][A-Za-z\u00c0-\u024f\u0152\u0153\u00df]+)*)/g);
      const wordIndices = [];
      segs.forEach((seg, idx) => {
        if (seg && seg !== '_______' && /[A-Za-z\u00c0-\u024f\u0152\u0153\u00df]/.test(seg)) wordIndices.push(idx);
      });
      const totalWords = wordIndices.length;
      let wordRank = 0;
      let tooltipCount = 0;

      const html = segs.map((seg) => {
        if (!seg) return '';
        if (seg === '_______') {
          return '<span class="inline-block px-2.5 mx-0.5 rounded-md border-b-2 border-amber-500 bg-amber-500/15 text-amber-500 font-mono text-base align-baseline">_____</span>';
        }
        if (!/[A-Za-z\u00c0-\u024f\u0152\u0153\u00df]/.test(seg)) {
          return VV.escapeHtml(seg);
        }
        wordRank += 1;
        if (masteredSet && this.isTokenCovered(seg, lang, masteredSet)) {
          return VV.escapeHtml(seg);
        }
        const g = this.lookupWordGloss(seg, lang, vocabDict);
        if (!g || !g.meaning) {
          return VV.escapeHtml(seg);
        }
        tooltipCount += 1;
        const alignCls = wordRank <= 2 ? ' vv-gloss-left' : (wordRank >= totalWords - 1 ? ' vv-gloss-right' : '');
        let dispHead = g.head;
        if (hideArticleForWord && seg.toLowerCase() === String(hideArticleForWord).toLowerCase()) {
          dispHead = String(hideArticleForWord);
        }
        const headLine = g.pos ? `${dispHead} (${g.pos})` : dispHead;
        return `<span class="vv-gloss-word${alignCls}" tabindex="0"><span class="vv-gloss-tip" role="tooltip"><span class="block text-[10px] font-mono text-amber-400">${VV.escapeHtml(headLine)}</span><span>${VV.escapeHtml(g.meaning)}</span></span>${VV.escapeHtml(seg)}</span>`;
      }).join('');

      return { html, tooltipCount };
    },

    buildSession(sourceCards, sameLangPool, quizBank) {
      const lang = String((sourceCards[0] && sourceCards[0].lang) || VV.getLang() || 'fr').toLowerCase();
      const { masteredSet, masteredCards, vocabDict } = this.buildVocabAndMastered(lang, sameLangPool);
      this._sessionMasteredSet = masteredSet;
      this._sessionMasteredArr = Array.from(masteredSet);
      this._sessionVocabDict = vocabDict;

      // Round 1: Match-the-Following boards (5 pairs each; covers EVERY qualified card)
      const boards = [];
      if (sourceCards.length >= 2) {
        const shuffledCards = this.shuffle(sourceCards);
        for (let i = 0; i < shuffledCards.length; i += 5) {
          const chunk = shuffledCards.slice(i, i + 5);
          if (chunk.length === 1 && boards.length > 0) {
            const prev = boards[boards.length - 1];
            prev.left.push(chunk[0]);
            prev.right = this.shuffle(prev.left.slice());
            continue;
          }
          boards.push({
            left: this.shuffle(chunk.slice()),
            right: this.shuffle(chunk.slice()),
            matched: {}
          });
        }
      }

      // STRICT: Distractor tokens for Sentence Formation / Translation come ONLY from MASTERED cards
      const masteredTargetWords = [];
      const masteredEnTokens = [];
      this.shuffle(masteredCards).slice(0, 140).forEach((c) => {
        if (c.word && !String(c.word).includes(' ')) masteredTargetWords.push(String(c.word));
        this.tokenizeSentence(c.meaning || '').forEach((t) => {
          if (t.length >= 3) masteredEnTokens.push(t.toLowerCase());
        });
      });

      const poolSample = this.shuffle(sameLangPool).slice(0, 120);

      // Evaluate each qualified card: prefer cards that have 100%-mastered fresh sentences
      const evaluated = this.shuffle(sourceCards).map((card) => {
        const masteredFresh = this.findMasteredOnlyFreshSentence(card, quizBank, masteredSet);
        const clozeBest = this.pickBestClozeCandidate(card, quizBank, masteredSet, vocabDict);
        const prio = masteredFresh ? (masteredFresh.source === 'fresh_bank' ? 3 : 2) : (clozeBest ? 1 : 0);
        return { card, masteredFresh, clozeBest, prio };
      });
      evaluated.sort((a, b) => b.prio - a.prio);
      const selected = this.shuffle(evaluated.slice(0, Math.min(this.MAX_SENTENCE_QUESTIONS, evaluated.length)));

      const buildClozeOptions = (card, answer, forcedObjective) => {
        if (VV.clozeTraps && typeof VV.clozeTraps.buildOptions === 'function') {
          return VV.clozeTraps.buildOptions(lang, card, answer, forcedObjective, {
            masteredCards,
            sourceCards,
            poolSample
          });
        }
        return { options: [answer], objective: 'fill_blank', objectiveLabel: 'Fill in the Blank' };
      };

      const questions = [];
      selected.forEach(({ card, masteredFresh, clozeBest }, idx) => {
        // Decide question type:
        // If NO 100%-mastered sentence exists -> MUST route to cloze_context (never leak unmastered words into formation/translation!)
        let qType = 'cloze_context';
        if (masteredFresh) {
          const mod = idx % 5;
          if (mod === 4 && clozeBest) qType = 'cloze_context';
          else if (mod === 3 && this.tokenizeSentence(masteredFresh.en).length >= 3 && this.tokenizeSentence(masteredFresh.en).length <= 9) {
            qType = 'translate_en';
          } else {
            qType = 'build_target';
          }
        }

        if (qType === 'build_target' || qType === 'translate_en') {
          const tx = masteredFresh.tx;
          const en = masteredFresh.en;
          const exTokens = this.tokenizeSentence(tx);
          const enTokens = this.tokenizeSentence(en);

          // Double-check 100% mastered-word invariant before emitting
          const unk = this.getUnknownTokens(tx, lang, masteredSet, card);
          if (unk.length === 0 && exTokens.length >= 2 && exTokens.length <= 8) {
            let bank = [];
            let answerTokens = [];
            if (qType === 'build_target') {
              answerTokens = exTokens.slice();
              const used = new Set(exTokens.map((t) => t.toLowerCase()));
              const extra = [];
              const wantExtra = exTokens.length <= 5 ? 2 : 1;
              for (const dt of this.shuffle(masteredTargetWords)) {
                if (extra.length >= wantExtra) break;
                if (!used.has(dt.toLowerCase())) { used.add(dt.toLowerCase()); extra.push(dt); }
              }
              bank = this.shuffle([...exTokens, ...extra]).map((t, bi) => ({ id: bi, text: t }));
            } else {
              answerTokens = enTokens.slice();
              const used = new Set(enTokens.map((t) => t.toLowerCase()));
              const extra = [];
              const wantExtra = enTokens.length <= 6 ? 2 : 1;
              for (const dt of this.shuffle(masteredEnTokens)) {
                if (extra.length >= wantExtra) break;
                if (!used.has(dt.toLowerCase())) { used.add(dt.toLowerCase()); extra.push(dt); }
              }
              bank = this.shuffle([...enTokens, ...extra]).map((t, bi) => ({ id: bi, text: t }));
            }

            questions.push({
              cardId: card.id,
              lang: card.lang,
              rawWord: card.word,
              word: card.article ? (/['\u2019]$/.test(card.article) ? `${card.article}${card.word}` : `${card.article} ${card.word}`) : card.word,
              pos: card.pos || '',
              meaning: card.meaning || '',
              example: tx,
              exampleEn: en,
              sentenceSource: masteredFresh.source,
              masteredOnly: true,
              explanation: card.explanation || card.note || '',
              type: qType,
              bank,
              answerTokens,
              clozeSentence: '',
              clozeAnswer: '',
              clozeOptions: []
            });
            return;
          }
        }

        // Cloze fallback (unmastered words allowed ONLY here, with hover/tap meaning tooltips)
        const cz = clozeBest || {
          tx: card.example || (card.article ? (/['\u2019]$/.test(card.article) ? `${card.article}${card.word}` : `${card.article} ${card.word}`) : card.word),
          en: card.exampleEn || card.meaning || '',
          source: 'card_cloze',
          clozeSentence: '_______',
          clozeAnswer: card.word
        };
        const trapRes = buildClozeOptions(card, cz.clozeAnswer, cz.forcedObjective || '');
        questions.push({
          cardId: card.id,
          lang: card.lang,
          rawWord: card.word,
          word: card.article ? (/['\u2019]$/.test(card.article) ? `${card.article}${card.word}` : `${card.article} ${card.word}`) : card.word,
          pos: card.pos || '',
          meaning: card.meaning || '',
          example: cz.tx,
          exampleEn: cz.en,
          sentenceSource: cz.source,
          masteredOnly: false,
          explanation: card.explanation || card.note || '',
          type: 'cloze_context',
          bank: [],
          answerTokens: [],
          clozeSentence: cz.clozeSentence,
          clozeAnswer: cz.clozeAnswer,
          clozeObjective: trapRes.objective,
          clozeObjectiveLabel: trapRes.objectiveLabel,
          clozeOptions: trapRes.options
        });
      });

      return { boards, questions, allCardIds: sourceCards.map((c) => c.id) };
    },

    async start(resumeDraft) {
      if (VV.lazy && typeof VV.lazy.load === 'function') { await VV.lazy.load('verbs').catch(() => {}); }
      const activeLang = VV.getLang();
      if (resumeDraft && resumeDraft.v9g && Array.isArray(resumeDraft.questions) && resumeDraft.questions.length) {
        this.allCardIds = resumeDraft.allCardIds || resumeDraft.questions.map((q) => q.cardId);
        this.boards = resumeDraft.boards || [];
        this.boardIdx = resumeDraft.boardIdx || 0;
        this.questions = resumeDraft.questions;
        this.qIndex = resumeDraft.qIndex || 0;
        this.phase = resumeDraft.phase || (this.boards.length ? 'match' : 'sentences');
        this.missedMap = resumeDraft.missedMap || {};
        this.sentenceCorrect = resumeDraft.sentenceCorrect || 0;
        this.matchMistakes = resumeDraft.matchMistakes || 0;
        this._sessionMasteredArr = resumeDraft.masteredArr || [];
        this._sessionMasteredSet = new Set(this._sessionMasteredArr);
        this._sessionVocabDict = resumeDraft.vocabDict || {};
        this.selectedLeft = null; this.wrongPair = null;
        this.chosenTiles = []; this.chosenCloze = null; this.typedMode = false; this.typedVal = ''; this.answered = false;
        VV.openModal('modal-checkpoint');
        this.render();
        return;
      }

      const pendingIds = VV.getCheckpointIds(activeLang).slice(0, VV.CHECKPOINT_TARGET);
      if (!pendingIds.length) {
        VV.toast('No cards ready for Checkpoint yet. Rate cards Best (1x) or Good (3x) first.', 'warn');
        return;
      }

      // Load active deck, A1 & A2 (for rich Cloze tooltips), plus every level containing user's mastered or pending cards
      const decksToLoad = new Set([`${activeLang}:${VV.getLevel()}`, `${activeLang}:A1`, `${activeLang}:A2`]);
      pendingIds.forEach((id) => {
        const parts = String(id).split('-');
        if (parts.length >= 2 && VV.LANG_META[parts[0]]) decksToLoad.add(`${parts[0]}:${parts[1].toUpperCase()}`);
      });
      Object.entries((VV.state && VV.state.srs) || {}).forEach(([id, rec]) => {
        if (rec && rec.status === 'mastered') {
          const parts = String(id).split('-');
          if (parts.length >= 2 && parts[0] === activeLang && VV.LANG_META[parts[0]]) {
            decksToLoad.add(`${parts[0]}:${parts[1].toUpperCase()}`);
          }
        }
      });

      const [loaded, quizBank] = await Promise.all([
        Promise.all(Array.from(decksToLoad).map((k) => { const [l, lv] = k.split(':'); return VV.loadDeck(l, lv); })),
        this.loadQuizBank(activeLang)
      ]);
      const cardsByLang = {}; const byId = {};
      loaded.forEach((d) => d.cards.forEach((c) => {
        byId[c.id] = c;
        if (!cardsByLang[c.lang]) cardsByLang[c.lang] = [];
        cardsByLang[c.lang].push(c);
      }));

      const sourceCards = pendingIds.map((id) => byId[id]).filter(Boolean);
      if (!sourceCards.length) return VV.toast('Pending cards could not be loaded.', 'error');

      const lang = sourceCards[0].lang || activeLang;
      const built = this.buildSession(sourceCards, cardsByLang[lang] || sourceCards, quizBank);
      this.cards = sourceCards;
      this.allCardIds = built.allCardIds;
      this.boards = built.boards;
      this.questions = built.questions;
      this.boardIdx = 0;
      this.qIndex = 0;
      this.phase = this.boards.length ? 'match' : 'sentences';
      this.missedMap = {};
      this.sentenceCorrect = 0;
      this.matchMistakes = 0;
      this.selectedLeft = null; this.wrongPair = null;
      this.chosenTiles = []; this.chosenCloze = null; this.typedMode = false; this.typedVal = ''; this.answered = false;

      this.saveDraft();
      VV.openModal('modal-checkpoint');
      this.render();
    },

    saveDraft() {
      // Keep draft compact in localStorage (skip huge vocabDict, only save small slice)
      VV.saveCheckpointDraft({
        v9g: true,
        allCardIds: this.allCardIds || [],
        boards: this.boards,
        boardIdx: this.boardIdx,
        questions: this.questions,
        qIndex: this.qIndex,
        phase: this.phase,
        missedMap: this.missedMap,
        sentenceCorrect: this.sentenceCorrect,
        matchMistakes: this.matchMistakes
      });
    },

    selectMatchLeft(cardId) {
      const board = this.boards[this.boardIdx];
      if (!board || board.matched[cardId]) return;
      this.selectedLeft = cardId;
      this.wrongPair = null;
      const item = board.left.find((c) => c.id === cardId);
      if (item && VV.tts) VV.tts.speak(item.article ? `${item.article} ${item.word}` : item.word, item.lang);
      this.render();
    },

    selectMatchRight(cardId) {
      const board = this.boards[this.boardIdx];
      if (!board || !this.selectedLeft || board.matched[cardId]) return;
      if (this.selectedLeft === cardId) {
        board.matched[cardId] = true;
        this.selectedLeft = null;
        this.wrongPair = null;
        if (VV.sfx) VV.sfx.play('correct');
        const allDone = board.left.every((c) => board.matched[c.id]);
        if (allDone) {
          if (this.boardIdx + 1 < this.boards.length) {
            this.boardIdx += 1;
          } else {
            this.phase = 'sentences';
          }
        }
        this.saveDraft();
        this.render();
      } else {
        this.missedMap[this.selectedLeft] = true;
        this.matchMistakes += 1;
        this.wrongPair = { left: this.selectedLeft, right: cardId };
        if (VV.sfx) VV.sfx.play('wrong');
        this.saveDraft();
        this.render();
      }
    },

    pickTile(tileId) {
      if (this.answered) return;
      if (this.chosenTiles.includes(tileId)) return;
      this.chosenTiles.push(tileId);
      if (VV.sfx) VV.sfx.play('click');
      this.render();
    },

    removeTile(posIdx) {
      if (this.answered) return;
      this.chosenTiles.splice(posIdx, 1);
      if (VV.sfx) VV.sfx.play('click');
      this.render();
    },

    checkSentence() {
      if (this.answered) return;
      const q = this.questions[this.qIndex];
      if (!q) return;

      let ok = false;
      if (q.type === 'cloze_context') {
        if (!this.chosenCloze) return;
        ok = this.chosenCloze.toLowerCase() === q.clozeAnswer.toLowerCase();
      } else if (this.typedMode && q.type === 'build_target') {
        if (!this.typedVal.trim()) return;
        ok = this.normalizeCompare(this.typedVal) === this.normalizeCompare(q.example);
      } else {
        if (!this.chosenTiles.length) return;
        const assembled = this.chosenTiles.map((tid) => {
          const obj = q.bank.find((b) => b.id === tid);
          return obj ? obj.text : '';
        }).join(' ');
        const targetStr = q.type === 'build_target' ? q.example : q.exampleEn;
        ok = this.normalizeCompare(assembled) === this.normalizeCompare(targetStr);
      }

      this.answered = true;
      this.lastCorrect = ok;
      if (ok) {
        this.sentenceCorrect += 1;
        if (VV.sfx) VV.sfx.play('correct');
      } else {
        this.missedMap[q.cardId] = true;
        if (VV.sfx) VV.sfx.play('wrong');
      }
      this.saveDraft();
      this.render();
    },

    nextSentence() {
      this.qIndex += 1;
      this.chosenTiles = [];
      this.chosenCloze = null;
      this.typedVal = '';
      this.answered = false;
      this.lastCorrect = false;
      if (this.qIndex >= this.questions.length) {
        this.phase = 'done';
      } else {
        this.saveDraft();
      }
      this.render();
    },

    render() {
      const body = document.getElementById('modal-checkpoint-body');
      if (!body) return;

      if (this.phase === 'done') {
        const allIds = (this.allCardIds && this.allCardIds.length) ? this.allCardIds : this.questions.map((q) => q.cardId);
        const passedIds = allIds.filter((id) => !this.missedMap[id]);
        const missedIds = allIds.filter((id) => Boolean(this.missedMap[id]));
        const totalCards = allIds.length || 1;
        const totalSent = this.questions.length || 1;
        const pct = Math.round((passedIds.length / totalCards) * 100);
        const sentPct = Math.round((this.sentenceCorrect / totalSent) * 100);
        VV.finalizeCheckpoint(passedIds, missedIds);
        if (VV.sfx) VV.sfx.play(passedIds.length > 0 ? 'mastered' : 'wrong');

        body.innerHTML = `
          <div class="text-center py-4 space-y-4">
            <div class="text-[11px] font-mono uppercase tracking-widest text-amber-500">Fresh Sentence Checkpoint Complete</div>
            <div class="font-serif text-4xl font-bold ${pct >= 70 ? 'text-emerald-500' : 'text-amber-500'}">${pct}%</div>
            <div class="grid grid-cols-2 gap-2.5 text-xs max-w-sm mx-auto">
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5">
                <div class="text-slate-400 text-[10px] font-mono">MATCH BOARDS</div>
                <div class="font-bold mt-0.5">${this.boards.length} cleared (${this.matchMistakes} miss${this.matchMistakes === 1 ? '' : 'es'})</div>
              </div>
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5">
                <div class="text-slate-400 text-[10px] font-mono">SENTENCES</div>
                <div class="font-bold mt-0.5">${this.sentenceCorrect}/${totalSent} (${sentPct}%)</div>
              </div>
            </div>
            <div class="text-sm font-semibold">
              <span class="text-emerald-500">${passedIds.length} verified → Mastered</span>
              ${missedIds.length ? ` · <span class="text-rose-500">${missedIds.length} missed → 2x Recovery</span>` : ''}
            </div>
            <p class="text-xs text-slate-500 dark:text-slate-400">As your mastered vocabulary grows, more 100%-mastered sentence formation prompts unlock automatically.</p>
            <button type="button" id="cp-btn-done" class="px-5 py-2.5 rounded-xl text-xs font-bold bg-amber-500 text-slate-950">Continue Studying</button>
          </div>`;
        const done = document.getElementById('cp-btn-done');
        if (done) done.onclick = () => { VV.closeModal('modal-checkpoint'); if (VV.currentView === 'flashcards') VV.flashcardsApp.open(); else if (VV.currentView === 'home') VV.renderHome(); };
        return;
      }

      if (this.phase === 'match' && this.boards[this.boardIdx]) {
        const board = this.boards[this.boardIdx];
        const matchedCount = Object.keys(board.matched).length;
        const leftHtml = board.left.map((c) => {
          const done = Boolean(board.matched[c.id]);
          const sel = this.selectedLeft === c.id;
          const bad = this.wrongPair && this.wrongPair.left === c.id;
          let cls = 'bg-slate-50 dark:bg-slate-900/70 hover:border-amber-500';
          if (done) cls = 'border-emerald-500/50 bg-emerald-500/15 text-emerald-500 opacity-60';
          else if (bad) cls = 'border-rose-500 bg-rose-500/15 text-rose-400';
          else if (sel) cls = 'border-amber-500 bg-amber-500/15 text-amber-500 font-bold ring-1 ring-amber-500';
          const lbl = c.article ? `${c.article} ${c.word}` : c.word;
          return `<button type="button" data-match-left="${VV.escapeHtml(c.id)}" ${done ? 'disabled' : ''} class="vv-match-item w-full ${cls}">${VV.escapeHtml(lbl)}</button>`;
        }).join('');

        const rightHtml = board.right.map((c) => {
          const done = Boolean(board.matched[c.id]);
          const bad = this.wrongPair && this.wrongPair.right === c.id;
          let cls = 'bg-slate-50 dark:bg-slate-900/70 hover:border-indigo-500';
          if (done) cls = 'border-emerald-500/50 bg-emerald-500/15 text-emerald-500 opacity-60';
          else if (bad) cls = 'border-rose-500 bg-rose-500/15 text-rose-400';
          return `<button type="button" data-match-right="${VV.escapeHtml(c.id)}" ${done ? 'disabled' : ''} class="vv-match-item w-full ${cls}">${VV.escapeHtml(c.meaning)}</button>`;
        }).join('');

        body.innerHTML = `
          <div class="space-y-3.5">
            <div class="flex items-center justify-between text-xs font-mono text-slate-400">
              <span class="text-amber-500 font-bold">Round 1 · Match Board ${this.boardIdx + 1}/${this.boards.length}</span>
              <span>${matchedCount}/${board.left.length} paired</span>
            </div>
            <p class="text-xs text-slate-500 dark:text-slate-400">Pair all qualified words first (tap left for audio), then complete ${this.questions.length} short sentences.</p>
            <div class="grid grid-cols-2 gap-2.5">
              <div class="space-y-2">${leftHtml}</div>
              <div class="space-y-2">${rightHtml}</div>
            </div>
          </div>`;

        document.querySelectorAll('[data-match-left]').forEach((b) => { b.onclick = () => this.selectMatchLeft(b.dataset.matchLeft); });
        document.querySelectorAll('[data-match-right]').forEach((b) => { b.onclick = () => this.selectMatchRight(b.dataset.matchRight); });
        return;
      }

      const q = this.questions[this.qIndex];
      if (!q) { this.phase = 'done'; return this.render(); }

      const modeLabel = {
        build_target: 'Build Short Sentence',
        translate_en: 'Translate to English',
        cloze_context: 'Fill in the Blank'
      }[q.type] || 'Sentence Practice';

      const masteredTag = q.masteredOnly
        ? '<span class="px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-500 font-mono text-[9px] uppercase">100% Mastered Words</span>'
        : '';

      let promptBlock = '';
      let inputBlock = '';

      if (q.type === 'build_target') {
        const langName = (VV.LANG_META[q.lang] && VV.LANG_META[q.lang].name) || 'Target';
        promptBlock = `
          <div class="rounded-xl bg-slate-50 dark:bg-slate-950/75 border border-slate-200 dark:border-slate-800 p-4 space-y-2">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="flex flex-wrap items-center gap-1.5">
                <span class="text-[10px] font-mono uppercase tracking-wider text-amber-500 font-bold">Translate into ${VV.escapeHtml(langName)}</span>
                ${masteredTag}
              </div>
              <button type="button" id="cp-btn-toggle-type" class="px-2 py-1 rounded-md text-[10px] font-mono border border-slate-300 dark:border-slate-700 hover:border-amber-500">${this.typedMode ? 'Use Word Bank' : 'Type Answer'}</button>
            </div>
            <p class="font-serif text-lg sm:text-xl font-bold leading-snug">${VV.escapeHtml(q.exampleEn)}</p>
            <div class="text-[11px] font-mono text-slate-400">Target word: <span class="text-indigo-400 font-semibold">${VV.escapeHtml(q.word)}</span> (${VV.escapeHtml(q.pos)})</div>
          </div>`;

        if (this.typedMode) {
          const accBtns = this.accentChars(q.lang).map((ch) =>
            `<button type="button" data-cp-accent="${VV.escapeHtml(ch)}" class="px-2.5 py-1 rounded-lg text-xs font-mono border border-slate-300 dark:border-slate-700 hover:border-amber-500">${VV.escapeHtml(ch)}</button>`
          ).join('');
          inputBlock = `
            <div class="space-y-2">
              <input id="cp-type-input" type="text" value="${VV.escapeHtml(this.typedVal)}" ${this.answered ? 'disabled' : ''} placeholder="Type the ${VV.escapeHtml(langName)} sentence..." class="w-full px-3.5 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700 text-sm" />
              <div class="flex flex-wrap gap-1.5">${accBtns}</div>
            </div>`;
        } else {
          const trayHtml = this.chosenTiles.length
            ? this.chosenTiles.map((tid, i) => {
                const tok = q.bank.find((b) => b.id === tid);
                return `<button type="button" data-cp-rm="${i}" ${this.answered ? 'disabled' : ''} class="vv-tile bg-amber-500/15 border-amber-500/50 text-amber-600 dark:text-amber-300">${VV.escapeHtml(tok ? tok.text : '')}</button>`;
              }).join('')
            : '<span class="text-xs text-slate-400 italic py-1.5">Tap words below in order...</span>';

          const bankHtml = q.bank.map((b) => {
            const used = this.chosenTiles.includes(b.id);
            const cls = used
              ? 'opacity-25 pointer-events-none bg-slate-200 dark:bg-slate-800'
              : 'bg-white dark:bg-slate-900 hover:border-amber-500 text-slate-800 dark:text-slate-100';
            return `<button type="button" data-cp-tile="${b.id}" ${this.answered || used ? 'disabled' : ''} class="vv-tile ${cls}">${VV.escapeHtml(b.text)}</button>`;
          }).join('');

          inputBlock = `
            <div class="space-y-3">
              <div class="min-h-[54px] p-2.5 rounded-xl border-2 border-dashed border-slate-300 dark:border-slate-700 bg-slate-50/60 dark:bg-slate-950/50 flex flex-wrap gap-1.5 items-center">${trayHtml}</div>
              <div class="flex flex-wrap gap-1.5">${bankHtml}</div>
            </div>`;
        }
      } else if (q.type === 'translate_en') {
        promptBlock = `
          <div class="rounded-xl bg-slate-50 dark:bg-slate-950/75 border border-slate-200 dark:border-slate-800 p-4 space-y-2.5">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="flex flex-wrap items-center gap-1.5">
                <span class="text-[10px] font-mono uppercase tracking-wider text-indigo-400 font-bold">Translate to English</span>
                ${masteredTag}
              </div>
              <div class="flex items-center gap-1.5">
                <button type="button" id="cp-btn-play-ex" class="px-2.5 py-1 rounded-lg text-[11px] font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500">Audio</button>
                <button type="button" id="cp-btn-play-slow" class="px-2.5 py-1 rounded-lg text-[11px] font-mono border border-slate-300 dark:border-slate-700 hover:border-indigo-500">0.75x</button>
              </div>
            </div>
            <p class="font-serif text-lg sm:text-xl font-bold leading-snug">${VV.highlightWordInExample(q.example, q.rawWord)}</p>
          </div>`;

        const trayHtml = this.chosenTiles.length
          ? this.chosenTiles.map((tid, i) => {
              const tok = q.bank.find((b) => b.id === tid);
              return `<button type="button" data-cp-rm="${i}" ${this.answered ? 'disabled' : ''} class="vv-tile bg-indigo-500/15 border-indigo-500/50 text-indigo-600 dark:text-indigo-300">${VV.escapeHtml(tok ? tok.text : '')}</button>`;
            }).join('')
          : '<span class="text-xs text-slate-400 italic py-1.5">Tap English words below in order...</span>';

        const bankHtml = q.bank.map((b) => {
          const used = this.chosenTiles.includes(b.id);
          const cls = used
            ? 'opacity-25 pointer-events-none bg-slate-200 dark:bg-slate-800'
            : 'bg-white dark:bg-slate-900 hover:border-indigo-500 text-slate-800 dark:text-slate-100';
          return `<button type="button" data-cp-tile="${b.id}" ${this.answered || used ? 'disabled' : ''} class="vv-tile ${cls}">${VV.escapeHtml(b.text)}</button>`;
        }).join('');

        inputBlock = `
          <div class="space-y-3">
            <div class="min-h-[54px] p-2.5 rounded-xl border-2 border-dashed border-slate-300 dark:border-slate-700 bg-slate-50/60 dark:bg-slate-950/50 flex flex-wrap gap-1.5 items-center">${trayHtml}</div>
            <div class="flex flex-wrap gap-1.5">${bankHtml}</div>
          </div>`;
      } else {
        // Fill in the Blank (cloze_context) — ONLY exercise where unmastered words may appear with hover/tap meaning tooltips
        const clozeRendered = this.renderClozeWithTooltips(
          q.clozeSentence,
          q.lang,
          this._sessionMasteredSet,
          this._sessionVocabDict,
          q.clozeObjective === 'article_gender' ? q.rawWord : ''
        );
        const objTitle = q.clozeObjectiveLabel || 'Fill in the Blank';
        promptBlock = `
          <div class="rounded-xl bg-slate-50 dark:bg-slate-950/75 border border-slate-200 dark:border-slate-800 p-4 space-y-2 overflow-visible">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span class="text-[10px] font-mono uppercase tracking-wider text-emerald-500 font-bold">${VV.escapeHtml(objTitle)}</span>
              ${clozeRendered.tooltipCount > 0 ? '<span class="text-[10px] font-mono text-amber-500/90">Hover/tap dotted words for meanings</span>' : ''}
            </div>
            <p class="font-serif text-lg sm:text-xl font-bold leading-relaxed">${clozeRendered.html}</p>
            <p class="text-xs italic text-slate-500 dark:text-slate-400">${VV.escapeHtml(q.exampleEn)}</p>
          </div>`;

        inputBlock = `<div class="grid grid-cols-2 gap-2">${q.clozeOptions.map((opt) => {
          let cls = 'border-slate-200 dark:border-slate-700 hover:border-amber-500';
          if (this.answered) {
            if (opt.toLowerCase() === q.clozeAnswer.toLowerCase()) cls = 'border-emerald-500 bg-emerald-500/15 text-emerald-500 font-bold';
            else if (opt === this.chosenCloze) cls = 'border-rose-500 bg-rose-500/15 text-rose-500';
            else cls = 'opacity-45 border-slate-200 dark:border-slate-800';
          } else if (opt === this.chosenCloze) {
            cls = 'border-amber-500 bg-amber-500/15 text-amber-500 font-bold';
          }
          return `<button type="button" data-cp-cloze="${VV.escapeHtml(opt)}" ${this.answered ? 'disabled' : ''} class="p-3 rounded-xl border text-center text-sm font-semibold transition ${cls}">${VV.escapeHtml(opt)}</button>`;
        }).join('')}</div>`;
      }

      const canCheck = (q.type === 'cloze_context' && Boolean(this.chosenCloze)) ||
        (this.typedMode && q.type === 'build_target' && Boolean(this.typedVal.trim())) ||
        (!this.typedMode && this.chosenTiles.length > 0);

      const feedbackBlock = this.answered
        ? `<div class="rounded-xl border ${this.lastCorrect ? 'border-emerald-500/40 bg-emerald-500/10' : 'border-rose-500/40 bg-rose-500/10'} p-3.5 space-y-1.5 text-xs">
             <div class="font-bold ${this.lastCorrect ? 'text-emerald-500' : 'text-rose-500'}">${this.lastCorrect ? 'Correct!' : 'Not quite \u2014 queued for 2x Recovery'}</div>
             <p class="font-medium text-slate-800 dark:text-slate-100">${VV.highlightWordInExample(q.example, q.rawWord)}</p>
             <p class="italic text-slate-500 dark:text-slate-400">${VV.escapeHtml(q.exampleEn)}</p>
             ${q.explanation ? `<p class="text-[11px] text-amber-600 dark:text-amber-300 pt-1 border-t border-slate-200/60 dark:border-slate-800">${VV.escapeHtml(q.explanation)}</p>` : ''}
           </div>`
        : '';

      body.innerHTML = `
        <div class="space-y-3.5">
          <div class="flex items-center justify-between text-xs font-mono text-slate-400">
            <span class="text-amber-500 font-bold">Round 2 · Sentence ${this.qIndex + 1}/${this.questions.length}</span>
            <span>${VV.escapeHtml(modeLabel)}</span>
          </div>
          ${promptBlock}
          ${inputBlock}
          ${feedbackBlock}
          <div class="flex items-center justify-between gap-2 pt-1">
            ${!this.answered
              ? `<button type="button" id="cp-btn-clear" class="px-3 py-2 rounded-xl text-xs border border-slate-300 dark:border-slate-700">Clear</button>
                 <button type="button" id="cp-btn-check" ${canCheck ? '' : 'disabled'} class="px-5 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 disabled:opacity-40">Check Answer</button>`
              : `<button type="button" id="cp-btn-speak-fb" class="px-3 py-2 rounded-xl text-xs border border-slate-300 dark:border-slate-700">Play Audio</button>
                 <button type="button" id="cp-btn-next" class="px-5 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white">${this.qIndex + 1 >= this.questions.length ? 'Finish Checkpoint' : 'Next Sentence \u2192'}</button>`}
          </div>
        </div>`;

      document.querySelectorAll('[data-cp-tile]').forEach((b) => { b.onclick = () => this.pickTile(Number(b.dataset.cpTile)); });
      document.querySelectorAll('[data-cp-rm]').forEach((b) => { b.onclick = () => this.removeTile(Number(b.dataset.cpRm)); });
      document.querySelectorAll('[data-cp-cloze]').forEach((b) => { b.onclick = () => { this.chosenCloze = b.dataset.cpCloze; this.render(); }; });

      const tgl = document.getElementById('cp-btn-toggle-type');
      if (tgl) tgl.onclick = () => { this.typedMode = !this.typedMode; this.render(); };
      const inp = document.getElementById('cp-type-input');
      if (inp) {
        inp.oninput = () => {
          this.typedVal = inp.value;
          const ck = document.getElementById('cp-btn-check');
          if (ck) ck.disabled = !this.typedVal.trim();
        };
        inp.onkeydown = (e) => { if (e.key === 'Enter' && this.typedVal.trim()) this.checkSentence(); };
      }
      document.querySelectorAll('[data-cp-accent]').forEach((b) => {
        b.onclick = () => {
          this.typedVal = (this.typedVal || '') + b.dataset.cpAccent;
          this.render();
          const el = document.getElementById('cp-type-input');
          if (el) el.focus();
        };
      });

      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      bind('cp-btn-play-ex', () => VV.tts.speak(q.example, q.lang));
      bind('cp-btn-play-slow', () => VV.speakSlow(q.example, q.lang));
      bind('cp-btn-speak-fb', () => VV.tts.speak(q.example, q.lang));
      bind('cp-btn-clear', () => { this.chosenTiles = []; this.chosenCloze = null; this.typedVal = ''; this.render(); });
      bind('cp-btn-check', () => this.checkSentence());
      bind('cp-btn-next', () => this.nextSentence());
    }
  };

  /* --------------------------------------------------------------------------
   * ALL-CARD EXPLORER, MASTERY INSPECTOR, GRAMMAR LAB & ANALYTICS
   * -------------------------------------------------------------------------- */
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
          const sensesStr = Array.isArray(c.senses) ? c.senses.join(' ') : '';
          const hay = `${c.word} ${c.article || ''} ${c.meaning} ${sensesStr}`.toLowerCase();
          if (!hay.includes(q) && !VV.stripDiacritics(hay).includes(qPlain)) return false;
        }
        return true;
      });

      const totalPages = Math.max(1, Math.ceil(filtered.length / this.pageSize));
      if (this.page > totalPages) this.page = totalPages;
      const slice = filtered.slice((this.page - 1) * this.pageSize, this.page * this.pageSize);

      const desktopRowsHtml = slice.map((c) => {
        const rec = VV.getCardRecord(c.id);
        const gm = VV.genderMeta(c.gender, c.article);
        const isNoun = Boolean(c.article) || ['m', 'f', 'n', 'pl', 'm/f'].includes(String(c.gender || '').toLowerCase());
        const stColor = { mastered: 'text-emerald-500', pending: 'text-amber-500', recovery: 'text-rose-500', learning: 'text-indigo-400', new: 'text-slate-400' }[rec.status] || 'text-slate-400';
        const senses = Array.isArray(c.senses) && c.senses.length ? c.senses.slice(0, 2).join(' \u00b7 ') : '';
        const exSnippet = c.example ? `<div class="text-[11px] text-slate-500 dark:text-slate-400 mt-1 line-clamp-1">${VV.highlightWordInExample(c.example, c.word)}</div>` : '';

        return `
          <tr class="border-t border-slate-200/70 dark:border-slate-800 hover:bg-slate-50/70 dark:hover:bg-slate-900/50 transition align-top">
            <td class="py-3 px-3">
              <div class="flex flex-wrap items-center gap-1.5">
                <span class="font-bold text-sm">${c.article ? `<span class="font-semibold ${VV.genderTextClass ? VV.genderTextClass(c.gender, c.article) : 'text-slate-400'}">${VV.escapeHtml(c.article)} </span>` : ''}${VV.escapeHtml(c.word)}</span>
                ${isNoun ? `<span class="gender-badge ${gm.cls}">${VV.escapeHtml(gm.tag)}</span>` : `<span class="px-1.5 py-0.5 rounded text-[10px] font-mono bg-slate-500/15 text-slate-400 uppercase">${VV.escapeHtml(c.pos || '')}</span>`}
              </div>
              ${c.ipa ? `<div class="font-mono text-[11px] text-slate-400 mt-0.5">${VV.escapeHtml(c.ipa)}</div>` : ''}
            </td>
            <td class="py-3 px-3">
              <div class="text-xs font-semibold text-slate-800 dark:text-slate-100">${VV.escapeHtml(c.meaning)}</div>
              ${senses ? `<div class="text-[11px] text-amber-600 dark:text-amber-400/90 mt-0.5">Also: ${VV.escapeHtml(senses)}</div>` : ''}
              ${exSnippet}
            </td>
            <td class="py-3 px-3 text-xs font-mono">${c.level}</td>
            <td class="py-3 px-3 text-xs font-mono font-bold uppercase ${stColor}">${rec.status === 'pending' ? 'PENDING QUIZ' : rec.status}</td>
            <td class="py-3 px-3 text-right whitespace-nowrap space-x-1">
              <button type="button" data-exp-speak="${VV.escapeHtml(c.article ? `${c.article} ${c.word}` : c.word)}" class="px-2 py-1 rounded text-[11px] border border-slate-300 dark:border-slate-700 hover:border-amber-500">Audio</button>
              <button type="button" data-exp-jump="${VV.escapeHtml(c.id)}" data-exp-lvl="${c.level}" class="px-2 py-1 rounded text-[11px] bg-indigo-600/15 text-indigo-500 hover:bg-indigo-600 hover:text-white transition">Study</button>
            </td>
          </tr>`;
      }).join('');

      const mobileCardsHtml = slice.map((c) => {
        const rec = VV.getCardRecord(c.id);
        const gm = VV.genderMeta(c.gender, c.article);
        const isNoun = Boolean(c.article) || ['m', 'f', 'n', 'pl', 'm/f'].includes(String(c.gender || '').toLowerCase());
        const stColor = { mastered: 'text-emerald-500', pending: 'text-amber-500', recovery: 'text-rose-500', learning: 'text-indigo-400', new: 'text-slate-400' }[rec.status] || 'text-slate-400';
        const senses = Array.isArray(c.senses) && c.senses.length ? c.senses.slice(0, 2).join(' \u00b7 ') : '';

        return `
          <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-3.5 space-y-2">
            <div class="flex items-start justify-between gap-2">
              <div class="min-w-0">
                <div class="flex flex-wrap items-center gap-1.5">
                  <span class="font-serif font-bold text-base">${c.article ? `<span class="font-semibold ${VV.genderTextClass ? VV.genderTextClass(c.gender, c.article) : 'text-slate-400'}">${VV.escapeHtml(c.article)} </span>` : ''}${VV.escapeHtml(c.word)}</span>
                  ${isNoun ? `<span class="gender-badge ${gm.cls}">${VV.escapeHtml(gm.tag)}</span>` : `<span class="px-1.5 py-0.5 rounded text-[10px] font-mono bg-slate-500/15 text-slate-400 uppercase">${VV.escapeHtml(c.pos || '')}</span>`}
                </div>
                ${c.ipa ? `<div class="font-mono text-[11px] text-slate-400">${VV.escapeHtml(c.ipa)}</div>` : ''}
              </div>
              <div class="text-right shrink-0">
                <div class="text-[10px] font-mono text-slate-400">${c.level}</div>
                <div class="text-[10px] font-mono font-bold uppercase ${stColor}">${rec.status === 'pending' ? 'QUIZ' : rec.status}</div>
              </div>
            </div>
            <div class="text-sm font-semibold text-amber-500 leading-snug">${VV.escapeHtml(c.meaning)}</div>
            ${senses ? `<div class="text-[11px] text-slate-500 dark:text-slate-400">Also: ${VV.escapeHtml(senses)}</div>` : ''}
            ${c.example ? `<div class="text-xs text-slate-600 dark:text-slate-300 leading-relaxed pt-1 border-t border-slate-200/60 dark:border-slate-800/80">${VV.highlightWordInExample(c.example, c.word)}</div>` : ''}
            <div class="flex items-center gap-2 pt-1">
              <button type="button" data-exp-speak="${VV.escapeHtml(c.article ? `${c.article} ${c.word}` : c.word)}" class="flex-1 py-2 rounded-lg text-xs font-semibold border border-slate-300 dark:border-slate-700">Audio</button>
              <button type="button" data-exp-jump="${VV.escapeHtml(c.id)}" data-exp-lvl="${c.level}" class="flex-1 py-2 rounded-lg text-xs font-bold bg-indigo-600/15 text-indigo-400">Study Card</button>
            </div>
          </div>`;
      }).join('');

      root.innerHTML = `
        <div class="flex flex-wrap items-end justify-between gap-2">
          <div><p class="text-xs font-mono uppercase tracking-widest text-amber-500">All-Card Explorer</p><h1 class="font-serif text-xl sm:text-3xl font-bold">${VV.escapeHtml(meta.name)} ${this.levelFilter === 'ALL' ? 'A1\u2013C2' : this.levelFilter} <span class="text-sm font-normal text-slate-400">(${filtered.length.toLocaleString()})</span></h1></div>
          <div class="text-xs font-mono text-slate-400">Page ${this.page}/${totalPages}</div>
        </div>
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-3 sm:p-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5 sm:gap-3">
          <input id="exp-search" type="search" value="${VV.escapeHtml(this.query)}" placeholder="Search word, meaning, or sense..." class="px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700" />
          <div class="grid grid-cols-3 sm:contents gap-2">
            <select id="exp-level" class="px-2 sm:px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700">${meta.levels.map((l) => `<option value="${l}" ${this.levelFilter === l ? 'selected' : ''}>${l}</option>`).join('')}<option value="ALL" ${this.levelFilter === 'ALL' ? 'selected' : ''}>All</option></select>
            <select id="exp-status" class="px-2 sm:px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700">${[['ALL', 'Status'], ['new', 'New'], ['learning', 'Learning'], ['recovery', 'Recovery'], ['pending', 'Quiz'], ['mastered', 'Mastered']].map(([v, lbl]) => `<option value="${v}" ${this.statusFilter === v ? 'selected' : ''}>${lbl}</option>`).join('')}</select>
            <select id="exp-gender" class="px-2 sm:px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700">${[['ALL', 'POS'], ['m', 'Masc'], ['f', 'Fem'], ['n', 'Neut'], ['verb', 'Verbs'], ['adj', 'Adj'], ['adv', 'Adv']].map(([v, lbl]) => `<option value="${v}" ${this.genderFilter === v ? 'selected' : ''}>${lbl}</option>`).join('')}</select>
          </div>
        </div>
        <div class="sm:hidden space-y-2.5">${mobileCardsHtml || '<div class="py-8 text-center text-xs text-slate-400">No matching cards.</div>'}</div>
        <div class="hidden sm:block rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card overflow-x-auto">
          <table class="w-full text-left min-w-[660px]"><thead class="bg-slate-50 dark:bg-slate-900/70 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400"><tr><th class="py-2.5 px-3">Term & Gender</th><th class="py-2.5 px-3">Meaning, Senses & Context</th><th class="py-2.5 px-3">Level</th><th class="py-2.5 px-3">Status</th><th class="py-2.5 px-3 text-right">Actions</th></tr></thead><tbody>${desktopRowsHtml || '<tr><td colspan="5" class="py-8 text-center text-xs text-slate-400">No matching cards.</td></tr>'}</tbody></table>
        </div>
        ${totalPages > 1 ? `<div class="flex items-center justify-center gap-3"><button type="button" id="exp-prev" ${this.page <= 1 ? 'disabled' : ''} class="px-4 py-2 rounded-lg text-xs border border-slate-300 dark:border-slate-700 disabled:opacity-40">← Prev</button><span class="text-xs font-mono">${this.page} / ${totalPages}</span><button type="button" id="exp-next" ${this.page >= totalPages ? 'disabled' : ''} class="px-4 py-2 rounded-lg text-xs border border-slate-300 dark:border-slate-700 disabled:opacity-40">Next →</button></div>` : ''}`;

      const sInp = document.getElementById('exp-search');
      if (sInp) sInp.oninput = () => { clearTimeout(this.debounceTimer); const v = sInp.value; this.debounceTimer = setTimeout(() => { this.query = v; this.page = 1; this.render(); }, 220); };
      const bindSel = (id, key) => { const el = document.getElementById(id); if (el) el.onchange = () => { this[key] = el.value; this.page = 1; this.render(); }; };
      bindSel('exp-level', 'levelFilter'); bindSel('exp-status', 'statusFilter'); bindSel('exp-gender', 'genderFilter');
      const prev = document.getElementById('exp-prev'); if (prev) prev.onclick = () => { this.page -= 1; this.render(); };
      const next = document.getElementById('exp-next'); if (next) next.onclick = () => { this.page += 1; this.render(); };
      document.querySelectorAll('[data-exp-speak]').forEach((b) => { b.onclick = () => VV.tts.speak(b.dataset.expSpeak, lang); });
      document.querySelectorAll('[data-exp-jump]').forEach((b) => { b.onclick = () => { VV.setLevel(b.dataset.expLvl, lang); VV.switchView('flashcards', { focusCardId: b.dataset.expJump }); }; });
    }
  };

  VV.masteryApp = {
    tab: 'not-mastered', level: 'A1', query: '', visibleLimit: 80, debounceTimer: null,
    async open() { this.level = VV.getLevel(); this.visibleLimit = 80; VV.openModal('modal-mastery'); await this.render(); },
    async render() {
      const body = document.getElementById('modal-mastery-body');
      if (!body) return;
      const lang = VV.getLang(); const meta = VV.LANG_META[lang];
      if (!meta.levels.includes(this.level)) this.level = meta.levels[0];
      const deck = await VV.loadDeck(lang, this.level);
      const cards = deck.cards; const counts = VV.getMasteryCounts(cards);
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
      const tabs = [
        { id: 'not-mastered', label: `Not Mastered (${(counts.total - counts.mastered).toLocaleString()})` },
        { id: 'pending', label: `Pending Quiz (${counts.pending})` },
        { id: 'recovery', label: `2x Recovery (${counts.recovery})` },
        { id: 'mastered', label: `Mastered (${counts.mastered})` }
      ].map((t) => `<button type="button" data-mi-tab="${t.id}" class="px-3 py-1.5 rounded-lg text-xs transition ${this.tab === t.id ? 'bg-amber-500 text-slate-950 font-bold' : 'bg-slate-100 dark:bg-slate-900 text-slate-600 dark:text-slate-300'}">${t.label}</button>`).join('');

      const listHtml = shown.map((c) => {
        const rec = VV.getCardRecord(c.id);
        const stText = rec.status === 'pending' ? 'PENDING QUIZ' : (rec.status === 'learning' ? `LEARNING (${rec.goodCount}/${VV.GOOD_TO_QUALIFY})` : rec.status.toUpperCase());
        return `<div class="flex flex-wrap items-center justify-between gap-2 p-3 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-900/50"><div><div class="text-sm font-bold">${c.article ? `${VV.escapeHtml(c.article)} ` : ''}${VV.escapeHtml(c.word)} <span class="text-[10px] font-mono text-slate-400 ml-1">${c.level} · ${stText}</span></div><div class="text-xs text-slate-500 dark:text-slate-400">${VV.escapeHtml(c.meaning)}</div></div><div class="flex items-center gap-1.5"><button type="button" data-mi-jump="${VV.escapeHtml(c.id)}" data-mi-lvl="${c.level}" class="px-2.5 py-1 rounded-lg text-[11px] font-semibold bg-indigo-600 text-white">Jump</button>${rec.status !== 'new' ? `<button type="button" data-mi-reset="${VV.escapeHtml(c.id)}" class="px-2.5 py-1 rounded-lg text-[11px] font-semibold border border-rose-500/40 text-rose-500 hover:bg-rose-500/10">Reset</button>` : ''}</div></div>`;
      }).join('');

      body.innerHTML = `
        <div class="flex flex-wrap items-center justify-between gap-2"><div class="flex flex-wrap items-center gap-1.5">${tabs}</div><select id="mi-level-sel" class="px-2.5 py-1.5 rounded-lg text-xs font-mono bg-slate-100 dark:bg-slate-900 border border-slate-300 dark:border-slate-700">${meta.levels.map((l) => `<option value="${l}" ${this.level === l ? 'selected' : ''}>${lang.toUpperCase()} ${l}</option>`).join('')}</select></div>
        <input id="mi-search" type="search" value="${VV.escapeHtml(this.query)}" placeholder="Filter ${counts.total.toLocaleString()} cards in ${this.level}..." class="w-full px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700" />
        <div class="text-[11px] font-mono text-slate-400">Showing ${shown.length.toLocaleString()} of ${filtered.length.toLocaleString()} matching cards</div>
        <div class="space-y-2">${listHtml || '<p class="text-center text-xs text-slate-400 py-6">No cards in this tab.</p>'}</div>
        ${filtered.length > shown.length ? `<button type="button" id="mi-load-more" class="w-full py-2.5 rounded-xl text-xs font-bold border border-amber-500/40 text-amber-500 hover:bg-amber-500/10 transition">Load 80 More (${(filtered.length - shown.length).toLocaleString()} remaining)</button>` : ''}`;

      document.querySelectorAll('[data-mi-tab]').forEach((b) => { b.onclick = () => { this.tab = b.dataset.miTab; this.visibleLimit = 80; this.render(); }; });
      const lvlSel = document.getElementById('mi-level-sel'); if (lvlSel) lvlSel.onchange = () => { this.level = lvlSel.value; this.visibleLimit = 80; this.render(); };
      const inp = document.getElementById('mi-search'); if (inp) inp.oninput = () => { clearTimeout(this.debounceTimer); const v = inp.value; this.debounceTimer = setTimeout(() => { this.query = v; this.visibleLimit = 80; this.render(); }, 200); };
      const more = document.getElementById('mi-load-more'); if (more) more.onclick = () => { this.visibleLimit += 80; this.render(); };
      document.querySelectorAll('[data-mi-reset]').forEach((b) => { b.onclick = () => { VV.resetCardMastery(b.dataset.miReset); VV.toast('Card reset.', 'info'); this.render(); }; });
      document.querySelectorAll('[data-mi-jump]').forEach((b) => { b.onclick = () => { VV.closeModal('modal-mastery'); VV.setLevel(b.dataset.miLvl, lang); VV.switchView('flashcards', { focusCardId: b.dataset.miJump }); }; });
    }
  };

  VV.grammarApp = {
    _renderSeq: 0,
    render() {
      const root = document.getElementById('view-grammar');
      if (!root) return;
      const lang = VV.getLang(); const meta = VV.LANG_META[lang];
      if (VV.lazy && typeof VV.lazy.load === 'function') {
        const hasPro = Boolean(VV.grammarPro && VV.grammarPro._v14a);
        const hasLangData = Boolean(VV.GRAMMAR_PRO_DATA && VV.GRAMMAR_PRO_DATA[lang]);
        const needsLangData = lang === 'fr' || Boolean(VV.lazy.BUNDLES && VV.lazy.BUNDLES[`grammar_${lang}`]);
        if (!hasPro || (needsLangData && !hasLangData && !this[`_tried_${lang}`])) {
          const seq = ++this._renderSeq;
          root.innerHTML = `<div class="py-12 text-center text-xs font-mono text-amber-500">Loading ${VV.escapeHtml(meta.name)} CEFR A1–C2 Grammar Studio &amp; Rule Scrollers...</div>`;
          const loads = [];
          if (!hasPro) loads.push(VV.lazy.load('grammar'));
          if (needsLangData && !hasLangData) {
            this[`_tried_${lang}`] = true;
            loads.push(VV.lazy.load(`grammar_${lang}`).catch(() => {}));
          }
          Promise.all(loads).then(() => {
            if (seq === this._renderSeq && VV.currentView === 'grammar' && VV.grammarPro) {
              VV.grammarPro.render();
            }
          }).catch(() => {
            if (seq === this._renderSeq && VV.grammarPro) VV.grammarPro.render();
          });
          return;
        }
        if (hasPro) {
          VV.grammarPro.render();
          return;
        }
      }
      const sounds = (VV.PHONETICS_DATA && VV.PHONETICS_DATA[lang]) || [];
      const gram = (VV.GRAMMAR_DATA && VV.GRAMMAR_DATA[lang]) || { title: '', modules: [] };
      const soundCards = sounds.map((s) => `<div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-5 space-y-3"><div class="flex items-center justify-between gap-2"><span class="font-mono text-base font-bold text-amber-500">${VV.escapeHtml(s.ipa)}</span><span class="text-xs font-semibold">${VV.escapeHtml(s.label)}</span></div><p class="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">${VV.escapeHtml(s.tip)}</p><div class="flex flex-wrap gap-2 pt-1">${s.pairs.map((p) => `<button type="button" data-phon-speak="${VV.escapeHtml(p.word)}" class="px-2.5 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 hover:border-amber-500 text-left transition"><div class="text-xs font-bold">${VV.escapeHtml(p.word)} <span class="font-mono font-normal text-indigo-400">${VV.escapeHtml(p.ipa)}</span></div><div class="text-[10px] text-slate-400">${VV.escapeHtml(p.en)}</div></button>`).join('')}</div></div>`).join('');
      const modCards = gram.modules.map((m) => `<div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card overflow-hidden"><div class="p-5 border-b border-slate-200 dark:border-slate-800"><h3 class="font-serif text-lg font-bold">${VV.escapeHtml(m.title)}</h3><p class="text-xs text-slate-500 dark:text-slate-400 mt-1">${VV.escapeHtml(m.summary)}</p></div><div class="overflow-x-auto"><table class="w-full text-left min-w-[540px]"><thead class="bg-slate-50 dark:bg-slate-900/70 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400"><tr>${m.headers.map((h) => `<th class="py-2.5 px-4">${VV.escapeHtml(h)}</th>`).join('')}</tr></thead><tbody class="text-xs">${m.rows.map((r) => `<tr class="border-t border-slate-200/70 dark:border-slate-800">${r.map((cell, ci) => `<td class="py-2.5 px-4 ${ci === 0 ? 'font-semibold text-amber-600 dark:text-amber-400' : ''}">${VV.escapeHtml(cell)}</td>`).join('')}</tr>`).join('')}</tbody></table></div></div>`).join('');
      root.innerHTML = `<div><p class="text-xs font-mono uppercase tracking-widest text-amber-500">Phonetics & Grammar Lab</p><h1 class="font-serif text-2xl sm:text-3xl font-bold">${VV.escapeHtml(gram.title || meta.name)}</h1></div><div class="space-y-3"><h2 class="font-serif text-xl font-bold">Clickable IPA Sound Board & Minimal Pairs</h2><div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">${soundCards}</div></div><div class="space-y-4"><h2 class="font-serif text-xl font-bold">Structural Grammar Reference</h2>${modCards}</div>`;
      document.querySelectorAll('[data-phon-speak]').forEach((b) => { b.onclick = () => VV.tts.speak(b.dataset.phonSpeak, lang); });
    }
  };

  VV.analyticsApp = {
    async render() {
      const root = document.getElementById('view-analytics');
      if (!root) return;
      const lang = VV.getLang();
      const meta = VV.LANG_META[lang];
      const slug = VV.router.slugFor(lang);
      const manifest = await VV.loadDeckManifest();
      const langMan = (manifest && manifest[lang]) || {};

      let totAll = 0, totMastered = 0, totPending = 0, totRecovery = 0;
      const levelRows = meta.levels.map((lvl) => {
        const fb = ((VV.EMBEDDED_DECKS[lang] && VV.EMBEDDED_DECKS[lang][lvl]) || []).length;
        const st = VV.getDeckCountsFast(lang, lvl, Number(langMan[lvl]) || fb);
        totAll += st.total; totMastered += st.mastered; totPending += st.pending; totRecovery += st.recovery;
        const p = st.total ? Math.round((st.mastered / st.total) * 100) : 0;
        return `
          <div class="space-y-1">
            <div class="flex flex-wrap justify-between gap-1 text-xs">
              <a href="/${slug}/${lvl.toLowerCase()}" data-vv-link="/${slug}/${lvl.toLowerCase()}" class="font-bold hover:text-amber-500 transition">${lang.toUpperCase()} ${lvl}</a>
              <span class="font-mono text-slate-400">${st.mastered.toLocaleString()}/${st.total.toLocaleString()} (${p}%) <span class="hidden sm:inline">· ${st.pending} pending · ${st.recovery} recovery</span></span>
            </div>
            <div class="h-2.5 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
              <div class="h-full rounded-full bg-gradient-to-r from-indigo-500 to-emerald-500" style="width:${p}%"></div>
            </div>
          </div>`;
      });

      const streak = (VV.state.streak && VV.state.streak.count) || 1;
      const xp = Number(VV.state.xp) || 0;
      const todayKey = VV.todayISO();
      const todayReviews = Number((VV.state.dailyReviews && VV.state.dailyReviews[todayKey]) || 0);
      const verbLang = (VV.state.verbStats && VV.state.verbStats.byLang[lang]) || { attempted: 0, correct: 0 };
      const verbAcc = verbLang.attempted ? Math.round((verbLang.correct / verbLang.attempted) * 100) : 0;
      const langExams = (VV.state.examHistory || []).filter((e) => e.lang === lang);
      const avgOf = (field) => langExams.length ? Math.round(langExams.reduce((s, e) => s + (Number(e[field]) || 0), 0) / langExams.length) : 0;

      const dailyMap = (VV.state && VV.state.dailyReviews) || {};
      const last14 = [];
      const nowDate = new Date();
      for (let i = 13; i >= 0; i--) {
        const d = new Date(nowDate.getFullYear(), nowDate.getMonth(), nowDate.getDate() - i);
        const iso = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
        last14.push({ iso, label: `${d.getMonth() + 1}/${d.getDate()}`, count: Number(dailyMap[iso]) || 0 });
      }
      const maxDay = Math.max(1, ...last14.map((x) => x.count));
      const total14d = last14.reduce((sum, x) => sum + x.count, 0);
      const activityBars = last14.map((d, idx) => {
        const hPct = d.count ? Math.max(12, Math.round((d.count / maxDay) * 100)) : 4;
        const barCls = d.count ? 'bg-gradient-to-t from-amber-500 to-amber-300' : 'bg-slate-200 dark:bg-slate-800';
        const tickVis = idx % 2 === 1 ? 'hidden sm:inline' : '';
        return `
          <div class="flex-1 flex flex-col items-center gap-1" title="${d.iso}: ${d.count} reviews">
            <div class="w-full h-24 flex items-end">
              <div class="w-full rounded-t-md transition-all ${barCls}" style="height:${hPct}%"></div>
            </div>
            <span class="text-[9px] font-mono text-slate-400 ${tickVis}">${d.label}</span>
          </div>`;
      }).join('');

      const missedEntries = Object.entries((VV.state.verbStats && VV.state.verbStats.missed) || {})
        .filter(([k, n]) => Number(n) > 0 && k.toLowerCase().startsWith(`${lang}-`))
        .sort((a, b) => Number(b[1]) - Number(a[1]))
        .slice(0, 6);

      const weakVerbsHtml = missedEntries.length
        ? missedEntries.map(([k, n]) => {
            const cleanLabel = k.replace(new RegExp(`^${lang}-`, 'i'), '').replace(/:/g, ' \u00b7 ');
            return `
              <div class="flex items-center justify-between py-2 border-b last:border-b-0 border-slate-200/60 dark:border-slate-800 text-xs">
                <span class="font-mono font-semibold">${VV.escapeHtml(cleanLabel)}</span>
                <span class="px-2 py-0.5 rounded bg-rose-500/15 text-rose-500 font-mono text-[11px]">${n} miss${n === 1 ? '' : 'es'}</span>
              </div>`;
          }).join('')
        : `<p class="text-xs text-slate-500 dark:text-slate-400 py-4">No missed ${VV.escapeHtml(meta.name)} verb conjugations recorded yet. Practice irregular tenses in the Verb Studio to populate diagnostics.</p>`;

      const readinessRows = meta.levels.map((lvl) => {
        const ex = VV.CANON_EXAMS && VV.CANON_EXAMS[lang] && VV.CANON_EXAMS[lang][lvl];
        if (!ex) return '';
        const best = VV.state.bestExamScores && VV.state.bestExamScores[`${lang}-${lvl}`];
        return `
          <tr class="border-t border-slate-200/70 dark:border-slate-800 text-xs">
            <td class="py-3 px-4 font-bold">${VV.escapeHtml(ex.code)}</td>
            <td class="py-3 px-4 font-mono">${best ? `${best.listeningPct}%` : '\u2014'}</td>
            <td class="py-3 px-4 font-mono">${best ? `${best.readingPct}%` : '\u2014'}</td>
            <td class="py-3 px-4 font-mono">${best ? `${best.writingPct}%` : '\u2014'}</td>
            <td class="py-3 px-4 font-mono font-bold">${best ? `${best.pct}%` : 'Not attempted'}</td>
            <td class="py-3 px-4">${best ? (best.passed ? '<span class="px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-500 font-bold">CERTIFIED</span>' : '<span class="px-2 py-0.5 rounded bg-amber-500/15 text-amber-500 font-bold">IN PROGRESS</span>') : '<span class="text-slate-400">Pending</span>'}</td>
            <td class="py-3 px-4 text-right"><button type="button" data-ana-exam="${lvl}" class="px-2.5 py-1 rounded-lg bg-amber-500/15 text-amber-600 dark:text-amber-400 font-bold hover:bg-amber-500 hover:text-slate-950 transition">Launch</button></td>
          </tr>`;
      }).join('');

      const readinessMobileCards = meta.levels.map((lvl) => {
        const ex = VV.CANON_EXAMS && VV.CANON_EXAMS[lang] && VV.CANON_EXAMS[lang][lvl];
        if (!ex) return '';
        const best = VV.state.bestExamScores && VV.state.bestExamScores[`${lang}-${lvl}`];
        return `
          <div class="rounded-xl border border-slate-200/80 dark:border-slate-800 p-3 flex items-center justify-between gap-2 text-xs">
            <div class="space-y-0.5">
              <div class="font-bold">${VV.escapeHtml(ex.code)}</div>
              <div class="font-mono text-[11px] text-slate-400">${best ? `Best ${best.pct}% (L ${best.listeningPct}% \u00b7 R ${best.readingPct}% \u00b7 W ${best.writingPct}%)` : 'Not attempted yet'}</div>
            </div>
            <button type="button" data-ana-exam="${lvl}" class="shrink-0 px-3 py-2 rounded-lg bg-amber-500/15 text-amber-500 font-bold">Launch</button>
          </div>`;
      }).join('');

      root.innerHTML = `
        <div class="flex flex-wrap items-end justify-between gap-2">
          <div>
            <p class="text-xs font-mono uppercase tracking-widest text-amber-500">Telemetry & Readiness</p>
            <h1 class="font-serif text-xl sm:text-3xl font-bold">${VV.escapeHtml(meta.name)} A1\u2013C2 Analytics</h1>
          </div>
          <div class="text-xs font-mono text-slate-400">Today: <strong class="text-amber-500">${todayReviews}</strong> · XP: <strong class="text-indigo-400">${xp.toLocaleString()}</strong></div>
        </div>

        <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-2.5 sm:gap-3">
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-3.5 sm:p-4"><div class="text-[11px] text-slate-400">Study Streak</div><div class="font-serif text-2xl sm:text-3xl font-bold text-amber-500">${streak}d</div></div>
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-3.5 sm:p-4"><div class="text-[11px] text-slate-400">${VV.escapeHtml(meta.name)} Mastered</div><div class="font-serif text-xl sm:text-2xl font-bold text-emerald-500">${totMastered.toLocaleString()}/${totAll.toLocaleString()}</div></div>
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-3.5 sm:p-4"><div class="text-[11px] text-slate-400">Pending Quiz</div><div class="font-serif text-2xl sm:text-3xl font-bold text-amber-500">${totPending}</div></div>
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-3.5 sm:p-4"><div class="text-[11px] text-slate-400">2x Recovery</div><div class="font-serif text-2xl sm:text-3xl font-bold text-rose-500">${totRecovery}</div></div>
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-3.5 sm:p-4"><div class="text-[11px] text-slate-400">Verb Accuracy</div><div class="font-serif text-2xl sm:text-3xl font-bold text-indigo-400">${verbAcc}%</div></div>
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-3.5 sm:p-4"><div class="text-[11px] text-slate-400">Mocks Done</div><div class="font-serif text-2xl sm:text-3xl font-bold">${langExams.length}</div></div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-4 sm:gap-5">
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 sm:p-5 space-y-4">
            <h2 class="font-serif text-lg font-bold">CEFR Level Mastery (A1\u2013C2)</h2>
            <div class="space-y-3">${levelRows.join('')}</div>
          </div>
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 sm:p-5 space-y-4">
            <div class="flex items-center justify-between">
              <h2 class="font-serif text-lg font-bold">14-Day Review Cadence</h2>
              <span class="text-xs font-mono text-slate-400">${total14d.toLocaleString()} reviews</span>
            </div>
            <div class="flex items-end gap-1 sm:gap-1.5 pt-2">${activityBars}</div>
            <div class="pt-3 border-t border-slate-200/70 dark:border-slate-800 space-y-2.5 text-xs">
              ${[['Listening Avg', avgOf('listeningPct'), 'bg-sky-500'], ['Reading Avg', avgOf('readingPct'), 'bg-indigo-500'], ['Writing Avg', avgOf('writingPct'), 'bg-amber-500'], ['Verb Drills', verbAcc, 'bg-emerald-500']].map(([l, v, c]) => `<div class="space-y-1"><div class="flex justify-between"><span>${l}</span><span class="font-mono font-bold">${v}%</span></div><div class="h-1.5 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden"><div class="h-full ${c}" style="width:${v}%"></div></div></div>`).join('')}
            </div>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-3 gap-4 sm:gap-5">
          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 sm:p-5 space-y-3">
            <div class="flex items-center justify-between gap-2">
              <h2 class="font-serif text-lg font-bold">Weak Verbs Watchlist</h2>
              <div class="flex items-center gap-2"><button type="button" id="ana-btn-verb-sniper" class="px-2.5 py-1 rounded-lg text-[11px] font-bold bg-indigo-500/15 text-indigo-400 hover:bg-indigo-500 hover:text-white transition">Sniper</button><a href="/${slug}/verbs" data-vv-link="/${slug}/verbs" class="text-xs font-bold text-amber-500 hover:underline">Drill →</a></div>
            </div>
            <div>${weakVerbsHtml}</div>
          </div>
          <div class="lg:col-span-2 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card">
            <div class="p-4 sm:p-5 border-b border-slate-200 dark:border-slate-800"><h2 class="font-serif text-lg font-bold">${VV.escapeHtml(meta.examSystem)} Readiness Tracker</h2></div>
            <div class="sm:hidden p-3 space-y-2">${readinessMobileCards}</div>
            <div class="hidden sm:block overflow-x-auto">
              <table class="w-full text-left min-w-[600px]"><thead class="bg-slate-50 dark:bg-slate-900/70 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400"><tr><th class="py-2.5 px-4">Paper</th><th class="py-2.5 px-4">Listening</th><th class="py-2.5 px-4">Reading</th><th class="py-2.5 px-4">Writing</th><th class="py-2.5 px-4">Best</th><th class="py-2.5 px-4">Status</th><th class="py-2.5 px-4 text-right">Action</th></tr></thead><tbody>${readinessRows}</tbody></table>
            </div>
          </div>
        </div>`;

      const snBtn = document.getElementById('ana-btn-verb-sniper');
      if (snBtn) snBtn.onclick = () => { if (VV.drillsApp) VV.drillsApp.startVerbSniper(lang); };
      document.querySelectorAll('[data-ana-exam]').forEach((b) => {
        b.onclick = () => { VV.router.navigate(`/${slug}/exams/${b.dataset.anaExam.toLowerCase()}`); };
      });
    }
  };

  /* --------------------------------------------------------------------------
   * GLOBAL WIRING, DELEGATED SPA LINKS, POPSTATE & SHARE
   * -------------------------------------------------------------------------- */
  function initCore() {
    const brandHomeEl = document.querySelector('header a[href="/"], header [data-brand-home], header .font-serif');
    if (brandHomeEl && !brandHomeEl.closest('.nav-btn')) {
      const target = brandHomeEl.closest('a, button') || brandHomeEl.parentElement || brandHomeEl;
      target.style.cursor = 'pointer';
      target.addEventListener('click', (e) => { e.preventDefault(); if (VV.sfx) VV.sfx.play('click'); VV.router.navigate('/'); });
    }

    document.querySelectorAll('.nav-btn').forEach((btn) => {
      btn.addEventListener('click', () => { if (VV.sfx) VV.sfx.play('click'); VV.switchView(btn.dataset.view); });
    });

    const masteryBtn = document.getElementById('btn-mastery-modal');
    if (masteryBtn) masteryBtn.addEventListener('click', () => VV.masteryApp.open());

    const shareBtn = document.getElementById('btn-footer-share');
    if (shareBtn) {
      shareBtn.addEventListener('click', async () => {
        const shareUrl = location.href;
        if (VV.sfx) VV.sfx.play('click');
        if (navigator.share) {
          try { await navigator.share({ title: document.title, url: shareUrl }); return; } catch (_err) {}
        }
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(shareUrl).then(() => VV.toast(`Copied link: ${shareUrl}`, 'success')).catch(() => VV.toast(shareUrl, 'info'));
        } else {
          VV.toast(shareUrl, 'info');
        }
      });
    }

    // Intercept all internal [data-vv-link] anchors for instant SPA routing (while Ctrl/middle-click opens new tab)
    document.addEventListener('click', (e) => {
      const link = e.target.closest('[data-vv-link]');
      if (!link) return;
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
      e.preventDefault();
      if (VV.sfx) VV.sfx.play('click');
      VV.router.navigate(link.getAttribute('data-vv-link'));
    });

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

    VV.isAnyModalOpen = function () {
      const nodes = document.querySelectorAll('.modal-backdrop, [role="dialog"]');
      return Array.from(nodes).some((m) => m && m.classList && !m.classList.contains('hidden'));
    };

    document.addEventListener('keydown', (e) => {
      if (e.ctrlKey || e.metaKey || e.altKey || e.isComposing) return;
      const t = e.target;
      const tag = (t && t.tagName) ? String(t.tagName).toUpperCase() : '';
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (t && t.isContentEditable)) return;
      if (VV.isAnyModalOpen()) {
        if (e.key === 'Escape') {
          const conjM = document.getElementById('modal-conj-detail');
          if (conjM && !conjM.classList.contains('hidden') && typeof VV.closeModal === 'function') VV.closeModal('modal-conj-detail');
        }
        return;
      }
      if (VV.currentView === 'flashcards') {
        if (e.code === 'Space' || e.key === ' ') {
          e.preventDefault();
          e.stopPropagation();
          if (document.activeElement && String(document.activeElement.tagName || '').toUpperCase() === 'BUTTON' && typeof document.activeElement.blur === 'function') {
            document.activeElement.blur();
          }
          if (!e.repeat) VV.flashcardsApp.flip();
        }
        else if (e.key === '1') VV.flashcardsApp.rate('again');
        else if (e.key === '2') VV.flashcardsApp.rate('hard');
        else if (e.key === '3') VV.flashcardsApp.rate('good');
        else if (e.key === '4') VV.flashcardsApp.rate('best');
        else if (e.key === 'ArrowRight') VV.flashcardsApp.step(1);
        else if (e.key === 'ArrowLeft') VV.flashcardsApp.step(-1);
        else if (e.key.toLowerCase() === 'a') {
          const c = VV.flashcardsApp.currentCard();
          if (c) VV.tts.speak(c.article ? `${c.article} ${c.word}` : c.word, c.lang);
        } else if (e.key.toLowerCase() === 'e') {
          const c = VV.flashcardsApp.currentCard();
          if (c && c.example) VV.tts.speak(c.example, c.lang);
        } else if (e.key.toLowerCase() === 'p') {
          VV.flashcardsApp.peekEn = !VV.flashcardsApp.peekEn;
          VV.flashcardsApp.render();
        } else if (e.key.toLowerCase() === 'g') {
          VV.state.prefs.maskArticles = !VV.state.prefs.maskArticles;
          VV.saveState(); VV.flashcardsApp.render();
        }
      }
    }, true);

    // Wire Mobile Dock 1-tap Review button & live due badge
    VV.refreshMobileDockBadge = function () {
      const badge = document.getElementById('dock-review-badge');
      if (!badge || !VV.dailyReview) return;
      const due = VV.dailyReview.getForecast(VV.getLang()).dueToday;
      badge.textContent = due > 99 ? '99+' : String(due);
      badge.classList.toggle('hidden', due <= 0);
    };
    const dockRev = document.getElementById('dock-btn-review');
    if (dockRev) {
      dockRev.onclick = () => {
        if (VV.dailyReview) VV.dailyReview.open(VV.getLang());
        else VV.switchView('flashcards');
      };
    }
    document.addEventListener('click', (e) => {
      if (e && e.target && e.target.id === 'modal-conj-detail' && typeof VV.closeModal === 'function') {
        VV.closeModal('modal-conj-detail');
      }
    });
    VV.on('stateChange', () => VV.refreshMobileDockBadge());
    VV.on('langChange', () => VV.refreshMobileDockBadge());
    setTimeout(() => VV.refreshMobileDockBadge(), 80);

    VV.on('langChange', () => {
      VV.homePreview.index = 0;
      VV.homePreview.flipped = false;
      VV.renderTicker();
      if (VV.router && VV.currentView !== 'home') {
        VV.router.syncViewUrl(VV.currentView, { lang: VV.getLang(), level: VV.getLevel() });
      }
      if (VV.currentView === 'home') VV.renderHome();
      else if (VV.currentView === 'flashcards') VV.flashcardsApp.open();
      else if (VV.currentView === 'all-cards') VV.explorerApp.render();
      else if (VV.currentView === 'grammar') VV.grammarApp.render();
      else if (VV.currentView === 'analytics') VV.analyticsApp.render();
      else if (VV.currentView === 'exams' && VV.examsApp) VV.examsApp.onLangChange();
    });

    window.addEventListener('popstate', () => {
      VV.router.navigate(location.pathname, true);
    });

    VV.renderTicker();
    VV.refreshResumeBanner();
    VV.router.navigate(location.pathname, true);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initCore);
  else initCore();
})(window);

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
          ${(VV.retention && VV.retention.getLangRetentionCounts(lang).maintenanceDue > 0) ? `<button type="button" id="vv-btn-home-maint" class="px-3 py-2.5 rounded-xl text-xs font-bold border border-emerald-500/45 bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20 transition whitespace-nowrap">Maintenance (${VV.retention.getLangRetentionCounts(lang).maintenanceDue})</button>` : ''}
          ${(VV.retention && VV.retention.getLangRetentionCounts(lang).leeches > 0) ? `<button type="button" id="vv-btn-home-leech" class="px-3 py-2.5 rounded-xl text-xs font-bold border border-rose-500/45 bg-rose-500/10 text-rose-400 hover:bg-rose-500/20 transition whitespace-nowrap">Leech Clinic (${VV.retention.getLangRetentionCounts(lang).leeches})</button>` : ''}
        </div>
      </div>
      <div class="mt-3 pt-3 border-t border-slate-200/70 dark:border-slate-800 flex flex-wrap items-center justify-between gap-2">
        <span class="text-[10px] font-mono uppercase tracking-widest text-slate-400 font-bold">Active Skill Drills</span>
        <div class="flex flex-wrap items-center gap-2">
          <button type="button" id="vv-btn-home-gblitz" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-sky-500/45 bg-sky-500/10 text-sky-500 dark:text-sky-300 hover:bg-sky-500/20 transition">
            60s Gender Blitz${(VV.state && VV.state.drillStats && VV.state.drillStats.genderBest && VV.state.drillStats.genderBest[lang]) ? ` (Best ${VV.state.drillStats.genderBest[lang]})` : ''}
          </button>
          <button type="button" id="vv-btn-home-vsniper" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-indigo-500/45 bg-indigo-500/10 text-indigo-500 dark:text-indigo-300 hover:bg-indigo-500/20 transition">
            Weak-Verb Sniper${(VV.drillsApp && VV.drillsApp.getWeakVerbCount(lang) > 0) ? ` (${VV.drillsApp.getWeakVerbCount(lang)})` : ''}
          </button>
          <button type="button" id="vv-btn-home-readers" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-emerald-500/45 bg-emerald-500/10 text-emerald-500 dark:text-emerald-300 hover:bg-emerald-500/20 transition">
            i+1 Micro-Readers${VV.readersApp ? ` (${VV.readersApp.getCompletedCount(lang)}/6)` : ''}
          </button>
          <button type="button" id="vv-btn-home-exam-coach" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-amber-500/45 bg-amber-500/10 text-amber-500 dark:text-amber-300 hover:bg-amber-500/20 transition">
            Speaking & Essay Lab
          </button>
          <button type="button" id="vv-btn-home-units" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-teal-500/45 bg-teal-500/10 text-teal-500 dark:text-teal-300 hover:bg-teal-500/20 transition">
            Guided A1-A2 Units
          </button>
          <button type="button" id="vv-btn-home-confusables" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-rose-500/45 bg-rose-500/10 text-rose-500 dark:text-rose-300 hover:bg-rose-500/20 transition">
            Confusables Clinic${VV.unitsClinic ? ` (${VV.unitsClinic.getMasteredPairCount(lang)}/8)` : ''}
          </button>
          <button type="button" id="vv-btn-home-errlog" class="px-3 py-1.5 rounded-xl text-xs font-bold border ${(VV.errorLogGate && VV.errorLogGate.getCounts().due > 0) ? 'border-rose-500 bg-rose-500 text-white animate-pulse' : 'border-amber-500/45 bg-amber-500/10 text-amber-500 dark:text-amber-300 hover:bg-amber-500/20'} transition">
            ${(VV.errorLogGate && VV.errorLogGate.getCounts().due > 0) ? `Mandatory Gate (${VV.errorLogGate.getCounts().due} Due)` : `Error Log (${VV.errorLogGate ? VV.errorLogGate.getCounts().totalActive : 0})`}
          </button>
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

    const mBtn = document.getElementById('vv-btn-home-maint');
    if (mBtn) mBtn.onclick = () => { if (VV.flashcardsApp) VV.flashcardsApp.filter = 'maintenance'; if (VV.router) VV.router.navigate(`/${slug}/${level.toLowerCase()}`); };

    const lBtn = document.getElementById('vv-btn-home-leech');
    if (lBtn) lBtn.onclick = () => { if (VV.leechClinic) VV.leechClinic.start(lang); };

    const gbBtn = document.getElementById('vv-btn-home-gblitz');
    if (gbBtn) gbBtn.onclick = () => { if (VV.drillsApp) VV.drillsApp.startGenderBlitz(lang); };

    const vsBtn = document.getElementById('vv-btn-home-vsniper');
    if (vsBtn) vsBtn.onclick = () => { if (VV.drillsApp) VV.drillsApp.startVerbSniper(lang); };

    const rdBtn = document.getElementById('vv-btn-home-readers');
    if (rdBtn) rdBtn.onclick = () => { if (VV.readersApp) VV.readersApp.open(lang); };

    const ecBtn = document.getElementById('vv-btn-home-exam-coach');
    if (ecBtn) ecBtn.onclick = () => { if (VV.examCoach) VV.examCoach.open('speaking', lang, level); };

    const unBtn = document.getElementById('vv-btn-home-units');
    if (unBtn) unBtn.onclick = () => { if (VV.unitsClinic) VV.unitsClinic.open('units', lang); };

    const cfBtn = document.getElementById('vv-btn-home-confusables');
    if (cfBtn) cfBtn.onclick = () => { if (VV.unitsClinic) VV.unitsClinic.open('confusables', lang); };

    const egBtn = document.getElementById('vv-btn-home-errlog');
    if (egBtn) egBtn.onclick = () => { if (VV.errorLogGate) VV.errorLogGate.openInspector(lang); };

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
