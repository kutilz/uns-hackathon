(function () {
  'use strict';
  const M = Mesin, S = Sambung, $ = (s) => document.querySelector(s);
  // /laptop atau /ipad; dari berkas: layar.html?d=ipad
  const DIRI = (location.pathname.match(/\/(laptop|ipad)$/) || [])[1] || new URLSearchParams(location.search).get('d') || 'laptop';
  document.body.classList.add(DIRI);
  const BAWAAN = { laptop: 'pantau', ipad: 'promo' }[DIRI] || 'pantau';
  const nf = [0, 1, 2].map((d) => new Intl.NumberFormat('id-ID', { minimumFractionDigits: d, maximumFractionDigits: d }));
  const a = (v, d) => nf[d].format(v);
  const teks = (n, s) => { if (n.textContent !== s) n.textContent = s; };

  const PIL = { aman: 'Aman', waspada: 'Mulai asam', asam: 'Asam', pulih: 'Membaik', dingin: 'Dingin', tekanan: 'Gas berlebih', listrik: 'Katup tutup' };
  const I = {
    cek: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    seru: '<path d="M12 5v9M12 18.4v.1"/>',
    tetes: '<path d="M12 3.5c3.6 4.4 5.6 7.3 5.6 10.2a5.6 5.6 0 0 1-11.2 0C6.4 10.8 8.4 7.9 12 3.5z"/>',
    naik: '<path d="M4 16l5.5-5.5 3.5 3.5L20 7M14.5 7H20v5.5"/>',
    suhu: '<path d="M10 13.5V5.5a2 2 0 0 1 4 0v8a4 4 0 1 1-4 0zM12 10v6"/>',
    awan: '<path d="M7 18h10a3.8 3.8 0 0 0 .6-7.5A5.6 5.6 0 0 0 6.8 11 3.5 3.5 0 0 0 7 18z"/>',
    colok: '<path d="M9 3.5v4M15 3.5v4M6.5 7.5h11V11a5.5 5.5 0 0 1-11 0zM12 16.5v4"/>',
    timbang: '<path d="M4 6h16M12 6v3M5 20h14l1-11H4z"/><path d="M12 16l2.4-3"/>',
    hitung: '<path d="M6 3.5h12v17H6zM9 7.5h6M9 12h.1M12 12h.1M15 12h.1M9 16h.1M12 16h.1M15 16h.1"/>',
    tangki: '<path d="M6 7.5C6 5.8 8.7 4.5 12 4.5s6 1.3 6 3v9c0 1.7-2.7 3-6 3s-6-1.3-6-3zM6 7.5c0 1.7 2.7 3 6 3s6-1.3 6-3"/>',
    api: '<path d="M12 3c3 4 6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 3-7 6-11z"/><path d="M12 13c1.4 1.8 2.5 2.8 2.5 4.6a2.5 2.5 0 0 1-5 0c0-1.8 1.1-2.8 2.5-4.6z"/>',
    panah: '<path d="M9 5l7 7-7 7"/>',
  };
  const svg = (k) => `<svg viewBox="0 0 24 24" aria-hidden="true">${I[k]}</svg>`;

  // Bahasa pengunjung umum: manfaat dulu, tanpa istilah teknis.
  // j judul, p penjelasan, l yang harus dilakukan, s alasan singkat di layar laptop, alur = langkah yang disorot
  const CERITA = {
    aman:    { ikon: 'cek',   alur: -1, j: () => 'Semua tangki sehat',           p: 'Sisa makanan diurai jadi gas untuk memasak.',                l: 'Isi seperti biasa',                     s: 'Takaran 200 gram per tangki, aduk sesuai jadwal.' },
    waspada: { ikon: 'seru',  alur: 1,  j: (k) => `Tangki ${k} mulai asam`,      p: 'Gasnya turun, padahal dari luar belum kelihatan apa-apa.',   l: 'Jangan diisi dulu hari ini',            s: 'gasnya turun dan pH ikut turun.' },
    asam:    { ikon: 'tetes', alur: 2,  j: (k) => `Tangki ${k} sudah asam`,      p: 'Isiannya kebanyakan, jadi bakteri pembuat gas melemah.',     l: 'Stop isian, beri soda kue, aduk',       s: 'pH di bawah 6,5. Bakteri pembuat gas melemah.' },
    pulih:   { ikon: 'naik',  alur: 2,  j: (k) => `Tangki ${k} membaik`,         p: 'Asamnya berkurang dan gasnya naik lagi.',                    l: 'Isi sedikit dulu, separuh takaran',     s: 'pH naik lagi, isian ditambah pelan-pelan.' },
    dingin:  { ikon: 'suhu',  alur: 2,  j: (k) => `Tangki ${k} kedinginan`,      p: 'Di bawah 30 °C, bakteri pembuat gas bekerja lambat.',        l: 'Periksa pemanasnya',                    s: 'suhu di bawah 30 °C, gas ikut turun.' },
    tekanan: { ikon: 'awan',  alur: 3,  j: (k) => `Gas di tangki ${k} berlebih`, p: 'Kelebihannya keluar sendiri lewat pipa air, tanpa listrik.', l: 'Periksa selang ke kompor',              s: 'kelebihan gas keluar sendiri lewat pipa air.' },
    listrik: { ikon: 'colok', alur: 3,  j: () => 'Listrik padam, tetap aman',    p: 'Katup gas menutup sendiri, tidak menunggu komputer.',        l: 'Tunggu listrik menyala lagi',           s: 'Katup gas sudah menutup sendiri.' },
  };

  // ---------- rangka ----------
  const KOL = { A: '#5F6E7D', B: '#11895D', C: '#7656D6' };
  const GEL = [[30, 0], [58, 0.9], [86, 1.6], [44, 2.1], [98, 0.5]];
  $('#tangki3').innerHTML = M.TANGKI.map((k) => `<div class="kartu tk" id="tk${k}" data-st="aman">
    <div class="gbr"><svg viewBox="0 0 120 160" aria-hidden="true"><defs><clipPath id="cl${k}"><rect x="6" y="18" width="108" height="138" rx="16"/></clipPath></defs>
      <rect x="44" y="2" width="32" height="14" rx="4" fill="#8494A8"/><rect x="6" y="18" width="108" height="138" rx="16" fill="#F4F6FA"/>
      <g clip-path="url(#cl${k})"><path class="isi" d="M0 62 Q30 54 60 62 T120 62 V160 H0Z"/>${GEL.map(([x, d], i) => `<circle class="gel" cx="${x}" cy="150" r="${3 + i % 3}" style="animation-delay:-${d}s"/>`).join('')}</g>
      <rect x="6" y="18" width="108" height="138" rx="16" fill="none" stroke="#8494A8" stroke-width="4"/></svg></div>
    <div class="atas"><span class="nama">Tangki ${k}</span><span class="pil"></span></div>
    <div class="ph"><span></span><small>pH</small></div>
    <dl><div><dt>Gas</dt><dd class="gas"><span></span> <small>L/hari</small></dd></div><div><dt>Suhu</dt><dd class="suhu"><span></span> <small>°C</small></dd></div><div><dt>Tekanan</dt><dd class="tek"><span></span> <small>kPa</small></dd></div></dl>
  </div>`).join('');
  $('#alur').innerHTML = [['timbang', 'Timbang sisa'], ['hitung', 'Hitung takaran'], ['tangki', 'Urai di tangki'], ['api', 'Gas ke kompor']]
    .map(([i, t]) => `<div class="lg">${svg(i)}${t}</div>`).join(`<div class="pn">${svg('panah')}</div>`);
  $('#katList').innerHTML = M.KATEGORI.map((x) => `<li id="kt-${x.id}" style="--c:${x.warna}"><span>${x.nama}</span><b></b><i></i></li>`).join('');

  // ---------- gambar ----------
  let infoKini = '', tampilKini = '';
  function pilihTampil(p, kini) {
    const mau = S.st.layar[DIRI] || 'auto';
    if (mau !== 'auto' && $('#v-' + mau)) return mau;
    if (DIRI === 'ipad') return BAWAAN; // promo tidak disela; layar lain dipilih dari panel HP
    const w = p.timbang, baru = w.akhir && kini - w.akhir.t < 6000;
    if (baru || w.g > 30) return 'timbang';
    if (DIRI === 'laptop' && (p.stat === 'tekanan' || p.stat === 'listrik')) return 'pengaman';
    return BAWAAN;
  }

  function gambarTangki(p) {
    for (const k of M.TANGKI) {
      const t = p.t[k], n = $('#tk' + k);
      if (n.dataset.st !== t.st) n.dataset.st = t.st;
      teks(n.querySelector('.pil'), PIL[t.st]);
      teks(n.querySelector('.ph span'), a(t.ph, 2));
      teks(n.querySelector('.gas span'), a(t.gas, 1));
      teks(n.querySelector('.suhu span'), a(t.suhu, 1));
      teks(n.querySelector('.tek span'), a(t.tek, 1));
      n.querySelector('.gas').classList.toggle('jelek', t.st !== 'aman' && t.gas < M.DASAR[k].gas * 0.8);
      n.querySelector('.suhu').classList.toggle('jelek', t.suhu < M.SUHU_MIN);
      n.querySelector('.tek').classList.toggle('jelek', t.tek > M.TEKAN_MAKS);
      const dur = t.gas < 4 ? '7s' : t.gas < 7 ? '4.4s' : '2.6s'; // gelembung melambat saat gas turun
      if (n.style.getPropertyValue('--dur') !== dur) n.style.setProperty('--dur', dur);
    }
    const c = CERITA[p.stat];
    teks($('#saranJudul'), c.l);
    teks($('#saranIsi'), (p.stat === 'aman' || p.stat === 'listrik' ? '' : `Tangki ${p.utama}: `) + c.s);
  }

  function gambarGrafik(p, kini) {
    const box = $('#grafik'), W = box.clientWidth, H = box.clientHeight;
    if (!W || !H) return;
    const f = parseFloat(getComputedStyle(document.documentElement).fontSize) * 1.05;
    const L = f * 5.4, R = f * 5.2, T = f * 2.1, B = f * 1.8, lo = 6.0, hi = 7.3;
    const x = (l) => L + (1 - l / M.JENDELA_S) * (W - L - R);
    const y = (v) => T + (hi - v) / (hi - lo) * (H - T - B);
    const merah = '#C2341D', jingga = '#B45309', abu = '#5B6779', yA = y(M.PH_ASAM);
    let g = `<svg viewBox="0 0 ${W} ${H}" font-size="${f}" font-weight="700">
      <rect x="${L}" y="${yA}" width="${W - L - R}" height="${H - B - yA}" fill="${merah}" opacity=".07"/>
      <line x1="${L}" x2="${W - R}" y1="${yA}" y2="${yA}" stroke="${merah}" stroke-width="2" stroke-dasharray="7 6"/>
      <text x="${L - f * 0.6}" y="${yA + f * 0.35}" text-anchor="end" fill="${merah}">asam 6,5</text>
      <line x1="${L}" x2="${W - R}" y1="${y(7)}" y2="${y(7)}" stroke="#DFE4EC" stroke-width="1.5"/>
      <text x="${L - f * 0.6}" y="${y(7) + f * 0.35}" text-anchor="end" fill="${abu}">7,0</text>
      <text x="${L}" y="${H - f * 0.2}" fill="${abu}">2 hari lalu</text>
      <text x="${(L + W - R) / 2}" y="${H - f * 0.2}" text-anchor="middle" fill="${abu}">kemarin</text>
      <text x="${W - R}" y="${H - f * 0.2}" text-anchor="end" fill="${abu}">sekarang</text>`;
    const ujung = [];
    for (const k of M.TANGKI) {
      const d = M.riwayat(p.seg, k, kini), n = d.length - 1;
      const tebal = k === p.utama && p.stat !== 'aman' ? 5 : 3;
      g += `<polyline points="${d.map(([l, v]) => x(l).toFixed(1) + ',' + y(v).toFixed(1)).join(' ')}" fill="none" stroke="${KOL[k]}" stroke-width="${tebal}" stroke-linejoin="round" stroke-linecap="round"/>`;
      ujung.push({ k, y: y(d[n][1]) });
      for (const e of M.kejadian(p.seg, k, kini)) {
        const i = Math.max(0, Math.min(n, Math.round((1 - e.lalu / M.JENDELA_S) * n)));
        const ex = x(e.lalu), ey = y(d[i][1]), w = e.st === 'asam' ? merah : jingga;
        const jangkar = e.st === 'asam' || ex < L + f * 6 ? 'start' : 'end';
        g += `<line x1="${ex}" x2="${ex}" y1="${f * 1.5}" y2="${ey}" stroke="${w}" stroke-width="2"/>
          <circle cx="${ex}" cy="${ey}" r="${f * 0.42}" fill="${w}" stroke="#fff" stroke-width="2.5"/>
          <text x="${ex}" y="${f * 1.1}" text-anchor="${jangkar}" font-weight="800" fill="${w}">${e.st === 'asam' ? 'Asam' : 'Peringatan'}</text>`;
      }
    }
    ujung.sort((m, n) => m.y - n.y);
    for (let i = 1; i < ujung.length; i++) ujung[i].y = Math.max(ujung[i].y, ujung[i - 1].y + f * 1.15);
    for (const u of ujung) g += `<text x="${W - R + f * 0.6}" y="${u.y + f * 0.35}" font-weight="800" fill="${KOL[u.k]}">Tangki ${u.k}</text>`;
    box.innerHTML = g + '</svg>';
  }

  function gambarInfo(p, kini) {
    const kunci = p.stat + p.utama, c = CERITA[p.stat];
    if (kunci !== infoKini) {
      infoKini = kunci;
      $('#infoIkon').innerHTML = svg(c.ikon);
      $('#infoTeks').innerHTML = `<div class="ganti"><h1>${c.j(p.utama)}</h1><p>${c.p}</p><div class="lakukan">${c.l}</div></div>`;
    }
    const on = c.alur < 0 ? Math.floor(kini / 2200) % 4 : c.alur; // saat aman, alurnya berjalan sendiri
    document.querySelectorAll('#alur .lg').forEach((n, i) => n.classList.toggle('on', i === on));
  }

  function gambarTimbang(p, kini) {
    const w = p.timbang, baru = !!(w.akhir && kini - w.akhir.t < 6000);
    const nama = (id) => (M.KATEGORI.find((x) => x.id === id) || {}).nama || '';
    $('#berat').classList.toggle('catat', baru);
    teks($('#bNum'), a((baru ? w.akhir.g : w.g < 5 ? 0 : w.g) / 1000, 2));
    teks($('#bKat'), baru ? nama(w.akhir.kat) : w.g > 30 ? nama(w.kat) || 'Ember di timbangan' : 'Timbangan');
    teks($('#bStat'), baru ? 'Tercatat' : w.g <= 30 ? 'Taruh ember, pilih isinya' : w.stabil ? 'Siap dicatat' : 'Menunggu angka diam');
    teks($('#tot'), a(w.jumlah / 1000, 1));
    const maks = Math.max(...Object.values(w.total), 1);
    for (const x of M.KATEGORI) {
      const n = $('#kt-' + x.id);
      teks(n.querySelector('b'), a(w.total[x.id] / 1000, 2) + ' kg');
      n.style.setProperty('--p', w.total[x.id] / maks * 100);
    }
  }

  function gambar() {
    const kini = S.kini(), p = M.potret(S.st, kini), v = pilihTampil(p, kini);
    if (document.body.dataset.st !== p.stat) document.body.dataset.st = p.stat;
    teks($('#ringkas'), p.stat === 'aman' ? 'Semua tangki aman' : CERITA[p.stat].j(p.utama));
    if (v !== tampilKini) {
      tampilKini = v;
      document.querySelectorAll('.tampil').forEach((n) => n.classList.toggle('on', n.id === 'v-' + v));
      if (v === 'promo') Promo.main(); else Promo.jeda();
      const vid = $('#video');
      if (v === 'video') {
        if (!vid.src) vid.src = '/video.mp4';
        vid.play().catch(() => {});
      } else vid.pause();
    }
    $('#ringkas').classList.toggle('sama', v === 'info'); // judul di bawahnya sudah mengatakan hal yang sama
    if (v === 'pantau') { gambarTangki(p); gambarGrafik(p, kini); }
    if (v === 'info') gambarInfo(p, kini);
    if (v === 'timbang') gambarTimbang(p, kini);
    if (v === 'pengaman') document.querySelectorAll('.jaga .kartu').forEach((n) => n.classList.toggle('on', n.dataset.g === p.stat));
  }
  let galat = false;
  setInterval(() => { try { gambar(); galat = false; } catch (e) { if (!galat) console.error(e); galat = true; } }, 125);
  S.mulaiTanya(DIRI);

  // ketuk dua kali = layar penuh (iPad: pakai "Tambah ke Layar Utama")
  document.addEventListener('dblclick', () => {
    if (document.fullscreenElement) document.exitFullscreen();
    else if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen().catch(() => {});
  });
})();
