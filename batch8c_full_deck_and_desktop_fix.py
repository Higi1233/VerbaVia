#!/usr/bin/env python3
r"""
VerbaVia Patch: Full-Deck Flashcards (Zero Batch Slicing) + Desktop Responsive Visibility Fix
- Loads all cards in each CEFR deck in one queue (A1=800, A2=900, B1=1600, B2=2400, C1=4600, C2=6700)
  across FR, DE, and ES with no batchSize cap.
- Removes Batch selector UI and updates deck/shuffle/completion messaging.
- Fixes bare `.hidden { display: none !important; }` collision so desktop nav, filters, toggles,
  tables, and header clearance render cleanly without affecting mobile bottom dock.
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
CORE_PATH = ROOT / "js" / "app-core.js"
CSS_PATH = ROOT / "css" / "app.css"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261227b8c"


def patch_app_core():
    core = CORE_PATH.read_text(encoding="utf-8")

    # 1. Remove batchSize slicing in VV.flashcardsApp.open() so all cards in the deck stay in one queue
    slice_pat = re.compile(
        r"      const batchSize = Number\(VV\.state\.prefs\.batchSize \|\| 20\);\s*"
        r"if \(focusCardId\) \{[\s\S]*?\} else if \(batchSize > 0 && list\.length > batchSize\) \{\s*"
        r"list = list\.slice\(0, batchSize\);\s*\}",
    )
    core, n1 = slice_pat.subn(
        "      // Full deck mode: load all matching cards in this CEFR level with no batch slicing",
        core,
        count=1,
    )
    if n1 == 0 and "Full deck mode:" not in core:
        raise RuntimeError("Could not locate batchSize slicing block in js/app-core.js")

    # 2. Remove the Batch dropdown UI from the flashcard toolbar
    batch_ui_pat = re.compile(
        r'\s*<div class="(?:sm:)?ml-auto flex items-center gap-1\.5">\s*'
        r'<span class="text-slate-400">Batch:</span>[\s\S]*?</div>',
    )
    core, _ = batch_ui_pat.subn("", core, count=1)

    # 3. Remove unused fc-batch-size event binding
    core = re.sub(
        r"\s*const batchSel = document\.getElementById\('fc-batch-size'\);\s*"
        r"if \(batchSel\) batchSel\.onchange = \(\) => \{[^\n]+\};",
        "",
        core,
    )

    # 4. Update counter & toast wording from "batch" to full deck
    core = core.replace(
        "${this.index + 1}/${this.queue.length} <span class=\"hidden sm:inline\">· Deck ${this.totalDeckCards.toLocaleString()}</span>",
        "${(this.index + 1).toLocaleString()}/${this.queue.length.toLocaleString()}${this.queue.length !== this.totalDeckCards ? ` <span class=\"hidden sm:inline\">· ${this.totalDeckCards.toLocaleString()} total</span>` : ''}",
    )
    core = core.replace("Current batch shuffled.", "Full deck shuffled.")
    core = core.replace("Batch complete! Loading next due batch...", "All due cards complete! Refreshing deck...")

    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Removed flashcard batching in js/app-core.js (full A1-C2 decks in one queue)")


DESKTOP_FIX_CSS = """
/* === BATCH 8C: Desktop Responsive Visibility & Header Clearance === */
@media (min-width: 640px) {
  .sm\\:block { display: block !important; }
  .sm\\:flex { display: flex !important; }
  .sm\\:inline { display: inline !important; }
  .sm\\:inline-block { display: inline-block !important; }
  .sm\\:grid { display: grid !important; }
  .sm\\:hidden { display: none !important; }
  header nav:not(#vv-mobile-dock) {
    display: flex !important;
  }
}
main {
  scroll-margin-top: 7rem;
}
"""


def fix_hidden_important_rules():
    # Scope any bare `.hidden { display: none !important; }` in css/app.css or index.html
    bare_hidden_pat = re.compile(r"(^|[\s}])\.hidden\s*\{\s*display\s*:\s*none\s*!important\s*;\s*\}", re.M)

    css = CSS_PATH.read_text(encoding="utf-8")
    css, n_css = bare_hidden_pat.subn(
        r'\1.view-section.hidden, [id^="modal-"].hidden { display: none !important; }',
        css,
    )
    marker = "/* === BATCH 8C: Desktop Responsive Visibility"
    if marker in css:
        css = css[:css.index(marker)].rstrip() + "\n" + DESKTOP_FIX_CSS.lstrip()
    else:
        css = css.rstrip() + "\n\n" + DESKTOP_FIX_CSS.lstrip()
    CSS_PATH.write_text(css, encoding="utf-8", newline="\n")

    html = INDEX_PATH.read_text(encoding="utf-8")
    html, n_html = bare_hidden_pat.subn(
        r'\1.view-section.hidden, [id^="modal-"].hidden { display: none !important; }',
        html,
    )
    # Give <main> breathing room below sticky header + marquee ticker if it had tight top padding
    html = re.sub(
        r'(<main\b[^>]*class="[^"]*)\bpy-4\b',
        r'\1pt-6 pb-8',
        html,
        count=1,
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

    print(
        f"[OK] Fixed desktop .hidden overrides (css={n_css}, html={n_html}), added sm:* guards & bumped cache to verbavia-{CACHE_TAG}"
    )


E2E_TEST_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('FULL-DECK QA FAILED: ' + m); };
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;

const rendered = {};
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  body: { contains: () => true },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: (id) => ({
    set innerHTML(v) { rendered[id] = v; },
    get innerHTML() { return rendered[id] || ''; },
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

// Mock loadDeck returning full 800-card A1 and 6,700-card C2 decks
const makeDeck = (lang, lvl, n) => ({
  source: 'json',
  cards: Array.from({ length: n }, (_, i) => ({
    id: `${lang}-${lvl.toLowerCase()}-${String(i + 1).padStart(4, '0')}`,
    lang, level: lvl, word: `mot${i + 1}`, pos: 'noun', gender: 'm', article: 'le',
    meaning: `word ${i + 1}`, example: `Voici le mot${i + 1} ici.`, exampleEn: `Here is word ${i + 1}.`, explanation: 'Note.'
  }))
});

(async () => {
  // 1. Even if old localStorage prefs still had batchSize: 20 or 100, A1 loads all 800 cards
  VV.state.prefs.batchSize = 100;
  VV.loadDeck = async () => makeDeck('fr', 'A1', 800);
  VV.flashcardsApp.filter = 'due';
  await VV.flashcardsApp.open();
  assert(VV.flashcardsApp.queue.length === 800, 'Expected all 800 A1 cards in queue, got ' + VV.flashcardsApp.queue.length);
  const htmlA1 = rendered['view-flashcards'] || '';
  assert(htmlA1.includes('1/800'), 'Expected 1/800 counter on A1 card');
  assert(!htmlA1.includes('fc-batch-size'), 'Batch size dropdown should be removed');

  // 2. focusCardId jumps to exact card #512 inside all 800 cards without slicing
  await VV.flashcardsApp.open('fr-a1-0512');
  assert(VV.flashcardsApp.queue.length === 800 && VV.flashcardsApp.index === 511, 'focusCardId failed in full-deck mode');

  // 3. C2 deck loads all 6,700 cards in one queue
  VV.loadDeck = async () => makeDeck('de', 'C2', 6700);
  VV.flashcardsApp.filter = 'due';
  await VV.flashcardsApp.open();
  assert(VV.flashcardsApp.queue.length === 6700, 'Expected all 6,700 C2 cards in queue, got ' + VV.flashcardsApp.queue.length);

  console.log('[PASS] Full-Deck QA PASSED: A1=800, focusCardId=#512/800, C2=6,700 (0 batch slicing)!');
  process.exit(0);
})().catch((e) => { console.error(e); process.exit(1); });
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_TEST_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Full-deck E2E failed:\n{ut.stderr}")


def main():
    patch_app_core()
    fix_hidden_important_rules()
    verify_all()
    print(f"\n=== FULL-DECK & DESKTOP FIX VERIFIED ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()