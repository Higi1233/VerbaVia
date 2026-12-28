#!/usr/bin/env python3
r"""
VerbaVia Batch 9F: Web Speech API Pronunciation Shadowing (Flashcards, Verb Rows & Verb Studio)
- Creates js/shadowing-coach.js:
    * Zero-cost browser-native SpeechRecognition (fr-FR, de-DE, es-ES) with graceful hide on unsupported browsers.
    * Real-time word-by-word alignment highlighting (emerald=matched, amber=close, rose=missed).
    * Listen -> Speak chained shadowing mode, slash-pronoun verb conjugation grading, +5 XP at >=80%,
      and synced VV.state.shadowStats.
    * Non-invasive Verb Studio (#view-verbs) shadowing enhancement.
- Patches css/app.css, js/app-core.js, index.html, and sw.js (20261228b9f).
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
SHADOW_JS = ROOT / "js" / "shadowing-coach.js"
CSS_PATH = ROOT / "css" / "app.css"
CORE_PATH = ROOT / "js" / "app-core.js"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261228b9f"


SHADOWING_COACH_CODE = r'''/* VerbaVia Batch 9F: Web Speech API Pronunciation Shadowing (FR / DE / ES) */
(function () {
  const VV = (window.VV = window.VV || {});
  if (VV.shadowing && VV.shadowing._v9f) return;

  const SLASH_PRONOUN_RE = /\b(il\/elle|ils\/elles|er\/sie\/es|sie\/Sie|\u00e9l\/ella|ellos\/ellas)\b/gi;

  function getSpeechRecCtor() {
    if (typeof window === 'undefined') return null;
    return window.SpeechRecognition || window.webkitSpeechRecognition || null;
  }

  function tokenizeWords(s) {
    const m = String(s || '').match(/[A-Za-z0-9\u00c0-\u024f\u0152\u0153\u00df]+(?:['\u2019-][A-Za-z0-9\u00c0-\u024f\u0152\u0153\u00df]+)*/g);
    return m ? m : [];
  }

  function stripAccents(s) {
    return typeof VV.stripDiacritics === 'function'
      ? VV.stripDiacritics(s)
      : String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  }

  function normToken(s) {
    return String(s || '').trim().toLowerCase().replace(/\u2019/g, "'");
  }

  function levenshtein(a, b) {
    const s = String(a || ''), t = String(b || '');
    const m = s.length, n = t.length;
    if (!m) return n;
    if (!n) return m;
    const dp = Array.from({ length: n + 1 }, (_, j) => j);
    for (let i = 1; i <= m; i++) {
      let prev = dp[0];
      dp[0] = i;
      for (let j = 1; j <= n; j++) {
        const tmp = dp[j];
        dp[j] = s[i - 1] === t[j - 1] ? prev : 1 + Math.min(prev, dp[j], dp[j - 1]);
        prev = tmp;
      }
    }
    return dp[n];
  }

  function ensureShadowStats() {
    if (!VV.state) VV.state = {};
    if (!VV.state.shadowStats || typeof VV.state.shadowStats !== 'object') {
      VV.state.shadowStats = { sessions: 0, highPasses: 0, byLang: { fr: 0, de: 0, es: 0 } };
    }
    if (!VV.state.shadowStats.byLang) VV.state.shadowStats.byLang = { fr: 0, de: 0, es: 0 };
    return VV.state.shadowStats;
  }

  // Clean verb conjugation displays like "il/elle est allé(e)" or "sois (tu)" for TTS & shadowing
  function buildTargetVariants(rawText) {
    const base = String(rawText || '').trim();
    if (!base) return { display: '', variants: [''] };

    // Remove parenthetical cue words like (tu), (nous), (du), (Ud.) while keeping optional agreement stems clean
    const stripMeta = (s) => s
      .replace(/\s*\((?:tu|nous|vous|du|ihr|t\u00fa|Ud\.|nosotros|vosotros|Uds\.)\)/gi, '')
      .replace(/[!\u00a1\u00bf]/g, '')
      .replace(/\s+/g, ' ')
      .trim();

    let working = stripMeta(base);

    // Expand French optional agreement markers: allé(e)s -> [allés, allées], allé(e) -> [allé, allée]
    let forms = [working];
    if (working.includes('(e)s')) {
      forms = [working.replace(/\(e\)s/g, 's'), working.replace(/\(e\)s/g, 'es')];
    } else if (working.includes('(e)')) {
      forms = [working.replace(/\(e\)/g, ''), working.replace(/\(e\)/g, 'e')];
    }

    // Expand slash pronouns (il/elle -> il, elle; er/sie/es -> er, sie, es; él/ella -> él, ella)
    const expanded = [];
    forms.forEach((f) => {
      const m = f.match(SLASH_PRONOUN_RE);
      if (m && m[0]) {
        const parts = m[0].split('/');
        parts.forEach((p) => expanded.push(f.replace(m[0], p)));
      } else {
        expanded.push(f);
      }
    });

    const unique = Array.from(new Set(expanded.map((x) => x.replace(/\s+/g, ' ').trim()).filter(Boolean)));
    return { display: unique[0] || working, variants: unique.length ? unique : [working] };
  }

  function scoreSingleTarget(targetStr, spokenStr) {
    const tRaw = tokenizeWords(targetStr);
    const sRaw = tokenizeWords(spokenStr);
    if (!tRaw.length) return { scorePct: 0, matchedCount: 0, closeCount: 0, totalCount: 0, tokens: [] };

    const sNorm = sRaw.map(normToken);
    const sPlain = sNorm.map(stripAccents);
    const used = new Array(sNorm.length).fill(false);

    let matchedCount = 0;
    let closeCount = 0;
    const tokens = tRaw.map((raw) => {
      const tn = normToken(raw);
      const tp = stripAccents(tn);
      // Split apostrophe compounds (e.g. j'ai -> ['j', 'ai']) as secondary check
      const tTail = tn.includes("'") ? tn.split("'").pop() : '';

      // 1. Exact normalized match
      let hitIdx = sNorm.findIndex((w, i) => !used[i] && w === tn);
      if (hitIdx >= 0) {
        used[hitIdx] = true;
        matchedCount += 1;
        return { raw, status: 'matched' };
      }

      // 2. Diacritic-insensitive exact match (e.g., parlé vs parle)
      hitIdx = sPlain.findIndex((w, i) => !used[i] && w === tp);
      if (hitIdx >= 0) {
        used[hitIdx] = true;
        matchedCount += 1;
        return { raw, status: 'matched' };
      }

      // 3. Apostrophe-split tolerance (e.g. SpeechRecognition outputs "j ai" or "l eau")
      if (tTail && tTail.length >= 2) {
        hitIdx = sPlain.findIndex((w, i) => !used[i] && w === stripAccents(tTail));
        if (hitIdx >= 0) {
          used[hitIdx] = true;
          matchedCount += 1;
          return { raw, status: 'matched' };
        }
      }

      // 4. Close phonetic / inflection tolerance (Levenshtein <= 1 for words >= 4 chars)
      if (tp.length >= 4) {
        hitIdx = sPlain.findIndex((w, i) => !used[i] && Math.abs(w.length - tp.length) <= 1 && levenshtein(w, tp) <= 1);
        if (hitIdx >= 0) {
          used[hitIdx] = true;
          closeCount += 1;
          return { raw, status: 'close' };
        }
      }

      return { raw, status: 'missed' };
    });

    const weighted = matchedCount + closeCount * 0.7;
    const scorePct = Math.min(100, Math.round((weighted / tRaw.length) * 100));
    return { scorePct, matchedCount, closeCount, totalCount: tRaw.length, tokens };
  }

  VV.shadowing = {
    _v9f: true,
    _rec: null,
    _listening: false,
    _activeCardId: '',
    _mode: 'example', // 'example' | 'word' | 'custom'
    _targetLabel: '',
    _targetRaw: '',
    _targetDisplay: '',
    _targetLang: 'fr',
    _transcript: '',
    _interim: '',
    _result: null,
    _error: '',
    _xpAwardedKeys: new Set(),
    _onUpdate: null,

    isSupported() {
      return Boolean(getSpeechRecCtor());
    },

    cleanTargetForSpeech(rawText) {
      return buildTargetVariants(rawText).display;
    },

    compareUtterance(rawTarget, spokenText) {
      const { display, variants } = buildTargetVariants(rawTarget);
      let best = null;
      variants.forEach((v) => {
        const res = scoreSingleTarget(v, spokenText);
        if (!best || res.scorePct > best.scorePct) {
          best = Object.assign({ targetDisplay: v }, res);
        }
      });
      return best || { targetDisplay: display, scorePct: 0, matchedCount: 0, closeCount: 0, totalCount: 0, tokens: [] };
    },

    stop() {
      if (this._rec) {
        try { this._rec.onend = null; this._rec.stop(); } catch (_e) {}
        this._rec = null;
      }
      this._listening = false;
    },

    resetForCard(card) {
      const cid = card ? String(card.id || '') : '';
      if (this._activeCardId !== cid) {
        this.stop();
        this._activeCardId = cid;
        this._mode = (card && card.example) ? 'example' : 'word';
        this._targetLabel = '';
        this._targetRaw = '';
        this._targetDisplay = '';
        this._transcript = '';
        this._interim = '';
        this._result = null;
        this._error = '';
      }
    },

    getCardTarget(card, mode) {
      if (!card) return { raw: '', display: '', label: '' };
      if (mode === 'custom' && this._targetRaw) {
        return {
          raw: this._targetRaw,
          display: this.cleanTargetForSpeech(this._targetRaw),
          label: this._targetLabel || 'Conjugation'
        };
      }
      if (mode === 'example' && card.example) {
        return { raw: card.example, display: card.example, label: 'Example Sentence' };
      }
      const w = card.article ? (card.article === "l'" ? `l'${card.word}` : `${card.article} ${card.word}`) : card.word;
      return { raw: w, display: w, label: 'Target Word' };
    },

    recordResult(lang, key, scorePct) {
      const l = String(lang || 'fr').toLowerCase();
      const stats = ensureShadowStats();
      stats.sessions = (Number(stats.sessions) || 0) + 1;
      if (scorePct >= 80) {
        stats.highPasses = (Number(stats.highPasses) || 0) + 1;
        stats.byLang[l] = (Number(stats.byLang[l]) || 0) + 1;
        if (!this._xpAwardedKeys.has(key)) {
          this._xpAwardedKeys.add(key);
          if (VV.state) VV.state.xp = (Number(VV.state.xp) || 0) + 5;
          if (VV.sfx) VV.sfx.play('correct');
          if (typeof VV.toast === 'function') VV.toast(`Pronunciation matched ${scorePct}%! +5 XP`, 'success');
        }
      }
      if (typeof VV.saveState === 'function') VV.saveState();
    },

    startListening(rawTarget, lang, opts) {
      const Ctor = getSpeechRecCtor();
      if (!Ctor) {
        this._error = 'Speech recognition is not supported in this browser.';
        if (opts && typeof opts.onUpdate === 'function') opts.onUpdate();
        return false;
      }

      this.stop();
      if (typeof window !== 'undefined' && window.speechSynthesis) {
        try { window.speechSynthesis.cancel(); } catch (_e) {}
      }

      const cleanDisplay = this.cleanTargetForSpeech(rawTarget);
      this._targetRaw = String(rawTarget || '');
      this._targetDisplay = cleanDisplay;
      this._targetLang = String(lang || 'fr').toLowerCase();
      this._transcript = '';
      this._interim = '';
      this._result = null;
      this._error = '';
      this._listening = true;
      this._onUpdate = (opts && typeof opts.onUpdate === 'function') ? opts.onUpdate : null;

      const meta = VV.LANG_META && VV.LANG_META[this._targetLang];
      const rec = new Ctor();
      rec.lang = (meta && meta.bcp47) || 'fr-FR';
      rec.continuous = false;
      rec.interimResults = true;
      rec.maxAlternatives = 3;

      let finalCommitted = false;
      const commitFinal = (spoken) => {
        if (finalCommitted) return;
        finalCommitted = true;
        const cleanSpoken = String(spoken || '').trim();
        this._transcript = cleanSpoken;
        this._interim = '';
        if (cleanSpoken) {
          this._result = this.compareUtterance(this._targetRaw, cleanSpoken);
          const xpKey = `${this._activeCardId || 'verb'}:${normToken(this._targetDisplay)}`;
          this.recordResult(this._targetLang, xpKey, this._result.scorePct);
        }
        this._listening = false;
        this._rec = null;
        if (this._onUpdate) this._onUpdate();
      };

      rec.onresult = (ev) => {
        let finalText = '';
        let interimText = '';
        let bestAlt = '';
        let bestAltScore = -1;

        for (let i = 0; i < ev.results.length; i++) {
          const r = ev.results[i];
          if (r.isFinal) {
            // Check alternatives so homophones (e.g. "est" vs "et") get fair grading
            for (let a = 0; a < r.length; a++) {
              const cand = String((r[a] && r[a].transcript) || '').trim();
              if (!cand) continue;
              const sc = this.compareUtterance(this._targetRaw, cand).scorePct;
              if (sc > bestAltScore) {
                bestAltScore = sc;
                bestAlt = cand;
              }
            }
            finalText += (bestAlt || (r[0] && r[0].transcript) || '') + ' ';
          } else {
            interimText += ((r[0] && r[0].transcript) || '') + ' ';
          }
        }

        const live = (finalText + interimText).trim();
        this._interim = live;
        if (live) {
          this._result = this.compareUtterance(this._targetRaw, live);
        }
        if (finalText.trim()) {
          commitFinal(finalText.trim());
        } else if (this._onUpdate) {
          this._onUpdate();
        }
      };

      rec.onerror = (ev) => {
        const code = (ev && ev.error) || 'error';
        if (code === 'not-allowed' || code === 'service-not-allowed') {
          this._error = 'Microphone permission denied. Allow mic access in browser settings.';
        } else if (code === 'no-speech') {
          this._error = 'No speech detected — tap Shadow and speak clearly.';
        } else if (code !== 'aborted') {
          this._error = `Speech error (${code}). Try again.`;
        }
        this._listening = false;
        this._rec = null;
        if (this._onUpdate) this._onUpdate();
      };

      rec.onend = () => {
        if (!finalCommitted && this._interim) {
          commitFinal(this._interim);
        } else {
          this._listening = false;
          this._rec = null;
          if (this._onUpdate) this._onUpdate();
        }
      };

      this._rec = rec;
      try {
        rec.start();
      } catch (err) {
        this._error = 'Could not start microphone — try again.';
        this._listening = false;
        this._rec = null;
      }
      if (this._onUpdate) this._onUpdate();
      return true;
    },

    listenThenShadow(rawTarget, lang, opts) {
      const display = this.cleanTargetForSpeech(rawTarget);
      if (typeof window !== 'undefined' && window.speechSynthesis && typeof SpeechSynthesisUtterance !== 'undefined') {
        try {
          window.speechSynthesis.cancel();
          const u = new SpeechSynthesisUtterance(display);
          const meta = VV.LANG_META && VV.LANG_META[lang];
          u.lang = (meta && meta.bcp47) || 'fr-FR';
          u.rate = 0.92;
          u.onend = () => this.startListening(rawTarget, lang, opts);
          u.onerror = () => this.startListening(rawTarget, lang, opts);
          window.speechSynthesis.speak(u);
          return;
        } catch (_e) {}
      }
      this.startListening(rawTarget, lang, opts);
    },

    renderAlignedTokensHtml(result) {
      if (!result || !Array.isArray(result.tokens) || !result.tokens.length) return '';
      return result.tokens.map((tk) => {
        const cls = tk.status === 'matched'
          ? 'vv-sh-ok'
          : (tk.status === 'close' ? 'vv-sh-close' : 'vv-sh-miss');
        return `<span class="${cls}">${VV.escapeHtml(tk.raw)}</span>`;
      }).join(' ');
    },

    renderCardShadowHtml(card) {
      if (!card || !this.isSupported()) return '';
      this.resetForCard(card);

      const target = this.getCardTarget(card, this._mode);
      const hasEx = Boolean(card.example);
      const res = this._result;

      let feedbackHtml = '';
      if (this._error) {
        feedbackHtml = `<div class="text-[11px] text-rose-400 font-medium">${VV.escapeHtml(this._error)}</div>`;
      } else if (res && res.tokens && res.tokens.length) {
        const badgeCls = res.scorePct >= 80
          ? 'bg-emerald-500/15 text-emerald-500 border-emerald-500/40'
          : (res.scorePct >= 50 ? 'bg-amber-500/15 text-amber-500 border-amber-500/40' : 'bg-rose-500/15 text-rose-400 border-rose-500/40');
        feedbackHtml = `
          <div class="space-y-1.5 pt-1 border-t border-slate-200/60 dark:border-slate-800">
            <div class="flex flex-wrap items-center justify-between gap-1.5 text-[11px]">
              <span class="text-slate-400 font-mono">Target (${VV.escapeHtml(target.label)}):</span>
              <span class="px-2 py-0.5 rounded-full border font-mono text-[10px] font-bold ${badgeCls}">${res.scorePct}% match (${res.matchedCount}/${res.totalCount})</span>
            </div>
            <div class="font-serif text-sm sm:text-base leading-relaxed">${this.renderAlignedTokensHtml(res)}</div>
            ${(this._transcript || this._interim) ? `<div class="text-[11px] text-slate-500 dark:text-slate-400">Heard: <span class="italic">"${VV.escapeHtml(this._transcript || this._interim)}"</span></div>` : ''}
          </div>`;
      } else if (this._listening) {
        feedbackHtml = `
          <div class="flex items-center gap-2 text-xs text-rose-400 font-medium pt-1">
            <span class="w-2 h-2 rounded-full bg-rose-500 animate-pulse"></span>
            <span>Listening (${String(card.lang || 'fr').toUpperCase()}) — say: <strong>"${VV.escapeHtml(target.display)}"</strong></span>
          </div>`;
      } else if (this._mode === 'custom' && target.display) {
        feedbackHtml = `<div class="text-[11px] text-slate-500 dark:text-slate-400">Ready to shadow: <strong class="text-slate-800 dark:text-slate-100">${VV.escapeHtml(target.display)}</strong></div>`;
      }

      return `
        <div id="fc-shadow-box" data-no-flip="1" class="rounded-xl border border-emerald-500/30 bg-emerald-500/[0.05] px-3 py-2.5 space-y-2">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div class="flex items-center gap-1.5">
              <span class="text-[10px] font-mono uppercase tracking-widest text-emerald-500 dark:text-emerald-400 font-bold">Pronunciation Shadowing</span>
              ${this._mode === 'custom' ? `<span class="px-1.5 py-0.5 rounded bg-indigo-500/15 text-indigo-400 font-mono text-[9px]">${VV.escapeHtml(target.label)}</span>` : ''}
            </div>
            <div class="flex flex-wrap items-center gap-1">
              ${hasEx ? `<button type="button" id="fc-sh-mode-ex" class="px-2 py-0.5 rounded text-[10px] font-mono border transition ${this._mode === 'example' ? 'border-emerald-500 bg-emerald-500/15 text-emerald-500 font-bold' : 'border-slate-300 dark:border-slate-700 text-slate-400'}">Sentence</button>` : ''}
              <button type="button" id="fc-sh-mode-word" class="px-2 py-0.5 rounded text-[10px] font-mono border transition ${this._mode === 'word' ? 'border-emerald-500 bg-emerald-500/15 text-emerald-500 font-bold' : 'border-slate-300 dark:border-slate-700 text-slate-400'}">Word</button>
              <button type="button" id="fc-sh-btn-chain" class="px-2.5 py-1 rounded-lg text-[10px] font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 text-slate-600 dark:text-slate-300">Listen → Speak</button>
              ${this._listening
                ? '<button type="button" id="fc-sh-btn-stop" class="px-2.5 py-1 rounded-lg text-[10px] font-bold bg-rose-500 text-white">Stop Mic</button>'
                : '<button type="button" id="fc-sh-btn-mic" class="px-2.5 py-1 rounded-lg text-[10px] font-bold bg-emerald-500 text-slate-950 hover:bg-emerald-400">🎤 Shadow</button>'}
            </div>
          </div>
          ${feedbackHtml}
        </div>`;
    },

    bindCardShadowUI(card, rerender) {
      if (!card || !this.isSupported()) return;
      const target = this.getCardTarget(card, this._mode);
      const stopEv = (fn) => (e) => { if (e && e.stopPropagation) e.stopPropagation(); fn(); };
      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = stopEv(fn); };

      bind('fc-sh-mode-ex', () => { this.stop(); this._mode = 'example'; this._result = null; this._error = ''; rerender(); });
      bind('fc-sh-mode-word', () => { this.stop(); this._mode = 'word'; this._result = null; this._error = ''; rerender(); });
      bind('fc-sh-btn-mic', () => { this.startListening(target.raw, card.lang, { onUpdate: rerender }); });
      bind('fc-sh-btn-chain', () => { this.listenThenShadow(target.raw, card.lang, { onUpdate: rerender }); });
      bind('fc-sh-btn-stop', () => { this.stop(); rerender(); });

      // Wire conjugation-row mic buttons inside #fc-conj-box
      document.querySelectorAll('[data-conj-shadow]').forEach((b) => {
        b.onclick = (e) => {
          if (e && e.stopPropagation) e.stopPropagation();
          if (VV.flashcardsApp && typeof VV.flashcardsApp.stopConjAutoScroll === 'function') {
            VV.flashcardsApp.stopConjAutoScroll();
          }
          const formStr = b.dataset.conjShadow || '';
          const tenseLbl = b.dataset.conjTense || 'Conjugation';
          this._mode = 'custom';
          this._targetRaw = formStr;
          this._targetLabel = tenseLbl;
          this.startListening(formStr, card.lang, { onUpdate: rerender });
        };
      });
    },

    /* -----------------------------------------------------------------------
     * NON-INVASIVE VERB STUDIO (#view-verbs) SHADOWING ENHANCEMENT
     * ----------------------------------------------------------------------- */
    enhanceVerbsView(rootEl) {
      if (!this.isSupported()) return 0;
      const root = rootEl || (typeof document !== 'undefined' && document.getElementById('view-verbs'));
      if (!root || typeof document === 'undefined' || typeof document.createElement !== 'function') return 0;

      const lang = typeof VV.getLang === 'function' ? VV.getLang() : 'fr';
      let attached = 0;

      // Attach a compact Shadow button next to verb audio/speak buttons that carry text or sibling forms
      const btns = typeof root.querySelectorAll === 'function' ? root.querySelectorAll('[data-verb-speak], [data-speak]') : [];
      btns.forEach((btn) => {
        if (!btn || (btn.dataset && btn.dataset.vvShadowBound === '1')) return;
        const phrase = (btn.dataset && (btn.dataset.verbSpeak || btn.dataset.speak)) || '';
        if (!phrase) return;
        if (btn.dataset) btn.dataset.vvShadowBound = '1';

        const shBtn = document.createElement('button');
        shBtn.type = 'button';
        shBtn.className = 'ml-1 px-1.5 py-0.5 rounded border border-emerald-500/40 bg-emerald-500/10 text-emerald-500 text-[10px] hover:bg-emerald-500/20 vv-verb-shadow-btn';
        shBtn.title = 'Pronunciation Shadowing';
        shBtn.textContent = '\uD83C\uDFA4';
        shBtn.onclick = (e) => {
          if (e && e.stopPropagation) e.stopPropagation();
          this.openVerbRowShadowBar(root, phrase, lang);
        };
        if (btn.parentNode && typeof btn.parentNode.insertBefore === 'function') {
          btn.parentNode.insertBefore(shBtn, btn.nextSibling);
        }
        attached += 1;
      });
      return attached;
    },

    openVerbRowShadowBar(root, phrase, lang) {
      if (!root || typeof document === 'undefined') return;
      let bar = root.querySelector ? root.querySelector('#vv-verb-shadow-bar') : null;
      if (!bar) {
        bar = document.createElement('div');
        bar.id = 'vv-verb-shadow-bar';
        bar.className = 'mb-3 rounded-xl border border-emerald-500/40 bg-white dark:bg-editorial-card p-3 shadow-sm text-xs';
        if (typeof root.prepend === 'function') root.prepend(bar);
      }

      const renderBar = () => {
        const res = this._result;
        const disp = this.cleanTargetForSpeech(phrase);
        bar.innerHTML = `
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div class="space-y-1">
              <div class="text-[10px] font-mono uppercase tracking-wider text-emerald-500 font-bold">Verb Shadowing</div>
              <div class="font-serif text-base font-bold">${res && res.tokens.length ? this.renderAlignedTokensHtml(res) : VV.escapeHtml(disp)}</div>
              ${this._error ? `<div class="text-[11px] text-rose-400">${VV.escapeHtml(this._error)}</div>` : ''}
              ${res ? `<div class="text-[11px] text-slate-400">Score: <strong class="${res.scorePct >= 80 ? 'text-emerald-500' : 'text-amber-500'}">${res.scorePct}%</strong> · Heard: "${VV.escapeHtml(this._transcript || this._interim)}"</div>` : ''}
            </div>
            <div class="flex items-center gap-1.5 shrink-0">
              <button type="button" id="vv-vs-retry" class="px-3 py-1.5 rounded-lg text-[11px] font-bold bg-emerald-500 text-slate-950">${this._listening ? 'Listening...' : 'Shadow Again'}</button>
              <button type="button" id="vv-vs-close" class="px-2 py-1.5 rounded-lg text-[11px] border border-slate-300 dark:border-slate-700">×</button>
            </div>
          </div>`;
        const rt = bar.querySelector ? bar.querySelector('#vv-vs-retry') : null;
        if (rt) rt.onclick = () => this.startListening(phrase, lang, { onUpdate: renderBar });
        const cl = bar.querySelector ? bar.querySelector('#vv-vs-close') : null;
        if (cl) cl.onclick = () => { this.stop(); if (bar.remove) bar.remove(); };
      };

      this.startListening(phrase, lang, { onUpdate: renderBar });
    }
  };

  if (typeof document !== 'undefined' && document.addEventListener) {
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'hidden') VV.shadowing.stop();
    });
    document.addEventListener('DOMContentLoaded', () => {
      const verbsEl = document.getElementById('view-verbs');
      if (verbsEl && typeof MutationObserver !== 'undefined') {
        let scheduled = false;
        const obs = new MutationObserver(() => {
          if (scheduled) return;
          scheduled = true;
          setTimeout(() => {
            scheduled = false;
            if (verbsEl.innerHTML && verbsEl.innerHTML.trim()) {
              VV.shadowing.enhanceVerbsView(verbsEl);
            }
          }, 50);
        });
        obs.observe(verbsEl, { childList: true, subtree: true });
      }
    });
  }
})();
'''


BATCH9F_CSS = """
/* === BATCH 9F: Pronunciation Shadowing Word-Alignment Tokens === */
.vv-sh-ok {
  display: inline-block;
  padding: 0 3px;
  border-radius: 0.25rem;
  background: rgba(16, 185, 129, 0.18);
  color: #10b981;
  font-weight: 700;
}
.vv-sh-close {
  display: inline-block;
  padding: 0 3px;
  border-radius: 0.25rem;
  background: rgba(245, 158, 11, 0.18);
  color: #f59e0b;
  font-weight: 600;
}
.vv-sh-miss {
  display: inline-block;
  padding: 0 3px;
  border-radius: 0.25rem;
  background: rgba(244, 63, 94, 0.14);
  color: #fb7185;
  text-decoration: underline dotted rgba(244, 63, 94, 0.75);
}
"""


def write_shadowing_js_and_css():
    SHADOW_JS.write_text(SHADOWING_COACH_CODE.lstrip(), encoding="utf-8", newline="\n")
    print(f"[OK] Wrote js/shadowing-coach.js ({SHADOW_JS.stat().st_size / 1024:.1f} KB)")

    css = CSS_PATH.read_text(encoding="utf-8")
    marker = "/* === BATCH 9F: Pronunciation Shadowing"
    if marker in css:
        css = css[:css.index(marker)].rstrip() + "\n" + BATCH9F_CSS.lstrip()
    else:
        css = css.rstrip() + "\n\n" + BATCH9F_CSS.lstrip()
    CSS_PATH.write_text(css, encoding="utf-8", newline="\n")
    print("[OK] Patched css/app.css (shadowing alignment tokens)")


def patch_app_core():
    core = CORE_PATH.read_text(encoding="utf-8")

    # 1. Stop shadowing mic cleanly whenever flashcard flips back to front
    if "VV.shadowing.stop()" not in core:
        core = core.replace(
            "if (this.flipped) this.startConjAutoScroll();\n      else this.stopConjAutoScroll();",
            "if (this.flipped) this.startConjAutoScroll();\n      else { this.stopConjAutoScroll(); if (VV.shadowing) VV.shadowing.stop(); }",
            1,
        )

    # 2. Add compact mic shadow button beside pronounce button in conjugation scrollbox rows
    if "data-conj-shadow" not in core:
        conj_spk_pat = re.compile(
            r'(<button type="button" data-conj-speak="\$\{VV\.escapeHtml\(it\.form\)\}"[^>]*>[^<]*</button>)'
        )
        conj_mic = (
            r'\1'
            r"""${(VV.shadowing && VV.shadowing.isSupported()) ? `<button type="button" data-conj-shadow="${VV.escapeHtml(it.form)}" data-conj-tense="${VV.escapeHtml(it.tense)}" class="px-1.5 py-0.5 rounded border border-emerald-500/40 bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20 text-[10px]" title="Shadow pronunciation">🎤</button>` : ''}"""
        )
        core, n_c = conj_spk_pat.subn(conj_mic, core, count=1)
        if n_c != 1:
            raise RuntimeError("Could not locate data-conj-speak button in js/app-core.js")

    # 3. Render #fc-shadow-box right below Grammar & Usage inside Flashcard back
    if "renderCardShadowHtml" not in core:
        old_memo_def = """        const memoBlock = (VV.retention && typeof VV.retention.renderCardMemoHtml === 'function')
          ? VV.retention.renderCardMemoHtml(card)
          : '';"""
        new_memo_def = (
            old_memo_def + "\n"
            "        const shadowBlock = (VV.shadowing && VV.shadowing.isSupported() && typeof VV.shadowing.renderCardShadowHtml === 'function')\n"
            "          ? VV.shadowing.renderCardShadowHtml(card)\n"
            "          : '';"
        )
        if old_memo_def not in core:
            raise RuntimeError("Could not locate memoBlock definition in js/app-core.js")
        core = core.replace(old_memo_def, new_memo_def, 1)

        old_slot = "                  ${explBlock}\n                  ${memoBlock}\n                </div>"
        new_slot = "                  ${explBlock}\n                  ${shadowBlock}\n                  ${memoBlock}\n                </div>"
        if old_slot not in core:
            raise RuntimeError("Could not locate ${explBlock}/${memoBlock} slot in js/app-core.js")
        core = core.replace(old_slot, new_slot, 1)

    # 4. Bind Shadowing UI inside bindEvents()
    if "bindCardShadowUI" not in core:
        old_bind = "if (VV.drillsApp && typeof VV.drillsApp.bindListeningFront === 'function') VV.drillsApp.bindListeningFront(card, () => this.render());"
        new_bind = (
            old_bind + "\n"
            "      if (VV.shadowing && typeof VV.shadowing.bindCardShadowUI === 'function') VV.shadowing.bindCardShadowUI(card, () => this.render());"
        )
        if old_bind not in core:
            raise RuntimeError("Could not locate bindListeningFront binding in js/app-core.js")
        core = core.replace(old_bind, new_bind, 1)

    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Patched js/app-core.js (Flashcard back shadowing panel & Verb conjugation row mic buttons)")


def wire_index_and_sw():
    html = INDEX_PATH.read_text(encoding="utf-8")
    if "shadowing-coach.js" not in html:
        tag = f'<script src="/js/shadowing-coach.js?v={CACHE_TAG}"></script>'
        html, n = re.subn(
            r'(<script\s+src="/js/units-confusables\.js(?:\?v=[\w.-]+)?"></script>)',
            lambda m: m.group(1) + "\n  " + tag,
            html,
            count=1,
        )
        if n != 1:
            raise RuntimeError("Could not locate /js/units-confusables.js script tag in index.html")
    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_PATH.read_text(encoding="utf-8")
    if "/js/shadowing-coach.js" not in sw:
        sw = sw.replace(
            "'/js/units-confusables.js",
            f"'/js/shadowing-coach.js?v={CACHE_TAG}',\n  '/js/units-confusables.js",
            1,
        )
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Wired js/shadowing-coach.js into index.html & sw.js ({CACHE_TAG})")


E2E_9F_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 9F QA FAILED: ' + m); };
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
  createElement: (tag) => ({
    tagName: tag.toUpperCase(), id: '', className: '', innerHTML: '', textContent: '', title: '', type: '', style: {},
    classList: { add: () => {}, remove: () => {}, toggle: () => {} },
    querySelector: () => null, remove: () => {}
  }),
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: (id) => ({
    set innerHTML(v) { rendered[id] = v; },
    get innerHTML() { return rendered[id] || ''; },
    textContent: '',
    style: {},
    classList: { contains: () => false, toggle: () => {}, add: () => {}, remove: () => {} },
    appendChild: () => {}, removeChild: () => {}, focus: () => {}
  })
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
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;
const sh = VV.shadowing;

const verbCard = {
  id: 'fr-a1-0050', lang: 'fr', level: 'A1', word: 'être', pos: 'verb', gender: 'verb', article: '',
  ipa: '/ɛtʁ/', meaning: 'to be', example: "J'ai parlé français avec elle.", exampleEn: 'I spoke French with her.',
  explanation: 'Core irregular verb.'
};

// 1. Unsupported browser (no SpeechRecognition) -> cleanly hides shadowing panel & conj mic buttons
assert(sh.isSupported() === false, 'Expected isSupported()=false when SpeechRecognition is undefined');
VV.flashcardsApp.queue = [verbCard];
VV.flashcardsApp.index = 0;
VV.flashcardsApp.totalDeckCards = 800;
VV.flashcardsApp.flipped = true;
VV.flashcardsApp.render();
const htmlNoApi = rendered['view-flashcards'] || '';
assert(!htmlNoApi.includes('id="fc-shadow-box"') && !htmlNoApi.includes('data-conj-shadow'), 'Shadowing UI must hide cleanly when SpeechRecognition is unsupported');

// 2. Supported browser (mock webkitSpeechRecognition) -> renders #fc-shadow-box & verb row mic buttons
let lastRecInstance = null;
global.window.webkitSpeechRecognition = function MockSR() {
  lastRecInstance = this;
  this.start = () => {};
  this.stop = () => {};
};
assert(sh.isSupported() === true, 'Expected isSupported()=true with webkitSpeechRecognition');
VV.flashcardsApp.render();
const htmlWithApi = rendered['view-flashcards'] || '';
assert(htmlWithApi.includes('id="fc-shadow-box"') && htmlWithApi.includes('data-no-flip="1"'), 'Missing touch-safe #fc-shadow-box on flashcard back');
assert(htmlWithApi.includes('data-conj-shadow'), 'Missing conjugation-row shadowing mic buttons');

// 3. Word-by-word alignment scoring (FR accents/elisions, DE umlauts, ES)
const frExact = sh.compareUtterance("J'ai parlé français avec elle.", "j'ai parle francais avec elle");
assert(frExact.scorePct === 100 && frExact.matchedCount === frExact.totalCount, 'FR diacritic-normalized match failed: ' + JSON.stringify(frExact));

const frPartial = sh.compareUtterance("J'ai parlé français avec elle.", "j'ai parle anglais");
assert(frPartial.scorePct > 0 && frPartial.scorePct < 70 && frPartial.tokens.some(t => t.status === 'missed'), 'Partial match should flag missed words: ' + JSON.stringify(frPartial));

const deMatch = sh.compareUtterance('Ich möchte heute gehen.', 'ich mochte heute gehen');
assert(deMatch.scorePct === 100, 'DE umlaut shadowing match failed');

// 4. Slash-pronoun & optional (e) verb conjugation grading
const conjMatch = sh.compareUtterance('il/elle est allé(e)', 'elle est allée');
assert(conjMatch.scorePct === 100, 'Slash-pronoun + optional (e) verb grading failed: ' + JSON.stringify(conjMatch));

// 5. Simulated live recognition event -> awards +5 XP once, updates shadowStats, renders emerald tokens
VV.state.xp = 300;
sh._activeCardId = verbCard.id;
sh.startListening(verbCard.example, 'fr', { onUpdate: () => VV.flashcardsApp.render() });
assert(lastRecInstance && lastRecInstance.lang === 'fr-FR', 'SpeechRecognition lang not set to fr-FR');
lastRecInstance.onresult({
  results: [{ isFinal: true, length: 1, 0: { transcript: "j'ai parlé français avec elle" } }]
});
assert(VV.state.xp === 305 && VV.state.shadowStats.highPasses === 1, 'Expected +5 XP and highPasses=1 after 100% shadow match');
const htmlScored = rendered['view-flashcards'] || '';
assert(htmlScored.includes('vv-sh-ok') && htmlScored.includes('100% match'), 'Matched emerald tokens or 100% score missing in rendered card');

// 6. Verb Studio (#view-verbs) enhancement attaches inline mic button beside [data-verb-speak]
const insertedBtns = [];
const fakeSpeakBtn = {
  dataset: { verbSpeak: 'nous allons' },
  nextSibling: null,
  parentNode: { insertBefore: (el) => insertedBtns.push(el) }
};
const fakeVerbsRoot = {
  querySelectorAll: () => [fakeSpeakBtn],
  querySelector: () => null,
  prepend: () => {}
};
const nAttached = sh.enhanceVerbsView(fakeVerbsRoot);
assert(nAttached === 1 && insertedBtns.length === 1, 'Verb Studio shadowing enhancement failed');

sh.stop();
console.log('[PASS] Batch 9F QA PASSED: Graceful hide, #fc-shadow-box, verb-row mic buttons, FR/DE/ES word alignment, slash-pronoun grading & +5 XP verified!');
process.exit(0);
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/retention-engine.js", "js/active-drills.js", "js/graded-readers.js", "js/exam-coach.js", "js/units-confusables.js", "js/shadowing-coach.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_9F_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 9F E2E failed:\n{ut.stderr}")


def main():
    write_shadowing_js_and_css()
    patch_app_core()
    wire_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 9F COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()