// Sambungan ke server booth. Kalau server hilang, layar TIDAK menampilkan galat: keadaan terakhir
// jalan terus, lalu setelah 40 detik pindah mulus ke putaran otomatis sampai server kembali.
(function () {
  const PUTUS_MS = 40000;
  const asal = location.protocol === 'file:' ? 'http://localhost:8080' : '';
  const S = { st: null, selisih: 0, hidup: null, sukses: 0, lokal: true };
  S.kini = () => Date.now() + S.selisih;
  // belum pernah tersambung: putaran otomatis, dikunci ke jam perangkat
  S.st = Mesin.awal((Math.floor(Date.now() / 1000 / Mesin.PUTARAN) - 1) * Mesin.PUTARAN * 1000);

  async function ambil(url, opsi) {
    const c = new AbortController(), h = setTimeout(() => c.abort(), 2500), t0 = Date.now();
    try {
      const r = await fetch(asal + url, { cache: 'no-store', ...opsi, signal: c.signal });
      const j = await r.json();
      if (j.st) {
        const t1 = Date.now(), sel = j.now + (t1 - t0) / 2 - t1;
        // koreksi kecil diabaikan supaya grafik tidak tersentak
        if (S.lokal || Math.abs(sel - S.selisih) > 150) S.selisih = sel;
        // jawaban lama yang datang belakangan tidak boleh menimpa perintah terbaru
        if (S.lokal || j.now >= (S.cap || 0)) { S.st = j.st; S.cap = j.now; }
        S.lokal = false; S.sukses = Date.now();
        if (j.hidup) S.hidup = j.hidup;
      }
      return j;
    } finally { clearTimeout(h); }
  }
  S.perintah = (p) => ambil('/api', { method: 'POST', body: JSON.stringify(p) });
  S.tersambung = () => Date.now() - S.sukses < 4000;
  S.mulaiTanya = (d, jeda = 400) => {
    const putar = async () => {
      try { await ambil('/state?d=' + d); } catch (e) {
        if (!S.lokal && Date.now() - S.sukses > PUTUS_MS) {
          Mesin.terapkan(S.st, { aksi: 'auto' }, S.kini());
          S.st.layar = { laptop: 'auto', ipad: 'auto', alat: 'auto' };
          S.lokal = true;
        }
      }
      setTimeout(putar, jeda);
    };
    putar();
  };
  window.Sambung = S;
})();
