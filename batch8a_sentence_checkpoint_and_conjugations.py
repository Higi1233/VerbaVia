#!/usr/bin/env python3
r"""
VerbaVia Batch 8A:
  1. Full FR (96) / DE (78) / ES (96) Verb Conjugation Engine (js/verb-conjugator.js)
     mined from local kaikki-{fr,de,es}.jsonl + canonical core irregulars, rendered as
     a touch-safe randomized vertical scroll inside the Meaning segment of verb flashcards.
  2. Sentence-First Duolingo-Style Checkpoint Overhaul (VV.checkpointApp):
     - Round 1: 4-5 Match-the-Following boards covering every qualified word.
     - Round 2/3: Word-Bank Sentence Formation (with Type+Accents toggle),
       Target->EN Sentence Translation (with 0.75x Slow Audio), & In-Sentence Cloze.
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
DECKS_DIR = ROOT / "decks"
CACHE_DIR = ROOT / "_cache"
CONJ_JS = ROOT / "js" / "verb-conjugator.js"
CORE_PATH = ROOT / "js" / "app-core.js"
CSS_PATH = ROOT / "css" / "app.css"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261227b8a"

WORD_FAST_RE = re.compile(r'"word"\s*:\s*"([^"\\]+)"')


# ---------------------------------------------------------------------------
# 1. MINE COMPACT IRREGULAR VERB TABLES FROM LOCAL KAIKKI CACHES
# ---------------------------------------------------------------------------
def collect_deck_verbs():
    verbs = {"fr": set(), "de": set(), "es": set()}
    for lang in ("fr", "de", "es"):
        for lvl in ("a1", "a2", "b1", "b2", "c1", "c2"):
            fp = DECKS_DIR / lang / f"{lvl}.json"
            if not fp.exists():
                continue
            for c in json.loads(fp.read_text(encoding="utf-8")):
                if str(c.get("pos") or "").lower() == "verb":
                    w = str(c.get("word") or "").strip().lower()
                    if w and " " not in w:
                        verbs[lang].add(w)
    return verbs


def clean_form(raw: str) -> str:
    s = re.sub(r"\s+", " ", str(raw or "")).strip()
    # Strip leading pronouns or 'que ' if Wiktionary embedded them
    s = re.sub(r"^(?:que\s+|qu'|il\s+|ils\s+|elle\s+|elles\s+|on\s+|je\s+|j'|tu\s+|nous\s+|vous\s+)", "", s, flags=re.I)
    s = re.sub(r"^(?:ich\s+|du\s+|er\s+|wir\s+|ihr\s+|sie\s+)", "", s, flags=re.I)
    s = re.sub(r"^(?:yo\s+|t\u00fa\s+|\u00e9l\s+|nosotros\s+|vosotros\s+|ellos\s+)", "", s, flags=re.I)
    return s.strip()


def pick_slot(tags: set) -> int:
    is_sg = "singular" in tags
    is_pl = "plural" in tags
    if "first-person" in tags:
        return 0 if is_sg else (3 if is_pl else -1)
    if "second-person" in tags:
        return 1 if is_sg else (4 if is_pl else -1)
    if "third-person" in tags:
        return 2 if is_sg else (5 if is_pl else -1)
    return -1


def is_regular_fr(inf: str, d: dict) -> bool:
    if not inf.endswith("er") or inf.endswith(("cer", "ger", "yer", "eler", "eter", "aller")):
        return False
    st = inf[:-2]
    exp_p = [st + "e", st + "es", st + "e", st + "ons", st + "ez", st + "ent"]
    exp_f = [inf + "ai", inf + "as", inf + "a", inf + "ons", inf + "ez", inf + "ont"]
    if d.get("aux") == "e":
        return False
    if d.get("pp") and d["pp"] != st + "\u00e9":
        return False
    if d.get("p") and d["p"] != exp_p:
        return False
    if d.get("f") and d["f"] != exp_f:
        return False
    return True


def is_regular_es(inf: str, d: dict) -> bool:
    if len(inf) < 4 or inf[-2:] not in ("ar", "er", "ir"):
        return False
    if inf.endswith(("car", "gar", "zar", "cer", "cir", "ger", "gir", "uir")):
        return False
    st, end = inf[:-2], inf[-2:]
    if end == "ar":
        exp_p = [st + "o", st + "as", st + "a", st + "amos", st + "\u00e1is", st + "an"]
        exp_pt = [st + "\u00e9", st + "aste", st + "\u00f3", st + "amos", st + "asteis", st + "aron"]
        exp_pp = st + "ado"
    elif end == "er":
        exp_p = [st + "o", st + "es", st + "e", st + "emos", st + "\u00e9is", st + "en"]
        exp_pt = [st + "\u00ed", st + "iste", st + "i\u00f3", st + "imos", st + "isteis", st + "ieron"]
        exp_pp = st + "ido"
    else:
        exp_p = [st + "o", st + "es", st + "e", st + "imos", st + "\u00eds", st + "en"]
        exp_pt = [st + "\u00ed", st + "iste", st + "i\u00f3", st + "imos", st + "isteis", st + "ieron"]
        exp_pp = st + "ido"
    if d.get("pp") and d["pp"] != exp_pp:
        return False
    if d.get("p") and d["p"] != exp_p:
        return False
    if d.get("pt") and d["pt"] != exp_pt:
        return False
    if d.get("f") and d["f"][0] != inf + "\u00e9":
        return False
    return True


def is_regular_de(inf: str, d: dict) -> bool:
    if not inf.endswith("en") or len(inf) < 5:
        return False
    st = inf[:-2]
    if d.get("aux") == "s":
        return False
    if d.get("p") and d["p"][1] != st + "st" and d["p"][1] != st + "est":
        return False
    if d.get("pt") and d["pt"][0] != st + "te" and d["pt"][0] != st + "ete":
        return False
    if d.get("pp") and not d["pp"].endswith("t"):
        return False
    return True


def mine_irregulars(deck_verbs: dict):
    t0 = time.time()
    mined = {"fr": {}, "de": {}, "es": {}}

    for lang in ("fr", "de", "es"):
        jsonl = CACHE_DIR / f"kaikki-{lang}.jsonl"
        if not jsonl.exists():
            print(f"  [WARN] {jsonl} not found; relying on built-in core irregulars for {lang.upper()}")
            continue

        targets = deck_verbs[lang]
        count_irreg = 0
        with open(jsonl, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if '"pos": "verb"' not in line and '"pos":"verb"' not in line:
                    continue
                m = WORD_FAST_RE.search(line)
                if m and m.group(1).lower() not in targets:
                    continue
                try:
                    obj = json.loads(line)
                except Exception:
                    continue
                if str(obj.get("pos") or "").lower() != "verb":
                    continue
                wl = str(obj.get("word") or "").strip().lower()
                if wl not in targets or wl in mined[lang]:
                    continue

                forms = obj.get("forms") or []
                if not forms:
                    continue

                if lang == "fr":
                    p, im, ps, fu, sj, imp = [""] * 6, [""] * 6, [""] * 6, [""] * 6, [""] * 6, ["", "", ""]
                    pp, ppr, aux = "", "", "a"
                    for fm in forms:
                        ft = set(fm.get("tags") or [])
                        fw = clean_form(fm.get("form") or "")
                        if not fw or "archaic" in ft or "dated" in ft or "table-tags" in ft or "inflection-template" in ft:
                            continue
                        if "auxiliary" in ft and fw == "\u00eatre":
                            aux = "e"
                            continue
                        if "participle" in ft and "past" in ft and not (ft & {"feminine", "plural"}) and not pp:
                            pp = fw
                            continue
                        if "participle" in ft and "present" in ft and not ppr:
                            ppr = fw
                            continue
                        if "imperative" in ft and "present" in ft:
                            if "second-person" in ft and "singular" in ft and not imp[0]:
                                imp[0] = fw
                            elif "first-person" in ft and "plural" in ft and not imp[1]:
                                imp[1] = fw
                            elif "second-person" in ft and "plural" in ft and not imp[2]:
                                imp[2] = fw
                            continue
                        idx = pick_slot(ft)
                        if idx < 0:
                            continue
                        if "indicative" in ft and "present" in ft and not p[idx]:
                            p[idx] = fw
                        elif "indicative" in ft and "imperfect" in ft and not im[idx]:
                            im[idx] = fw
                        elif "indicative" in ft and ("past" in ft or "historic" in ft) and "anterior" not in ft and "compound" not in ft and not ps[idx]:
                            ps[idx] = fw
                        elif "indicative" in ft and "future" in ft and "anterior" not in ft and not fu[idx]:
                            fu[idx] = fw
                        elif "subjunctive" in ft and "present" in ft and not sj[idx]:
                            sj[idx] = fw

                    rec = {}
                    if all(p): rec["p"] = p
                    if all(im): rec["im"] = im
                    if all(ps): rec["ps"] = ps
                    if all(fu): rec["f"] = fu
                    if all(sj): rec["sj"] = sj
                    if all(imp): rec["imp"] = imp
                    if pp: rec["pp"] = pp
                    if ppr: rec["ppr"] = ppr
                    if aux == "e": rec["aux"] = "e"
                    if rec and not is_regular_fr(wl, rec):
                        mined["fr"][wl] = rec
                        count_irreg += 1

                elif lang == "es":
                    p, im, pt, fu, sj = [""] * 6, [""] * 6, [""] * 6, [""] * 6, [""] * 6
                    pp, ger = "", ""
                    for fm in forms:
                        ft = set(fm.get("tags") or [])
                        fw = clean_form(fm.get("form") or "")
                        if not fw or "archaic" in ft or "dated" in ft or "vos-form" in ft or "table-tags" in ft:
                            continue
                        if "participle" in ft and "past" in ft and not (ft & {"feminine", "plural"}) and not pp:
                            pp = fw
                            continue
                        if ("gerund" in ft or ("participle" in ft and "present" in ft)) and not ger:
                            ger = fw
                            continue
                        idx = pick_slot(ft)
                        if idx < 0:
                            continue
                        if "indicative" in ft and "present" in ft and not p[idx]:
                            p[idx] = fw
                        elif "indicative" in ft and "imperfect" in ft and not im[idx]:
                            im[idx] = fw
                        elif "indicative" in ft and "preterite" in ft and not pt[idx]:
                            pt[idx] = fw
                        elif "indicative" in ft and "future" in ft and not fu[idx]:
                            fu[idx] = fw
                        elif "subjunctive" in ft and "present" in ft and not sj[idx]:
                            sj[idx] = fw

                    rec = {}
                    if all(p): rec["p"] = p
                    if all(im): rec["im"] = im
                    if all(pt): rec["pt"] = pt
                    if all(fu): rec["f"] = fu
                    if all(sj): rec["sj"] = sj
                    if pp: rec["pp"] = pp
                    if ger: rec["ger"] = ger
                    if rec and not is_regular_es(wl, rec):
                        mined["es"][wl] = rec
                        count_irreg += 1

                elif lang == "de":
                    p, pt, k1, k2 = [""] * 6, [""] * 6, [""] * 6, [""] * 6
                    pp, ppr, aux = "", "", "h"
                    imp_du, imp_ihr = "", ""
                    for fm in forms:
                        ft = set(fm.get("tags") or [])
                        fw = clean_form(fm.get("form") or "")
                        if not fw or "archaic" in ft or "dated" in ft or "table-tags" in ft or "subordinate-clause" in ft:
                            continue
                        if "auxiliary" in ft and fw == "sein":
                            aux = "s"
                            continue
                        if "participle" in ft and "past" in ft and not pp:
                            pp = fw
                            continue
                        if "participle" in ft and "present" in ft and not ppr:
                            ppr = fw
                            continue
                        if "imperative" in ft:
                            if "singular" in ft and not imp_du:
                                imp_du = fw
                            elif "plural" in ft and not imp_ihr:
                                imp_ihr = fw
                            continue
                        idx = pick_slot(ft)
                        if idx < 0:
                            continue
                        if "indicative" in ft and "present" in ft and not p[idx]:
                            p[idx] = fw
                        elif "indicative" in ft and "preterite" in ft and not pt[idx]:
                            pt[idx] = fw
                        elif "subjunctive-i" in ft and "present" in ft and not k1[idx]:
                            k1[idx] = fw
                        elif "subjunctive-ii" in ft and ("past" in ft or "preterite" in ft or "present" in ft) and not k2[idx]:
                            k2[idx] = fw

                    rec = {}
                    if all(p): rec["p"] = p
                    if all(pt): rec["pt"] = pt
                    if all(k1): rec["k1"] = k1
                    if all(k2): rec["k2"] = k2
                    if pp: rec["pp"] = pp
                    if ppr: rec["ppr"] = ppr
                    if imp_du: rec["imp"] = [imp_du, imp_ihr or (p[4] if p[4] else "")]
                    if aux == "s": rec["aux"] = "s"
                    if rec and not is_regular_de(wl, rec):
                        mined["de"][wl] = rec
                        count_irreg += 1

        print(f"  [{lang.upper()}] Mined {count_irreg:,} irregular verb overrides from Kaikki")

    print(f"[OK] Irregular mining complete ({time.time() - t0:.1f}s)")
    return mined


# ---------------------------------------------------------------------------
# 2. WRITE CLIENT-SIDE FULL CONJUGATION ENGINE (js/verb-conjugator.js)
# ---------------------------------------------------------------------------
CONJ_ENGINE_TEMPLATE = r'''/* VerbaVia Full Verb Conjugation Engine: FR (96) / DE (78) / ES (96) */
(function () {
  const VV = (window.VV = window.VV || {});
  const MINED = __MINED_JSON__;

  // Hand-verified canonical core irregulars (guaranteed 100% textbook forms)
  const CORE = {
    fr: {
      '\u00eatre': {
        p: ['suis', 'es', 'est', 'sommes', '\u00eates', 'sont'],
        im: ['\u00e9tais', '\u00e9tais', '\u00e9tait', '\u00e9tions', '\u00e9tiez', '\u00e9taient'],
        ps: ['fus', 'fus', 'fut', 'f\u00fbmes', 'f\u00fbtes', 'furent'],
        f: ['serai', 'seras', 'sera', 'serons', 'serez', 'seront'],
        sj: ['sois', 'sois', 'soit', 'soyons', 'soyez', 'soient'],
        imp: ['sois', 'soyons', 'soyez'],
        pp: '\u00e9t\u00e9', ppr: '\u00e9tant', aux: 'a'
      },
      'avoir': {
        p: ['ai', 'as', 'a', 'avons', 'avez', 'ont'],
        im: ['avais', 'avais', 'avait', 'avions', 'aviez', 'avaient'],
        ps: ['eus', 'eus', 'eut', 'e\u00fbmes', 'e\u00fbtes', 'eurent'],
        f: ['aurai', 'auras', 'aura', 'aurons', 'aurez', 'auront'],
        sj: ['aie', 'aies', 'ait', 'ayons', 'ayez', 'aient'],
        imp: ['aie', 'ayons', 'ayez'],
        pp: 'eu', ppr: 'ayant', aux: 'a'
      },
      'aller': {
        p: ['vais', 'vas', 'va', 'allons', 'allez', 'vont'],
        im: ['allais', 'allais', 'allait', 'allions', 'alliez', 'allaient'],
        ps: ['allai', 'allas', 'alla', 'all\u00e2mes', 'all\u00e2tes', 'all\u00e8rent'],
        f: ['irai', 'iras', 'ira', 'irons', 'irez', 'iront'],
        sj: ['aille', 'ailles', 'aille', 'allions', 'alliez', 'aillent'],
        imp: ['va', 'allons', 'allez'],
        pp: 'all\u00e9', ppr: 'allant', aux: 'e'
      },
      'faire': {
        p: ['fais', 'fais', 'fait', 'faisons', 'faites', 'font'],
        im: ['faisais', 'faisais', 'faisait', 'faisions', 'faisiez', 'faisaient'],
        ps: ['fis', 'fis', 'fit', 'f\u00eemes', 'f\u00eetes', 'firent'],
        f: ['ferai', 'feras', 'fera', 'ferons', 'ferez', 'feront'],
        sj: ['fasse', 'fasses', 'fasse', 'fassions', 'fassiez', 'fassent'],
        imp: ['fais', 'faisons', 'faites'],
        pp: 'fait', ppr: 'faisant', aux: 'a'
      },
      'pouvoir': {
        p: ['peux', 'peux', 'peut', 'pouvons', 'pouvez', 'peuvent'],
        im: ['pouvais', 'pouvais', 'pouvait', 'pouvions', 'pouviez', 'pouvaient'],
        ps: ['pus', 'pus', 'put', 'p\u00fbmes', 'p\u00fbtes', 'purent'],
        f: ['pourrai', 'pourras', 'pourra', 'pourrons', 'pourrez', 'pourront'],
        sj: ['puisse', 'puisses', 'puisse', 'puissions', 'puissiez', 'puissent'],
        imp: ['puisse', 'puissions', 'puissiez'],
        pp: 'pu', ppr: 'pouvant', aux: 'a'
      },
      'vouloir': {
        p: ['veux', 'veux', 'veut', 'voulons', 'voulez', 'veulent'],
        im: ['voulais', 'voulais', 'voulait', 'voulions', 'vouliez', 'voulaient'],
        ps: ['voulus', 'voulus', 'voulut', 'voul\u00fbmes', 'voul\u00fbtes', 'voulurent'],
        f: ['voudrai', 'voudras', 'voudra', 'voudrons', 'voudrez', 'voudront'],
        sj: ['veuille', 'veuilles', 'veuille', 'voulions', 'vouliez', 'veuillent'],
        imp: ['veuille', 'voulons', 'veuillez'],
        pp: 'voulu', ppr: 'voulant', aux: 'a'
      },
      'devoir': {
        p: ['dois', 'dois', 'doit', 'devons', 'devez', 'doivent'],
        im: ['devais', 'devais', 'devait', 'devions', 'deviez', 'devaient'],
        ps: ['dus', 'dus', 'dut', 'd\u00fbmes', 'd\u00fbtes', 'durent'],
        f: ['devrai', 'devras', 'devra', 'devrons', 'devrez', 'devront'],
        sj: ['doive', 'doives', 'doive', 'devions', 'deviez', 'doivent'],
        imp: ['dois', 'devons', 'devez'],
        pp: 'd\u00fb', ppr: 'devant', aux: 'a'
      },
      'savoir': {
        p: ['sais', 'sais', 'sait', 'savons', 'savez', 'savent'],
        im: ['savais', 'savais', 'savait', 'savions', 'saviez', 'savaient'],
        ps: ['sus', 'sus', 'sut', 's\u00fbmes', 's\u00fbtes', 'surent'],
        f: ['saurai', 'sauras', 'saura', 'saurons', 'saurez', 'sauront'],
        sj: ['sache', 'saches', 'sache', 'sachions', 'sachiez', 'sachent'],
        imp: ['sache', 'sachons', 'sachez'],
        pp: 'su', ppr: 'sachant', aux: 'a'
      },
      'venir': {
        p: ['viens', 'viens', 'vient', 'venons', 'venez', 'viennent'],
        im: ['venais', 'venais', 'venait', 'venions', 'veniez', 'venaient'],
        ps: ['vins', 'vins', 'vint', 'v\u00eenmes', 'v\u00eentes', 'vinrent'],
        f: ['viendrai', 'viendras', 'viendra', 'viendrons', 'viendrez', 'viendront'],
        sj: ['vienne', 'viennes', 'vienne', 'venions', 'veniez', 'viennent'],
        imp: ['viens', 'venons', 'venez'],
        pp: 'venu', ppr: 'venant', aux: 'e'
      },
      'prendre': {
        p: ['prends', 'prends', 'prend', 'prenons', 'prenez', 'prennent'],
        im: ['prenais', 'prenais', 'prenait', 'prenions', 'preniez', 'prenaient'],
        ps: ['pris', 'pris', 'prit', 'pr\u00eemes', 'pr\u00eetes', 'prirent'],
        f: ['prendrai', 'prendras', 'prendra', 'prendrons', 'prendrez', 'prendront'],
        sj: ['prenne', 'prennes', 'prenne', 'prenions', 'preniez', 'prennent'],
        imp: ['prends', 'prenons', 'prenez'],
        pp: 'pris', ppr: 'prenant', aux: 'a'
      },
      'voir': {
        p: ['vois', 'vois', 'voit', 'voyons', 'voyez', 'voient'],
        im: ['voyais', 'voyais', 'voyait', 'voyions', 'voyiez', 'voyaient'],
        ps: ['vis', 'vis', 'vit', 'v\u00eemes', 'v\u00eetes', 'virent'],
        f: ['verrai', 'verras', 'verra', 'verrons', 'verrez', 'verront'],
        sj: ['voie', 'voies', 'voie', 'voyions', 'voyiez', 'voient'],
        imp: ['vois', 'voyons', 'voyez'],
        pp: 'vu', ppr: 'voyant', aux: 'a'
      },
      'dire': {
        p: ['dis', 'dis', 'dit', 'disons', 'dites', 'disent'],
        im: ['disais', 'disais', 'disait', 'disions', 'disiez', 'disaient'],
        ps: ['dis', 'dis', 'dit', 'd\u00eemes', 'd\u00eetes', 'dirent'],
        f: ['dirai', 'diras', 'dira', 'dirons', 'direz', 'diront'],
        sj: ['dise', 'dises', 'dise', 'disions', 'disiez', 'disent'],
        imp: ['dis', 'disons', 'dites'],
        pp: 'dit', ppr: 'disant', aux: 'a'
      }
    },
    de: {
      'sein': {
        p: ['bin', 'bist', 'ist', 'sind', 'seid', 'sind'],
        pt: ['war', 'warst', 'war', 'waren', 'wart', 'waren'],
        k1: ['sei', 'seist', 'sei', 'seien', 'seiet', 'seien'],
        k2: ['w\u00e4re', 'w\u00e4rest', 'w\u00e4re', 'w\u00e4ren', 'w\u00e4ret', 'w\u00e4ren'],
        imp: ['sei', 'seid'], pp: 'gewesen', ppr: 'seiend', aux: 's'
      },
      'haben': {
        p: ['habe', 'hast', 'hat', 'haben', 'habt', 'haben'],
        pt: ['hatte', 'hattest', 'hatte', 'hatten', 'hattet', 'hatten'],
        k1: ['habe', 'habest', 'habe', 'haben', 'habet', 'haben'],
        k2: ['h\u00e4tte', 'h\u00e4ttest', 'h\u00e4tte', 'h\u00e4tten', 'h\u00e4ttet', 'h\u00e4tten'],
        imp: ['hab', 'habt'], pp: 'gehabt', ppr: 'habend', aux: 'h'
      },
      'werden': {
        p: ['werde', 'wirst', 'wird', 'werden', 'werdet', 'werden'],
        pt: ['wurde', 'wurdest', 'wurde', 'wurden', 'wurdet', 'wurden'],
        k1: ['werde', 'werdest', 'werde', 'werden', 'werdet', 'werden'],
        k2: ['w\u00fcrde', 'w\u00fcrdest', 'w\u00fcrde', 'w\u00fcrden', 'w\u00fcrdet', 'w\u00fcrden'],
        imp: ['werde', 'werdet'], pp: 'geworden', ppr: 'werdend', aux: 's'
      },
      'k\u00f6nnen': {
        p: ['kann', 'kannst', 'kann', 'k\u00f6nnen', 'k\u00f6nnt', 'k\u00f6nnen'],
        pt: ['konnte', 'konntest', 'konnte', 'konnten', 'konntet', 'konnten'],
        k1: ['k\u00f6nne', 'k\u00f6nnest', 'k\u00f6nne', 'k\u00f6nnen', 'k\u00f6nnet', 'k\u00f6nnen'],
        k2: ['k\u00f6nnte', 'k\u00f6nntest', 'k\u00f6nnte', 'k\u00f6nnten', 'k\u00f6nntet', 'k\u00f6nnten'],
        imp: ['k\u00f6nne', 'k\u00f6nnt'], pp: 'gekonnt', ppr: 'k\u00f6nnend', aux: 'h'
      },
      'm\u00fcssen': {
        p: ['muss', 'musst', 'muss', 'm\u00fcssen', 'm\u00fcsst', 'm\u00fcssen'],
        pt: ['musste', 'musstest', 'musste', 'mussten', 'musstet', 'mussten'],
        k1: ['m\u00fcsse', 'm\u00fcssest', 'm\u00fcsse', 'm\u00fcssen', 'm\u00fcsset', 'm\u00fcssen'],
        k2: ['m\u00fcsste', 'm\u00fcsstest', 'm\u00fcsste', 'm\u00fcssten', 'm\u00fcsstet', 'm\u00fcssten'],
        imp: ['m\u00fcsse', 'm\u00fcsst'], pp: 'gemusst', ppr: 'm\u00fcssend', aux: 'h'
      },
      'gehen': {
        p: ['gehe', 'gehst', 'geht', 'gehen', 'geht', 'gehen'],
        pt: ['ging', 'gingst', 'ging', 'gingen', 'gingt', 'gingen'],
        k1: ['gehe', 'gehest', 'gehe', 'gehen', 'gehet', 'gehen'],
        k2: ['ginge', 'gingest', 'ginge', 'gingen', 'ginget', 'gingen'],
        imp: ['geh', 'geht'], pp: 'gegangen', ppr: 'gehend', aux: 's'
      }
    },
    es: {
      'ser': {
        p: ['soy', 'eres', 'es', 'somos', 'sois', 'son'],
        im: ['era', 'eras', 'era', '\u00e9ramos', 'erais', 'eran'],
        pt: ['fui', 'fuiste', 'fue', 'fuimos', 'fuisteis', 'fueron'],
        f: ['ser\u00e9', 'ser\u00e1s', 'ser\u00e1', 'seremos', 'ser\u00e9is', 'ser\u00e1n'],
        sj: ['sea', 'seas', 'sea', 'seamos', 'se\u00e1is', 'sean'],
        impTu: 's\u00e9', pp: 'sido', ger: 'siendo'
      },
      'estar': {
        p: ['estoy', 'est\u00e1s', 'est\u00e1', 'estamos', 'est\u00e1is', 'est\u00e1n'],
        im: ['estaba', 'estabas', 'estaba', 'est\u00e1bamos', 'estabais', 'estaban'],
        pt: ['estuve', 'estuviste', 'estuvo', 'estuvimos', 'estuvisteis', 'estuvieron'],
        f: ['estar\u00e9', 'estar\u00e1s', 'estar\u00e1', 'estaremos', 'estar\u00e9is', 'estar\u00e1n'],
        sj: ['est\u00e9', 'est\u00e9s', 'est\u00e9', 'estemos', 'est\u00e9is', 'est\u00e9n'],
        impTu: 'est\u00e1', pp: 'estado', ger: 'estando'
      },
      'haber': {
        p: ['he', 'has', 'ha', 'hemos', 'hab\u00e9is', 'han'],
        im: ['hab\u00eda', 'hab\u00edas', 'hab\u00eda', 'hab\u00edamos', 'hab\u00edais', 'hab\u00edan'],
        pt: ['hube', 'hubiste', 'hubo', 'hubimos', 'hubisteis', 'hubieron'],
        f: ['habr\u00e9', 'habr\u00e1s', 'habr\u00e1', 'habremos', 'habr\u00e9is', 'habr\u00e1n'],
        sj: ['haya', 'hayas', 'haya', 'hayamos', 'hay\u00e1is', 'hayan'],
        impTu: 'he', pp: 'habido', ger: 'habiendo'
      },
      'ir': {
        p: ['voy', 'vas', 'va', 'vamos', 'vais', 'van'],
        im: ['iba', 'ibas', 'iba', '\u00edbamos', 'ibais', 'iban'],
        pt: ['fui', 'fuiste', 'fue', 'fuimos', 'fuisteis', 'fueron'],
        f: ['ir\u00e9', 'ir\u00e1s', 'ir\u00e1', 'iremos', 'ir\u00e9is', 'ir\u00e1n'],
        sj: ['vaya', 'vayas', 'vaya', 'vayamos', 'vay\u00e1is', 'vayan'],
        impTu: 've', pp: 'ido', ger: 'yendo'
      },
      'tener': {
        p: ['tengo', 'tienes', 'tiene', 'tenemos', 'ten\u00e9is', 'tienen'],
        im: ['ten\u00eda', 'ten\u00edas', 'ten\u00eda', 'ten\u00edamos', 'ten\u00edais', 'ten\u00edan'],
        pt: ['tuve', 'tuviste', 'tuvo', 'tuvimos', 'tuvisteis', 'tuvieron'],
        f: ['tendr\u00e9', 'tendr\u00e1s', 'tendr\u00e1', 'tendremos', 'tendr\u00e9is', 'tendr\u00e1n'],
        sj: ['tenga', 'tengas', 'tenga', 'tengamos', 'teng\u00e1is', 'tengan'],
        impTu: 'ten', pp: 'tenido', ger: 'teniendo'
      },
      'hacer': {
        p: ['hago', 'haces', 'hace', 'hacemos', 'hac\u00e9is', 'hacen'],
        im: ['hac\u00eda', 'hac\u00edas', 'hac\u00eda', 'hac\u00edamos', 'hac\u00edais', 'hac\u00edan'],
        pt: ['hice', 'hiciste', 'hizo', 'hicimos', 'hicisteis', 'hicieron'],
        f: ['har\u00e9', 'har\u00e1s', 'har\u00e1', 'haremos', 'har\u00e9is', 'har\u00e1n'],
        sj: ['haga', 'hagas', 'haga', 'hagamos', 'hag\u00e1is', 'hagan'],
        impTu: 'haz', pp: 'hecho', ger: 'haciendo'
      }
    }
  };

  function startsFrVowel(s) {
    return /^[aeiouyh\u00e0\u00e2\u00e9\u00e8\u00ea\u00ee\u00f4\u00f9\u00fb\u0153]/i.test(String(s || '').trim());
  }

  function frSubj(pron, form, reflPron) {
    const body = reflPron ? (startsFrVowel(form) && reflPron.endsWith('e') ? reflPron.slice(0, -1) + "'" + form : reflPron + ' ' + form) : form;
    if (pron === 'je') return startsFrVowel(body) ? "j'" + body : 'je ' + body;
    return pron + ' ' + body;
  }

  function frQueSubj(pron, form, reflPron) {
    const base = frSubj(pron, form, reflPron);
    if (pron === 'il/elle' || pron === 'ils/elles') return "qu'" + base;
    return 'que ' + base;
  }

  function deriveFrSubjImpf(ps) {
    // 2nd person singular of passe simple gives exact stem (fus -> fusse, allas -> allasse, fis -> fisse)
    const p2 = String((ps && ps[1]) || '');
    const stem = p2.endsWith('s') ? p2.slice(0, -1) : p2;
    if (!stem) return ['', '', '', '', '', ''];
    const last = stem.slice(-1);
    const circMap = { a: '\u00e2', i: '\u00ee', u: '\u00fb' };
    const stem3 = circMap[last] ? stem.slice(0, -1) + circMap[last] : stem;
    return [stem + 'sse', stem + 'sses', stem3 + 't', stem + 'ssions', stem + 'ssiez', stem + 'ssent'];
  }

  function conjugateFr(rawWord) {
    let w = String(rawWord || '').trim().toLowerCase();
    let isRefl = false;
    if (w.startsWith('se ')) { isRefl = true; w = w.slice(3).trim(); }
    else if (w.startsWith("s'")) { isRefl = true; w = w.slice(2).trim(); }

    const ov = Object.assign({}, (MINED.fr && MINED.fr[w]) || {}, (CORE.fr && CORE.fr[w]) || {});
    let p, im, ps, f, sj, imp, pp, ppr, aux;

    if (w.endsWith('er') && w !== 'aller') {
      const st = w.slice(0, -2);
      const isCer = w.endsWith('cer');
      const isGer = w.endsWith('ger');
      const stA = isCer ? st.slice(0, -1) + '\u00e7' : (isGer ? st + 'e' : st);
      p = ov.p || [st + 'e', st + 'es', st + 'e', stA + 'ons', st + 'ez', st + 'ent'];
      im = ov.im || [stA + 'ais', stA + 'ais', stA + 'ait', st + 'ions', st + 'iez', stA + 'aient'];
      ps = ov.ps || [stA + 'ai', stA + 'as', stA + 'a', stA + '\u00e2mes', stA + '\u00e2tes', st + '\u00e8rent'];
      f = ov.f || [w + 'ai', w + 'as', w + 'a', w + 'ons', w + 'ez', w + 'ont'];
      sj = ov.sj || [st + 'e', st + 'es', st + 'e', st + 'ions', st + 'iez', st + 'ent'];
      imp = ov.imp || [p[0], p[3], p[4]];
      pp = ov.pp || (st + '\u00e9');
      ppr = ov.ppr || (stA + 'ant');
    } else if (w.endsWith('ir') && !ov.p) {
      const st = w.slice(0, -2);
      p = [st + 'is', st + 'is', st + 'it', st + 'issons', st + 'issez', st + 'issent'];
      im = ov.im || [st + 'issais', st + 'issais', st + 'issait', st + 'issions', st + 'issiez', st + 'issaient'];
      ps = ov.ps || [st + 'is', st + 'is', st + 'it', st + '\u00eemes', st + '\u00eetes', st + 'irent'];
      f = ov.f || [w + 'ai', w + 'as', w + 'a', w + 'ons', w + 'ez', w + 'ont'];
      sj = ov.sj || [st + 'isse', st + 'isses', st + 'isse', st + 'issions', st + 'issiez', st + 'issent'];
      imp = ov.imp || [p[0], p[3], p[4]];
      pp = ov.pp || (st + 'i');
      ppr = ov.ppr || (st + 'issant');
    } else {
      const st = w.endsWith('re') ? w.slice(0, -2) : (w.endsWith('ir') ? w.slice(0, -2) : w);
      const fBase = w.endsWith('e') ? w.slice(0, -1) : w;
      p = ov.p || [st + 's', st + 's', st, st + 'ons', st + 'ez', st + 'ent'];
      const nousSt = p[3].endsWith('ons') ? p[3].slice(0, -3) : st;
      im = ov.im || [nousSt + 'ais', nousSt + 'ais', nousSt + 'ait', nousSt + 'ions', nousSt + 'iez', nousSt + 'aient'];
      ps = ov.ps || [st + 'is', st + 'is', st + 'it', st + '\u00eemes', st + '\u00eetes', st + 'irent'];
      f = ov.f || [fBase + 'ai', fBase + 'as', fBase + 'a', fBase + 'ons', fBase + 'ez', fBase + 'ont'];
      const ilsSt = p[5].endsWith('ent') ? p[5].slice(0, -3) : nousSt;
      sj = ov.sj || [ilsSt + 'e', ilsSt + 'es', ilsSt + 'e', nousSt + 'ions', nousSt + 'iez', ilsSt + 'ent'];
      imp = ov.imp || [p[0], p[3], p[4]];
      pp = ov.pp || (st + 'u');
      ppr = ov.ppr || (nousSt + 'ant');
    }

    aux = isRefl ? 'e' : (ov.aux || 'a');
    const condStem = f[0].endsWith('ai') ? f[0].slice(0, -2) : (w.endsWith('e') ? w.slice(0, -1) : w);
    const cond = [condStem + 'ais', condStem + 'ais', condStem + 'ait', condStem + 'ions', condStem + 'iez', condStem + 'aient'];
    const sjIm = deriveFrSubjImpf(ps);

    const auxObj = aux === 'e' ? CORE.fr['\u00eatre'] : CORE.fr['avoir'];
    const auxCond = aux === 'e' ? ['serais', 'serais', 'serait', 'serions', 'seriez', 'seraient'] : ['aurais', 'aurais', 'aurait', 'aurions', 'auriez', 'auraient'];
    const auxSjIm = deriveFrSubjImpf(auxObj.ps);
    const auxInf = aux === 'e' ? '\u00eatre' : 'avoir';

    const prons = ['je', 'tu', 'il/elle', 'nous', 'vous', 'ils/elles'];
    const refl = isRefl ? ['me', 'te', 'se', 'nous', 'vous', 'se'] : [null, null, null, null, null, null];
    const ppForm = (idx) => {
      if (aux !== 'e') return pp;
      if (idx >= 3) return pp + '(e)s';
      return pp + '(e)';
    };

    const out = [];
    const add6 = (tense, arr, isQue) => {
      for (let i = 0; i < 6; i++) {
        out.push({ tense, form: isQue ? frQueSubj(prons[i], arr[i], refl[i]) : frSubj(prons[i], arr[i], refl[i]) });
      }
    };
    const addComp6 = (tense, auxArr, isQue) => {
      for (let i = 0; i < 6; i++) {
        const chunk = auxArr[i] + ' ' + ppForm(i);
        out.push({ tense, form: isQue ? frQueSubj(prons[i], chunk, refl[i]) : frSubj(prons[i], chunk, refl[i]) });
      }
    };

    // 14 finite tenses x 6 = 84
    add6('Pr\u00e9sent', p, false);
    add6('Imparfait', im, false);
    add6('Pass\u00e9 simple', ps, false);
    add6('Futur simple', f, false);
    add6('Conditionnel pr\u00e9sent', cond, false);
    add6('Subjonctif pr\u00e9sent', sj, true);
    add6('Subjonctif imparfait', sjIm, true);
    addComp6('Pass\u00e9 compos\u00e9', auxObj.p, false);
    addComp6('Plus-que-parfait', auxObj.im, false);
    addComp6('Pass\u00e9 ant\u00e9rieur', auxObj.ps, false);
    addComp6('Futur ant\u00e9rieur', auxObj.f, false);
    addComp6('Conditionnel pass\u00e9', auxCond, false);
    addComp6('Subjonctif pass\u00e9', auxObj.sj, true);
    addComp6('Subjonctif plus-que-parfait', auxSjIm, true);

    // Impératif présent (3) + Impératif passé (3) = 6 (total 90)
    const impPron = ['(tu)', '(nous)', '(vous)'];
    for (let i = 0; i < 3; i++) {
      const fPres = isRefl ? `${imp[i]}-${['toi', 'nous', 'vous'][i]}` : `${imp[i]} ${impPron[i]}`;
      out.push({ tense: 'Imp\u00e9ratif pr\u00e9sent', form: fPres });
    }
    for (let i = 0; i < 3; i++) {
      out.push({ tense: 'Imp\u00e9ratif pass\u00e9', form: `${auxObj.imp[i]} ${pp} ${impPron[i]}` });
    }

    // 6 non-finite forms -> 96 exact French conjugations!
    out.push({ tense: 'Participe pr\u00e9sent', form: isRefl ? (startsFrVowel(ppr) ? "s'" + ppr : 'se ' + ppr) : ppr });
    out.push({ tense: 'Participe pass\u00e9', form: pp });
    out.push({ tense: 'Participe pass\u00e9 compos\u00e9', form: `${auxObj.ppr} ${pp}` });
    out.push({ tense: 'Infinitif pass\u00e9', form: `${auxInf} ${pp}` });
    out.push({ tense: 'G\u00e9rondif pr\u00e9sent', form: `en ${ppr}` });
    out.push({ tense: 'G\u00e9rondif pass\u00e9', form: `en ${auxObj.ppr} ${pp}` });

    return out;
  }

  function conjugateEs(rawWord) {
    let w = String(rawWord || '').trim().toLowerCase();
    let isRefl = false;
    if (w.endsWith('se') && w.length >= 5) { isRefl = true; w = w.slice(0, -2); }

    const ov = Object.assign({}, (MINED.es && MINED.es[w]) || {}, (CORE.es && CORE.es[w]) || {});
    const end = w.slice(-2);
    const st = w.slice(0, -2);
    let p, im, pt, f, sj, pp, ger;

    if (end === 'ar') {
      p = ov.p || [st + 'o', st + 'as', st + 'a', st + 'amos', st + '\u00e1is', st + 'an'];
      im = ov.im || [st + 'aba', st + 'abas', st + 'aba', st + '\u00e1bamos', st + 'abais', st + 'aban'];
      pt = ov.pt || [st + '\u00e9', st + 'aste', st + '\u00f3', st + 'amos', st + 'asteis', st + 'aron'];
      f = ov.f || [w + '\u00e9', w + '\u00e1s', w + '\u00e1', w + 'emos', w + '\u00e9is', w + '\u00e1n'];
      sj = ov.sj || [st + 'e', st + 'es', st + 'e', st + 'emos', st + '\u00e9is', st + 'en'];
      pp = ov.pp || (st + 'ado');
      ger = ov.ger || (st + 'ando');
    } else if (end === 'er') {
      p = ov.p || [st + 'o', st + 'es', st + 'e', st + 'emos', st + '\u00e9is', st + 'en'];
      im = ov.im || [st + '\u00eda', st + '\u00edas', st + '\u00eda', st + '\u00edamos', st + '\u00edais', st + '\u00edan'];
      pt = ov.pt || [st + '\u00ed', st + 'iste', st + 'i\u00f3', st + 'imos', st + 'isteis', st + 'ieron'];
      f = ov.f || [w + '\u00e9', w + '\u00e1s', w + '\u00e1', w + 'emos', w + '\u00e9is', w + '\u00e1n'];
      sj = ov.sj || [st + 'a', st + 'as', st + 'a', st + 'amos', st + '\u00e1is', st + 'an'];
      pp = ov.pp || (st + 'ido');
      ger = ov.ger || (st + 'iendo');
    } else {
      p = ov.p || [st + 'o', st + 'es', st + 'e', st + 'imos', st + '\u00eds', st + 'en'];
      im = ov.im || [st + '\u00eda', st + '\u00edas', st + '\u00eda', st + '\u00edamos', st + '\u00edais', st + '\u00edan'];
      pt = ov.pt || [st + '\u00ed', st + 'iste', st + 'i\u00f3', st + 'imos', st + 'isteis', st + 'ieron'];
      f = ov.f || [w + '\u00e9', w + '\u00e1s', w + '\u00e1', w + 'emos', w + '\u00e9is', w + '\u00e1n'];
      sj = ov.sj || [st + 'a', st + 'as', st + 'a', st + 'amos', st + '\u00e1is', st + 'an'];
      pp = ov.pp || (st + 'ido');
      ger = ov.ger || (st + 'iendo');
    }

    const fStem = f[0].endsWith('\u00e9') ? f[0].slice(0, -1) : w;
    const cond = [fStem + '\u00eda', fStem + '\u00edas', fStem + '\u00eda', fStem + '\u00edamos', fStem + '\u00edais', fStem + '\u00edan'];

    // Subjuntivo imperfecto (-ra) derived from 3rd-pl preterite (fueron -> fuera, hablaron -> hablara)
    const pt6 = pt[5] || (st + 'aron');
    const raStem = pt6.endsWith('ron') ? pt6.slice(0, -3) : st + 'a';
    const accMap = { a: '\u00e1', e: '\u00e9', i: '\u00ed', o: '\u00f3', u: '\u00fa' };
    const raNos = accMap[raStem.slice(-1)] ? raStem.slice(0, -1) + accMap[raStem.slice(-1)] + 'ramos' : raStem + 'ramos';
    const sjIm = [raStem + 'ra', raStem + 'ras', raStem + 'ra', raNos, raStem + 'rais', raStem + 'ran'];

    const hab = CORE.es.haber;
    const habCond = ['habr\u00eda', 'habr\u00edas', 'habr\u00eda', 'habr\u00edamos', 'habr\u00edais', 'habr\u00edan'];
    const habSjIm = ['hubiera', 'hubieras', 'hubiera', 'hubi\u00e9ramos', 'hubierais', 'hubieran'];

    const prons = ['yo', 't\u00fa', '\u00e9l/ella', 'nosotros', 'vosotros', 'ellos/ellas'];
    const refl = isRefl ? ['me ', 'te ', 'se ', 'nos ', 'os ', 'se '] : ['', '', '', '', '', ''];

    const out = [];
    const add6 = (tense, arr) => {
      for (let i = 0; i < 6; i++) out.push({ tense, form: `${prons[i]} ${refl[i]}${arr[i]}` });
    };
    const addComp6 = (tense, auxArr) => {
      for (let i = 0; i < 6; i++) out.push({ tense, form: `${prons[i]} ${refl[i]}${auxArr[i]} ${pp}` });
    };

    // 14 finite tenses x 6 = 84
    add6('Presente', p);
    add6('Pret\u00e9rito imperfecto', im);
    add6('Pret\u00e9rito indefinido', pt);
    add6('Futuro simple', f);
    add6('Condicional simple', cond);
    add6('Subjuntivo presente', sj);
    add6('Subjuntivo imperfecto', sjIm);
    addComp6('Pret\u00e9rito perfecto', hab.p);
    addComp6('Pluscuamperfecto', hab.im);
    addComp6('Pret\u00e9rito anterior', hab.pt);
    addComp6('Futuro compuesto', hab.f);
    addComp6('Condicional compuesto', habCond);
    addComp6('Subjuntivo perfecto', hab.sj);
    addComp6('Subjuntivo pluscuamperfecto', habSjIm);

    // Imperativo afirmativo (5) + negativo (5) = 10 (total 94)
    const impTu = ov.impTu || p[2];
    const impVos = w.length >= 2 ? w.slice(0, -1) + 'd' : p[4];
    out.push({ tense: 'Imperativo afirmativo', form: `${impTu} (t\u00fa)` });
    out.push({ tense: 'Imperativo afirmativo', form: `${sj[2]} (Ud.)` });
    out.push({ tense: 'Imperativo afirmativo', form: `${sj[3]} (nosotros)` });
    out.push({ tense: 'Imperativo afirmativo', form: `${impVos} (vosotros)` });
    out.push({ tense: 'Imperativo afirmativo', form: `${sj[5]} (Uds.)` });

    out.push({ tense: 'Imperativo negativo', form: `no ${refl[1]}${sj[1]} (t\u00fa)` });
    out.push({ tense: 'Imperativo negativo', form: `no ${refl[2]}${sj[2]} (Ud.)` });
    out.push({ tense: 'Imperativo negativo', form: `no ${refl[3]}${sj[3]} (nosotros)` });
    out.push({ tense: 'Imperativo negativo', form: `no ${refl[4]}${sj[4]} (vosotros)` });
    out.push({ tense: 'Imperativo negativo', form: `no ${refl[5]}${sj[5]} (Uds.)` });

    // Non-finite (2) -> 96 exact Spanish conjugations!
    out.push({ tense: 'Gerundio', form: ger });
    out.push({ tense: 'Participio', form: pp });

    return out;
  }

  function conjugateDe(rawWord) {
    let w = String(rawWord || '').trim().toLowerCase();
    let isRefl = false;
    if (w.startsWith('sich ')) { isRefl = true; w = w.slice(5).trim(); }

    const ov = Object.assign({}, (MINED.de && MINED.de[w]) || {}, (CORE.de && CORE.de[w]) || {});
    const st = w.endsWith('en') ? w.slice(0, -2) : (w.endsWith('n') ? w.slice(0, -1) : w);
    const needE = /[dt]$/.test(st) || /[^aeiou\u00e4\u00f6\u00fclr][mn]$/.test(st);
    const e = needE ? 'e' : '';
    const sEnd = /[s\u00dfxz]$/.test(st) ? 't' : (e + 'st');

    const p = ov.p || [st + 'e', st + sEnd, st + e + 't', w, st + e + 't', w];
    const pt = ov.pt || [st + e + 'te', st + e + 'test', st + e + 'te', st + e + 'ten', st + e + 'tet', st + e + 'ten'];
    const k1 = ov.k1 || [st + 'e', st + 'est', st + 'e', w, st + 'et', w];
    const k2 = ov.k2 || pt;
    const noGe = w.endsWith('ieren') || /^(?:be|emp|ent|er|ge|miss|ver|zer)/.test(w);
    const pp = ov.pp || ((noGe ? '' : 'ge') + st + e + 't');
    const ppr = ov.ppr || (w + 'd');
    const aux = ov.aux || 'h';
    const impDu = (ov.imp && ov.imp[0]) || (st + 'e');
    const impIhr = (ov.imp && ov.imp[1]) || p[4];

    const auxObj = aux === 's' ? CORE.de.sein : CORE.de.haben;
    const auxInf = aux === 's' ? 'sein' : 'haben';
    const werd = CORE.de.werden;

    const prons = ['ich', 'du', 'er/sie/es', 'wir', 'ihr', 'sie/Sie'];
    const refl = isRefl ? [' mich', ' dich', ' sich', ' uns', ' euch', ' sich'] : ['', '', '', '', '', ''];

    const out = [];
    const add6 = (tense, arr) => {
      for (let i = 0; i < 6; i++) out.push({ tense, form: `${prons[i]} ${arr[i]}${refl[i]}` });
    };
    const addComp6 = (tense, auxArr, tail) => {
      for (let i = 0; i < 6; i++) out.push({ tense, form: `${prons[i]} ${auxArr[i]}${refl[i]} ${tail}` });
    };

    // 12 finite tenses x 6 = 72
    add6('Pr\u00e4sens', p);
    add6('Pr\u00e4teritum', pt);
    addComp6('Perfekt', auxObj.p, pp);
    addComp6('Plusquamperfekt', auxObj.pt, pp);
    addComp6('Futur I', werd.p, w);
    addComp6('Futur II', werd.p, `${pp} ${auxInf}`);
    add6('Konjunktiv I Pr\u00e4sens', k1);
    addComp6('Konjunktiv I Perfekt', auxObj.k1, pp);
    addComp6('Konjunktiv I Futur I', werd.k1, w);
    add6('Konjunktiv II Pr\u00e4teritum', k2);
    addComp6('Konjunktiv II Plusquamperfekt', auxObj.k2, pp);
    addComp6('Konjunktiv II (w\u00fcrde)', werd.k2, w);

    // Imperativ (4) + Partizipien (2) = 6 -> 78 exact German conjugations!
    out.push({ tense: 'Imperativ', form: `${impDu}! (du)` });
    out.push({ tense: 'Imperativ', form: `${impIhr}! (ihr)` });
    out.push({ tense: 'Imperativ', form: `${w === 'sein' ? 'seien' : w} Sie!` });
    out.push({ tense: 'Imperativ', form: `${w === 'sein' ? 'seien' : w} wir!` });
    out.push({ tense: 'Partizip I', form: ppr });
    out.push({ tense: 'Partizip II', form: pp });

    return out;
  }

  function shuffleCopy(arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      const t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  VV.verbConjugator = {
    getAllForms(lang, word) {
      if (!word) return [];
      const l = String(lang || '').toLowerCase();
      if (l === 'fr') return conjugateFr(word);
      if (l === 'de') return conjugateDe(word);
      if (l === 'es') return conjugateEs(word);
      return [];
    },
    getRandomizedForms(lang, word) {
      return shuffleCopy(this.getAllForms(lang, word));
    }
  };
})();
'''


def write_verb_conjugator(mined: dict):
    mined_json = json.dumps(mined, ensure_ascii=False, separators=(",", ":"))
    code = CONJ_ENGINE_TEMPLATE.replace("__MINED_JSON__", mined_json)
    CONJ_JS.write_text(code, encoding="utf-8", newline="\n")
    print(f"[OK] Wrote js/verb-conjugator.js ({CONJ_JS.stat().st_size / 1024:.1f} KB)")


# ---------------------------------------------------------------------------
# 3. PATCH css/app.css (CONJUGATIONS SCROLLBOX + CHECKPOINT TILES/MATCH UI)
# ---------------------------------------------------------------------------
BATCH8A_CSS = """
/* === BATCH 8A: Verb Conjugation Scrollbox & Sentence-First Checkpoint UI === */
.vv-conj-scroll {
  max-height: 162px;
  overflow-y: auto;
  overscroll-behavior: contain;
  -webkit-overflow-scrolling: touch;
  touch-action: pan-y;
}
@media (min-width: 640px) {
  .vv-conj-scroll {
    max-height: 196px;
  }
}
.vv-conj-scroll::-webkit-scrollbar {
  width: 5px;
}
.vv-conj-scroll::-webkit-scrollbar-thumb {
  background: rgba(245, 158, 11, 0.35);
  border-radius: 9999px;
}
.vv-tile {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 38px;
  padding: 0.38rem 0.72rem;
  border-radius: 0.75rem;
  font-size: 0.82rem;
  font-weight: 600;
  border: 1px solid rgba(148, 163, 184, 0.35);
  transition: transform 0.12s ease, background-color 0.15s ease, border-color 0.15s ease;
  user-select: none;
}
.vv-tile:active {
  transform: scale(0.96);
}
.vv-match-item {
  min-height: 46px;
  padding: 0.5rem 0.65rem;
  border-radius: 0.75rem;
  border: 1px solid rgba(148, 163, 184, 0.3);
  font-size: 0.78rem;
  line-height: 1.25;
  text-align: left;
  transition: all 0.15s ease;
}
"""


def patch_css():
    css = CSS_PATH.read_text(encoding="utf-8")
    marker = "/* === BATCH 8A: Verb Conjugation Scrollbox"
    if marker in css:
        css = css[:css.index(marker)].rstrip() + "\n" + BATCH8A_CSS.lstrip()
    else:
        css = css.rstrip() + "\n\n" + BATCH8A_CSS.lstrip()
    CSS_PATH.write_text(css, encoding="utf-8", newline="\n")
    print("[OK] Patched css/app.css (conjugation scrollbox & sentence checkpoint tiles)")


# ---------------------------------------------------------------------------
# 4. PATCH js/app-core.js (VERB CONJUGATION SCROLL + SENTENCE-FIRST CHECKPOINT)
# ---------------------------------------------------------------------------
NEW_CHECKPOINT_V8A = r'''  /* Slow-speech helper (0.75x) compatible with existing VV.tts.speak */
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

    buildSession(sourceCards, sameLangPool) {
      // Round 1: Match-the-Following boards (5 pairs each; covers EVERY qualified card)
      const boards = [];
      if (sourceCards.length >= 2) {
        const shuffledCards = this.shuffle(sourceCards);
        for (let i = 0; i < shuffledCards.length; i += 5) {
          let chunk = shuffledCards.slice(i, i + 5);
          // Avoid a 1-item orphan board by merging into previous board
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

      // Collect clean distractor tokens from pool for Word-Bank sentence formation
      const targetTokenPool = [];
      const enTokenPool = [];
      const poolSample = this.shuffle(sameLangPool).slice(0, 120);
      poolSample.forEach((c) => {
        if (c.word && !String(c.word).includes(' ')) targetTokenPool.push(String(c.word));
        this.tokenizeSentence(c.exampleEn || '').forEach((t) => {
          if (t.length >= 3) enTokenPool.push(t);
        });
      });

      // Round 2 & 3: Pure Sentence Formation (~60%), Target->EN Translation (~20%), In-Sentence Cloze (~20%)
      const qCards = this.shuffle(sourceCards);
      const questions = qCards.map((card, idx) => {
        const exTokens = this.tokenizeSentence(card.example || '');
        const enTokens = this.tokenizeSentence(card.exampleEn || '');
        const mod = idx % 5;
        let qType = 'build_target'; // 0,1,2 -> 60%
        if (mod === 3) qType = 'translate_en';
        else if (mod === 4) qType = 'cloze_context';

        // Route very long sentences (>13 tokens) cleanly to cloze so mobile word-bank stays ergonomic
        if (qType === 'build_target' && (exTokens.length < 3 || exTokens.length > 13)) {
          qType = 'cloze_context';
        }
        if (qType === 'translate_en' && (enTokens.length < 3 || enTokens.length > 13)) {
          qType = (exTokens.length >= 3 && exTokens.length <= 13) ? 'build_target' : 'cloze_context';
        }

        // Try isolating target word for Cloze; if not found cleanly, fall back to build_target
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
            clozeSentence = String(card.example || '').replace(new RegExp(esc), '_______');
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
            qType = exTokens.length >= 2 ? 'build_target' : 'translate_en';
          }
        }

        let bank = [];
        let answerTokens = [];
        if (qType === 'build_target') {
          answerTokens = exTokens.slice();
          const used = new Set(exTokens.map((t) => t.toLowerCase()));
          const extra = [];
          const wantExtra = exTokens.length <= 8 ? 3 : 2;
          for (const dt of this.shuffle(targetTokenPool)) {
            if (extra.length >= wantExtra) break;
            if (!used.has(dt.toLowerCase())) { used.add(dt.toLowerCase()); extra.push(dt); }
          }
          bank = this.shuffle([...exTokens, ...extra]).map((t, bi) => ({ id: bi, text: t }));
        } else if (qType === 'translate_en') {
          answerTokens = enTokens.slice();
          const used = new Set(enTokens.map((t) => t.toLowerCase()));
          const extra = [];
          for (const dt of this.shuffle(enTokenPool)) {
            if (extra.length >= 2) break;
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
          example: card.example || '',
          exampleEn: card.exampleEn || '',
          explanation: card.explanation || card.note || '',
          type: qType,
          bank,
          answerTokens,
          clozeSentence,
          clozeAnswer,
          clozeOptions
        };
      });

      return { boards, questions };
    },

    async start(resumeDraft) {
      if (resumeDraft && resumeDraft.v8a && Array.isArray(resumeDraft.questions) && resumeDraft.questions.length) {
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

      const loaded = await Promise.all(Array.from(decksToLoad).map((k) => { const [l, lv] = k.split(':'); return VV.loadDeck(l, lv); }));
      const cardsByLang = {}; const byId = {};
      loaded.forEach((d) => d.cards.forEach((c) => {
        byId[c.id] = c;
        if (!cardsByLang[c.lang]) cardsByLang[c.lang] = [];
        cardsByLang[c.lang].push(c);
      }));

      const sourceCards = pendingIds.map((id) => byId[id]).filter(Boolean);
      if (!sourceCards.length) return VV.toast('Pending cards could not be loaded.', 'error');

      const lang = sourceCards[0].lang || VV.getLang();
      const built = this.buildSession(sourceCards, cardsByLang[lang] || sourceCards);
      this.cards = sourceCards;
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
        v8a: true,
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

      // DONE PHASE
      if (this.phase === 'done') {
        const allIds = this.questions.map((q) => q.cardId);
        const passedIds = allIds.filter((id) => !this.missedMap[id]);
        const missedIds = allIds.filter((id) => Boolean(this.missedMap[id]));
        const total = allIds.length || 1;
        const pct = Math.round((passedIds.length / total) * 100);
        const sentPct = Math.round((this.sentenceCorrect / total) * 100);
        VV.finalizeCheckpoint(passedIds, missedIds);
        if (VV.sfx) VV.sfx.play(passedIds.length > 0 ? 'mastered' : 'wrong');

        body.innerHTML = `
          <div class="text-center py-4 space-y-4">
            <div class="text-[11px] font-mono uppercase tracking-widest text-amber-500">Sentence Checkpoint Complete</div>
            <div class="font-serif text-4xl font-bold ${pct >= 70 ? 'text-emerald-500' : 'text-amber-500'}">${pct}%</div>
            <div class="grid grid-cols-2 gap-2.5 text-xs max-w-sm mx-auto">
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5">
                <div class="text-slate-400 text-[10px] font-mono">MATCH BOARDS</div>
                <div class="font-bold mt-0.5">${this.boards.length} cleared (${this.matchMistakes} miss${this.matchMistakes === 1 ? '' : 'es'})</div>
              </div>
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 p-2.5">
                <div class="text-slate-400 text-[10px] font-mono">SENTENCES</div>
                <div class="font-bold mt-0.5">${this.sentenceCorrect}/${total} (${sentPct}%)</div>
              </div>
            </div>
            <div class="text-sm font-semibold">
              <span class="text-emerald-500">${passedIds.length} verified → Mastered</span>
              ${missedIds.length ? ` · <span class="text-rose-500">${missedIds.length} missed → 2x Recovery</span>` : ''}
            </div>
            <p class="text-xs text-slate-500 dark:text-slate-400">Mastery unlocks only when a word passes both its Match board and its Sentence question.</p>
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
            <p class="text-xs text-slate-500 dark:text-slate-400">Tap a word on the left (plays audio), then tap its matching meaning on the right.</p>
            <div class="grid grid-cols-2 gap-2.5">
              <div class="space-y-2">${leftHtml}</div>
              <div class="space-y-2">${rightHtml}</div>
            </div>
          </div>`;

        document.querySelectorAll('[data-match-left]').forEach((b) => { b.onclick = () => this.selectMatchLeft(b.dataset.matchLeft); });
        document.querySelectorAll('[data-match-right]').forEach((b) => { b.onclick = () => this.selectMatchRight(b.dataset.matchRight); });
        return;
      }

      // ROUND 2 & 3: SENTENCE FORMATION / TRANSLATION / CLOZE
      const q = this.questions[this.qIndex];
      if (!q) { this.phase = 'done'; return this.render(); }

      const modeLabel = {
        build_target: 'Form the Sentence (Word Bank)',
        translate_en: 'Translate to English',
        cloze_context: 'Complete the Sentence'
      }[q.type] || 'Sentence Practice';

      let promptBlock = '';
      let inputBlock = '';

      if (q.type === 'build_target') {
        const langName = (VV.LANG_META[q.lang] && VV.LANG_META[q.lang].name) || 'Target';
        promptBlock = `
          <div class="rounded-xl bg-slate-50 dark:bg-slate-950/75 border border-slate-200 dark:border-slate-800 p-4 space-y-2">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[10px] font-mono uppercase tracking-wider text-amber-500 font-bold">Translate into ${VV.escapeHtml(langName)}</span>
              <button type="button" id="cp-btn-toggle-type" class="px-2 py-1 rounded-md text-[10px] font-mono border border-slate-300 dark:border-slate-700 hover:border-amber-500">${this.typedMode ? 'Use Word Bank' : 'Type Answer'}</button>
            </div>
            <p class="font-serif text-lg sm:text-xl font-bold leading-snug">${VV.escapeHtml(q.exampleEn)}</p>
            <div class="text-[11px] font-mono text-slate-400">Target focus: <span class="text-indigo-400 font-semibold">${VV.escapeHtml(q.word)}</span> (${VV.escapeHtml(q.pos)})</div>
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
            : '<span class="text-xs text-slate-400 italic py-1.5">Tap words below in order to build the sentence...</span>';

          const bankHtml = q.bank.map((b) => {
            const used = this.chosenTiles.includes(b.id);
            const cls = used
              ? 'opacity-25 pointer-events-none bg-slate-200 dark:bg-slate-800'
              : 'bg-white dark:bg-slate-900 hover:border-amber-500 text-slate-800 dark:text-slate-100';
            return `<button type="button" data-cp-tile="${b.id}" ${this.answered || used ? 'disabled' : ''} class="vv-tile ${cls}">${VV.escapeHtml(b.text)}</button>`;
          }).join('');

          inputBlock = `
            <div class="space-y-3">
              <div class="min-h-[58px] p-2.5 rounded-xl border-2 border-dashed border-slate-300 dark:border-slate-700 bg-slate-50/60 dark:bg-slate-950/50 flex flex-wrap gap-1.5 items-center">${trayHtml}</div>
              <div class="flex flex-wrap gap-1.5">${bankHtml}</div>
            </div>`;
        }
      } else if (q.type === 'translate_en') {
        promptBlock = `
          <div class="rounded-xl bg-slate-50 dark:bg-slate-950/75 border border-slate-200 dark:border-slate-800 p-4 space-y-2.5">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[10px] font-mono uppercase tracking-wider text-indigo-400 font-bold">Translate to English</span>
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
            <div class="min-h-[58px] p-2.5 rounded-xl border-2 border-dashed border-slate-300 dark:border-slate-700 bg-slate-50/60 dark:bg-slate-950/50 flex flex-wrap gap-1.5 items-center">${trayHtml}</div>
            <div class="flex flex-wrap gap-1.5">${bankHtml}</div>
          </div>`;
      } else {
        // cloze_context
        promptBlock = `
          <div class="rounded-xl bg-slate-50 dark:bg-slate-950/75 border border-slate-200 dark:border-slate-800 p-4 space-y-2">
            <span class="text-[10px] font-mono uppercase tracking-wider text-emerald-500 font-bold">Fill in the Blank</span>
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


def patch_app_core():
    core = CORE_PATH.read_text(encoding="utf-8")

    # 1. Inject randomized full verb conjugation scrollbox inside VV.flashcardsApp Meaning segment
    if "conjRandomOrder" not in core:
        core = core.replace(
            "deckSource: 'embedded', mobileControlsOpen: false, _justSwiped: false,",
            "deckSource: 'embedded', mobileControlsOpen: false, _justSwiped: false, conjRandomOrder: true, _conjCacheKey: '', _conjList: [],",
            1,
        )

    # Inject conjugation block builder right before `const meaningBlock = showEnglish`
    conj_builder = r'''        // Full randomized conjugation vertical scroll inside the Meaning segment for ALL verb cards (FR/DE/ES)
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
                  <button type="button" data-conj-speak="${VV.escapeHtml(it.form)}" class="px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-700 hover:border-amber-500 text-[10px]" title="Pronounce">\u25b6</button>
                </div>
              </div>`).join('');
            conjBlockHtml = `
              <div id="fc-conj-box" data-no-flip="1" class="mt-2.5 rounded-xl border border-indigo-500/30 bg-slate-50/90 dark:bg-slate-950/70 overflow-hidden">
                <div class="flex items-center justify-between gap-2 px-2.5 py-1.5 border-b border-slate-200/70 dark:border-slate-800 bg-indigo-500/[0.06]">
                  <span class="text-[10px] font-mono font-bold uppercase tracking-wider text-indigo-500 dark:text-indigo-300">Conjugations (${conjItems.length} · ${this.conjRandomOrder ? 'Randomized' : 'Ordered'})</span>
                  <div class="flex items-center gap-1">
                    <button type="button" id="fc-btn-conj-shuffle" class="px-2 py-0.5 rounded text-[10px] font-semibold border border-indigo-500/35 text-indigo-500 dark:text-indigo-300 hover:bg-indigo-500/15">Shuffle</button>
                    <button type="button" id="fc-btn-conj-mode" class="px-2 py-0.5 rounded text-[10px] font-mono border border-slate-300 dark:border-slate-700 text-slate-500 dark:text-slate-300">${this.conjRandomOrder ? 'Order' : 'Random'}</button>
                  </div>
                </div>
                <div class="vv-conj-scroll">${rows}</div>
              </div>`;
          }
        }

'''
    if "id=\"fc-conj-box\"" not in core:
        target_anchor = "        const meaningBlock = showEnglish"
        if target_anchor not in core:
            raise RuntimeError("Could not locate meaningBlock in js/app-core.js")
        core = core.replace(target_anchor, conj_builder + target_anchor, 1)
        core = core.replace(
            "               ${sensesHtml}\n             </div>`",
            "               ${sensesHtml}\n               ${conjBlockHtml}\n             </div>`",
            1,
        )

    # 2. Protect [data-no-flip] from flipping or swiping the flashcard + wire conj buttons
    core = core.replace(
        "if (!e.target.closest('button')) this.flip();",
        "if (!e.target.closest('button') && !e.target.closest('[data-no-flip]')) this.flip();",
    )
    core = core.replace(
        "if (!e.touches || e.touches.length !== 1) { tracking = false; return; }",
        "if ((e.target && e.target.closest && e.target.closest('[data-no-flip]')) || !e.touches || e.touches.length !== 1) { tracking = false; return; }",
    )
    if "fc-btn-conj-shuffle" not in core[core.find("bindEvents()"):]:
        core = core.replace(
            "bind('fc-btn-checkpoint', () => VV.checkpointApp.start());",
            "bind('fc-btn-checkpoint', () => VV.checkpointApp.start());\n"
            "      bind('fc-btn-conj-shuffle', () => { this._conjCacheKey = ''; this.conjRandomOrder = true; this.render(); });\n"
            "      bind('fc-btn-conj-mode', () => { this._conjCacheKey = ''; this.conjRandomOrder = !this.conjRandomOrder; this.render(); });\n"
            "      document.querySelectorAll('[data-conj-speak]').forEach((b) => { b.onclick = (ev) => { ev.stopPropagation(); if (card) VV.tts.speak(b.dataset.conjSpeak, card.lang); }; });",
            1,
        )

    # 3. Replace VV.checkpointApp with Sentence-First V8A implementation
    cp_pat = re.compile(
        r"(?:  /\* Slow-speech helper[\s\S]*?)?  VV\.checkpointApp = \{[\s\S]*?(?=\n\n  /\* -{10,}\n   \* ALL-CARD EXPLORER)"
    )
    core, n_cp = cp_pat.subn(lambda _m: NEW_CHECKPOINT_V8A, core, count=1)
    if n_cp != 1:
        raise RuntimeError("Could not locate VV.checkpointApp block in js/app-core.js")

    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Upgraded js/app-core.js (Verb Conjugation Scrollbox + Sentence-First Checkpoint)")


def wire_index_and_sw():
    html = INDEX_PATH.read_text(encoding="utf-8")
    tag = f'<script src="/js/verb-conjugator.js?v={CACHE_TAG}"></script>'
    if "verb-conjugator.js" not in html:
        html, n = re.subn(
            r'(<script\s+src="/js/data-verbs\.js(?:\?v=[\w.-]+)?"></script>)',
            lambda m: m.group(1) + "\n  " + tag,
            html,
            count=1,
        )
        if n != 1:
            raise RuntimeError("Could not locate /js/data-verbs.js script tag in index.html")
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_PATH.read_text(encoding="utf-8")
    if "/js/verb-conjugator.js" not in sw:
        sw = sw.replace(
            "'/js/data-verbs.js",
            f"'/js/verb-conjugator.js?v={CACHE_TAG}',\n  '/js/data-verbs.js",
            1,
        )
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Wired js/verb-conjugator.js into index.html & bumped sw.js to verbavia-{CACHE_TAG}")


E2E_8A_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 8A QA FAILED: ' + m); };
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;

const rendered = {};
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: (id) => ({
    set innerHTML(v) { rendered[id] = v; },
    get innerHTML() { return rendered[id] || ''; },
    classList: { toggle: () => {}, add: () => {}, remove: () => {} }
  })
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/data-vocab.js');
require('C:/VerbaVia/js/data-verbs.js');
require('C:/VerbaVia/js/verb-conjugator.js');
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;

// 1. Verb Conjugator checks across FR (96), DE (78), ES (96)
const frEtre = VV.verbConjugator.getAllForms('fr', 'être');
assert(frEtre.length === 96, 'FR être expected 96 forms, got ' + frEtre.length);
const frSet = new Set(frEtre.map(x => x.form));
assert(frSet.has('je suis') && frSet.has("j'étais") && frSet.has('que vous soyez') && frSet.has("j'ai été"), 'FR être missing core forms');

const frParler = VV.verbConjugator.getAllForms('fr', 'parler');
assert(frParler.length === 96 && frParler.some(x => x.form === "j'ai parlé"), 'FR regular parler failed');

const deSein = VV.verbConjugator.getAllForms('de', 'sein');
assert(deSein.length === 78, 'DE sein expected 78 forms, got ' + deSein.length);
assert(deSein.some(x => x.form === 'ich bin') && deSein.some(x => x.form === 'ich wäre') && deSein.some(x => x.form === 'ich bin gewesen'), 'DE sein missing core forms');

const esSer = VV.verbConjugator.getAllForms('es', 'ser');
assert(esSer.length === 96, 'ES ser expected 96 forms, got ' + esSer.length);
assert(esSer.some(x => x.form === 'yo soy') && esSer.some(x => x.form === 'yo fui') && esSer.some(x => x.form === 'yo he sido'), 'ES ser missing core forms');

// 2. Verb flashcard back renders randomized conjugation vertical scroll inside Meaning segment
VV.flashcardsApp.queue = [{
  id: 'fr-a1-0050', lang: 'fr', level: 'A1', word: 'être', pos: 'verb', gender: 'verb', article: '',
  ipa: '/ɛtʁ/', meaning: 'to be', senses: ['to exist'],
  example: 'Vous devez être plus clairs.', exampleEn: 'You must be clearer.', explanation: 'Core irregular verb.'
}];
VV.flashcardsApp.index = 0;
VV.flashcardsApp.totalDeckCards = 800;
VV.flashcardsApp.flipped = true;
VV.flashcardsApp.render();
const fcHtml = rendered['view-flashcards'] || '';
assert(fcHtml.includes('id="fc-conj-box"') && fcHtml.includes('data-no-flip="1"'), 'Missing touch-safe conjugation scrollbox on verb card');
assert(fcHtml.includes('Conjugations (96') && fcHtml.includes('Randomized'), 'Missing 96 randomized conjugations header');

// Non-verb card must NOT show conjugation scrollbox
VV.flashcardsApp.queue = [{
  id: 'fr-a1-0001', lang: 'fr', level: 'A1', word: 'maison', pos: 'noun', gender: 'f', article: 'la',
  meaning: 'house', example: 'La maison est grande.', exampleEn: 'The house is big.', explanation: 'Feminine noun.'
}];
VV.flashcardsApp.render();
assert(!(rendered['view-flashcards'] || '').includes('id="fc-conj-box"'), 'Non-verb card should not render conjugation box');

// 3. Sentence-First Checkpoint session builder & grading test (10 cards -> 2 Match boards + 10 Sentence Qs)
const mockCards = Array.from({ length: 10 }, (_, i) => ({
  id: `fr-a1-00${10 + i}`, lang: 'fr', level: 'A1', word: `mot${i}`, pos: 'noun', article: 'le',
  meaning: `meaning ${i}`,
  example: `J'ai vu le mot${i} dans le jardin aujourd'hui.`,
  exampleEn: `I saw word${i} in the garden today.`,
  explanation: `Grammar note ${i}.`
}));
const built = VV.checkpointApp.buildSession(mockCards, mockCards);
assert(built.boards.length === 2, '10 cards should create 2 Match boards of 5 pairs, got ' + built.boards.length);
assert(built.questions.length === 10, 'Expected 10 sentence questions, got ' + built.questions.length);
const types = new Set(built.questions.map(q => q.type));
assert(types.has('build_target') && types.has('translate_en') && types.has('cloze_context'), 'Missing one of the 3 sentence question types: ' + [...types]);

// Verify tokenizer & normalization for French contractions
const normA = VV.checkpointApp.normalizeCompare("J'ai vu le mot0 dans le jardin aujourd'hui.");
const normB = VV.checkpointApp.normalizeCompare("j'ai vu le mot0 dans le jardin aujourd'hui");
assert(normA === normB && normA.includes("j'ai"), 'Sentence normalization failed: ' + normA);

console.log('[PASS] Batch 8A QA PASSED: FR(96)/DE(78)/ES(96) conjugator, verb card scrollbox & Sentence-First Checkpoint verified!');
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/verb-conjugator.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_8A_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 8A E2E failed:\n{ut.stderr}")


def main():
    t0 = time.time()
    deck_verbs = collect_deck_verbs()
    print(f"Found verb cards in decks: FR={len(deck_verbs['fr']):,} | DE={len(deck_verbs['de']):,} | ES={len(deck_verbs['es']):,}")
    mined = mine_irregulars(deck_verbs)
    write_verb_conjugator(mined)
    patch_css()
    patch_app_core()
    wire_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 8A COMPLETE ({time.time() - t0:.1f}s) — READY TO DEPLOY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()