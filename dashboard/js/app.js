/* DIGESTRA dasbor: satu layar = satu hal. Skrip biasa (bukan modul) supaya jalan dari file://. */
(function () {
  'use strict';

  // ------------------------------------------------------------------ konstanta
  const TANKS = {
    A: { name: 'Tangki A', role: 'Tanpa AI', hex: '#7C8A99' },
    B: { name: 'Tangki B', role: 'Dengan AI', hex: '#11895D' },
    C: { name: 'Tangki C', role: 'Beban berlebih', hex: '#7656D6' },
  };
  const CATS = [
    { key: 'karbo', short: 'Nasi', route: 'Tangki biogas', color: '#E3B53F', range: [0.6, 1.8] },
    { key: 'protein', short: 'Lauk', route: 'Tangki biogas', color: '#B4532A', range: [0.3, 0.9] },
    { key: 'sayur', short: 'Sayur', route: 'Tangki biogas', color: '#4E9B2C', range: [0.3, 0.9] },
    { key: 'buah', short: 'Buah', route: 'Komposter', color: '#EE8526', range: [0.2, 0.6] },
    { key: 'nonpangan', short: 'Non-pangan', route: 'Sampah', color: '#8F928E', range: [0.05, 0.25] },
  ];
  const ST = {
    aman: { txt: 'Aman', fill: '#8FD3AE' },
    waspada: { txt: 'Waspada', fill: '#F3C46B' },
    asam: { txt: 'Asam', fill: '#EC8B78' },
    pulih: { txt: 'Pulih', fill: '#8CB9EA' },
  };
  const PH_ASAM = 6.5;
  const HOUR = 3600e3, DAY = 24 * HOUR, WIB = 7 * HOUR;
  const TZ = 'Asia/Jakarta';
  // Angka rujukan dari Lembar Kerja / Dokumen Teknis. Ubah di sini kalau dokumen berubah.
  const REF = { kgPerSppg: 14, jumlahSppg: 19188, simM3Hari: 0.97 };

  // ------------------------------------------------------------------ util
  const nfC = {};
  const fmt = (v, d = 0) => (v == null || isNaN(v) ? '–' : (nfC[d] ||= new Intl.NumberFormat('id-ID', { minimumFractionDigits: d, maximumFractionDigits: d })).format(v));
  const fDate = new Intl.DateTimeFormat('id-ID', { timeZone: TZ, weekday: 'short', day: 'numeric', month: 'short' });
  const fDay = new Intl.DateTimeFormat('id-ID', { timeZone: TZ, day: 'numeric', month: 'short' });
  const fTime = new Intl.DateTimeFormat('id-ID', { timeZone: TZ, hour: '2-digit', minute: '2-digit' });
  const dayStart = (t) => Math.floor((t + WIB) / DAY) * DAY - WIB;
  const isoDay = (t) => new Date(t + WIB).toISOString().slice(0, 10);
  const parseDay = (s) => Date.parse(s + 'T12:00:00+07:00');
  const $ = (s) => document.querySelector(s);
  const $$ = (s) => [...document.querySelectorAll(s)];
  const el = (tag, attrs = {}, html) => {
    const n = document.createElement(tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (html != null) n.innerHTML = html;
    return n;
  };
  const sv = (tag, attrs = {}, parent) => {
    const n = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  };
  const contoh = () => S.D.label !== 'uji';

  // ------------------------------------------------------------------ state
  const S = { D: null, tanks: [], seri: {}, t0: 0, t1: 0, T: 0, playing: false, screen: 0, booth: false, msgs: [], shown: -1, boothToday: [] };

  // ------------------------------------------------------------------ data turunan
  function prepare(D) {
    S.D = D;
    S.tanks = Object.keys(D.seri).sort();
    S.seri = {};
    S.t0 = Infinity; S.t1 = -Infinity;
    for (const k of S.tanks) {
      const r = D.seri[k];
      const s = { t: r.map((x) => x[0]), ph: r.map((x) => x[1]), suhu: r.map((x) => x[2]), tek: r.map((x) => x[3]) };
      S.seri[k] = s;
      S.t0 = Math.min(S.t0, s.t[0]);
      S.t1 = Math.max(S.t1, s.t[s.t.length - 1]);
    }
    S.events = D.kejadian || [];
    // Selang peringatan: peringatan pertama → pH pertama < 6,5. Belum asam (uji berjalan) → tc = Infinity.
    const cands = [];
    for (const k of S.tanks) {
      const warn = S.events.find((e) => e.sel === k && e.jenis === 'peringatan');
      const cross = S.events.find((e) => e.sel === k && e.jenis === 'alarm');
      let tc = cross ? cross.t : null;
      if (!tc) { const i = S.seri[k].ph.findIndex((p) => p < PH_ASAM); if (i >= 0) tc = S.seri[k].t[i]; }
      if (warn && (!tc || warn.t < tc)) cands.push({ sel: k, tw: warn.t, tc: tc || Infinity });
      else if (tc) cands.push({ sel: k, tw: null, tc });
    }
    S.lead = cands.filter((c) => c.tw).sort((a, b) => a.tw - b.tw)[0] || cands.sort((a, b) => a.tc - b.tc)[0] || null;
    if (S.lead) S.lead.hours = S.lead.tw && isFinite(S.lead.tc) ? (S.lead.tc - S.lead.tw) / HOUR : null;
    S.keyEvents = S.events.filter((e) => e.jenis === 'peringatan' || e.jenis === 'alarm').map((e) => e.t);
    S.msgs = buildMessages();
  }

  function idxAt(k, T) {
    const t = S.seri[k].t;
    if (T < t[0]) return -1;
    let lo = 0, hi = t.length - 1;
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (t[m] <= T) lo = m; else hi = m - 1; }
    return lo;
  }

  function tankStatus(k, T) {
    const i = idxAt(k, T);
    if (i < 0) return { st: 'aman', i };
    const ph = S.seri[k].ph[i];
    let st = 'aman', rec = false;
    for (const e of S.events) {
      if (e.t > T) break;
      if (e.sel !== k) continue;
      if (e.jenis === 'peringatan' && st === 'aman') st = 'waspada';
      if (e.jenis === 'alarm') st = 'asam';
      if (e.jenis === 'pemulihan') rec = true;
    }
    if (ph < PH_ASAM) st = 'asam';
    else if (st === 'asam' && rec) st = 'pulih';
    return { st, i, ph };
  }

  function gas24(k, T) {
    let last = null;
    for (const r of S.D.harian || []) if (r.sel === k && Date.parse(r.tgl + 'T08:00:00+07:00') <= T) last = r;
    return last;
  }

  // ------------------------------------------------------------------ navigasi layar
  const screens = () => $$('.screen');
  function buildSteps() {
    const nav = $('#steps');
    nav.innerHTML = '';
    screens().forEach((s, i) => {
      const b = el('button', { class: 'step', title: s.dataset.label }, `<i></i><span>${s.dataset.label}</span>`);
      b.addEventListener('click', () => { touched(); go(i); });
      nav.appendChild(b);
    });
  }
  function go(i) {
    const list = screens();
    i = (i + list.length) % list.length;
    const prev = S.screen;
    S.screen = i;
    list.forEach((s, j) => {
      s.classList.toggle('active', j === i);
      s.classList.toggle('left', j < i);
    });
    $$('.step').forEach((b, j) => b.classList.toggle('active', j === i));
    const cur = list[i];
    $('#timebar').classList.toggle('off', !('time' in cur.dataset));
    $('#tableWrap').hidden = true; $('#btnTable').classList.remove('on');
    requestAnimationFrame(() => renderScreen(cur.dataset.id, prev !== i));
  }
  function renderScreen(id, entering) {
    if (id === 'peringatan') buildPh();
    if (id === 'laporan') buildStack();
    if (id === 'ai') renderVersus(entering);
    if (id === 'pesan') { const b = $('#waBody'); b.scrollTop = b.scrollHeight; }
  }

  // ------------------------------------------------------------------ 1. tangki
  function buildTanks() {
    const row = $('#tankRow');
    row.innerHTML = '';
    for (const k of S.tanks) {
      const t = TANKS[k];
      const b = el('button', { class: 'tank st-aman', id: 'tank-' + k });
      b.innerHTML = `
        <svg viewBox="0 0 160 210">
          <defs><clipPath id="clip-${k}"><rect x="14" y="22" width="132" height="176" rx="16"/></clipPath></defs>
          <rect x="66" y="0" width="28" height="16" rx="4" fill="#C9CEC9"/>
          <g clip-path="url(#clip-${k})">
            <rect class="liquid" x="0" y="70" width="160" height="140" fill="${ST.aman.fill}"/>
            <circle class="bub" cx="50" cy="185" r="5" fill="#fff" style="animation-delay:0s"/>
            <circle class="bub" cx="95" cy="190" r="4" fill="#fff" style="animation-delay:.9s"/>
            <circle class="bub" cx="120" cy="180" r="3" fill="#fff" style="animation-delay:1.7s"/>
            <circle class="bub" cx="72" cy="192" r="3.5" fill="#fff" style="animation-delay:2.2s"/>
          </g>
          <rect x="14" y="22" width="132" height="176" rx="16" fill="none" stroke="${t.hex}" stroke-width="6"/>
          <text x="80" y="58" text-anchor="middle" font-size="26" font-weight="800" fill="${t.hex}">${k}</text>
        </svg>
        <span class="pill">Aman</span>
        <div class="tank-ph"><span class="v">–</span><small>pH</small></div>
        <div class="tank-name">${t.name}</div>
        <div class="tank-role">${t.role}</div>
        <div class="tank-detail"></div>`;
      b.addEventListener('click', () => { touched(); b.classList.toggle('open'); });
      row.appendChild(b);
    }
  }
  function renderTanks(T) {
    for (const k of S.tanks) {
      const c = document.getElementById('tank-' + k);
      const r = tankStatus(k, T);
      c.className = c.className.replace(/st-\w+/, 'st-' + r.st);
      c.querySelector('.pill').textContent = ST[r.st].txt;
      const liq = c.querySelector('.liquid');
      liq.setAttribute('fill', ST[r.st].fill);
      if (r.i < 0) continue;
      const s = S.seri[k];
      c.querySelector('.tank-ph .v').textContent = fmt(s.ph[r.i], 2);
      const g = gas24(k, T);
      c.querySelector('.tank-detail').innerHTML =
        `<span><b>${fmt(s.suhu[r.i], 1)}</b> °C</span><span><b>${fmt(s.tek[r.i], 0)}</b> hPa</span><span>gas <b>${g ? fmt(g.gas_nml / 1000, 1) : '–'}</b> L/hari</span>`;
    }
  }

  // ------------------------------------------------------------------ 2. grafik peringatan
  const PH = {};
  function buildPh() {
    const box = $('#phChart');
    box.innerHTML = '';
    const W = box.clientWidth, H = box.clientHeight;
    if (!W || !H) return;
    const m = { l: 48, r: 70, t: 56, b: 34 };
    let lo = 7, hi = 7;
    for (const k of S.tanks) for (const p of S.seri[k].ph) { lo = Math.min(lo, p); hi = Math.max(hi, p); }
    lo = Math.min(6.3, lo - 0.05); hi = hi + 0.05;
    const x = (t) => m.l + ((t - S.t0) / (S.t1 - S.t0)) * (W - m.l - m.r);
    const y = (p) => m.t + (1 - (p - lo) / (hi - lo)) * (H - m.t - m.b);
    Object.assign(PH, { x, y, m, W, H });
    const svg = sv('svg', { viewBox: `0 0 ${W} ${H}` });
    const cp = sv('clipPath', { id: 'phClip' }, sv('defs', {}, svg));
    PH.clip = sv('rect', { x: 0, y: 0, width: 0, height: H }, cp);

    sv('rect', { class: 'zone', x: m.l, y: y(PH_ASAM), width: W - m.l - m.r, height: H - m.b - y(PH_ASAM) }, svg);
    const g = sv('g', { class: 'grid axis' }, svg);
    for (const p of [7.0]) {
      sv('line', { x1: m.l, x2: W - m.r, y1: y(p), y2: y(p) }, g);
      sv('text', { x: m.l - 10, y: y(p) + 4, 'text-anchor': 'end' }, g).textContent = 'pH ' + fmt(p, 1);
    }
    for (let d = dayStart(S.t0) + DAY; d < S.t1; d += DAY) {
      sv('text', { x: x(d + DAY / 2), y: H - 8, 'text-anchor': 'middle' }, g).textContent = fDay.format(d + DAY / 2);
    }
    sv('line', { class: 'thr', x1: m.l, x2: W - m.r, y1: y(PH_ASAM), y2: y(PH_ASAM) }, svg);
    sv('text', { class: 'thr-lbl', x: m.l - 10, y: y(PH_ASAM) + 5, 'text-anchor': 'end' }, svg).textContent = 'asam';
    if (contoh()) sv('text', { class: 'stamp-svg', x: m.l + 6, y: H - m.b - 10 }, svg).textContent = 'DATA CONTOH';

    // garis: tangki yang diperingatkan ditebalkan, lainnya pudar
    const focus = S.lead ? S.lead.sel : null;
    const lines = sv('g', { 'clip-path': 'url(#phClip)' }, svg);
    PH.ends = [];
    for (const k of S.tanks) {
      const s = S.seri[k];
      let d = '';
      for (let i = 0; i < s.t.length; i++) d += (i ? 'L' : 'M') + x(s.t[i]).toFixed(1) + ',' + y(s.ph[i]).toFixed(1);
      sv('path', { class: 'line' + (focus && k !== focus ? ' dim' : ''), d, stroke: TANKS[k].hex }, lines);
      const lbl = sv('text', { class: 'line-lbl', fill: TANKS[k].hex, opacity: focus && k !== focus ? 0.5 : 1 }, svg);
      lbl.textContent = k;
      PH.ends.push({ k, lbl });
    }

    // penanda: hanya peringatan dan alarm, label satu kata
    const L = S.lead;
    PH.marks = [];
    const yb = m.t - 30;
    for (const e of S.events) {
      if (e.jenis !== 'peringatan' && e.jenis !== 'alarm') continue;
      const px = x(e.t), py = y(e.ph);
      const warn = e.jenis === 'peringatan';
      const col = warn ? 'var(--warn)' : 'var(--bad)';
      const grp = sv('g', { class: 'ev hidden', 'data-t': e.t }, svg);
      sv('line', { x1: px, x2: px, y1: yb + 8, y2: py, stroke: col, 'stroke-dasharray': '3 4', 'stroke-width': 1.5 }, grp);
      if (warn) sv('rect', { x: px - 8, y: py - 8, width: 16, height: 16, fill: col, stroke: '#fff', 'stroke-width': 3, transform: `rotate(45 ${px} ${py})` }, grp);
      else sv('circle', { cx: px, cy: py, r: 9, fill: col, stroke: '#fff', 'stroke-width': 3 }, grp);
      sv('text', { class: 'ev-lbl', x: warn ? px - 10 : px + 10, y: yb + 14, 'text-anchor': warn ? 'end' : 'start', fill: col }, grp)
        .textContent = warn ? 'DIGESTRA' : 'alarm biasa';
    }
    PH.bracket = null;
    if (L && L.tw) {
      const grp = sv('g', { class: 'ev hidden' }, svg);
      PH.bracket = { grp, path: sv('path', { class: 'bracket' }, grp), yb };
    }
    PH.cursor = sv('line', { y1: m.t - 10, y2: H - m.b, stroke: '#16211B', opacity: 0.25 }, svg);
    box.appendChild(svg);
    PH.svg = svg;
    renderPh(S.T);
  }
  function renderPh(T) {
    if (!PH.svg || !PH.svg.isConnected) return;
    const xT = PH.x(Math.min(T, S.t1));
    PH.clip.setAttribute('width', xT + 4);
    PH.cursor.setAttribute('x1', xT); PH.cursor.setAttribute('x2', xT);
    PH.cursor.style.display = T >= S.t1 ? 'none' : '';
    for (const e of PH.ends) {
      const i = idxAt(e.k, T);
      e.lbl.style.display = i < 0 ? 'none' : '';
      if (i >= 0) { e.lbl.setAttribute('x', xT + 10); e.lbl.setAttribute('y', PH.y(S.seri[e.k].ph[i]) + 5); }
    }
    PH.svg.querySelectorAll('g.ev[data-t]').forEach((g) => g.classList.toggle('hidden', +g.dataset.t > T));
    const B = PH.bracket, L = S.lead;
    if (B) {
      B.grp.classList.toggle('hidden', T < L.tw);
      const done = isFinite(L.tc) && T >= L.tc;
      const x1 = PH.x(L.tw), x2 = PH.x(done ? L.tc : Math.max(L.tw, T));
      B.path.setAttribute('d', `M${x1},${B.yb + 8}V${B.yb}H${x2}` + (done ? `V${B.yb + 8}` : ''));
    }
  }
  function renderLead(T) {
    const L = S.lead, num = $('#leadNum'), unit = $('#leadUnit'), box = $('#leadKpi');
    if (!L || !L.tw) { num.textContent = L ? '0' : '–'; unit.textContent = L ? 'jam (tanpa peringatan)' : 'belum ada peringatan'; return; }
    if (T < L.tw) { num.textContent = '–'; unit.textContent = 'jam lebih awal'; box.dataset.done = ''; return; }
    const done = isFinite(L.tc) && T >= L.tc;
    if (!done) { num.textContent = fmt((T - L.tw) / HOUR, 0); unit.textContent = isFinite(L.tc) ? 'jam…' : 'jam sejak peringatan'; box.dataset.done = ''; return; }
    num.textContent = fmt(L.hours, 1);
    unit.textContent = 'jam lebih awal';
    if (!box.dataset.done) { box.classList.remove('pop'); void box.offsetWidth; box.classList.add('pop'); box.dataset.done = '1'; }
  }

  // ------------------------------------------------------------------ 3. pesan
  function buildMessages() {
    const out = [], seen = {};
    for (const e of S.events) {
      const nm = (TANKS[e.sel] || {}).name || 'Tangki ' + e.sel;
      if (e.jenis === 'peringatan') out.push({ t: e.t, k: 'peringatan', html: `⚠️ <b>${nm} mulai asam</b><br>Kurangi isian besok, aduk 5 menit.` });
      else if (e.jenis === 'alarm') out.push({ t: e.t, k: 'alarm', html: `🔴 <b>${nm} asam</b><br>Tahan isian, tambah soda kue.` });
      else if (e.jenis === 'pemulihan') {
        const key = e.sel + isoDay(e.t);
        if (seen[key]) continue; seen[key] = 1;
        out.push({ t: e.t, k: 'pemulihan', html: '✅ Tindakan tercatat. Pantau pH sore ini.' });
      } else if (e.jenis === 'daya' && /padam/i.test(e.teks)) {
        const key = 'p' + Math.round(e.t / (30 * 60e3));
        if (seen[key]) continue; seen[key] = 1;
        out.push({ t: e.t, k: 'info', html: 'ℹ️ Listrik padam. Sensor tetap mencatat.' });
      } else if (e.jenis === 'umpan' && e.sel === 'B') {
        const mm = e.teks.match(/(\d+)\s*g/);
        if (mm) out.push({ t: e.t - 20 * 60e3, k: 'takaran', html: `🍚 Tangki B: isi <b>${mm[1]} g</b> hari ini` });
      }
    }
    return out.sort((a, b) => a.t - b.t);
  }
  function renderMessages(T) {
    const body = $('#waBody');
    const n = S.msgs.filter((m) => m.t <= T).length;
    if (n === S.shown) return;
    const append = S.shown >= 0 && n > S.shown;
    if (!append) body.innerHTML = '';
    let lastDay = append && S.shown > 0 ? dayStart(S.msgs[S.shown - 1].t) : null;
    for (let i = append ? S.shown : 0; i < n; i++) {
      const m = S.msgs[i];
      if (dayStart(m.t) !== lastDay) { lastDay = dayStart(m.t); body.appendChild(el('div', { class: 'wa-day' }, fDate.format(m.t))); }
      body.appendChild(el('div', { class: 'wa-msg k-' + m.k }, `${m.html}<span class="wa-time">${fTime.format(m.t)}</span>`));
    }
    if (!n) body.innerHTML = '<div class="wa-empty">Tekan ▶</div>';
    S.shown = n;
    body.scrollTop = body.scrollHeight;
    const last = S.msgs[n - 1];
    $('#waStatus').textContent = last && T - last.t < 30 * 60e3 ? 'mengetik…' : 'online';
  }

  // ------------------------------------------------------------------ 4. timbang
  const todayKey = () => 'digestra.timbang.' + isoDay(Date.now());
  const loadToday = () => { if (S.booth) return S.boothToday.slice(); try { return JSON.parse(localStorage.getItem(todayKey())) || []; } catch (e) { return []; } };
  const saveToday = (a) => { if (S.booth) { S.boothToday = a; return; } try { localStorage.setItem(todayKey(), JSON.stringify(a)); } catch (e) { /* mode privat */ } };

  function buildOmpreng() {
    const o = $('#ompreng');
    o.innerHTML = '';
    sv('rect', { x: 2, y: 2, width: 416, height: 256, rx: 30, fill: '#D9DCDD', stroke: '#B9BEC0', 'stroke-width': 3 }, o);
    const cells = [
      { k: 'karbo', x: 18, y: 18, w: 196, h: 224 },
      { k: 'protein', x: 226, y: 18, w: 176, h: 104 },
      { k: 'sayur', x: 226, y: 134, w: 84, h: 108 },
      { k: 'buah', x: 318, y: 134, w: 84, h: 108 },
    ];
    for (const c of cells) {
      const cat = CATS.find((z) => z.key === c.k);
      sv('rect', { class: 'cell', 'data-cat': c.k, x: c.x, y: c.y, width: c.w, height: c.h, rx: 16, fill: cat.color, stroke: '#fff', 'stroke-width': 4 }, o)
        .addEventListener('click', () => { touched(); weigh(c.k); });
      sv('text', { x: c.x + c.w / 2, y: c.y + c.h / 2 + 6, 'text-anchor': 'middle' }, o).textContent = cat.short;
    }
    $('#npBtn').onclick = () => { touched(); weigh('nonpangan'); };
    renderToday();
  }
  let busy = false;
  function weigh(key) {
    if (busy) return;
    busy = true;
    const c = CATS.find((z) => z.key === key);
    const kg = +(c.range[0] + Math.random() * (c.range[1] - c.range[0])).toFixed(2);
    $$('#ompreng .cell').forEach((r) => r.classList.toggle('dim', r.dataset.cat !== key));
    $('#npBtn').classList.toggle('active', key === 'nonpangan');
    $('#scaleCat').textContent = c.short;
    $('#scaleRoute').innerHTML = '&nbsp;';
    const t0 = performance.now();
    (function step(now) {
      const p = Math.min(1, (now - t0) / 900);
      $('#scaleNum').textContent = fmt(Math.max(0, kg * (1 - Math.pow(1 - p, 3)) + (p < 1 ? Math.sin(p * 18) * (1 - p) * 0.08 : 0)), 2);
      if (p < 1) return requestAnimationFrame(step);
      $('#scaleRoute').textContent = '✓ → ' + c.route;
      const a = loadToday(); a.push({ t: Date.now(), cat: key, kg }); saveToday(a);
      renderToday();
      setTimeout(() => { busy = false; $$('#ompreng .cell').forEach((r) => r.classList.remove('dim')); $('#npBtn').classList.remove('active'); }, 700);
    })(t0);
  }
  function renderToday() {
    const a = loadToday();
    const tot = a.reduce((s, r) => s + r.kg, 0);
    const tangki = a.filter((r) => CATS.find((c) => c.key === r.cat).route === 'Tangki biogas').reduce((s, r) => s + r.kg, 0);
    $('#todaySum').innerHTML = a.length
      ? `<span>Hari ini <b>${fmt(tot, 2)} kg</b></span><span>ke tangki <b>${fmt(tangki, 2)} kg</b></span>`
      : '';
    const tb = S.D.timbang || [];
    if (tb.length) {
      const day = isoDay(tb[tb.length - 1].t), rs = tb.filter((r) => isoDay(r.t) === day);
      const kg = rs.filter((r) => r.cat !== 'nonpangan').reduce((s, r) => s + r.kg, 0);
      $('#todaySum').innerHTML += `<span>Stasiun timbang <b>${fmt(kg, 2)} kg</b> · ${rs.length}× · ${fDay.format(rs[rs.length - 1].t)}</span>`;
    }
  }

  // ------------------------------------------------------------------ 5. laporan
  function reportRows() {
    const rt = S.D.rekap_timbang || [];
    const rows = (rt.length ? rt : (S.D.umpan || [])).map((u) => ({ ...u }));
    const a = loadToday();
    if (a.length) {
      const r = { tgl: isoDay(Date.now()), demo: true };
      for (const c of CATS) r[c.key] = a.filter((z) => z.cat === c.key).reduce((s, z) => s + z.kg, 0);
      rows.push(r);
    }
    for (const r of rows) r.total = CATS.reduce((s, c) => s + (r[c.key] || 0), 0);
    return rows;
  }
  function buildStack() {
    const rows = reportRows();
    $('#catLegend').innerHTML = CATS.map((c) => `<span><i style="background:${c.color}"></i>${c.short}</span>`).join('');
    const box = $('#stackChart');
    box.innerHTML = '';
    const W = box.clientWidth, H = box.clientHeight;
    if (!W || !H || !rows.length) return;
    const m = { l: 10, r: 10, t: 26, b: 28 };
    const max = Math.max(...rows.map((r) => r.total)) * 1.05 || 1;
    const svg = sv('svg', { viewBox: `0 0 ${W} ${H}` }, box);
    const bw = (W - m.l - m.r) / rows.length;
    const y = (v) => m.t + (1 - v / max) * (H - m.t - m.b);
    if (contoh()) sv('text', { class: 'stamp-svg', x: W - m.r, y: 12, 'text-anchor': 'end' }, svg).textContent = 'DATA CONTOH';
    rows.forEach((r, i) => {
      let acc = 0;
      const w = Math.min(bw * 0.6, 70), x0 = m.l + i * bw + (bw - w) / 2;
      for (const c of CATS) {
        const v = r[c.key] || 0;
        if (!v) continue;
        sv('rect', { x: x0, y: y(acc + v), width: w, height: Math.max(0, y(acc) - y(acc + v) - 2), rx: 4, fill: c.color, opacity: r.demo ? 0.7 : 1 }, svg);
        acc += v;
      }
      sv('text', { class: 'tot', x: x0 + w / 2, y: y(acc) - 8, 'text-anchor': 'middle' }, svg).textContent = fmt(r.total, 1);
      sv('text', { x: x0 + w / 2, y: H - 6, 'text-anchor': 'middle' }, svg).textContent = r.demo ? 'hari ini' : fDay.format(parseDay(r.tgl));
    });
    sv('text', { x: m.l, y: 12 }, svg).textContent = 'kg per hari';
  }
  function buildTable() {
    const rows = reportRows();
    const sum = (k) => rows.reduce((s, r) => s + (r[k] || 0), 0);
    $('#repTable').innerHTML =
      `<thead><tr><th>Tanggal</th>${CATS.map((c) => `<th>${c.short}</th>`).join('')}<th>Total (kg)</th></tr></thead><tbody>` +
      rows.map((r) => `<tr><td>${fDate.format(parseDay(r.tgl))}${r.demo ? ' (demo)' : ''}</td>${CATS.map((c) => `<td>${fmt(r[c.key], 2)}</td>`).join('')}<td><b>${fmt(r.total, 2)}</b></td></tr>`).join('') +
      `</tbody><tfoot><tr><td>Jumlah</td>${CATS.map((c) => `<td>${fmt(sum(c.key), 2)}</td>`).join('')}<td>${fmt(sum('total'), 2)}</td></tr></tfoot>`;
  }

  // ------------------------------------------------------------------ 6. AI vs tanpa AI
  function gasTotal(k) {
    const rows = (S.D.harian || []).filter((r) => r.sel === k);
    return { gas: rows.reduce((s, r) => s + (r.gas_nml || 0), 0) / 1000, feed: rows.reduce((s, r) => s + (r.umpan_g || 0), 0) / 1000 };
  }
  function renderVersus(animate) {
    const A = gasTotal('A'), B = gasTotal('B');
    const box = $('#versus');
    if (!A.gas || !B.gas) { box.innerHTML = '<div class="vdiff"><span>Belum ada data gas harian</span></div>'; return; }
    const max = Math.max(A.gas, B.gas);
    const diff = ((B.gas - A.gas) / A.gas) * 100;
    const tag = contoh() ? '<span class="tag tag-contoh">data contoh</span>' : '<span class="tag tag-terukur">terukur</span>';
    box.innerHTML = `
      <div class="vbar" style="--c:${TANKS.A.hex}"><div class="val">${fmt(A.gas, 0)} L</div><div class="bar" data-h="${(A.gas / max) * 100}"></div><div class="lbl">Tanpa AI</div><div class="sub">Tangki A</div></div>
      <div class="vdiff"><b>${diff >= 0 ? '+' : ''}${fmt(diff, 0)}%</b><span>isian sama ±${fmt(B.feed, 1)} kg</span><br>${tag}</div>
      <div class="vbar" style="--c:${TANKS.B.hex}"><div class="val">${fmt(B.gas, 0)} L</div><div class="bar" data-h="${(B.gas / max) * 100}"></div><div class="lbl">Dengan AI</div><div class="sub">Tangki B</div></div>`;
    const bars = $$('#versus .bar');
    bars.forEach((b) => { b.style.height = animate ? '0%' : b.dataset.h * 0.8 + '%'; });
    if (animate) requestAnimationFrame(() => requestAnimationFrame(() => bars.forEach((b) => { b.style.height = b.dataset.h * 0.8 + '%'; })));
  }

  // ------------------------------------------------------------------ 7. dampak
  function buildDampak() {
    const nat = (REF.kgPerSppg * 365 * REF.jumlahSppg) / 1e6;
    const items = [
      { v: '±' + fmt(REF.kgPerSppg, 0), u: 'kg/hari', l: 'sisa diolah per SPPG', tag: 'target' },
      { v: '±' + fmt(Math.round(nat), 0) + ' rb', u: 'ton/tahun', l: `jika ${fmt(REF.jumlahSppg, 0)} SPPG`, tag: 'proyeksi' },
      { v: fmt(REF.simM3Hari, 2), u: 'm³ biogas/hari', l: 'tangki 1.000 L', tag: 'simulasi' },
    ];
    $('#bigNums').innerHTML = items.map((i) => `<div class="bn"><div class="bn-val">${i.v}</div><div class="bn-unit">${i.u}</div><div class="bn-lbl">${i.l}</div><span class="tag tag-${i.tag}">${i.tag}</span></div>`).join('');
  }

  // ------------------------------------------------------------------ waktu & putar ulang
  function setT(T, fromScrub) {
    S.T = Math.max(S.t0, Math.min(S.t1, T));
    if (!fromScrub) $('#scrub').value = Math.round(((S.T - S.t0) / (S.t1 - S.t0)) * 1000);
    $('#timeLbl').textContent = fDate.format(S.T) + ' · ' + fTime.format(S.T);
    renderTanks(S.T);
    renderPh(S.T);
    renderLead(S.T);
    renderMessages(S.T);
  }
  let raf = 0, last = 0, hold = 0, onEnd = null;
  function play() {
    if (S.T >= S.t1) setT(S.t0);
    S.playing = true; last = 0;
    $('#playIcon').setAttribute('d', 'M6 4h4v16H6zM14 4h4v16h-4z');
    raf = requestAnimationFrame(tick);
  }
  function pause() {
    S.playing = false; cancelAnimationFrame(raf);
    $('#playIcon').setAttribute('d', 'M7 4l13 8-13 8z');
  }
  function tick(ts) {
    if (!S.playing) return;
    const dt = last ? Math.min(100, ts - last) : 0; last = ts;
    if (ts < hold) { raf = requestAnimationFrame(tick); return; }
    let rate = (S.t1 - S.t0) / 40000;  // ±40 dtk untuk seluruh data
    if (S.keyEvents.some((t) => Math.abs(t - S.T) < 4 * HOUR)) rate *= 0.3;
    const next = S.T + rate * dt;
    const hit = S.keyEvents.find((t) => S.T < t && next >= t);
    if (hit) { setT(hit); hold = ts + 1800; } else setT(next);
    if (S.T >= S.t1) { pause(); if (onEnd) onEnd(); return; }
    raf = requestAnimationFrame(tick);
  }

  // ------------------------------------------------------------------ booth
  // Peringatan (putar ulang penuh) → pesan → tangki → timbang → laporan → AI → dampak → pengaman → ulang.
  const idx = (id) => screens().findIndex((s) => s.dataset.id === id);
  let timers = [], idleT = 0;
  const later = (fn, ms) => timers.push(setTimeout(fn, ms));
  function boothStop() { timers.forEach(clearTimeout); timers = []; onEnd = null; }
  function boothLoop() {
    boothStop();
    S.boothToday = [];
    renderToday();
    go(idx('peringatan'));
    setT(S.t0);
    onEnd = () => {
      const seq = [['pesan', 7000], ['tangki', 7000], ['timbang', 10000], ['laporan', 7000], ['ai', 7000], ['dampak', 8000], ['pengaman', 6000]];
      let at = 4000;
      for (const [id, dur] of seq) {
        later(() => {
          go(idx(id));
          if (id === 'timbang') ['karbo', 'protein', 'buah'].forEach((k, i) => later(() => weigh(k), 1200 + i * 2600));
        }, at);
        at += dur;
      }
      later(boothLoop, at);
    };
    later(play, 1000);
  }
  function setBooth(on) {
    S.booth = on;
    document.body.classList.toggle('booth', on);
    clearTimeout(idleT);
    if (on) {
      if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen().catch(() => {});
      boothLoop();
    } else {
      boothStop();
      if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
      renderToday();
    }
  }
  // Sentuhan saat booth: putaran berhenti, lanjut lagi setelah 45 dtk tanpa sentuhan.
  function touched() {
    if (!S.booth) return;
    boothStop();
    clearTimeout(idleT);
    idleT = setTimeout(() => { if (S.booth) { pause(); boothLoop(); } }, 45000);
  }

  // ------------------------------------------------------------------ toast & init
  let toastT;
  function toast(msg) { const t = $('#toast'); t.textContent = msg; t.classList.add('show'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('show'), 2000); }

  function bind() {
    $('#btnPrev').onclick = () => { touched(); go(S.screen - 1); };
    $('#btnNext').onclick = () => { touched(); go(S.screen + 1); };
    $('#btnPlay').onclick = () => { touched(); S.playing ? pause() : play(); };
    $('#scrub').oninput = (e) => { touched(); pause(); setT(S.t0 + (e.target.value / 1000) * (S.t1 - S.t0), true); };
    $('#btnBooth').onclick = () => setBooth(!S.booth);
    $('#btnPrint').onclick = () => { buildTable(); window.print(); };
    $('#btnTable').onclick = (e) => { buildTable(); const w = $('#tableWrap'); w.hidden = !w.hidden; e.currentTarget.classList.toggle('on', !w.hidden); };
    document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement && S.booth) setBooth(false); });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'b' || e.key === 'B') return setBooth(!S.booth);
      if (e.key === 'Escape') { if (S.booth) setBooth(false); $('#tableWrap').hidden = true; return; }
      touched();
      if (e.key === 'ArrowRight' || e.key === 'PageDown') go(S.screen + 1);
      else if (e.key === 'ArrowLeft' || e.key === 'PageUp') go(S.screen - 1);
      else if (e.key === ' ') { e.preventDefault(); S.playing ? pause() : play(); }
      else if (/^[1-9]$/.test(e.key) && +e.key <= screens().length) go(+e.key - 1);
    });
    let rz;
    window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => renderScreen(screens()[S.screen].dataset.id, false), 150); });
  }

  function init(D, keepEnd) {
    prepare(D);
    const b = $('#dataBadge');
    b.className = 'data-badge ' + (contoh() ? 'contoh' : 'uji');
    b.textContent = contoh() ? 'DATA CONTOH' : 'DATA UJI · ' + fTime.format(Date.parse(D.dibuat));
    b.title = contoh() ? 'Log ESP32 di repo masih contoh format, bukan hasil uji.' : 'Diperbarui ' + D.dibuat;
    buildTanks();
    buildOmpreng();
    buildDampak();
    S.shown = -1;
    setT(keepEnd === false ? S.t0 : S.t1);
    go(S.screen);
  }

  // Data uji: muat ulang data/dataset.js tiap 60 dtk (ditulis ulang oleh build_dataset.py --watch)
  setInterval(() => {
    if (!S.D || S.D.label !== 'uji' || S.playing) return;
    const s = document.createElement('script');
    s.src = 'data/dataset.js?ts=' + Date.now();
    s.onload = () => { s.remove(); if (window.DIGESTRA_DATA.dibuat !== S.D.dibuat) init(window.DIGESTRA_DATA, S.T >= S.t1); };
    s.onerror = () => s.remove();
    document.head.appendChild(s);
  }, 60000);

  if (!window.DIGESTRA_DATA) {
    $('#stage').innerHTML = '<section class="screen active"><h1 class="title">Data belum ada</h1><p>Jalankan <code>python tools/build_dataset.py</code></p></section>';
    return;
  }
  bind();
  buildSteps();
  init(window.DIGESTRA_DATA);
})();
