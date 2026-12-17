// Mesin skenario booth DIGESTRA. Dipakai bersama oleh server (Node) dan semua layar (peramban),
// jadi angka di laptop, iPad, HP, dan LCD alat selalu sama walau tiap layar menghitung sendiri.
//
// Semua angka di sini SIMULASI. Rentangnya mengikuti log contoh di Logbook Digestra (Sel A/B/C).
// Nilai = fungsi murni dari (daftar skenario, waktu): tidak ada data yang dikirim terus-menerus,
// sehingga layar yang putus dari server tetap bergerak.
(function (root, pabrik) {
  if (typeof module === 'object' && module.exports) module.exports = pabrik();
  else root.Mesin = pabrik();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const JAM_PER_DETIK = 2;      // 1 detik di booth = 2 jam di tangki
  const JENDELA_S = 24;         // grafik menampilkan 24 detik = 2 hari terakhir
  const PH_ASAM = 6.5;          // sama dengan alarm firmware
  const SUHU_MIN = 30;          // sama dengan catatan alarm firmware (30-40 C)
  const TEKAN_MAKS = 1.0;       // kPa; water seal 10-15 cm = 1,0-1,5 kPa (Dokumen Teknis, Tabel 2)
  const TANGKI = ['A', 'B', 'C'];
  const DASAR = {
    A: { ph: 6.98, gas: 9.3, suhu: 35.1, tek: 0.42 },
    B: { ph: 7.12, gas: 10.1, suhu: 34.9, tek: 0.45 },
    C: { ph: 7.05, gas: 9.1, suhu: 35.0, tek: 0.40 },
  };
  // target: angka = nilai tujuan, {x} = kali nilai dasar. tau dalam jam tangki.
  const SKENARIO = {
    normal:     { nama: 'Normal',         target: {},                                    tau: { ph: 6, gas: 5, suhu: 4, tek: 3 } },
    peringatan: { nama: 'Mulai asam',     target: { ph: 6.72, gas: { x: 0.6 } },         tau: { ph: 14, gas: 8, suhu: 5, tek: 3 } },
    asam:       { nama: 'Sudah asam',     target: { ph: 6.15, gas: { x: 0.3 } },         tau: { ph: 14, gas: 10, suhu: 5, tek: 3 } },
    pulih:      { nama: 'Dipulihkan',     target: {},                                    tau: { ph: 16, gas: 18, suhu: 5, tek: 3 } },
    dingin:     { nama: 'Pemanas mati',   target: { suhu: 27.5, gas: { x: 0.55 } },      tau: { ph: 10, gas: 12, suhu: 8, tek: 3 } },
    tekanan:    { nama: 'Gas berlebih',   target: { tek: 1.25 },                         tau: { ph: 10, gas: 8, suhu: 5, tek: 4 } },
    listrik:    { nama: 'Listrik padam',  target: { suhu: 31.5 }, semua: true,           tau: { ph: 10, gas: 10, suhu: 30, tek: 4 } },
  };
  const KATEGORI = [
    { id: 'karbohidrat', nama: 'Karbohidrat', warna: '#E3B53F' },
    { id: 'protein', nama: 'Protein', warna: '#C0603A' },
    { id: 'sayur', nama: 'Sayur', warna: '#58A834' },
    { id: 'buah', nama: 'Buah', warna: '#F08A2E' },
    { id: 'non_pangan', nama: 'Non-pangan', warna: '#8F928E' },
  ];
  const AWAL_G = { karbohidrat: 3200, protein: 1400, sayur: 2600, buah: 900, non_pangan: 500 };

  // putaran otomatis (detik sejak awal putaran). Ujung = awal, jadi berulang tanpa loncat.
  const PUTARAN = 96;
  const AUTO_SEG = [[0, 'normal'], [22, 'peringatan'], [25.5, 'asam'], [46, 'pulih'], [72, 'normal']];
  const AUTO_TIMBANG = [[6, 'sayur', 2350], [78, 'karbohidrat', 3100], [87, 'protein', 1250]];
  const AUTO_TANGKI = 'C';

  const punya = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
  const acak = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
  // riak sensor kecil, halus, dan sama di semua layar
  function riak(t, benih) {
    const i = Math.floor(t), f = t - i, u = f * f * (3 - 2 * f);
    return (acak(i % 9973 + benih) * (1 - u) + acak((i + 1) % 9973 + benih) * u) * 2 - 1;
  }

  // Daftar skenario {t (ms), s, k} yang berlaku sampai waktu 'kini'
  function segmen(st, kini) {
    const seg = (st.seg || []).slice();
    if (st.mode !== 'auto') return seg;
    const t0 = st.autoT || 0;
    let n = Math.max(0, Math.floor((kini - t0) / 1000 / PUTARAN) - 1);
    const hasil = n > 0 ? [] : seg;
    for (; t0 + n * PUTARAN * 1000 <= kini; n++)
      for (const [d, s] of AUTO_SEG) {
        const t = t0 + (n * PUTARAN + d) * 1000;
        if (t <= kini) hasil.push({ t, s, k: AUTO_TANGKI });
      }
    return hasil;
  }

  function tujuan(sk, k, p) {
    const v = sk.target[p];
    return v == null ? DASAR[k][p] : typeof v === 'object' ? DASAR[k][p] * v.x : v;
  }

  // nilai bersih (tanpa riak) tangki k pada waktu t (ms) + skenario yang sedang berlaku untuknya
  function inti(seg, k, t) {
    const v = { ...DASAR[k] };
    let sk = SKENARIO.normal, id = 'normal', tA = -Infinity;
    const maju = (tB) => {
      if (tA === -Infinity) return;
      const jam = Math.max(0, (tB - tA) / 1000) * JAM_PER_DETIK;
      for (const p in v) { const g = tujuan(sk, k, p); v[p] = g + (v[p] - g) * Math.exp(-jam / sk.tau[p]); }
    };
    for (const s of seg) {
      if (s.t > t) break;
      maju(s.t);
      const b = SKENARIO[s.s] || SKENARIO.normal;
      const kena = b.semua || s.k === k;
      id = kena ? s.s : 'normal';
      sk = kena ? b : SKENARIO.normal;
      tA = s.t;
    }
    maju(t);
    return { v, id, sk };
  }

  function status(k, r) {
    const d = DASAR[k], v = r.v, naik = tujuan(r.sk, k, 'ph') >= v.ph;
    if (r.id === 'listrik') return 'listrik';
    if (v.tek > TEKAN_MAKS) return 'tekanan';
    if (v.ph < PH_ASAM) return 'asam';
    if (v.suhu < SUHU_MIN) return 'dingin';
    if (v.ph < d.ph - 0.08) return naik ? 'pulih' : v.gas < d.gas * 0.85 ? 'waspada' : 'aman';
    return 'aman';
  }

  function tangki(seg, k, t) {
    const r = inti(seg, k, t), b = k.charCodeAt(0) * 10, s = t / 1000;
    return {
      k, st: status(k, r), skenario: r.id,
      ph: r.v.ph + riak(s / 1.7, b) * 0.012,
      gas: Math.max(0, r.v.gas + riak(s / 2.3, b + 3) * 0.12),
      suhu: r.v.suhu + riak(s / 2.9, b + 5) * 0.15,
      tek: Math.max(0, r.v.tek + riak(s / 1.9, b + 7) * 0.015),
    };
  }

  // urutan = mana yang ditampilkan duluan kalau beberapa tangki bermasalah
  const GAWAT = ['aman', 'pulih', 'dingin', 'waspada', 'asam', 'tekanan', 'listrik'];
  function potret(st, kini) {
    const seg = segmen(st, kini);
    const t = {};
    let utama = 'A', stat = 'aman';
    for (const k of TANGKI) {
      t[k] = tangki(seg, k, kini);
      if (GAWAT.indexOf(t[k].st) > GAWAT.indexOf(stat)) { stat = t[k].st; utama = k; }
    }
    return { seg, t, stat, utama, timbang: timbang(st, kini) };
  }

  // riwayat pH untuk grafik: [detik yang lalu, ph]
  function riwayat(seg, k, kini, n = 97) {
    const hasil = [];
    for (let i = 0; i < n; i++) {
      const lalu = JENDELA_S * (1 - i / (n - 1));
      // riak memakai kisi waktu tetap supaya garis bergeser, bukan bergetar
      const t = kini - lalu * 1000;
      hasil.push([lalu, inti(seg, k, t).v.ph + riak(t / 1700, k.charCodeAt(0) * 10) * 0.012]);
    }
    return hasil;
  }
  // saat status tangki berubah jadi waspada / asam di dalam jendela grafik
  function kejadian(seg, k, kini) {
    const hasil = [];
    let lalu = null;
    for (let i = 0; i <= JENDELA_S * 4; i++) {
      const t = (Math.floor(kini / 250) - JENDELA_S * 4 + i) * 250;
      const s = status(k, inti(seg, k, t));
      if (lalu && s !== lalu && (s === 'waspada' || s === 'asam')) hasil.push({ st: s, lalu: (kini - t) / 1000 });
      lalu = s;
    }
    return hasil;
  }

  // Catatan dari HP/alat dan ember yang ditaruh tetap berlaku di mode otomatis (tidak menghentikan putaran).
  function timbang(st, kini) {
    const total = { ...AWAL_G };
    const catat = (st.catat || []).slice();
    const tangan = catat[catat.length - 1];
    let beban = st.beban || { g: 0, t: 0 };
    // ember diangkat 3 detik setelah tercatat; ember yang lupa dicatat diangkat setelah 60 detik
    if (beban.g > 0 && tangan && beban.t <= tangan.t && kini > tangan.t + 3000) beban = { g: 0, t: tangan.t + 3000 };
    else if (beban.g > 0 && kini > beban.t + 60000) beban = { g: 0, t: beban.t + 60000 };
    if (st.mode === 'auto') {
      const awalT = (st.autoT || 0) + Math.floor((kini - (st.autoT || 0)) / 1000 / PUTARAN) * PUTARAN * 1000;
      for (const [t, kat, g] of AUTO_TIMBANG) {
        const ms = awalT + t * 1000;
        if (ms <= kini) catat.push({ id: 'a' + Math.round(ms / 1000) % 1000000, t: ms, kat, g });
        if (beban.g === 0 && kini >= ms - 3500 && kini < ms + 3000) beban = { g, t: ms - 3500, kat };
      }
      catat.sort((a, b) => a.t - b.t);
    }
    for (const c of catat) total[c.kat] = (total[c.kat] || 0) + c.g;
    // angka merayap naik seperti timbangan
    const s = Math.max(0, (kini - beban.t) / 1000), stabil = s > 1.2;
    const g = stabil ? beban.g : beban.g * (1 - Math.exp(-s * 4)) * (1 + riak(s * 9, 7) * 0.06 * (1.2 - s));
    return { g: Math.max(0, g), stabil, kat: beban.kat || null, total, akhir: catat[catat.length - 1] || null, jumlah: Object.values(total).reduce((a, b) => a + b, 0) };
  }

  const awal = (kini) => ({ v: 1, mode: 'auto', autoT: kini, seg: [], catat: [], beban: { g: 0, t: 0 }, layar: { laptop: 'auto', ipad: 'auto', alat: 'auto' } });

  // ubah state sesuai perintah panel. Mengembalikan false kalau perintah tidak sah.
  function terapkan(st, p, kini) {
    const keManual = () => {
      if (st.mode !== 'auto') return;
      st.seg = segmen(st, kini); st.mode = 'manual';
    };
    if (p.aksi === 'skenario') {
      if (!punya(SKENARIO, p.s) || !TANGKI.includes(p.k)) return false;
      keManual();
      st.seg.push({ t: kini, s: p.s, k: p.k });
      st.seg = st.seg.slice(-24);
    } else if (p.aksi === 'auto') {
      if (st.mode === 'auto') return true;
      st.mode = 'auto'; st.autoT = kini;
    } else if (p.aksi === 'beban') {
      const g = +p.g;
      if (!(g >= 0 && g <= 60000)) return false;
      st.beban = { g, t: kini, kat: KATEGORI.some((x) => x.id === p.kat) ? p.kat : null };
    } else if (p.aksi === 'catat') {
      const g = +p.g;
      if (!KATEGORI.some((x) => x.id === p.kat) || !(g >= 50 && g <= 60000)) return false;
      const ada = timbang(st, kini).g > 50;
      st.no = (st.no || 0) + 1;
      st.catat.push({ id: 'm' + st.no, t: kini, kat: p.kat, g, dari: p.dari === 'alat' ? 'alat' : 'hp' });
      st.catat = st.catat.slice(-200);
      // langsung catat tanpa menaruh ember dulu: tampilkan beratnya juga
      if (!ada) st.beban = { g, t: kini - 1300, kat: p.kat };
    } else if (p.aksi === 'layar') {
      if (!punya(st.layar, p.d) || !/^[a-z]{2,12}$/.test(p.v || '')) return false;
      st.layar[p.d] = p.v;
    } else if (p.aksi === 'kosongkan') {
      st.catat = []; st.beban = { g: 0, t: kini };
    } else return false;
    st.v = (st.v || 0) + 1;
    return true;
  }

  return { JAM_PER_DETIK, JENDELA_S, PH_ASAM, SUHU_MIN, TEKAN_MAKS, TANGKI, DASAR, SKENARIO, KATEGORI, PUTARAN, potret, riwayat, kejadian, segmen, terapkan, awal };
});
