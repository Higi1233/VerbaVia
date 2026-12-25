#!/usr/bin/env python3
r"""
VerbaVia Batch 4: Card Anatomy, Senses Pills, Highlighted Examples, Checkpoint & UI Overhaul
- Polishes ~35 core A1/A2 function-word examples + es-b2-0411 article (100% ID-safe).
- Upgrades css/app.css with CSS-Grid auto-height 3D flip cards & target-word highlighting.
- Upgrades js/app-core.js: scholarly flashcard front/back, senses pills, Unicode-safe example
  highlighting, E/P shortcuts, enriched Checkpoint quiz & All-Card Explorer, clickable brand logo.
- Bumps index.html & sw.js cache tags to 20261225b4 and runs syntax + render unit tests.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
DECKS_DIR = ROOT / "decks"
CSS_PATH = ROOT / "css" / "app.css"
CORE_PATH = ROOT / "js" / "app-core.js"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261225b4"

# Natural everyday A1/A2 sentences for core function words (ID-safe in-place polish)
CURATED_EXAMPLES = {
    "fr": {
        ("pendant", "prep"): ("J'ai beaucoup lu pendant les vacances d'\u00e9t\u00e9.", "I read a lot during the summer holidays."),
        ("durant", "prep"): ("Il a travaill\u00e9 \u00e0 Lyon durant trois ann\u00e9es.", "He worked in Lyon for three years."),
        ("en", "prep"): ("Nous partons en France en train demain matin.", "We are leaving for France by train tomorrow morning."),
        ("pas", "adv"): ("Je ne comprends pas encore cette r\u00e8gle.", "I do not understand this rule yet."),
        ("plus", "adv"): ("Ce quartier est plus calme que le centre-ville.", "This neighborhood is quieter than the city center."),
        ("mon", "det"): ("Mon ami habite pr\u00e8s de la gare centrale.", "My friend lives near the central station."),
        ("que de", "adv"): ("Que de monde sur la place ce soir !", "What a huge crowd in the square tonight!"),
        ("\u00e0 la", "prep"): ("Nous nous retrouvons \u00e0 la biblioth\u00e8que \u00e0 midi.", "We are meeting at the library at noon."),
        ("\u00e0 les", "prep"): ("Il cherche \u00e0 les convaincre avant le vote.", "He is trying to convince them before the vote."),
        ("de un", "adv"): ("De un, c'est trop cher ; de deux, c'est trop loin.", "First of all, it is too expensive; secondly, it is too far."),
        ("pas de", "prep"): ("Je n'ai pas de monnaie sur moi aujourd'hui.", "I don't have any change on me today."),
        ("sur", "prep"): ("Les cl\u00e9s sont pos\u00e9es sur la table de la cuisine.", "The keys are resting on the kitchen table."),
        ("sans", "prep"): ("Elle boit toujours son caf\u00e9 sans sucre.", "She always drinks her coffee without sugar."),
        ("avec", "prep"): ("Je vais au cin\u00e9ma avec mes coll\u00e8gues ce soir.", "I am going to the cinema with my colleagues tonight."),
        ("pour", "prep"): ("J'ai achet\u00e9 ce livre pour mon fr\u00e8re.", "I bought this book for my brother."),
        ("dans", "prep"): ("Le passeport est dans la poche de mon manteau.", "The passport is in my coat pocket."),
        ("vers", "prep"): ("Nous marchons vers la mer en fin d'apr\u00e8s-midi.", "We are walking toward the sea in the late afternoon."),
        ("car", "conj"): ("Nous restons \u00e0 la maison car il pleut fort.", "We are staying home because it is raining heavily."),
    },
    "de": {
        ("und", "conj"): ("Ich trinke morgens Kaffee und lese die Zeitung.", "I drink coffee in the morning and read the newspaper."),
        ("in", "prep"): ("Meine Familie wohnt seit zehn Jahren in M\u00fcnchen.", "My family has lived in Munich for ten years."),
        ("auf", "prep"): ("Das Buch liegt noch auf dem Schreibtisch.", "The book is still lying on the desk."),
        ("f\u00fcr", "prep"): ("Dieses Geschenk ist f\u00fcr meine j\u00fcngere Schwester.", "This gift is for my younger sister."),
        ("mit", "prep"): ("Er f\u00e4hrt jeden Morgen mit dem Zug zur Arbeit.", "He takes the train to work every morning."),
        ("von", "prep"): ("Ich habe heute eine Nachricht von meinem Bruder bekommen.", "I received a message from my brother today."),
        ("zu", "prep"): ("Am Wochenende fahren wir zu unseren Gro\u00dfeltern.", "On the weekend we are going to our grandparents'."),
        ("ohne", "prep"): ("Ohne deine Hilfe h\u00e4tte ich das nicht geschafft.", "Without your help I would not have managed that."),
        ("seit", "prep"): ("Sie lernt seit zwei Jahren sehr flei\u00dfig Deutsch.", "She has been studying German very diligently for two years."),
        ("aus", "prep"): ("Mein Kollege kommt urspr\u00fcnglich aus \u00d6sterreich.", "My colleague originally comes from Austria."),
        ("nicht", "adv"): ("Heute habe ich leider nicht genug Zeit.", "Unfortunately I do not have enough time today."),
        ("w\u00e4hrend", "prep"): ("W\u00e4hrend der Pause sprechen wir kurz \u00fcber den Plan.", "During the break we will briefly talk about the plan."),
        ("trotz", "prep"): ("Trotz des starken Regens gehen wir spazieren.", "Despite the heavy rain we are going for a walk."),
        ("wegen", "prep"): ("Wegen des Staus kamen wir zehn Minuten zu sp\u00e4t.", "Because of the traffic jam we arrived ten minutes late."),
        ("den", "pron"): ("Das ist der Film, den wir gestern gesehen haben.", "That is the movie that we watched yesterday."),
        ("sie", "pron"): ("Sie arbeitet als \u00c4rztin in einem gro\u00dfen Krankenhaus.", "She works as a doctor in a large hospital."),
    },
    "es": {
        ("de", "prep"): ("Mi profesora es de Sevilla y vive cerca del parque.", "My teacher is from Seville and lives near the park."),
        ("en", "prep"): ("Trabajo en una oficina peque\u00f1a en el centro.", "I work in a small office downtown."),
        ("para", "prep"): ("Estudio espa\u00f1ol todos los d\u00edas para trabajar en Madrid.", "I study Spanish every day in order to work in Madrid."),
        ("por", "prep"): ("Caminamos por el parque durante casi una hora.", "We walked through the park for almost an hour."),
        ("se", "pron"): ("En esta librer\u00eda se venden muchos libros antiguos.", "Many old books are sold in this bookstore."),
        ("ya", "adv"): ("Ya he terminado todos los ejercicios de gram\u00e1tica.", "I have already finished all the grammar exercises."),
        ("bien", "adv"): ("Tu pronunciaci\u00f3n suena muy bien hoy.", "Your pronunciation sounds very good today."),
        ("bajo", "prep"): ("El gato duerme tranquilamente bajo la mesa.", "The cat is sleeping peacefully under the table."),
        ("sobre", "prep"): ("Dej\u00e9 las gafas sobre la mesa del sal\u00f3n.", "I left my glasses on the living room table."),
        ("ante", "prep"): ("Debemos mantener la calma ante los problemas.", "We must stay calm in the face of problems."),
        ("sin", "prep"): ("Prefiero salir temprano sin prisas.", "I prefer to leave early without rushing."),
        ("durante", "prep"): ("Llov\u00eda mucho durante toda la semana pasada.", "It rained a lot throughout all of last week."),
        ("para que", "conj"): ("Te lo explico despacio para que lo entiendas bien.", "I am explaining it slowly so that you understand it well."),
        ("a la", "prep"): ("Gira a la derecha despu\u00e9s del segundo sem\u00e1foro.", "Turn right after the second traffic light."),
    },
}


def polish_core_examples():
    updated = 0
    for lang, ex_map in CURATED_EXAMPLES.items():
        for lvl in ("a1", "a2", "b1", "b2"):
            fp = DECKS_DIR / lang / f"{lvl}.json"
            if not fp.exists():
                continue
            cards = json.loads(fp.read_text(encoding="utf-8"))
            snap = [(c.get("id"), c.get("word")) for c in cards]
            changed = False
            for c in cards:
                cid = c.get("id")
                w = str(c.get("word") or "").strip().lower()
                pos = str(c.get("pos") or "").strip().lower()
                pos_norm = {"adverb": "adv", "conjunction": "conj", "adjective": "adj", "preposition": "prep", "pronoun": "pron"}.get(pos, pos)

                if cid == "es-b2-0411" and c.get("article") == "la":
                    c["article"] = ""
                    c["gender"] = "expr"
                    changed = True
                    updated += 1

                if (w, pos_norm) in ex_map and lvl in ("a1", "a2"):
                    ex_tx, ex_en = ex_map[(w, pos_norm)]
                    if c.get("example") != ex_tx or c.get("exampleEn") != ex_en:
                        c["example"] = ex_tx
                        c["exampleEn"] = ex_en
                        changed = True
                        updated += 1

            if changed:
                if [(c.get("id"), c.get("word")) for c in cards] != snap:
                    raise RuntimeError(f"ID/word shift in {fp}")
                fp.write_text(json.dumps(cards, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"[OK] Polished {updated} core A1/A2 function-word examples & es-b2-0411 article (0 ID shifts)")


BATCH4_CSS = """
/* === BATCH 4: Auto-Height 3D Cards, Scholarly Highlights & Clean Scrollbars === */
.no-scrollbar::-webkit-scrollbar {
  display: none;
}
.no-scrollbar {
  -ms-overflow-style: none;
  scrollbar-width: none;
}
.card-scene {
  perspective: 1400px;
}
.card-inner {
  display: grid !important;
  grid-template-columns: 1fr;
  width: 100%;
  min-height: 360px;
  transform-style: preserve-3d;
  transition: transform 0.52s cubic-bezier(0.22, 1, 0.36, 1);
  cursor: pointer;
}
.card-inner.is-flipped {
  transform: rotateY(180deg);
}
.card-face {
  position: relative !important;
  inset: auto !important;
  grid-area: 1 / 1;
  width: 100%;
  min-height: 360px;
  backface-visibility: hidden;
  -webkit-backface-visibility: hidden;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.card-back {
  transform: rotateY(180deg);
}
.vv-ex-hl {
  background: transparent;
  color: #f59e0b;
  font-weight: 700;
  text-decoration: underline;
  text-decoration-color: rgba(245, 158, 11, 0.45);
  text-underline-offset: 3px;
}
html:not(.dark) .vv-ex-hl {
  color: #b45309;
  text-decoration-color: rgba(180, 83, 9, 0.45);
}
.vv-sense-pill {
  display: inline-flex;
  align-items: center;
  padding: 0.22rem 0.6rem;
  border-radius: 9999px;
  font-size: 0.72rem;
  line-height: 1.2;
  border: 1px solid rgba(245, 158, 11, 0.28);
  background: rgba(245, 158, 11, 0.08);
  color: #fcd34d;
}
html:not(.dark) .vv-sense-pill {
  border-color: rgba(217, 119, 6, 0.3);
  background: rgba(245, 158, 11, 0.1);
  color: #92400e;
}
"""


def patch_css():
    css = CSS_PATH.read_text(encoding="utf-8")
    marker = "/* === BATCH 4: Auto-Height 3D Cards"
    if marker in css:
        css = css[:css.index(marker)].rstrip() + "\n" + BATCH4_CSS.lstrip()
    else:
        css = css.rstrip() + "\n\n" + BATCH4_CSS.lstrip()
    CSS_PATH.write_text(css, encoding="utf-8", newline="\n")
    print("[OK] Upgraded css/app.css (CSS-Grid auto-height 3D cards, sense pills, word highlight)")


NEW_FLASHCARDS_BLOCK = r'''  /* Unicode-safe word/stem highlighter for example sentences (XSS-safe) */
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

    // 1. Exact phrase / word match
    let spans = tryMatch(escRe(target));

    // 2. Inflected stem match for single-word lemmas (len >= 5)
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
            <p class="text-sm text-slate-500 dark:text-slate-400">${cpCount > 0 ? `You have ${cpCount} card(s) waiting in your ${meta.name} Checkpoint Queue.` : 'Try switching filters or selecting another CEFR level (A1\u2013C2).'}</p>
            <div class="flex justify-center gap-2">
              <button type="button" id="fc-btn-reset-filter" class="px-4 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white">Show All Cards</button>
              ${cpCount > 0 ? '<button type="button" id="fc-btn-start-cp-empty" class="px-4 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950">Take Checkpoint Quiz Now</button>' : ''}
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
            ? '<span class="px-2 py-0.5 rounded bg-amber-500/20 text-amber-500 font-mono text-xl mr-1.5">[___]</span>'
            : `<span class="text-slate-400 mr-1.5 font-normal">${VV.escapeHtml(card.article)}</span>`)
          : '';

        const statusBadge = {
          new: '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-slate-500/15 text-slate-400">NEW</span>',
          learning: `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-indigo-500/15 text-indigo-400">LEARNING (${rec.goodCount}/${VV.GOOD_TO_QUALIFY})</span>`,
          recovery: `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-rose-500/15 text-rose-400">2x RECOVERY (${rec.recoveryLeft} left)</span>`,
          pending: '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-amber-500/20 text-amber-500 border border-amber-500/35">PENDING CHECKPOINT</span>',
          mastered: '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-emerald-500/15 text-emerald-400">MASTERED</span>'
        }[rec.status] || '';

        // Gender badge ONLY for nouns; non-nouns show POS once below IPA (zero duplicate badges)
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
               <div class="font-serif text-2xl sm:text-[1.75rem] leading-snug font-bold text-amber-500">${VV.escapeHtml(card.meaning)}</div>
               ${sensesHtml}
             </div>`
          : `<div class="rounded-xl border border-indigo-500/30 bg-indigo-500/10 p-3.5 flex flex-wrap items-center justify-between gap-2">
               <div class="space-y-0.5">
                 <div class="text-[11px] font-mono font-bold text-indigo-400 uppercase tracking-wider">B1+ Immersion Mode</div>
                 <div class="text-xs text-slate-500 dark:text-slate-300">Infer the meaning from the example & grammar cue below.</div>
               </div>
               <button type="button" id="fc-btn-peek-en" class="px-3.5 py-1.5 rounded-lg text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400 transition">Peek EN (P)</button>
             </div>`;

        const exampleBlock = card.example
          ? `<div class="rounded-xl bg-slate-50 dark:bg-slate-950/80 border border-slate-200/90 dark:border-slate-800 p-4 space-y-2">
               <div class="flex items-center justify-between gap-2">
                 <span class="text-[10px] font-mono uppercase tracking-widest text-slate-400">In Context</span>
                 <button type="button" id="fc-btn-speak-ex" class="px-2.5 py-1 rounded-lg text-[11px] font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Play Example (E)</button>
               </div>
               <p class="text-sm sm:text-[15px] font-medium leading-relaxed text-slate-800 dark:text-slate-100">${VV.highlightWordInExample(card.example, card.word)}</p>
               ${(showEnglish && card.exampleEn) ? `<p class="text-xs text-slate-500 dark:text-slate-400 italic leading-relaxed">${VV.escapeHtml(card.exampleEn)}</p>` : ''}
             </div>`
          : '';

        const explBlock = explText
          ? `<div class="rounded-xl border border-amber-500/25 bg-amber-500/[0.06] dark:bg-amber-500/[0.07] px-3.5 py-2.5 space-y-1">
               <div class="text-[10px] font-mono uppercase tracking-widest text-amber-600 dark:text-amber-400 font-bold">Grammar & Usage</div>
               <p class="text-xs text-slate-700 dark:text-slate-200 leading-relaxed">${VV.escapeHtml(explText)}</p>
             </div>`
          : '';

        cardHtml = `
          <div class="card-scene max-w-3xl mx-auto">
            <div class="h-1 rounded-full bg-slate-200/70 dark:bg-slate-800/80 overflow-hidden mb-2.5">
              <div class="h-full rounded-full bg-gradient-to-r from-amber-500 to-indigo-500 transition-all duration-300" style="width:${batchPct}%"></div>
            </div>
            <div id="fc-card-inner" class="card-inner ${this.flipped ? 'is-flipped' : ''}">
              <!-- FRONT FACE -->
              <div class="card-face rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-editorial-card p-6 sm:p-8 shadow-lg">
                <div class="flex flex-wrap items-center justify-between gap-2">
                  <div class="flex flex-wrap items-center gap-2">
                    <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-amber-500/15 text-amber-500">${lang.toUpperCase()} ${level}</span>
                    ${statusBadge}
                    ${frontGenderTag}
                  </div>
                  <span class="text-xs font-mono text-slate-400">Batch ${this.index + 1}/${this.queue.length} · Deck ${this.totalDeckCards.toLocaleString()}</span>
                </div>
                <div class="text-center space-y-3 py-8">
                  <div class="font-serif text-3xl sm:text-5xl font-bold tracking-tight">${displayArticle}${VV.escapeHtml(card.word)}</div>
                  ${prefs.showIPA && card.ipa ? `<div class="font-mono text-sm text-indigo-500 dark:text-indigo-300">${VV.escapeHtml(card.ipa)}</div>` : ''}
                  ${posLabel ? `<div class="text-[11px] font-mono uppercase tracking-[0.2em] text-slate-400">${VV.escapeHtml(posLabel)}</div>` : ''}
                  <div class="pt-2">
                    <button type="button" id="fc-btn-speak-front" class="px-4 py-1.5 rounded-full text-xs font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Pronounce (${meta.bcp47})</button>
                  </div>
                </div>
                <div class="text-center text-[11px] text-slate-400">Click card or press <kbd class="px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono">Space</kbd> to flip</div>
              </div>

              <!-- BACK FACE (SCHOLARLY ANATOMY) -->
              <div class="card-face card-back rounded-2xl border border-amber-500/45 bg-white dark:bg-editorial-card p-5 sm:p-7 shadow-lg gap-4">
                <div class="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-slate-200/70 dark:border-slate-800/80">
                  <div class="flex flex-wrap items-center gap-2">
                    <span class="font-serif font-bold text-base sm:text-lg">${hasArticle ? `<span class="text-slate-400 font-normal mr-1">${VV.escapeHtml(card.article)}</span>` : ''}${VV.escapeHtml(card.word)}</span>
                    ${backTag}
                    ${prefs.showIPA && card.ipa ? `<span class="font-mono text-xs text-indigo-500 dark:text-indigo-300">${VV.escapeHtml(card.ipa)}</span>` : ''}
                  </div>
                  <button type="button" id="fc-btn-speak-word-back" class="px-2.5 py-1 rounded-lg text-[11px] font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Word Audio (A)</button>
                </div>

                <div class="space-y-3.5 my-auto">
                  ${meaningBlock}
                  ${exampleBlock}
                  ${explBlock}
                </div>

                <div class="text-center text-[11px] text-slate-400 pt-1">Rate recall below (Keys <kbd class="px-1 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono">1</kbd>\u2013<kbd class="px-1 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono">4</kbd>)</div>
              </div>
            </div>
          </div>

          <div class="max-w-3xl mx-auto space-y-3">
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
              <button type="button" data-fc-rate="again" class="p-3 rounded-xl border border-rose-500/40 bg-rose-500/10 hover:bg-rose-500/20 text-rose-600 dark:text-rose-300 transition text-center"><div class="text-xs font-bold">1 · Again</div><div class="text-[10px] opacity-80">2x Recovery Queue</div></button>
              <button type="button" data-fc-rate="hard" class="p-3 rounded-xl border border-amber-500/40 bg-amber-500/10 hover:bg-amber-500/20 text-amber-600 dark:text-amber-300 transition text-center"><div class="text-xs font-bold">2 · Hard</div><div class="text-[10px] opacity-80">Keep in Learning</div></button>
              <button type="button" data-fc-rate="good" class="p-3 rounded-xl border border-indigo-500/40 bg-indigo-500/10 hover:bg-indigo-500/20 text-indigo-600 dark:text-indigo-300 transition text-center"><div class="text-xs font-bold">3 · Good</div><div class="text-[10px] opacity-80">3x Good → Checkpoint</div></button>
              <button type="button" data-fc-rate="best" class="p-3 rounded-xl border border-emerald-500/40 bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-600 dark:text-emerald-300 transition text-center"><div class="text-xs font-bold">4 · Best</div><div class="text-[10px] opacity-80">1x Best → Checkpoint</div></button>
            </div>
            <div class="flex flex-wrap items-center justify-between gap-2 text-xs">
              <div class="flex items-center gap-2">
                <button type="button" id="fc-btn-prev" class="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">← Prev</button>
                <button type="button" id="fc-btn-next" class="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Next →</button>
                <button type="button" id="fc-btn-shuffle" class="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-indigo-500 transition">Shuffle</button>
              </div>
              <span class="text-[11px] text-slate-400">Space Flip · A Word · E Example · G Mask · P Peek</span>
            </div>
          </div>`;
      }

      root.innerHTML = `
        <div class="flex flex-wrap items-end justify-between gap-3">
          <div>
            <p class="text-xs font-mono uppercase tracking-widest text-amber-500">3D Flashcard Studio · /${VV.router.slugFor(lang)}/${level.toLowerCase()}</p>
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
      const inner = document.getElementById('fc-card-inner');
      if (inner) inner.onclick = (e) => { if (!e.target.closest('button')) this.flip(); };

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

NEW_CHECKPOINT_BLOCK = r'''  VV.checkpointApp = {
    questions: [], index: 0, passedIds: [], missedIds: [], answered: false, chosen: null,

    async start(resumeDraft) {
      if (resumeDraft && Array.isArray(resumeDraft.questions) && resumeDraft.questions.length) {
        this.questions = resumeDraft.questions;
        this.index = resumeDraft.index || 0;
        this.passedIds = Array.isArray(resumeDraft.passedIds) ? resumeDraft.passedIds : [];
        this.missedIds = Array.isArray(resumeDraft.missedIds) ? resumeDraft.missedIds : [];
        this.answered = false; this.chosen = null;
        VV.openModal('modal-checkpoint'); this.render(); return;
      }

      const pendingIds = VV.getCheckpointIds(VV.getLang()).slice(0, VV.CHECKPOINT_TARGET);
      if (!pendingIds.length) {
        VV.toast('No cards ready for Checkpoint yet. Rate cards Best (1x) or Good (3x) first.', 'warn');
        return;
      }

      const decksToLoad = new Set([`${VV.getLang()}:${VV.getLevel()}`]);
      pendingIds.forEach((id) => {
        const parts = String(id).split('-');
        if (parts.length >= 2 && VV.LANG_META[parts[0]]) decksToLoad.add(`${parts[0]}:${parts[1].toUpperCase()}`);
      });

      const loaded = await Promise.all(Array.from(decksToLoad).map((k) => { const [l, lv] = k.split(':'); return VV.loadDeck(l, lv); }));
      const cardsByLang = {}; const byId = {};
      loaded.forEach((d) => d.cards.forEach((c) => {
        byId[c.id] = c;
        if (!cardsByLang[c.lang]) cardsByLang[c.lang] = [];
        cardsByLang[c.lang].push(c);
      }));

      const sourceCards = pendingIds.map((id) => byId[id]).filter(Boolean);
      if (!sourceCards.length) return VV.toast('Pending cards could not be loaded.', 'error');

      this.questions = sourceCards.map((card) => {
        const sameLangPool = cardsByLang[card.lang] || sourceCards;
        const blocked = new Set([String(card.meaning || '').toLowerCase()]);
        (card.senses || []).forEach((s) => blocked.add(String(s || '').toLowerCase()));
        const distractors = []; let tries = 0;
        while (distractors.length < 3 && tries < 100 && sameLangPool.length > 3) {
          const cand = sameLangPool[Math.floor(Math.random() * sameLangPool.length)];
          const cm = cand && String(cand.meaning || '').trim();
          const cml = cm ? cm.toLowerCase() : '';
          if (cand && cand.id !== card.id && cm && !blocked.has(cml)) {
            blocked.add(cml);
            distractors.push(cm);
          }
          tries += 1;
        }
        return {
          cardId: card.id,
          lang: card.lang,
          rawWord: card.word,
          word: card.article ? `${card.article} ${card.word}` : card.word,
          pos: card.pos || '',
          ipa: card.ipa || '',
          example: card.example || '',
          exampleEn: card.exampleEn || '',
          explanation: card.explanation || card.note || '',
          answer: card.meaning,
          options: [card.meaning, ...distractors].sort(() => Math.random() - 0.5)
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
      this.answered = true; this.chosen = opt;
      if (opt === q.answer) { this.passedIds.push(q.cardId); if (VV.sfx) VV.sfx.play('correct'); }
      else { this.missedIds.push(q.cardId); if (VV.sfx) VV.sfx.play('wrong'); }
      VV.saveCheckpointDraft({ questions: this.questions, index: this.index, passedIds: this.passedIds, missedIds: this.missedIds });
      this.render();
    },

    next() {
      this.index += 1; this.answered = false; this.chosen = null;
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
        VV.finalizeCheckpoint(this.passedIds, this.missedIds);
        if (VV.sfx) VV.sfx.play(passedCount > 0 ? 'mastered' : 'wrong');

        body.innerHTML = `
          <div class="text-center py-4 space-y-4">
            <div class="font-serif text-4xl font-bold ${pct >= 70 ? 'text-emerald-500' : 'text-amber-500'}">${pct}%</div>
            <div class="text-sm font-semibold">
              <span class="text-emerald-500">${passedCount} verified → Mastered</span>
              ${missedCount ? ` · <span class="text-rose-500">${missedCount} missed → 2x Recovery</span>` : ''}
            </div>
            <p class="text-xs text-slate-500 dark:text-slate-400">Only cards recalled accurately in this checkpoint have been promoted to Mastered.</p>
            <button type="button" id="cp-btn-done" class="px-5 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950">Continue Studying</button>
          </div>`;
        const done = document.getElementById('cp-btn-done');
        if (done) done.onclick = () => { VV.closeModal('modal-checkpoint'); if (VV.currentView === 'flashcards') VV.flashcardsApp.open(); else if (VV.currentView === 'home') VV.renderHome(); };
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

      const feedbackBox = this.answered && (q.example || q.explanation)
        ? `<div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/90 dark:bg-slate-950/75 p-3.5 space-y-1.5 text-xs">
             ${q.example ? `<p class="font-medium text-slate-800 dark:text-slate-100">${VV.highlightWordInExample(q.example, q.rawWord || q.word)}</p>` : ''}
             ${q.exampleEn ? `<p class="italic text-slate-500 dark:text-slate-400">${VV.escapeHtml(q.exampleEn)}</p>` : ''}
             ${q.explanation ? `<p class="text-[11px] text-amber-600 dark:text-amber-300 pt-1 border-t border-slate-200/70 dark:border-slate-800">${VV.escapeHtml(q.explanation)}</p>` : ''}
           </div>`
        : '';

      body.innerHTML = `
        <div class="flex items-center justify-between text-xs text-slate-400 font-mono"><span>Card ${this.index + 1} / ${this.questions.length}</span><span>Verified: ${this.passedIds.length}</span></div>
        <div class="rounded-xl bg-slate-50 dark:bg-slate-950/70 border border-slate-200 dark:border-slate-800 p-5 text-center space-y-1.5">
          <div class="font-serif text-2xl font-bold">${VV.escapeHtml(q.word)}</div>
          <div class="flex items-center justify-center gap-2 text-xs">
            ${q.ipa ? `<span class="font-mono text-indigo-400">${VV.escapeHtml(q.ipa)}</span>` : ''}
            ${q.pos ? `<span class="px-1.5 py-0.5 rounded bg-slate-200/70 dark:bg-slate-800 font-mono text-[10px] uppercase text-slate-500 dark:text-slate-400">${VV.escapeHtml(q.pos)}</span>` : ''}
          </div>
        </div>
        <div class="space-y-2">${optsHtml}</div>
        ${feedbackBox}
        ${this.answered ? '<div class="flex items-center justify-between pt-1"><button type="button" id="cp-btn-speak" class="px-3 py-1.5 rounded-lg text-xs border border-slate-300 dark:border-slate-700 hover:border-amber-500">Audio</button><button type="button" id="cp-btn-next" class="px-4 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white">Next →</button></div>' : ''}`;
      document.querySelectorAll('[data-cp-opt]').forEach((b) => { b.onclick = () => this.choose(b.dataset.cpOpt); });
      const nxt = document.getElementById('cp-btn-next');
      if (nxt) nxt.onclick = () => this.next();
      const spk = document.getElementById('cp-btn-speak');
      if (spk) spk.onclick = () => VV.tts.speak(q.example || q.word, q.lang || VV.getLang());
    }
  };'''

NEW_EXPLORER_BLOCK = r'''  VV.explorerApp = {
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

      const rowsHtml = slice.map((c) => {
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

      root.innerHTML = `
        <div class="flex flex-wrap items-end justify-between gap-3">
          <div><p class="text-xs font-mono uppercase tracking-widest text-amber-500">All-Card Explorer</p><h1 class="font-serif text-2xl sm:text-3xl font-bold">${VV.escapeHtml(meta.name)} ${this.levelFilter === 'ALL' ? 'Full A1\u2013C2' : this.levelFilter} (${filtered.length.toLocaleString()} / ${all.length.toLocaleString()})</h1></div>
          <div class="text-xs font-mono text-slate-400">Page ${this.page} / ${totalPages} (50/page)</div>
        </div>
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <input id="exp-search" type="search" value="${VV.escapeHtml(this.query)}" placeholder="Search word, meaning, or sense..." class="px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700" />
          <select id="exp-level" class="px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700">${meta.levels.map((l) => `<option value="${l}" ${this.levelFilter === l ? 'selected' : ''}>Level ${l}</option>`).join('')}<option value="ALL" ${this.levelFilter === 'ALL' ? 'selected' : ''}>All Levels (A1\u2013C2)</option></select>
          <select id="exp-status" class="px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700">${[['ALL', 'All SRS States'], ['new', 'New'], ['learning', 'Learning'], ['recovery', '2x Recovery'], ['pending', 'Pending Quiz'], ['mastered', 'Mastered']].map(([v, lbl]) => `<option value="${v}" ${this.statusFilter === v ? 'selected' : ''}>${lbl}</option>`).join('')}</select>
          <select id="exp-gender" class="px-3 py-2 rounded-xl text-xs bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700">${[['ALL', 'All Genders / POS'], ['m', 'Masculine'], ['f', 'Feminine'], ['n', 'Neuter'], ['verb', 'Verbs'], ['adj', 'Adjectives'], ['adv', 'Adverbs']].map(([v, lbl]) => `<option value="${v}" ${this.genderFilter === v ? 'selected' : ''}>${lbl}</option>`).join('')}</select>
        </div>
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card overflow-x-auto">
          <table class="w-full text-left min-w-[660px]"><thead class="bg-slate-50 dark:bg-slate-900/70 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400"><tr><th class="py-2.5 px-3">Term & Gender</th><th class="py-2.5 px-3">Meaning, Senses & Context</th><th class="py-2.5 px-3">Level</th><th class="py-2.5 px-3">Status</th><th class="py-2.5 px-3 text-right">Actions</th></tr></thead><tbody>${rowsHtml || '<tr><td colspan="5" class="py-8 text-center text-xs text-slate-400">No matching cards.</td></tr>'}</tbody></table>
        </div>
        ${totalPages > 1 ? `<div class="flex items-center justify-center gap-2"><button type="button" id="exp-prev" ${this.page <= 1 ? 'disabled' : ''} class="px-3 py-1.5 rounded-lg text-xs border border-slate-300 dark:border-slate-700 disabled:opacity-40">← Prev</button><span class="text-xs font-mono">${this.page} / ${totalPages}</span><button type="button" id="exp-next" ${this.page >= totalPages ? 'disabled' : ''} class="px-3 py-1.5 rounded-lg text-xs border border-slate-300 dark:border-slate-700 disabled:opacity-40">Next →</button></div>` : ''}`;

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


def patch_app_core():
    core = CORE_PATH.read_text(encoding="utf-8")

    # 1. Replace VV.flashcardsApp block
    fc_pat = re.compile(
        r"(?:  /\* Unicode-safe word/stem highlighter[\s\S]*?)?  VV\.flashcardsApp = \{[\s\S]*?(?=\n\n  /\* -{10,}\n   \* 25-CARD CHECKPOINT QUIZ)"
    )
    core, n1 = fc_pat.subn(lambda _m: NEW_FLASHCARDS_BLOCK, core, count=1)
    if n1 != 1:
        raise RuntimeError("Could not locate VV.flashcardsApp block in js/app-core.js")

    # 2. Replace VV.checkpointApp block
    cp_pat = re.compile(
        r"  VV\.checkpointApp = \{[\s\S]*?(?=\n\n  /\* -{10,}\n   \* ALL-CARD EXPLORER)"
    )
    core, n2 = cp_pat.subn(lambda _m: NEW_CHECKPOINT_BLOCK, core, count=1)
    if n2 != 1:
        raise RuntimeError("Could not locate VV.checkpointApp block in js/app-core.js")

    # 3. Replace VV.explorerApp block
    ex_pat = re.compile(
        r"  VV\.explorerApp = \{[\s\S]*?(?=\n\n  VV\.masteryApp = \{)"
    )
    core, n3 = ex_pat.subn(lambda _m: NEW_EXPLORER_BLOCK, core, count=1)
    if n3 != 1:
        raise RuntimeError("Could not locate VV.explorerApp block in js/app-core.js")

    # 4. Add E (Example Audio) and P (Peek EN) keyboard shortcuts
    old_kb = "} else if (e.key.toLowerCase() === 'g') {"
    new_kb = (
        "} else if (e.key.toLowerCase() === 'e') {\n"
        "          const c = VV.flashcardsApp.currentCard();\n"
        "          if (c && c.example) VV.tts.speak(c.example, c.lang);\n"
        "        } else if (e.key.toLowerCase() === 'p') {\n"
        "          VV.flashcardsApp.peekEn = !VV.flashcardsApp.peekEn;\n"
        "          VV.flashcardsApp.render();\n"
        "        } else if (e.key.toLowerCase() === 'g') {"
    )
    if "e.key.toLowerCase() === 'e'" not in core and old_kb in core:
        core = core.replace(old_kb, new_kb, 1)

    # 5. Make top-left VerbaVia brand logo navigate Home cleanly
    if "brandHomeEl" not in core:
        anchor = "    document.querySelectorAll('.nav-btn').forEach((btn) => {"
        brand_hook = (
            "    const brandHomeEl = document.querySelector('header a[href=\"/\"], header [data-brand-home], header .font-serif');\n"
            "    if (brandHomeEl && !brandHomeEl.closest('.nav-btn')) {\n"
            "      const target = brandHomeEl.closest('a, button') || brandHomeEl.parentElement || brandHomeEl;\n"
            "      target.style.cursor = 'pointer';\n"
            "      target.addEventListener('click', (e) => { e.preventDefault(); if (VV.sfx) VV.sfx.play('click'); VV.router.navigate('/'); });\n"
            "    }\n\n"
        )
        if anchor in core:
            core = core.replace(anchor, brand_hook + anchor, 1)

    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Upgraded js/app-core.js (Scholarly Flashcards, Highlighting, Senses, Checkpoint, Explorer, E/P shortcuts)")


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
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Bumped index.html & sw.js cache version to verbavia-{CACHE_TAG}")


UNIT_TEST_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('FAIL: ' + m); };
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'file:', pathname: '/', hash: '', search: '' };
global.window = global;

let lastHtml = '';
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: (id) => id === 'view-flashcards' ? { set innerHTML(v) { lastHtml = v; } } : null
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;

// 1. Unicode-safe & XSS-safe highlighting test
const hl1 = VV.highlightWordInExample("J'ai beaucoup lu pendant les vacances d'été.", "pendant");
assert(hl1.includes('<mark class="vv-ex-hl">pendant</mark>'), 'Exact highlight failed: ' + hl1);

const hl2 = VV.highlightWordInExample("C'est une décision très importante.", "important");
assert(hl2.includes('<mark class="vv-ex-hl">importante</mark>'), 'Inflected stem highlight failed: ' + hl2);

const hlXss = VV.highlightWordInExample("<script>alert(1)</script> pendant", "pendant");
const amp = String.fromCharCode(38);
const expectedEsc = amp + "lt;script" + amp + "gt;";
assert(!hlXss.includes("<script>") && hlXss.includes(expectedEsc), "XSS escape failed: " + hlXss);

// 2. Render scholarly card back with senses[] + explanation + highlighted example + zero duplicate POS tag
VV.flashcardsApp.queue = [{
  id: 'fr-a1-0178', lang: 'fr', level: 'A1', word: 'pendant', article: '', gender: 'prep',
  pos: 'prep', ipa: '/pɑ̃.dɑ̃/', meaning: 'during, throughout',
  senses: ['for the duration of', 'while'],
  example: "J'ai beaucoup lu pendant les vacances d'été.",
  exampleEn: "I read a lot during the summer holidays.",
  explanation: "Core temporal preposition; distinct from 'pour' (future duration)."
}];
VV.flashcardsApp.index = 0;
VV.flashcardsApp.totalDeckCards = 800;
VV.flashcardsApp.flipped = true;
VV.flashcardsApp.render();

assert(lastHtml.includes('Primary Meaning'), 'Missing Primary Meaning eyebrow');
assert(lastHtml.includes('vv-sense-pill') && lastHtml.includes('for the duration of'), 'Missing sense pills');
assert(lastHtml.includes('<mark class="vv-ex-hl">pendant</mark>'), 'Missing highlighted example');
assert(lastHtml.includes('Grammar & Usage'), 'Missing Grammar & Usage box');
assert(!lastHtml.includes('gender-none'), 'Non-noun should NOT render duplicate gender badge');

// 3. B1+ Immersion mode shows Peek EN button without hiding the target-language example
VV.state.levelByLang.fr = 'B2';
VV.state.prefs.immersionB1Plus = true;
VV.flashcardsApp.peekEn = false;
VV.flashcardsApp.render();
assert(lastHtml.includes('B1+ Immersion Mode') && lastHtml.includes('Peek EN (P)'), 'B1+ Immersion block missing');
assert(lastHtml.includes('<mark class="vv-ex-hl">pendant</mark>'), 'Example should stay visible in B1+ Immersion');

console.log('[PASS] Batch 4 render, highlighting, senses pills, XSS safety & B1+ immersion tests ALL PASSED!');
'''


def verify_all():
    for rel in ("js/state.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax error in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", UNIT_TEST_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Unit test failed:\n{ut.stderr}")


def main():
    polish_core_examples()
    patch_css()
    patch_app_core()
    bump_caches()
    verify_all()
    print("\nBATCH 4 READY TO DEPLOY")


if __name__ == "__main__":
    main()