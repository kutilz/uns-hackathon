// Promo iPad: satu garis waktu GSAP ±42 detik yang berulang. Tidak memakai data atau angka hasil uji.
// Urutan: logo -> dapur (SPPG sampai restoran) -> ompreng -> masalah -> diolah -> mudah -> AI -> laporan -> aman -> kata -> logo + ajakan.
// Uji satu detik tertentu: Promo.ke(detik) di konsol.
(function () {
  'use strict';
  const wadah = document.querySelector('#v-promo'), L = window.LOGO;
  if (!wadah || !window.gsap || !L) { window.Promo = { main() {}, jeda() {} }; return; }
  const $ = (s) => wadah.querySelector(s), $$ = (s) => [...wadah.querySelectorAll(s)];
  const WEB = 'https://digestra.pages.dev';

  const lockup = (id) => `<svg class="lockup" id="${id}" viewBox="-0.8 0.8 414 97.7" fill="currentColor" role="img" aria-label="DIGESTRA">
    <g class="tanda"><path class="badan" d="${L.badan}"/><path class="tutup" d="${L.tutup}"/><path class="api" d="${L.api}" fill="#FFC93C"/><path class="gel" d="${L.gel1}"/><path class="gel" d="${L.gel2}"/></g>
    <g class="huruf">${L.huruf.map((d) => `<path d="${d}" fill-rule="evenodd"/>`).join('')}</g></svg>`;
  // api dari logo, titik bawah-tengah di (0,0), tinggi 100
  const api = (kls) => `<g class="${kls}"><g transform="scale(2.75) translate(-56.2 -75)"><path d="${L.api}" fill="#F2921F"/><path d="M56 73.6c-4.200-2.300-6.300-5.400-6.300-9 0-4.600 3.500-8 6-11.800 2.900 3.800 5.900 7.200 5.900 11.600 0 4.100-1.800 7.200-5.600 9.200z" fill="#FFC93C"/></g></g>`;
  const pangan = {
    wortel: '<path d="M-16-26C-4-36 14-34 22-22 20 4 8 36-2 52-14 36-26 0-16-26z" fill="#F2781F"/><path d="M-12-6l14 3M-6 14l12 2" stroke="#C95A0C" stroke-width="4" stroke-linecap="round"/><path d="M2-30C-8-48-18-50-24-48c2 10 12 16 26 18zM4-30c0-18 6-28 16-32 4 12-2 24-16 32z" fill="#58B947"/>',
    apel: '<path d="M0-20C-14-32-42-24-40 6c2 26 20 42 32 40 5-1 11-1 16 0C20 48 38 32 40 6 42-24 14-32 0-20z" fill="#E1483A"/><path d="M0-20c0-10 4-18 10-24" stroke="#6B3E1D" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M8-32c8-12 20-14 30-10-6 12-18 16-30 10z" fill="#58B947"/>',
    ayam: '<path d="M-4 12l28 28" stroke="#FFF6E3" stroke-width="15" stroke-linecap="round"/><circle cx="20" cy="46" r="9" fill="#FFF6E3"/><circle cx="31" cy="35" r="9" fill="#FFF6E3"/><path d="M-36-34C-14-54 16-34 14-8 12 10-2 22-18 18-42 12-52-18-36-34z" fill="#B5652B"/><path d="M-28-22c6-8 16-10 24-6" stroke="#D88C4C" stroke-width="6" fill="none" stroke-linecap="round"/>',
    nasi: '<path d="M-44 16C-46-18-20-36 0-36s46 18 44 52z" fill="#fff"/><path d="M-24-4l8-6M-4-18l9 4M16-4l8-6M-6 4l9 3" stroke="#D5DCE6" stroke-width="5" stroke-linecap="round"/><path d="M-52 14H52C50 38 30 50 0 50S-50 38-52 14z" fill="#5BA5E8"/>',
    daun: '<path d="M-36 30C-44-14-10-44 42-40 44 10 14 42-36 30z" fill="#6CC551"/><path d="M-44 40C-22 12 0-8 22-22" stroke="#3E8F30" stroke-width="6" fill="none" stroke-linecap="round"/>',
  };
  const isi = ['nasi', 'wortel', 'apel', 'ayam', 'daun', 'wortel', 'nasi', 'apel'];
  const item = (n, kls) => `<g class="${kls}">${pangan[n]}</g>`;

  // Gambar MBG/SPPG digambar sendiri; sengaja tanpa logo BGN atau wajah orang sungguhan.
  const lauk = {
    nasi: '<path d="M-70 26C-78-6-50-40-8-42 40-46 78-16 70 24 62 44-58 46-70 26z" fill="#fff"/><path d="M-44 8l11-7M-20-18l12 5M10-24l11-6M34-2l12 6M-8 12l12-5M18 18l12 4M-34 26l11-4" stroke="#D5DCE6" stroke-width="6" stroke-linecap="round"/>',
    ayam: `<g transform="scale(1.12)">${pangan.ayam}</g>`,
    sayur: '<g transform="translate(-18 4) scale(.62)">' + pangan.daun + '</g><g transform="translate(20 2) scale(-.62 .62)">' + pangan.daun + '</g><circle cx="-4" cy="16" r="13" fill="#F2781F"/><circle cx="20" cy="22" r="11" fill="#F79A3E"/><circle cx="-26" cy="24" r="10" fill="#F79A3E"/>',
    buah: `<g transform="scale(.82)">${pangan.apel}</g>`,
    telur: '<ellipse rx="42" ry="33" fill="#fff"/><circle cx="4" cy="-1" r="17" fill="#FFB52E"/><circle cx="-1" cy="-6" r="5" fill="#FFE08A"/>',
  };
  const SEKAT = [['sayur', 40, 24, 150, 104], ['telur', 206, 24, 128, 104], ['buah', 350, 24, 130, 104], ['nasi', 40, 144, 250, 112], ['ayam', 306, 144, 174, 112]];
  // ompreng 520 x 280, sudut kiri atas di (0,0)
  const ompreng = (kls, isiKls) => `<g class="${kls}"><rect x="0" y="8" width="520" height="280" rx="44" fill="#8FA1B8"/><rect width="520" height="280" rx="44" fill="#E4EAF2"/>
    ${SEKAT.map(([, x, y, w, h]) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="26" fill="#B9C6D6"/><rect x="${x}" y="${y + 8}" width="${w}" height="${h - 8}" rx="24" fill="#CFD9E5"/>`).join('')}
    ${isiKls ? SEKAT.map(([n, x, y, w, h]) => `<g transform="translate(${x + w / 2} ${y + h / 2 + 4})"><g class="${isiKls}">${lauk[n]}</g></g>`).join('') : ''}</g>`;
  const muka = (kulit) => `<circle r="50" fill="${kulit}"/><g class="mata" fill="#14213A"><circle cx="-18" cy="-2" r="6.500"/><circle cx="18" cy="-2" r="6.500"/></g><circle cx="-30" cy="14" r="8" fill="#F08A6C" opacity=".6"/><circle cx="30" cy="14" r="8" fill="#F08A6C" opacity=".6"/><path d="M-16 14h32c0 22-32 22-32 0z" fill="#7A1F1A"/>`;
  const badan = '<path d="M-66 190V104C-66 70-38 54 0 54s66 16 66 50v86z" fill="#fff"/><path d="M-22 56L0 78 22 56" fill="none" stroke="#D5DCE6" stroke-width="6" stroke-linecap="round"/><path d="M-9 74h18l-3 10 10 42-16 16-16-16 10-42z" fill="#D9402B"/>';
  const rambut = '<path d="M-54-2C-60-46-32-66 2-64 38-64 60-42 54-2 46-22 32-32 10-32-12-30-38-26-54-2z" fill="#2A1E17"/>';
  const anak = {
    putra: badan + '<circle cx="-50" r="11" fill="#D99A6C"/><circle cx="50" r="11" fill="#D99A6C"/>' + muka('#D99A6C') + rambut,
    kerudung: '<path d="M-66 190V110C-66 84-40 70 0 70s66 14 66 40v80z" fill="#fff"/><path d="M0-74C-54-74-74-34-70 10-68 56-84 92-58 122H58C84 92 68 56 70 10 74-34 54-74 0-74z" fill="#F3F6FA"/><path d="M-40 96C-16 110 16 110 40 96" fill="none" stroke="#D5DCE6" stroke-width="6" stroke-linecap="round"/><g transform="scale(.92)">' + muka('#EDBE95') + '</g>',
    putri: '<circle cx="-64" cy="-6" r="24" fill="#2A1E17"/><circle cx="64" cy="-6" r="24" fill="#2A1E17"/>' + badan + muka('#C98A5E') + rambut + '<circle cx="-50" cy="-22" r="9" fill="#D9402B"/><circle cx="50" cy="-22" r="9" fill="#D9402B"/>',
  };
  const PAPAN = ['DAPUR SPPG', 'KANTIN', 'HOTEL', 'RESTORAN']; // papan nama dapur berganti: bukan hanya untuk MBG
  const roda = (x) => `<g transform="translate(${x} 566)"><g class="roda"><circle r="27" fill="#14213A"/><circle r="12" fill="#BFD6F5"/><path d="M-12 0h24M0-12v24" stroke="#14213A" stroke-width="4"/></g></g>`;

  wadah.innerHTML = `
  <div class="sc" id="p-logo">${lockup('lg1')}<p data-k>Tangki pintar pengolah sisa makanan menjadi biogas</p></div>

  <div class="sc" id="p-sppg"><div class="teks"><h2 data-k>Dari SPPG sampai restoran.</h2></div>
    <svg class="art" viewBox="0 0 600 600"><g class="awan" fill="#fff"><path d="M470 30a28 28 0 0 1 8-54 42 42 0 0 1 78-6 32 32 0 0 1 14 60z"/></g>
      <path d="M-3000 520H3000V2600H-3000z" fill="#58B947"/><path d="M-3000 556H3000V620H-3000z" fill="#42526B"/><path d="M-1500 588H2100" stroke="#FFC93C" stroke-width="7" stroke-dasharray="46 34"/>
      <g class="cerobong"><rect x="404" y="110" width="54" height="120" fill="#B83320"/><rect x="394" y="98" width="74" height="24" rx="7" fill="#8E2516"/></g>
      ${[0, 1, 2, 3].map(() => '<circle class="uap" cx="431" cy="78" r="26" fill="#fff"/>').join('')}
      <g class="gedung"><rect x="70" y="236" width="460" height="288" fill="#FFF8EA"/><rect x="70" y="496" width="460" height="28" fill="#E5D9BF"/>
        <path d="M118 372h210v104H118z" fill="#22324F"/><g class="api2" transform="translate(276 476)"><rect x="-40" y="-42" width="80" height="42" rx="9" fill="#8395B0"/><rect x="-48" y="-50" width="96" height="13" rx="6" fill="#BFD6F5"/></g>
        <clipPath id="pJd"><path d="M118 300h210v178H118z"/></clipPath><g clip-path="url(#pJd)"><g transform="translate(186 440)"><g class="koki"><path d="M-44 60V48C-44 30-24 24 0 24s44 6 44 24v12z" fill="#fff"/><g transform="scale(.6)">${muka('#E3AA7C')}</g><path d="M-30-22h60v-16c20-2 22-34-2-34-6-20-50-20-56 0-24 0-22 32-2 34z" fill="#fff"/></g></g></g>
        <path d="M104 476h238v18H104z" fill="#C99B5F"/>
        ${[0, 1, 2, 3, 4, 5].map((i) => `<path d="M${104 + i * 39.600} 344h39.600v34a19.800 19.800 0 0 1-39.600 0z" fill="${i % 2 ? '#fff' : '#D9402B'}"/>`).join('')}
        <rect x="390" y="372" width="96" height="152" rx="8" fill="#2358A4"/><circle cx="470" cy="452" r="7" fill="#FFC93C"/><rect x="406" y="390" width="64" height="44" rx="6" fill="#BFE3F7"/></g>
      <g class="atap"><path d="M36 244L104 150H496l68 94z" fill="#D9402B"/><path d="M36 244h528v20H36z" fill="#B83320"/></g>
      <g class="plang"><rect x="136" y="266" width="328" height="66" rx="16" fill="#2358A4"/>${PAPAN.map((n) => `<text class="nm" x="300" y="314" text-anchor="middle" font-size="42" font-weight="800" fill="#fff" letter-spacing="1">${n}</text>`).join('')}</g>
      <g class="mobil"><path d="M150 424h226a14 14 0 0 1 14 14v124H136V438a14 14 0 0 1 14-14z" fill="#fff"/><path d="M390 462h62c12 0 18 6 24 16l24 42v42H390z" fill="#F2921F"/><path d="M406 478h42l20 40h-62z" fill="#BFE3F7"/><path d="M136 536h364v26H136z" fill="#173F78"/><text x="263" y="500" text-anchor="middle" font-size="46" font-weight="800" fill="#2358A4">KATERING</text>${roda(200)}${roda(438)}</g></svg></div>

  <div class="sc" id="p-mbg"><div class="teks"><h2 data-k>Disantap setiap hari.</h2></div>
    <svg class="art" viewBox="0 0 600 600">${[['putra', 110, 196], ['putri', 490, 196], ['kerudung', 300, 158]].map(([n, x, y]) => `<g transform="translate(${x} ${y}) scale(1.22)"><g class="bocah">${anak[n]}</g></g>`).join('')}
      <path d="M-3000 404H3000V2600H-3000z" fill="#B5652B"/><path d="M-3000 404H3000v20H-3000z" fill="#D88C4C"/><g transform="translate(6 290) scale(1.13)">${ompreng('ompreng', 'lk')}</g></svg></div>

  <div class="sc" id="p-buang"><div class="teks"><h2 data-k>Selalu ada sisa makanan.</h2><h2 class="tanya" style="color:#FFC93C;margin-top:.35em" data-k>Dibuang saja?</h2></div>
    <svg class="art" viewBox="0 0 600 600"><g class="jatuh">${isi.map((n) => item(n, 'mk')).join('')}</g><g transform="translate(345 60)"><g class="tuang"><g transform="scale(.56) translate(-260 -140)">${ompreng('omp2', '')}</g></g></g>
      <g class="tong"><path d="M170 340h260l-24 214a22 22 0 0 1-22 20H216a22 22 0 0 1-22-20z" fill="#5B6C86"/><path d="M240 390l10 140M300 390v140M360 390l-10 140" stroke="#42526B" stroke-width="13" stroke-linecap="round"/></g>
      <g class="tutupTong"><rect x="150" y="306" width="300" height="36" rx="14" fill="#8395B0"/><rect x="262" y="280" width="76" height="32" rx="12" fill="none" stroke="#8395B0" stroke-width="13"/></g></svg></div>

  <div class="sc" id="p-olah"><div class="tumpuk"><h2 data-k>Masukkan.</h2><h2 data-k>Diurai.</h2><h2 data-k style="color:#FFC93C">Menyala!</h2></div>
    <svg class="art" viewBox="0 0 600 600"><defs><clipPath id="pTk"><path d="M52 540V300C52 214 112 172 190 172s138 42 138 128v240z"/></clipPath></defs>
      <g class="pipa"><path d="M190 120V70a30 30 0 0 1 30-30h220a30 30 0 0 1 30 30v374" fill="none" stroke="#0D6234" stroke-width="30" pathLength="1" class="pp"/><path d="M190 120V70a30 30 0 0 1 30-30h220a30 30 0 0 1 30 30v374" fill="none" stroke="#FFC93C" stroke-width="11" stroke-linecap="round" stroke-dasharray="3 34" class="gasAlir"/></g>
      <g class="kompor"><rect x="376" y="452" width="188" height="28" rx="9" fill="#14213A"/><rect x="394" y="480" width="152" height="64" rx="10" fill="#22324F"/><circle cx="470" cy="512" r="13" fill="#FFC93C"/></g>
      <g transform="translate(470 452)">${api('nyala')}</g>
      <g class="mkGrup">${isi.slice(0, 6).map((n) => item(n, 'mo')).join('')}</g>
      <g class="tk"><path d="M52 540V300C52 214 112 172 190 172s138 42 138 128v240z" fill="#E9F7EE"/><g clip-path="url(#pTk)"><g class="cair"><path class="ombak" d="M-160 330q40-22 80 0t80 0 80 0 80 0 80 0 80 0 80 0 80 0V640H-160z" fill="#8A5A2B"/>
        ${[[100, 500], [150, 520], [205, 495], [250, 525], [290, 505], [125, 470], [230, 465]].map(([x, y], i) => `<circle class="gb" cx="${x}" cy="${y}" r="${9 + i % 3 * 4}" fill="#FFE08A"/>`).join('')}</g></g>
        <path d="M52 540V300C52 214 112 172 190 172s138 42 138 128v240z" fill="none" stroke="#fff" stroke-width="22" stroke-linejoin="round"/><rect class="tkTutup" x="140" y="112" width="100" height="42" rx="13" fill="#fff"/></g></svg></div>

  <div class="sc" id="p-mudah"><div class="teks"><h2 data-k>Semudah tiga langkah</h2><ol class="langkah"><li><b>1</b><span>Taruh ember</span></li><li><b>2</b><span>Tekan OK</span></li><li><b>3</b><span>Tercatat</span></li></ol></div>
    <svg class="art" viewBox="0 0 600 600">
      <g class="ember"><path d="M196 150h208l-22 178a20 20 0 0 1-20 18H238a20 20 0 0 1-20-18z" fill="#2358A4"/><path d="M196 150C206 50 394 50 404 150" fill="none" stroke="#14213A" stroke-width="10"/><rect x="184" y="134" width="232" height="30" rx="12" fill="#173F78"/><g transform="translate(300 250) scale(1.15)">${pangan.daun}</g></g>
      <g class="tbg"><rect x="130" y="346" width="340" height="26" rx="11" fill="#14213A"/><path d="M160 372h280l26 178a20 20 0 0 1-20 22H154a20 20 0 0 1-20-22z" fill="#fff"/>
        <rect class="lcdB" x="184" y="398" width="232" height="84" rx="14" fill="#14213A"/><text class="angka" x="300" y="460" text-anchor="middle" font-size="60" font-weight="800" fill="#7CF0AE" style="font-variant-numeric:tabular-nums">0,00</text></g>
      <circle class="riak" cx="300" cy="526" r="28" fill="none" stroke="#D9402B" stroke-width="10"/><circle class="ok" cx="300" cy="526" r="28" fill="#D9402B"/><text class="ok" x="300" y="535" text-anchor="middle" font-size="24" font-weight="800" fill="#fff">OK</text>
      <g class="centang"><circle cx="470" cy="250" r="86" fill="#17894A"/><path d="M430 252l28 28 54-58" fill="none" stroke="#fff" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" pathLength="1" class="cg"/></g></svg></div>

  <div class="sc" id="p-ai"><div class="teks"><h2 data-k>AI mendeteksi gangguan lebih awal</h2><p data-k>Petugas tahu kapan isian harus dikurangi.</p></div>
    <svg class="art" viewBox="0 0 600 600"><g class="papan"><rect x="20" y="70" width="560" height="460" rx="38" fill="#fff"/><path d="M50 420h500v60a20 20 0 0 1-20 20H70a20 20 0 0 1-20-20z" fill="#FBE3DE"/><path d="M50 420h500" stroke="#D9402B" stroke-width="5" stroke-dasharray="14 12"/><text x="70" y="474" font-size="32" font-weight="800" fill="#B83320">Gagal</text></g>
      <path class="gs1" d="M60 190C130 170 180 200 235 200S310 240 340 290" fill="none" stroke="#2358A4" stroke-width="16" stroke-linecap="round" pathLength="1"/>
      <path class="gs3" d="M340 290C380 360 420 440 500 470" fill="none" stroke="#D9402B" stroke-width="9" stroke-linecap="round" stroke-dasharray="4 22"/>
      <path class="gs2" d="M340 290C372 344 410 350 440 300S500 196 540 190" fill="none" stroke="#17894A" stroke-width="16" stroke-linecap="round" pathLength="1"/>
      <circle class="dn" cx="340" cy="290" r="30" fill="none" stroke="#F2921F" stroke-width="9"/><circle class="dn" cx="340" cy="290" r="30" fill="none" stroke="#F2921F" stroke-width="9"/><circle class="ttk" cx="340" cy="290" r="21" fill="#F2921F" stroke="#fff" stroke-width="8"/>
      <g class="balon"><path d="M196 22h288a32 32 0 0 1 32 32v76a32 32 0 0 1-32 32H366l-26 48-26-48H196a32 32 0 0 1-32-32V54a32 32 0 0 1 32-32z" fill="#F2921F"/><text x="340" y="112" text-anchor="middle" font-size="53" font-weight="800" fill="#14213A" letter-spacing="-1.500">Peringatan!</text></g></svg></div>

  <div class="sc" id="p-lapor"><div class="teks"><h2 data-k>Laporan tersusun otomatis</h2><p data-k style="color:#5B6779">Per kategori, siap dicetak.</p></div>
    <svg class="art" viewBox="0 0 600 600"><g class="kt3"><rect x="130" y="50" width="350" height="490" rx="26" fill="#BFD6F5"/></g><g class="kt2"><rect x="130" y="50" width="350" height="490" rx="26" fill="#5B8FE0"/></g>
      <g class="kt1"><rect x="130" y="50" width="350" height="490" rx="26" fill="#2358A4"/><rect x="166" y="90" width="170" height="26" rx="13" fill="#fff"/><rect x="166" y="130" width="110" height="16" rx="8" fill="#8DB4EA"/>
        ${[['#F5C94B', 270], ['#E0764A', 150], ['#6CC551', 220], ['#F79A3E', 100]].map(([c, w], i) => `<rect x="166" y="${192 + i * 78}" width="278" height="40" rx="20" fill="#1B4785"/><rect class="btg" x="166" y="${192 + i * 78}" width="${w}" height="40" rx="20" fill="${c}"/>`).join('')}</g>
      <g class="cap"><circle cx="462" cy="500" r="72" fill="#17894A"/><path d="M428 502l24 24 46-50" fill="none" stroke="#fff" stroke-width="19" stroke-linecap="round" stroke-linejoin="round"/></g></svg></div>

  <div class="sc" id="p-aman"><div class="gelap"></div><div class="teks"><h2 data-k>Listrik padam?</h2><h2 style="margin-top:.3em;color:#FFC93C" data-k>Tetap aman.</h2><p data-k style="color:#fff">Katup gas menutup sendiri.</p></div>
    <svg class="art" viewBox="0 0 600 600"><g class="lampu"><g transform="translate(-120 -30)"><path d="M300-200V90" stroke="#14213A" stroke-width="12"/><circle class="sinar" cx="300" cy="180" r="128" fill="#FFE08A" opacity=".75"/><path d="M262 92h76v34c34 16 52 44 52 78a90 90 0 0 1-180 0c0-34 18-62 52-78z" fill="#FFF3C4" class="bohlam"/><rect x="262" y="82" width="76" height="34" rx="8" fill="#14213A"/></g></g>
      <g class="katup"><path d="M10 450h580" stroke="#8395B0" stroke-width="58"/><path class="aliran" d="M10 450h580" stroke="#FFC93C" stroke-width="22" stroke-dasharray="44 26"/><rect class="henti" x="300" y="421" width="292" height="58" fill="#5B6C86"/><rect x="216" y="376" width="168" height="148" rx="24" fill="#BFD6F5"/><g class="tuas"><rect x="284" y="300" width="32" height="150" rx="14" fill="#D9402B"/><rect x="232" y="288" width="136" height="36" rx="18" fill="#D9402B"/></g><circle cx="300" cy="450" r="34" fill="#2358A4"/></g>
      <g class="tameng"><path d="M470 110l104 38v78c0 74-46 124-104 148-58-24-104-74-104-148v-78z" fill="#17894A"/><path d="M424 244l34 34 62-68" fill="none" stroke="#fff" stroke-width="23" stroke-linecap="round" stroke-linejoin="round"/></g></svg></div>

  <div class="sc" id="p-kata"><div class="miring">${[['MUDAH', '#14213A'], ['PINTAR', '#2358A4'], ['RAPI', '#D9402B'], ['AMAN', '#17894A'], ['MUDAH', '#14213A']].map(([k, c]) => `<div class="baris" style="color:${c}">${(k + ' ').repeat(9)}</div>`).join('')}</div></div>

  <div class="sc" id="p-akhir">${lockup('lg2')}<div class="ajak"><div><h2 data-k>Coba alatnya di sini</h2><p data-k>atau lihat di digestra.pages.dev</p></div><div class="qr"></div></div></div>

  <div class="inti"><img src="img/logo.svg" alt=""><b>DIGESTRA</b><span>Tangki pintar pengolah sisa makanan menjadi biogas</span></div>`;

  if (window.qrcode) { const q = qrcode(0, 'M'); q.addData(WEB); q.make(); $('.qr').innerHTML = q.createSvgTag({ scalable: true, margin: 0 }); }
  for (const n of $$('[data-k]')) n.innerHTML = n.textContent.trim().split(/\s+/).map((k) => `<span class="w"><i>${k}</i></span>`).join(' ');

  // ------------------------------------------------------------------ alat bantu
  const TEMPO = 1.4; // kecepatan seluruh promo; 1 = santai
  const G = gsap, EO = 'expo.out', BO = 'back.out(1.9)', EL = 'elastic.out(1,.55)';
  const tl = G.timeline({ repeat: -1, paused: true, defaults: { ease: EO, duration: 0.8 } });
  const kata = (n, t, o = {}) => tl.fromTo(typeof n === 'string' ? $$(n + ' .w > i') : n.querySelectorAll('.w > i'), { yPercent: 160, rotation: 7 }, { yPercent: 0, rotation: 0, duration: 0.75, stagger: 0.07, ease: 'back.out(1.5)', ...o }, t);
  const kataKeluar = (n, t) => tl.to(n.querySelectorAll('.w > i'), { yPercent: -160, duration: 0.32, stagger: 0.03, ease: 'power3.in' }, t);
  const muncul = (n, t, o = {}) => tl.fromTo(n, { scale: 0.2, autoAlpha: 0, transformOrigin: '50% 50%' }, { scale: 1, autoAlpha: 1, duration: 0.65, ease: BO, ...o }, t);
  const gambar = (n, t, d, o = {}) => { G.set(n, { strokeDasharray: '1 3' }); tl.fromTo(n, { strokeDashoffset: 1.02, autoAlpha: 1 }, { strokeDashoffset: 0, duration: d, ease: 'power2.inOut', ...o }, t); };

  // Layar baru masuk didahului dua pita warna. arah: kanan, bawah, kiri
  const ARAH = { kanan: ['xPercent', 100], kiri: ['xPercent', -100], bawah: ['yPercent', 100] };
  function geser(dari, ke, t, arah, warna) {
    const [p, v] = ARAH[arah], a = $(dari), b = $(ke);
    warna.forEach((w, i) => {
      const d = document.createElement('div'); d.className = 'pita'; d.style.background = w; wadah.insertBefore(d, b);
      tl.set(d, { visibility: 'visible' }, t + i * 0.09).fromTo(d, { [p]: v }, { [p]: 0, duration: 0.62, ease: 'expo.inOut' }, t + i * 0.09).set(d, { visibility: 'hidden' }, t + 1.1);
    });
    const tb = t + warna.length * 0.09;
    tl.to(a, { [p]: -v * 0.28, duration: 0.75, ease: 'expo.inOut' }, t)
      .set(b, { visibility: 'visible' }, tb).fromTo(b, { [p]: v }, { [p]: 0, duration: 0.62, ease: 'expo.inOut' }, tb)
      .set(a, { visibility: 'hidden' }, tb + 0.7);
    return tb + 0.36;
  }
  // Layar baru mekar dari satu titik (mis. dari api), didahului lingkaran warna
  function mekar(dari, ke, t, x, y, warna) {
    const b = $(ke), R = '150%', c = document.createElement('div');
    c.className = 'pita'; c.style.background = warna; wadah.insertBefore(c, b);
    const clip = (n, w) => tl.set(n, { visibility: 'visible' }, w).fromTo(n, { clipPath: `circle(0% at ${x}% ${y}%)` }, { clipPath: `circle(${R} at ${x}% ${y}%)`, duration: 0.95, ease: 'power3.inOut' }, w);
    clip(c, t); clip(b, t + 0.14);
    tl.set([$(dari), c], { visibility: 'hidden' }, t + 1.15);
    return t + 0.5;
  }

  function logoMasuk(id, t) {
    const s = '#' + id + ' ';
    tl.fromTo($(s + '.badan'), { scale: 0.3, rotation: -14, autoAlpha: 0, transformOrigin: '40% 60%' }, { scale: 1, rotation: 0, autoAlpha: 1, duration: 1, ease: EL }, t);
    tl.fromTo($(s + '.tutup'), { y: -70, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 0.6, ease: 'bounce.out' }, t + 0.42);
    tl.fromTo($(s + '.api'), { scale: 0.1, autoAlpha: 0, transformOrigin: '50% 100%' }, { scale: 1, autoAlpha: 1, duration: 0.8, ease: EL }, t + 0.85);
    tl.fromTo($$(s + '.gel'), { scale: 0.2, autoAlpha: 0, transformOrigin: '0% 100%' }, { scale: 1, autoAlpha: 1, duration: 0.55, stagger: 0.14, ease: BO }, t + 1.05);
    tl.fromTo($$(s + '.huruf path'), { y: 62, rotation: 12, autoAlpha: 0, transformOrigin: '50% 100%' }, { y: 0, rotation: 0, autoAlpha: 1, duration: 0.6, stagger: 0.055, ease: BO }, t + 0.75);
  }
  const apiGoyang = (n, t, kali) => tl.to(n, { scaleY: 1.13, scaleX: 0.93, skewX: 4, transformOrigin: '50% 100%', duration: 0.19, repeat: kali * 2 + 1, yoyo: true, ease: 'sine.inOut' }, t);

  // ------------------------------------------------------------------ 1. logo
  let t = 0;
  tl.set($('#p-logo'), { visibility: 'visible' }, 0);
  logoMasuk('lg1', 0.15);
  kata('#p-logo', 1.7, { stagger: 0.05 });
  apiGoyang($('#lg1 .api'), 1.9, 5);
  tl.to($$('#lg1 .gel'), { autoAlpha: 0.25, duration: 0.28, stagger: 0.13, repeat: 3, yoyo: true, ease: 'sine.inOut' }, 2.4);
  tl.to($('#lg1'), { scale: 1.5, transformOrigin: '13% 58%', duration: 0.9, ease: 'power3.in' }, 4.1);

  // pita inti: selalu tampil di antara logo pembuka dan penutup, untuk orang yang hanya melirik
  tl.fromTo($('.inti'), { yPercent: 260 }, { yPercent: 0, duration: 0.6, ease: BO }, 5);

  // ------------------------------------------------------------------ 2. dapur: SPPG, kantin, hotel, restoran
  t = mekar('#p-logo', '#p-sppg', 4.5, 21, 45, '#F2921F');
  kata('#p-sppg', t + 0.1);
  tl.fromTo($('.gedung'), { scaleY: 0.05, scaleX: 1.15, transformOrigin: '50% 100%' }, { scaleY: 1, scaleX: 1, duration: 0.95, ease: EL }, t);
  tl.fromTo($('.atap'), { y: -560, rotation: -9, transformOrigin: '50% 100%' }, { y: 0, rotation: 0, duration: 0.6, ease: 'bounce.out' }, t + 0.35);
  tl.fromTo($('.cerobong'), { y: 200 }, { y: 0, duration: 0.6, ease: BO }, t + 0.8);
  tl.fromTo($('.plang'), { scale: 0.2, rotation: -14, autoAlpha: 0, transformOrigin: '50% 50%' }, { scale: 1, rotation: 0, autoAlpha: 1, duration: 0.85, ease: EL }, t + 0.8);
  const NM = $$('.plang .nm');
  NM.forEach((n, i) => tl.set(n, { autoAlpha: i ? 0 : 1 }, 0));
  NM.slice(1).forEach((n, i) => {
    const w = t + 1.75 + i * 0.72;
    tl.to($('.plang'), { scaleY: 0.05, duration: 0.1, ease: 'power2.in' }, w).set(NM[i], { autoAlpha: 0 }, w + 0.1).set(n, { autoAlpha: 1 }, w + 0.1).to($('.plang'), { scaleY: 1, duration: 0.4, ease: BO }, w + 0.1);
  });
  tl.fromTo($('.koki'), { y: 110 }, { y: 0, duration: 0.6, ease: BO }, t + 0.9).to($('.koki'), { rotation: 7, transformOrigin: '50% 100%', duration: 0.22, repeat: 11, yoyo: true, ease: 'sine.inOut' }, t + 1.5);
  tl.to($('.api2 rect:last-child'), { y: -9, duration: 0.11, repeat: 23, yoyo: true, ease: 'sine.inOut' }, t + 1);
  tl.set($$('.uap'), { autoAlpha: 0 }, 0);
  $$('.uap').forEach((n, i) => tl.fromTo(n, { y: 20, x: 0, scale: 0.4, autoAlpha: 0.95, transformOrigin: '50% 50%' }, { y: -150, x: 46, scale: 1.9, autoAlpha: 0, duration: 1.3, repeat: 1, ease: 'sine.out', immediateRender: false }, t + 1.2 + i * 0.33));
  tl.fromTo($('.awan'), { x: -40 }, { x: 60, duration: 5.4, ease: 'none' }, t - 0.4);
  const MB = $('.mobil'), RD = $$('.roda');
  tl.fromTo(MB, { x: -1500 }, { x: 40, duration: 1.05, ease: 'power3.out' }, t + 1.5).fromTo(RD, { rotation: -1100, transformOrigin: '50% 50%' }, { rotation: 0, duration: 1.05, ease: 'power3.out' }, t + 1.5);
  tl.to(MB, { y: -5, duration: 0.08, repeat: 9, yoyo: true, ease: 'sine.inOut' }, t + 2.5);
  tl.to(MB, { x: 1500, duration: 0.95, ease: 'power3.in' }, t + 3.3).to(RD, { rotation: 1100, duration: 0.95, ease: 'power3.in' }, t + 3.3);

  // ------------------------------------------------------------------ 3. ompreng
  t = geser('#p-sppg', '#p-mbg', t + 3.95, 'kanan', ['#FFC93C', '#D9402B']);
  kata('#p-mbg', t);
  tl.fromTo($('.ompreng'), { y: 420, rotation: 14, transformOrigin: '50% 50%' }, { y: 0, rotation: 0, duration: 0.85, ease: 'back.out(1.5)' }, t);
  $$('.lk').forEach((n, i) => tl.fromTo(n, { y: -430, rotation: -50 + i * 25, autoAlpha: 0, transformOrigin: '50% 50%' }, { y: 0, rotation: 0, autoAlpha: 1, duration: 0.6, ease: 'bounce.out' }, t + 0.65 + i * 0.16));
  $$('.bocah').forEach((n, i) => {
    tl.fromTo(n, { y: 260 }, { y: 0, duration: 0.8, ease: BO }, t + 1.1 + i * 0.14);
    tl.to(n, { y: -16, rotation: [-5, 5, 4][i], transformOrigin: '50% 100%', duration: 0.24, repeat: 9, yoyo: true, ease: 'sine.inOut' }, t + 2 + i * 0.12);
  });
  tl.to($$('#p-mbg .mata'), { scaleY: 0.1, transformOrigin: '50% 50%', duration: 0.07, repeat: 1, yoyo: true, stagger: 0.25 }, t + 2.4);

  // ------------------------------------------------------------------ 4. masalah
  t = geser('#p-mbg', '#p-buang', t + 4, 'bawah', ['#FFC93C', '#FFFFFF']);
  const tongMasuk = [$('.tong'), $('.tutupTong')];
  tl.fromTo(tongMasuk, { y: 420 }, { y: 0, duration: 0.7, ease: BO }, t);
  tl.to($('.tutupTong'), { rotation: -78, x: -95, y: 0, transformOrigin: '0% 100%', duration: 0.35, ease: BO }, t + 0.6);
  kata($('#p-buang h2'), t + 0.05);
  $$('#p-buang .mk').forEach((n, i) => {
    const x0 = 310 + [-90, 50, 100, -40, 80, -70, 20, 60][i], w = t + 1 + i * 0.18;
    tl.set(n, { autoAlpha: 0 }, 0).set(n, { autoAlpha: 1 }, w).fromTo(n, { x: x0, y: 90, rotation: i * 40 }, { y: 400, x: 300 + (x0 - 300) * 0.3, rotation: i * 40 + 200, duration: 0.62, ease: 'power2.in' }, w).set(n, { autoAlpha: 0 }, w + 0.62);
    tl.to($('.tong'), { scaleY: 0.955, scaleX: 1.03, transformOrigin: '50% 100%', duration: 0.07, repeat: 1, yoyo: true, ease: 'power1.out' }, w + 0.6);
  });
  tl.fromTo($('.tuang'), { y: -520, rotation: 0 }, { y: 0, rotation: 24, transformOrigin: '50% 50%', duration: 0.55, ease: BO }, t + 0.4).to($('.tuang'), { rotation: 13, duration: 0.09, repeat: 15, yoyo: true, ease: 'sine.inOut' }, t + 1).to($('.tuang'), { y: -540, autoAlpha: 0, duration: 0.4, ease: 'power3.in' }, t + 2.5);
  tl.to($('.tutupTong'), { rotation: 0, x: 0, y: 0, duration: 0.3, ease: 'bounce.out' }, t + 2.9);
  kata($('#p-buang .tanya'), t + 2.85, { ease: EL, duration: 1.1 });
  tl.to(tongMasuk, { x: 9, duration: 0.06, repeat: 9, yoyo: true, ease: 'none' }, t + 3.2);

  // ------------------------------------------------------------------ 5. diolah
  t = geser('#p-buang', '#p-olah', t + 4.4, 'kanan', ['#D9402B', '#FFC93C']);
  const [h1, h2, h3] = $$('#p-olah h2');
  tl.fromTo($('#p-olah .tk'), { y: 500 }, { y: 0, duration: 0.8, ease: BO }, t - 0.05);
  tl.fromTo($('.cair'), { y: 260 }, { y: 0, duration: 2, ease: 'power1.inOut' }, t + 0.7);
  tl.fromTo($('.ombak'), { x: 0 }, { x: 160, duration: 5.4, ease: 'none' }, t);
  kata(h1, t); kataKeluar(h1, t + 1.5);
  tl.to($('.tkTutup'), { y: -54, x: 96, rotation: 34, transformOrigin: '100% 100%', duration: 0.28, ease: BO }, t + 0.3);
  $$('#p-olah .mo').forEach((n, i) => {
    const w = t + 0.4 + i * 0.2;
    tl.set(n, { autoAlpha: 0 }, 0).set(n, { autoAlpha: 1 }, w).fromTo(n, { x: 190 + (i % 2 ? 70 : -80), y: -190, rotation: i * 50, scale: 1 }, { x: 190, y: 190, rotation: i * 50 + 160, scale: 0.55, duration: 0.5, ease: 'power2.in' }, w).set(n, { autoAlpha: 0 }, w + 0.5);
  });
  tl.to($('.tkTutup'), { y: 0, x: 0, rotation: 0, duration: 0.3, ease: 'bounce.out' }, t + 2.05);
  tl.to($('#p-olah .tk'), { scaleY: 0.96, scaleX: 1.025, transformOrigin: '50% 100%', duration: 0.1, repeat: 1, yoyo: true, ease: 'power1.out' }, t + 2.12);
  kata(h2, t + 1.75); kataKeluar(h2, t + 3.15);
  $$('#p-olah .gb').forEach((n, i) => tl.fromTo(n, { y: 60, autoAlpha: 0 }, { y: -175, autoAlpha: 1, duration: 1.05, repeat: 2, repeatDelay: 0.12, ease: 'sine.in' }, t + 1.8 + i * 0.13));
  gambar($('#p-olah .pp'), t + 2.1, 0.8);
  tl.fromTo($('.gasAlir'), { strokeDashoffset: 0, autoAlpha: 0 }, { strokeDashoffset: -520, duration: 3.2, ease: 'none' }, t + 2.75).to($('.gasAlir'), { autoAlpha: 1, duration: 0.2 }, t + 2.75);
  tl.fromTo($('.kompor'), { y: 220, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 0.6, ease: BO }, t + 2.1);
  tl.fromTo($('.nyala'), { scale: 0.1, autoAlpha: 0, transformOrigin: '50% 100%' }, { scale: 1.75, autoAlpha: 1, duration: 0.95, ease: EL }, t + 3.3);
  apiGoyang($('.nyala > g'), t + 3.7, 5);
  kata(h3, t + 3.35, { ease: EL, duration: 1.1 });

  // ------------------------------------------------------------------ 6. mudah
  t = geser('#p-olah', '#p-mudah', t + 5.3, 'bawah', ['#F2921F', '#FFFFFF']);
  kata('#p-mudah', t);
  tl.fromTo($('.tbg'), { y: 360 }, { y: 0, duration: 0.7, ease: BO }, t);
  tl.fromTo($$('#p-mudah .ok'), { y: 360 }, { y: 0, duration: 0.7, ease: BO }, t);
  tl.set($('.riak'), { autoAlpha: 0 }, 0);
  const li = $$('.langkah li');
  const langkah = (i, w) => { tl.fromTo(li[i].firstChild, { scale: 0.2, autoAlpha: 0, rotation: -90 }, { scale: 1, autoAlpha: 1, rotation: 0, duration: 0.6, ease: BO }, w); tl.fromTo(li[i].lastChild, { x: -60, autoAlpha: 0 }, { x: 0, autoAlpha: 1, duration: 0.55 }, w + 0.08); };
  langkah(0, t + 0.7);
  tl.fromTo($('.ember'), { y: -420 }, { y: 0, duration: 0.45, ease: 'power3.in' }, t + 0.75)
    .fromTo($('.ember'), { scaleY: 1, scaleX: 1 }, { scaleY: 0.86, scaleX: 1.09, transformOrigin: '50% 100%', duration: 0.09, repeat: 1, yoyo: true, ease: 'power1.out' }, t + 1.2);
  const berat = { g: 0 }, angka = $('.angka');
  tl.fromTo(berat, { g: 0 }, { g: 2.5, duration: 0.9, ease: 'power3.out', onUpdate() { angka.textContent = berat.g.toFixed(2).replace('.', ','); } }, t + 1.22);
  langkah(1, t + 2.2);
  tl.to($$('#p-mudah .ok'), { scale: 0.76, transformOrigin: '50% 50%', duration: 0.12, repeat: 1, yoyo: true, ease: 'power2.out' }, t + 2.65);
  tl.fromTo($('.riak'), { scale: 1, autoAlpha: 1, transformOrigin: '50% 50%' }, { scale: 4.4, autoAlpha: 0, duration: 0.8, immediateRender: false }, t + 2.72);
  langkah(2, t + 3.15);
  muncul($('.centang'), t + 3.2, { ease: EL, duration: 1 }); gambar($('.cg'), t + 3.35, 0.4);
  tl.to($('.ember'), { y: -12, duration: 0.35, repeat: 3, yoyo: true, ease: 'sine.inOut' }, t + 3.7);

  // ------------------------------------------------------------------ 7. AI
  t = geser('#p-mudah', '#p-ai', t + 5, 'kanan', ['#17894A', '#FFFFFF']);
  kata($('#p-ai h2'), t); kata($('#p-ai p'), t + 0.8, { stagger: 0.035 });
  tl.fromTo($('.papan'), { x: 500, rotation: 8, transformOrigin: '50% 50%' }, { x: 0, rotation: 0, duration: 0.85, ease: 'back.out(1.2)' }, t);
  gambar($('.gs1'), t + 0.65, 1.15);
  muncul($('.ttk'), t + 1.7);
  tl.set($$('.dn'), { autoAlpha: 0 }, 0);
  $$('.dn').forEach((n, i) => tl.fromTo(n, { scale: 0.8, autoAlpha: 1, transformOrigin: '50% 50%' }, { scale: 3.4, autoAlpha: 0, duration: 1.1, repeat: 2, ease: 'power2.out', immediateRender: false }, t + 1.8 + i * 0.4));
  tl.fromTo($('.balon'), { scale: 0.1, autoAlpha: 0, rotation: -10, transformOrigin: '50% 100%' }, { scale: 1, autoAlpha: 1, rotation: 0, duration: 1, ease: EL }, t + 1.85);
  tl.to($('.balon'), { rotation: 3, duration: 0.09, repeat: 7, yoyo: true, ease: 'sine.inOut' }, t + 2.6);
  tl.fromTo($('.gs3'), { autoAlpha: 0 }, { autoAlpha: 0.75, duration: 0.4 }, t + 2.5);
  gambar($('.gs2'), t + 3.2, 1, { ease: 'power3.inOut' });

  // ------------------------------------------------------------------ 8. laporan
  t = geser('#p-ai', '#p-lapor', t + 5.4, 'bawah', ['#FFC93C', '#F2921F']);
  kata($('#p-lapor h2'), t); kata($('#p-lapor p'), t + 0.6, { stagger: 0.04 });
  ['.kt3', '.kt2', '.kt1'].forEach((n, i) => tl.fromTo($(n), { y: 620, rotation: 0, transformOrigin: '50% 100%' }, { y: 0, rotation: [13, 6, -3][i], duration: 0.85, ease: 'back.out(1.35)' }, t + 0.05 + i * 0.1));
  tl.fromTo($$('.btg'), { scaleX: 0.02, transformOrigin: '0% 50%' }, { scaleX: 1, duration: 0.8, stagger: 0.13, ease: 'back.out(1.4)' }, t + 0.85);
  tl.fromTo($('.cap'), { scale: 3, autoAlpha: 0, rotation: 35, transformOrigin: '50% 50%' }, { scale: 1, autoAlpha: 1, rotation: -8, duration: 0.38, ease: 'power4.in' }, t + 2.05);
  tl.to(['.kt1', '.kt2', '.kt3'].map($), { y: 9, duration: 0.07, repeat: 1, yoyo: true, ease: 'power1.out' }, t + 2.43);

  // ------------------------------------------------------------------ 9. aman
  t = geser('#p-lapor', '#p-aman', t + 4.2, 'kiri', ['#2358A4', '#14213A']);
  const [a1, a2] = $$('#p-aman h2');
  kata(a1, t);
  tl.fromTo($('.lampu'), { y: -340, rotation: 0, transformOrigin: '50% 0%' }, { y: 0, duration: 0.7, ease: BO }, t).to($('.lampu'), { rotation: 5, duration: 0.3, repeat: 3, yoyo: true, ease: 'sine.inOut' }, t + 0.5);
  tl.fromTo($('.katup'), { y: 300 }, { y: 0, duration: 0.7, ease: BO }, t + 0.05);
  tl.fromTo($('.aliran'), { strokeDashoffset: 0 }, { strokeDashoffset: -560, duration: 2.2, ease: 'none' }, t);
  tl.set($('.henti'), { autoAlpha: 0 }, 0);
  // kedip dua kali lalu padam
  [[1.45, 1], [1.53, 0.15], [1.68, 1], [1.74, 0.3], [1.9, 1]].forEach(([w, o]) => { tl.set($('.gelap'), { opacity: o }, t + w).set($('.sinar'), { opacity: 0.75 * (1 - o) }, t + w).set(a1, { color: o > 0.5 ? '#fff' : '#14213A' }, t + w); });
  tl.set($('.bohlam'), { attr: { fill: '#4A5568' } }, t + 1.9);
  tl.to($('.tuas'), { rotation: 90, svgOrigin: '300 450', duration: 0.42, ease: 'back.in(1.6)' }, t + 2).set($('.henti'), { autoAlpha: 1 }, t + 2.3);
  tl.to($('.katup'), { x: 8, duration: 0.05, repeat: 5, yoyo: true, ease: 'none' }, t + 2.42);
  kata(a2, t + 2.35, { ease: EL, duration: 1.1 }); kata($('#p-aman p'), t + 2.9, { stagger: 0.04 });
  muncul($('.tameng'), t + 2.55, { ease: EL, duration: 1.1 });

  // ------------------------------------------------------------------ 10. kata
  t = geser('#p-aman', '#p-kata', t + 4.7, 'kanan', ['#17894A', '#D9402B']);
  $$('.baris').forEach((n, i) => tl.fromTo(n, { xPercent: i % 2 ? -38 : -4 }, { xPercent: i % 2 ? -8 : -34, duration: 3.3, ease: 'power1.inOut' }, t - 0.6));

  // ------------------------------------------------------------------ 11. ajakan
  t = mekar('#p-kata', '#p-akhir', t + 2.1, 50, 50, '#FFFFFF');
  tl.to($('.inti'), { yPercent: 260, duration: 0.35, ease: 'power3.in' }, t - 0.4);
  logoMasuk('lg2', t - 0.1);
  kata($('#p-akhir h2'), t + 1.1); kata($('#p-akhir .ajak p'), t + 1.6, { stagger: 0.04 });
  tl.fromTo($('.qr'), { scale: 0.3, rotation: -16, autoAlpha: 0 }, { scale: 1, rotation: 0, autoAlpha: 1, duration: 0.95, ease: EL }, t + 1.3);
  apiGoyang($('#lg2 .api'), t + 1.7, 14);
  tl.to($$('#lg2 .gel'), { autoAlpha: 0.25, duration: 0.3, stagger: 0.14, repeat: 11, yoyo: true, ease: 'sine.inOut' }, t + 2.2);
  // keluar ke biru polos = keadaan detik 0, jadi sambungannya tidak terlihat
  tl.to([$('#lg2'), $('.ajak')], { y: -60, autoAlpha: 0, duration: 0.4, stagger: 0.06, ease: 'power3.in' }, t + 8.6);
  tl.to({}, { duration: 0.1 }, t + 9.2);
  tl.timeScale(TEMPO);

  window.Promo = {
    main() { if (tl.paused()) tl.play(); },
    jeda() { if (!tl.paused()) tl.pause(); },
    ke(s) { tl.pause().time(s, false); },
    lama: tl.duration(), tl,
  };
})();
