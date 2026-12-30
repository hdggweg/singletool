/* Apple Cupertino & Frosted Glass UI Controller for singletool v2.0 */
(() => {
  'use strict';

  const ICONS = {
    shutdown_page: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round"><path d="M12 3v9"/><path d="M17.6 6.4a8 8 0 1 1-11.2 0"/></svg>',
    perf_page: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="3"/><path d="M7 13h2.3l1.7-4 2.2 6.5 1.8-3.5H17"/></svg>',
    shortcuts_page: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="M6.5 9.5h.01M10.2 9.5h.01M13.8 9.5h.01M17.5 9.5h.01M6.5 12.8h.01M17.5 12.8h.01M8.5 15.8h7"/></svg>',
    hosts_page: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2.5H6.5A1.5 1.5 0 0 0 5 4v16a1.5 1.5 0 0 0 1.5 1.5h11A1.5 1.5 0 0 0 19 20V7.5L14 2.5z"/><path d="M14 2.5v5h5"/><path d="M8.5 12.5h7M8.5 16h7"/></svg>',
    speed_page: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round"><path d="M4.2 18.5a9 9 0 1 1 15.6 0"/><path d="M12 15l4.5-5.5"/><circle cx="12" cy="15" r="1.4" fill="currentColor"/></svg>',
    network_info_page: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4.2" ry="9"/><path d="M3.4 12h17.2"/></svg>',
    diagnostic_page: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3.5" width="18" height="17" rx="3"/><path d="M6 12.5h2.5l1.8-4.5 3 8.5 1.9-4h2.8"/></svg>',
    image_tools_page: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3.5" width="18" height="17" rx="2.5"/><circle cx="8.5" cy="8.5" r="1.7"/><path d="M3.5 17.5l5-4.5 3.8 3.5 3.7-4.5 4.5 4.5"/></svg>',
    qr_page: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="3.5" width="6.5" height="6.5" rx="1"/><rect x="14" y="3.5" width="6.5" height="6.5" rx="1"/><rect x="3.5" y="14" width="6.5" height="6.5" rx="1"/><path d="M14 14h2.5v2.5H14zM18.5 14H20.5v3M14 19h6.5"/></svg>',
    time_page: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5.2l3.6 2.1"/></svg>',
    lottery_page: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round"><rect x="3.5" y="3.5" width="17" height="17" rx="3.8"/><circle cx="8" cy="8" r="1.15" fill="currentColor"/><circle cx="16" cy="8" r="1.15" fill="currentColor"/><circle cx="12" cy="12" r="1.15" fill="currentColor"/><circle cx="8" cy="16" r="1.15" fill="currentColor"/><circle cx="16" cy="16" r="1.15" fill="currentColor"/></svg>',
  };

  const $ = (id) => document.getElementById(id);
  const state = {
    boot: null,
    themesMap: {},
    currentTheme: '极简白',
    activeTool: 'shutdown_page',
    recentTools: [],
    recentSaveError: false,
    toolSearchFilter: null,
    suggestedTimeTab: null,
    activatedPages: new Set(['shutdown_page']),

    // Shutdown
    sdMode: 'at',
    drumPos: [23, 0, 0],
    drumTargets: [23, 0, 0],
    drumActiveCol: 0,
    sdTargetStr: '',

    // Theme cached colors (avoids getComputedStyle every frame/tick)
    themeColors: {
      divider: '#e5e5ea',
      muted: '#6e6e73',
      accent: '#177a63',
    },

    // Performance monitor
    perfPaused: false,
    perfIntervalMs: 1000,
    perfSortBy: 'memory',
    perfTimer: null,
    perfPollSeq: 0,
    perfSummaryText: '',
    perfHistory: { cpu: [], mem: [], gpu: [] },
    perfGpuSeen: false,
    perfLastHtml: { temp: '', ram: '', disks: '', hw: '', procs: '' },

    // Speed
    speedSamples: { download: [], upload: [] },
    speedPollTimer: null,

    // Net info
    netCopyAll: '',
    netPollTimer: null,

    // Time tools
    activeTimeTab: '动态时钟',
    worldCities: ['北京', '东京', '伦敦', '纽约'],
    clockSnap: null,
    clockSnapAt: 0,
    swCopyText: '',
    swRunning: false,
    cdRunning: false,
    pomoHasProgress: false,

    // Lottery
    lotMode: '名单抽奖',
    lotState: 'idle', // 'idle' | 'rolling' | 'revealing' | 'finished'
    lotPendingByMode: { '名单抽奖': true, '数字抽奖': true, '轮盘抽奖': true },
    lotWinnersByMode: { '名单抽奖': [], '数字抽奖': [], '轮盘抽奖': [] },
    lotRoundsByMode: { '名单抽奖': 0, '数字抽奖': 0, '轮盘抽奖': 0 },
    lotWheelHistory: [],
    lotAllHistory: [],
    lotHistoryView: 'round',
    lotPresets: [],
    lotActivePreset: 0,
    lotPage: 0,
    lotFullscreen: false,
    lotAutoTimer: null,
    lotAutoDeadline: null,
    lotSpinTimer: null,
    lotSpinSeq: 0,
    lotErrorMsg: '',
    lotInspectData: null,

    // Wheel
    wheelRows: [
      { name: '一等奖', weight: '10', savedWeight: '10', pct: '10.0%' },
      { name: '二等奖', weight: '20', savedWeight: '20', pct: '20.0%' },
      { name: '三等奖', weight: '30', savedWeight: '30', pct: '30.0%' },
      { name: '谢谢参与', weight: '40', savedWeight: '40', pct: '40.0%' },
    ],
    wheelSlices: [],
    wheelAngle: 0,
    wheelHighlight: null,
    wheelHoverText: null,
    wheelAnimId: null,
    spaceDown: false,
  };

  function api() {
    return window.pywebview && window.pywebview.api ? window.pywebview.api : null;
  }

  let toastTimer = null;
  function showToast(msg) {
    const el = $('apple-toast');
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('show'), 1900);
  }

  async function copyText(text, label = '已复制到剪贴板') {
    if (!text) return false;
    try {
      await navigator.clipboard.writeText(String(text));
      showToast(label);
      return true;
    } catch {
      const ta = document.createElement('textarea');
      ta.value = String(text);
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      ta.remove();
      showToast(label);
      return true;
    }
  }

  /* ---------- Native <dialog> Modals & Light-Dismiss Fallback ---------- */
  function installDialogLightDismissFallback() {
    if ('closedBy' in HTMLDialogElement.prototype) return;
    const outside = (e, dlg) => {
      const r = dlg.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    document.querySelectorAll('dialog[closedby="any"]').forEach((dlg) => {
      let pressedOut = false;
      dlg.addEventListener('pointerdown', (e) => { pressedOut = outside(e, dlg); });
      dlg.addEventListener('pointerup', (e) => { if (pressedOut && outside(e, dlg)) dlg.close(); });
    });
  }

  function askConfirm(title, message, { okText = '确定', cancelText = '取消', alertOnly = false } = {}) {
    return new Promise((resolve) => {
      const dlg = $('confirm-dialog');
      if (dlg.open) dlg.close();
      $('confirm-dialog-title').textContent = title;
      $('confirm-dialog-msg').textContent = message;
      const okBtn = $('confirm-ok-btn');
      const cancelBtn = $('confirm-cancel-btn');
      okBtn.textContent = okText;
      cancelBtn.textContent = cancelText;
      cancelBtn.style.display = alertOnly ? 'none' : '';
      dlg.returnValue = '';
      const onClose = () => {
        const val = dlg.returnValue;
        dlg.returnValue = '';
        dlg.removeEventListener('close', onClose);
        resolve(alertOnly ? true : val === 'ok');
      };
      dlg.addEventListener('close', onClose);
      dlg.showModal();
    });
  }

  function showAlert(title, message) {
    return askConfirm(title, message, { okText: '知道了', alertOnly: true });
  }

  // Hook for Python window close guard
  window.__handleCloseGuard = async (guard) => {
    if (!guard) return;
    if (guard.block) {
      await showAlert(guard.title, guard.message);
      return;
    }
    const ok = await askConfirm(guard.title, guard.message, { okText: '确认退出', cancelText: '继续使用' });
    if (ok && api()) {
      await api().confirm_force_close();
    }
  };

  /* ---------- Responsive Navigation Drawer (< 860px) ---------- */
  function initMobileDrawer() {
    const drawer = $('mobile-drawer');
    const openBtn = $('drawer-open');
    const closeBtn = $('drawer-close');
    const scroller = drawer.querySelector('.Drawer-scroller');
    const sheet = drawer.querySelector('.Drawer-sheet');

    if (!CSS.supports('animation-timeline: scroll()')) {
      scroller.addEventListener('scroll', () => {
        if (!sheet.offsetWidth) return;
        const ratio = Math.max(0, Math.min(1, 1 - scroller.scrollLeft / sheet.offsetWidth));
        drawer.style.setProperty('--drawer-backdrop', String(ratio));
      });
    }

    async function openDrawer() {
      if (drawer.open) return;
      drawer.showModal();
      if (!CSS.supports('scroll-initial-target', 'nearest')) {
        scroller.scrollTo({ left: scroller.offsetWidth, behavior: 'instant' });
        await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      }
      scroller.scrollTo({ left: 0, behavior: 'auto' });
    }

    function closeDrawer() {
      if (!drawer.open) return;
      scroller.scrollTo({ left: scroller.offsetWidth, behavior: 'auto' });
    }

    const visibleThreshold = 1 / Math.max(320, window.innerWidth);
    const observer = new IntersectionObserver(
      (entries) => {
        const entry = entries.at(-1);
        if (!entry || !drawer.open) return;
        if (entry.intersectionRatio < visibleThreshold) {
          drawer.close();
          openBtn.setAttribute('aria-expanded', 'false');
        } else if (entry.intersectionRatio >= 0.98) {
          openBtn.setAttribute('aria-expanded', 'true');
        }
      },
      { root: drawer, threshold: [visibleThreshold, 0.98, 1] }
    );
    observer.observe(sheet);

    openBtn.addEventListener('click', openDrawer);
    closeBtn.addEventListener('click', closeDrawer);
    drawer.addEventListener('click', (e) => { if (!sheet.contains(e.target)) closeDrawer(); });
    drawer.addEventListener('cancel', (e) => {
      if (e.cancelable) {
        e.preventDefault();
        closeDrawer();
      }
    });
    window.__closeMobileDrawer = () => { if (drawer.open) drawer.close(); };
  }

  /* ---------- Theme System ---------- */
  function applyThemePalette(pal) {
    if (!pal) return;
    state.currentTheme = pal.name;
    const root = document.documentElement;
    root.setAttribute('data-appearance', pal.appearance);
    root.setAttribute('data-glass', pal.glass ? 'true' : 'false');

    const map = {
      '--win-bg': pal.win_bg,
      '--bg': pal.bg,
      '--panel': pal.panel,
      '--surface': pal.surface,
      '--fg': pal.fg,
      '--muted': pal.muted,
      '--status': pal.status,
      '--accent-text': pal.accent_text,
      '--border': pal.border,
      '--divider': pal.divider,
      '--btn-bg': pal.btn_bg,
      '--btn-hover': pal.btn_hover,
      '--btn-fg': pal.btn_fg,
      '--primary-bg': pal.primary_bg,
      '--primary-hover': pal.primary_hover,
      '--primary-fg': pal.primary_fg,
      '--seg-bg': pal.seg_bg,
      '--seg-selected': pal.seg_selected,
      '--nav-active': pal.nav_active,
      '--nav-hover': pal.nav_hover,
    };
    for (const [k, v] of Object.entries(map)) {
      root.style.setProperty(k, v);
    }
    state.themeColors = {
      divider: pal.divider || '#e5e5ea',
      muted: pal.muted || '#6e6e73',
      accent: pal.accent_text || '#177a63',
    };
    $('active-theme-name').textContent = window.i18n ? window.i18n.t(pal.name) : pal.name;
    document.querySelectorAll('.theme-swatch, .glass-pill-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.theme === pal.name);
    });
    drawSpeedChart();
    drawPerfChart();
    drawAnalogClock();
    renderLotteryStage();
  }

  async function selectTheme(name) {
    if (!state.themesMap[name]) return;
    applyThemePalette(state.themesMap[name]);
    if (api()) {
      await api().select_theme(name);
    }
  }

  function renderThemeSwatches() {
    const containers = [$('theme-swatches'), $('drawer-theme-box')];
    const glassThemes = state.boot.theme_order.filter((n) => state.themesMap[n]?.glass);
    const solidThemes = state.boot.theme_order.filter((n) => !state.themesMap[n]?.glass);
    containers.forEach((box, idx) => {
      if (!box) return;
      box.innerHTML = '';
      if (idx === 1) {
        const title = document.createElement('div');
        title.className = 'theme-picker-title';
        title.innerHTML = `<span>${escapeHtml(window.i18n ? window.i18n.t('界面配色') : '界面配色')}</span>`;
        box.appendChild(title);
      }
      // Dedicated labeled Frosted Glass Edition buttons
      const glassRow = document.createElement('div');
      glassRow.className = 'glass-mode-row';
      glassThemes.forEach((name) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'glass-pill-btn' + (name === state.currentTheme ? ' active' : '');
        btn.dataset.theme = name;
        const label = window.i18n ? window.i18n.t(name) : name;
        btn.textContent = (name === '玻璃磨砂' ? '✦ ' : '☾ ') + label;
        btn.addEventListener('click', () => selectTheme(name));
        glassRow.appendChild(btn);
      });
      box.appendChild(glassRow);

      // Minimalist solid theme swatches
      const row = document.createElement('div');
      row.className = 'swatch-row';
      solidThemes.forEach((name) => {
        const pal = state.themesMap[name];
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'theme-swatch' + (name === state.currentTheme ? ' active' : '');
        btn.dataset.theme = name;
        const label = window.i18n ? window.i18n.t(name) : name;
        btn.title = label;
        btn.setAttribute('aria-label', label);
        btn.style.background = pal.swatch;
        btn.style.borderColor = pal.swatch_border;
        btn.addEventListener('click', () => selectTheme(name));
        row.appendChild(btn);
      });
      box.appendChild(row);
    });
  }

  /* ---------- Sidebar Navigation & SPA View Switching ---------- */
  function renderNavigation() {
    const query = $('tool-search').value.trim();
    const allowed = state.toolSearchFilter; // null means show all
    const hiddenSet = new Set(state.hiddenTools || []);
    const visibleAll = state.boot.tools.filter((t) => !hiddenSet.has(t.builder));
    const tools = visibleAll.filter((t) => !allowed || allowed.includes(t.builder));
    const toolsByBuilder = Object.fromEntries(visibleAll.map((t) => [t.builder, t]));

    const tr = (s) => (window.i18n ? window.i18n.t(s) : s);
    $('tool-count-hint').textContent = window.i18n
      ? window.i18n.countHint(visibleAll.length, query, tools.length)
      : (query ? `找到 ${tools.length} 个工具 · Enter 打开` : `${visibleAll.length} 个工具 · 支持拼音 / 首字母`);

    [$('sidebar-nav'), $('drawer-nav-list')].forEach((navEl) => {
      if (!navEl) return;
      navEl.innerHTML = '';

      if (!query) {
        const recHeader = document.createElement('div');
        recHeader.className = 'nav-section-header';
        recHeader.innerHTML = `<span>${escapeHtml(tr('最近访问'))}</span>`;
        const clr = document.createElement('button');
        clr.type = 'button';
        clr.className = 'link-btn';
        clr.textContent = tr('清空');
        clr.disabled = state.recentTools.length === 0;
        clr.addEventListener('click', async () => {
          if (api()) {
            const res = await api().clear_recent_tools();
            state.recentTools = res.recent_tools;
          } else {
            state.recentTools = [];
          }
          renderNavigation();
        });
        recHeader.appendChild(clr);
        navEl.appendChild(recHeader);

        if (state.recentTools.length === 0) {
          const empty = document.createElement('div');
          empty.className = 'nav-empty';
          empty.textContent = tr('打开工具后会显示在这里');
          navEl.appendChild(empty);
        } else {
          state.recentTools.forEach((b) => {
            const t = toolsByBuilder[b];
            if (!t) return;
            navEl.appendChild(makeNavButton(t));
          });
        }
      }

      if (tools.length === 0) {
        const noMatch = document.createElement('div');
        noMatch.className = 'nav-empty';
        noMatch.style.paddingTop = '16px';
        noMatch.textContent = tr('没有匹配的工具，换个关键词或按 Esc 清空');
        navEl.appendChild(noMatch);
        return;
      }

      let lastCat = null;
      tools.forEach((t) => {
        if (!query && t.category !== lastCat) {
          lastCat = t.category;
          const h = document.createElement('div');
          h.className = 'nav-section-header';
          h.textContent = tr(t.category);
          navEl.appendChild(h);
        }
        navEl.appendChild(makeNavButton(t));
      });
    });
  }

  function makeNavButton(tool) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'nav-item' + (state.activeTool === tool.builder ? ' active' : '');
    btn.dataset.builder = tool.builder;
    const label = window.i18n ? window.i18n.t(tool.name) : tool.name;
    btn.innerHTML = `${ICONS[tool.builder] || ''}<span>${escapeHtml(label)}</span>`;
    btn.addEventListener('click', () => openTool(tool.builder, true));
    return btn;
  }

  async function openTool(builder, record = true) {
    const tool = state.boot.tools.find((t) => t.builder === builder);
    if (!tool) return;

    if (builder !== 'lottery_page' && state.lotState !== 'idle' && state.lotState !== 'finished') {
      await cancelLotteryRoll();
    }
    if (builder !== 'lottery_page' && state.lotFullscreen) {
      closeFullscreenStage();
    }
    if (builder !== 'perf_page') {
      stopPerfPolling();
    }

    state.activeTool = builder;

    // Instant cached view transition using content-visibility: hidden + inert
    document.querySelectorAll('.spa-view').forEach((sec) => {
      const isTarget = sec.id === builder;
      sec.classList.toggle('inactive', !isTarget);
      if (isTarget) {
        sec.removeAttribute('inert');
        sec.setAttribute('aria-hidden', 'false');
      } else {
        sec.setAttribute('inert', '');
        sec.setAttribute('aria-hidden', 'true');
      }
    });

    $('content-scroll').scrollTop = 0;
    const tr = (s) => (window.i18n ? window.i18n.t(s) : s);
    $('breadcrumb').innerHTML = `singletool &nbsp;/&nbsp; ${escapeHtml(tr(tool.category))} &nbsp;/&nbsp; <strong>${escapeHtml(tr(tool.name))}</strong>`;
    if (window.__closeMobileDrawer) window.__closeMobileDrawer();

    if (builder === 'time_page' && $('tool-search').value.trim() && state.suggestedTimeTab) {
      selectTimeTab(state.suggestedTimeTab);
    }

    // First-visit lazy data activation
    if (!state.activatedPages.has(builder)) {
      state.activatedPages.add(builder);
      onFirstActivatePage(builder);
    } else if (builder === 'perf_page') {
      startPerfPolling();
    } else if (builder === 'speed_page') {
      requestAnimationFrame(drawSpeedChart);
    } else if (builder === 'lottery_page') {
      requestAnimationFrame(renderLotteryStage);
    }

    if (record && api()) {
      const res = await api().visit_tool(builder);
      state.recentTools = res.recent_tools;
      state.recentSaveError = res.save_error;
    }
    renderNavigation();
  }

  function onFirstActivatePage(builder) {
    if (builder === 'perf_page') startPerfPolling();
    else if (builder === 'shortcuts_page') refreshShortcuts();
    else if (builder === 'hosts_page') reloadHosts(true);
    else if (builder === 'speed_page') requestAnimationFrame(drawSpeedChart);
    else if (builder === 'network_info_page') refreshNetworkInfo();
    else if (builder === 'time_page') {
      if (api()) api().clock_sync_now();
      pollClockSnapshot();
    } else if (builder === 'lottery_page') {
      inspectLottery();
    }
  }

  /* ---------- 1. Shutdown Tool & Drum-Roll Time Picker ---------- */
  const DRUM_COUNTS = [24, 60, 60];
  function initDrumPicker() {
    const drum = $('shutdown-drum');
    for (let col = 0; col < 3; col++) {
      const wrap = $(`drum-col-${col}`);
      for (let slot = -3; slot <= 3; slot++) {
        const div = document.createElement('div');
        div.className = 'drum-item';
        wrap.appendChild(div);
      }
      const colEl = wrap.parentElement;
      let dragging = false;
      let startY = 0;
      let startPos = 0;

      colEl.addEventListener('wheel', (e) => {
        e.preventDefault();
        state.drumActiveCol = col;
        stepDrum(col, e.deltaY > 0 ? 1 : -1);
      }, { passive: false });

      colEl.addEventListener('pointerdown', (e) => {
        state.drumActiveCol = col;
        dragging = true;
        startY = e.clientY;
        startPos = state.drumPos[col];
        colEl.setPointerCapture(e.pointerId);
      });

      colEl.addEventListener('pointermove', (e) => {
        if (!dragging) return;
        const delta = (e.clientY - startY) / 34;
        state.drumPos[col] = startPos - delta;
        state.drumTargets[col] = Math.round(state.drumPos[col]);
        renderDrumColumn(col);
        updateShutdownPreview();
      });

      colEl.addEventListener('pointerup', (e) => {
        if (!dragging) return;
        dragging = false;
        if (Math.abs(e.clientY - startY) < 4) {
          const rect = wrap.getBoundingClientRect();
          const center = rect.top + rect.height / 2;
          const offsetRows = Math.round((e.clientY - center) / 34);
          stepDrum(col, offsetRows);
        } else {
          animateDrumTo(col, Math.round(state.drumPos[col]));
        }
      });
    }

    drum.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowUp') { e.preventDefault(); stepDrum(state.drumActiveCol, -1); }
      else if (e.key === 'ArrowDown') { e.preventDefault(); stepDrum(state.drumActiveCol, 1); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); state.drumActiveCol = (state.drumActiveCol + 2) % 3; }
      else if (e.key === 'ArrowRight') { e.preventDefault(); state.drumActiveCol = (state.drumActiveCol + 1) % 3; }
    });

    for (let c = 0; c < 3; c++) renderDrumColumn(c);
  }

  const drumAnims = [null, null, null];
  function stepDrum(col, delta) {
    if (!delta) return;
    animateDrumTo(col, Math.round(state.drumTargets[col]) + delta);
  }

  function animateDrumTo(col, target) {
    if (drumAnims[col]) cancelAnimationFrame(drumAnims[col]);
    const start = state.drumPos[col];
    state.drumTargets[col] = target;
    const t0 = performance.now();
    const dur = 160;
    function tick(now) {
      const p = Math.min(1, (now - t0) / dur);
      const ease = 1 - Math.pow(1 - p, 3);
      state.drumPos[col] = start + (target - start) * ease;
      renderDrumColumn(col);
      if (p < 1) {
        drumAnims[col] = requestAnimationFrame(tick);
      } else {
        const mod = ((target % DRUM_COUNTS[col]) + DRUM_COUNTS[col]) % DRUM_COUNTS[col];
        state.drumPos[col] = state.drumTargets[col] = mod;
        renderDrumColumn(col);
        updateShutdownPreview();
      }
    }
    drumAnims[col] = requestAnimationFrame(tick);
    updateShutdownPreview();
  }

  function renderDrumColumn(col) {
    const wrap = $(`drum-col-${col}`);
    if (!wrap) return;
    const h = wrap.clientHeight || 166;
    const center = h / 2 - 17;
    const pos = state.drumPos[col];
    const base = Math.round(pos);
    const count = DRUM_COUNTS[col];
    const children = wrap.children;
    for (let i = 0; i < 7; i++) {
      const n = base + (i - 3);
      const y = center + (n - pos) * 34;
      const dist = Math.abs(n - pos);
      const val = ((n % count) + count) % count;
      const el = children[i];
      el.textContent = String(val).padStart(2, '0');
      el.style.transform = `translateY(${y.toFixed(1)}px) scale(${Math.max(0.78, 1 - dist * 0.08).toFixed(3)})`;
      el.style.opacity = String(Math.max(0.18, 1 - dist * 0.28));
      el.style.fontWeight = dist < 0.45 ? '700' : '400';
    }
  }

  function getDrumTimeString() {
    return state.drumTargets
      .map((v, i) => String(((Math.round(v) % DRUM_COUNTS[i]) + DRUM_COUNTS[i]) % DRUM_COUNTS[i]).padStart(2, '0'))
      .join(':');
  }

  async function updateShutdownPreview() {
    if (!api()) return;
    const res = await api().shutdown_preview(
      state.sdMode,
      getDrumTimeString(),
      $('sd-h').value,
      $('sd-m').value,
      $('sd-s').value
    );
    $('shutdown-preview-hint').textContent = res.hint || '';
    state.sdTargetStr = res.ok ? res.target_str : '';
    if (res.active_status) {
      $('sd-status').textContent = res.active_status;
    }
  }

  /* ---------- 1.5 PC Performance & Load Monitor ---------- */
  function stopPerfPolling() {
    state.perfPollSeq += 1;
    if (state.perfTimer) {
      clearTimeout(state.perfTimer);
      state.perfTimer = null;
    }
  }

  function startPerfPolling() {
    stopPerfPolling();
    if (state.activeTool !== 'perf_page' || state.perfPaused) return;
    pollPerfSnapshot(state.perfPollSeq);
  }

  async function pollPerfSnapshot(seq = state.perfPollSeq) {
    if (!api() || state.activeTool !== 'perf_page' || seq !== state.perfPollSeq) return;
    try {
      const snap = await api().perf_snapshot(state.perfSortBy);
      if (seq !== state.perfPollSeq || state.activeTool !== 'perf_page') return;
      if (snap && snap.ok) {
        renderPerfSnapshot(snap);
      }
    } catch {
      // Ignore transient poll errors
    }
    if (seq === state.perfPollSeq && state.activeTool === 'perf_page' && !state.perfPaused) {
      state.perfTimer = setTimeout(() => pollPerfSnapshot(seq), state.perfIntervalMs);
    }
  }

  function pushPerfPoint(arr, val) {
    arr.push(val);
    if (arr.length > 60) arr.shift();
  }

  function renderPerfSnapshot(snap) {
    state.perfSummaryText = snap.summary_text || '';
    const cpu = snap.cpu;
    const mem = snap.memory;
    const gpu = snap.gpu;
    const io = snap.io;
    const sys = snap.system;

    $('perf-uptime-pill').textContent = `运行时间：${sys.uptime}`;
    const battEl = $('perf-battery-pill');
    if (sys.battery) {
      battEl.style.display = '';
      battEl.textContent = `电量：${sys.battery.percent.toFixed(0)}%${sys.battery.plugged ? ' · 充电中' : ''}`;
    } else {
      battEl.style.display = 'none';
    }

    // KPI Cards
    $('perf-cpu-val').textContent = `${cpu.percent.toFixed(1)}%`;
    $('perf-cpu-bar').style.width = `${Math.min(100, Math.max(0, cpu.percent))}%`;
    $('perf-cpu-freq').textContent = cpu.freq_ghz ? `${cpu.freq_ghz.toFixed(2)} GHz` : `${cpu.physical_cores}C/${cpu.logical_cores}T`;
    $('perf-cpu-sub').textContent = `${cpu.physical_cores} 核 ${cpu.logical_cores} 线程 · ${cpu.name}`;

    $('perf-mem-val').textContent = `${mem.percent.toFixed(1)}%`;
    $('perf-mem-bar').style.width = `${Math.min(100, Math.max(0, mem.percent))}%`;
    $('perf-mem-spec').textContent = mem.spec_text ? mem.spec_text.split(' · ').slice(0, 2).join(' · ') : `可用 ${mem.available_text}`;
    $('perf-mem-sub').textContent = `${mem.used_text} / ${mem.total_text} · 可用 ${mem.available_text}`;

    // Temperature KPI Card
    const temps = snap.temperatures || { available: false, sensors: [] };
    const tempLevelText = { cool: '温度正常', warm: '温度偏高', hot: '高温预警', unknown: '未检测到' };
    const tempLevelColor = { cool: '#30d158', warm: '#ff9f0a', hot: '#ff453a', unknown: 'var(--muted)' };
    if (temps.available && temps.max_c !== null) {
      $('perf-temp-val').textContent = `${temps.max_c.toFixed(1)}°C`;
      const barPct = Math.min(100, Math.max(5, temps.max_c));
      $('perf-temp-bar').style.width = `${barPct}%`;
      $('perf-temp-bar').style.background = tempLevelColor[temps.level] || '#30d158';
      $('perf-temp-badge').textContent = tempLevelText[temps.level] || '正常';
      $('perf-temp-sub').textContent = temps.sensors.map((s) => `${s.name.split(' ')[0]} ${s.temp_c.toFixed(0)}°C`).join(' · ');
    } else {
      $('perf-temp-val').textContent = '—°C';
      $('perf-temp-bar').style.width = '0%';
      $('perf-temp-badge').textContent = '无传感器';
      $('perf-temp-sub').textContent = '当前环境未开放可读温度传感器';
    }

    if (gpu && gpu.available) {
      state.perfGpuSeen = true;
      $('perf-legend-gpu').style.display = '';
      $('perf-gpu-val').textContent = `${gpu.utilization.toFixed(0)}%`;
      $('perf-gpu-bar').style.width = `${Math.min(100, Math.max(0, gpu.utilization))}%`;
      $('perf-gpu-temp').textContent = gpu.temperature_c !== null ? `${gpu.temperature_c}°C` : '通用监控';
      const vramTxt = gpu.memory_total_mb > 0
        ? `显存 ${gpu.memory_used_mb} / ${gpu.memory_total_mb} MB`
        : (gpu.memory_used_mb > 0 ? `已用显存 ${gpu.memory_used_mb} MB` : '实时负载');
      $('perf-gpu-sub').textContent = `${vramTxt} · ${gpu.name}`;
    } else {
      $('perf-gpu-val').textContent = '—';
      $('perf-gpu-bar').style.width = '0%';
      $('perf-gpu-temp').textContent = '未支持采样';
      $('perf-gpu-sub').textContent = (gpu && gpu.name) ? gpu.name : '未检测到支持实时采样的显卡';
    }

    $('perf-disk-io').textContent = `读 ${io.disk_read_text} / 写 ${io.disk_write_text}`;
    $('perf-net-io').textContent = `↓ ${io.net_recv_text} / ↑ ${io.net_sent_text}`;

    // Push trend history
    pushPerfPoint(state.perfHistory.cpu, cpu.percent);
    pushPerfPoint(state.perfHistory.mem, mem.percent);
    if (gpu && gpu.available) {
      pushPerfPoint(state.perfHistory.gpu, gpu.utilization);
    } else if (state.perfGpuSeen) {
      pushPerfPoint(state.perfHistory.gpu, 0);
    }
    drawPerfChart();

    // Temperature Sensors Detail Card (diff-guarded to prevent DOM churn)
    const tempList = $('perf-temp-list');
    $('perf-temp-count').textContent = temps.available ? `${temps.sensors.length} 个传感器` : '未检测到';
    const tempHtml = (temps.available && temps.sensors.length)
      ? temps.sensors.map((s) => {
          const col = tempLevelColor[s.level] || '#30d158';
          const lbl = tempLevelText[s.level] || '正常';
          return `
            <div>
              <div class="disk-row-head">
                <span><strong>${escapeHtml(s.name)}</strong> <span style="font-size:11px;color:var(--muted);">${escapeHtml(s.source)}</span></span>
                <span style="display:inline-flex;align-items:center;gap:6px;">
                  <strong style="font-variant-numeric:tabular-nums;">${s.temp_c.toFixed(1)}°C</strong>
                  <span class="temp-pill ${s.level}">${lbl}</span>
                </span>
              </div>
              <div class="core-bar-track" style="height:6px;"><div class="core-bar-fill" style="width:${Math.min(100, Math.max(4, s.temp_c))}%;background:${col};"></div></div>
            </div>
          `;
        }).join('')
      : '<div style="font-size:12.5px;color:var(--muted);">未检测到可读温度传感器（显卡温度支持 NVIDIA 独显，主板温区取决于 BIOS/ACPI 开放情况）。</div>';
    if (state.perfLastHtml.temp !== tempHtml) {
      state.perfLastHtml.temp = tempHtml;
      tempList.innerHTML = tempHtml;
    }

    // RAM Detail Card (diff-guarded)
    const ramHw = mem.hardware || {};
    $('perf-ram-badge').textContent = mem.spec_text || '物理内存与页面文件';
    const mods = ramHw.modules || [];
    const modsHtml = mods.length
      ? `<div class="ram-module-list">${mods.map((m) => `
          <div class="ram-module-item">
            <div>
              <strong>${escapeHtml(m.capacity_text)}</strong>
              <span style="color:var(--muted);margin-left:6px;">${escapeHtml(m.type)}${m.speed_mhz ? ` · ${m.speed_mhz} MHz` : ''}</span>
            </div>
            <div class="ram-module-meta">${escapeHtml(m.manufacturer)} · ${escapeHtml(m.slot)}</div>
          </div>
        `).join('')}</div>`
      : '';
    const ramHtml = `
      <div class="ram-stat-grid">
        <div class="ram-stat-box">
          <div class="ram-stat-label">物理已用</div>
          <div class="ram-stat-val">${escapeHtml(mem.used_text)}</div>
        </div>
        <div class="ram-stat-box">
          <div class="ram-stat-label">物理可用</div>
          <div class="ram-stat-val">${escapeHtml(mem.available_text)}</div>
        </div>
        <div class="ram-stat-box">
          <div class="ram-stat-label">虚拟内存 (${(mem.swap_percent || 0).toFixed(0)}%)</div>
          <div class="ram-stat-val">${escapeHtml(mem.swap_used_text)} / ${escapeHtml(mem.swap_total_text)}</div>
        </div>
      </div>
      <div>
        <div class="disk-row-head">
          <span>物理内存占用</span>
          <span class="disk-row-sub">${escapeHtml(mem.used_text)} / ${escapeHtml(mem.total_text)} (${mem.percent.toFixed(1)}%)</span>
        </div>
        <div class="core-bar-track" style="height:6px;"><div class="core-bar-fill" style="width:${Math.min(100, mem.percent)}%;background:#8e5ef7;"></div></div>
      </div>
      ${modsHtml}
    `;
    if (state.perfLastHtml.ram !== ramHtml) {
      state.perfLastHtml.ram = ramHtml;
      $('perf-ram-detail').innerHTML = ramHtml;
    }

    // Per-core tiles
    const coresGrid = $('perf-cores-grid');
    $('perf-cores-count').textContent = `${cpu.per_core.length} 逻辑核心`;
    if (coresGrid.children.length !== cpu.per_core.length) {
      coresGrid.innerHTML = '';
      cpu.per_core.forEach((pct, idx) => {
        const tile = document.createElement('div');
        tile.className = 'core-tile';
        tile.innerHTML = `
          <div class="core-tile-top"><span>#${idx}</span><strong>${pct.toFixed(0)}%</strong></div>
          <div class="core-bar-track"><div class="core-bar-fill" style="width:${Math.min(100, pct)}%"></div></div>
        `;
        coresGrid.appendChild(tile);
      });
    } else {
      cpu.per_core.forEach((pct, idx) => {
        const tile = coresGrid.children[idx];
        if (!tile) return;
        tile.querySelector('strong').textContent = `${pct.toFixed(0)}%`;
        const bar = tile.querySelector('.core-bar-fill');
        bar.style.width = `${Math.min(100, pct)}%`;
        bar.style.background = pct >= 85 ? '#ff453a' : (pct >= 60 ? '#ff9f0a' : '#0a84ff');
      });
    }

    // Disks list (diff-guarded)
    const disksBox = $('perf-disks-list');
    $('perf-disks-count').textContent = `${snap.disks.length} 个分区`;
    const disksHtml = snap.disks.map((d) => {
      const color = d.percent >= 90 ? '#ff453a' : (d.percent >= 75 ? '#ff9f0a' : 'var(--accent-text)');
      return `
        <div>
          <div class="disk-row-head">
            <strong>${escapeHtml(d.mount)} <span style="font-weight:400;color:var(--muted);font-size:11.5px;">(${escapeHtml(d.fstype)})</span></strong>
            <span class="disk-row-sub">${escapeHtml(d.used_text)} / ${escapeHtml(d.total_text)} · 剩 ${escapeHtml(d.free_text)} (${d.percent.toFixed(0)}%)</span>
          </div>
          <div class="core-bar-track" style="height:6px;"><div class="core-bar-fill" style="width:${Math.min(100, d.percent)}%;background:${color};"></div></div>
        </div>
      `;
    }).join('');
    if (state.perfLastHtml.disks !== disksHtml) {
      state.perfLastHtml.disks = disksHtml;
      disksBox.innerHTML = disksHtml;
    }

    // Hardware summary (diff-guarded — only updates when static hardware info changes)
    const hwHtml = `
      <div>主机与系统：<strong>${escapeHtml(sys.hostname)} · ${escapeHtml(sys.os)}</strong></div>
      <div>处理器：<strong>${escapeHtml(cpu.name)}</strong></div>
      <div>显卡：<strong>${escapeHtml(gpu ? gpu.name : '未知')}</strong></div>
      <div>虚拟内存：<strong>${escapeHtml(mem.swap_used_text)} / ${escapeHtml(mem.swap_total_text)}</strong></div>
    `;
    if (state.perfLastHtml.hw !== hwHtml) {
      state.perfLastHtml.hw = hwHtml;
      $('perf-hw-meta').innerHTML = hwHtml;
    }

    // Top processes (diff-guarded)
    const tbody = $('perf-proc-body');
    const procsHtml = snap.processes.map((p) => `
      <tr>
        <td><div class="perf-proc-name" title="${escapeHtml(p.name)}">${escapeHtml(p.name)}</div></td>
        <td style="text-align:right;color:var(--muted);">${p.pid}</td>
        <td style="text-align:right;">${p.cpu_percent.toFixed(1)}%</td>
        <td style="text-align:right;font-weight:600;">${escapeHtml(p.memory_text)}</td>
      </tr>
    `).join('');
    if (state.perfLastHtml.procs !== procsHtml) {
      state.perfLastHtml.procs = procsHtml;
      tbody.innerHTML = procsHtml;
    }
  }

  function drawPerfChart() {
    const canvas = $('perf-canvas');
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    const w = Math.max(260, rect.width);
    const h = Math.max(140, rect.height);
    const dpr = window.devicePixelRatio || 1;
    const targetW = Math.round(w * dpr);
    const targetH = Math.round(h * dpr);
    if (canvas.width !== targetW || canvas.height !== targetH) {
      canvas.width = targetW;
      canvas.height = targetH;
    }
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);

    const { divider, muted } = state.themeColors;
    const left = 40, right = w - 10, top = 14, bottom = h - 18;

    ctx.font = '11px -apple-system, "Segoe UI", sans-serif';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    for (let i = 0; i <= 4; i++) {
      const y = top + ((bottom - top) * i) / 4;
      ctx.strokeStyle = divider;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(left, y);
      ctx.lineTo(right, y);
      ctx.stroke();
      ctx.fillStyle = muted;
      ctx.fillText(`${100 - i * 25}%`, left - 7, y);
    }

    const drawSeries = (arr, color, fillAlpha) => {
      if (arr.length < 2) return;
      const maxSlots = 60;
      const startIdx = maxSlots - arr.length;
      const pts = arr.map((v, idx) => [
        left + ((startIdx + idx) / (maxSlots - 1)) * (right - left),
        bottom - (Math.max(0, Math.min(100, v)) / 100) * (bottom - top),
      ]);
      ctx.beginPath();
      ctx.moveTo(pts[0][0], pts[0][1]);
      for (let i = 1; i < pts.length; i++) {
        const mx = (pts[i - 1][0] + pts[i][0]) / 2;
        const my = (pts[i - 1][1] + pts[i][1]) / 2;
        ctx.quadraticCurveTo(pts[i - 1][0], pts[i - 1][1], mx, my);
      }
      const last = pts[pts.length - 1];
      ctx.lineTo(last[0], last[1]);
      ctx.strokeStyle = color;
      ctx.lineWidth = 2.1;
      ctx.stroke();

      ctx.lineTo(last[0], bottom);
      ctx.lineTo(pts[0][0], bottom);
      ctx.closePath();
      ctx.save();
      ctx.globalAlpha = fillAlpha;
      ctx.fillStyle = color;
      ctx.fill();
      ctx.restore();
    };

    drawSeries(state.perfHistory.mem, '#8e5ef7', 0.10);
    if (state.perfGpuSeen) {
      drawSeries(state.perfHistory.gpu, '#ff9f0a', 0.10);
    }
    drawSeries(state.perfHistory.cpu, '#0a84ff', 0.14);
  }

  /* ---------- 2. Shortcuts Tool ---------- */
  function splitShortcutKeys(name) {
    return String(name).split(/\s*\+\s*/).filter(Boolean);
  }

  async function refreshShortcuts() {
    if (!api()) return;
    const res = await api().search_shortcuts($('sc-query').value, $('sc-category').value);
    $('sc-count').textContent = `找到 ${res.count} 条  /  共 ${res.total} 条`;
    const list = $('sc-list');
    if (!res.items.length) {
      list.innerHTML = '<div style="padding:22px 12px;color:var(--muted);">没有找到相关快捷键，试试更短的关键词或切换分类。</div>';
      return;
    }
    list.innerHTML = res.items.map((rec, idx) => {
      const kbdHtml = rec.name.includes('+')
        ? splitShortcutKeys(rec.name).map((k) => `<kbd class="apple-kbd">${escapeHtml(k)}</kbd>`).join('<span style="color:var(--muted);font-size:11px;">+</span>')
        : `<kbd class="apple-kbd">${escapeHtml(rec.name)}</kbd>`;
      const safeName = escapeHtml(rec.name);
      return `
        <div class="shortcut-card${idx >= 12 ? ' deferred' : ''}">
          <div class="shortcut-main">
            <div class="shortcut-title">${escapeHtml(rec.title)}</div>
            <div class="kbd-row">${kbdHtml}</div>
            <div class="shortcut-note">${escapeHtml(rec.category)} · ${escapeHtml(rec.note)}</div>
          </div>
          <button type="button" class="btn btn-sm" data-copy-shortcut="${safeName}">复制</button>
        </div>
      `;
    }).join('');
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  /* ---------- 3. Hosts Tool ---------- */
  let hostsLoadedText = '';
  let hostsPollTimer = null;

  function setHostsDirty(dirty) {
    $('hosts-dirty-badge').style.display = dirty ? '' : 'none';
    if (api()) api().hosts_set_dirty(dirty);
  }

  function setHostsBusy(busy) {
    ['hosts-save-btn', 'hosts-reload-btn', 'hosts-clear-btn', 'hosts-restore-btn', 'hosts-change-dir-btn', 'hosts-editor'].forEach((id) => {
      $(id).disabled = busy;
    });
  }

  async function reloadHosts(first = false) {
    if (!api()) return;
    if (!first && $('hosts-editor').value !== hostsLoadedText) {
      const ok = await askConfirm('重新加载', '放弃尚未保存的 hosts 编辑内容？');
      if (!ok) return;
    }
    const res = await api().hosts_load();
    $('hosts-backup-dir').textContent = res.backup_dir || '';
    if (res.ok) {
      hostsLoadedText = res.content;
      $('hosts-editor').value = res.content;
      $('hosts-status').textContent = res.status;
      setHostsDirty(false);
    } else {
      await showAlert('读取失败', res.error);
    }
  }

  async function saveHostsContent(customContent = null, confirmTitle = '确认写入 hosts', confirmMsg = '将修改系统 hosts，原文件会自动备份。继续？') {
    if (!api()) return;
    const content = customContent !== null ? customContent : $('hosts-editor').value;
    const check = await api().hosts_check_before_save(content);
    if (!check.ok) {
      await showAlert('保存失败', check.error);
      return;
    }
    if (check.no_change) {
      $('hosts-status').textContent = check.status;
      if (customContent !== null) {
        hostsLoadedText = content;
        $('hosts-editor').value = content;
      }
      setHostsDirty(false);
      return;
    }
    const ok = await askConfirm(confirmTitle, confirmMsg);
    if (!ok) return;
    const started = await api().hosts_save_confirmed(content);
    if (!started.ok) {
      await showAlert('保存失败', started.error);
      return;
    }
    setHostsBusy(true);
    $('hosts-status').textContent = started.status;
    clearInterval(hostsPollTimer);
    hostsPollTimer = setInterval(async () => {
      const p = await api().hosts_poll();
      if (!p.busy && p.done) {
        clearInterval(hostsPollTimer);
        setHostsBusy(false);
        $('hosts-status').textContent = p.status;
        if (p.ok) {
          if (typeof p.content === 'string') {
            hostsLoadedText = p.content;
            $('hosts-editor').value = p.content;
          }
          setHostsDirty(false);
          showToast('Hosts 已保存并刷新 DNS');
        } else {
          await showAlert('写入失败', p.error);
        }
      }
    }, 380);
  }

  /* ---------- 4. Speedtest Chart & Controller ---------- */
  function drawSpeedChart() {
    const canvas = $('speed-canvas');
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(260, rect.width || 640);
    const h = Math.max(130, rect.height || 165);
    const dpr = window.devicePixelRatio || 1;
    const targetW = Math.round(w * dpr);
    const targetH = Math.round(h * dpr);
    if (canvas.width !== targetW || canvas.height !== targetH) {
      canvas.width = targetW;
      canvas.height = targetH;
    }
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);

    const { divider, muted, accent } = state.themeColors;

    const allVals = [...state.speedSamples.download, ...state.speedSamples.upload];
    const maxVal = Math.max(10, ...allVals) * 1.15;
    const left = 46, right = w - 12, top = 16, bottom = h - 20;

    ctx.font = '11px -apple-system, "Segoe UI", sans-serif';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    for (let i = 0; i < 4; i++) {
      const y = top + ((bottom - top) * i) / 3;
      ctx.strokeStyle = divider;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(left, y);
      ctx.lineTo(right, y);
      ctx.stroke();
      ctx.fillStyle = muted;
      ctx.fillText(Math.round(maxVal * (1 - i / 3)).toString(), left - 8, y);
    }

    const drawSeries = (arr, stroke, fillAlpha) => {
      if (arr.length < 2) return;
      const pts = arr.map((v, idx) => [
        left + (idx / Math.max(1, arr.length - 1)) * (right - left),
        bottom - (v / maxVal) * (bottom - top),
      ]);
      ctx.beginPath();
      ctx.moveTo(pts[0][0], pts[0][1]);
      for (let i = 1; i < pts.length; i++) {
        const mx = (pts[i - 1][0] + pts[i][0]) / 2;
        const my = (pts[i - 1][1] + pts[i][1]) / 2;
        ctx.quadraticCurveTo(pts[i - 1][0], pts[i - 1][1], mx, my);
      }
      const last = pts[pts.length - 1];
      ctx.lineTo(last[0], last[1]);
      ctx.strokeStyle = stroke;
      ctx.lineWidth = 2.2;
      ctx.stroke();

      if (fillAlpha) {
        ctx.lineTo(last[0], bottom);
        ctx.lineTo(pts[0][0], bottom);
        ctx.closePath();
        ctx.save();
        ctx.globalAlpha = fillAlpha;
        ctx.fillStyle = stroke;
        ctx.fill();
        ctx.restore();
      }
    };

    drawSeries(state.speedSamples.download, accent, 0.12);
    drawSeries(state.speedSamples.upload, muted, 0.06);

    if (!allVals.length) {
      ctx.fillStyle = muted;
      ctx.textAlign = 'center';
      ctx.font = '12.5px "Microsoft YaHei UI", sans-serif';
      ctx.fillText('开始测试后显示实时速度曲线', (left + right) / 2, (top + bottom) / 2);
    }
  }

  /* ---------- 5. Network Info ---------- */
  async function refreshNetworkInfo() {
    if (!api()) return;
    const online = $('ni-online-check').checked;
    const started = await api().netinfo_refresh(online);
    if (!started.ok) return;
    $('ni-refresh-btn').disabled = true;
    $('ni-copy-all-btn').disabled = true;
    $('ni-online-check').disabled = true;
    $('ni-adapters-box').innerHTML = '';

    clearInterval(state.netPollTimer);
    const pollOnce = async () => {
      const snap = await api().netinfo_poll();
      $('ni-ip4').textContent = snap.ipv4;
      $('ni-ip6').textContent = snap.ipv6;
      $('ni-geo4').textContent = snap.geo4;
      $('ni-geo6').textContent = snap.geo6;
      $('ni-status').textContent = snap.status || '';

      const bindCopy = (btnId, ok, val, title) => {
        const b = $(btnId);
        b.disabled = !ok;
        b.onclick = ok ? () => copyText(val, `已复制：${title}`) : null;
      };
      bindCopy('ni-copy-ip4', snap.ipv4_ok, snap.ipv4, '公网 IPv4');
      bindCopy('ni-copy-ip6', snap.ipv6_ok, snap.ipv6, '公网 IPv6');
      bindCopy('ni-copy-geo4', snap.geo4_ok, snap.geo4_raw, 'IPv4 归属地');
      bindCopy('ni-copy-geo6', snap.geo6_ok, snap.geo6_raw, 'IPv6 归属地');

      if (snap.local && !$('ni-adapters-box').dataset.rendered) {
        $('ni-adapters-box').dataset.rendered = '1';
        renderAdaptersDom(snap.local);
      } else if (snap.local_error && !$('ni-adapters-box').dataset.rendered) {
        $('ni-adapters-box').dataset.rendered = '1';
        $('ni-adapters-box').innerHTML = `<div class="glass-card" style="color:var(--muted);">本地信息读取失败：${escapeHtml(snap.local_error)}</div>`;
      }

      if (!snap.loading) {
        clearInterval(state.netPollTimer);
        state.netCopyAll = snap.copy_all || '';
        $('ni-refresh-btn').disabled = false;
        $('ni-copy-all-btn').disabled = !state.netCopyAll;
        $('ni-online-check').disabled = false;
      }
    };
    delete $('ni-adapters-box').dataset.rendered;
    await pollOnce();
    state.netPollTimer = setInterval(pollOnce, 220);
  }

  function renderAdaptersDom(local) {
    const box = $('ni-adapters-box');
    box.innerHTML = '';
    const makeTableCard = (heading, rows) => {
      const card = document.createElement('div');
      card.className = 'glass-card';
      if (heading) {
        const h = document.createElement('div');
        h.style.cssText = 'font-size:13.5px;font-weight:600;margin-bottom:8px;';
        h.textContent = heading;
        card.appendChild(h);
      }
      const tbl = document.createElement('table');
      tbl.className = 'kv-table';
      rows.forEach((r) => {
        const copyable = r.copyable !== false && !['未分配', '未配置', '未提供', '未检测到', '未知', ''].includes(r.value);
        const tr = document.createElement('tr');
        tr.innerHTML = `
          <td class="kv-key">${escapeHtml(r.title)}</td>
          <td class="kv-val selectable">${escapeHtml(r.value)}</td>
          <td style="width:58px;text-align:right;"><button type="button" class="btn btn-sm" ${copyable ? '' : 'disabled'}>复制</button></td>
        `;
        if (copyable) {
          tr.querySelector('button').addEventListener('click', () => copyText(r.value, `已复制：${r.title}`));
        }
        tbl.appendChild(tr);
      });
      card.appendChild(tbl);
      return card;
    };

    box.appendChild(makeTableCard('本机概览', local.host_rows));
    if (!local.adapters.length) {
      const empty = document.createElement('div');
      empty.className = 'glass-card';
      empty.style.color = 'var(--muted)';
      empty.textContent = '未检测到可显示的网卡。';
      box.appendChild(empty);
      return;
    }
    local.adapters.forEach((ad) => box.appendChild(makeTableCard(ad.name, ad.rows)));
  }

  /* ---------- 9. Time Tools & Smooth Analog Clock ---------- */
  function selectTimeTab(tabName) {
    state.activeTimeTab = tabName;
    document.querySelectorAll('#time-tab-seg .seg-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.val === tabName);
    });
    document.querySelectorAll('.time-subview').forEach((v) => {
      v.style.display = v.dataset.tab === tabName ? '' : 'none';
    });
    if (tabName === '动态时钟' || tabName === '世界时钟') {
      pollClockSnapshot();
    }
  }

  function formatDurationMs(totalMs) {
    const total = Math.max(0, Math.floor(totalMs));
    const ms = total % 1000;
    const sec = Math.floor(total / 1000) % 60;
    const min = Math.floor(total / 60000) % 60;
    const hr = Math.floor(total / 3600000);
    const pad2 = (n) => String(n).padStart(2, '0');
    const pad3 = (n) => String(n).padStart(3, '0');
    return `${pad2(hr)}:${pad2(min)}:${pad2(sec)}.${pad3(ms)}`;
  }

  function formatClockMs(baseMs, elapsedMs) {
    const dayMs = 86400000;
    const total = ((Math.floor(baseMs + elapsedMs) % dayMs) + dayMs) % dayMs;
    const ms = total % 1000;
    const sec = Math.floor(total / 1000) % 60;
    const min = Math.floor(total / 60000) % 60;
    const hr = Math.floor(total / 3600000) % 24;
    const pad2 = (n) => String(n).padStart(2, '0');
    const pad3 = (n) => String(n).padStart(3, '0');
    return `${pad2(hr)}:${pad2(min)}:${pad2(sec)}.${pad3(ms)}`;
  }

  async function pollClockSnapshot() {
    if (!api()) return;
    const snap = await api().clock_snapshot($('analog-city').value, state.worldCities);
    state.clockSnap = snap.analog;
    state.worldSnap = snap.world || [];
    state.clockSnapAt = performance.now();
    $('time-sync-msg').textContent = snap.sync_message;
    $('time-sync-btn').disabled = snap.sync_pending;
    $('analog-digital').textContent = snap.analog.digital;
    $('analog-date').textContent = snap.analog.date;
    renderWorldCards(state.worldSnap);
    drawAnalogClock();
  }

  function renderWorldCards(cards) {
    const grid = $('world-cards-grid');
    if (grid.children.length !== cards.length) {
      grid.innerHTML = '';
      cards.forEach((c) => {
        const div = document.createElement('div');
        div.className = 'glass-card city-card';
        div.style.marginBottom = '0';
        div.dataset.city = c.city;
        div.innerHTML = `
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <strong style="font-size:15px;">${escapeHtml(c.city)}</strong>
            <button type="button" class="btn btn-icon" aria-label="移除 ${escapeHtml(c.city)}" style="border:0;background:transparent;">×</button>
          </div>
          <div class="city-time">${escapeHtml(c.time)}</div>
          <div class="city-date" style="font-size:12.5px;color:var(--muted);">${escapeHtml(c.date)}</div>
          <div class="city-zone" style="font-size:11.5px;color:var(--muted);margin-top:2px;">${escapeHtml(c.zone)}</div>
        `;
        div.querySelector('button').addEventListener('click', () => {
          state.worldCities = state.worldCities.filter((x) => x !== c.city);
          pollClockSnapshot();
        });
        grid.appendChild(div);
      });
      return;
    }
    cards.forEach((c, idx) => {
      const card = grid.children[idx];
      if (!card) return;
      card.querySelector('.city-time').textContent = c.time;
      card.querySelector('.city-date').textContent = c.date;
      card.querySelector('.city-zone').textContent = c.zone;
    });
  }

  function drawAnalogClock() {
    const canvas = $('analog-canvas');
    if (!canvas || !state.clockSnap) return;
    const ctx = canvas.getContext('2d');
    const size = canvas.width;
    const cx = size / 2, cy = size / 2;
    const r = size * 0.45;
    ctx.clearRect(0, 0, size, size);

    const styles = getComputedStyle(document.documentElement);
    const surface = styles.getPropertyValue('--win-bg').trim() || '#ffffff';
    const border = styles.getPropertyValue('--border').trim() || '#e5e5ea';
    const fg = styles.getPropertyValue('--fg').trim() || '#1d1d1f';
    const muted = styles.getPropertyValue('--muted').trim() || '#6e6e73';

    const elapsedSec = (performance.now() - state.clockSnapAt) / 1000;
    const baseSec = state.clockSnap.second + state.clockSnap.microsecond / 1e6 + elapsedSec;
    const sec = baseSec % 60;
    const min = (state.clockSnap.minute + baseSec / 60) % 60;
    const hr = (state.clockSnap.hour % 12) + min / 60;

    // Dial circle
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.fillStyle = surface;
    ctx.fill();
    ctx.lineWidth = 3;
    ctx.strokeStyle = border;
    ctx.stroke();

    // Ticks
    for (let i = 0; i < 60; i++) {
      const ang = (i * 6 * Math.PI) / 180;
      const major = i % 5 === 0;
      const r1 = r * (major ? 0.86 : 0.915);
      const r2 = r * 0.965;
      ctx.beginPath();
      ctx.moveTo(cx + Math.sin(ang) * r1, cy - Math.cos(ang) * r1);
      ctx.lineTo(cx + Math.sin(ang) * r2, cy - Math.cos(ang) * r2);
      ctx.strokeStyle = major ? fg : muted;
      ctx.globalAlpha = major ? 0.85 : 0.35;
      ctx.lineWidth = major ? 3.4 : 1.6;
      ctx.lineCap = 'round';
      ctx.stroke();
    }
    ctx.globalAlpha = 1;

    // Numerals
    ctx.fillStyle = fg;
    ctx.font = `600 ${Math.round(r * 0.135)}px -apple-system, "Segoe UI", sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    for (let n = 1; n <= 12; n++) {
      const ang = (n * 30 * Math.PI) / 180;
      ctx.fillText(String(n), cx + Math.sin(ang) * r * 0.73, cy - Math.cos(ang) * r * 0.73);
    }

    const drawHand = (deg, len, back, width, color) => {
      const rad = (deg * Math.PI) / 180;
      ctx.beginPath();
      ctx.moveTo(cx - Math.sin(rad) * r * back, cy + Math.cos(rad) * r * back);
      ctx.lineTo(cx + Math.sin(rad) * r * len, cy - Math.cos(rad) * r * len);
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      ctx.lineCap = 'round';
      ctx.stroke();
    };

    drawHand(hr * 30, 0.50, 0.11, r * 0.044, fg);
    drawHand(min * 6, 0.71, 0.12, r * 0.028, fg);
    drawHand(sec * 6, 0.85, 0.15, r * 0.013, '#ff3b30');

    ctx.beginPath();
    ctx.arc(cx, cy, r * 0.036, 0, Math.PI * 2);
    ctx.fillStyle = '#ff3b30';
    ctx.fill();
  }

  /* ---------- 10. Random Lottery & Fullscreen Presentation Stage ---------- */
  function collectLotteryPayload() {
    return {
      mode: state.lotMode,
      names_text: $('lot-names-input').value,
      start: $('lot-start').value,
      end: $('lot-end').value,
      pad_zero: $('lot-pad-zero').checked,
      count: $('lot-count').value,
      exclude: $('lot-exclude').checked,
      event: $('lot-event').value,
      prize: $('lot-prize').value,
      wheel_equal: $('wheel-equal-check').checked,
      wheel_exclude: $('wheel-exclude-check').checked,
      wheel_rows: state.wheelRows.map((r) => ({ name: r.name, weight: r.weight })),
    };
  }

  let inspectTimer = null;
  function queueLotteryInspect() {
    state.lotErrorMsg = '';
    clearTimeout(inspectTimer);
    inspectTimer = setTimeout(inspectLottery, 50);
  }

  async function inspectLottery() {
    if (!api()) return;
    const data = await api().lottery_inspect(collectLotteryPayload());
    state.lotInspectData = data;
    $('lot-counts').textContent = data.summary || '';
    state.lotRoundsByMode[state.lotMode] = data.rounds || 0;
    state.lotWinnersByMode[state.lotMode] = data.winners || [];
    state.lotAllHistory = data.all_history || [];
    if (state.lotMode === '轮盘抽奖') {
      state.lotWheelHistory = data.history || [];
      if (state.lotState !== 'rolling' && state.lotState !== 'revealing') {
        state.wheelSlices = data.slices || [];
      }
      (data.pcts || []).forEach((p, idx) => {
        if (state.wheelRows[idx]) state.wheelRows[idx].pct = p;
      });
      updateWheelRowPcts();
    }
    renderLotteryHistoryOutput();
    renderLotteryStage();
  }

  function renderWheelRows() {
    const box = $('wheel-rows-box');
    box.innerHTML = '';
    const equal = $('wheel-equal-check').checked;
    const locked = state.lotState === 'rolling' || state.lotState === 'revealing';
    state.wheelRows.forEach((row, idx) => {
      const div = document.createElement('div');
      div.className = 'wheel-row';
      div.innerHTML = `
        <input type="text" class="input wheel-name-in" style="height:33px;" placeholder="选项名称">
        <input type="text" class="input center wheel-weight-in" style="height:33px;" placeholder="比例">
        <span class="wheel-pct">${escapeHtml(row.pct || '—')}</span>
        <button type="button" class="btn btn-icon" style="border:0;background:transparent;" aria-label="删除选项">×</button>
      `;
      const nameIn = div.querySelector('.wheel-name-in');
      const weightIn = div.querySelector('.wheel-weight-in');
      const delBtn = div.querySelector('button');
      nameIn.value = row.name;
      weightIn.value = equal ? '1' : row.weight;
      nameIn.disabled = locked;
      weightIn.disabled = locked || equal;
      delBtn.disabled = locked;

      nameIn.addEventListener('input', () => {
        row.name = nameIn.value;
        state.wheelHighlight = null;
        queueLotteryInspect();
      });
      weightIn.addEventListener('input', () => {
        row.weight = weightIn.value;
        row.savedWeight = weightIn.value;
        state.wheelHighlight = null;
        queueLotteryInspect();
      });
      delBtn.addEventListener('click', () => {
        if (state.wheelRows.length <= 1) {
          $('lot-status').textContent = '轮盘至少保留 1 个选项。';
          return;
        }
        state.wheelRows.splice(idx, 1);
        state.wheelHighlight = null;
        renderWheelRows();
        inspectLottery();
      });
      box.appendChild(div);
    });
  }

  function updateWheelRowPcts() {
    const els = $('wheel-rows-box').querySelectorAll('.wheel-pct');
    state.wheelRows.forEach((r, i) => {
      if (els[i]) els[i].textContent = r.pct || '—';
    });
  }

  function renderPresetPills() {
    const bar = $('lot-presets-bar');
    bar.innerHTML = '';
    const locked = state.lotState === 'rolling' || state.lotState === 'revealing';
    state.lotPresets.forEach((item, idx) => {
      const done = item.drawn >= item.count;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'prize-pill' + (idx === state.lotActivePreset ? ' active' : '') + (done ? ' done' : '');
      btn.disabled = locked;
      btn.textContent = `${done ? '✓ ' : ''}${item.name}  ${item.drawn}/${item.count}`;
      btn.addEventListener('click', () => selectLotteryPreset(idx, false));
      bar.appendChild(btn);
    });
  }

  function selectLotteryPreset(index, silent = false) {
    if (state.lotState === 'rolling' || state.lotState === 'revealing') return;
    if (index < 0 || index >= state.lotPresets.length) return;
    state.lotActivePreset = index;
    const item = state.lotPresets[index];
    $('lot-prize').value = item.name;
    const rem = item.count - item.drawn;
    $('lot-count').value = String(rem > 0 ? rem : item.count);

    // Immediately transition ALL modes to ready/idle state for the new prize!
    state.lotPendingByMode['名单抽奖'] = true;
    state.lotPendingByMode['数字抽奖'] = true;
    state.lotPendingByMode['轮盘抽奖'] = true;
    state.lotState = 'idle';
    state.lotErrorMsg = '';
    state.wheelHighlight = null;
    state.lotPage = 0;

    renderPresetPills();
    if (!silent) {
      $('lot-status').textContent = rem > 0
        ? `已切换至 ${item.name}（剩余 ${rem}/${item.count} 名）。`
        : `${item.name} 已抽满 ${item.drawn}/${item.count} 名，仍可继续加抽。`;
    }
    inspectLottery();
    if (state.lotFullscreen && document.activeElement) {
      document.activeElement.blur();
    }
  }

  function nextLotteryPreset() {
    if (state.lotState === 'rolling' || state.lotState === 'revealing' || !state.lotPresets.length) return;
    const total = state.lotPresets.length;
    const start = state.lotActivePreset === null ? 0 : (state.lotActivePreset + 1) % total;
    let chosen = start;
    for (let off = 0; off < total; off++) {
      const idx = (start + off) % total;
      if (state.lotPresets[idx].drawn < state.lotPresets[idx].count) {
        chosen = idx;
        break;
      }
    }
    selectLotteryPreset(chosen, false);
  }

  function setLotteryLocked(locked) {
    const ids = [
      'lot-import-btn', 'lot-clear-names-btn', 'lot-names-input',
      'lot-start', 'lot-end', 'lot-pad-zero', 'lot-count', 'lot-exclude',
      'lot-event', 'lot-prize', 'lot-manage-presets-btn', 'lot-auto', 'lot-sound',
      'lot-reset-btn', 'lot-next-prize-btn', 'fs-next-prize-btn',
      'wheel-add-btn', 'wheel-batch-btn', 'wheel-clear-btn', 'wheel-default-btn',
      'wheel-equal-check', 'wheel-exclude-check',
    ];
    ids.forEach((id) => { if ($(id)) $(id).disabled = locked; });
    document.querySelectorAll('#lot-mode-seg .seg-btn').forEach((b) => { b.disabled = locked; });
    renderPresetPills();
    if (state.lotMode === '轮盘抽奖') renderWheelRows();
  }

  let currentPreviewValues = [];

  async function toggleLotteryDraw() {
    if (state.lotState === 'rolling') {
      await stopLotteryRoll();
    } else if (state.lotState !== 'revealing') {
      await startLotteryRoll();
    }
  }

  async function startLotteryRoll() {
    if (!api() || state.lotState === 'rolling' || state.lotState === 'revealing') return;
    const res = await api().lottery_start(collectLotteryPayload());
    if (!res.ok) {
      state.lotErrorMsg = res.error;
      $('lot-status').textContent = res.error;
      renderLotteryStage();
      return;
    }
    state.lotErrorMsg = '';
    state.lotState = 'rolling';
    state.lotPage = 0;
    state.wheelHighlight = null;
    if (state.lotMode === '轮盘抽奖') {
      state.wheelSlices = res.slices || [];
    } else {
      currentPreviewValues = res.preview || [];
    }
    setLotteryLocked(true);
    $('lot-status').textContent = '滚动中，点击停止或按空格键开奖。';

    const autoSec = parseInt($('lot-auto').value, 10) || 0;
    clearTimeout(state.lotAutoTimer);
    if (autoSec > 0) {
      state.lotAutoDeadline = performance.now() + autoSec * 1000;
      state.lotAutoTimer = setTimeout(() => stopLotteryRoll(), autoSec * 1000);
    } else {
      state.lotAutoDeadline = null;
    }

    renderLotteryStage();
    state.lotSpinSeq += 1;
    if (state.lotMode === '轮盘抽奖') {
      startWheelSpinLoop();
    } else {
      scheduleCardSpin(85, 0, state.lotSpinSeq);
    }
  }

  function scheduleCardSpin(delay, decelStep = 0, seq = state.lotSpinSeq) {
    clearTimeout(state.lotSpinTimer);
    state.lotSpinTimer = setTimeout(async () => {
      if (seq !== state.lotSpinSeq) return;
      if (state.lotState !== 'rolling' && state.lotState !== 'revealing') return;
      const res = await api().lottery_spin();
      if (seq !== state.lotSpinSeq) return;
      if (!res.ok) {
        if (res.error) $('lot-status').textContent = res.error;
        state.lotState = 'idle';
        setLotteryLocked(false);
        renderLotteryStage();
        return;
      }
      currentPreviewValues = res.preview || [];
      renderLotteryStage();
      if (state.lotState === 'rolling') {
        scheduleCardSpin(85, 0, seq);
      } else if (decelStep < 5) {
        scheduleCardSpin(105 + decelStep * 55, decelStep + 1, seq);
      } else {
        await revealLottery();
      }
    }, delay);
  }

  function startWheelSpinLoop() {
    cancelAnimationFrame(state.wheelAnimId);
    const tick = () => {
      if (state.lotState !== 'rolling') return;
      state.wheelAngle = (state.wheelAngle + 10.5) % 360;
      renderLotteryStage();
      state.wheelAnimId = requestAnimationFrame(tick);
    };
    state.wheelAnimId = requestAnimationFrame(tick);
  }

  async function stopLotteryRoll() {
    if (state.lotState !== 'rolling' || !api()) return;
    state.lotSpinSeq += 1;
    const seq = state.lotSpinSeq;
    clearTimeout(state.lotAutoTimer);
    clearTimeout(state.lotSpinTimer);
    cancelAnimationFrame(state.wheelAnimId);
    state.lotAutoDeadline = null;

    const res = await api().lottery_stop();
    if (!res.ok || seq !== state.lotSpinSeq) return;
    state.lotState = 'revealing';
    $('lot-status').textContent = '正在揭晓…';
    renderLotteryStage();

    if (state.lotMode === '轮盘抽奖') {
      const targetMod = (90 - res.target_angle_rel + 3600) % 360;
      const delta = (targetMod - (state.wheelAngle % 360) + 360) % 360;
      const startAngle = state.wheelAngle;
      const endAngle = startAngle + 1080 + delta;
      const t0 = performance.now();
      const dur = 1480;
      const decel = (now) => {
        if (state.lotState !== 'revealing' || seq !== state.lotSpinSeq) return;
        const t = Math.min(1, (now - t0) / dur);
        const ease = 1 - Math.pow(1 - t, 3);
        state.wheelAngle = startAngle + (endAngle - startAngle) * ease;
        renderLotteryStage();
        if (t < 1) {
          state.wheelAnimId = requestAnimationFrame(decel);
        } else {
          state.wheelAngle = endAngle % 360;
          revealLottery();
        }
      };
      state.wheelAnimId = requestAnimationFrame(decel);
    } else {
      scheduleCardSpin(105, 0, seq);
    }
  }

  async function revealLottery() {
    if (!api()) return;
    const res = await api().lottery_reveal(state.lotActivePreset, $('lot-sound').checked);
    setLotteryLocked(false);
    if (!res.ok) {
      state.lotState = 'idle';
      if (res.error) $('lot-status').textContent = res.error;
      renderLotteryStage();
      return;
    }
    state.lotState = 'finished';
    state.lotPendingByMode[state.lotMode] = false;
    state.lotWinnersByMode[state.lotMode] = res.winners;
    state.lotRoundsByMode[state.lotMode] = res.rounds;
    state.lotAllHistory = res.all_history;
    state.lotPresets = res.presets;
    if (state.lotMode === '轮盘抽奖') {
      state.lotWheelHistory = res.wheel_history;
      state.wheelHighlight = res.wheel_highlight;
    }
    if (res.next_remaining !== null && res.next_remaining !== undefined) {
      $('lot-count').value = String(res.next_remaining);
    }
    renderPresetPills();

    if (state.lotMode === '轮盘抽奖') {
      $('lot-status').textContent = `第 ${res.rounds} 轮 · 抽中：${res.winners[0]}`;
    } else {
      const unit = state.lotMode === '数字抽奖' ? '个号码' : '人';
      $('lot-status').textContent = `第 ${res.rounds} 轮 · 已抽出 ${res.winners.length} ${unit}`;
    }

    // Subtle minimalist border pulse celebration
    $('lot-inline-stage').classList.add('celebrate');
    setTimeout(() => $('lot-inline-stage').classList.remove('celebrate'), 850);

    await inspectLottery();
  }

  async function cancelLotteryRoll() {
    state.lotSpinSeq += 1;
    clearTimeout(state.lotAutoTimer);
    clearTimeout(state.lotSpinTimer);
    cancelAnimationFrame(state.wheelAnimId);
    state.lotAutoDeadline = null;
    if (api()) await api().lottery_cancel();
    state.lotState = 'idle';
    setLotteryLocked(false);
    $('lot-status').textContent = '本轮已取消，未生成新的中奖记录。';
    renderLotteryStage();
  }

  function getActiveCopyLines() {
    if (state.lotHistoryView === 'all') {
      return state.lotAllHistory.map(
        (r) => `第 ${r.round} 轮 · ${r.time} · ${r.mode} · ${r.event} / ${r.prize}：${r.winners.join('、')}`
      );
    }
    if (state.lotMode === '轮盘抽奖') return [...state.lotWheelHistory];
    return [...(state.lotWinnersByMode[state.lotMode] || [])];
  }

  function renderLotteryHistoryOutput() {
    const box = $('lot-output');
    if (state.lotHistoryView === 'all') {
      box.textContent = state.lotAllHistory
        .map((r) => `[${r.time}] 第 ${r.round} 轮（${r.mode} · ${r.prize}）：${r.winners.join('、')}`)
        .join('\n');
    } else if (state.lotMode === '轮盘抽奖') {
      box.textContent = state.lotWheelHistory.map((v, i) => `第 ${i + 1} 轮：${v}`).join('\n');
    } else {
      const w = state.lotWinnersByMode[state.lotMode] || [];
      box.textContent = w.map((v, i) => `${i + 1}. ${v}`).join('\n');
    }
    const hasCopy = getActiveCopyLines().length > 0 && state.lotState !== 'rolling' && state.lotState !== 'revealing';
    $('lot-copy-btn').disabled = !hasCopy;
    $('lot-export-btn').disabled = state.lotAllHistory.length === 0 || state.lotState === 'rolling' || state.lotState === 'revealing';
    $('fs-copy-btn').disabled = !(state.lotWinnersByMode[state.lotMode] || []).length || state.lotState === 'rolling' || state.lotState === 'revealing';
  }

  function renderCardsGrid(container, values, isFullscreen, promptObj) {
    container.innerHTML = '';
    if (!values || !values.length) {
      container.style.gridTemplateColumns = '1fr';
      const p = promptObj || { headline: '准备抽奖', subline: '点击舞台或按空格键开始', ready: true };
      const card = document.createElement('div');
      card.className = 'stage-idle-card';
      card.innerHTML = `
        <div class="stage-idle-head ${p.ready ? '' : 'muted'}">${escapeHtml(p.headline)}</div>
        <div class="stage-idle-sub">${escapeHtml(p.subline)}</div>
      `;
      container.appendChild(card);
      return { pages: 1 };
    }

    const PAGE_SIZE = 12;
    const pages = Math.max(1, Math.ceil(values.length / PAGE_SIZE));
    state.lotPage = Math.min(state.lotPage, pages - 1);
    const visible = values.slice(state.lotPage * PAGE_SIZE, (state.lotPage + 1) * PAGE_SIZE);
    const n = visible.length;
    const cols = n === 1 ? 1 : n <= 4 ? 2 : (n === 5 || n === 6 || n === 9) ? 3 : (n === 10 && window.innerWidth >= 1000) ? 5 : 4;
    const rows = Math.ceil(n / cols);
    container.style.gridTemplateColumns = `repeat(${cols}, minmax(0, 1fr))`;

    const maxLen = Math.max(1, ...visible.map((v) => String(v).length));
    let fontPx;
    if (isFullscreen) {
      const availH = Math.max(240, window.innerHeight - 250) / rows;
      const availW = Math.max(300, window.innerWidth - 100) / cols;
      fontPx = Math.max(18, Math.min(112, Math.round(availH * 0.42), Math.round((availW - 28) / Math.max(1.4, maxLen * 0.95))));
    } else {
      fontPx = Math.max(15, Math.min(44, Math.round(110 / rows), Math.round(520 / cols / Math.max(1.6, maxLen))));
    }

    visible.forEach((val) => {
      const c = document.createElement('div');
      c.className = 'winner-card';
      c.style.fontSize = `${fontPx}px`;
      c.textContent = String(val);
      container.appendChild(c);
    });
    return { pages };
  }

  function drawWheelCanvas(canvas, slices, angleDeg, highlightIdx, isFinished) {
    if (!canvas) return;
    const dpr = window.devicePixelRatio || 1;
    let cssSize;
    if (canvas.id === 'fs-wheel-canvas') {
      const wrap = $('fs-wheel-wrap');
      const rect = wrap.getBoundingClientRect();
      cssSize = Math.max(220, Math.min((rect.width || 600) - 24, (rect.height || 520) - 16));
      canvas.style.width = `${cssSize}px`;
      canvas.style.height = `${cssSize}px`;
    } else {
      cssSize = 280;
    }
    canvas.width = Math.round(cssSize * dpr);
    canvas.height = Math.round(cssSize * dpr);
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, cssSize, cssSize);

    const pal = state.themesMap[state.currentTheme] || state.themesMap['极简白'];
    const sliceFills = pal.wheel_slices || ['#ffffff', '#f4f4f6', '#e9eaee', '#f9f9fb'];
    const fg = pal.fg;
    const primaryBg = pal.primary_bg;
    const primaryFg = pal.primary_fg;
    const border = pal.appearance === 'dark' ? '#3a3e4a' : '#d5d8e0';

    const cx = cssSize / 2, cy = cssSize / 2;
    const r = cssSize * 0.455;
    canvas._wheelGeom = { cx, cy, r };

    const total = slices.reduce((acc, s) => acc + Number(s.weight || 0), 0);
    if (!slices.length || total <= 0) {
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.fillStyle = sliceFills[1];
      ctx.fill();
      ctx.strokeStyle = border;
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.fillStyle = pal.muted;
      ctx.font = `600 ${Math.round(r * 0.13)}px "Microsoft YaHei UI", sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('请添加有效轮盘选项', cx, cy);
      return;
    }

    let cumDeg = 0;
    slices.forEach((s, i) => {
      const extDeg = (360 * Number(s.weight)) / total;
      const startRad = -((angleDeg + cumDeg) * Math.PI) / 180;
      const endRad = -((angleDeg + cumDeg + extDeg) * Math.PI) / 180;
      const isWin = isFinished && highlightIdx === i;

      let fill = isWin ? primaryBg : sliceFills[i % sliceFills.length];
      if (!isWin && slices.length > 1 && i === slices.length - 1 && i % sliceFills.length === 0) {
        fill = sliceFills[1];
      }

      ctx.beginPath();
      if (slices.length === 1) {
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
      } else {
        ctx.moveTo(cx, cy);
        ctx.arc(cx, cy, r, startRad, endRad, true);
        ctx.closePath();
      }
      ctx.fillStyle = fill;
      ctx.fill();
      ctx.strokeStyle = border;
      ctx.lineWidth = 1.2;
      ctx.stroke();

      if (extDeg >= 8) {
        const midRad = ((angleDeg + cumDeg + extDeg / 2) * Math.PI) / 180;
        const dist = r * (slices.length === 1 ? 0.48 : 0.62);
        const tx = cx + Math.cos(midRad) * dist;
        const ty = cy - Math.sin(midRad) * dist;
        const maxPx = slices.length === 1
          ? Math.min(54, Math.round(r * 0.22))
          : Math.max(11, Math.min(48, Math.round(r * Math.sin((Math.min(extDeg, 80) / 2 * Math.PI) / 180) * 0.56)));
        const maxW = r * (slices.length === 1 ? 0.72 : Math.min(0.60, Math.sin((Math.min(extDeg, 100) / 2 * Math.PI) / 180) * 1.22));
        let label = String(s.name);
        if (label.length > 18) label = label.slice(0, 16) + '…';
        let px = maxPx;
        ctx.font = `700 ${px}px "Microsoft YaHei UI", sans-serif`;
        const measured = ctx.measureText(label).width;
        if (measured > maxW) {
          px = Math.max(10, Math.floor((px * maxW) / Math.max(1, measured)));
          ctx.font = `700 ${px}px "Microsoft YaHei UI", sans-serif`;
          while (label.length > 1 && ctx.measureText(label + '…').width > maxW) {
            label = label.slice(0, -1);
          }
          if (label.length < String(s.name).length) label += '…';
        }
        ctx.fillStyle = isWin ? primaryFg : fg;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(label, tx, ty);
      }
      cumDeg += extDeg;
    });

    // Outer ring
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.strokeStyle = primaryBg;
    ctx.lineWidth = 2.4;
    ctx.stroke();

    // Center hub
    const hub = Math.max(11, r * 0.115);
    ctx.beginPath();
    ctx.arc(cx, cy, hub, 0, Math.PI * 2);
    ctx.fillStyle = pal.win_bg;
    ctx.fill();
    ctx.strokeStyle = primaryBg;
    ctx.lineWidth = 2.2;
    ctx.stroke();

    ctx.beginPath();
    ctx.arc(cx, cy, Math.max(3.5, hub * 0.32), 0, Math.PI * 2);
    ctx.fillStyle = primaryBg;
    ctx.fill();

    // 12 o'clock pointer
    const pw = Math.max(8, Math.min(16, r * 0.08));
    const ph = Math.max(13, Math.min(26, r * 0.14));
    ctx.beginPath();
    ctx.moveTo(cx - pw, cy - r - ph * 0.42);
    ctx.lineTo(cx + pw, cy - r - ph * 0.42);
    ctx.lineTo(cx, cy - r + ph * 0.65);
    ctx.closePath();
    ctx.fillStyle = primaryBg;
    ctx.fill();
    ctx.strokeStyle = pal.win_bg;
    ctx.lineWidth = 1.5;
    ctx.stroke();
  }

  function installWheelHover(canvas) {
    canvas.addEventListener('mousemove', (e) => {
      if (state.lotState === 'rolling' || state.lotState === 'revealing' || !state.wheelSlices.length || !canvas._wheelGeom) return;
      const rect = canvas.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      const { cx, cy, r } = canvas._wheelGeom;
      const dx = x - cx, dy = cy - y;
      const dist = Math.hypot(dx, dy);
      if (dist > r || dist < r * 0.12) {
        if (state.wheelHoverText) {
          state.wheelHoverText = null;
          renderLotteryStage();
        }
        return;
      }
      const deg = ((Math.atan2(dy, dx) * 180) / Math.PI - state.wheelAngle + 3600) % 360;
      const total = state.wheelSlices.reduce((a, s) => a + Number(s.weight), 0);
      let cum = 0;
      for (const s of state.wheelSlices) {
        const ext = (360 * Number(s.weight)) / total;
        if (deg >= cum && (deg <= cum + ext || cum + ext >= 359.99)) {
          const tip = `悬停：${s.name}（${((Number(s.weight) / total) * 100).toFixed(1)}%） · 点击轮盘开始`;
          if (state.wheelHoverText !== tip) {
            state.wheelHoverText = tip;
            $('inline-stage-detail').textContent = tip;
            if (state.lotFullscreen) $('fs-detail').textContent = tip;
          }
          return;
        }
        cum += ext;
      }
    });
    canvas.addEventListener('mouseleave', () => {
      if (state.wheelHoverText) {
        state.wheelHoverText = null;
        renderLotteryStage();
      }
    });
  }

  function renderLotteryStage() {
    const eventTitle = $('lot-event').value.trim() || '幸运抽奖';
    const prizeTitle = $('lot-prize').value.trim() || '幸运奖';
    const isWheel = state.lotMode === '轮盘抽奖';
    const busy = state.lotState === 'rolling' || state.lotState === 'revealing';
    const pending = state.lotPendingByMode[state.lotMode];
    const winners = state.lotWinnersByMode[state.lotMode] || [];
    const showWinners = !busy && !pending && winners.length > 0;

    $('inline-stage-event').textContent = eventTitle;
    $('inline-stage-prize').textContent = prizeTitle;
    $('fs-event').textContent = eventTitle;
    $('fs-prize').textContent = prizeTitle;

    let presetPrefix = '';
    if (state.lotActivePreset !== null && state.lotPresets[state.lotActivePreset]) {
      const p = state.lotPresets[state.lotActivePreset];
      if (p.name === prizeTitle) presetPrefix = `奖项进度 ${p.drawn}/${p.count} 名 · `;
    }

    let detail = '';
    if (state.lotState === 'revealing') {
      detail = '正在揭晓…';
    } else if (state.lotState === 'rolling') {
      if (state.lotAutoDeadline) {
        const left = Math.max(0, Math.ceil((state.lotAutoDeadline - performance.now()) / 1000));
        detail = `滚动中 · ${left} 秒后开奖`;
      } else {
        detail = '滚动中 · 点击停止或按空格键开奖';
      }
    } else if (state.lotErrorMsg) {
      detail = presetPrefix + state.lotErrorMsg;
    } else if (showWinners) {
      const rnd = state.lotRoundsByMode[state.lotMode] || 1;
      detail = isWheel
        ? `第 ${rnd} 轮抽中：${winners[0]} · 空格开始下一轮`
        : `第 ${rnd} 轮中奖结果 · 空格开始下一轮`;
    } else {
      detail = presetPrefix + ((state.lotInspectData && state.lotInspectData.detail) || '点击舞台或按空格键开始抽奖');
    }

    $('inline-stage-cards').style.display = isWheel ? 'none' : 'grid';
    $('inline-wheel-canvas').style.display = isWheel ? 'block' : 'none';
    $('fs-cards').style.display = isWheel ? 'none' : 'grid';
    $('fs-wheel-wrap').style.display = isWheel ? 'flex' : 'none';

    let totalPages = 1;
    if (isWheel) {
      drawWheelCanvas($('inline-wheel-canvas'), state.wheelSlices, state.wheelAngle, state.wheelHighlight, showWinners);
      if (state.lotFullscreen) {
        drawWheelCanvas($('fs-wheel-canvas'), state.wheelSlices, state.wheelAngle, state.wheelHighlight, showWinners);
      }
    } else {
      const vals = busy ? currentPreviewValues : (showWinners ? winners : []);
      const promptObj = state.lotErrorMsg
        ? { headline: '无法开始抽奖', subline: state.lotErrorMsg, ready: false }
        : (state.lotInspectData && state.lotInspectData.prompt);
      const r1 = renderCardsGrid($('inline-stage-cards'), vals, false, promptObj);
      totalPages = r1.pages;
      if (state.lotFullscreen) {
        const r2 = renderCardsGrid($('fs-cards'), vals, true, promptObj);
        totalPages = r2.pages;
      }
      if (!busy && totalPages > 1) {
        detail += ` · 第 ${state.lotPage + 1}/${totalPages} 页 · 共 ${vals.length} 项`;
      }
    }

    const finalDetail = (!busy && state.wheelHoverText && isWheel) ? state.wheelHoverText : detail;
    $('inline-stage-detail').textContent = finalDetail;
    $('fs-detail').textContent = finalDetail;

    const btnText = state.lotState === 'rolling'
      ? '停止并开奖'
      : state.lotState === 'revealing'
      ? '正在揭晓…'
      : showWinners
      ? '开始下一轮'
      : '开始抽奖';
    const btnDisabled = state.lotState === 'revealing';
    $('lot-run-btn').textContent = btnText;
    $('lot-run-btn').disabled = btnDisabled;
    $('fs-run-btn').textContent = btnText;
    $('fs-run-btn').disabled = btnDisabled;

    const canPage = !isWheel && !busy && showWinners && winners.length > 12;
    $('fs-prev-page').disabled = !canPage;
    $('fs-next-page').disabled = !canPage;
    renderLotteryHistoryOutput();
  }

  function openFullscreenStage() {
    state.lotFullscreen = true;
    $('fullscreen-stage').classList.add('open');
    if (api()) api().toggle_fullscreen();
    requestAnimationFrame(renderLotteryStage);
  }

  function closeFullscreenStage() {
    if (!state.lotFullscreen) return;
    state.lotFullscreen = false;
    $('fullscreen-stage').classList.remove('open');
    if (api()) api().toggle_fullscreen();
    requestAnimationFrame(renderLotteryStage);
  }

  /* ---------- Manage Presets Modal ---------- */
  let editingPresets = [];
  function openPresetsModal() {
    if (state.lotState === 'rolling' || state.lotState === 'revealing') return;
    editingPresets = state.lotPresets.map((p) => ({ ...p }));
    renderPresetsEditRows();
    $('presets-dialog').showModal();
  }

  function renderPresetsEditRows() {
    const box = $('presets-edit-list');
    box.innerHTML = '';
    editingPresets.forEach((row, idx) => {
      const div = document.createElement('div');
      div.className = 'preset-edit-row';
      div.innerHTML = `
        <input type="text" class="input p-name" style="height:33px;" placeholder="奖项名称">
        <button type="button" class="btn btn-icon p-minus">−</button>
        <input type="text" class="input center p-count" style="height:33px;">
        <button type="button" class="btn btn-icon p-plus">＋</button>
        <span style="font-size:11.5px;color:var(--muted);text-align:center;">已抽 ${row.drawn}</span>
        <button type="button" class="btn btn-icon p-up" style="border:0;background:transparent;" ${idx === 0 ? 'disabled' : ''}>↑</button>
        <button type="button" class="btn btn-icon p-down" style="border:0;background:transparent;" ${idx === editingPresets.length - 1 ? 'disabled' : ''}>↓</button>
        <button type="button" class="btn btn-icon p-del" style="border:0;background:transparent;" ${editingPresets.length <= 1 ? 'disabled' : ''}>×</button>
      `;
      const nameIn = div.querySelector('.p-name');
      const countIn = div.querySelector('.p-count');
      nameIn.value = row.name;
      countIn.value = String(row.count);
      nameIn.addEventListener('input', () => { row.name = nameIn.value; });
      countIn.addEventListener('input', () => { row.count = countIn.value; });
      div.querySelector('.p-minus').addEventListener('click', () => {
        const v = Math.max(1, (parseInt(row.count, 10) || 1) - 1);
        row.count = v; countIn.value = String(v);
      });
      div.querySelector('.p-plus').addEventListener('click', () => {
        const v = Math.min(10000, (parseInt(row.count, 10) || 1) + 1);
        row.count = v; countIn.value = String(v);
      });
      div.querySelector('.p-up').addEventListener('click', () => {
        [editingPresets[idx - 1], editingPresets[idx]] = [editingPresets[idx], editingPresets[idx - 1]];
        renderPresetsEditRows();
      });
      div.querySelector('.p-down').addEventListener('click', () => {
        [editingPresets[idx + 1], editingPresets[idx]] = [editingPresets[idx], editingPresets[idx + 1]];
        renderPresetsEditRows();
      });
      div.querySelector('.p-del').addEventListener('click', () => {
        editingPresets.splice(idx, 1);
        renderPresetsEditRows();
      });
      box.appendChild(div);
    });
  }

  /* ---------- Event Wiring ---------- */
  function bindEvents() {
    // Global keyboard shortcuts
    document.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        const searchEl = $('tool-search');
        if (searchEl && searchEl.offsetParent !== null) {
          searchEl.focus();
          searchEl.select();
        } else if ($('drawer-open')) {
          $('drawer-open').click();
        }
        return;
      }
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's' && state.activeTool === 'hosts_page') {
        e.preventDefault();
        saveHostsContent();
        return;
      }
      if (state.activeTool !== 'lottery_page') return;
      if (document.querySelector('dialog[open]')) return;

      if (e.key === 'F11') {
        e.preventDefault();
        if (state.lotFullscreen) closeFullscreenStage();
        else openFullscreenStage();
        return;
      }
      if (e.key === 'Escape') {
        if (state.lotFullscreen) {
          e.preventDefault();
          closeFullscreenStage();
          return;
        }
        if (state.lotState === 'rolling' || state.lotState === 'revealing') {
          e.preventDefault();
          cancelLotteryRoll();
          return;
        }
      }
      if (state.lotFullscreen && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) {
        const winners = state.lotWinnersByMode[state.lotMode] || [];
        if (state.lotMode !== '轮盘抽奖' && state.lotState === 'finished' && winners.length > 12) {
          e.preventDefault();
          const pages = Math.ceil(winners.length / 12);
          state.lotPage = (state.lotPage + (e.key === 'ArrowRight' ? 1 : -1) + pages) % pages;
          renderLotteryStage();
        }
      }
      if (e.code === 'Space') {
        const tag = (e.target && e.target.tagName) || '';
        if (['INPUT', 'TEXTAREA', 'SELECT', 'BUTTON'].includes(tag)) return;
        e.preventDefault();
        if (!state.spaceDown) {
          state.spaceDown = true;
          toggleLotteryDraw();
        }
      }
    });

    document.addEventListener('keyup', (e) => {
      if (e.code === 'Space') state.spaceDown = false;
    });
    window.addEventListener('blur', () => { state.spaceDown = false; });
    window.addEventListener('resize', () => {
      if (state.activeTool === 'shutdown_page') {
        for (let c = 0; c < 3; c++) renderDrumColumn(c);
      }
      if (state.activeTool === 'perf_page') drawPerfChart();
      if (state.activeTool === 'speed_page') drawSpeedChart();
      if (state.activeTool === 'lottery_page') renderLotteryStage();
    });

    // Performance Monitor controls
    $('perf-pause-btn').addEventListener('click', () => {
      state.perfPaused = !state.perfPaused;
      $('perf-pause-btn').textContent = state.perfPaused ? '继续监控' : '暂停监控';
      if (state.perfPaused) {
        stopPerfPolling();
      } else {
        startPerfPolling();
      }
    });
    $('perf-interval').addEventListener('change', () => {
      state.perfIntervalMs = Math.max(500, parseInt($('perf-interval').value, 10) || 1000);
      if (!state.perfPaused && state.activeTool === 'perf_page') {
        startPerfPolling();
      }
    });
    $('perf-copy-btn').addEventListener('click', () => {
      if (state.perfSummaryText) copyText(state.perfSummaryText, '已复制本机硬件与负载概览');
    });
    document.querySelectorAll('#perf-sort-seg .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.perfSortBy = btn.dataset.val;
        document.querySelectorAll('#perf-sort-seg .seg-btn').forEach((b) => b.classList.toggle('active', b === btn));
        if (state.activeTool === 'perf_page') pollPerfSnapshot();
      });
    });

    // Tool search
    let toolSearchTimer = null;
    const searchIn = $('tool-search');
    const searchClr = $('tool-search-clear');
    const updateToolSearch = async () => {
      const q = searchIn.value.trim();
      searchClr.classList.toggle('visible', q.length > 0);
      $('tool-search-kbd').style.display = q.length > 0 ? 'none' : '';
      if (!q) {
        state.toolSearchFilter = null;
        state.suggestedTimeTab = null;
        renderNavigation();
        return;
      }
      if (api()) {
        const res = await api().search_tools(q);
        state.toolSearchFilter = res.builders;
        state.suggestedTimeTab = res.suggested_time_tab;
        renderNavigation();
      }
    };
    searchIn.addEventListener('input', () => {
      clearTimeout(toolSearchTimer);
      toolSearchTimer = setTimeout(updateToolSearch, 80);
    });
    searchIn.addEventListener('keydown', async (e) => {
      if (e.key === 'Escape') {
        searchIn.value = '';
        updateToolSearch();
      } else if (e.key === 'Enter') {
        await updateToolSearch();
        const first = state.toolSearchFilter ? state.toolSearchFilter[0] : (state.boot.tools[0] && state.boot.tools[0].builder);
        if (first) openTool(first, true);
      }
    });
    searchClr.addEventListener('click', () => {
      searchIn.value = '';
      updateToolSearch();
      searchIn.focus();
    });

    // 1. Shutdown events
    document.querySelectorAll('#shutdown-mode-seg .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.sdMode = btn.dataset.val;
        document.querySelectorAll('#shutdown-mode-seg .seg-btn').forEach((b) => b.classList.toggle('active', b === btn));
        $('shutdown-at-pane').style.display = state.sdMode === 'at' ? '' : 'none';
        $('shutdown-delay-pane').style.display = state.sdMode === 'delay' ? '' : 'none';
        updateShutdownPreview();
      });
    });
    ['sd-h', 'sd-m', 'sd-s'].forEach((id) => $(id).addEventListener('input', updateShutdownPreview));
    $('sd-plan-btn').addEventListener('click', async () => {
      await updateShutdownPreview();
      if (!state.sdTargetStr) {
        await showAlert('无法创建计划', $('shutdown-preview-hint').textContent);
        return;
      }
      const ok = await askConfirm('确认定时关机', `将在 ${state.sdTargetStr} 关机。\nWindows 将强制关闭应用，请先保存所有工作。`);
      if (!ok) return;
      const res = await api().shutdown_execute(
        state.sdMode, getDrumTimeString(), $('sd-h').value, $('sd-m').value, $('sd-s').value, state.sdTargetStr
      );
      if (res.ok) {
        $('sd-status').textContent = res.status;
        showToast('已创建定时关机计划');
      } else {
        await showAlert('无法创建计划', res.error);
      }
    });
    $('sd-cancel-btn').addEventListener('click', async () => {
      const res = await api().shutdown_cancel();
      if (res.ok) {
        $('sd-status').textContent = res.status;
        showToast('已取消关机计划');
      } else {
        await showAlert('取消结果', res.error);
      }
    });

    // 2. Shortcuts events
    let scTimer = null;
    $('sc-query').addEventListener('input', () => {
      clearTimeout(scTimer);
      scTimer = setTimeout(refreshShortcuts, 110);
    });
    $('sc-query').addEventListener('keydown', (e) => {
      if (e.key === 'Escape') { $('sc-query').value = ''; refreshShortcuts(); }
    });
    $('sc-category').addEventListener('change', refreshShortcuts);
    $('sc-clear-btn').addEventListener('click', () => { $('sc-query').value = ''; refreshShortcuts(); });
    $('sc-list').addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-copy-shortcut]');
      if (!btn) return;
      const name = btn.dataset.copyShortcut;
      copyText(name, `已复制 ${name}`);
      $('sc-count').textContent = `已复制 ${name}`;
    });
    $('sc-source-link').addEventListener('click', () => {
      if (api() && state.boot) api().open_external(state.boot.shortcuts_source);
    });

    // 3. Hosts events
    $('hosts-editor').addEventListener('input', () => {
      setHostsDirty($('hosts-editor').value !== hostsLoadedText);
    });
    $('hosts-save-btn').addEventListener('click', () => saveHostsContent());
    $('hosts-reload-btn').addEventListener('click', () => reloadHosts(false));
    $('hosts-clear-btn').addEventListener('click', async () => {
      const def = await api().hosts_default_text();
      await saveHostsContent(def.content, '清空 hosts', '移除全部自定义映射？将保留说明注释，并自动备份当前文件。');
    });
    $('hosts-restore-btn').addEventListener('click', async () => {
      const picked = await api().hosts_pick_backup_file();
      if (!picked.ok) {
        if (!picked.cancelled && picked.error) await showAlert('恢复失败', picked.error);
        return;
      }
      if (picked.no_change) {
        $('hosts-status').textContent = picked.status;
        return;
      }
      await saveHostsContent(picked.content, '恢复 hosts 备份', '将使用所选备份覆盖系统 hosts，当前文件也会自动备份。继续？');
    });
    $('hosts-change-dir-btn').addEventListener('click', async () => {
      const res = await api().hosts_choose_backup_dir();
      if (res.ok) {
        $('hosts-backup-dir').textContent = res.backup_dir;
        $('hosts-status').textContent = res.status;
      } else if (!res.cancelled && res.error) {
        await showAlert('无法更改备份位置', res.error);
      }
    });

    // 4. Speedtest events
    $('sp-start-btn').addEventListener('click', async () => {
      const res = await api().speed_start($('sp-profile').value);
      if (!res.ok) return;
      state.speedSamples = { download: [], upload: [] };
      ['sp-download', 'sp-upload', 'sp-latency'].forEach((id) => { $(id).textContent = '—'; });
      $('sp-progress').style.width = '0%';
      $('sp-start-btn').disabled = true;
      $('sp-profile').disabled = true;
      $('sp-stop-btn').disabled = false;
      $('sp-status').textContent = '正在连接测速节点…';
      drawSpeedChart();

      clearInterval(state.speedPollTimer);
      state.speedPollTimer = setInterval(async () => {
        const poll = await api().speed_poll();
        poll.events.forEach((ev) => {
          if (ev.kind === 'stage') $('sp-status').textContent = ev.text;
          else if (ev.kind === 'progress') $('sp-progress').style.width = `${Math.round(ev.value * 100)}%`;
          else if (ev.kind === 'metric') $(`sp-${ev.key}`).textContent = ev.value;
          else if (ev.kind === 'sample') {
            $(`sp-${ev.phase}`).textContent = ev.text;
            state.speedSamples[ev.phase].push(ev.speed);
            drawSpeedChart();
          } else if (['done', 'cancelled', 'error'].includes(ev.kind)) {
            if (ev.kind === 'done') $('sp-progress').style.width = '100%';
            $('sp-status').textContent = ev.text;
          }
        });
        if (!poll.running) {
          clearInterval(state.speedPollTimer);
          $('sp-start-btn').disabled = false;
          $('sp-profile').disabled = false;
          $('sp-stop-btn').disabled = true;
        }
      }, 110);
    });
    $('sp-stop-btn').addEventListener('click', async () => {
      $('sp-stop-btn').disabled = true;
      $('sp-status').textContent = '正在停止，等待当前请求结束…';
      await api().speed_stop();
    });

    // 5. Network info events
    $('ni-refresh-btn').addEventListener('click', refreshNetworkInfo);
    $('ni-copy-all-btn').addEventListener('click', () => copyText(state.netCopyAll, '已复制全部网络信息'));

    // 6. Diagnostic events
    $('dg-kind').addEventListener('change', () => {
      $('dg-port').disabled = $('dg-kind').value !== '端口检测';
    });
    const runDiag = async () => {
      const res = await api().diag_start($('dg-kind').value, $('dg-host').value, $('dg-port').value);
      if (!res.ok) {
        $('dg-status').textContent = res.error;
        return;
      }
      $('dg-run-btn').disabled = true;
      $('dg-status').textContent = '正在处理，请稍候…';
      const timer = setInterval(async () => {
        const p = await api().diag_poll();
        if (!p.running) {
          clearInterval(timer);
          $('dg-run-btn').disabled = false;
          if (p.result) {
            if (p.result.ok) $('dg-output').textContent = p.result.output;
            $('dg-status').textContent = p.result.status;
          }
        }
      }, 150);
    };
    $('dg-run-btn').addEventListener('click', runDiag);
    $('dg-host').addEventListener('keydown', (e) => { if (e.key === 'Enter') runDiag(); });
    $('dg-port').addEventListener('keydown', (e) => { if (e.key === 'Enter') runDiag(); });
    $('dg-copy-btn').addEventListener('click', () => {
      const tx = $('dg-output').textContent;
      if (!tx) $('dg-status').textContent = '暂无可复制内容';
      else copyText(tx, '已复制诊断结果');
    });

    // 7. Image toolbox events
    $('img-format').addEventListener('change', () => {
      $('img-q').disabled = !['JPEG', 'WEBP'].includes($('img-format').value);
    });
    $('img-pick-btn').addEventListener('click', async () => {
      const res = await api().image_pick_files();
      if (res.ok) {
        $('img-selection-text').textContent = res.summary;
        $('img-status').textContent = '已选择图片，设置参数后点击“开始处理”。';
      }
    });
    $('img-clear-btn').addEventListener('click', async () => {
      const res = await api().image_clear_files();
      if (res.ok) {
        $('img-selection-text').textContent = res.summary;
        $('img-output').textContent = '';
        $('img-status').textContent = '已清空所选图片。';
      }
    });
    $('img-dir-btn').addEventListener('click', async () => {
      const res = await api().image_pick_output_dir();
      if (res.ok) $('img-output-dir-text').textContent = res.output_dir;
    });
    $('img-open-dir-btn').addEventListener('click', async () => {
      const res = await api().image_open_output_dir();
      if (!res.ok) await showAlert('打开失败', res.error);
    });
    $('img-run-btn').addEventListener('click', async () => {
      const res = await api().image_start($('img-format').value, $('img-w').value, $('img-h').value, $('img-q').value);
      if (!res.ok) {
        $('img-status').textContent = res.error;
        return;
      }
      $('img-run-btn').disabled = true;
      $('img-status').textContent = '正在处理，请稍候…';
      const timer = setInterval(async () => {
        const p = await api().image_poll();
        if (!p.running) {
          clearInterval(timer);
          $('img-run-btn').disabled = false;
          if (p.result) {
            $('img-output').textContent = p.result.output;
            $('img-status').textContent = p.result.status;
          }
        }
      }, 150);
    });

    // 8. QR events
    const runQrGen = async () => {
      const res = await api().qr_generate($('qr-input').value);
      if (res.ok) {
        $('qr-preview').innerHTML = `<img src="${res.data_url}" alt="二维码预览">`;
        $('qr-status').textContent = res.status;
      } else {
        $('qr-status').textContent = '操作失败：' + res.error;
      }
    };
    $('qr-gen-btn').addEventListener('click', runQrGen);
    $('qr-input').addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') { e.preventDefault(); runQrGen(); }
    });
    $('qr-save-btn').addEventListener('click', async () => {
      const res = await api().qr_save_png();
      if (res.ok) {
        $('qr-status').textContent = res.status;
        showToast('二维码 PNG 已保存');
      } else if (!res.cancelled && res.error) {
        $('qr-status').textContent = res.error;
      }
    });
    $('qr-read-btn').addEventListener('click', async () => {
      const res = await api().qr_decode_file();
      if (res.ok) {
        $('qr-output').textContent = res.text;
        $('qr-status').textContent = res.status;
      } else if (!res.cancelled && res.error) {
        $('qr-status').textContent = '操作失败：' + res.error;
      }
    });
    $('qr-copy-btn').addEventListener('click', () => {
      const tx = $('qr-output').textContent;
      if (!tx) $('qr-status').textContent = '暂无可复制内容';
      else copyText(tx, '已复制识别内容');
    });
    $('qr-clear-btn').addEventListener('click', async () => {
      await api().qr_clear();
      $('qr-input').value = '';
      $('qr-preview').textContent = '二维码预览';
      $('qr-output').textContent = '';
      $('qr-status').textContent = '已清空。上方输入待编码的文字或链接。';
    });

    // 9. Time tools events
    document.querySelectorAll('#time-tab-seg .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => selectTimeTab(btn.dataset.val));
    });
    $('time-sync-btn').addEventListener('click', async () => {
      const res = await api().clock_sync_now();
      $('time-sync-msg').textContent = res.message;
      $('time-sync-btn').disabled = res.pending;
    });
    $('analog-city').addEventListener('change', pollClockSnapshot);
    $('world-add-btn').addEventListener('click', async () => {
      const city = $('world-city-picker').value;
      if (state.worldCities.includes(city)) return;
      if (state.worldCities.length >= 8) {
        await showAlert('城市数量', '最多同时显示 8 个城市，请先移除一个。');
        return;
      }
      state.worldCities.push(city);
      pollClockSnapshot();
    });

    // Stopwatch
    const applySwState = (s) => {
      state.swRunning = s.running;
      state.swCopyText = s.copy_text;
      $('sw-display').textContent = s.display;
      $('sw-toggle-btn').textContent = s.running ? '暂停计时' : (s.elapsed_num > 0 ? '继续计时 →' : '开始计时 →');
      $('sw-lap-btn').disabled = !s.running;
      $('sw-copy-btn').disabled = s.laps.length === 0;
      if (!s.laps.length) {
        $('sw-laps').innerHTML = '<div style="color:var(--muted);font-size:13px;">点击“记录分段”开始记录。</div>';
      } else if ($('sw-laps').dataset.count !== String(s.laps.length)) {
        $('sw-laps').dataset.count = String(s.laps.length);
        $('sw-laps').innerHTML = s.laps.map((l) =>
          `<div style="display:flex;gap:28px;padding:6px 4px;border-bottom:1px solid var(--divider);font-variant-numeric:tabular-nums;">
            <strong style="width:42px;">${l.index}</strong>
            <span>单段 ${l.split}</span>
            <span style="color:var(--muted);">累计 ${l.total}</span>
          </div>`
        ).join('');
        $('sw-laps').scrollTop = $('sw-laps').scrollHeight;
      }
    };
    $('sw-toggle-btn').addEventListener('click', async () => applySwState(await api().stopwatch_action('toggle')));
    $('sw-lap-btn').addEventListener('click', async () => applySwState(await api().stopwatch_action('lap')));
    $('sw-copy-btn').addEventListener('click', () => copyText(state.swCopyText, '已复制分段记录'));
    $('sw-reset-btn').addEventListener('click', async () => {
      const cur = await api().stopwatch_state();
      if (cur.elapsed_num > 0) {
        const ok = await askConfirm('重置秒表', '清除当前计时及所有分段记录？');
        if (!ok) return;
      }
      delete $('sw-laps').dataset.count;
      applySwState(await api().stopwatch_action('reset'));
    });

    // Countdown
    const applyCdState = async (s) => {
      state.cdRunning = s.running;
      state.cdRemMs = (typeof s.remaining === 'number' ? s.remaining : 0) * 1000;
      state.cdSnapAt = performance.now();
      $('cd-display').textContent = s.display;
      ['cd-h', 'cd-m', 'cd-s'].forEach((id) => { $(id).disabled = !s.editable; });
      $('cd-toggle-btn').textContent = s.running ? '暂停' : (s.remaining > 0 ? '继续倒计时 →' : '开始倒计时 →');
      if (s.status) $('cd-status').textContent = s.status;
      if (s.expired) {
        $('cd-status').textContent = '倒计时已结束！';
        await showAlert('倒计时提醒', '设定的倒计时时间已到。');
      }
    };
    $('cd-toggle-btn').addEventListener('click', async () => {
      const res = await api().countdown_action('toggle', $('cd-h').value, $('cd-m').value, $('cd-s').value);
      if (!res.ok) $('cd-status').textContent = res.error;
      await applyCdState(res);
    });
    $('cd-reset-btn').addEventListener('click', async () => {
      const res = await api().countdown_action('reset');
      $('cd-status').textContent = '已重置，可重新设置倒计时时长。';
      await applyCdState(res);
    });

    // Pomodoro
    const applyPomoState = async (s) => {
      state.pomoRunning = Boolean(s.running);
      state.pomoRemMs = (typeof s.remaining === 'number' ? s.remaining : 0) * 1000;
      state.pomoSnapAt = performance.now();
      state.pomoHasProgress = s.has_progress;
      $('pomo-stage').textContent = s.stage;
      const focusColor = document.documentElement.getAttribute('data-appearance') === 'dark' ? '#e57c6f' : '#c94b3b';
      const stageColor = s.stage === '专注' ? focusColor : 'var(--accent-text)';
      $('pomo-stage').style.color = stageColor;
      $('pomo-progress').style.background = stageColor;
      $('pomo-display').textContent = s.display;
      $('pomo-stats').textContent = `本次已完成 ${s.completed} 个番茄 · 累计专注 ${s.focused_minutes} 分钟`;
      $('pomo-progress').style.width = `${(s.progress * 100).toFixed(1)}%`;
      $('pomo-toggle-btn').textContent = s.running ? '暂停' : (s.phase_started ? `继续${s.stage}` : `开始${s.stage}`);
      ['pomo-f', 'pomo-s', 'pomo-l', 'pomo-r'].forEach((id) => { $(id).disabled = !s.editable; });
      if (s.status) $('pomo-status').textContent = s.status;
      if (s.error) $('pomo-status').textContent = s.error;
      if (s.notice) await showAlert('番茄钟提醒', s.notice);
    };
    const pomoArgs = () => [$('pomo-f').value, $('pomo-s').value, $('pomo-l').value, $('pomo-r').value, $('pomo-auto-check').checked];
    $('pomo-toggle-btn').addEventListener('click', async () => applyPomoState(await api().pomo_action('toggle', ...pomoArgs())));
    $('pomo-skip-btn').addEventListener('click', async () => {
      const stage = $('pomo-stage').textContent;
      const ok = await askConfirm('跳过当前阶段', `跳过${stage}？跳过专注不会增加已完成番茄数。`);
      if (!ok) return;
      await applyPomoState(await api().pomo_action('skip', ...pomoArgs()));
    });
    $('pomo-reset-btn').addEventListener('click', async () => {
      if (state.pomoHasProgress) {
        const ok = await askConfirm('重置番茄钟', '清除本次计时和统计，重新开始？');
        if (!ok) return;
      }
      await applyPomoState(await api().pomo_action('reset', ...pomoArgs()));
    });

    // 10. Lottery events
    document.querySelectorAll('#lot-mode-seg .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        if (state.lotState === 'rolling' || state.lotState === 'revealing') return;
        state.lotMode = btn.dataset.val;
        state.lotErrorMsg = '';
        document.querySelectorAll('#lot-mode-seg .seg-btn').forEach((b) => b.classList.toggle('active', b === btn));
        $('lot-names-pane').style.display = state.lotMode === '名单抽奖' ? '' : 'none';
        $('lot-numbers-pane').style.display = state.lotMode === '数字抽奖' ? '' : 'none';
        $('lot-wheel-pane').style.display = state.lotMode === '轮盘抽奖' ? '' : 'none';
        $('lot-count-options-row').style.display = state.lotMode === '轮盘抽奖' ? 'none' : '';
        if (state.lotMode === '轮盘抽奖') renderWheelRows();
        inspectLottery();
      });
    });

    ['lot-names-input', 'lot-start', 'lot-end', 'lot-count', 'lot-event'].forEach((id) => {
      $(id).addEventListener('input', queueLotteryInspect);
    });
    ['lot-pad-zero', 'lot-exclude'].forEach((id) => {
      $(id).addEventListener('change', inspectLottery);
    });
    $('lot-prize').addEventListener('input', () => {
      const typed = $('lot-prize').value.trim();
      const matched = state.lotPresets.findIndex((p) => p.name === typed);
      state.lotActivePreset = matched >= 0 ? matched : null;
      renderPresetPills();
      queueLotteryInspect();
    });

    $('lot-import-btn').addEventListener('click', async () => {
      const res = await api().lottery_import_names();
      if (res.ok) {
        $('lot-names-input').value = res.names.join('\n');
        $('lot-status').textContent = res.status;
        inspectLottery();
      } else if (!res.cancelled && res.error) {
        await showAlert('导入失败', res.error);
      }
    });
    $('lot-clear-names-btn').addEventListener('click', () => {
      if (!$('lot-names-input').value.trim()) return;
      $('lot-names-input').value = '';
      $('lot-status').textContent = '已清空名单输入。';
      inspectLottery();
    });

    // Wheel controls
    $('wheel-add-btn').addEventListener('click', () => {
      const equal = $('wheel-equal-check').checked;
      state.wheelRows.push({ name: '新选项', weight: equal ? '1' : '10', savedWeight: '10', pct: '—' });
      state.wheelHighlight = null;
      renderWheelRows();
      inspectLottery();
    });
    $('wheel-clear-btn').addEventListener('click', () => {
      state.wheelRows = [{ name: '选项 1', weight: $('wheel-equal-check').checked ? '1' : '10', savedWeight: '10', pct: '100.0%' }];
      state.wheelHighlight = null;
      renderWheelRows();
      $('lot-status').textContent = '已重置轮盘选项。';
      inspectLottery();
    });
    $('wheel-default-btn').addEventListener('click', () => {
      $('wheel-equal-check').checked = false;
      $('wheel-exclude-check').checked = false;
      state.wheelRows = [
        { name: '一等奖', weight: '10', savedWeight: '10', pct: '10.0%' },
        { name: '二等奖', weight: '20', savedWeight: '20', pct: '20.0%' },
        { name: '三等奖', weight: '30', savedWeight: '30', pct: '30.0%' },
        { name: '谢谢参与', weight: '40', savedWeight: '40', pct: '40.0%' },
      ];
      state.wheelHighlight = null;
      renderWheelRows();
      inspectLottery();
    });
    $('wheel-equal-check').addEventListener('change', () => {
      const equal = $('wheel-equal-check').checked;
      state.wheelRows.forEach((r) => {
        if (equal) {
          r.savedWeight = r.weight;
          r.weight = '1';
        } else {
          r.weight = r.savedWeight || '10';
        }
      });
      state.wheelHighlight = null;
      renderWheelRows();
      inspectLottery();
    });
    $('wheel-exclude-check').addEventListener('change', () => {
      state.wheelHighlight = null;
      inspectLottery();
    });

    // Wheel batch modal
    $('wheel-batch-btn').addEventListener('click', () => $('wheel-batch-dialog').showModal());
    $('wheel-batch-cancel').addEventListener('click', () => $('wheel-batch-dialog').close());
    const applyWheelBatch = async (replace) => {
      const res = await api().lottery_parse_wheel_batch($('wheel-batch-text').value);
      if (!res.ok) {
        await showAlert('提示', res.error);
        return;
      }
      const equal = $('wheel-equal-check').checked;
      const mapped = res.items.map((it) => ({
        name: it.name,
        weight: equal ? '1' : String(it.weight),
        savedWeight: String(it.weight),
        pct: '—',
      }));
      state.wheelRows = replace ? mapped : [...state.wheelRows, ...mapped];
      state.wheelHighlight = null;
      $('wheel-batch-dialog').close();
      renderWheelRows();
      $('lot-status').textContent = `已导入 ${mapped.length} 个轮盘选项。`;
      inspectLottery();
    };
    $('wheel-batch-replace').addEventListener('click', () => applyWheelBatch(true));
    $('wheel-batch-append').addEventListener('click', () => applyWheelBatch(false));

    // Presets modal
    $('lot-manage-presets-btn').addEventListener('click', openPresetsModal);
    $('preset-cancel-btn').addEventListener('click', () => $('presets-dialog').close());
    $('preset-add-row-btn').addEventListener('click', () => {
      editingPresets.push({ name: '新奖项', count: 1, drawn: 0 });
      renderPresetsEditRows();
    });
    $('preset-reset-prog-btn').addEventListener('click', () => {
      editingPresets.forEach((p) => { p.drawn = 0; });
      renderPresetsEditRows();
    });
    $('preset-save-btn').addEventListener('click', async () => {
      const res = await api().lottery_save_presets(editingPresets);
      if (!res.ok) {
        await showAlert('提示', res.error);
        return;
      }
      state.lotPresets = res.presets;
      $('presets-dialog').close();
      const idx = Math.min(state.lotActivePreset ?? 0, state.lotPresets.length - 1);
      selectLotteryPreset(idx, true);
      $('lot-status').textContent = `已保存 ${state.lotPresets.length} 个奖项配置。`;
    });

    // Stage clicks & buttons
    $('lot-inline-stage').addEventListener('click', toggleLotteryDraw);
    $('fs-click-area').addEventListener('click', toggleLotteryDraw);
    $('lot-run-btn').addEventListener('click', toggleLotteryDraw);
    $('fs-run-btn').addEventListener('click', toggleLotteryDraw);
    $('lot-next-prize-btn').addEventListener('click', nextLotteryPreset);
    $('fs-next-prize-btn').addEventListener('click', nextLotteryPreset);
    $('lot-open-fs-btn').addEventListener('click', openFullscreenStage);
    $('fs-close-btn').addEventListener('click', closeFullscreenStage);

    $('fs-prev-page').addEventListener('click', () => {
      const winners = state.lotWinnersByMode[state.lotMode] || [];
      const pages = Math.max(1, Math.ceil(winners.length / 12));
      state.lotPage = (state.lotPage - 1 + pages) % pages;
      renderLotteryStage();
    });
    $('fs-next-page').addEventListener('click', () => {
      const winners = state.lotWinnersByMode[state.lotMode] || [];
      const pages = Math.max(1, Math.ceil(winners.length / 12));
      state.lotPage = (state.lotPage + 1) % pages;
      renderLotteryStage();
    });

    $('lot-copy-btn').addEventListener('click', () => copyText(getActiveCopyLines().join('\n'), '已复制中奖记录'));
    $('fs-copy-btn').addEventListener('click', () => {
      const w = state.lotWinnersByMode[state.lotMode] || [];
      copyText(w.join('\n'), '已复制本轮中奖结果');
    });
    $('lot-export-btn').addEventListener('click', async () => {
      const res = await api().lottery_export_history();
      if (res.ok) {
        $('lot-status').textContent = res.status;
        showToast('抽奖记录已导出');
      } else if (!res.cancelled && res.error) {
        await showAlert('导出失败', res.error);
      }
    });
    $('lot-reset-btn').addEventListener('click', async () => {
      const rnd = state.lotRoundsByMode[state.lotMode] || 0;
      if (rnd > 0) {
        const ok = await askConfirm('重置抽奖', '清除当前模式的中奖记录和结果？输入设置将保留，所有项可重新参与。');
        if (!ok) return;
      }
      const res = await api().lottery_reset(state.lotMode);
      if (res.ok) {
        state.lotPresets = res.presets;
        state.lotPendingByMode[state.lotMode] = true;
        state.lotWinnersByMode[state.lotMode] = [];
        state.lotRoundsByMode[state.lotMode] = 0;
        if (state.lotMode === '轮盘抽奖') {
          state.lotWheelHistory = [];
          state.wheelHighlight = null;
        }
        if (state.lotActivePreset !== null && state.lotPresets[state.lotActivePreset]) {
          $('lot-count').value = String(state.lotPresets[state.lotActivePreset].count);
        }
        renderPresetPills();
        $('lot-status').textContent = '准备就绪。';
        inspectLottery();
      }
    });

    document.querySelectorAll('#lot-history-seg .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.lotHistoryView = btn.dataset.val;
        document.querySelectorAll('#lot-history-seg .seg-btn').forEach((b) => b.classList.toggle('active', b === btn));
        renderLotteryHistoryOutput();
      });
    });

    installWheelHover($('inline-wheel-canvas'));
    installWheelHover($('fs-wheel-canvas'));
  }

  /* ---------- Background Loops (Paused When Off-Screen!) ---------- */
  function startBackgroundLoops() {
    // 1s heartbeat for active clocks / countdown / pomodoro / shutdown deadline
    setInterval(async () => {
      if (!api()) return;
      if (state.activeTool === 'shutdown_page') {
        updateShutdownPreview();
      }
      if (state.activeTool === 'time_page' && (state.activeTimeTab === '动态时钟' || state.activeTimeTab === '世界时钟')) {
        pollClockSnapshot();
      }
      if (state.cdRunning || (state.activeTool === 'time_page' && state.activeTimeTab === '倒计时')) {
        const cs = await api().countdown_state();
        state.cdRunning = cs.running;
        state.cdRemMs = (typeof cs.remaining === 'number' ? cs.remaining : 0) * 1000;
        state.cdSnapAt = performance.now();
        $('cd-display').textContent = cs.display;
        ['cd-h', 'cd-m', 'cd-s'].forEach((id) => { $(id).disabled = !cs.editable; });
        $('cd-toggle-btn').textContent = cs.running ? '暂停' : (cs.remaining > 0 ? '继续倒计时 →' : '开始倒计时 →');
        if (cs.expired) {
          $('cd-status').textContent = '倒计时已结束！';
          showAlert('倒计时提醒', '设定的倒计时时间已到。');
        }
      }
      const ps = await api().pomo_poll($('pomo-auto-check').checked);
      state.pomoRunning = Boolean(ps.running);
      state.pomoRemMs = (typeof ps.remaining === 'number' ? ps.remaining : 0) * 1000;
      state.pomoSnapAt = performance.now();
      state.pomoHasProgress = ps.has_progress;
      if ((state.activeTool === 'time_page' && state.activeTimeTab === '番茄钟') || ps.notice) {
        $('pomo-stage').textContent = ps.stage;
        const focusColor = document.documentElement.getAttribute('data-appearance') === 'dark' ? '#e57c6f' : '#c94b3b';
        const stageColor = ps.stage === '专注' ? focusColor : 'var(--accent-text)';
        $('pomo-stage').style.color = stageColor;
        $('pomo-progress').style.background = stageColor;
        $('pomo-display').textContent = ps.display;
        $('pomo-stats').textContent = `本次已完成 ${ps.completed} 个番茄 · 累计专注 ${ps.focused_minutes} 分钟`;
        $('pomo-progress').style.width = `${(ps.progress * 100).toFixed(1)}%`;
        $('pomo-toggle-btn').textContent = ps.running ? '暂停' : (ps.phase_started ? `继续${ps.stage}` : `开始${ps.stage}`);
        ['pomo-f', 'pomo-s', 'pomo-l', 'pomo-r'].forEach((id) => { $(id).disabled = !ps.editable; });
        if (ps.notice) {
          $('pomo-status').textContent = ps.notice;
          showAlert('番茄钟提醒', ps.notice);
        }
      }
      if (state.lotState === 'rolling' && state.lotAutoDeadline) {
        renderLotteryStage();
      }
    }, 1000);

    // 55ms high-frequency stopwatch, millisecond clocks & smooth sweep analog clock (ONLY when visible!)
    setInterval(async () => {
      if (document.hidden || !api()) return;
      if (state.activeTool === 'time_page' && state.clockSnap) {
        const elapsedMs = performance.now() - state.clockSnapAt;
        if (state.activeTimeTab === '动态时钟') {
          drawAnalogClock();
          if (typeof state.clockSnap.base_ms === 'number') {
            $('analog-digital').textContent = formatClockMs(state.clockSnap.base_ms, elapsedMs);
          }
        } else if (state.activeTimeTab === '世界时钟' && Array.isArray(state.worldSnap)) {
          const grid = $('world-cards-grid');
          state.worldSnap.forEach((c, idx) => {
            const el = grid.children[idx] && grid.children[idx].querySelector('.city-time');
            if (el && typeof c.base_ms === 'number') {
              el.textContent = formatClockMs(c.base_ms, elapsedMs);
            }
          });
        }
      }
      if (state.swRunning && state.activeTool === 'time_page' && state.activeTimeTab === '秒表') {
        const sw = await api().stopwatch_state();
        $('sw-display').textContent = sw.display;
      }
      if (state.cdRunning && state.activeTool === 'time_page' && state.activeTimeTab === '倒计时' && typeof state.cdRemMs === 'number') {
        $('cd-display').textContent = formatDurationMs(state.cdRemMs - (performance.now() - state.cdSnapAt));
      }
      if (state.pomoRunning && state.activeTool === 'time_page' && state.activeTimeTab === '番茄钟' && typeof state.pomoRemMs === 'number') {
        $('pomo-display').textContent = formatDurationMs(state.pomoRemMs - (performance.now() - state.pomoSnapAt));
      }
    }, 55);
  }

  /* ---------- Bootstrap ---------- */
  async function initApp() {
    installDialogLightDismissFallback();
    initMobileDrawer();
    initDrumPicker();
    bindEvents();

    const waitApi = () =>
      new Promise((resolve) => {
        if (api()) return resolve();
        window.addEventListener('pywebviewready', () => resolve(), { once: true });
      });
    await waitApi();

    const boot = await api().bootstrap();
    state.boot = boot;
    state.themesMap = Object.fromEntries(boot.themes.map((t) => [t.name, t]));
    state.currentTheme = boot.current_theme;
    state.recentTools = boot.recent_tools || [];
    state.hiddenTools = boot.hidden_tools || [];
    state.closeToTray = boot.close_to_tray !== false;
    state.recentSaveError = boot.recent_save_error;
    state.lotPresets = boot.lottery_presets || [];

    // Restore saved lottery draft if available
    if (boot.lottery_draft && typeof boot.lottery_draft === 'object') {
      const d = boot.lottery_draft;
      if (d.names_text && $('lot-names')) $('lot-names').value = d.names_text;
      if (d.start && $('lot-start')) $('lot-start').value = d.start;
      if (d.end && $('lot-end')) $('lot-end').value = d.end;
      if (d.count && $('lot-count')) $('lot-count').value = d.count;
      if (d.event && $('lot-event')) $('lot-event').value = d.event;
      if (d.prize && $('lot-prize')) $('lot-prize').value = d.prize;
      if (Array.isArray(d.wheel_rows) && d.wheel_rows.length > 0) {
        state.wheelRows = d.wheel_rows;
      }
    }

    // Debounced lottery draft autosave
    let draftTimer = null;
    const scheduleLotteryDraft = () => {
      clearTimeout(draftTimer);
      draftTimer = setTimeout(() => {
        if (!api()) return;
        api().lottery_save_draft({
          mode: state.lotMode,
          names_text: $('lot-names') ? $('lot-names').value : '',
          start: $('lot-start') ? $('lot-start').value : '1',
          end: $('lot-end') ? $('lot-end').value : '100',
          count: $('lot-count') ? $('lot-count').value : '1',
          event: $('lot-event') ? $('lot-event').value : '',
          prize: $('lot-prize') ? $('lot-prize').value : '',
          wheel_rows: state.wheelRows,
        });
      }, 600);
    };
    ['lot-names', 'lot-start', 'lot-end', 'lot-count', 'lot-event', 'lot-prize'].forEach((id) => {
      const el = $(id);
      if (el) el.addEventListener('input', scheduleLotteryDraft);
    });

    // Check for updates button
    const updBtn = $('check-update-btn');
    if (updBtn) {
      updBtn.addEventListener('click', async () => {
        if (!api()) return;
        const lbl = $('check-update-label');
        if (lbl) lbl.textContent = '…';
        const res = await api().check_update();
        if (lbl) lbl.textContent = '检查更新';
        if (!res.ok) {
          await showAlert('检查更新失败', res.error || '请检查网络连接');
        } else if (res.has_update) {
          const msg = `当前版本 ${res.current}，最新版本 ${res.latest}。` + (res.notes ? `\n\n${res.notes}` : '\n\n是否打开下载页面？');
          const go = await askConfirm('发现新版本 ' + res.latest, msg);
          if (go) api().open_external(res.url);
        } else {
          showToast(`已是最新版本 (${res.current})`);
        }
      });
    }

    // Customize visible tools dialog
    const mgrBtn = $('manage-tools-btn');
    const mgrDlg = $('tools-mgr-dialog');
    if (mgrBtn && mgrDlg) {
      mgrBtn.addEventListener('click', () => {
        const list = $('tools-mgr-list');
        const hidden = new Set(state.hiddenTools || []);
        list.innerHTML = '';
        state.boot.tools.forEach((t) => {
          const lbl = document.createElement('label');
          lbl.className = 'tools-mgr-item';
          const cb = document.createElement('input');
          cb.type = 'checkbox';
          cb.value = t.builder;
          cb.checked = !hidden.has(t.builder);
          const span = document.createElement('span');
          span.textContent = window.i18n ? window.i18n.t(t.name) : t.name;
          lbl.appendChild(cb);
          lbl.appendChild(span);
          list.appendChild(lbl);
        });
        const trayCheck = $('close-to-tray-check');
        if (trayCheck) trayCheck.checked = state.closeToTray !== false;
        mgrDlg.showModal();
      });
      $('tools-mgr-close')?.addEventListener('click', () => mgrDlg.close());
      $('tools-mgr-save')?.addEventListener('click', async () => {
        const boxes = Array.from(document.querySelectorAll('#tools-mgr-list input[type="checkbox"]'));
        const nextHidden = boxes.filter((b) => !b.checked).map((b) => b.value);
        if (nextHidden.length >= state.boot.tools.length) {
          showToast('至少保留 1 个可见工具');
          return;
        }
        const trayCheck = $('close-to-tray-check');
        if (trayCheck) {
          state.closeToTray = Boolean(trayCheck.checked);
          if (api()) await api().set_close_to_tray(state.closeToTray);
        }
        const res = api() ? await api().save_hidden_tools(nextHidden) : { ok: true, hidden_tools: nextHidden };
        if (res.ok) {
          state.hiddenTools = res.hidden_tools;
          renderNavigation();
          if (state.hiddenTools.includes(state.activeTool)) {
            const firstVis = state.boot.tools.find((t) => !state.hiddenTools.includes(t.builder));
            if (firstVis) openTool(firstVis.builder, false);
          }
          mgrDlg.close();
          showToast('已保存');
        }
      });
    }

    $('app-version').textContent = boot.version;
    $('hosts-path-text').textContent = boot.hosts_path;
    $('img-output-dir-text').textContent = boot.image_output_dir;
    $('sc-source-link').textContent = `来源：Microsoft 官方文档 ↗ · 核对于 ${boot.shortcuts_checked}`;

    // Populate dropdowns
    $('sc-category').innerHTML = boot.shortcut_categories.map((c) => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`).join('');
    $('sp-profile').innerHTML = boot.speed_profiles.map((p) => `<option value="${escapeHtml(p)}">${escapeHtml(p)}</option>`).join('');
    $('analog-city').innerHTML = ['本地时间', ...boot.cities].map((c) => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`).join('');
    $('world-city-picker').innerHTML = boot.cities.map((c) => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`).join('');

    const applyLanguage = (code, persist = false) => {
      if (!window.i18n) return;
      const activeCode = window.i18n.setLanguage(code);
      const sel = $('lang-select');
      if (sel && sel.value !== activeCode) sel.value = activeCode;
      if (state.themesMap[state.currentTheme]) {
        $('active-theme-name').textContent = window.i18n.t(state.themesMap[state.currentTheme].name);
      }
      renderThemeSwatches();
      renderNavigation();
      const activeTool = state.boot.tools.find((t) => t.builder === state.activeTool);
      if (activeTool) {
        $('breadcrumb').innerHTML = `singletool &nbsp;/&nbsp; ${escapeHtml(window.i18n.t(activeTool.category))} &nbsp;/&nbsp; <strong>${escapeHtml(window.i18n.t(activeTool.name))}</strong>`;
      }
      if (persist && api()) api().set_language(activeCode);
    };

    const langSelect = $('lang-select');
    if (langSelect && window.i18n) {
      langSelect.innerHTML = window.i18n.LANGUAGES
        .map((l) => `<option value="${l.code}">${escapeHtml(l.name)}</option>`)
        .join('');
      langSelect.addEventListener('change', () => applyLanguage(langSelect.value, true));
    }

    renderThemeSwatches();
    applyThemePalette(state.themesMap[state.currentTheme]);
    renderNavigation();
    if (boot.language) applyLanguage(boot.language, false);
    // Open remembered last tool (or performance monitor by default)
    if (boot.last_tool && boot.last_tool !== state.activeTool) {
      openTool(boot.last_tool, false);
    }
    selectLotteryPreset(0, true);
    updateShutdownPreview();
    startBackgroundLoops();
  }

  document.addEventListener('DOMContentLoaded', initApp);
})();
