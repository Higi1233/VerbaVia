/* VerbaVia Batch 9G: Objective-Aware Beginner-Trap Cloze Distractor Engine (FR / DE / ES) */
(function () {
  const VV = (window.VV = window.VV || {});
  if (VV.clozeTraps && VV.clozeTraps._v9g) return;

  // Ordered trap families: first matching group supplies primary distractors (masculine/feminine/neuter/case/confusables)
  const TRAP_FAMILIES = {
    fr: [
      { obj: 'article_gender', label: 'Article & Gender Trap', items: ['le', 'la', "l'", 'les'] },
      { obj: 'article_gender', label: 'Article & Gender Trap', items: ['un', 'une', 'des', 'du'] },
      { obj: 'article_gender', label: 'Contraction & Gender Trap', items: ['du', 'de la', "de l'", 'des'] },
      { obj: 'article_gender', label: 'Contraction & Gender Trap', items: ['au', '\u00e0 la', "\u00e0 l'", 'aux'] },
      { obj: 'article_gender', label: 'Demonstrative Trap', items: ['ce', 'cet', 'cette', 'ces'] },
      { obj: 'article_gender', label: 'Possessive Trap', items: ['mon', 'ma', 'mes', 'son', 'sa', 'ses', 'ton', 'ta', 'tes'] },
      { obj: 'article_gender', label: 'Possessive Trap', items: ['notre', 'nos', 'votre', 'vos', 'leur', 'leurs'] },
      { obj: 'grammar_trap', label: 'Relative Pronoun Trap', items: ['qui', 'que', 'dont', 'o\u00f9', 'lequel', 'laquelle'] },
      { obj: 'grammar_trap', label: 'Object Pronoun Trap', items: ['lui', 'leur', 'y', 'en', 'me', 'te', 'se', 'nous', 'vous'] },
      { obj: 'grammar_trap', label: 'Subject Pronoun Trap', items: ['je', 'tu', 'il', 'elle', 'on', 'nous', 'vous', 'ils', 'elles'] },
      { obj: 'grammar_trap', label: 'Time Preposition Trap', items: ['depuis', 'pendant', 'pour', 'dans', 'en'] },
      { obj: 'grammar_trap', label: 'Preposition Trap', items: ['\u00e0', 'de', 'dans', 'en', 'sur', 'sous', 'avec', 'sans', 'chez', 'par', 'pour', 'vers', 'entre'] },
      { obj: 'grammar_trap', label: 'Connector Trap', items: ['mais', 'ou', 'et', 'donc', 'car', 'parce que', 'cependant', 'pourtant', 'bien que', 'quand', 'si'] },
      { obj: 'grammar_trap', label: 'Negation & Quantifier Trap', items: ['pas', 'plus', 'jamais', 'rien', 'personne', 'aucun', 'encore', 'd\u00e9j\u00e0'] },
      { obj: 'grammar_trap', label: 'Quantifier Trap', items: ['tout', 'toute', 'tous', 'toutes', 'chaque', 'quelque', 'beaucoup', 'peu', 'trop', 'tr\u00e8s', 'assez'] }
    ],
    de: [
      { obj: 'article_gender', label: 'Article & Gender Trap', items: ['der', 'die', 'das', 'den', 'dem', 'des'] },
      { obj: 'article_gender', label: 'Article & Case Trap', items: ['ein', 'eine', 'einen', 'einem', 'einer', 'eines'] },
      { obj: 'article_gender', label: 'Negation & Case Trap', items: ['kein', 'keine', 'keinen', 'keinem', 'keiner', 'keines'] },
      { obj: 'article_gender', label: 'Possessive & Case Trap', items: ['mein', 'meine', 'meinen', 'meinem', 'meiner'] },
      { obj: 'article_gender', label: 'Possessive & Case Trap', items: ['dein', 'deine', 'deinen', 'deinem', 'deiner'] },
      { obj: 'article_gender', label: 'Possessive & Case Trap', items: ['sein', 'seine', 'seinen', 'seinem', 'seiner'] },
      { obj: 'article_gender', label: 'Possessive & Case Trap', items: ['unser', 'unsere', 'unseren', 'unserem', 'ihr', 'ihre', 'ihren', 'ihrem'] },
      { obj: 'article_gender', label: 'Demonstrative & Case Trap', items: ['dieser', 'diese', 'dieses', 'diesen', 'diesem'] },
      { obj: 'article_gender', label: 'Contraction & Case Trap', items: ['im', 'ins', 'am', 'ans', 'zum', 'zur', 'vom', 'beim'] },
      { obj: 'grammar_trap', label: 'Conjunction Trap', items: ['wenn', 'wann', 'als', 'weil', 'obwohl', 'dass', 'denn', 'aber', 'sondern', 'und', 'oder'] },
      { obj: 'grammar_trap', label: 'Pronoun & Case Trap', items: ['ich', 'mich', 'mir', 'du', 'dich', 'dir', 'er', 'ihn', 'ihm', 'sie', 'es', 'wir', 'uns', 'ihr', 'euch', 'sich'] },
      { obj: 'grammar_trap', label: 'Preposition Trap', items: ['nach', 'zu', 'in', 'an', 'auf', 'mit', 'von', 'bei', 'aus', 'f\u00fcr', 'seit', 'vor', '\u00fcber', 'unter', 'durch', 'gegen', 'ohne'] },
      { obj: 'grammar_trap', label: 'Adverb Trap', items: ['schon', 'noch', 'immer', 'nie', 'oft', 'sehr', 'auch', 'nur', 'hier', 'dort', 'heute', 'morgen', 'gestern'] }
    ],
    es: [
      { obj: 'article_gender', label: 'Article & Gender Trap', items: ['el', 'la', 'los', 'las', 'lo'] },
      { obj: 'article_gender', label: 'Article & Gender Trap', items: ['un', 'una', 'unos', 'unas'] },
      { obj: 'article_gender', label: 'Contraction & Gender Trap', items: ['al', 'del', 'a la', 'de la'] },
      { obj: 'article_gender', label: 'Demonstrative & Neuter Trap', items: ['este', 'esta', 'esto', 'estos', 'estas'] },
      { obj: 'article_gender', label: 'Demonstrative & Neuter Trap', items: ['ese', 'esa', 'eso', 'esos', 'esas'] },
      { obj: 'article_gender', label: 'Demonstrative & Neuter Trap', items: ['aquel', 'aquella', 'aquello', 'aquellos', 'aquellas'] },
      { obj: 'article_gender', label: 'Possessive Trap', items: ['mi', 'mis', 'tu', 'tus', 'su', 'sus', 'nuestro', 'nuestra', 'nuestros', 'nuestras'] },
      { obj: 'grammar_trap', label: 'Preposition Trap', items: ['por', 'para', 'de', 'a', 'en', 'con', 'sin', 'sobre', 'entre', 'hacia', 'desde', 'hasta'] },
      { obj: 'grammar_trap', label: 'Connector Trap', items: ['pero', 'sino', 'porque', 'aunque', 'sin embargo', 'y', 'o', 'si', 'que', 'cuando', 'donde', 'como'] },
      { obj: 'grammar_trap', label: 'Pronoun Trap', items: ['lo', 'la', 'le', 'los', 'las', 'les', 'me', 'te', 'se', 'nos', 'os'] },
      { obj: 'grammar_trap', label: 'Subject Pronoun Trap', items: ['yo', 't\u00fa', '\u00e9l', 'ella', 'usted', 'nosotros', 'vosotros', 'ellos', 'ellas'] },
      { obj: 'grammar_trap', label: 'Degree & Time Trap', items: ['muy', 'mucho', 'mucha', 'muchos', 'poco', 'm\u00e1s', 'menos', 'ya', 'todav\u00eda', 'siempre', 'nunca'] }
    ]
  };

  const ART_BEFORE_NOUN = {
    fr: ['de la', "de l'", '\u00e0 la', "\u00e0 l'", 'le', 'la', 'les', 'un', 'une', 'des', 'du', 'au', 'aux', 'ce', 'cet', 'cette', 'ces', 'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'son', 'sa', 'ses'],
    de: ['der', 'die', 'das', 'den', 'dem', 'des', 'ein', 'eine', 'einen', 'einem', 'einer', 'kein', 'keine', 'keinen', 'keinem', 'mein', 'meine', 'meinen', 'meinem', 'dieser', 'diese', 'dieses', 'diesen'],
    es: ['a la', 'de la', 'el', 'la', 'los', 'las', 'un', 'una', 'unos', 'unas', 'al', 'del', 'este', 'esta', 'estos', 'estas', 'ese', 'esa', 'mi', 'mis', 'su', 'sus']
  };

  const FR_IRR_ADJ = {
    beau: ['beau', 'belle', 'beaux', 'belles', 'bel'],
    nouveau: ['nouveau', 'nouvelle', 'nouveaux', 'nouvelles', 'nouvel'],
    vieux: ['vieux', 'vieille', 'vieilles', 'vieil'],
    bon: ['bon', 'bonne', 'bons', 'bonnes'],
    blanc: ['blanc', 'blanche', 'blancs', 'blanches'],
    long: ['long', 'longue', 'longs', 'longues'],
    faux: ['faux', 'fausse', 'fausses'],
    doux: ['doux', 'douce', 'douces'],
    frais: ['frais', 'fra\u00eeche', 'fra\u00eeches'],
    public: ['public', 'publique', 'publics', 'publiques'],
    gentil: ['gentil', 'gentille', 'gentils', 'gentilles'],
    bas: ['bas', 'basse', 'basses'],
    gros: ['gros', 'grosse', 'grosses'],
    heureux: ['heureux', 'heureuse', 'heureuses']
  };

  function shuffle(arr) {
    const a = (arr || []).slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      const t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  function matchCase(sample, target) {
    const s = String(sample || '');
    const t = String(target || '');
    if (!s || !t) return t;
    const isCap = /^[A-Z\u00c0-\u00de]/.test(s) && !/^[A-Z\u00c0-\u00de]{2,}$/.test(s);
    if (!isCap) return t;
    return t.charAt(0).toUpperCase() + t.slice(1);
  }

  function findFamily(lang, answer) {
    const l = String(lang || 'fr').toLowerCase();
    const a = String(answer || '').trim().toLowerCase().replace(/\u2019/g, "'");
    const fams = TRAP_FAMILIES[l] || [];
    for (const fam of fams) {
      if (fam.items.includes(a)) return fam;
    }
    return null;
  }

  function buildAdjectiveTraps(lang, baseWord, answer) {
    const l = String(lang || 'fr').toLowerCase();
    const w = String(baseWord || answer || '').trim().toLowerCase();
    const a = String(answer || '').trim().toLowerCase();
    if (!w || w.includes(' ')) return [];

    const forms = new Set();
    if (l === 'fr') {
      if (FR_IRR_ADJ[w]) {
        FR_IRR_ADJ[w].forEach((x) => forms.add(x));
      } else if (w.endsWith('eux')) {
        const st = w.slice(0, -1);
        [w, st + 'se', st + 'ses'].forEach((x) => forms.add(x));
      } else if (w.endsWith('if')) {
        const st = w.slice(0, -1);
        [w, w + 's', st + 've', st + 'ves'].forEach((x) => forms.add(x));
      } else if (w.endsWith('al')) {
        const st = w.slice(0, -2);
        [w, w + 'e', w + 'es', st + 'aux'].forEach((x) => forms.add(x));
      } else if (w.endsWith('er')) {
        const st = w.slice(0, -2);
        [w, w + 's', st + '\u00e8re', st + '\u00e8res'].forEach((x) => forms.add(x));
      } else if (w.endsWith('e')) {
        [w, w + 's', w.slice(0, -1), w.slice(0, -1) + 's'].forEach((x) => { if (x.length >= 2) forms.add(x); });
      } else {
        [w, w + 'e', w + 's', w + 'es'].forEach((x) => forms.add(x));
      }
    } else if (l === 'de') {
      const stem = w.endsWith('e') ? w.slice(0, -1) : w;
      [w, stem + 'e', stem + 'en', stem + 'es', stem + 'er', stem + 'em'].forEach((x) => forms.add(x));
    } else if (l === 'es') {
      if (w.endsWith('o') || w.endsWith('a')) {
        const st = w.slice(0, -1);
        [st + 'o', st + 'a', st + 'os', st + 'as'].forEach((x) => forms.add(x));
      } else if (w.endsWith('z')) {
        [w, w.slice(0, -1) + 'ces', w + 'a', w + 'o'].forEach((x) => forms.add(x));
      } else if (w.endsWith('e')) {
        [w, w + 's', w.slice(0, -1) + 'a', w.slice(0, -1) + 'o'].forEach((x) => forms.add(x));
      } else {
        [w, w + 'a', w + 'es', w + 'as'].forEach((x) => forms.add(x));
      }
    }

    forms.delete(a);
    return Array.from(forms).filter((x) => x && x !== a);
  }

  function buildVerbTraps(lang, cardWord, answer) {
    const l = String(lang || 'fr').toLowerCase();
    const a = String(answer || '').trim().toLowerCase();
    if (!VV.verbConjugator || typeof VV.verbConjugator.getAllForms !== 'function') return [];
    const all = VV.verbConjugator.getAllForms(l, cardWord) || [];
    if (!all.length) return [];

    // Extract clean conjugated bare verb forms (preferring single-word finite/infinitive/participle traps)
    const skipProns = new Set([
      'je', 'tu', 'il', 'elle', 'nous', 'vous', 'ils', 'elles', 'que', 'qu', 'en', 'me', 'te', 'se', 'toi',
      'ich', 'du', 'er', 'sie', 'es', 'wir', 'ihr', 'mich', 'dich', 'sich', 'uns', 'euch',
      'yo', 't\u00fa', '\u00e9l', 'ella', 'nosotros', 'vosotros', 'ellos', 'ellas', 'ud', 'uds', 'no', 'os'
    ]);

    const sameTense = [];
    const otherForms = [];
    const seen = new Set([a]);

    // Identify which tense(s) contain the exact answer so we prioritize same-tense person traps first!
    const ansTenses = new Set();
    all.forEach((it) => {
      const clean = String(it.form || '').replace(/\([^)]*\)/g, '').trim();
      const toks = clean.toLowerCase().match(/[a-z\u00e0-\u024f\u0153\u00df]+/g) || [];
      if (toks.includes(a)) ansTenses.add(it.tense);
    });

    all.forEach((it) => {
      const clean = String(it.form || '').replace(/\([^)]*\)/g, '').trim();
      // Pull the main verb token(s) after stripping subject pronouns
      const parts = clean.split(/\s+/).map((p) => p.includes("'") ? p.split("'").pop() : p);
      const core = parts.filter((p) => {
        const pl = p.toLowerCase().replace(/[!.,?]/g, '');
        return pl && !skipProns.has(pl) && !pl.includes('/');
      });
      if (core.length !== 1) return;
      const cand = core[0].replace(/[!.,?]/g, '');
      const cl = cand.toLowerCase();
      if (!cl || seen.has(cl)) return;
      seen.add(cl);
      if (ansTenses.has(it.tense)) sameTense.push(cand);
      else otherForms.push(cand);
    });

    // Include infinitive as a classic beginner trap if the blanked answer is conjugated
    const inf = String(cardWord || '').trim();
    if (inf && !inf.includes(' ') && !seen.has(inf.toLowerCase())) {
      sameTense.push(inf);
      seen.add(inf.toLowerCase());
    }

    return shuffle(sameTense).concat(shuffle(otherForms));
  }

  VV.clozeTraps = {
    _v9g: true,

    // Finds a clean preceding article right before a noun card inside `sentence`
    findArticleBlankForNoun(sentence, card) {
      if (!sentence || !card || String(card.pos || '').toLowerCase() !== 'noun') return null;
      const lang = String(card.lang || 'fr').toLowerCase();
      const word = String(card.word || '').trim();
      if (!word || word.includes(' ')) return null;

      const raw = String(sentence);
      const escW = word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      const isLetter = (ch) => /[A-Za-z\u00c0-\u024f\u0152\u0153\u00df]/.test(ch || '');

      // 1. Check French elided l' before vowel-initial noun (e.g., "C'est l'ami." -> "C'est _______ ami.")
      if (lang === 'fr') {
        const elideRe = new RegExp("(l['\u2019])(" + escW + ")", 'i');
        const em = elideRe.exec(raw);
        if (em && !isLetter(raw[em.index - 1]) && !isLetter(raw[em.index + em[0].length])) {
          const matchedArt = em[1].replace('\u2019', "'");
          const clozeSentence = raw.slice(0, em.index) + '_______ ' + raw.slice(em.index + em[1].length);
          return {
            clozeSentence,
            clozeAnswer: matchedArt,
            objective: 'article_gender',
            objectiveLabel: 'Article & Gender Trap'
          };
        }
      }

      // 2. Check space-separated articles & contractions directly preceding the noun
      const arts = ART_BEFORE_NOUN[lang] || [];
      for (const art of arts) {
        const escA = art.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        const re = new RegExp('(' + escA + ')(\\s+)(' + escW + ')', 'i');
        const m = re.exec(raw);
        if (!m) continue;
        const s = m.index;
        const e = s + m[0].length;
        if (!isLetter(raw[s - 1]) && !isLetter(raw[e])) {
          const matchedArt = m[1];
          const clozeSentence = raw.slice(0, s) + '_______' + raw.slice(s + matchedArt.length);
          return {
            clozeSentence,
            clozeAnswer: matchedArt,
            objective: 'article_gender',
            objectiveLabel: 'Article & Gender Trap'
          };
        }
      }
      return null;
    },

    classifyObjective(lang, card, answer, forcedObjective) {
      if (forcedObjective === 'article_gender') {
        return { objective: 'article_gender', label: 'Article & Gender Trap' };
      }
      const fam = findFamily(lang, answer);
      if (fam) return { objective: fam.obj, label: fam.label };
      const pos = String((card && card.pos) || '').toLowerCase();
      if (pos === 'verb') return { objective: 'verb_form', label: 'Verb Form Trap' };
      if (pos === 'adj') return { objective: 'agreement_trap', label: 'Agreement Trap' };
      if (pos === 'noun') return { objective: 'lexical_noun', label: 'Fill in the Blank' };
      return { objective: 'grammar_trap', label: 'Fill in the Blank' };
    },

    buildOptions(lang, card, answer, forcedObjective, pools) {
      const l = String(lang || (card && card.lang) || 'fr').toLowerCase();
      const ansRaw = String(answer || '').trim();
      const ansLow = ansRaw.toLowerCase().replace(/\u2019/g, "'");
      const pos = String((card && card.pos) || '').toLowerCase();
      const clsInfo = this.classifyObjective(l, card, ansRaw, forcedObjective);
      const preserveCase = !(l === 'de' && pos === 'noun' && clsInfo.objective === 'lexical_noun');
      const dists = [];
      const seen = new Set([ansLow]);

      const pushCand = (cand) => {
        if (dists.length >= 3) return;
        const c = String(cand || '').trim();
        const cl = c.toLowerCase().replace(/\u2019/g, "'");
        if (!cl || seen.has(cl)) return;
        seen.add(cl);
        dists.push(preserveCase ? matchCase(ansRaw, c) : c);
      };

      // 1. Closed-class / Article / Gender / Case Trap Families (ALWAYS primary for articles, pronouns, preps, conjs)
      const fam = findFamily(l, ansLow);
      if (fam) {
        // For DE definite articles (der/die/das/den), guarantee all 3 genders (masc/fem/neut) appear in the 4 choices!
        if (l === 'de' && ['der', 'die', 'das'].includes(ansLow)) {
          ['der', 'die', 'das', 'den'].forEach(pushCand);
        } else if (l === 'fr' && ['le', 'la', "l'", 'les'].includes(ansLow)) {
          ['le', 'la', "l'", 'les'].forEach(pushCand);
        } else if (l === 'es' && ['el', 'la', 'los', 'las'].includes(ansLow)) {
          ['el', 'la', 'los', 'las'].forEach(pushCand);
        } else {
          // Pick closest traps first (keeping gender/number siblings together), then shuffle remainder
          const idx = fam.items.indexOf(ansLow);
          const nearby = fam.items.slice(Math.max(0, idx - 2), Math.min(fam.items.length, idx + 4));
          shuffle(nearby).forEach(pushCand);
          shuffle(fam.items).forEach(pushCand);
        }
      }

      // 2. Verb Conjugation Traps (wrong person / tense / infinitive of same verb)
      if (dists.length < 3 && pos === 'verb' && clsInfo.objective === 'verb_form') {
        buildVerbTraps(l, card && card.word, ansRaw).forEach(pushCand);
      }

      // 3. Adjective Gender / Number / Case Agreement Traps
      if (dists.length < 3 && pos === 'adj' && clsInfo.objective === 'agreement_trap') {
        buildAdjectiveTraps(l, card && card.word, ansRaw).slice(0, 3).forEach(pushCand);
      }

      // 4. Lexical Noun Cloze: prefer SAME-GENDER nouns first so the article doesn't spoil the answer!
      const masteredCards = (pools && pools.masteredCards) || [];
      const sourceCards = (pools && pools.sourceCards) || [];
      const poolSample = (pools && pools.poolSample) || [];
      const cardGender = String((card && card.gender) || '').toLowerCase();

      const ansHasSpace = ansRaw.includes(' ');
      const tryCardPool = (arr, matchPos, matchGender) => {
        for (const cand of arr) {
          if (dists.length >= 3) break;
          const cw = String((cand && cand.word) || '').trim();
          if (!cw || (!ansHasSpace && cw.includes(' ')) || seen.has(cw.toLowerCase())) continue;
          if (matchPos && cand.pos && pos && String(cand.pos).toLowerCase() !== pos) continue;
          if (matchGender && cardGender && String(cand.gender || '').toLowerCase() !== cardGender) continue;
          pushCand(cw);
        }
      };

      if (dists.length < 3) {
        const mShuf = shuffle(masteredCards);
        const sShuf = shuffle(sourceCards);
        const pShuf = shuffle(poolSample);
        if (pos === 'noun' && cardGender) {
          tryCardPool(mShuf, true, true);
          tryCardPool(sShuf, true, true);
          tryCardPool(pShuf, true, true);
        }
        tryCardPool(mShuf, true, false);
        tryCardPool(sShuf, true, false);
        tryCardPool(pShuf, true, false);
        tryCardPool(mShuf, false, false);
        tryCardPool(pShuf, false, false);
      }

      return {
        options: shuffle([ansRaw, ...dists]),
        objective: clsInfo.objective,
        objectiveLabel: clsInfo.label
      };
    }
  };
})();
