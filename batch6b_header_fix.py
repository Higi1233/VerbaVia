#!/usr/bin/env python3
r"""
VerbaVia Batch 6B: Fix mobile top-header overlap, duplicate <nav>, SFX wrapping & hero pill.
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
INDEX_PATH = ROOT / "index.html"
CSS_PATH = ROOT / "css" / "app.css"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261226m2"


def patch_index():
    html = INDEX_PATH.read_text(encoding="utf-8")

    # 1. Hide every <nav> inside <header> on mobile (<640px) while leaving #vv-mobile-dock visible
    def fix_header(m):
        hdr = m.group(0)

        def fix_nav(nm):
            attrs = nm.group(1)
            cls_m = re.search(r'class="([^"]*)"', attrs)
            if not cls_m:
                return f'<nav class="hidden sm:flex items-center gap-1"{attrs}>'
            cls = cls_m.group(1)
            cls = re.sub(r"\b(?:sm|md|lg|xl|2xl):block\b", "sm:flex", cls)
            if "hidden" not in cls.split():
                cls = "hidden sm:flex " + cls
            cls = re.sub(r"\s+", " ", cls).strip()
            new_attrs = re.sub(r'class="[^"]*"', f'class="{cls}"', attrs, count=1)
            return f"<nav{new_attrs}>"

        hdr = re.sub(r"<nav\b([^>]*)>", fix_nav, hdr)
        return hdr

    html, n_hdr = re.subn(r"<header\b[\s\S]*?</header>", fix_header, html, count=1)
    if n_hdr != 1:
        raise RuntimeError("Could not locate <header> in index.html")

    # 2. Prevent SFX button from wrapping into two lines
    html = re.sub(
        r'(<button[^>]*id="[^"]*sfx[^"]*"[^>]*class=")([^"]*)(")',
        lambda m: m.group(1) + m.group(2) + (" whitespace-nowrap shrink-0" if "whitespace-nowrap" not in m.group(2) else "") + m.group(3),
        html,
        flags=re.I,
    )

    # 3. Bump ?v= tags
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")
    print("[OK] Patched index.html (hidden header <nav> on <640px, single-line SFX, cache tag)")


PATCH_6B_CSS = """
/* === BATCH 6B: Mobile Header & Pill Defenses === */
@media (max-width: 639px) {
  header nav:not(#vv-mobile-dock) {
    display: none !important;
  }
  header button, header a {
    white-space: nowrap;
    flex-shrink: 0;
  }
  header > div:first-child {
    flex-wrap: nowrap !important;
    overflow-x: auto !important;
    scrollbar-width: none;
  }
  header > div:first-child::-webkit-scrollbar {
    display: none;
  }
  .vv-hero-pill, [class*="Sanctuary"] {
    max-width: 100%;
    white-space: normal !important;
    text-align: center;
  }
}
"""


def patch_css():
    css = CSS_PATH.read_text(encoding="utf-8")
    marker = "/* === BATCH 6B: Mobile Header & Pill Defenses === */"
    if marker in css:
        css = css[:css.index(marker)].rstrip() + "\n" + PATCH_6B_CSS.lstrip()
    else:
        css = css.rstrip() + "\n\n" + PATCH_6B_CSS.lstrip()
    CSS_PATH.write_text(css, encoding="utf-8", newline="\n")
    print("[OK] Patched css/app.css")


def bump_sw():
    sw = SW_PATH.read_text(encoding="utf-8")
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Bumped sw.js to verbavia-{CACHE_TAG}")


def main():
    patch_index()
    patch_css()
    bump_sw()
    for rel in ("sw.js", "js/state.js", "js/app-core.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax error in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")


if __name__ == "__main__":
    main()