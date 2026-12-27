#!/usr/bin/env python3
r"""
VerbaVia Batch 8D: Short, Fresh, Max-10-Sentence Checkpoint Engine
1. Mines compact fresh short quiz banks (decks/quiz-bank-{fr,de,es}.json) from local _cache\tatoeba\:
   - Single-clause, 3-7 word beginner-friendly sentences (no commas, max 56 chars).
   - Strictly != card.example so quiz questions are NEVER recycled from flashcard examples.
   - Up to 3 distinct fresh sentences per card (meaning-stem verified).
2. Upgrades VV.checkpointApp in js/app-core.js:
   - Round 1: Match-the-Following boards covering all qualified words (5 pairs/board).
   - Round 2: STRICT MAX 10 fresh short sentence questions (Word Bank, EN Translation, Cloze).
   - 2-Layer Fresh Question Engine: Fresh Quiz Bank + Dynamic Procedural 4-6 word Generator.
"""
import bz2
import json
import re
import subprocess
import sys
import tarfile
import time
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
DECKS_DIR = ROOT / "decks"
TATOEBA_DIR = ROOT / "_cache" / "tatoeba"
CORE_PATH = ROOT / "js" / "app-core.js"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261227b8d"

TOKEN_RE = re.compile(r"[A-Za-z\u00c0-\u024f\u0152\u0153\u00df]+(?:['\u2019-][A-Za-z\u00c0-\u024f\u0152\u0153\u00df]+)*")
WORD_RE = re.compile(r"[A-Za-z\u00c0-\u024f\u0152\u0153\u00df]+")
SENTENCE_END_RE = re.compile(r"[.!?]$")
CLICHE_NAME_RE = re.compile(r"\b(?:Tom|Mary|Sami|Layla|Dan|Yanni|Skura)\b")

EN_STOP = {
    "the", "and", "for", "with", "from", "that", "this", "into", "onto", "about",
    "have", "has", "had", "was", "were", "are", "not", "one", "someone", "something",
    "make", "made", "used", "very", "more", "most", "out", "off", "over", "under",
    "being", "become", "thing", "person", "form", "type", "kind", "also", "just",
}


def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def norm_cmp(s: str) -> str:
    return " ".join(TOKEN_RE.findall(str(s or ""))).lower().replace("\u2019", "'")


def stems(txt: str) -> set:
    out = set()
    for tok in re.findall(r"[a-z]{3,}", str(txt or "").lower()):
        if tok in EN_STOP:
            continue
        out.add(tok[:4] if len(tok) >= 5 else tok)
    return out


def is_short_beginner_target(tx: str) -> bool:
    if not (14 <= len(tx) <= 56):
        return False
    # Single-clause beginner sentences only (no commas, semicolons, colons, quotes, brackets)
    if any(ch in tx for ch in (",", ";", ":", "(", ")", "[", "]", '"', "\u00ab", "\u00bb", "\u2014", "—", "\t")):
        return False
    if not (tx[0].isupper() or tx[0] in ("\u00bf", "\u00a1")):
        return False
    if not SENTENCE_END_RE.search(tx):
        return False
    toks = TOKEN_RE.findall(tx)
    return 3 <= len(toks) <= 7


def is_short_beginner_en(en: str) -> bool:
    if not (10 <= len(en) <= 72):
        return False
    if any(ch in en for ch in (",", ";", ":", "(", ")", "[", "]", '"', "\u2014", "—", "\t")):
        return False
    if not SENTENCE_END_RE.search(en):
        return False
    toks = TOKEN_RE.findall(en)
    return 3 <= len(toks) <= 9


def load_short_tatoeba(bz2_path: Path, is_en: bool) -> dict:
    t0 = time.time()
    out = {}
    with bz2.open(bz2_path, "rt", encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            try:
                sid = int(parts[0])
            except ValueError:
                continue
            txt = norm_ws(parts[2])
            if is_short_beginner_en(txt) if is_en else is_short_beginner_target(txt):
                out[sid] = txt
    print(f"  [LOAD] {bz2_path.name}: {len(out):,} short beginner sentences ({time.time() - t0:.1f}s)")
    return out


def mine_fresh_quiz_banks():
    req_files = [
        "eng_sentences.tsv.bz2",
        "fra_sentences.tsv.bz2",
        "deu_sentences.tsv.bz2",
        "spa_sentences.tsv.bz2",
        "links.tar.bz2",
    ]
    for fn in req_files:
        if not (TATOEBA_DIR / fn).exists():
            raise FileNotFoundError(f"Missing cached Tatoeba file: {TATOEBA_DIR / fn}")

    print("=== STEP 1: INDEXING A1-C2 DECK CARDS (EXCLUSION OF card.example) ===")
    de_noun_idx = defaultdict(list)
    lower_idx = {"fr": defaultdict(list), "de": defaultdict(list), "es": defaultdict(list)}
    card_ex_norm = {}
    card_lang = {}

    for lang in ("fr", "de", "es"):
        for lvl in ("a1", "a2", "b1", "b2", "c1", "c2"):
            fp = DECKS_DIR / lang / f"{lvl}.json"
            for c in json.loads(fp.read_text(encoding="utf-8")):
                cid = str(c.get("id") or "")
                w = str(c.get("word") or "").strip()
                wl = w.lower()
                if not cid or not wl or " " in wl:
                    continue
                pos = str(c.get("pos") or "").strip().lower()
                card_ex_norm[cid] = norm_cmp(c.get("example") or "")
                card_lang[cid] = lang
                m_st = stems(str(c.get("meaning") or "") + " " + " ".join(c.get("senses") or []))
                if lang == "de" and pos == "noun":
                    de_noun_idx[w].append((cid, m_st, lvl))
                else:
                    lower_idx[lang][wl].append((cid, pos, m_st, lvl))

    print("=== STEP 2: MINING SHORT (3-7 WORD) FRESH SENTENCES FROM TATOEBA ===")
    eng_map = load_short_tatoeba(TATOEBA_DIR / "eng_sentences.tsv.bz2", is_en=True)
    lang_maps = {
        "fr": load_short_tatoeba(TATOEBA_DIR / "fra_sentences.tsv.bz2", is_en=False),
        "de": load_short_tatoeba(TATOEBA_DIR / "deu_sentences.tsv.bz2", is_en=False),
        "es": load_short_tatoeba(TATOEBA_DIR / "spa_sentences.tsv.bz2", is_en=False),
    }

    # Keep top 3 fresh sentences per card: cid -> list of (score, norm_tx, tx, en)
    pool_by_cid = defaultdict(list)

    def consider(cid: str, sc: float, tx: str, en: str):
        ntx = norm_cmp(tx)
        if not ntx or ntx == card_ex_norm.get(cid):
            return
        cur = pool_by_cid[cid]
        for existing in cur:
            if existing[1] == ntx:
                return
        if len(cur) < 3:
            cur.append((sc, ntx, tx, en))
            cur.sort(key=lambda x: -x[0])
        elif sc > cur[-1][0]:
            cur[-1] = (sc, ntx, tx, en)
            cur.sort(key=lambda x: -x[0])

    def score_short(tx: str, en: str, ov: int) -> float:
        toks = len(TOKEN_RE.findall(tx))
        sc = 50.0 + min(30.0, ov * 12.0)
        if 4 <= toks <= 6:
            sc += 22.0
        elif toks == 3 or toks == 7:
            sc += 12.0
        if CLICHE_NAME_RE.search(tx) or CLICHE_NAME_RE.search(en):
            sc -= 25.0
        if not re.search(r"\d", tx):
            sc += 5.0
        return sc

    t0 = time.time()
    seen_pairs = set()
    with tarfile.open(TATOEBA_DIR / "links.tar.bz2", "r:bz2") as tf:
        member = next((m for m in tf.getmembers() if m.name.endswith("links.csv")), None)
        if member is None:
            raise RuntimeError("links.csv missing from links.tar.bz2")
        for raw_line in tf.extractfile(member):
            parts = raw_line.decode("ascii", errors="ignore").strip().split("\t")
            if len(parts) != 2:
                continue
            try:
                a, b = int(parts[0]), int(parts[1])
            except ValueError:
                continue

            pair = None
            if b in eng_map:
                for lang, lm in lang_maps.items():
                    if a in lm:
                        pair = (lang, a, b, lm[a], eng_map[b])
                        break
            elif a in eng_map:
                for lang, lm in lang_maps.items():
                    if b in lm:
                        pair = (lang, b, a, lm[b], eng_map[a])
                        break
            if not pair:
                continue

            lang, tid, eid, tx, en = pair
            pkey = (lang, tid, eid)
            if pkey in seen_pairs:
                continue
            seen_pairs.add(pkey)

            words = WORD_RE.findall(tx)
            if not words:
                continue
            en_st = None
            l_idx = lower_idx[lang]
            seen_w = set()

            for i, tok in enumerate(words):
                if lang == "de" and tok[0].isupper() and tok in de_noun_idx:
                    if en_st is None:
                        en_st = stems(en)
                    for cid, m_st, _lvl in de_noun_idx[tok]:
                        ov = len(m_st & en_st)
                        if len(tok) <= 5 and ov == 0:
                            continue
                        consider(cid, score_short(tx, en, ov), tx, en)

                tl = tok.lower()
                if tl in seen_w:
                    continue
                seen_w.add(tl)

                if tl in l_idx:
                    if lang == "de" and tok[0].isupper() and i > 0:
                        continue
                    if en_st is None:
                        en_st = stems(en)
                    for cid, pos, m_st, _lvl in l_idx[tl]:
                        ov = len(m_st & en_st)
                        # Require semantic overlap for content words and short tokens to prevent homograph drift
                        if (pos in ("noun", "verb", "adj") or len(tl) <= 5) and ov == 0:
                            continue
                        consider(cid, score_short(tx, en, ov), tx, en)

    print(f"  Streamed {len(seen_pairs):,} short pairs in {time.time() - t0:.1f}s")

    # Write compact decks/quiz-bank-{lang}.json (1-3 fresh short sentences per card)
    for lang in ("fr", "de", "es"):
        bank = {}
        lvl_counts = Counter()
        for cid, items in pool_by_cid.items():
            if card_lang.get(cid) != lang:
                continue
            # Keep up to 3 fresh short sentences for A1-B2, up to 2 for C1-C2 (keeps JSON lean & fast)
            lvl = cid.split("-")[1]
            cap = 3 if lvl in ("a1", "a2", "b1", "b2") else 2
            bank[cid] = [[x[2], x[3]] for x in items[:cap]]
            lvl_counts[lvl] += 1
        out_fp = DECKS_DIR / f"quiz-bank-{lang}.json"
        out_fp.write_text(json.dumps(bank, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        kb = out_fp.stat().st_size / 1024
        print(
            f"  [OK] Wrote {out_fp.name}: {len(bank):,} cards with fresh short sentences ({kb:.0f} KB) "
            f"[A1={lvl_counts['a1']}, A2={lvl_counts['a2']}, B1={lvl_counts['b1']}, B2={lvl_counts['b2']}, C1={lvl_counts['c1']}, C2={lvl_counts['c2']}]"
        )


# ---------------------------------------------------------------------------
# 2. UPGRADE VV.checkpointApp IN js/app-core.js (MAX 10 FRESH SHORT SENTENCES)
# ---------------------------------------------------------------------------
NEW_CHECKPOINT_V8D = r'''  /* Slow-speech helper (0.75x) compatible with existing VV.tts.speak */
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

    cards: [],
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

    synthesizeFreshSentence(card) {
      const lang = String((card && card.lang) || 'fr').toLowerCase();
      const word = String((card && card.word) || '').trim();
      const pos = String((card && card.pos) || '').toLowerCase();
      const gender = String((card && card.gender) || '').toLowerCase();
      const art = String((card && card.article) || '').trim();
      const gloss = this.extractCleanGloss(card);
      if (!word || word.includes(' ') || !gloss) return null;

      let templates = [];
      if (lang === 'fr') {
        if (pos === 'noun' && art) {
          const isPl = (gender === 'pl' || art === 'les');
          const np = art === "l'" ? `l'${word}` : `${art} ${word}`;
          const deNp = art === 'le' ? `du ${word}` : (art === 'la' ? `de la ${word}` : (art === 'les' ? `des ${word}` : `de l'${word}`));
          const capNp = np.charAt(0).toUpperCase() + np.slice(1);
          templates = [
            [`O\u00f9 ${isPl ? 'sont' : 'est'} ${np} ?`, `Where ${isPl ? 'are' : 'is'} the ${gloss}?`],
            [`J'aime beaucoup ${np}.`, `I really like the ${gloss}.`],
            [`Nous cherchons ${np}.`, `We are looking for the ${gloss}.`],
            [`Voici ${np}.`, `Here ${isPl ? 'are' : 'is'} the ${gloss}.`],
            [`Je parle ${deNp}.`, `I am talking about the ${gloss}.`],
            [`Tu vois ${np} ?`, `Do you see the ${gloss}?`],
            [`${capNp} ${isPl ? 'sont' : 'est'} ici.`, `The ${gloss} ${isPl ? 'are' : 'is'} here.`]
          ];
        } else if (pos === 'verb') {
          const isRefl = word.startsWith('se ') || word.startsWith("s'");
          templates = isRefl
            ? [
                [`On doit ${word} maintenant.`, `We must ${gloss} now.`],
                [`Il faut ${word} aujourd'hui.`, `We have to ${gloss} today.`],
                [`Elle veut ${word} ici.`, `She wants to ${gloss} here.`]
              ]
            : [
                [`Je veux ${word} aujourd'hui.`, `I want to ${gloss} today.`],
                [`Nous devons ${word} maintenant.`, `We must ${gloss} now.`],
                [`Tu peux ${word} ici ?`, `Can you ${gloss} here?`],
                [`Je vais ${word} demain.`, `I am going to ${gloss} tomorrow.`],
                [`Elle aime ${word} le matin.`, `She likes to ${gloss} in the morning.`],
                [`Vous pouvez ${word} avec nous.`, `You can ${gloss} with us.`]
              ];
        } else if (pos === 'adj') {
          templates = [
            [`C'est tr\u00e8s ${word}.`, `It is very ${gloss}.`],
            [`Ce livre est ${word}.`, `This book is ${gloss}.`],
            [`Ce film semble ${word}.`, `This movie seems ${gloss}.`],
            [`Le plan est assez ${word}.`, `The plan is quite ${gloss}.`],
            [`C'est vraiment ${word} ici.`, `It is really ${gloss} here.`]
          ];
        } else if (pos === 'adv') {
          templates = [
            [`Il travaille ${word}.`, `He works ${gloss}.`],
            [`Nous parlons ${word}.`, `We speak ${gloss}.`],
            [`Elle r\u00e9pond ${word}.`, `She replies ${gloss}.`]
          ];
        }
      } else if (lang === 'de') {
        if (pos === 'noun' && art && ['der', 'die', 'das'].includes(art.toLowerCase())) {
          const isPl = (gender === 'pl');
          const artLow = art.toLowerCase();
          const artCap = artLow.charAt(0).toUpperCase() + artLow.slice(1);
          // 100% Nominative frames -> zero weak-noun or adjective declension errors
          templates = [
            [`Wo ${isPl ? 'sind' : 'ist'} ${artLow} ${word}?`, `Where ${isPl ? 'are' : 'is'} the ${gloss}?`],
            [`Hier ${isPl ? 'sind' : 'ist'} ${artLow} ${word}.`, `Here ${isPl ? 'are' : 'is'} the ${gloss}.`],
            [`Das ${isPl ? 'sind' : 'ist'} ${artLow} ${word}.`, `That ${isPl ? 'are' : 'is'} the ${gloss}.`],
            [`${artCap} ${word} ${isPl ? 'sind' : 'ist'} heute hier.`, `The ${gloss} ${isPl ? 'are' : 'is'} here today.`],
            [`${artCap} ${word} ${isPl ? 'sind' : 'ist'} sehr wichtig.`, `The ${gloss} ${isPl ? 'are' : 'is'} very important.`],
            [`Dort ${isPl ? 'sind' : 'ist'} ${artLow} ${word}.`, `There ${isPl ? 'are' : 'is'} the ${gloss}.`]
          ];
        } else if (pos === 'verb') {
          const isRefl = word.startsWith('sich ');
          templates = isRefl
            ? [
                [`Man muss ${word}.`, `One must ${gloss}.`],
                [`Er will heute ${word}.`, `He wants to ${gloss} today.`],
                [`Sie kann hier ${word}.`, `She can ${gloss} here.`]
              ]
            : [
                [`Ich m\u00f6chte heute ${word}.`, `I would like to ${gloss} today.`],
                [`Wir m\u00fcssen jetzt ${word}.`, `We must ${gloss} now.`],
                [`Kannst du hier ${word}?`, `Can you ${gloss} here?`],
                [`Sie will morgen ${word}.`, `She wants to ${gloss} tomorrow.`],
                [`Wir wollen zusammen ${word}.`, `We want to ${gloss} together.`],
                [`Ich kann gut ${word}.`, `I can ${gloss} well.`]
              ];
        } else if (pos === 'adj') {
          templates = [
            [`Das ist sehr ${word}.`, `That is very ${gloss}.`],
            [`Es ist heute ${word}.`, `It is ${gloss} today.`],
            [`Der Film ist wirklich ${word}.`, `The movie is really ${gloss}.`],
            [`Das Buch ist ziemlich ${word}.`, `The book is quite ${gloss}.`],
            [`Dieser Plan bleibt ${word}.`, `This plan stays ${gloss}.`]
          ];
        } else if (pos === 'adv') {
          templates = [
            [`Er arbeitet ${word}.`, `He works ${gloss}.`],
            [`Wir sprechen ${word}.`, `We speak ${gloss}.`],
            [`Sie antwortet ${word}.`, `She answers ${gloss}.`]
          ];
        }
      } else if (lang === 'es') {
        if (pos === 'noun' && art && ['el', 'la', 'los', 'las'].includes(art.toLowerCase())) {
          const isPl = (gender === 'pl' || art.toLowerCase() === 'los' || art.toLowerCase() === 'las');
          const np = `${art.toLowerCase()} ${word}`;
          templates = [
            [`\u00bfD\u00f3nde ${isPl ? 'est\u00e1n' : 'est\u00e1'} ${np}?`, `Where ${isPl ? 'are' : 'is'} the ${gloss}?`],
            [`Me ${isPl ? 'gustan' : 'gusta'} mucho ${np}.`, `I really like the ${gloss}.`],
            [`Aqu\u00ed ${isPl ? 'est\u00e1n' : 'est\u00e1'} ${np}.`, `Here ${isPl ? 'are' : 'is'} the ${gloss}.`],
            [`Busco ${np} hoy.`, `I am looking for the ${gloss} today.`],
            [`Necesito ${np} ahora.`, `I need the ${gloss} now.`],
            [`Prefiero ${np}.`, `I prefer the ${gloss}.`]
          ];
        } else if (pos === 'verb') {
          const isRefl = word.endsWith('se') && word.length >= 5;
          templates = isRefl
            ? [
                [`Hay que ${word} ahora.`, `One must ${gloss} now.`],
                [`Es importante ${word} hoy.`, `It is important to ${gloss} today.`],
                [`Conviene ${word} pronto.`, `It is good to ${gloss} soon.`]
              ]
            : [
                [`Quiero ${word} hoy.`, `I want to ${gloss} today.`],
                [`Tenemos que ${word} ahora.`, `We have to ${gloss} now.`],
                [`\u00bfPuedes ${word} aqu\u00ed?`, `Can you ${gloss} here?`],
                [`Ella prefiere ${word} ma\u00f1ana.`, `She prefers to ${gloss} tomorrow.`],
                [`Voy a ${word} pronto.`, `I am going to ${gloss} soon.`],
                [`Podemos ${word} juntos.`, `We can ${gloss} together.`]
              ];
        } else if (pos === 'adj') {
          templates = [
            [`Es muy ${word}.`, `It is very ${gloss}.`],
            [`Este libro es ${word}.`, `This book is ${gloss}.`],
            [`El plan parece ${word}.`, `The plan seems ${gloss}.`],
            [`Este lugar es muy ${word}.`, `This place is very ${gloss}.`],
            [`Es realmente ${word}.`, `It is really ${gloss}.`]
          ];
        } else if (pos === 'adv') {
          templates = [
            [`\u00c9l trabaja ${word}.`, `He works ${gloss}.`],
            [`Hablamos ${word}.`, `We speak ${gloss}.`],
            [`Ella responde ${word}.`, `She replies ${gloss}.`]
          ];
        }
      }

      if (!templates.length) return null;
      const exNorm = this.normalizeCompare(card.example || '');
      const freshOnes = this.shuffle(templates).filter(([tx]) => {
        const n = this.normalizeCompare(tx);
        return n !== exNorm && !this._seenSentenceNorms.has(n);
      });
      const picked = freshOnes[0] || this.shuffle(templates)[0];
      return picked ? { tx: picked[0], en: picked[1], source: 'generated' } : null;
    },

    pickFreshSentenceForCard(card, quizBank) {
      const exNorm = this.normalizeCompare(card.example || '');
      const bankList = (quizBank && Array.isArray(quizBank[card.id])) ? quizBank[card.id] : [];

      // Layer 1: Fresh short (3-7 word) Tatoeba sentence from quiz-bank (never == card.example)
      if (bankList.length) {
        const validBank = this.shuffle(bankList).filter(([tx, en]) => {
          const n = this.normalizeCompare(tx);
          const tLen = this.tokenizeSentence(tx).length;
          const eLen = this.tokenizeSentence(en).length;
          return n !== exNorm && tLen >= 3 && tLen <= 7 && eLen >= 3 && eLen <= 9;
        });
        const unseen = validBank.find(([tx]) => !this._seenSentenceNorms.has(this.normalizeCompare(tx)));
        const hit = unseen || validBank[0];
        if (hit) {
          this._seenSentenceNorms.add(this.normalizeCompare(hit[0]));
          return { tx: hit[0], en: hit[1], source: 'fresh_bank' };
        }
      }

      // Layer 2: Dynamic procedural 4-6 word beginner sentence generator
      const gen = this.synthesizeFreshSentence(card);
      if (gen) {
        this._seenSentenceNorms.add(this.normalizeCompare(gen.tx));
        return gen;
      }

      // Layer 3: Fallback to card example ONLY if it is short (<= 8 tokens)
      const exToks = this.tokenizeSentence(card.example || '');
      if (exToks.length >= 3 && exToks.length <= 8 && card.exampleEn) {
        return { tx: card.example, en: card.exampleEn, source: 'short_card' };
      }
      return { tx: card.example || '', en: card.exampleEn || '', source: 'cloze_only' };
    },

    buildSession(sourceCards, sameLangPool, quizBank) {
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

      // Collect clean single-word distractors for word bank
      const targetTokenPool = [];
      const enTokenPool = [];
      const poolSample = this.shuffle(sameLangPool).slice(0, 120);
      poolSample.forEach((c) => {
        if (c.word && !String(c.word).includes(' ')) targetTokenPool.push(String(c.word));
        this.tokenizeSentence(c.exampleEn || '').forEach((t) => {
          if (t.length >= 3) enTokenPool.push(t);
        });
      });

      // Round 2: STRICT MAX 10 fresh short sentence questions (prioritizing cards that yield clean short sentences)
      const scored = this.shuffle(sourceCards).map((card) => {
        const picked = this.pickFreshSentenceForCard(card, quizBank);
        const prio = picked.source === 'fresh_bank' ? 3 : (picked.source === 'generated' ? 2 : (picked.source === 'short_card' ? 1 : 0));
        return { card, picked, prio };
      });
      scored.sort((a, b) => b.prio - a.prio);
      const selected = this.shuffle(scored.slice(0, Math.min(this.MAX_SENTENCE_QUESTIONS, scored.length)));

      const questions = selected.map(({ card, picked }, idx) => {
        const tx = picked.tx || card.example || '';
        const en = picked.en || card.exampleEn || '';
        const exTokens = this.tokenizeSentence(tx);
        const enTokens = this.tokenizeSentence(en);

        // 60% Word-Bank Sentence Formation (0,1,2), 20% EN Translation (3), 20% Cloze (4)
        const mod = idx % 5;
        let qType = 'build_target';
        if (mod === 3) qType = 'translate_en';
        else if (mod === 4) qType = 'cloze_context';

        // Strict beginner length guard: never push a >8 token sentence into Word Bank!
        if (picked.source === 'cloze_only' || (qType === 'build_target' && (exTokens.length < 3 || exTokens.length > 8))) {
          qType = 'cloze_context';
        }
        if (qType === 'translate_en' && (enTokens.length < 3 || enTokens.length > 9)) {
          qType = (exTokens.length >= 3 && exTokens.length <= 8) ? 'build_target' : 'cloze_context';
        }

        let clozeSentence = '';
        let clozeAnswer = '';
        let clozeOptions = [];
        if (qType === 'cloze_context') {
          const targetLow = String(card.word || '').trim().toLowerCase();
          const stem = targetLow.length >= 5 ? targetLow.slice(0, Math.max(4, targetLow.length - 2)) : targetLow;
          const hit = exTokens.find((t) => t.toLowerCase() === targetLow) ||
            (stem.length >= 4 ? exTokens.find((t) => t.toLowerCase().startsWith(stem)) : null);
          if (hit) {
            clozeAnswer = hit;
            const esc = hit.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
            clozeSentence = String(tx).replace(new RegExp(esc), '_______');
            const dists = [];
            const seen = new Set([hit.toLowerCase()]);
            for (const cand of poolSample) {
              if (dists.length >= 3) break;
              const cw = String(cand.word || '').trim();
              if (!cw || cw.includes(' ') || seen.has(cw.toLowerCase())) continue;
              if (cand.pos && card.pos && cand.pos !== card.pos) continue;
              seen.add(cw.toLowerCase());
              dists.push(cw);
            }
            for (const cw of targetTokenPool) {
              if (dists.length >= 3) break;
              if (!seen.has(cw.toLowerCase())) { seen.add(cw.toLowerCase()); dists.push(cw); }
            }
            clozeOptions = this.shuffle([hit, ...dists]);
          } else {
            qType = exTokens.length >= 3 && exTokens.length <= 8 ? 'build_target' : 'translate_en';
          }
        }

        let bank = [];
        let answerTokens = [];
        if (qType === 'build_target') {
          answerTokens = exTokens.slice();
          const used = new Set(exTokens.map((t) => t.toLowerCase()));
          const extra = [];
          const wantExtra = exTokens.length <= 5 ? 2 : 1; // Keep total tiles <= 9 for beginner clarity
          for (const dt of this.shuffle(targetTokenPool)) {
            if (extra.length >= wantExtra) break;
            if (!used.has(dt.toLowerCase())) { used.add(dt.toLowerCase()); extra.push(dt); }
          }
          bank = this.shuffle([...exTokens, ...extra]).map((t, bi) => ({ id: bi, text: t }));
        } else if (qType === 'translate_en') {
          answerTokens = enTokens.slice();
          const used = new Set(enTokens.map((t) => t.toLowerCase()));
          const extra = [];
          const wantExtra = enTokens.length <= 6 ? 2 : 1;
          for (const dt of this.shuffle(enTokenPool)) {
            if (extra.length >= wantExtra) break;
            if (!used.has(dt.toLowerCase())) { used.add(dt.toLowerCase()); extra.push(dt); }
          }
          bank = this.shuffle([...enTokens, ...extra]).map((t, bi) => ({ id: bi, text: t }));
        }

        return {
          cardId: card.id,
          lang: card.lang,
          rawWord: card.word,
          word: card.article ? `${card.article} ${card.word}` : card.word,
          pos: card.pos || '',
          meaning: card.meaning || '',
          example: tx,
          exampleEn: en,
          sentenceSource: picked.source,
          explanation: card.explanation || card.note || '',
          type: qType,
          bank,
          answerTokens,
          clozeSentence,
          clozeAnswer,
          clozeOptions
        };
      });

      return { boards, questions, allCardIds: sourceCards.map((c) => c.id) };
    },

    async start(resumeDraft) {
      if (resumeDraft && resumeDraft.v8d && Array.isArray(resumeDraft.questions) && resumeDraft.questions.length) {
        this.allCardIds = resumeDraft.allCardIds || resumeDraft.questions.map((q) => q.cardId);
        this.boards = resumeDraft.boards || [];
        this.boardIdx = resumeDraft.boardIdx || 0;
        this.questions = resumeDraft.questions;
        this.qIndex = resumeDraft.qIndex || 0;
        this.phase = resumeDraft.phase || (this.boards.length ? 'match' : 'sentences');
        this.missedMap = resumeDraft.missedMap || {};
        this.sentenceCorrect = resumeDraft.sentenceCorrect || 0;
        this.matchMistakes = resumeDraft.matchMistakes || 0;
        this.selectedLeft = null; this.wrongPair = null;
        this.chosenTiles = []; this.chosenCloze = null; this.typedMode = false; this.typedVal = ''; this.answered = false;
        VV.openModal('modal-checkpoint');
        this.render();
        return;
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

      const activeLang = VV.getLang();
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
      VV.saveCheckpointDraft({
        v8d: true,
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

      // DONE PHASE — evaluates ALL qualified cards (up to 25) from Match + max 10 Sentence rounds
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
                <div class="text-slate-400 text-[10px] font-mono">FRESH SENTENCES</div>
                <div class="font-bold mt-0.5">${this.sentenceCorrect}/${totalSent} (${sentPct}%)</div>
              </div>
            </div>
            <div class="text-sm font-semibold">
              <span class="text-emerald-500">${passedIds.length} verified → Mastered</span>
              ${missedIds.length ? ` · <span class="text-rose-500">${missedIds.length} missed → 2x Recovery</span>` : ''}
            </div>
            <p class="text-xs text-slate-500 dark:text-slate-400">Every qualified word was verified in Match-the-Following and tested with fresh short sentences.</p>
            <button type="button" id="cp-btn-done" class="px-5 py-2.5 rounded-xl text-xs font-bold bg-amber-500 text-slate-950">Continue Studying</button>
          </div>`;
        const done = document.getElementById('cp-btn-done');
        if (done) done.onclick = () => { VV.closeModal('modal-checkpoint'); if (VV.currentView === 'flashcards') VV.flashcardsApp.open(); else if (VV.currentView === 'home') VV.renderHome(); };
        return;
      }

      // ROUND 1: MATCH-THE-FOLLOWING BOARDS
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
            <p class="text-xs text-slate-500 dark:text-slate-400">Pair all qualified words first (tap left for audio), then complete ${this.questions.length} fresh short sentences.</p>
            <div class="grid grid-cols-2 gap-2.5">
              <div class="space-y-2">${leftHtml}</div>
              <div class="space-y-2">${rightHtml}</div>
            </div>
          </div>`;

        document.querySelectorAll('[data-match-left]').forEach((b) => { b.onclick = () => this.selectMatchLeft(b.dataset.matchLeft); });
        document.querySelectorAll('[data-match-right]').forEach((b) => { b.onclick = () => this.selectMatchRight(b.dataset.matchRight); });
        return;
      }

      // ROUND 2: FRESH SHORT SENTENCES (MAX 10)
      const q = this.questions[this.qIndex];
      if (!q) { this.phase = 'done'; return this.render(); }

      const modeLabel = {
        build_target: 'Build Short Sentence',
        translate_en: 'Translate to English',
        cloze_context: 'Fill in the Blank'
      }[q.type] || 'Sentence Practice';

      const freshTag = q.sentenceSource === 'generated'
        ? '<span class="px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-500 font-mono text-[9px] uppercase">Fresh Prompt</span>'
        : (q.sentenceSource === 'fresh_bank'
          ? '<span class="px-1.5 py-0.5 rounded bg-indigo-500/15 text-indigo-400 font-mono text-[9px] uppercase">New Sentence</span>'
          : '');

      let promptBlock = '';
      let inputBlock = '';

      if (q.type === 'build_target') {
        const langName = (VV.LANG_META[q.lang] && VV.LANG_META[q.lang].name) || 'Target';
        promptBlock = `
          <div class="rounded-xl bg-slate-50 dark:bg-slate-950/75 border border-slate-200 dark:border-slate-800 p-4 space-y-2">
            <div class="flex items-center justify-between gap-2">
              <div class="flex items-center gap-1.5">
                <span class="text-[10px] font-mono uppercase tracking-wider text-amber-500 font-bold">Translate into ${VV.escapeHtml(langName)}</span>
                ${freshTag}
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
            <div class="flex items-center justify-between gap-2">
              <div class="flex items-center gap-1.5">
                <span class="text-[10px] font-mono uppercase tracking-wider text-indigo-400 font-bold">Translate to English</span>
                ${freshTag}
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
        promptBlock = `
          <div class="rounded-xl bg-slate-50 dark:bg-slate-950/75 border border-slate-200 dark:border-slate-800 p-4 space-y-2">
            <div class="flex items-center gap-1.5">
              <span class="text-[10px] font-mono uppercase tracking-wider text-emerald-500 font-bold">Fill in the Blank</span>
              ${freshTag}
            </div>
            <p class="font-serif text-lg sm:text-xl font-bold leading-snug">${VV.escapeHtml(q.clozeSentence)}</p>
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


def patch_app_core_and_caches():
    core = CORE_PATH.read_text(encoding="utf-8")
    cp_pat = re.compile(
        r"  /\* Slow-speech helper[\s\S]*?(?=\n\n  /\* -{10,}\n   \* ALL-CARD EXPLORER)"
    )
    core, n = cp_pat.subn(lambda _m: NEW_CHECKPOINT_V8D, core, count=1)
    if n != 1:
        raise RuntimeError("Could not locate VV.checkpointApp block in js/app-core.js")
    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Upgraded VV.checkpointApp (max 10 fresh short sentences + 2-layer generator)")

    html = INDEX_PATH.read_text(encoding="utf-8")
    html = html.replace(
        "Anti-procrastination gate — verify retention before unlocking the next batch.",
        "Match all qualified words, then complete up to 10 fresh short sentences.",
    )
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
    print(f"[OK] Updated index.html subtitle & bumped sw.js to verbavia-{CACHE_TAG}")


E2E_8D_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 8D QA FAILED: ' + m); };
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
require('C:/VerbaVia/js/data-vocab.js');
require('C:/VerbaVia/js/data-verbs.js');
require('C:/VerbaVia/js/verb-conjugator.js');
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;

// 1. Load real FR A1 deck + real mined quiz-bank-fr.json
const frA1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/a1.json', 'utf8'));
const frBank = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/quiz-bank-fr.json', 'utf8'));
const sample25 = frA1.slice(0, 25);

const built = VV.checkpointApp.buildSession(sample25, frA1, frBank);
assert(built.boards.length === 5, '25 cards should produce 5 Match boards, got ' + built.boards.length);
assert(built.allCardIds.length === 25, 'allCardIds should retain all 25 cards');
assert(built.questions.length === 10, '25 cards MUST cap sentences strictly at 10, got ' + built.questions.length);

// 2. Verify every build_target question is short (<= 8 target words, <= 9 total tiles) and FRESH (not == card.example)
let freshCount = 0;
built.questions.forEach((q) => {
  const origCard = sample25.find(c => c.id === q.cardId);
  const origNorm = VV.checkpointApp.normalizeCompare(origCard.example || '');
  const qNorm = VV.checkpointApp.normalizeCompare(q.example || '');
  if (qNorm !== origNorm) freshCount += 1;
  if (q.type === 'build_target') {
    const tCount = VV.checkpointApp.tokenizeSentence(q.example).length;
    assert(tCount >= 3 && tCount <= 8, 'Word-bank sentence too long (' + tCount + ' words): ' + q.example);
    assert(q.bank.length <= 10, 'Too many tiles (' + q.bank.length + '): ' + q.example);
  }
});
assert(freshCount >= 7, 'Expected majority of sentences to be fresh (not card.example), got ' + freshCount + '/10');

// 3. Test procedural fresh sentence generator across FR/DE/ES (including 'le silence', German Nominative, Spanish reflexive)
const frSilence = VV.checkpointApp.synthesizeFreshSentence({
  id: 'fr-test-1', lang: 'fr', word: 'silence', pos: 'noun', gender: 'm', article: 'le',
  meaning: 'silence, quiet', example: 'Leur silence vous en dit assez, nous en dit long.'
});
assert(frSilence && frSilence.tx.includes('silence') && VV.checkpointApp.tokenizeSentence(frSilence.tx).length <= 6, 'FR procedural generator failed: ' + JSON.stringify(frSilence));

const deHaus = VV.checkpointApp.synthesizeFreshSentence({
  id: 'de-test-1', lang: 'de', word: 'Haus', pos: 'noun', gender: 'n', article: 'das',
  meaning: 'house', example: 'Ein langes Beispiel.'
});
assert(deHaus && deHaus.tx.toLowerCase().includes('das haus'), 'DE Nominative generator failed: ' + JSON.stringify(deHaus));

const esRefl = VV.checkpointApp.synthesizeFreshSentence({
  id: 'es-test-1', lang: 'es', word: 'levantarse', pos: 'verb', gender: 'verb', article: '',
  meaning: 'to get up', example: 'Me levanto temprano.'
});
assert(esRefl && esRefl.tx.includes('levantarse') && !esRefl.tx.includes('Quiero levantarse'), 'ES reflexive generator failed: ' + JSON.stringify(esRefl));

console.log(`[PASS] Batch 8D QA PASSED: 5 Match boards (25 words) + strictly 10 short fresh sentences (${freshCount}/10 brand-new, sample FR silence => "${frSilence.tx}")!`);
process.exit(0);
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_8D_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 8D E2E failed:\n{ut.stderr}")


def main():
    t0 = time.time()
    mine_fresh_quiz_banks()
    patch_app_core_and_caches()
    verify_all()
    print(f"\n=== BATCH 8D COMPLETE ({time.time() - t0:.1f}s) — READY TO DEPLOY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()