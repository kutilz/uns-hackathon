// node uji.js : uji cepat mesin skenario (tanpa peramban)
const M = require('./www/engine.js'), A = require('assert');
const s = M.awal(0);
// tombol alat saat otomatis: putaran jalan terus, catatan masuk, ember terangkat sendiri
A(M.terapkan(s, { aksi: 'beban', g: 3000, kat: 'buah' }, 30000)); A.equal(s.mode, 'auto');
let w = M.potret(s, 32000).timbang; A(w.stabil && w.g === 3000);
A(M.terapkan(s, { aksi: 'catat', g: 3000, kat: 'buah', dari: 'alat' }, 32500));
w = M.potret(s, 33000).timbang; A.equal(w.akhir.kat, 'buah'); A.equal(w.total.buah, 3900); A.equal(M.potret(s, 37000).timbang.g, 0);
A.equal(M.potret(s, 40000).stat, 'asam'); A.equal(M.potret(s, 90000).stat, 'aman');
A(M.terapkan(s, { aksi: 'catat', g: 500, kat: 'sayur' }, 60000)); A.equal(M.potret(s, 60500).timbang.g, 500);
// perintah ngawur ditolak dan tidak mengubah apa pun
for (const p of [{ aksi: 'x' }, { aksi: 'skenario', s: 'toString', k: 'C' }, { aksi: 'skenario', s: 'asam', k: 'Z' }, { aksi: 'catat', kat: 'buah', g: 'a' }, { aksi: 'beban', g: -5 }, { aksi: 'layar', d: 'laptop', v: '<b>' }, { aksi: 'layar', d: 'toString', v: 'auto' }]) {
  const v = s.v; A(!M.terapkan(s, p, 70000), JSON.stringify(p)); A.equal(s.v, v);
}
// tiap skenario manual benar-benar memunculkan statusnya
for (const [sk, st] of [['peringatan', 'waspada'], ['asam', 'asam'], ['dingin', 'dingin'], ['tekanan', 'tekanan'], ['listrik', 'listrik']])
  for (const k of M.TANGKI) {
    const m = M.awal(0); m.mode = 'manual'; M.terapkan(m, { aksi: 'skenario', s: sk, k }, 1000);
    const p = M.potret(m, 13000); A.equal(p.stat, st, sk + k); if (sk !== 'listrik') A.equal(p.utama, k);
    M.terapkan(m, { aksi: 'skenario', s: 'normal', k }, 13000); A.equal(M.potret(m, 25000).stat, 'aman', 'normal setelah ' + sk);
  }
// putaran otomatis: urutan status, jarak peringatan -> asam, tidak meloncat
const o = []; let l = '', mx = 0, pr = null;
for (let ms = 0; ms < 96000 * 3; ms += 100) {
  const p = M.potret(M.awal(0), ms), v = p.t.C.ph;
  if (pr != null) mx = Math.max(mx, Math.abs(v - pr)); pr = v;
  if (ms < 96000 && p.stat !== l) { o.push([ms / 1000, p.stat]); l = p.stat; }
}
A.deepEqual(o.map((x) => x[1]), ['aman', 'waspada', 'asam', 'pulih', 'aman']); A(mx < 0.03, 'loncat ' + mx);
console.log(o.map((x) => x.join(' dtk ')).join(' | '), '| peringatan -> asam', ((o[2][0] - o[1][0]) * M.JAM_PER_DETIK).toFixed(1), 'jam tangki');
console.log('LOLOS');
