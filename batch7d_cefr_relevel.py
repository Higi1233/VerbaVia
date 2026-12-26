#!/usr/bin/env python3
r"""
VerbaVia Batch 7D: Progress-Safe CEFR Re-Leveling + Automatic Local/Cloud ID Migration
- Demotes clear A1/A2 intruders (non-essential multi-word/hyphenated phrases, rare/literary
  leaks like 'que de', 'sur-ensemble', 'Über-Ich', 'Hast', 'he', and low-Zipf single words)
  to B2/C1/C2.
- Promotes highest-Zipf everyday single words from B1 into freed A1/A2 slots.
- Protects all 144 hand-crafted starter cards (0001..0008 per level) & exact deck sizes.
- Generates js/id-migration-v7d.js to automatically remap localStorage & Supabase SRS IDs.
"""
import json
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from wordfreq import zipf_frequency

ROOT = Path(r"C:\VerbaVia")
DECKS_DIR = ROOT / "decks"
CACHE_DIR = ROOT / "_cache"
VOCAB_JS = ROOT / "js" / "data-vocab.js"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
MIGRATION_JS = ROOT / "js" / "id-migration-v7d.js"
CACHE_TAG = "20261226b7d"

LEVELS = ("a1", "a2", "b1", "b2", "c1", "c2")
EXPECTED_COUNTS = {"a1": 800, "a2": 900, "b1": 1600, "b2": 2400, "c1": 4600, "c2": 6700}

# Genuine A1/A2 everyday multi-word expressions that SHOULD stay in A1/A2
ESSENTIAL_A1A2_PHRASES = {
    "fr": {
        "parce que", "il y a", "beaucoup de", "un peu", "tout le monde", "bien s\u00fbr",
        "au revoir", "s'il vous pla\u00eet", "s'il te pla\u00eet", "\u00e0 la", "pas de",
        "d'accord", "tout de suite", "en train de", "peut-\u00eatre", "peut \u00eatre",
        "\u00e0 bient\u00f4t", "\u00e0 demain", "tout \u00e0 fait", "en fait", "au moins",
        "en plus", "par exemple", "bien entendu", "de rien", "bonne nuit", "bonjour",
    },
    "de": {
        "es gibt", "noch nicht", "nicht mehr", "zum Beispiel", "auf Wiedersehen",
        "guten Morgen", "guten Tag", "gute Nacht", "was f\u00fcr", "bis bald",
        "auf jeden Fall", "zu Hause", "nach Hause", "vor allem", "zur Zeit",
        "ab und zu", "immer noch", "schon gut", "gar nicht", "zu haben",
    },
    "es": {
        "por favor", "por qu\u00e9", "sin embargo", "para que", "de nuevo", "a veces",
        "por ejemplo", "en realidad", "al menos", "a la", "primera vez",
        "buenos d\u00edas", "buenas tardes", "buenas noches", "hasta luego",
        "por supuesto", "otra vez", "de repente", "en seguida", "as\u00ed que",
        "cada vez", "todav\u00eda no", "ya no", "de nada",
    },
}

# Known case/inflection/literary frequency leaks in A1/A2 that belong in B2/C1
FORCE_DEMOTE_WORDS = {
    "fr": {"que de", "de un", "\u00e0 les", "tous deux", "par trop", "sur-ensemble"},
    "de": {"\u00dcber-Ich", "Hast", "als dass", "wenn nicht"},
    "es": {"he", "cual", "no bien", "de que", "el que", "una de", "que su", "as\u00ed mismo"},
}


def load_starter_ids() -> set:
    raw = subprocess.check_output(
        [
            "node", "-e",
            "global.window={}; require(process.argv[1]); console.log(JSON.stringify(window.VV.EMBEDDED_DECKS||{}));",
            str(VOCAB_JS),
        ],
        text=True,
        encoding="utf-8",
    )
    emb = json.loads(raw)
    out = set()
    for lang, levels in emb.items():
        for lvl, cards in (levels or {}).items():
            for idx in range(1, len(cards) + 1):
                out.add(f"{lang}-{lvl.lower()}-{idx:04d}")
    return out


def load_rare_ids_from_7a() -> set:
    p = CACHE_DIR / "batch7a_content_audit.json"
    if not p.exists():
        return set()
    data = json.loads(p.read_text(encoding="utf-8"))
    rare_ids = set()
    for lang, info in (data.get("languages") or {}).items():
        for item in (info.get("flagged") or {}).get("rare_sense_in_a1_b2") or []:
            if item.get("lvl") in ("a1", "a2"):
                rare_ids.add(item["id"])
    return rare_ids


def is_a1a2_intruder(lang: str, lvl: str, card: dict, starter_ids: set, rare_ids: set) -> bool:
    cid = str(card.get("id") or "")
    if cid in starter_ids:
        return False

    w = str(card.get("word") or "").strip()
    wl = w.lower()
    pos = str(card.get("pos") or "").strip().lower()

    if w in FORCE_DEMOTE_WORDS.get(lang, set()) or wl in FORCE_DEMOTE_WORDS.get(lang, set()):
        return True

    if cid in rare_ids:
        return True

    # Non-essential multi-word phrases in A1/A2
    if " " in wl:
        if wl not in ESSENTIAL_A1A2_PHRASES.get(lang, set()):
            return True
        return False

    # Hyphenated technical/compound words with low frequency
    if "-" in wl:
        zf = zipf_frequency(wl, lang)
        if zf < 3.9:
            return True

    # Low-frequency single words in A1/A2
    zf = zipf_frequency(wl, lang)
    if lvl == "a1" and zf < 3.9:
        return True
    if lvl == "a2" and zf < 3.4:
        return True

    # Rare preposition/pronoun/conjunction artifacts
    if pos == "prep" and wl == "veces":
        return True

    return False


def promotion_score(lang: str, card: dict, starter_ids: set, rare_ids: set):
    """Returns Zipf score if card is a clean, everyday single word eligible for A1/A2 promotion; else None."""
    cid = str(card.get("id") or "")
    if cid in starter_ids or cid in rare_ids:
        return None
    w = str(card.get("word") or "").strip()
    wl = w.lower()
    if " " in wl or "-" in wl or len(wl) < 2:
        return None
    if w in FORCE_DEMOTE_WORDS.get(lang, set()) or wl in FORCE_DEMOTE_WORDS.get(lang, set()):
        return None
    pos = str(card.get("pos") or "").strip().lower()
    if pos not in ("noun", "verb", "adj", "adv", "prep", "conj", "pron", "det", "num", "intj"):
        return None
    zf = zipf_frequency(wl, lang)
    if zf < 4.0:
        return None
    return zf


def relevel_language(lang: str, starter_ids: set, rare_ids: set):
    decks = {}
    orig_word_bag = Counter()
    for lvl in LEVELS:
        fp = DECKS_DIR / lang / f"{lvl}.json"
        cards = json.loads(fp.read_text(encoding="utf-8"))
        decks[lvl] = cards
        for c in cards:
            orig_word_bag[(c["word"], c.get("pos", ""))] += 1

    # Tag every card with its original ID so we can build an exact old_id -> new_id map
    for lvl in LEVELS:
        for c in decks[lvl]:
            c["_orig_id"] = c["id"]

    # 1. Identify intruders in A1 and A2
    a1_keep, a1_demote = [], []
    for c in decks["a1"]:
        if is_a1a2_intruder(lang, "a1", c, starter_ids, rare_ids):
            a1_demote.append(c)
        else:
            a1_keep.append(c)

    a2_keep, a2_demote = [], []
    for c in decks["a2"]:
        if is_a1a2_intruder(lang, "a2", c, starter_ids, rare_ids):
            a2_demote.append(c)
        else:
            a2_keep.append(c)

    demoted = a1_demote + a2_demote
    need_a1 = EXPECTED_COUNTS["a1"] - len(a1_keep)
    need_a2 = EXPECTED_COUNTS["a2"] - len(a2_keep)
    total_need = need_a1 + need_a2

    # 2. Pick top-Zipf everyday single words from B1 (and B2 if needed) to fill freed A1/A2 slots
    candidates = []
    for src_lvl in ("b1", "b2"):
        for idx, c in enumerate(decks[src_lvl]):
            sc = promotion_score(lang, c, starter_ids, rare_ids)
            if sc is not None:
                candidates.append((sc, src_lvl, idx, c))

    candidates.sort(key=lambda x: (-x[0], 0 if x[1] == "b1" else 1, x[2]))
    chosen = candidates[:total_need]
    if len(chosen) < total_need:
        raise RuntimeError(f"Not enough promotion candidates for {lang}: need {total_need}, got {len(chosen)}")

    chosen_orig_ids = {x[3]["_orig_id"] for x in chosen}
    promoted_for_a1 = [x[3] for x in chosen[:need_a1]]
    promoted_for_a2 = [x[3] for x in chosen[need_a1:total_need]]

    # 3. Rebuild B1 and B2: remove promoted cards, insert demoted A1/A2 intruders into B2 (or B1 if B1 lost cards)
    b1_rem = [c for c in decks["b1"] if c["_orig_id"] not in chosen_orig_ids]
    b2_rem = [c for c in decks["b2"] if c["_orig_id"] not in chosen_orig_ids]

    # Put demoted intruders into B2, and move highest-Zipf B2 cards into B1 to restore exact B1=1600, B2=2400
    b2_pool = b2_rem + demoted
    need_b1 = EXPECTED_COUNTS["b1"] - len(b1_rem)
    if need_b1 > 0:
        # Sort non-starter B2 cards by Zipf descending so B1 gets the most useful words
        b2_starters = [c for c in b2_pool if c["_orig_id"] in starter_ids]
        b2_non = [c for c in b2_pool if c["_orig_id"] not in starter_ids]
        b2_non.sort(key=lambda c: -zipf_frequency(str(c["word"]).lower(), lang))
        move_to_b1 = b2_non[:need_b1]
        b2_final = b2_starters + b2_non[need_b1:]
        b1_final = b1_rem + move_to_b1
    else:
        b1_final = b1_rem
        b2_final = b2_pool

    new_decks = {
        "a1": a1_keep + promoted_for_a1,
        "a2": a2_keep + promoted_for_a2,
        "b1": b1_final,
        "b2": b2_final,
        "c1": decks["c1"],
        "c2": decks["c2"],
    }

    # 4. Reassign canonical IDs while keeping starter cards in their exact 0001..0008 indices
    id_map = {}
    after_word_bag = Counter()

    for lvl in LEVELS:
        cards = new_decks[lvl]
        if len(cards) != EXPECTED_COUNTS[lvl]:
            raise RuntimeError(f"Level count mismatch for {lang}/{lvl}: {len(cards)} != {EXPECTED_COUNTS[lvl]}")

        # Keep starter cards at their original 1-based positions at the top of each deck
        starters_in_lvl = [c for c in cards if c["_orig_id"] in starter_ids]
        others_in_lvl = [c for c in cards if c["_orig_id"] not in starter_ids]
        starters_in_lvl.sort(key=lambda c: c["_orig_id"])
        ordered = starters_in_lvl + others_in_lvl

        for idx, c in enumerate(ordered, start=1):
            old_id = c.pop("_orig_id")
            new_id = f"{lang}-{lvl}-{idx:04d}"
            c["id"] = new_id
            c["level"] = lvl.upper()
            if old_id != new_id:
                id_map[old_id] = new_id
            after_word_bag[(c["word"], c.get("pos", ""))] += 1

        fp = DECKS_DIR / lang / f"{lvl}.json"
        fp.write_text(json.dumps(ordered, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    if orig_word_bag != after_word_bag:
        raise RuntimeError(f"WORD LOSS/DUPLICATION ERROR in {lang}!")

    return {
        "a1_demoted": len(a1_demote),
        "a2_demoted": len(a2_demote),
        "total_remapped": len(id_map),
        "sample_demoted": [f"{c['word']} ({c['pos']})" for c in demoted[:6]],
        "sample_promoted": [f"{c['word']} ({c['pos']})" for c in promoted_for_a1[:6]],
    }, id_map


def write_migration_js(full_id_map: dict):
    map_json = json.dumps(full_id_map, ensure_ascii=False, separators=(",", ":"))
    js_code = f"""/* VerbaVia Batch 7D: Automatic Progress-Safe CEFR ID Migration (Local + Cloud) */
(function () {{
  const VV = window.VV;
  if (!VV) return;

  const MAP = {map_json};
  VV.ID_MIGRATION_V7D = MAP;

  function remapSrsObject(srsObj) {{
    if (!srsObj || typeof srsObj !== 'object') return {{ srs: srsObj || {{}}, moved: 0 }};
    const next = {{}};
    let moved = 0;
    const rank = {{ mastered: 4, pending: 3, recovery: 2, learning: 1, new: 0 }};

    Object.entries(srsObj).forEach(([oldId, rec]) => {{
      const targetId = MAP[oldId] || oldId;
      if (targetId !== oldId) moved += 1;
      const existing = next[targetId];
      if (!existing) {{
        next[targetId] = rec;
      }} else {{
        const rNew = rank[(rec && rec.status) || 'new'] || 0;
        const rOld = rank[(existing && existing.status) || 'new'] || 0;
        next[targetId] = rNew >= rOld ? rec : existing;
      }}
    }});
    return {{ srs: next, moved }};
  }}

  VV.applyV7dMigration = function (stateObj) {{
    if (!stateObj || typeof stateObj !== 'object') return 0;
    if (!stateObj.migrations || typeof stateObj.migrations !== 'object') stateObj.migrations = {{}};
    if (stateObj.migrations.v7d) return 0;

    const res = remapSrsObject(stateObj.srs);
    stateObj.srs = res.srs;
    stateObj.migrations.v7d = true;
    return res.moved;
  }};

  // 1. Migrate current local state immediately on boot (once)
  if (VV.state) {{
    const moved = VV.applyV7dMigration(VV.state);
    if (moved > 0 && typeof VV.saveState === 'function') {{
      VV.saveState(true);
    }}
  }}

  // 2. Ensure incoming unmigrated cloud payloads are migrated after pull/sync
  if (VV.sync && !VV.sync._v7dMigHooked) {{
    VV.sync._v7dMigHooked = true;
    ['syncNow', 'forcePullFromCloud'].forEach((fnName) => {{
      if (typeof VV.sync[fnName] === 'function') {{
        const orig = VV.sync[fnName].bind(VV.sync);
        VV.sync[fnName] = async function () {{
          const out = await orig.apply(VV.sync, arguments);
          if (VV.state) {{
            const moved = VV.applyV7dMigration(VV.state);
            if (moved > 0 && typeof VV.saveState === 'function') {{
              VV.saveState(true);
            }}
          }}
          return out;
        }};
      }}
    }});
  }}
}})();
"""
    MIGRATION_JS.write_text(js_code, encoding="utf-8", newline="\n")
    print(f"[OK] Wrote {MIGRATION_JS.name} ({len(full_id_map):,} remapped IDs, {MIGRATION_JS.stat().st_size / 1024:.1f} KB)")


def wire_index_and_sw():
    html = INDEX_PATH.read_text(encoding="utf-8")
    tag = f'<script src="/js/id-migration-v7d.js?v={CACHE_TAG}"></script>'

    if "id-migration-v7d.js" not in html:
        # Inject right after js/state.js
        html, n = re.subn(
            r'(<script\s+src="/js/state\.js(?:\?v=[\w.-]+)?"></script>)',
            lambda m: m.group(1) + "\n  " + tag,
            html,
            count=1,
        )
        if n != 1:
            raise RuntimeError("Could not locate /js/state.js script tag in index.html")

    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_PATH.read_text(encoding="utf-8")
    if "/js/id-migration-v7d.js" not in sw:
        sw = sw.replace(
            "'/js/state.js",
            f"'/js/id-migration-v7d.js?v={CACHE_TAG}',\n  '/js/state.js",
            1,
        )
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Wired id-migration-v7d.js into index.html & bumped sw.js to verbavia-{CACHE_TAG}")


MIGRATION_TEST_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('MIGRATION TEST FAILED: ' + m); };
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.document = { readyState: 'loading', title: '', visibilityState: 'visible', documentElement: { classList: { toggle: () => {} } }, addEventListener: () => {}, querySelector: () => null, querySelectorAll: () => [], getElementById: () => null };
global.window = global;

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/id-migration-v7d.js');
const VV = global.VV;

const entries = Object.entries(VV.ID_MIGRATION_V7D || {});
assert(entries.length > 0, 'Migration map is empty');
const [sampleOld, sampleNew] = entries[0];

// Simulate unmigrated user state with a mastered card on sampleOld + a starter card fr-a1-0001
const testState = {
  srs: {
    [sampleOld]: { status: 'mastered', goodCount: 3, reps: 4 },
    'fr-a1-0001': { status: 'mastered', goodCount: 3, reps: 4 }
  }
};
const moved1 = VV.applyV7dMigration(testState);
assert(moved1 === 1, 'Expected 1 moved card, got ' + moved1);
assert(testState.srs[sampleNew] && testState.srs[sampleNew].status === 'mastered', 'Mastered card did not move to new ID');
assert(testState.srs['fr-a1-0001'] && testState.srs['fr-a1-0001'].status === 'mastered', 'Starter card should stay at fr-a1-0001');
assert(testState.migrations && testState.migrations.v7d === true, 'Migration flag not set');

// Running a second time must be a no-op (never double-migrate)
const moved2 = VV.applyV7dMigration(testState);
assert(moved2 === 0, 'Second migration run should be a no-op');

console.log(`[PASS] Batch 7D ID migration unit test PASSED (${entries.length} remapped IDs, 0 double-migration risk)!`);
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/id-migration-v7d.js", "js/app-core.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", MIGRATION_TEST_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Migration test failed:\n{ut.stderr}")


def main():
    t0 = time.time()
    starter_ids = load_starter_ids()
    rare_ids = load_rare_ids_from_7a()
    full_id_map = {}

    for lang in ("fr", "de", "es"):
        info, id_map = relevel_language(lang, starter_ids, rare_ids)
        full_id_map.update(id_map)
        print(
            f"  [{lang.upper()} DONE] A1 demoted={info['a1_demoted']} | A2 demoted={info['a2_demoted']} | "
            f"IDs remapped={info['total_remapped']:,}"
        )
        print(f"    Demoted  : {', '.join(info['sample_demoted'])}")
        print(f"    Promoted : {', '.join(info['sample_promoted'])}")

    write_migration_js(full_id_map)
    wire_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 7D COMPLETE — PROGRESS-SAFE CEFR RE-LEVELING VERIFIED ({time.time() - t0:.1f}s) ===")


if __name__ == "__main__":
    main()