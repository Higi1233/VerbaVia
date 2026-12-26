#!/usr/bin/env python3
r"""
VerbaVia Batch 6: Complete Mobile-First Responsive & Touch Ergonomics Overhaul
- Adds viewport-fit=cover & fixed safe-area mobile bottom dock (#vv-mobile-dock) in index.html.
- Adds mobile-first CSS rules in css/app.css (compact header, 268px mobile cards, 16px inputs,
  88dvh modals, touch-action: manipulation/pan-y, zero horizontal page overflow).
- Upgrades js/app-core.js: collapsible mobile flashcard filters, swipe left/right navigation,
  touch cues, stacked mobile cards in All-Card Explorer & Analytics Exam Readiness.
- Bumps sw.js & index.html cache version to 20261226m1 and verifies with Node E2E tests.
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
INDEX_PATH = ROOT / "index.html"
CSS_PATH = ROOT / "css" / "app.css"
CORE_PATH = ROOT / "js" / "app-core.js"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261226m1"


MOBILE_DOCK_HTML = """  <!-- BATCH 6: Mobile Safe-Area Bottom Navigation Dock -->
  <nav id="vv-mobile-dock" aria-label="Mobile Navigation" class="sm:hidden fixed bottom-0 inset-x-0 z-40 border-t border-slate-200/80 dark:border-slate-800/90 bg-white/95 dark:bg-slate-950/95 backdrop-blur-md">
    <div class="flex items-center justify-between gap-0.5 px-1.5 pt-1.5 overflow-x-auto no-scrollbar">
      <button type="button" data-view="home" class="nav-btn flex-1 min-w-[52px] flex flex-col items-center justify-center gap-0.5 py-1.5 px-1 rounded-xl text-[10px] font-semibold text-slate-600 dark:text-slate-300 transition">
        <svg class="w-4 h-4 shrink-0" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M3 10.5L12 3l9 7.5V21a1 1 0 01-1 1h-5v-7H9v7H4a1 1 0 01-1-1v-10.5z"/></svg>
        <span>Home</span>
      </button>
      <button type="button" data-view="flashcards" class="nav-btn flex-1 min-w-[52px] flex flex-col items-center justify-center gap-0.5 py-1.5 px-1 rounded-xl text-[10px] font-semibold text-slate-600 dark:text-slate-300 transition">
        <svg class="w-4 h-4 shrink-0" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2"/><path stroke-linecap="round" d="M7 9h10M7 13h6"/></svg>
        <span>Cards</span>
      </button>
      <button type="button" data-view="all-cards" class="nav-btn flex-1 min-w-[52px] flex flex-col items-center justify-center gap-0.5 py-1.5 px-1 rounded-xl text-[10px] font-semibold text-slate-600 dark:text-slate-300 transition">
        <svg class="w-4 h-4 shrink-0" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path stroke-linecap="round" d="M20 20l-3.5-3.5"/></svg>
        <span>Explore</span>
      </button>
      <button type="button" data-view="verbs" class="nav-btn flex-1 min-w-[52px] flex flex-col items-center justify-center gap-0.5 py-1.5 px-1 rounded-xl text-[10px] font-semibold text-slate-600 dark:text-slate-300 transition">
        <svg class="w-4 h-4 shrink-0" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M4 6h16M4 12h10M4 18h14"/></svg>
        <span>Verbs</span>
      </button>
      <button type="button" data-view="grammar" class="nav-btn flex-1 min-w-[52px] flex flex-col items-center justify-center gap-0.5 py-1.5 px-1 rounded-xl text-[10px] font-semibold text-slate-600 dark:text-slate-300 transition">
        <svg class="w-4 h-4 shrink-0" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M4 5a2 2 0 012-2h12a2 2 0 012 2v14a2 2 0 01-2 2H6a2 2 0 01-2-2V5z"/><path stroke-linecap="round" d="M8 8h8M8 12h8M8 16h5"/></svg>
        <span>Grammar</span>
      </button>
      <button type="button" data-view="exams" class="nav-btn flex-1 min-w-[52px] flex flex-col items-center justify-center gap-0.5 py-1.5 px-1 rounded-xl text-[10px] font-semibold text-slate-600 dark:text-slate-300 transition">
        <svg class="w-4 h-4 shrink-0" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M9 11l3 3L22 4"/><path stroke-linecap="round" stroke-linejoin="round" d="M21 12v7a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h11"/></svg>
        <span>Exams</span>
      </button>
      <button type="button" data-view="analytics" class="nav-btn flex-1 min-w-[52px] flex flex-col items-center justify-center gap-0.5 py-1.5 px-1 rounded-xl text-[10px] font-semibold text-slate-600 dark:text-slate-300 transition">
        <svg class="w-4 h-4 shrink-0" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M4 20h16M7 16v-5M12 16V8M17 16v-8"/></svg>
        <span>Stats</span>
      </button>
    </div>
  </nav>"""


def patch_index_html():
    html = INDEX_PATH.read_text(encoding="utf-8")

    # 1. Ensure viewport-fit=cover (keep pinch-zoom accessible)
    html, n_vp = re.subn(
        r'<meta\s+name="viewport"\s+content="[^"]*"\s*/?>',
        lambda _m: '<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />',
        html,
        count=1,
    )
    if n_vp == 0:
        html = html.replace(
            "<head>",
            '<head>\n  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />',
            1,
        )

    # 2. Hide top header <nav> on mobile (<640px) since #vv-mobile-dock provides thumb-friendly navigation
    def hide_header_nav(m):
        hdr = m.group(0)
        hdr = re.sub(
            r'(<nav\b[^>]*class=")([^"]*)(")',
            lambda nm: nm.group(1)
            + (
                nm.group(2)
                if "hidden sm:" in nm.group(2)
                else ("hidden sm:block " + re.sub(r"\bflex\b", "sm:flex", nm.group(2)).strip())
            )
            + nm.group(3),
            hdr,
        )
        return hdr

    html = re.sub(r"<header\b[\s\S]*?</header>", hide_header_nav, html, count=1)

    # 3. Insert or update #vv-mobile-dock right before </body>
    dock_pat = re.compile(
        r"\s*<!-- BATCH 6: Mobile Safe-Area Bottom Navigation Dock -->[\s\S]*?</nav>",
    )
    if dock_pat.search(html):
        html = dock_pat.sub(lambda _m: "\n" + MOBILE_DOCK_HTML, html, count=1)
    else:
        html = html.replace("</body>", "\n" + MOBILE_DOCK_HTML + "\n</body>", 1)

    # 4. Bump ?v= cache tags
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")
    print("[OK] Patched index.html (viewport-fit=cover, mobile bottom dock, clean header nav split)")


BATCH6_CSS = """
/* === BATCH 6: Mobile-First Responsive & Touch Ergonomics === */
html {
  -webkit-text-size-adjust: 100%;
  text-size-adjust: 100%;
  overflow-x: clip;
}
body {
  overflow-x: clip;
  overscroll-behavior-y: contain;
  -webkit-tap-highlight-color: transparent;
}
button, a, select, input, textarea, label {
  touch-action: manipulation;
}
.card-inner {
  touch-action: pan-y;
}
#vv-mobile-dock {
  padding-bottom: max(0.35rem, env(safe-area-inset-bottom));
  box-shadow: 0 -6px 24px rgba(2, 6, 23, 0.22);
}

@media (max-width: 639px) {
  /* Prevent mobile browser auto-zoom when focusing inputs/selects */
  input, select, textarea {
    font-size: 16px !important;
  }

  /* Compact single/clean header bar on phones */
  header {
    padding-top: env(safe-area-inset-top);
  }
  header > div:first-child {
    padding-left: 0.75rem !important;
    padding-right: 0.75rem !important;
    padding-top: 0.5rem !important;
    padding-bottom: 0.5rem !important;
    gap: 0.4rem !important;
    flex-wrap: wrap;
  }
  header button, header a {
    min-height: 36px;
  }
  #btn-sfx, [id*="sfx"] {
    padding-left: 0.5rem !important;
    padding-right: 0.5rem !important;
    font-size: 11px !important;
  }

  /* Leave comfortable breathing room above the fixed mobile bottom dock */
  main {
    padding-left: 0.75rem !important;
    padding-right: 0.75rem !important;
    padding-top: 0.85rem !important;
    padding-bottom: calc(5.75rem + env(safe-area-inset-bottom)) !important;
  }

  /* Fit flashcard + 4 rating buttons cleanly above the fold on phones */
  .card-inner, .card-face {
    min-height: 268px !important;
  }
  .card-face {
    padding: 1rem 1rem !important;
  }

  /* Keep modals comfortably scrollable inside mobile dynamic viewport */
  [id^="modal-"] {
    padding: 0.65rem !important;
    align-items: flex-end !important;
  }
  [id^="modal-"] > div {
    max-height: 88dvh !important;
    overflow-y: auto !important;
    width: 100% !important;
    border-radius: 1.25rem !important;
    padding-bottom: max(1rem, env(safe-area-inset-bottom)) !important;
  }

  /* Lift toasts above the bottom mobile dock */
  #toast-container, #vv-toast-container {
    bottom: calc(4.9rem + env(safe-area-inset-bottom)) !important;
    left: 0.75rem !important;
    right: 0.75rem !important;
    max-width: none !important;
  }

  /* Ensure wide data tables (Verbs / Grammar) scroll smoothly inside their card */
  .overflow-x-auto {
    -webkit-overflow-scrolling: touch;
  }
}
"""


def patch_css():
    css = CSS_PATH.read_text(encoding="utf-8")
    marker = "/* === BATCH 6: Mobile-First Responsive & Touch Ergonomics === */"
    if marker in css:
        css = css[:css.index(marker)].rstrip() + "\n" + BATCH6_CSS.lstrip()
    else:
        css = css.rstrip() + "\n\n" + BATCH6_CSS.lstrip()
    CSS_PATH.write_text(css, encoding="utf-8", newline="\n")
    print("[OK] Patched css/app.css with mobile-first responsive & touch ergonomics")


MOBILE_FLASHCARDS_BLOCK = r'''  /* Unicode-safe word/stem highlighter for example sentences (XSS-safe) */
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
    deckSource: 'embedded', mobileControlsOpen: false, _justSwiped: false,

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
        VV.toast('Batch complete! Loading next due batch...', 'success');
        this.open();
      }

      if (res.checkpointDue) VV.checkpointApp.start();
    },

    render() {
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

      const filterDefs = [
        { id: 'due', label: 'Due' },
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
            : `<span class="text-slate-400 mr-1.5 font-normal">${VV.escapeHtml(card.article)}</span>`)
          : '';

        const statusBadge = {
          new: '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-slate-500/15 text-slate-400">NEW</span>',
          learning: `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-indigo-500/15 text-indigo-400">LEARNING (${rec.goodCount}/${VV.GOOD_TO_QUALIFY})</span>`,
          recovery: `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-rose-500/15 text-rose-400">2x RECOVERY (${rec.recoveryLeft} left)</span>`,
          pending: '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-amber-500/20 text-amber-500 border border-amber-500/35">PENDING QUIZ</span>',
          mastered: '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-emerald-500/15 text-emerald-400">MASTERED</span>'
        }[rec.status] || '';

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

        const meaningBlock = showEnglish
          ? `<div class="space-y-1.5">
               <div class="text-[10px] font-mono uppercase tracking-widest text-slate-400">Primary Meaning</div>
               <div class="font-serif text-xl sm:text-[1.75rem] leading-snug font-bold text-amber-500">${VV.escapeHtml(card.meaning)}</div>
               ${sensesHtml}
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
                 <button type="button" id="fc-btn-speak-ex" class="px-2.5 py-1.5 rounded-lg text-[11px] font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Play <span class="hidden sm:inline">Example (E)</span></button>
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
              <div class="card-face rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-editorial-card p-4 sm:p-8 shadow-lg">
                <div class="flex flex-wrap items-center justify-between gap-1.5">
                  <div class="flex flex-wrap items-center gap-1.5">
                    <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-amber-500/15 text-amber-500">${lang.toUpperCase()} ${level}</span>
                    ${statusBadge}
                    ${frontGenderTag}
                  </div>
                  <span class="text-[11px] font-mono text-slate-400">${this.index + 1}/${this.queue.length} <span class="hidden sm:inline">· Deck ${this.totalDeckCards.toLocaleString()}</span></span>
                </div>
                <div class="text-center space-y-2.5 sm:space-y-3 py-5 sm:py-8">
                  <div class="font-serif text-3xl sm:text-5xl font-bold tracking-tight break-words">${displayArticle}${VV.escapeHtml(card.word)}</div>
                  ${prefs.showIPA && card.ipa ? `<div class="font-mono text-xs sm:text-sm text-indigo-500 dark:text-indigo-300">${VV.escapeHtml(card.ipa)}</div>` : ''}
                  ${posLabel ? `<div class="text-[11px] font-mono uppercase tracking-[0.2em] text-slate-400">${VV.escapeHtml(posLabel)}</div>` : ''}
                  <div class="pt-1.5">
                    <button type="button" id="fc-btn-speak-front" class="px-4 py-2 rounded-full text-xs font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Pronounce (${meta.bcp47})</button>
                  </div>
                </div>
                <div class="text-center text-[11px] text-slate-400">
                  <span class="sm:hidden">Tap card to flip · Swipe ←/→</span>
                  <span class="hidden sm:inline">Click card or press <kbd class="px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono">Space</kbd> to flip</span>
                </div>
              </div>

              <!-- BACK FACE -->
              <div class="card-face card-back rounded-2xl border border-amber-500/45 bg-white dark:bg-editorial-card p-4 sm:p-7 shadow-lg gap-3 sm:gap-4">
                <div class="flex flex-wrap items-center justify-between gap-2 pb-2.5 border-b border-slate-200/70 dark:border-slate-800/80">
                  <div class="flex flex-wrap items-center gap-1.5">
                    <span class="font-serif font-bold text-base sm:text-lg">${hasArticle ? `<span class="text-slate-400 font-normal mr-1">${VV.escapeHtml(card.article)}</span>` : ''}${VV.escapeHtml(card.word)}</span>
                    ${backTag}
                    ${prefs.showIPA && card.ipa ? `<span class="font-mono text-xs text-indigo-500 dark:text-indigo-300">${VV.escapeHtml(card.ipa)}</span>` : ''}
                  </div>
                  <button type="button" id="fc-btn-speak-word-back" class="px-2.5 py-1.5 rounded-lg text-[11px] font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Audio <span class="hidden sm:inline">(A)</span></button>
                </div>

                <div class="space-y-3 my-auto">
                  ${meaningBlock}
                  ${exampleBlock}
                  ${explBlock}
                </div>

                <div class="text-center text-[11px] text-slate-400 pt-0.5">
                  <span class="sm:hidden">Tap recall rating below</span>
                  <span class="hidden sm:inline">Rate recall below (Keys <kbd class="px-1 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono">1</kbd>\u2013<kbd class="px-1 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono">4</kbd>)</span>
                </div>
              </div>
            </div>
          </div>

          <div class="max-w-3xl mx-auto space-y-2.5 sm:space-y-3">
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 sm:gap-2.5">
              <button type="button" data-fc-rate="again" class="min-h-[52px] p-2.5 sm:p-3 rounded-xl border border-rose-500/40 bg-rose-500/10 hover:bg-rose-500/20 active:scale-[0.98] text-rose-600 dark:text-rose-300 transition text-center"><div class="text-xs font-bold"><span class="hidden sm:inline">1 · </span>Again</div><div class="text-[10px] opacity-80">2x Recovery</div></button>
              <button type="button" data-fc-rate="hard" class="min-h-[52px] p-2.5 sm:p-3 rounded-xl border border-amber-500/40 bg-amber-500/10 hover:bg-amber-500/20 active:scale-[0.98] text-amber-600 dark:text-amber-300 transition text-center"><div class="text-xs font-bold"><span class="hidden sm:inline">2 · </span>Hard</div><div class="text-[10px] opacity-80">Keep Learning</div></button>
              <button type="button" data-fc-rate="good" class="min-h-[52px] p-2.5 sm:p-3 rounded-xl border border-indigo-500/40 bg-indigo-500/10 hover:bg-indigo-500/20 active:scale-[0.98] text-indigo-600 dark:text-indigo-300 transition text-center"><div class="text-xs font-bold"><span class="hidden sm:inline">3 · </span>Good</div><div class="text-[10px] opacity-80">3x → Quiz</div></button>
              <button type="button" data-fc-rate="best" class="min-h-[52px] p-2.5 sm:p-3 rounded-xl border border-emerald-500/40 bg-emerald-500/10 hover:bg-emerald-500/20 active:scale-[0.98] text-emerald-600 dark:text-emerald-300 transition text-center"><div class="text-xs font-bold"><span class="hidden sm:inline">4 · </span>Best</div><div class="text-[10px] opacity-80">1x → Quiz</div></button>
            </div>
            <div class="flex items-center justify-between gap-2 text-xs">
              <div class="flex items-center gap-2 w-full sm:w-auto">
                <button type="button" id="fc-btn-prev" class="flex-1 sm:flex-none px-3 py-2 sm:py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">← Prev</button>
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
            <div class="flex flex-wrap items-center gap-x-4 gap-y-2">
              <label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="showIPA" ${prefs.showIPA ? 'checked' : ''} class="accent-amber-500" /><span>IPA</span></label>
              <label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="showGender" ${prefs.showGender ? 'checked' : ''} class="accent-amber-500" /><span>Gender Tags</span></label>
              <label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="maskArticles" ${prefs.maskArticles ? 'checked' : ''} class="accent-amber-500" /><span>Mask Articles</span></label>
              <label class="inline-flex items-center gap-1.5 cursor-pointer"><input type="checkbox" data-pref="immersionB1Plus" ${prefs.immersionB1Plus ? 'checked' : ''} class="accent-indigo-500" /><span>B1+ Immersion</span></label>
              <div class="sm:ml-auto flex items-center gap-1.5">
                <span class="text-slate-400">Batch:</span>
                <select id="fc-batch-size" class="px-2 py-1 rounded-md bg-slate-100 dark:bg-slate-900 border border-slate-300 dark:border-slate-700 text-xs">
                  ${[20, 50, 100, 250].map((n) => `<option value="${n}" ${Number(prefs.batchSize) === n ? 'selected' : ''}>${n}</option>`).join('')}
                </select>
              </div>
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
      const batchSel = document.getElementById('fc-batch-size');
      if (batchSel) batchSel.onchange = () => { VV.state.prefs.batchSize = Number(batchSel.value); VV.saveState(); this.open(); };

      const toggleCtrl = document.getElementById('fc-btn-toggle-controls');
      if (toggleCtrl) toggleCtrl.onclick = () => { this.mobileControlsOpen = !this.mobileControlsOpen; this.render(); };

      const inner = document.getElementById('fc-card-inner');
      if (inner) {
        inner.onclick = (e) => {
          if (this._justSwiped) return;
          if (!e.target.closest('button')) this.flip();
        };
        if (typeof inner.addEventListener === 'function') {
          let sx = 0, sy = 0, tracking = false;
          inner.addEventListener('touchstart', (e) => {
            if (!e.touches || e.touches.length !== 1) { tracking = false; return; }
            sx = e.touches[0].clientX;
            sy = e.touches[0].clientY;
            tracking = true;
          }, { passive: true });
          inner.addEventListener('touchcancel', () => { tracking = false; }, { passive: true });
          inner.addEventListener('touchend', (e) => {
            if (!tracking || !e.changedTouches || !e.changedTouches.length) return;
            tracking = false;
            const dx = e.changedTouches[0].clientX - sx;
            const dy = e.changedTouches[0].clientY - sy;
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
      const speakWord = () => { if (card) VV.tts.speak(card.article ? `${card.article} ${card.word}` : card.word, card.lang); };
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
      document.querySelectorAll('[data-fc-rate]').forEach((b) => { b.onclick = () => this.rate(b.dataset.fcRate); });
    }
  };'''


MOBILE_EXPLORER_BLOCK = r'''  VV.explorerApp = {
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
                <span class="font-bold text-sm">${c.article ? `<span class="font-normal text-slate-400">${VV.escapeHtml(c.article)} </span>` : ''}${VV.escapeHtml(c.word)}</span>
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
                  <span class="font-serif font-bold text-base">${c.article ? `<span class="font-normal text-slate-400">${VV.escapeHtml(c.article)} </span>` : ''}${VV.escapeHtml(c.word)}</span>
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
  };'''


MOBILE_ANALYTICS_BLOCK = r'''  VV.analyticsApp = {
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
              <a href="/${slug}/verbs" data-vv-link="/${slug}/verbs" class="text-xs font-bold text-amber-500 hover:underline">Drill →</a>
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

      document.querySelectorAll('[data-ana-exam]').forEach((b) => {
        b.onclick = () => { VV.router.navigate(`/${slug}/exams/${b.dataset.anaExam.toLowerCase()}`); };
      });
    }
  };'''


def patch_app_core():
    core = CORE_PATH.read_text(encoding="utf-8")

    fc_pat = re.compile(
        r"  /\* Unicode-safe word/stem highlighter[\s\S]*?(?=\n\n  /\* -{10,}\n   \* 25-CARD CHECKPOINT QUIZ)"
    )
    core, n1 = fc_pat.subn(lambda _m: MOBILE_FLASHCARDS_BLOCK, core, count=1)
    if n1 != 1:
        raise RuntimeError("Could not locate VV.flashcardsApp block in js/app-core.js")

    ex_pat = re.compile(
        r"  VV\.explorerApp = \{[\s\S]*?(?=\n\n  VV\.masteryApp = \{)"
    )
    core, n2 = ex_pat.subn(lambda _m: MOBILE_EXPLORER_BLOCK, core, count=1)
    if n2 != 1:
        raise RuntimeError("Could not locate VV.explorerApp block in js/app-core.js")

    ana_pat = re.compile(
        r"  VV\.analyticsApp = \{[\s\S]*?(?=\n\n  /\* -{10,}\n   \* GLOBAL WIRING)"
    )
    core, n3 = ana_pat.subn(lambda _m: MOBILE_ANALYTICS_BLOCK, core, count=1)
    if n3 != 1:
        raise RuntimeError("Could not locate VV.analyticsApp block in js/app-core.js")

    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Upgraded js/app-core.js (Mobile Flashcards + Swipe, Mobile Explorer Cards, Mobile Analytics)")


def bump_sw():
    sw = SW_PATH.read_text(encoding="utf-8")
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Bumped sw.js cache version to verbavia-{CACHE_TAG}")


MOBILE_E2E_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('MOBILE QA FAILED: ' + m); };
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;

const rendered = {};
const listeners = {};
const cardInnerStub = {
  classList: { toggle: () => {} },
  addEventListener: (ev, fn) => { listeners[ev] = fn; }
};
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: (id) => {
    if (id === 'fc-card-inner') return cardInnerStub;
    return {
      set innerHTML(v) { rendered[id] = v; },
      get innerHTML() { return rendered[id] || ''; },
      classList: { toggle: () => {}, add: () => {}, remove: () => {} }
    };
  }
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/data-vocab.js');
require('C:/VerbaVia/js/data-verbs.js');
require('C:/VerbaVia/js/data-exams.js');
require('C:/VerbaVia/js/app-core.js');
require('C:/VerbaVia/js/app-exams.js');
const VV = global.VV;

// 1. Mobile flashcard render + swipe navigation test
VV.flashcardsApp.queue = [
  { id: 'fr-a1-0001', lang: 'fr', level: 'A1', word: 'bonjour', pos: 'interj', ipa: '/bɔ̃.ʒuʁ/', meaning: 'hello', example: 'Bonjour tout le monde.', exampleEn: 'Hello everyone.', explanation: 'Standard daytime greeting.' },
  { id: 'fr-a1-0002', lang: 'fr', level: 'A1', word: 'merci', pos: 'interj', ipa: '/mɛʁ.si/', meaning: 'thank you', example: 'Merci pour votre aide.', exampleEn: 'Thank you for your help.', explanation: 'Universal expression of thanks.' }
];
VV.flashcardsApp.index = 0;
VV.flashcardsApp.totalDeckCards = 800;
VV.flashcardsApp.render();

const fcHtml = rendered['view-flashcards'] || '';
assert(fcHtml.includes('fc-btn-toggle-controls'), 'Missing collapsible mobile filter toggle');
assert(fcHtml.includes('Tap card to flip'), 'Missing mobile touch flip cue');
assert(typeof listeners.touchstart === 'function' && typeof listeners.touchend === 'function', 'Swipe handlers not attached');

// Simulate horizontal swipe left -> advances to card index 1
listeners.touchstart({ touches: [{ clientX: 280, clientY: 200 }] });
listeners.touchend({ changedTouches: [{ clientX: 160, clientY: 210 }] });
assert(VV.flashcardsApp.index === 1, 'Swipe left did not advance to Next card');

// Simulate vertical scroll gesture -> must NOT change card
listeners.touchstart({ touches: [{ clientX: 200, clientY: 320 }] });
listeners.touchend({ changedTouches: [{ clientX: 170, clientY: 160 }] });
assert(VV.flashcardsApp.index === 1, 'Vertical scroll mistakenly triggered swipe');

// 2. Explorer mobile stacked cards + Analytics mobile readiness cards
VV.ManifestCache = { fr: { A1: 800, A2: 900, B1: 1600, B2: 2400, C1: 4600, C2: 6700 } };
(async () => {
  await VV.explorerApp.render();
  const expHtml = rendered['view-all-cards'] || '';
  assert(expHtml.includes('sm:hidden space-y-2.5') && expHtml.includes('Study Card'), 'Missing mobile Explorer cards');
  assert(expHtml.includes('hidden sm:block'), 'Missing desktop Explorer table');

  await VV.analyticsApp.render();
  const anaHtml = rendered['view-analytics'] || '';
  assert(anaHtml.includes('hidden sm:inline'), 'Missing mobile cadence date thinning');
  assert(anaHtml.includes('sm:hidden p-3 space-y-2'), 'Missing mobile Exam Readiness cards');

  console.log('[PASS] Batch 6 Mobile QA PASSED: bottom dock, swipe gestures, collapsible filters, mobile Explorer & Analytics verified!');
})().catch((e) => { console.error(e); process.exit(1); });
'''


def verify_all():
    html = INDEX_PATH.read_text(encoding="utf-8")
    if "viewport-fit=cover" not in html or 'id="vv-mobile-dock"' not in html:
        raise RuntimeError("index.html missing viewport-fit=cover or #vv-mobile-dock")
    print("[PASS] index.html mobile viewport & #vv-mobile-dock verified")

    for rel in ("sw.js", "js/state.js", "js/data-vocab.js", "js/data-verbs.js", "js/data-exams.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", MOBILE_E2E_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Mobile E2E failed:\n{ut.stderr}")


def main():
    patch_index_html()
    patch_css()
    patch_app_core()
    bump_sw()
    verify_all()
    print(f"\n=== BATCH 6 COMPLETE — MOBILE OVERHAUL READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()