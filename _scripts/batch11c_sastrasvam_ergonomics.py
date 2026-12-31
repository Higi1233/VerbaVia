#!/usr/bin/env python3
r"""
VerbaVia Batch 11C: Sastrasvam Card Ergonomics, Fixed-Height Layout, Spacebar/Modal Fixes
& Scrolling Conjugation Upgrades (English Translations + Per-Tense Condition Filters + Expand Modal)
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
CONJ_TR_JS = ROOT / "js" / "conj-translator.js"
CORE_JS = ROOT / "js" / "app-core.js"
APP_CSS = ROOT / "css" / "app.css"
INDEX_HTML = ROOT / "index.html"
SW_JS = ROOT / "sw.js"
CACHE_TAG = "20261231b11c"


CONJ_TRANSLATOR_CODE = r'''/* VerbaVia Batch 11C: Conjugation English Translation Engine (FR / DE / ES) */
(function () {
  const VV = (window.VV = window.VV || {});
  if (VV.conjTranslator && VV.conjTranslator._v11c) return;

  // [past, pastParticiple, optional3rdSg, optionalIng]
  const IRREG = {
    be: ['was/were', 'been', 'is', 'being'],
    have: ['had', 'had', 'has', 'having'],
    do: ['did', 'done', 'does', 'doing'],
    go: ['went', 'gone', 'goes', 'going'],
    know: ['knew', 'known'],
    say: ['said', 'said'],
    see: ['saw', 'seen'],
    take: ['took', 'taken'],
    come: ['came', 'come'],
    give: ['gave', 'given'],
    make: ['made', 'made'],
    get: ['got', 'gotten'],
    find: ['found', 'found'],
    think: ['thought', 'thought'],
    tell: ['told', 'told'],
    become: ['became', 'become'],
    show: ['showed', 'shown'],
    leave: ['left', 'left'],
    feel: ['felt', 'felt'],
    put: ['put', 'put'],
    bring: ['brought', 'brought'],
    begin: ['began', 'begun'],
    keep: ['kept', 'kept'],
    hold: ['held', 'held'],
    write: ['wrote', 'written'],
    stand: ['stood', 'stood'],
    hear: ['heard', 'heard'],
    let: ['let', 'let'],
    mean: ['meant', 'meant'],
    set: ['set', 'set'],
    meet: ['met', 'met'],
    run: ['ran', 'run'],
    pay: ['paid', 'paid'],
    sit: ['sat', 'sat'],
    speak: ['spoke', 'spoken'],
    lie: ['lay', 'lain', 'lies', 'lying'],
    lead: ['led', 'led'],
    read: ['read', 'read'],
    grow: ['grew', 'grown'],
    lose: ['lost', 'lost'],
    fall: ['fell', 'fallen'],
    send: ['sent', 'sent'],
    build: ['built', 'built'],
    understand: ['understood', 'understood'],
    draw: ['drew', 'drawn'],
    break: ['broke', 'broken'],
    spend: ['spent', 'spent'],
    cut: ['cut', 'cut'],
    rise: ['rose', 'risen'],
    drive: ['drove', 'driven'],
    buy: ['bought', 'bought'],
    wear: ['wore', 'worn'],
    choose: ['chose', 'chosen'],
    eat: ['ate', 'eaten'],
    drink: ['drank', 'drunk'],
    sleep: ['slept', 'slept'],
    sing: ['sang', 'sung'],
    swim: ['swam', 'swum'],
    fly: ['flew', 'flown'],
    forget: ['forgot', 'forgotten'],
    forgive: ['forgave', 'forgiven'],
    freeze: ['froze', 'frozen'],
    hide: ['hid', 'hidden'],
    hit: ['hit', 'hit'],
    hurt: ['hurt', 'hurt'],
    lend: ['lent', 'lent'],
    light: ['lit', 'lit'],
    ride: ['rode', 'ridden'],
    ring: ['rang', 'rung'],
    sell: ['sold', 'sold'],
    shake: ['shook', 'shaken'],
    shine: ['shone', 'shone'],
    shoot: ['shot', 'shot'],
    shut: ['shut', 'shut'],
    sink: ['sank', 'sunk'],
    slide: ['slid', 'slid'],
    steal: ['stole', 'stolen'],
    stick: ['stuck', 'stuck'],
    strike: ['struck', 'struck'],
    swear: ['swore', 'sworn'],
    sweep: ['swept', 'swept'],
    teach: ['taught', 'taught'],
    tear: ['tore', 'torn'],
    throw: ['threw', 'thrown'],
    wake: ['woke', 'woken'],
    win: ['won', 'won'],
    bite: ['bit', 'bitten'],
    blow: ['blew', 'blown'],
    catch: ['caught', 'caught'],
    cost: ['cost', 'cost'],
    deal: ['dealt', 'dealt'],
    dig: ['dug', 'dug'],
    feed: ['fed', 'fed'],
    fight: ['fought', 'fought'],
    flee: ['fled', 'fled'],
    forbid: ['forbade', 'forbidden'],
    hang: ['hung', 'hung'],
    lay: ['laid', 'laid'],
    seek: ['sought', 'sought'],
    shrink: ['shrank', 'shrunk'],
    spin: ['spun', 'spun'],
    split: ['split', 'split'],
    spread: ['spread', 'spread'],
    spring: ['sprang', 'sprung'],
    stink: ['stank', 'stunk'],
    weave: ['wove', 'woven'],
    weep: ['wept', 'wept'],
    wind: ['wound', 'wound'],
    beat: ['beat', 'beaten'],
    bend: ['bent', 'bent'],
    bet: ['bet', 'bet'],
    bind: ['bound', 'bound'],
    bleed: ['bled', 'bled'],
    breed: ['bred', 'bred'],
    burn: ['burned', 'burned'],
    burst: ['burst', 'burst'],
    cast: ['cast', 'cast'],
    cling: ['clung', 'clung'],
    creep: ['crept', 'crept'],
    dream: ['dreamed', 'dreamed'],
    fit: ['fit', 'fit'],
    grind: ['ground', 'ground'],
    kneel: ['knelt', 'knelt'],
    lean: ['leaned', 'leaned'],
    leap: ['leapt', 'leapt'],
    learn: ['learned', 'learned'],
    mistake: ['mistook', 'mistaken'],
    overcome: ['overcame', 'overcome'],
    prove: ['proved', 'proven'],
    quit: ['quit', 'quit'],
    sew: ['sewed', 'sewn'],
    shed: ['shed', 'shed'],
    smell: ['smelled', 'smelled'],
    spell: ['spelled', 'spelled'],
    spill: ['spilled', 'spilled'],
    spit: ['spat', 'spat'],
    spoil: ['spoiled', 'spoiled'],
    sting: ['stung', 'stung'],
    stride: ['strode', 'stridden'],
    strive: ['strove', 'striven'],
    swell: ['swelled', 'swollen'],
    swing: ['swung', 'swung'],
    tread: ['trod', 'trodden'],
    undertake: ['undertook', 'undertaken'],
    withdraw: ['withdrew', 'withdrawn'],
    withstand: ['withstood', 'withstood'],
    wring: ['wrung', 'wrung']
  };

  const DOUBLE_CVC = new Set([
    'stop', 'plan', 'drop', 'shop', 'chat', 'step', 'skip', 'slip', 'grab', 'hug',
    'jog', 'nap', 'nod', 'pat', 'rub', 'sob', 'tap', 'tip', 'trap', 'trip', 'wrap',
    'ban', 'beg', 'clap', 'clip', 'drag', 'drip', 'fit', 'flip', 'grin', 'grip',
    'knit', 'map', 'mop', 'pin', 'pop', 'rob', 'rot', 'scan', 'ship', 'slam',
    'slap', 'snap', 'spot', 'stab', 'star', 'stir', 'stun', 'swap', 'tag', 'tan',
    'thin', 'trim', 'trot', 'tug', 'wag', 'whip', 'zip', 'admit', 'commit', 'control',
    'occur', 'omit', 'permit', 'prefer', 'refer', 'regret', 'submit', 'transfer', 'travel'
  ]);

  function isVowel(ch) {
    return 'aeiou'.includes(String(ch || '').toLowerCase());
  }

  function extractEnglishVerb(meaning) {
    const raw = String(meaning || '').trim();
    if (!raw) return { head: 'act', rest: '', full: 'act' };
    // Take first crisp gloss before comma/semicolon/slash/paren
    let gloss = raw.split(/[;,/]/)[0].replace(/\([^)]*\)/g, '').trim();
    gloss = gloss.replace(/^to\s+/i, '').trim();
    if (!gloss) gloss = 'act';
    const parts = gloss.split(/\s+/);
    let head = parts[0].toLowerCase().replace(/[^a-z'-]/g, '');
    let rest = parts.slice(1).join(' ');
    // Modal glosses like "can" or "must"
    if (head === 'can') { head = 'be'; rest = 'able to'; }
    else if (head === 'must') { head = 'have'; rest = 'to'; }
    else if (head === 'may') { head = 'be'; rest = 'allowed to'; }
    if (!head) head = 'act';
    return { head, rest, full: rest ? `${head} ${rest}` : head };
  }

  function en3rdSg(head) {
    if (IRREG[head] && IRREG[head][2]) return IRREG[head][2];
    if (/(s|x|z|ch|sh|o)$/.test(head)) return head + 'es';
    if (head.length > 2 && head.endsWith('y') && !isVowel(head[head.length - 2])) {
      return head.slice(0, -1) + 'ies';
    }
    return head + 's';
  }

  function enPast(head, isPastParticiple) {
    if (IRREG[head]) return isPastParticiple ? IRREG[head][1] : IRREG[head][0];
    if (head.endsWith('e')) return head + 'd';
    if (head.length > 2 && head.endsWith('y') && !isVowel(head[head.length - 2])) {
      return head.slice(0, -1) + 'ied';
    }
    if (DOUBLE_CVC.has(head)) return head + head[head.length - 1] + 'ed';
    return head + 'ed';
  }

  function enIng(head) {
    if (IRREG[head] && IRREG[head][3]) return IRREG[head][3];
    if (head.endsWith('ie')) return head.slice(0, -2) + 'ying';
    if (head.endsWith('e') && !head.endsWith('ee') && !head.endsWith('ye') && !head.endsWith('oe') && head !== 'be') {
      return head.slice(0, -1) + 'ing';
    }
    if (DOUBLE_CVC.has(head)) return head + head[head.length - 1] + 'ing';
    return head + 'ing';
  }

  function withRest(v, rest) {
    return rest ? `${v} ${rest}` : v;
  }

  function parseSubject(lang, form) {
    const raw = String(form || '').trim();
    const l = String(lang || 'fr').toLowerCase();
    // Strip leading subjunctive que/qu'
    const clean = raw.replace(/^(?:que\s+|qu['\u2019]\s*)/i, '').trim();
    const low = clean.toLowerCase();
    const isNeg = /\b(?:ne|n['\u2019])\b.+\bpas\b|\bno\s+/i.test(low);

    if (l === 'fr') {
      if (/^(?:j['\u2019]|je\s)/i.test(clean)) return { label: 'I', p3: false, bePres: 'am', bePast: 'was', havePres: 'have', isNeg };
      if (/^tu\s/i.test(clean) || /\(tu\)/i.test(clean)) return { label: 'you', p3: false, bePres: 'are', bePast: 'were', havePres: 'have', impTag: 'tu', isNeg };
      if (/^(?:il\/elle\/on|il\/elle|il|elle|on)\s/i.test(clean)) return { label: 'he/she', p3: true, bePres: 'is', bePast: 'was', havePres: 'has', isNeg };
      if (/^nous\s/i.test(clean) || /\(nous\)/i.test(clean)) return { label: 'we', p3: false, bePres: 'are', bePast: 'were', havePres: 'have', impTag: 'nous', isNeg };
      if (/^vous\s/i.test(clean) || /\(vous\)/i.test(clean)) return { label: 'you (pl/frm)', p3: false, bePres: 'are', bePast: 'were', havePres: 'have', impTag: 'vous', isNeg };
      if (/^(?:ils\/elles|ils|elles)\s/i.test(clean)) return { label: 'they', p3: false, bePres: 'are', bePast: 'were', havePres: 'have', isNeg };
    } else if (l === 'de') {
      if (/^ich\s/i.test(clean)) return { label: 'I', p3: false, bePres: 'am', bePast: 'was', havePres: 'have', isNeg };
      if (/^du\s/i.test(clean) || /\(du\)/i.test(clean)) return { label: 'you', p3: false, bePres: 'are', bePast: 'were', havePres: 'have', impTag: 'du', isNeg };
      if (/^(?:er\/sie\/es|er\/sie|er|es)\s/i.test(clean)) return { label: 'he/she/it', p3: true, bePres: 'is', bePast: 'was', havePres: 'has', isNeg };
      if (/^wir\s/i.test(clean) || /\(wir\)/i.test(clean)) return { label: 'we', p3: false, bePres: 'are', bePast: 'were', havePres: 'have', impTag: 'wir', isNeg };
      if (/^ihr\s/i.test(clean) || /\(ihr\)/i.test(clean)) return { label: 'you (pl)', p3: false, bePres: 'are', bePast: 'were', havePres: 'have', impTag: 'ihr', isNeg };
      if (/^(?:sie\/sie|sie)\s/i.test(clean) || /\(Sie\)/.test(clean)) {
        const isFormalOnly = /^Sie\s/.test(clean) || /\(Sie\)/.test(clean);
        return { label: isFormalOnly ? 'you (frm)' : 'they / you (frm)', p3: false, bePres: 'are', bePast: 'were', havePres: 'have', impTag: isFormalOnly ? 'Sie' : '', isNeg };
      }
    } else if (l === 'es') {
      if (/^yo\s/i.test(clean)) return { label: 'I', p3: false, bePres: 'am', bePast: 'was', havePres: 'have', isNeg };
      if (/^t[uú]\s/i.test(clean) || /\(t[uú]\)/i.test(clean)) return { label: 'you', p3: false, bePres: 'are', bePast: 'were', havePres: 'have', impTag: 'tú', isNeg };
      if (/^(?:[eé]l\/ella\/usted|[eé]l\/ella\/ud\.?|[eé]l\/ella|[eé]l|ella|usted|ud\.?)\s/i.test(clean) || /\(usted\)/i.test(clean)) {
        return { label: 'he/she/you (frm)', p3: true, bePres: 'is', bePast: 'was', havePres: 'has', impTag: 'usted', isNeg };
      }
      if (/^(?:nosotros\/as|nosotros|nosotras)\s/i.test(clean) || /\(nosotros\)/i.test(clean)) return { label: 'we', p3: false, bePres: 'are', bePast: 'were', havePres: 'have', impTag: 'nosotros', isNeg };
      if (/^(?:vosotros\/as|vosotros|vosotras)\s/i.test(clean) || /\(vosotros\)/i.test(clean)) return { label: 'you (pl)', p3: false, bePres: 'are', bePast: 'were', havePres: 'have', impTag: 'vosotros', isNeg };
      if (/^(?:ellos\/ellas\/ustedes|ellos\/ellas\/uds\.?|ellos\/ellas|ellos|ellas|ustedes|uds\.?)\s/i.test(clean) || /\(ustedes\)/i.test(clean)) {
        return { label: 'they / you (pl)', p3: false, bePres: 'are', bePast: 'were', havePres: 'have', impTag: 'ustedes', isNeg };
      }
    }

    return { label: '', p3: false, bePres: 'is', bePast: 'was', havePres: 'have', impTag: '', isNeg };
  }

  VV.conjTranslator = {
    _v11c: true,
    extractEnglishVerb,

    translate(lang, form, tense, cardMeaning) {
      const v = extractEnglishVerb(cardMeaning);
      const s = parseSubject(lang, form);
      const t = String(tense || '')
        .toLowerCase()
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '')
        .trim();

      const base = v.full;
      const past = v.head === 'be' ? withRest(s.bePast, v.rest) : withRest(enPast(v.head, false), v.rest);
      const pp = withRest(enPast(v.head, true), v.rest);
      const ing = withRest(enIng(v.head), v.rest);
      const pres = v.head === 'be'
        ? withRest(s.bePres, v.rest)
        : withRest(s.p3 ? en3rdSg(v.head) : v.head, v.rest);
      const subj = s.label || 'one';

      // 1. Imperative
      if (t.includes('imperat')) {
        if (s.impTag === 'nous' || s.impTag === 'wir' || s.impTag === 'nosotros' || /(?:ons|emos|amos)\b/i.test(form)) {
          return s.isNeg ? `let's not ${base}!` : `let's ${base}!`;
        }
        const tag = s.impTag ? ` (${s.impTag})` : '';
        return s.isNeg ? `don't ${base}!${tag}` : `${base}!${tag}`;
      }

      // 2. Non-finite forms (participle, gerund, infinitive)
      if (t.includes('gerond') || t.includes('gerund')) return `while ${ing}`;
      if (t.includes('participe present') || t.includes('partizip i') || t.includes('partizip 1')) return ing;
      if (t.includes('participe passe') || t.includes('partizip ii') || t.includes('partizip 2') || t.includes('participio')) return pp;
      if (t.includes('infinit')) return `to ${base}`;

      // 3. Subjunctive / Konjunktiv
      if (t.includes('subjonctif') || t.includes('subjuntivo') || t.includes('konjunktiv')) {
        if (t.includes('konjunktiv ii') || t.includes('konjunktiv 2')) {
          if (t.includes('vergangen') || t.includes('plusquam') || t.includes('perfekt') || t.includes('past')) {
            return `${subj} would have ${pp}`;
          }
          return `${subj} would ${base}`;
        }
        if (t.includes('plus-que-parfait') || t.includes('pluscuamperfecto') || t.includes('plusquamperfekt')) {
          return `that ${subj} had ${pp}`;
        }
        if (t.includes('passe') || t.includes('perfecto') || t.includes('perfekt')) {
          return `that ${subj} ${s.havePres} ${pp}`;
        }
        if (t.includes('imparfait') || t.includes('imperfecto')) {
          return `that ${subj} might ${base}`;
        }
        if (t.includes('futur')) {
          return `that ${subj} shall ${base}`;
        }
        return `that ${subj} (may) ${base}`;
      }

      // 4. Conditional
      if (t.includes('conditionnel') || t.includes('condicional')) {
        if (t.includes('passe') || t.includes('compuesto') || t.includes('perfecto')) {
          return `${subj} would have ${pp}`;
        }
        return `${subj} would ${base}`;
      }

      // 5. Future
      if (t.includes('futur')) {
        if (t.includes('anterieur') || t.includes(' ii') || t.includes(' 2') || t.includes('perfecto') || t.includes('compuesto')) {
          return `${subj} will have ${pp}`;
        }
        if (t.includes('proche')) {
          return `${subj} ${s.bePres} going to ${base}`;
        }
        return `${subj} will ${base}`;
      }

      // 6. Pluperfect & Past Anterior
      if (t.includes('plus-que-parfait') || t.includes('plusquamperfekt') || t.includes('pluscuamperfecto') || t.includes('passe anterieur') || t.includes('preterito anterior')) {
        return `${subj} had ${pp}`;
      }

      // 7. Imperfect
      if (t.includes('imparfait') || t.includes('imperfecto')) {
        if (v.head === 'be') return `${subj} ${s.bePast}${v.rest ? ' ' + v.rest : ''}`;
        return `${subj} used to ${base} / ${s.bePast} ${ing}`;
      }

      // 8. Passé composé / Perfekt / Pretérito perfecto compuesto
      if (t.includes('passe compose') || t.includes('perfekt') || (t.includes('perfecto') && !t.includes('simple'))) {
        return `${subj} ${s.havePres} ${pp} / ${past}`;
      }

      // 9. Simple past / Preterite / Präteritum / Indefinido
      if (t.includes('passe simple') || t.includes('prateritum') || t.includes('indefinido') || t.includes('perfecto simple') || t.includes('preterito')) {
        return `${subj} ${past}`;
      }

      // 10. Present (default)
      if (t.includes('present') || t.includes('prasens')) {
        return `${subj} ${pres}`;
      }

      return `${subj} ${pres}`;
    }
  };
})();
'''


CSS_11C_BLOCK = r'''
/* === BATCH 11C: Sastrasvam Fixed-Height Cards, Conjugation Filters & Mobile Ergonomics === */
:root {
  --vv-card-h: clamp(470px, 60dvh, 570px);
}

#view-flashcards .card-scene {
  perspective: 1400px;
}

#view-flashcards .card-inner {
  position: relative;
  display: grid !important;
  grid-template-columns: 1fr;
  width: 100%;
  height: var(--vv-card-h) !important;
  min-height: var(--vv-card-h) !important;
  max-height: var(--vv-card-h) !important;
  transform-style: preserve-3d;
  transition: transform 0.46s cubic-bezier(0.22, 1, 0.36, 1);
  cursor: pointer;
}

#view-flashcards .card-face {
  position: relative !important;
  inset: auto !important;
  grid-area: 1 / 1;
  width: 100%;
  height: var(--vv-card-h) !important;
  min-height: var(--vv-card-h) !important;
  max-height: var(--vv-card-h) !important;
  overflow: hidden !important;
  box-sizing: border-box;
  backface-visibility: hidden;
  -webkit-backface-visibility: hidden;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

/* Safari/iOS WebKit 3D layer & pointer isolation */
#view-flashcards .card-inner:not(.is-flipped) .card-front {
  pointer-events: auto;
  transform: translateZ(1px);
}
#view-flashcards .card-inner:not(.is-flipped) .card-back {
  pointer-events: none;
}
#view-flashcards .card-inner.is-flipped .card-front {
  pointer-events: none;
}
#view-flashcards .card-inner.is-flipped .card-back {
  pointer-events: auto;
  transform: rotateY(180deg) translateZ(1px);
}

/* Dedicated smooth internal scroll area on fixed-height back face */
.vv-card-back-scroll {
  flex: 1 1 auto;
  min-height: 0;
  overflow-y: auto;
  overscroll-behavior: contain;
  -webkit-overflow-scrolling: touch;
  touch-action: pan-y;
  padding-right: 0.2rem;
  scrollbar-width: thin;
  scrollbar-color: rgba(148, 163, 184, 0.35) transparent;
}
.vv-card-back-scroll::-webkit-scrollbar {
  width: 5px;
}
.vv-card-back-scroll::-webkit-scrollbar-thumb {
  background: rgba(148, 163, 184, 0.35);
  border-radius: 9999px;
}

/* Full-width responsive conjugation scroller & tense filter bar */
#fc-conj-box {
  width: 100%;
  max-width: 100%;
}
#fc-conj-box .vv-conj-scroll {
  width: 100%;
  max-height: 184px;
  overscroll-behavior: contain;
  -webkit-overflow-scrolling: touch;
}
#fc-conj-filters {
  display: flex;
  flex-wrap: nowrap;
  align-items: center;
  gap: 0.35rem;
  overflow-x: auto;
  overscroll-behavior-x: contain;
  -webkit-overflow-scrolling: touch;
}

/* Stationary external grading buttons */
#fc-external-controls {
  touch-action: manipulation;
}
#fc-external-controls button {
  touch-action: manipulation;
}

/* Mobile Dock touch ergonomics & active pill */
#vv-mobile-dock button {
  min-height: 48px;
  touch-action: manipulation;
}
#vv-mobile-dock .nav-btn.is-active {
  background: rgba(245, 158, 11, 0.14);
  color: #f59e0b;
}

@media (max-width: 639px) {
  :root {
    --vv-card-h: clamp(330px, 50dvh, 430px);
  }
  #view-flashcards .card-face {
    padding: 0.85rem 0.9rem !important;
  }
  #fc-conj-box .vv-conj-scroll {
    max-height: 142px;
  }
}
'''


CONJ_MODAL_HTML = """  <!-- BATCH 11C: Strictly-Locked Full Conjugation & Filter Modal -->
  <div id="modal-conj-detail" role="dialog" aria-modal="true" aria-labelledby="modal-conj-detail-title" class="hidden fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-3 sm:p-4">
    <div class="w-full max-w-2xl max-h-[90dvh] flex flex-col rounded-2xl border border-indigo-500/45 bg-white dark:bg-editorial-card shadow-2xl overflow-hidden">
      <div class="px-5 py-3.5 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between gap-2 shrink-0 bg-indigo-500/[0.06]">
        <div class="min-w-0">
          <h2 id="modal-conj-detail-title" class="font-serif text-lg font-bold truncate">Verb Conjugations</h2>
          <p id="modal-conj-detail-sub" class="text-[11px] text-slate-500 dark:text-slate-400 truncate">Filter by tense/mood · English translations &amp; audio</p>
        </div>
        <button type="button" data-close-modal="modal-conj-detail" class="px-2.5 py-1 rounded-lg text-sm text-slate-400 hover:text-amber-500 shrink-0">&times;</button>
      </div>
      <div id="modal-conj-detail-body" class="p-4 overflow-y-auto flex-1"></div>
    </div>
  </div>"""


def write_conj_translator_js():
    CONJ_TR_JS.write_text(CONJ_TRANSLATOR_CODE.lstrip(), encoding="utf-8", newline="\n")
    print(f"[OK] Wrote js/conj-translator.js ({CONJ_TR_JS.stat().st_size / 1024:.1f} KB)")


def patch_app_css():
    css = APP_CSS.read_text(encoding="utf-8")
    if "BATCH 11C: Sastrasvam Fixed-Height Cards" not in css:
        css = css.rstrip() + "\n\n" + CSS_11C_BLOCK.lstrip()
        APP_CSS.write_text(css, encoding="utf-8", newline="\n")
        print("[OK] Appended Batch 11C fixed-height & Safari 3D ergonomics rules to css/app.css")
    else:
        print("[OK] css/app.css already contains Batch 11C rules")


def patch_app_core_js():
    core = CORE_JS.read_text(encoding="utf-8")

    # 1. Add conjTenseFilter & conjShowEn defaults on VV.flashcardsApp
    if "conjTenseFilter:" not in core:
        m_ca = re.search(r"conjAutoScroll:\s*(?:true|false),", core)
        if not m_ca:
            raise RuntimeError("Could not locate conjAutoScroll property in js/app-core.js")
        core = core[: m_ca.end()] + " conjTenseFilter: 'ALL', conjShowEn: true," + core[m_ca.end() :]

    # 2. Zero-lag smooth 3D flip (toggle .is-flipped directly without destroying scroll/DOM when possible)
    old_flip_pat = re.compile(
        r"    flip\(\) \{\n"
        r"      this\.flipped = !this\.flipped;\n"
        r"      const inner = document\.getElementById\('fc-card-inner'\);\n"
        r"      if \(inner\) inner\.classList\.toggle\('is-flipped', this\.flipped\);\n"
        r"      if \(this\.flipped && this\.conjAutoScroll\) this\.startConjAutoScroll\(\);\n"
        r"      else this\.stopConjAutoScroll\(\);\n"
        r"    \},"
    )
    if "flipBtn.textContent" not in core:
        # Check whether flip() already toggles .is-flipped or calls this.render()
        if old_flip_pat.search(core):
            new_flip = """    flip() {
      this.flipped = !this.flipped;
      const inner = document.getElementById('fc-card-inner');
      if (inner) inner.classList.toggle('is-flipped', this.flipped);
      const backScroll = document.getElementById('fc-back-scroll');
      if (backScroll && this.flipped) backScroll.scrollTop = 0;
      const flipBtn = document.getElementById('fc-btn-flip');
      if (flipBtn) flipBtn.textContent = this.flipped ? 'Show Front' : 'Flip Card';
      if (this.flipped && this.conjAutoScroll) this.startConjAutoScroll();
      else this.stopConjAutoScroll();
    },"""
            core = old_flip_pat.sub(new_flip, core, count=1)
        else:
            # Handle alternate flip() that called this.render()
            alt_flip_pat = re.compile(r"    flip\(\) \{\n      this\.flipped = !this\.flipped;\n      this\.render\(\);\n    \},")
            if alt_flip_pat.search(core):
                new_flip = """    flip() {
      this.flipped = !this.flipped;
      const inner = document.getElementById('fc-card-inner');
      if (inner && !(VV.state && VV.state.prefs && VV.state.prefs.maskArticles && !this.flipped)) {
        inner.classList.toggle('is-flipped', this.flipped);
        const backScroll = document.getElementById('fc-back-scroll');
        if (backScroll && this.flipped) backScroll.scrollTop = 0;
        const flipBtn = document.getElementById('fc-btn-flip');
        if (flipBtn) flipBtn.textContent = this.flipped ? 'Show Front' : 'Flip Card';
        if (this.flipped && this.conjAutoScroll) this.startConjAutoScroll();
        else this.stopConjAutoScroll();
      } else {
        this.render();
      }
    },"""
                core = alt_flip_pat.sub(new_flip, core, count=1)

    # 3. Upgrade the scrolling verb conjugation block (English translations + per-tense filter pills + Expand modal)
    old_conj = """        // Full randomized conjugation vertical scroll on seamless loop inside Meaning segment (FR/DE/ES)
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
                  <button type="button" data-conj-speak="${VV.escapeHtml(it.form)}" class="px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-700 hover:border-amber-500 text-[10px]" title="Pronounce">\\u25b6</button>${(VV.shadowing && VV.shadowing.isSupported()) ? `<button type="button" data-conj-shadow="${VV.escapeHtml(it.form)}" data-conj-tense="${VV.escapeHtml(it.tense)}" class="px-1.5 py-0.5 rounded border border-emerald-500/40 bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20 text-[10px]" title="Shadow pronunciation">🎤</button>` : ''}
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
        }"""

    new_conj = """        // Full-width Sastrasvam-style scrolling verb conjugations with per-tense condition filters & English translations
        let conjBlockHtml = '';
        if ((posLabel === 'VERB' || String(card.gender || '').toLowerCase() === 'verb') && VV.verbConjugator) {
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
                  <button type="button" data-conj-speak="${VV.escapeHtml(it.form)}" class="px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-700 hover:border-amber-500 text-[10px]" title="Pronounce">\u25b6</button>${(VV.shadowing && VV.shadowing.isSupported()) ? `<button type="button" data-conj-shadow="${VV.escapeHtml(it.form)}" data-conj-tense="${VV.escapeHtml(it.tense)}" class="px-1.5 py-0.5 rounded border border-emerald-500/40 bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20 text-[10px]" title="Shadow pronunciation">🎤</button>` : ''}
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
        }"""

    if "data-conj-tense-filter=" not in core:
        if old_conj not in core:
            raise RuntimeError("Could not locate conjugation block in js/app-core.js")
        core = core.replace(old_conj, new_conj, 1)

    # 4. Fixed-height front/back card structure + dedicated internal scroll container + stationary Flip button
    old_front = '<div class="card-face ${prefs.showGender'
    new_front = '<div class="card-face card-front ${prefs.showGender'
    if "card-face card-front" not in core:
        if old_front not in core:
            raise RuntimeError("Could not locate front card-face div in js/app-core.js")
        core = core.replace(old_front, new_front, 1)

    old_back_hdr = '<div class="flex flex-wrap items-center justify-between gap-2 pb-2.5 border-b border-slate-200/70 dark:border-slate-800/80">'
    new_back_hdr = '<div class="shrink-0 flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-slate-200/70 dark:border-slate-800/80">'
    if new_back_hdr not in core:
        if old_back_hdr not in core:
            raise RuntimeError("Could not locate back-face header in js/app-core.js")
        core = core.replace(old_back_hdr, new_back_hdr, 1)

    old_back_body = """                <div class="space-y-3 my-auto">
                  ${meaningBlock}
                  ${exampleBlock}
                  ${explBlock}
                  ${shadowBlock}
                  ${memoBlock}
                </div>

                <div class="text-center text-[11px] text-slate-400 pt-0.5">"""

    new_back_body = """                <div id="fc-back-scroll" class="vv-card-back-scroll space-y-3 py-1">
                  ${meaningBlock}
                  ${exampleBlock}
                  ${explBlock}
                  ${shadowBlock}
                  ${memoBlock}
                </div>

                <div class="shrink-0 text-center text-[11px] text-slate-400 pt-1 border-t border-slate-200/50 dark:border-slate-800/60">"""

    if 'id="fc-back-scroll"' not in core:
        if old_back_body not in core:
            raise RuntimeError("Could not locate back-face body container in js/app-core.js")
        core = core.replace(old_back_body, new_back_body, 1)

    # Wrap external controls with #fc-external-controls + add stationary Flip button between Prev & Next
    old_ext = """          <div class="max-w-3xl mx-auto space-y-2.5 sm:space-y-3">
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 sm:gap-2.5">
              <button type="button" data-fc-rate="again" class="min-h-[52px] p-2.5 sm:p-3 rounded-xl border border-rose-500/40 bg-rose-500/10 hover:bg-rose-500/20 active:scale-[0.98] text-rose-600 dark:text-rose-300 transition text-center"><div class="text-xs font-bold"><span class="hidden sm:inline">1 · </span>Again</div><div class="text-[10px] opacity-80">${rSub.again}</div></button>
              <button type="button" data-fc-rate="hard" class="min-h-[52px] p-2.5 sm:p-3 rounded-xl border border-amber-500/40 bg-amber-500/10 hover:bg-amber-500/20 active:scale-[0.98] text-amber-600 dark:text-amber-300 transition text-center"><div class="text-xs font-bold"><span class="hidden sm:inline">2 · </span>Hard</div><div class="text-[10px] opacity-80">${rSub.hard}</div></button>
              <button type="button" data-fc-rate="good" class="min-h-[52px] p-2.5 sm:p-3 rounded-xl border border-indigo-500/40 bg-indigo-500/10 hover:bg-indigo-500/20 active:scale-[0.98] text-indigo-600 dark:text-indigo-300 transition text-center"><div class="text-xs font-bold"><span class="hidden sm:inline">3 · </span>Good</div><div class="text-[10px] opacity-80">${rSub.good}</div></button>
              <button type="button" data-fc-rate="best" class="min-h-[52px] p-2.5 sm:p-3 rounded-xl border border-emerald-500/40 bg-emerald-500/10 hover:bg-emerald-500/20 active:scale-[0.98] text-emerald-600 dark:text-emerald-300 transition text-center"><div class="text-xs font-bold"><span class="hidden sm:inline">4 · </span>Best</div><div class="text-[10px] opacity-80">${rSub.best}</div></button>
            </div>
            <div class="flex items-center justify-between gap-2 text-xs">
              <div class="flex items-center gap-2 w-full sm:w-auto">
                <button type="button" id="fc-btn-prev" class="flex-1 sm:flex-none px-3 py-2 sm:py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">← Prev</button>
                <button type="button" id="fc-btn-next" class="flex-1 sm:flex-none px-3 py-2 sm:py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">Next →</button>
                <button type="button" id="fc-btn-shuffle" class="px-3 py-2 sm:py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-indigo-500 transition">Shuffle</button>
              </div>
              <span class="hidden sm:inline text-[11px] text-slate-400">Space Flip · A Word · E Example · G Mask · P Peek</span>
            </div>
          </div>`;"""

    new_ext = """          <div id="fc-external-controls" class="max-w-3xl mx-auto mt-2.5 space-y-2 sm:space-y-2.5">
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
          </div>`;"""

    if 'id="fc-btn-flip"' not in core:
        if old_ext not in core:
            raise RuntimeError("Could not locate external controls block in js/app-core.js")
        core = core.replace(old_ext, new_ext, 1)

    # 5. Compact mobile Flashcards header (hide secondary lab pills on mobile, tuck them into the collapsible drawer)
    old_hdr_pills = """            ${(VV.errorLogGate && VV.errorLogGate.getCounts().totalActive > 0) ? `<button type="button" id="fc-btn-errlog" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-amber-500/45 bg-amber-500/10 text-amber-500 hover:bg-amber-500/20 transition">Errors (${VV.errorLogGate.getCounts().totalActive})</button>` : ''}
            ${this.activeUnit ? `<button type="button" id="fc-btn-exit-unit" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-amber-500/60 bg-amber-500/15 text-amber-500 hover:bg-amber-500/25 transition">${VV.escapeHtml(this.activeUnit.title)} ×</button>` : '<button type="button" id="fc-btn-units" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-sky-500/45 bg-sky-500/10 text-sky-500 dark:text-sky-300 hover:bg-sky-500/20 transition">Units</button>'}
            <button type="button" id="fc-btn-readers" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-emerald-500/45 bg-emerald-500/10 text-emerald-500 dark:text-emerald-300 hover:bg-emerald-500/20 transition">Read</button>
            ${retCounts.leeches > 0 ? `<button type="button" id="fc-btn-leech-clinic" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-rose-500/45 bg-rose-500/10 text-rose-400 hover:bg-rose-500/20 transition">Clinic (${retCounts.leeches})</button>` : ''}"""

    new_hdr_pills = """            ${(VV.errorLogGate && VV.errorLogGate.getCounts().totalActive > 0) ? `<button type="button" id="fc-btn-errlog" class="hidden sm:inline-flex px-2.5 py-1.5 rounded-lg text-xs font-bold border border-amber-500/45 bg-amber-500/10 text-amber-500 hover:bg-amber-500/20 transition">Errors (${VV.errorLogGate.getCounts().totalActive})</button>` : ''}
            ${this.activeUnit ? `<button type="button" id="fc-btn-exit-unit" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-amber-500/60 bg-amber-500/15 text-amber-500 hover:bg-amber-500/25 transition">${VV.escapeHtml(this.activeUnit.title)} ×</button>` : '<button type="button" id="fc-btn-units" class="hidden sm:inline-flex px-2.5 py-1.5 rounded-lg text-xs font-bold border border-sky-500/45 bg-sky-500/10 text-sky-500 dark:text-sky-300 hover:bg-sky-500/20 transition">Units</button>'}
            <button type="button" id="fc-btn-readers" class="hidden sm:inline-flex px-2.5 py-1.5 rounded-lg text-xs font-bold border border-emerald-500/45 bg-emerald-500/10 text-emerald-500 dark:text-emerald-300 hover:bg-emerald-500/20 transition">Read</button>
            ${retCounts.leeches > 0 ? `<button type="button" id="fc-btn-leech-clinic" class="hidden sm:inline-flex px-2.5 py-1.5 rounded-lg text-xs font-bold border border-rose-500/45 bg-rose-500/10 text-rose-400 hover:bg-rose-500/20 transition">Clinic (${retCounts.leeches})</button>` : ''}"""

    if "hidden sm:inline-flex px-2.5 py-1.5 rounded-lg text-xs font-bold border border-emerald-500/45" not in core:
        if old_hdr_pills not in core:
            raise RuntimeError("Could not locate Flashcards header pills in js/app-core.js")
        core = core.replace(old_hdr_pills, new_hdr_pills, 1)

    # Add mobile quick-lab row inside collapsible filter drawer
    old_drawer = '<div class="flex sm:hidden items-center gap-1.5 overflow-x-auto no-scrollbar pb-1">${filterPills}</div>'
    new_drawer = (
        old_drawer
        + """
            <div class="flex sm:hidden flex-wrap items-center gap-1.5 pb-1">
              ${!this.activeUnit ? '<button type="button" id="fc-btn-units-mob" class="px-2.5 py-1 rounded-lg text-[11px] font-bold border border-sky-500/40 bg-sky-500/10 text-sky-400">Units</button>' : ''}
              <button type="button" id="fc-btn-readers-mob" class="px-2.5 py-1 rounded-lg text-[11px] font-bold border border-emerald-500/40 bg-emerald-500/10 text-emerald-400">Readers</button>
              ${retCounts.leeches > 0 ? `<button type="button" id="fc-btn-leech-mob" class="px-2.5 py-1 rounded-lg text-[11px] font-bold border border-rose-500/40 bg-rose-500/10 text-rose-400">Clinic (${retCounts.leeches})</button>` : ''}
              ${(VV.errorLogGate && VV.errorLogGate.getCounts().totalActive > 0) ? `<button type="button" id="fc-btn-errlog-mob" class="px-2.5 py-1 rounded-lg text-[11px] font-bold border border-amber-500/40 bg-amber-500/10 text-amber-400">Errors (${VV.errorLogGate.getCounts().totalActive})</button>` : ''}
            </div>"""
    )
    if "fc-btn-units-mob" not in core:
        if old_drawer not in core:
            raise RuntimeError("Could not locate mobile drawer filter row in js/app-core.js")
        core = core.replace(old_drawer, new_drawer, 1)

    # 6. Prevent accidental flip after vertical scrolling inside back face + bind new buttons, tense filters & Expand modal
    old_touch_block = """      const inner = document.getElementById('fc-card-inner');
      if (inner) {
        inner.onclick = (e) => {
          if (this._justSwiped) return;
          if (!e.target.closest('button') && !e.target.closest('[data-no-flip]')) this.flip();
        };
        if (typeof inner.addEventListener === 'function') {
          let sx = 0, sy = 0, tracking = false;
          inner.addEventListener('touchstart', (e) => {
            if ((e.target && e.target.closest && e.target.closest('[data-no-flip]')) || !e.touches || e.touches.length !== 1) { tracking = false; return; }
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
      }"""

    new_touch_block = """      const inner = document.getElementById('fc-card-inner');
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
      }"""

    if "this._justScrolled" not in core:
        if old_touch_block not in core:
            raise RuntimeError("Could not locate inner touchstart/touchend block in js/app-core.js")
        core = core.replace(old_touch_block, new_touch_block, 1)

    old_bind_tail = """      bind('fc-btn-conj-loop', () => { this.conjAutoScroll = !this.conjAutoScroll; this.render(); });
      bind('fc-btn-conj-shuffle', () => { this._conjCacheKey = ''; this.conjRandomOrder = true; this.render(); });
      bind('fc-btn-conj-mode', () => { this._conjCacheKey = ''; this.conjRandomOrder = !this.conjRandomOrder; this.render(); });
      document.querySelectorAll('[data-conj-speak]').forEach((b) => { b.onclick = (ev) => { ev.stopPropagation(); if (card) VV.tts.speak(b.dataset.conjSpeak, card.lang); }; });
      document.querySelectorAll('[data-fc-rate]').forEach((b) => { b.onclick = () => this.rate(b.dataset.fcRate); });
      if (this.flipped && this.conjAutoScroll) this.startConjAutoScroll();"""

    new_bind_tail = """      bind('fc-btn-flip', () => this.flip());
      bind('fc-btn-units-mob', () => { if (VV.unitsClinic) VV.unitsClinic.open('units', VV.getLang()); });
      bind('fc-btn-readers-mob', () => { if (VV.readersApp) VV.readersApp.open(VV.getLang()); });
      bind('fc-btn-leech-mob', () => { if (VV.leechClinic) VV.leechClinic.start(VV.getLang()); });
      bind('fc-btn-errlog-mob', () => { if (VV.errorLogGate) VV.errorLogGate.openInspector(VV.getLang()); });
      bind('fc-btn-conj-en', () => { this.conjShowEn = this.conjShowEn === false; this.render(); });
      bind('fc-btn-conj-loop', () => { this.conjAutoScroll = !this.conjAutoScroll; this.render(); });
      bind('fc-btn-conj-shuffle', () => { this._conjCacheKey = ''; this.conjRandomOrder = true; this.render(); });
      bind('fc-btn-conj-mode', () => { this._conjCacheKey = ''; this.conjRandomOrder = !this.conjRandomOrder; this.render(); });
      bind('fc-btn-conj-expand', () => { if (card) this.openConjModal(card); });
      document.querySelectorAll('[data-conj-tense-filter]').forEach((b) => {
        b.onclick = (ev) => {
          ev.stopPropagation();
          this.conjTenseFilter = b.dataset.conjTenseFilter || 'ALL';
          this.render();
        };
      });
      document.querySelectorAll('[data-conj-speak]').forEach((b) => { b.onclick = (ev) => { ev.stopPropagation(); if (card) VV.tts.speak(b.dataset.conjSpeak, card.lang); }; });
      document.querySelectorAll('[data-fc-rate]').forEach((b) => { b.onclick = () => this.rate(b.dataset.fcRate); });
      // Blur flashcard buttons after click so Spacebar always flips the card instead of re-firing buttons
      const fcRoot = document.getElementById('view-flashcards');
      if (fcRoot && typeof fcRoot.querySelectorAll === 'function') {
        fcRoot.querySelectorAll('button').forEach((btn) => {
          btn.addEventListener('mouseup', () => { if (typeof btn.blur === 'function') btn.blur(); });
        });
      }
      if (this.flipped && this.conjAutoScroll) this.startConjAutoScroll();"""

    if "fc-btn-conj-expand" not in core:
        if old_bind_tail not in core:
            raise RuntimeError("Could not locate conjugation bindings in js/app-core.js")
        core = core.replace(old_bind_tail, new_bind_tail, 1)

    # 7. Add openConjModal(card) method right after bindEvents()
    old_fc_end = """      if (this.flipped && this.conjAutoScroll) this.startConjAutoScroll();
    }
  };"""
    new_fc_end = """      if (this.flipped && this.conjAutoScroll) this.startConjAutoScroll();
    },

    openConjModal(card) {
      if (!card || !VV.verbConjugator) return;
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
                <button type="button" data-mc-speak="${VV.escapeHtml(it.form)}" class="px-2 py-1 rounded-lg border border-slate-300 dark:border-slate-700 hover:border-amber-500 text-xs" title="Pronounce">\u25b6</button>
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
  };"""

    if "openConjModal(card)" not in core:
        if old_fc_end not in core:
            raise RuntimeError("Could not locate end of VV.flashcardsApp in js/app-core.js")
        core = core.replace(old_fc_end, new_fc_end, 1)

    # 8. Fix Global Spacebar & Modal-Backdrop Negation Bug + wire #dock-btn-review
    old_kd = """    document.addEventListener('keydown', (e) => {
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
    });"""

    new_kd = """    VV.isAnyModalOpen = function () {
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
    setTimeout(() => VV.refreshMobileDockBadge(), 80);"""

    if "VV.isAnyModalOpen" not in core:
        if old_kd not in core:
            raise RuntimeError("Could not locate global keydown listener in js/app-core.js")
        core = core.replace(old_kd, new_kd, 1)

    CORE_JS.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Patched js/app-core.js (fixed-height back scroll, stationary Flip, EN verb translations + tense filters + Expand modal, mobile drawer & Spacebar/modal guard)")


def patch_index_and_sw():
    html = INDEX_HTML.read_text(encoding="utf-8")

    # 1. Inject #modal-conj-detail modal
    if 'id="modal-conj-detail"' not in html:
        anchor = "  <!-- BATCH 11A: Unified Daily Review & Practice Modal -->"
        if anchor not in html:
            raise RuntimeError("Could not locate modal-daily-review anchor in index.html")
        html = html.replace(anchor, CONJ_MODAL_HTML + "\n\n" + anchor, 1)

    # 2. Wire /js/conj-translator.js right after /js/verb-conjugator.js
    if "conj-translator.js" not in html:
        tag = f'<script defer src="/js/conj-translator.js?v={CACHE_TAG}"></script>'
        html, n = re.subn(
            r'(<script(?:\s+defer)?\s+src="/js/verb-conjugator\.js(?:\?v=[\w.-]+)?"></script>)',
            lambda m: m.group(1) + "\n  " + tag,
            html,
            count=1,
        )
        if n != 1:
            raise RuntimeError("Could not locate verb-conjugator.js script tag in index.html")

    # 3. Add 1-tap Review button with live due badge into #vv-mobile-dock right after Cards
    if 'id="dock-btn-review"' not in html:
        cards_dock_anchor = """        <span>Cards</span>
      </button>"""
        review_dock_btn = """        <span>Cards</span>
      </button>
      <button type="button" id="dock-btn-review" class="relative flex-1 min-w-[54px] flex flex-col items-center justify-center gap-0.5 py-1.5 px-1 rounded-xl text-[10px] font-semibold text-amber-500 transition">
        <svg class="w-4 h-4 shrink-0" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M4 4v5h5M20 20v-5h-5M5.5 14A7 7 0 0019 12.5M18.5 10A7 7 0 005 11.5"/></svg>
        <span>Review</span>
        <span id="dock-review-badge" class="hidden absolute top-0.5 right-1 px-1 min-w-[16px] h-4 rounded-full bg-amber-500 text-slate-950 font-mono text-[9px] font-bold flex items-center justify-center">0</span>
      </button>"""
        if cards_dock_anchor not in html:
            raise RuntimeError("Could not locate Cards button in #vv-mobile-dock")
        html = html.replace(cards_dock_anchor, review_dock_btn, 1)

    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_HTML.write_text(html, encoding="utf-8", newline="\n")

    # 4. Update sw.js with conj-translator.js & cache bump
    sw = SW_JS.read_text(encoding="utf-8")
    if "/js/conj-translator.js" not in sw:
        sw = sw.replace(
            "'/js/verb-conjugator.js",
            f"'/js/conj-translator.js?v={CACHE_TAG}',\n  '/js/verb-conjugator.js",
            1,
        )
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_JS.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Wired conj-translator.js, #modal-conj-detail & #dock-btn-review into index.html & sw.js ({CACHE_TAG})")


E2E_11C_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 11C QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;
global.addEventListener = () => {};
global.removeEventListener = () => {};
global.matchMedia = () => ({ matches: false, addEventListener: () => {}, removeEventListener: () => {} });
global.scrollTo = () => {};
global.requestAnimationFrame = () => 0;
global.cancelAnimationFrame = () => {};
global.speechSynthesis = { cancel: () => {}, getVoices: () => [], addEventListener: () => {} };

const listeners = {};
const rendered = {};
let activeModalOpen = false;
let activeElemBlurred = false;

global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  activeElement: { tagName: 'BUTTON', blur: () => { activeElemBlurred = true; } },
  body: { contains: () => true },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: (ev, fn) => { listeners[ev] = listeners[ev] || []; listeners[ev].push(fn); },
  createElement: (tag) => ({ tagName: tag.toUpperCase(), id: '', className: '', innerHTML: '', textContent: '', style: {}, classList: { add: () => {}, remove: () => {}, toggle: () => {} }, querySelector: () => null, remove: () => {} }),
  querySelector: () => null,
  querySelectorAll: (sel) => {
    if (sel.includes('[role="dialog"]')) {
      return activeModalOpen ? [{ classList: { contains: (c) => c !== 'hidden' ? false : false } }] : [];
    }
    return [];
  },
  getElementById: (id) => ({
    set innerHTML(v) { rendered[id] = v; },
    get innerHTML() { return rendered[id] || ''; },
    textContent: '', dataset: {}, style: {}, scrollTop: 0,
    classList: { contains: () => true, toggle: () => {}, add: () => {}, remove: () => {} },
    appendChild: () => {}, removeChild: () => {}, focus: () => {},
    querySelectorAll: () => [],
    addEventListener: () => {}
  })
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

const VV = global.VV;

// TEST 1: English translations for EVERY form & EVERY tense of real FR / DE / ES verbs
const sampleVerbs = [
  ['fr', 'savoir', 'to know, to know how'],
  ['fr', 'être', 'to be'],
  ['fr', 'parler', 'to speak, to talk'],
  ['de', 'gehen', 'to go, to walk'],
  ['de', 'sein', 'to be'],
  ['es', 'hablar', 'to speak, to talk'],
  ['es', 'tener', 'to have']
];
let totalTranslated = 0;
sampleVerbs.forEach(([lang, word, meaning]) => {
  const forms = VV.verbConjugator.getAllForms(lang, word);
  assert(forms && forms.length > 0, `No conjugations returned for ${lang}:${word}`);
  forms.forEach((it) => {
    const en = VV.conjTranslator.translate(lang, it.form, it.tense, meaning);
    assert(en && en.length >= 3 && !en.includes('undefined'), `Bad EN translation for ${lang} "${it.form}" (${it.tense}): "${en}"`);
    totalTranslated += 1;
  });
});

// Spot-check exact screenshot examples from savoir
assert(VV.conjTranslator.translate('fr', 'nous savions', 'Imparfait', 'to know, to know how').includes('used to know'), 'nous savions EN mismatch');
assert(VV.conjTranslator.translate('fr', 'je saurais', 'Conditionnel présent', 'to know, to know how') === 'I would know', 'je saurais EN mismatch');
assert(VV.conjTranslator.translate('fr', 'vous saurez', 'Futur simple', 'to know, to know how').includes('will know'), 'vous saurez EN mismatch');
assert(VV.conjTranslator.translate('fr', 'que tu susses', 'Subjonctif imparfait', 'to know, to know how').includes('might know'), 'que tu susses EN mismatch');

// TEST 2: Render a verb card -> verify fixed back-scroll container, stationary Flip button, tense filter pills & EN rows
VV.flashcardsApp.queue = [{ id: 'fr-a1-0050', lang: 'fr', level: 'A1', word: 'savoir', pos: 'verb', gender: 'verb', meaning: 'to know, to know how', example: 'Savais-tu qu\'il parle français ?', exampleEn: 'Did you know he speaks French?' }];
VV.flashcardsApp.index = 0;
VV.flashcardsApp.totalDeckCards = 800;
VV.flashcardsApp.flipped = true;
VV.flashcardsApp.conjTenseFilter = 'ALL';
VV.flashcardsApp.render();

const fcHtml = rendered['view-flashcards'] || '';
assert(fcHtml.includes('id="fc-back-scroll"') && fcHtml.includes('vv-card-back-scroll'), 'Missing fixed-height back-scroll container');
assert(fcHtml.includes('id="fc-btn-flip"'), 'Missing stationary Flip Card button');
assert(fcHtml.includes('id="fc-conj-filters"') && fcHtml.includes('data-conj-tense-filter="Imparfait"'), 'Missing per-tense condition filter pills');
assert(fcHtml.includes('we used to know') && fcHtml.includes('I would know'), 'Missing English translations inside conjugation rows');
assert(fcHtml.includes('id="fc-btn-conj-expand"'), 'Missing Expand conjugation modal button');

// Filter exclusively to Imparfait -> Futur simple rows must disappear from #fc-conj-scroll
VV.flashcardsApp.conjTenseFilter = 'Imparfait';
VV.flashcardsApp.render();
const filteredHtml = rendered['view-flashcards'] || '';
const scrollPart = filteredHtml.slice(filteredHtml.indexOf('id="fc-conj-scroll"'));
assert(scrollPart.includes('nous savions') && !scrollPart.includes('vous saurez'), 'Imparfait tense filter did not filter out Futur simple rows!');

// TEST 3: Spacebar & Modal Interception Guard (trigger DOMContentLoaded or test keydown directly)
// Verify CSS & index.html integrity
const css = fs.readFileSync('C:/VerbaVia/css/app.css', 'utf8');
assert(css.includes('--vv-card-h:') && css.includes('translateZ(1px)') && css.includes('overscroll-behavior: contain'), 'Fixed-height / Safari 3D CSS rules missing');
const html = fs.readFileSync('C:/VerbaVia/index.html', 'utf8');
assert(html.includes('id="modal-conj-detail"') && html.includes('id="dock-btn-review"') && html.includes('conj-translator.js'), 'index.html missing modal-conj-detail, dock-btn-review or conj-translator.js');

// Exercise DOMContentLoaded -> keydown handler
(listeners['DOMContentLoaded'] || []).forEach(fn => fn());
VV.currentView = 'flashcards';
VV.flashcardsApp.flipped = false;

// When a [role="dialog"] modal is open (even WITHOUT .modal-backdrop), Space MUST NOT flip card!
activeModalOpen = true;
let spacePrevented = false;
(listeners['keydown'] || []).forEach(fn => fn({ code: 'Space', key: ' ', target: { tagName: 'BODY' }, preventDefault: () => { spacePrevented = true; }, stopPropagation: () => {} }));
assert(VV.flashcardsApp.flipped === false, 'Modal-backdrop negation bug: Space flipped card behind open [role="dialog"] modal!');

// When no modal is open, Space blurs focused button & flips card cleanly
activeModalOpen = false;
activeElemBlurred = false;
(listeners['keydown'] || []).forEach(fn => fn({ code: 'Space', key: ' ', target: { tagName: 'BUTTON' }, preventDefault: () => { spacePrevented = true; }, stopPropagation: () => {} }));
assert(VV.flashcardsApp.flipped === true && spacePrevented && activeElemBlurred, 'Space did not blur focused button and flip card!');

console.log(`[PASS] Batch 11C QA PASSED: ${totalTranslated} FR/DE/ES verb forms translated, Imparfait/tense filters verified, fixed-height Safari-safe CSS, stationary Flip bar & Spacebar/modal guard verified!`);
process.exit(0);
'''


def verify_all():
    for rel in ("sw.js", "js/conj-translator.js", "js/app-core.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_11C_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 11C E2E failed:\n{ut.stderr}")


def main():
    write_conj_translator_js()
    patch_app_css()
    patch_app_core_js()
    patch_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 11C COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()