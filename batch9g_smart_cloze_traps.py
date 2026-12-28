#!/usr/bin/env python3
r"""
VerbaVia Batch 9G: Objective-Aware Beginner-Trap Cloze Engine (js/cloze-traps.js)
- Fixes article-vs-noun blanking mismatch in VV.checkpointApp.
- Introduces objective-specific trap distractors across FR / DE / ES:
    * Article & Gender Traps (masculine, feminine, neuter, plural, elision & case sets)
      with anti-spoiler hover tooltips on the target noun.
    * Same-gender lexical noun distractors (eliminates article-giveaway guessing).
    * Adjective gender/number/case agreement traps (grand/grande/grands, gut/gute/guten/gutes, nuevo/nueva/nuevos/nuevas).
    * Verb conjugation person/tense/infinitive traps via VV.verbConjugator.
    * Closed-class grammar trap families (dont/que/qui/où, weil/obwohl/wenn/als/denn, por/para/de/en).
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
TRAPS_JS = ROOT / "js" / "cloze-traps.js"
CORE_PATH = ROOT / "js" / "app-core.js"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261228b9g"


CLOZE_TRAPS_CODE = r'''/* VerbaVia Batch 9G: Objective-Aware Beginner-Trap Cloze Distractor Engine (FR / DE / ES) */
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

      const tryCardPool = (arr, matchPos, matchGender) => {
        for (const cand of arr) {
          if (dists.length >= 3) break;
          const cw = String((cand && cand.word) || '').trim();
          if (!cw || cw.includes(' ') || seen.has(cw.toLowerCase())) continue;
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
'''


def write_cloze_traps_js():
    TRAPS_JS.write_text(CLOZE_TRAPS_CODE.lstrip(), encoding="utf-8", newline="\n")
    print(f"[OK] Wrote js/cloze-traps.js ({TRAPS_JS.stat().st_size / 1024:.1f} KB)")


def patch_app_core():
    core = CORE_PATH.read_text(encoding="utf-8")

    # 1. Fix findTargetHitInSentence so noun cards NEVER match their article (e.g. 'le') instead of the noun ('moteur')
    old_find = """    findTargetHitInSentence(sentence, card) {
      const forms = this.getCardSurfaceForms(card);
      const toks = this.tokenizeSentence(sentence);
      for (const tok of toks) {
        const tl = tok.toLowerCase().replace(/\\u2019/g, "'");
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
    },"""

    new_find = """    findTargetHitInSentence(sentence, card) {
      const forms = this.getCardSurfaceForms(card);
      // Exclude noun article from word-target matching so e.g. 'le moteur' never blanks 'le' when testing 'moteur'
      if (card && String(card.pos || '').toLowerCase() === 'noun' && card.article) {
        const artLow = String(card.article).trim().toLowerCase();
        forms.delete(artLow);
        if (artLow === "l'") { forms.delete('le'); forms.delete('la'); }
      }
      const toks = this.tokenizeSentence(sentence);
      for (const tok of toks) {
        const tl = tok.toLowerCase().replace(/\\u2019/g, "'");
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
    },"""

    if old_find not in core:
        raise RuntimeError("Could not locate findTargetHitInSentence in js/app-core.js")
    core = core.replace(old_find, new_find, 1)

    # 2. Enhance pickBestClozeCandidate to support intentional Article & Gender Trap cloze (~40% of noun clozes)
    old_pick = """      let best = null;
      candidates.forEach((cand) => {
        const hit = this.findTargetHitInSentence(cand.tx, card);
        if (!hit) return;
        const clozeSentence = this.replaceWholeWordOnce(cand.tx, hit);
        if (!clozeSentence) return;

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
            clozeAnswer: hit
          };
        }
      });"""

    new_pick = """      const wantArticleTrap = String((card && card.pos) || '').toLowerCase() === 'noun' && Math.random() < 0.42;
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
      });"""

    if old_pick not in core:
        raise RuntimeError("Could not locate pickBestClozeCandidate loop in js/app-core.js")
    core = core.replace(old_pick, new_pick, 1)

    # 3. Anti-spoiler tooltips: hide noun article inside hover tooltip when testing Article & Gender Trap
    old_tip_sig = "    renderClozeWithTooltips(clozeSentence, lang, masteredSet, vocabDict) {"
    new_tip_sig = "    renderClozeWithTooltips(clozeSentence, lang, masteredSet, vocabDict, hideArticleForWord) {"
    if old_tip_sig not in core:
        raise RuntimeError("Could not locate renderClozeWithTooltips signature in js/app-core.js")
    core = core.replace(old_tip_sig, new_tip_sig, 1)

    old_tip_head = "        const headLine = g.pos ? `${g.head} (${g.pos})` : g.head;"
    new_tip_head = (
        "        let dispHead = g.head;\n"
        "        if (hideArticleForWord && seg.toLowerCase() === String(hideArticleForWord).toLowerCase()) {\n"
        "          dispHead = String(hideArticleForWord);\n"
        "        }\n"
        "        const headLine = g.pos ? `${dispHead} (${g.pos})` : dispHead;"
    )
    if old_tip_head not in core:
        raise RuntimeError("Could not locate headLine in renderClozeWithTooltips")
    core = core.replace(old_tip_head, new_tip_head, 1)

    # 4. Delegate buildClozeOptions to VV.clozeTraps.buildOptions and store clozeObjective / clozeObjectiveLabel
    old_build_opts = """      const buildClozeOptions = (card, answer) => {
        const dists = [];
        const seen = new Set([String(answer || '').toLowerCase()]);
        const tryList = (arr, matchPos) => {
          for (const cand of arr) {
            if (dists.length >= 3) break;
            const cw = String(cand.word || '').trim();
            if (!cw || cw.includes(' ') || seen.has(cw.toLowerCase())) continue;
            if (matchPos && cand.pos && card.pos && cand.pos !== card.pos) continue;
            seen.add(cw.toLowerCase());
            dists.push(cw);
          }
        };
        const mShuf = this.shuffle(masteredCards);
        const sShuf = this.shuffle(sourceCards);
        tryList(mShuf, true);
        tryList(sShuf, true);
        tryList(mShuf, false);
        tryList(poolSample, true);
        tryList(poolSample, false);
        return this.shuffle([answer, ...dists]);
      };"""

    new_build_opts = """      const buildClozeOptions = (card, answer, forcedObjective) => {
        if (VV.clozeTraps && typeof VV.clozeTraps.buildOptions === 'function') {
          return VV.clozeTraps.buildOptions(lang, card, answer, forcedObjective, {
            masteredCards,
            sourceCards,
            poolSample
          });
        }
        return { options: [answer], objective: 'fill_blank', objectiveLabel: 'Fill in the Blank' };
      };"""

    if old_build_opts not in core:
        raise RuntimeError("Could not locate buildClozeOptions in js/app-core.js")
    core = core.replace(old_build_opts, new_build_opts, 1)

    old_push_cloze = """        questions.push({
          cardId: card.id,
          lang: card.lang,
          rawWord: card.word,
          word: card.article ? `${card.article} ${card.word}` : card.word,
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
          clozeOptions: buildClozeOptions(card, cz.clozeAnswer)
        });"""

    new_push_cloze = """        const trapRes = buildClozeOptions(card, cz.clozeAnswer, cz.forcedObjective || '');
        questions.push({
          cardId: card.id,
          lang: card.lang,
          rawWord: card.word,
          word: card.article ? `${card.article} ${card.word}` : card.word,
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
        });"""

    if old_push_cloze not in core:
        raise RuntimeError("Could not locate cloze push block in js/app-core.js")
    core = core.replace(old_push_cloze, new_push_cloze, 1)

    # 5. Pass anti-spoiler word + display objective badge inside Cloze render()
    old_cloze_render = """        const clozeRendered = this.renderClozeWithTooltips(
          q.clozeSentence,
          q.lang,
          this._sessionMasteredSet,
          this._sessionVocabDict
        );
        promptBlock = `
          <div class="rounded-xl bg-slate-50 dark:bg-slate-950/75 border border-slate-200 dark:border-slate-800 p-4 space-y-2 overflow-visible">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span class="text-[10px] font-mono uppercase tracking-wider text-emerald-500 font-bold">Fill in the Blank</span>
              ${clozeRendered.tooltipCount > 0 ? '<span class="text-[10px] font-mono text-amber-500/90">Hover/tap dotted words for meanings</span>' : ''}
            </div>"""

    new_cloze_render = """        const clozeRendered = this.renderClozeWithTooltips(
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
            </div>"""

    if old_cloze_render not in core:
        raise RuntimeError("Could not locate Cloze render block in js/app-core.js")
    core = core.replace(old_cloze_render, new_cloze_render, 1)

    # 6. Bump checkpoint draft version flag so stale pre-9G drafts never replay old broken options
    core = core.replace("resumeDraft && resumeDraft.v8e", "resumeDraft && resumeDraft.v9g", 1)
    core = core.replace("v8e: true,", "v9g: true,", 1)

    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Patched js/app-core.js (fixed article blanking, wired VV.clozeTraps & anti-spoiler tooltips)")


def wire_index_and_sw():
    html = INDEX_PATH.read_text(encoding="utf-8")
    if "cloze-traps.js" not in html:
        tag = f'<script src="/js/cloze-traps.js?v={CACHE_TAG}"></script>'
        html, n = re.subn(
            r'(<script\s+src="/js/shadowing-coach\.js(?:\?v=[\w.-]+)?"></script>)',
            lambda m: m.group(1) + "\n  " + tag,
            html,
            count=1,
        )
        if n != 1:
            raise RuntimeError("Could not locate /js/shadowing-coach.js script tag in index.html")
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_PATH.read_text(encoding="utf-8")
    if "/js/cloze-traps.js" not in sw:
        sw = sw.replace(
            "'/js/shadowing-coach.js",
            f"'/js/cloze-traps.js?v={CACHE_TAG}',\n  '/js/shadowing-coach.js",
            1,
        )
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Wired js/cloze-traps.js into index.html & sw.js ({CACHE_TAG})")


E2E_9G_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 9G QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  body: { contains: () => true },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: () => ({ innerHTML: '', classList: { toggle: () => {}, add: () => {}, remove: () => {} }, appendChild: () => {}, removeChild: () => {} })
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/retention-engine.js');
require('C:/VerbaVia/js/data-vocab.js');
require('C:/VerbaVia/js/data-verbs.js');
require('C:/VerbaVia/js/verb-conjugator.js');
require('C:/VerbaVia/js/active-drills.js');
require('C:/VerbaVia/js/graded-readers.js');
require('C:/VerbaVia/js/exam-coach.js');
require('C:/VerbaVia/js/units-confusables.js');
require('C:/VerbaVia/js/shadowing-coach.js');
require('C:/VerbaVia/js/cloze-traps.js');
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;
const cp = VV.checkpointApp;
const ct = VV.clozeTraps;

// 1. EXACT SCREENSHOT BUG CHECK: "C'est le moteur."
const moteurCard = { id: 'fr-a1-0400', lang: 'fr', level: 'A1', word: 'moteur', pos: 'noun', gender: 'm', article: 'le', meaning: 'motor, engine', example: "C'est le moteur.", exampleEn: 'It is the motor.' };
const hitWord = cp.findTargetHitInSentence("C'est le moteur.", moteurCard);
assert(hitWord === 'moteur', 'findTargetHitInSentence MUST match "moteur", NOT "le"! Got: ' + hitWord);

// Intentional Article & Gender Trap on "C'est le moteur." -> options MUST be le/la/l'/les
const artBlank = ct.findArticleBlankForNoun("C'est le moteur.", moteurCard);
assert(artBlank && artBlank.clozeSentence === "C'est _______ moteur." && artBlank.clozeAnswer === 'le', 'Article blank failed: ' + JSON.stringify(artBlank));
const frArtOpts = ct.buildOptions('fr', moteurCard, 'le', 'article_gender', {});
assert(frArtOpts.options.length === 4 && ['le', 'la', "l'", 'les'].every(x => frArtOpts.options.includes(x)), 'FR article traps must be le/la/l\'/les, got: ' + JSON.stringify(frArtOpts.options));

// Anti-spoiler tooltip check: hovering "moteur" on Article & Gender Trap MUST NOT display "le moteur"
const tipRes = cp.renderClozeWithTooltips("C'est _______ moteur.", 'fr', new Set(), { moteur: { word: 'le moteur', pos: 'noun', meaning: 'motor' } }, 'moteur');
assert(!tipRes.html.includes('le moteur'), 'Tooltip spoiled the article "le" on Article & Gender Trap!');
assert(tipRes.html.includes('moteur (noun)') && tipRes.html.includes('motor'), 'Tooltip should still show bare lemma + meaning');

// 2. GERMAN GENDER + NEUTER + CASE TRAPS: "Das ist das Haus." & sentence-initial "Das Haus ist neu."
const hausCard = { id: 'de-a1-0050', lang: 'de', level: 'A1', word: 'Haus', pos: 'noun', gender: 'n', article: 'das', meaning: 'house' };
const deArtOpts = ct.buildOptions('de', hausCard, 'das', 'article_gender', {});
assert(['der', 'die', 'das', 'den'].every(x => deArtOpts.options.includes(x)), 'DE article traps missing masc/fem/neut/case: ' + JSON.stringify(deArtOpts.options));

const deCapOpts = ct.buildOptions('de', hausCard, 'Das', 'article_gender', {});
assert(['Der', 'Die', 'Das', 'Den'].every(x => deCapOpts.options.includes(x)), 'Sentence-initial capitalization not matched across DE options: ' + JSON.stringify(deCapOpts.options));

// 3. SPANISH GENDER & NUMBER TRAPS: "Es el problema."
const probCard = { id: 'es-a1-0060', lang: 'es', level: 'A1', word: 'problema', pos: 'noun', gender: 'm', article: 'el', meaning: 'problem' };
const esArtOpts = ct.buildOptions('es', probCard, 'el', 'article_gender', {});
assert(['el', 'la', 'los', 'las'].every(x => esArtOpts.options.includes(x)), 'ES article traps must be el/la/los/las: ' + JSON.stringify(esArtOpts.options));

// 4. VERB CONJUGATION TRAPS: "Je parle français." -> other conjugations of parler
const parlerCard = { id: 'fr-a1-0080', lang: 'fr', level: 'A1', word: 'parler', pos: 'verb', gender: 'verb', article: '', meaning: 'to speak' };
const verbOpts = ct.buildOptions('fr', parlerCard, 'parle', '', {});
assert(verbOpts.objective === 'verb_form' && verbOpts.options.length === 4 && verbOpts.options.every(o => o.startsWith('parl')), 'Verb traps should be competing forms of parler: ' + JSON.stringify(verbOpts.options));

// 5. ADJECTIVE AGREEMENT TRAPS: FR grand, DE gut (predicate vs inflected), ES nuevo
const frAdj = ct.buildOptions('fr', { lang: 'fr', word: 'grand', pos: 'adj' }, 'grand', '', {});
assert(frAdj.objective === 'agreement_trap' && frAdj.options.includes('grande') && frAdj.options.includes('grands'), 'FR adj agreement traps failed: ' + JSON.stringify(frAdj.options));

const deAdj = ct.buildOptions('de', { lang: 'de', word: 'gut', pos: 'adj' }, 'gut', '', {});
assert(deAdj.objective === 'agreement_trap' && deAdj.options.includes('gute') && deAdj.options.some(x => x === 'guten' || x === 'gutes' || x === 'guter'), 'DE adj agreement traps failed: ' + JSON.stringify(deAdj.options));

const esAdj = ct.buildOptions('es', { lang: 'es', word: 'nuevo', pos: 'adj' }, 'nuevo', '', {});
assert(esAdj.objective === 'agreement_trap' && esAdj.options.includes('nueva') && esAdj.options.includes('nuevos'), 'ES adj agreement traps failed: ' + JSON.stringify(esAdj.options));

// 6. CLOSED-CLASS GRAMMAR TRAPS: FR dont, DE weil, ES por
const frDont = ct.buildOptions('fr', { lang: 'fr', word: 'dont', pos: 'pron' }, 'dont', '', {});
assert(frDont.options.every(o => ['qui', 'que', 'dont', 'où', 'lequel', 'laquelle'].includes(o)), 'FR dont traps failed: ' + JSON.stringify(frDont.options));

const deWeil = ct.buildOptions('de', { lang: 'de', word: 'weil', pos: 'conj' }, 'weil', '', {});
assert(deWeil.options.every(o => ['wenn', 'wann', 'als', 'weil', 'obwohl', 'dass', 'denn', 'aber', 'sondern', 'und', 'oder'].includes(o)), 'DE weil traps failed: ' + JSON.stringify(deWeil.options));

const esPor = ct.buildOptions('es', { lang: 'es', word: 'por', pos: 'prep' }, 'por', '', {});
assert(esPor.options.includes('para'), 'ES por traps MUST include para: ' + JSON.stringify(esPor.options));

// 7. REAL-DECK INTEGRATION AUDIT across FR, DE, ES A1 (0-mastered learner -> all 10 Qs are Cloze)
const ART_SET = new Set(['le', 'la', "l'", 'les', 'un', 'une', 'des', 'du', 'au', 'aux', 'der', 'die', 'das', 'den', 'dem', 'des', 'ein', 'eine', 'einen', 'einem', 'einer', 'eines', 'el', 'lo', 'los', 'las', 'una', 'unos', 'unas', 'al', 'del']);
for (const lang of ['fr', 'de', 'es']) {
  const deck = JSON.parse(fs.readFileSync(`C:/VerbaVia/decks/${lang}/a1.json`, 'utf8'));
  const bank = JSON.parse(fs.readFileSync(`C:/VerbaVia/decks/quiz-bank-${lang}.json`, 'utf8'));
  VV.state.srs = {};
  const sample = deck.slice(10, 35);
  const built = cp.buildSession(sample, deck, bank);
  built.questions.forEach((q) => {
    assert(q.type === 'cloze_context', `Expected cloze for 0-mastered ${lang}`);
    const lowerOpts = q.clozeOptions.map(x => x.toLowerCase());
    assert(new Set(lowerOpts).size === lowerOpts.length, `Duplicate cloze options in ${lang}: ${JSON.stringify(q.clozeOptions)}`);
    if (q.clozeObjective === 'article_gender') {
      assert(lowerOpts.every(o => ART_SET.has(o) || o.includes(' ') || /^(ce|cet|cette|ces|mon|ma|mes|ton|ta|tes|son|sa|ses|mein|dein|sein|dies|kein|este|esta|esto|ese|esa|mi|su|im|ins|am|zum|zur|vom|beim)/.test(o)),
        `Non-article option leaked into article_gender (${lang}): ${JSON.stringify(q.clozeOptions)}`);
    }
  });
}

console.log('[PASS] Batch 9G QA PASSED: FR/DE/ES Article & Gender (m/f/n/case), Verb Conjugation, Adjective Agreement & Closed-Class Traps verified across real A1 decks!');
process.exit(0);
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/cloze-traps.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_9G_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 9G E2E failed:\n{ut.stderr}")


def main():
    write_cloze_traps_js()
    patch_app_core()
    wire_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 9G COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()