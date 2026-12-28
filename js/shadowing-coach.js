/* VerbaVia Batch 9F: Web Speech API Pronunciation Shadowing (FR / DE / ES) */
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
