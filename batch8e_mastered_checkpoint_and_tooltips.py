#!/usr/bin/env python3
r"""
VerbaVia Batch 8E: Mastered-Only Sentence Formation + Cloze Hover/Tap Gloss Tooltips
- Sentence Formation (build_target) & Sentence Translation (translate_en):
    * 100% of supporting words AND word-bank distractor tiles MUST be mastered cards
      (with automatic contraction, inflection, and verb-conjugation recognition).
    * If no fresh 100%-mastered sentence exists for a card, routes strictly to Cloze.
- Fill in the Blank (cloze_context ONLY):
    * Unmastered supporting words display dotted underlines with instant hover (desktop)
      and tap/focus (mobile) meaning tooltips.
    * Never attaches tooltips to Sentence Formation or Translation prompts.
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
CSS_PATH = ROOT / "css" / "app.css"
CORE_PATH = ROOT / "js" / "app-core.js"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261228b8e"


# ---------------------------------------------------------------------------
# 1. PATCH css/app.css (CLOZE HOVER / TAP GLOSS TOOLTIPS)
# ---------------------------------------------------------------------------
BATCH8E_CSS = """
/* === BATCH 8E: Cloze Unmastered-Word Hover/Tap Gloss Tooltips === */
.vv-gloss-word {
  position: relative;
  display: inline-block;
  border-bottom: 1.5px dotted rgba(245, 158, 11, 0.85);
  cursor: help;
  padding-bottom: 1px;
  border-radius: 2px;
  transition: background-color 0.12s ease;
}
.vv-gloss-word:hover,
.vv-gloss-word:focus,
.vv-gloss-word:focus-visible {
  background: rgba(245, 158, 11, 0.14);
  outline: none;
}
.vv-gloss-tip {
  position: absolute;
  left: 50%;
  bottom: calc(100% + 8px);
  transform: translateX(-50%) translateY(3px);
  min-width: 112px;
  max-width: 230px;
  width: max-content;
  padding: 0.38rem 0.6rem;
  border-radius: 0.6rem;
  background: #0f172a;
  color: #f8fafc;
  border: 1px solid rgba(245, 158, 11, 0.6);
  box-shadow: 0 10px 24px rgba(2, 6, 23, 0.45);
  font-family: ui-sans-serif, system-ui, -apple-system, sans-serif;
  font-size: 0.72rem;
  font-weight: 500;
  line-height: 1.32;
  text-align: center;
  white-space: normal;
  opacity: 0;
  visibility: hidden;
  pointer-events: none;
  transition: opacity 0.14s ease, transform 0.14s ease;
  z-index: 60;
}
.vv-gloss-left .vv-gloss-tip {
  left: 0;
  transform: translateY(3px);
  text-align: left;
}
.vv-gloss-right .vv-gloss-tip {
  left: auto;
  right: 0;
  transform: translateY(3px);
  text-align: right;
}
.vv-gloss-word:hover .vv-gloss-tip,
.vv-gloss-word:focus .vv-gloss-tip,
.vv-gloss-word:focus-visible .vv-gloss-tip {
  opacity: 1;
  visibility: visible;
  transform: translateX(-50%) translateY(0);
}
.vv-gloss-left:hover .vv-gloss-tip,
.vv-gloss-left:focus .vv-gloss-tip,
.vv-gloss-left:focus-visible .vv-gloss-tip,
.vv-gloss-right:hover .vv-gloss-tip,
.vv-gloss-right:focus .vv-gloss-tip,
.vv-gloss-right:focus-visible .vv-gloss-tip {
  transform: translateY(0);
}
"""


def patch_css():
    css = CSS_PATH.read_text(encoding="utf-8")
    marker = "/* === BATCH 8E: Cloze Unmastered-Word"
    if marker in css:
        css = css[:css.index(marker)].rstrip() + "\n" + BATCH8E_CSS.lstrip()
    else:
        css = css.rstrip() + "\n\n" + BATCH8E_CSS.lstrip()
    CSS_PATH.write_text(css, encoding="utf-8", newline="\n")
    print("[OK] Patched css/app.css (Cloze hover/tap meaning tooltips)")


# ---------------------------------------------------------------------------
# 2. UPGRADE VV.checkpointApp IN js/app-core.js
# ---------------------------------------------------------------------------
NEW_CHECKPOINT_V8E = r'''  /* Slow-speech helper (0.75x) compatible with existing VV.tts.speak */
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
      const forms = this.getCardSurfaceForms(card);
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

      let best = null;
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
      });

      return best;
    },

    renderClozeWithTooltips(clozeSentence, lang, masteredSet, vocabDict) {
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
        const headLine = g.pos ? `${g.head} (${g.pos})` : g.head;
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

      const buildClozeOptions = (card, answer) => {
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
              word: card.article ? `${card.article} ${card.word}` : card.word,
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
          tx: card.example || (card.article ? `${card.article} ${card.word}` : card.word),
          en: card.exampleEn || card.meaning || '',
          source: 'card_cloze',
          clozeSentence: '_______',
          clozeAnswer: card.word
        };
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
          clozeOptions: buildClozeOptions(card, cz.clozeAnswer)
        });
      });

      return { boards, questions, allCardIds: sourceCards.map((c) => c.id) };
    },

    async start(resumeDraft) {
      const activeLang = VV.getLang();
      if (resumeDraft && resumeDraft.v8e && Array.isArray(resumeDraft.questions) && resumeDraft.questions.length) {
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
        v8e: true,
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
          this._sessionVocabDict
        );
        promptBlock = `
          <div class="rounded-xl bg-slate-50 dark:bg-slate-950/75 border border-slate-200 dark:border-slate-800 p-4 space-y-2 overflow-visible">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span class="text-[10px] font-mono uppercase tracking-wider text-emerald-500 font-bold">Fill in the Blank</span>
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
  };'''


def patch_core_and_caches():
    core = CORE_PATH.read_text(encoding="utf-8")
    cp_pat = re.compile(
        r"  /\* Slow-speech helper[\s\S]*?(?=\n\n  /\* -{10,}\n   \* ALL-CARD EXPLORER)"
    )
    core, n = cp_pat.subn(lambda _m: NEW_CHECKPOINT_V8E, core, count=1)
    if n != 1:
        raise RuntimeError("Could not locate VV.checkpointApp block in js/app-core.js")
    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Upgraded VV.checkpointApp (100% mastered-word formation + Cloze-only hover tooltips)")

    html = INDEX_PATH.read_text(encoding="utf-8")
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_PATH.read_text(encoding="utf-8")
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Bumped index.html & sw.js cache version to verbavia-{CACHE_TAG}")


E2E_8E_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 8E QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;

let modalHtml = '';
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  body: { contains: () => true },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: (id) => ({
    set innerHTML(v) { if (id === 'modal-checkpoint-body') modalHtml = v; },
    get innerHTML() { return id === 'modal-checkpoint-body' ? modalHtml : ''; },
    classList: { toggle: () => {}, add: () => {}, remove: () => {} },
    appendChild: () => {}, removeChild: () => {}
  })
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/data-vocab.js');
require('C:/VerbaVia/js/data-verbs.js');
require('C:/VerbaVia/js/verb-conjugator.js');
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;
const cp = VV.checkpointApp;

const frA1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/a1.json', 'utf8'));
const frBank = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/quiz-bank-fr.json', 'utf8'));

// TEST 1: User with 241 mastered FR A1 cards + 25 pending cards
VV.state.srs = {};
frA1.slice(0, 241).forEach((c) => { VV.state.srs[c.id] = { status: 'mastered', goodCount: 3, reps: 4 }; });
const pending25 = frA1.slice(241, 266);
pending25.forEach((c) => { VV.state.srs[c.id] = { status: 'pending', goodCount: 3, reps: 3 }; });

const built241 = cp.buildSession(pending25, frA1, frBank);
assert(built241.boards.length === 5, 'Expected 5 match boards');
assert(built241.questions.length === 10, 'Expected max 10 sentence questions');

const { masteredSet } = cp.buildVocabAndMastered('fr', frA1);
let formationCount = 0;
built241.questions.forEach((q) => {
  const card = pending25.find((c) => c.id === q.cardId);
  if (q.type === 'build_target' || q.type === 'translate_en') {
    formationCount += 1;
    const unk = cp.getUnknownTokens(q.example, 'fr', masteredSet, card);
    assert(unk.length === 0, `Unmastered token(s) [${unk.join(', ')}] leaked into ${q.type}: "${q.example}"`);
    if (q.type === 'build_target') {
      // Every single tile in the word bank must be either mastered or part of the tested card's own forms
      const allowed = new Set(masteredSet);
      cp.getCardSurfaceForms(card).forEach((sf) => allowed.add(sf));
      q.bank.forEach((tile) => {
        assert(cp.isTokenCovered(tile.text, 'fr', allowed), `Unmastered distractor tile "${tile.text}" leaked into word bank!`);
      });
    }
  }
});
assert(formationCount >= 4, 'Expected mastered-only sentence formation prompts with 241 mastered cards, got ' + formationCount);

// Verify rendering a build_target question has 100% Mastered badge and ZERO hover tooltips
const buildIdx = built241.questions.findIndex((q) => q.type === 'build_target');
assert(buildIdx >= 0, 'Expected at least 1 build_target question');
cp.questions = built241.questions;
cp.phase = 'sentences';
cp.qIndex = buildIdx;
cp.answered = false;
cp.render();
assert(modalHtml.includes('100% Mastered Words'), 'Missing 100% Mastered Words badge on build_target');
assert(!modalHtml.includes('vv-gloss-word'), 'Hover tooltips must NEVER appear on build_target');

// TEST 2: Brand-new beginner with 0 mastered words -> 0 build_target/translate_en leaks, ALL route to Cloze with hover tooltips!
VV.state.srs = {};
const fresh10 = frA1.slice(250, 260);
fresh10.forEach((c) => { VV.state.srs[c.id] = { status: 'pending', goodCount: 3, reps: 3 }; });

const built0 = cp.buildSession(fresh10, frA1, frBank);
assert(built0.questions.length === 10, 'Expected 10 questions');
const leakedFormation = built0.questions.filter((q) => q.type === 'build_target' || q.type === 'translate_en');
assert(leakedFormation.length === 0, '0-mastered learner MUST have 0 sentence formation leaks, got ' + leakedFormation.length);

// Render Cloze question and confirm unmastered words display hover tooltips with real meanings
cp.questions = built0.questions;
cp.phase = 'sentences';
cp.qIndex = 0;
cp.answered = false;
cp.render();
assert(modalHtml.includes('vv-gloss-word') && modalHtml.includes('vv-gloss-tip'), 'Cloze question missing hover/tap meaning tooltips on unmastered words');
assert(modalHtml.includes('Hover/tap dotted words for meanings'), 'Missing tooltip hint in Cloze header');

console.log(`[PASS] Batch 8E QA PASSED: 241-mastered test (${formationCount}/10 pure 100%-mastered formation Qs, 0 unknown tokens/tiles) + 0-mastered test (10/10 safe Cloze with hover tooltips)!`);
process.exit(0);
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/verb-conjugator.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_8E_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 8E E2E failed:\n{ut.stderr}")


def main():
    patch_css()
    patch_core_and_caches()
    verify_all()
    print(f"\n=== BATCH 8E COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()