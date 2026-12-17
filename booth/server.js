// Pusat booth DIGESTRA. Tanpa npm install, tanpa internet: node server.js [port]
//   /          alamat + QR       /laptop /ipad  layar pengunjung       /hp  panel kendali
//   GET  /state?d=laptop         keadaan bersama (JSON), sekaligus tanda layar itu hidup
//   POST /api                    perintah panel (lihat Mesin.terapkan)
//   GET  /alat                   ringkasan teks untuk ESP32; POST /alat?aksi=... dari tombol alat
//   UDP 8081 broadcast           "DIGESTRA <port>" tiap 2 detik supaya ESP32 menemukan laptop sendiri
const http = require('http'), fs = require('fs'), path = require('path'), os = require('os'), dgram = require('dgram');
const M = require('./www/engine.js');
const PORT = +process.argv[2] || 8080, PORT_UDP = 8081;
const WWW = path.join(__dirname, 'www'), SIMPAN = path.join(__dirname, 'state.json');
const VIDEO = [path.join(WWW, 'video.mp4'), path.join(__dirname, '../pitch/animasi/DIGESTRA_animasi_v2.mp4')];
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.mp4': 'video/mp4', '.png': 'image/png' };
const HAL = { '/': '/index.html', '/laptop': '/layar.html', '/ipad': '/layar.html', '/hp': '/hp.html', '/pratinjau': '/pratinjau.html' };

let st;
try {
  st = JSON.parse(fs.readFileSync(SIMPAN, 'utf8'));
  M.potret(st, Date.now());
  if (!st.layar || !st.layar.alat) throw 0;
} catch (e) { st = M.awal(Date.now()); }
const simpan = () => fs.writeFile(SIMPAN, JSON.stringify(st), () => {});
const hidup = {}; // layar -> waktu terakhir bertanya

function alamat() {
  const a = [];
  for (const [nama, daftar] of Object.entries(os.networkInterfaces()))
    for (const i of daftar) if (i.family === 'IPv4' && !i.internal && !i.address.startsWith('169.254.'))
      a.push({ nama, ip: i.address, mask: i.netmask, vpn: /tailscale|warp|vethernet|virtualbox|vmware|wsl/i.test(nama) });
  return a.sort((x, y) => x.vpn - y.vpn);
}

const f = (v, d) => v.toFixed(d);
function teksAlat() {
  const kini = Date.now(), p = M.potret(st, kini), w = p.timbang;
  const b = [`now=${Math.floor(kini / 1000)}`, `stat=${p.stat}`, `tk=${p.utama}`, `layar=${st.layar.alat}`];
  for (const k of M.TANGKI) { const t = p.t[k]; b.push(`${k}=${f(t.ph, 2)},${f(t.suhu, 1)},${f(t.gas, 1)},${f(t.tek, 2)},${t.st}`); }
  b.push(`beban=${Math.round(w.g)},${w.stabil ? 1 : 0}`);
  if (w.akhir) b.push(`rec=${w.akhir.id},${M.KATEGORI.findIndex((x) => x.id === w.akhir.kat)},${Math.round(w.akhir.g)},${w.akhir.dari || 'hp'},${Math.round((kini - w.akhir.t) / 1000)}`);
  b.push('tot=' + M.KATEGORI.map((x) => Math.round(w.total[x.id])).join(','));
  return b.join('\n') + '\n';
}

function kirimBerkas(req, res, berkas) {
  fs.stat(berkas, (e, s) => {
    if (e || !s.isFile()) { res.writeHead(404); return res.end('tidak ada'); }
    const h = { 'Content-Type': MIME[path.extname(berkas)] || 'application/octet-stream', 'Accept-Ranges': 'bytes', 'Cache-Control': 'no-cache' };
    const r = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range || ''); // Safari iPad wajib Range untuk video
    if (r && (r[1] || r[2])) {
      const a = r[1] ? +r[1] : Math.max(0, s.size - +r[2]);
      const z = r[1] && r[2] ? Math.min(+r[2], s.size - 1) : s.size - 1;
      if (a > z) { res.writeHead(416, { 'Content-Range': `bytes */${s.size}` }); return res.end(); }
      res.writeHead(206, { ...h, 'Content-Range': `bytes ${a}-${z}/${s.size}`, 'Content-Length': z - a + 1 });
      return fs.createReadStream(berkas, { start: a, end: z }).on('error', () => res.destroy()).pipe(res);
    }
    res.writeHead(200, { ...h, 'Content-Length': s.size });
    fs.createReadStream(berkas).on('error', () => res.destroy()).pipe(res);
  });
}
const json = (res, o, kode = 200) => {
  res.writeHead(kode, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', 'Access-Control-Allow-Origin': '*' });
  res.end(JSON.stringify(o));
};

const server = http.createServer((req, res) => {
  const u = new URL(req.url, 'http://x');
  const d = u.searchParams.get('d');
  if (u.pathname === '/state') {
    if (['laptop', 'ipad', 'hp'].includes(d)) hidup[d] = Date.now();
    const o = { now: Date.now(), st };
    if (d === 'hp') o.hidup = Object.fromEntries(['laptop', 'ipad', 'alat'].map((k) => [k, hidup[k] ? Date.now() - hidup[k] : null]));
    return json(res, o);
  }
  if (u.pathname === '/api' && req.method === 'POST') {
    let b = '';
    req.on('data', (c) => { b += c; if (b.length > 4096) req.destroy(); });
    req.on('end', () => {
      let p; try { p = JSON.parse(b); } catch (e) { return json(res, { ok: false }, 400); }
      const ok = p && typeof p === 'object' && M.terapkan(st, p, Date.now());
      if (ok) simpan();
      json(res, { ok, now: Date.now(), st }, ok ? 200 : 400);
    });
    return;
  }
  if (u.pathname === '/alat') {
    hidup.alat = Date.now();
    if (req.method === 'POST') {
      const q = u.searchParams, kat = M.KATEGORI[+q.get('kat')];
      if (M.terapkan(st, { aksi: q.get('aksi'), kat: kat && kat.id, g: +q.get('g'), dari: 'alat' }, Date.now())) simpan();
    }
    req.resume();
    const t = teksAlat();
    res.writeHead(200, { 'Content-Type': 'text/plain', 'Content-Length': Buffer.byteLength(t), Connection: 'close' });
    return res.end(t);
  }
  if (u.pathname === '/alamat') return json(res, { port: PORT, a: alamat() });
  if (req.method !== 'GET' && req.method !== 'HEAD') { res.writeHead(405); return res.end(); }
  if (u.pathname === '/video.mp4') return kirimBerkas(req, res, VIDEO.find((v) => fs.existsSync(v)) || VIDEO[0]);
  let j; try { j = decodeURIComponent(HAL[u.pathname] || u.pathname); } catch (e) { j = '/x'; }
  const berkas = path.normalize(path.join(WWW, j));
  if (!berkas.startsWith(WWW + path.sep)) { res.writeHead(403); return res.end(); }
  kirimBerkas(req, res, berkas);
});
server.on('error', (e) => {
  console.error(e.code === 'EADDRINUSE' ? `Port ${PORT} sudah dipakai. Server booth mungkin sudah jalan di jendela lain.` : e);
  process.exit(1);
});
server.listen(PORT, '0.0.0.0', () => {
  console.log('\n  PUSAT BOOTH DIGESTRA JALAN. Jangan tutup jendela ini.\n');
  console.log(`  Layar laptop : http://localhost:${PORT}/laptop`);
  for (const a of alamat().filter((x) => !x.vpn)) console.log(`  ${a.nama}\n     iPad      : http://${a.ip}:${PORT}/ipad\n     Panel HP  : http://${a.ip}:${PORT}/hp`);
  console.log(`\n  Alamat + QR  : http://localhost:${PORT}/\n`);
});

// ESP32 menemukan laptop lewat siaran ini, jadi IP hotspot yang berubah tidak masalah
const udp = dgram.createSocket({ type: 'udp4', reuseAddr: true });
udp.on('error', () => {});
udp.bind(0, () => {
  udp.setBroadcast(true);
  setInterval(() => {
    for (const a of alamat()) {
      if (a.vpn) continue;
      const ip = a.ip.split('.').map(Number), m = a.mask.split('.').map(Number);
      udp.send(`DIGESTRA ${PORT}`, PORT_UDP, ip.map((x, i) => (x & m[i]) | (~m[i] & 255)).join('.'), () => {});
    }
  }, 2000);
});
process.on('uncaughtException', (e) => console.error('galat (server tetap jalan):', e.message));
