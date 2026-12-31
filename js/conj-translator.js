/* VerbaVia Batch 11C: Conjugation English Translation Engine (FR / DE / ES) */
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
