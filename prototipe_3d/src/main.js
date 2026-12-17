// DIGESTRA: model 3D prototipe hackathon (3 sel 30 L + stasiun timbang + meja demo)
// Satuan: 1 unit = 1 cm. Sumbu: x kanan, y atas, z ke arah penonton.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import dasborJpg from './aset/dasbor.jpg';
import lockupSvg from '../../brand/digestra-lockup.svg';
import qrSvg from './aset/qr.svg';

// ---------------------------------------------------------------- parameter
// src: sumber angka. listing = dari listing marketplace/RAB, estimasi = tebakan, atur = bebas diatur
const PARAMS = [
  { sec: 'Booth (info panitia 12 Des)' },
  { k: 'boothW', label: 'Booth, lebar', v: 150, src: 'panitia', step: 5 },
  { k: 'boothD', label: 'Booth, kedalaman', v: 150, src: 'panitia', step: 5 },
  { k: 'btW', label: 'Meja panitia, panjang', v: 120, src: 'panitia', step: 1 },
  { k: 'btD', label: 'Meja panitia, lebar', v: 51, src: 'panitia', step: 1 },
  { k: 'btH', label: 'Meja panitia, tinggi', v: 80, src: 'panitia', step: 1 },
  { k: 'chairW', label: 'Kursi, lebar', v: 42, src: 'estimasi', step: 1 },
  { k: 'chairD', label: 'Kursi, kedalaman', v: 45, src: 'estimasi', step: 1 },
  { sec: 'Drum 30 L (tong tutup pengunci)' },
  { k: 'drumH', label: 'Tinggi drum + tutup', v: 54, src: 'listing (foto)', step: 0.5 },
  { k: 'mouthD', label: 'Diameter mulut/tutup', v: 28, src: 'listing (foto)', step: 0.5 },
  { k: 'baseD', label: 'Diameter alas', v: 23, src: 'listing (foto)', step: 0.5 },
  { k: 'bellyD', label: 'Diameter perut (terlebar)', v: 33, src: 'estimasi dari foto', step: 0.5 },
  { k: 'ringT', label: 'Tebal ring pengunci (tonjolan)', v: 2, src: 'estimasi', step: 0.5 },
  { k: 'earW', label: 'Kuping pegangan menonjol per sisi', v: 2.5, src: 'estimasi dari foto', step: 0.5 },
  { k: 'insul', label: 'Tebal isolasi foil bubble', v: 1, src: 'estimasi (RAB: foil bubble)', step: 0.5 },
  { k: 'workL', label: 'Volume kerja (isi) per sel, L', v: 22, src: 'estimasi', step: 1 },
  { sec: 'Atas tutup' },
  { k: 'motorH', label: 'Tinggi motor + dudukan di atas tutup', v: 8, src: 'estimasi (4632-370)', step: 0.5 },
  { k: 'heaterUp', label: 'Kepala pemanas di atas tutup', v: 6, src: 'estimasi', step: 0.5 },
  { k: 'heaterL', label: 'Panjang pemanas 300 W (terendam)', v: 30, src: 'estimasi', step: 1 },
  { sec: 'Ukur gas per sel' },
  { k: 'jerW', label: 'Jerigen 5 L, lebar', v: 17, src: 'listing', step: 0.5 },
  { k: 'jerD', label: 'Jerigen 5 L, tebal', v: 11.5, src: 'listing', step: 0.5 },
  { k: 'jerH', label: 'Jerigen 5 L, tinggi', v: 29, src: 'estimasi', step: 0.5 },
  { k: 'jugD', label: 'Gelas ukur 1.000 ml, diameter', v: 11, src: 'estimasi', step: 0.5 },
  { k: 'jugH', label: 'Gelas ukur 1.000 ml, tinggi', v: 17, src: 'estimasi', step: 0.5 },
  { k: 'boxW', label: 'Casing kontroler (PCB 10×10), lebar', v: 12, src: 'estimasi', step: 0.5 },
  { k: 'boxT', label: 'Casing kontroler, tebal', v: 5, src: 'estimasi', step: 0.5 },
  { sec: 'Stasiun timbang dan ember' },
  { k: 'platW', label: 'Platform akrilik (persegi)', v: 40, src: 'RAB 40×40', step: 1 },
  { k: 'platH', label: 'Tinggi platform (2 akrilik + load cell)', v: 6, src: 'estimasi', step: 0.5 },
  { k: 'bucketTop', label: 'Ember 20 L, diameter atas', v: 31, src: 'estimasi', step: 0.5 },
  { k: 'bucketBot', label: 'Ember 20 L, diameter bawah', v: 26, src: 'estimasi', step: 0.5 },
  { k: 'bucketH', label: 'Ember 20 L, tinggi + tutup', v: 34, src: 'estimasi', step: 0.5 },
  { k: 'nestStep', label: 'Ember ditumpuk: tambahan tinggi per ember', v: 5, src: 'estimasi', step: 0.5 },
  { sec: 'Meja dan jarak (tata letak tanpa booth)' },
  { k: 'cellCount', label: 'Jumlah sel dibawa (1 sampai 3)', v: 3, src: 'atur', step: 1 },
  { k: 'tableW', label: 'Meja demo, panjang', v: 180, src: 'acuan (meja lipat)', step: 5 },
  { k: 'tableD', label: 'Meja demo, lebar', v: 75, src: 'acuan', step: 5 },
  { k: 'tableH', label: 'Meja demo, tinggi', v: 75, src: 'acuan', step: 1 },
  { k: 'cellGap', label: 'Jarak antar sel', v: 10, src: 'atur', step: 1 },
  { k: 'zoneGap', label: 'Jarak antar zona (sel, meja, ember)', v: 25, src: 'atur', step: 1 },
  { k: 'lift', label: 'Sel dinaikkan (alas/palet), 0 = lantai', v: 0, src: 'atur', step: 1 },
];
const P = {};
PARAMS.forEach(p => { if (p.k) P[p.k] = p.v; });

const STATE = { layout: 'booth1', wall: true, xray: false, insulation: true, dims: true, labels: true, human: true, ortho: false };

// ---------------------------------------------------------------- scene
const app = document.getElementById('viewport');
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
app.appendChild(renderer.domElement);

const labelRenderer = new CSS2DRenderer();
labelRenderer.domElement.className = 'labels';
app.appendChild(labelRenderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xf3f4f1);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.6;
// Kamera ala CAD: perspektif atau ortografis, putar/geser/zoom ke kursor
const perspCam = new THREE.PerspectiveCamera(38, 1, 1, 8000);
const orthoCam = new THREE.OrthographicCamera(-100, 100, 100, -100, -4000, 8000);
let camera = perspCam;
camera.position.set(260, 220, 330);
// Kontrol dipasang ke canvas (lapisan label pointer-events: none, jadi event tembus ke canvas)
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.15;
controls.screenSpacePanning = true;
controls.zoomToCursor = true;
controls.zoomSpeed = 1.2;
controls.minDistance = 20;
controls.maxDistance = 3000;
controls.mouseButtons = { LEFT: THREE.MOUSE.ROTATE, MIDDLE: THREE.MOUSE.PAN, RIGHT: THREE.MOUSE.PAN };
controls.target.set(0, 40, 0);

scene.add(new THREE.HemisphereLight(0xffffff, 0xb9b4a8, 1.6));
const sun = new THREE.DirectionalLight(0xffffff, 2.2);
sun.position.set(220, 400, 260);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -400, right: 400, top: 400, bottom: -400, near: 10, far: 1200 });
scene.add(sun);

const ground = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), new THREE.ShadowMaterial({ opacity: 0.13 }));
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);
const gridMinor = new THREE.GridHelper(1000, 100, 0xdcdcd6, 0xe4e4de); // 10 cm
gridMinor.position.y = 0.02;
const gridMajor = new THREE.GridHelper(1000, 10, 0xb5b5ad, 0xb5b5ad); // 1 m
gridMajor.position.y = 0.04;
scene.add(gridMinor, gridMajor);

// ---------------------------------------------------------------- material
const M = {};
function mat(name, opts) { return (M[name] = new THREE.MeshStandardMaterial(opts)); }
mat('drum', { color: 0x1f5ea8, roughness: 0.55 });
mat('lid', { color: 0x1a528f, roughness: 0.5 });
mat('ring', { color: 0x8d949b, metalness: 0.7, roughness: 0.35 });
mat('foil', { color: 0xd9dde0, metalness: 0.85, roughness: 0.32 });
mat('slurry', { color: 0x5b4127, roughness: 0.9 });
mat('steel', { color: 0xc8ccd0, metalness: 0.9, roughness: 0.25 });
mat('dark', { color: 0x222426, roughness: 0.6 });
mat('pvc', { color: 0x9da3a8, roughness: 0.5 });
mat('handleRed', { color: 0xc8372d, roughness: 0.5 });
mat('hose', { color: 0xf2efe6, roughness: 0.3, transparent: true, opacity: 0.75 });
mat('hdpe', { color: 0xf5f5f0, roughness: 0.5, transparent: true, opacity: 0.55, depthWrite: false });
mat('brine', { color: 0x8ec9e8, roughness: 0.2, transparent: true, opacity: 0.6 });
mat('jug', { color: 0xffffff, roughness: 0.15, transparent: true, opacity: 0.35, depthWrite: false, side: THREE.DoubleSide });
mat('pcb', { color: 0x1d6b3a, roughness: 0.6 });
mat('acrylic', { color: 0xdff1f7, roughness: 0.05, transparent: true, opacity: 0.45, depthWrite: false });
mat('wood', { color: 0xc9a77a, roughness: 0.8 });
mat('tableLeg', { color: 0x6f747a, metalness: 0.5, roughness: 0.4 });
mat('human', { color: 0xa9aeb3, roughness: 0.8, transparent: true, opacity: 0.55 });
mat('screen', { color: 0x16324a, roughness: 0.2, emissive: 0x0b2238, emissiveIntensity: 0.6 });
mat('laptop', { color: 0x9aa0a6, metalness: 0.4, roughness: 0.4 });
mat('cardboard', { color: 0xb88b57, roughness: 0.9 });
mat('carpet', { color: 0xdfe7f2, roughness: 0.95 });
mat('wall', { color: 0xf7f7f4, roughness: 0.95 });
mat('chair', { color: 0x34495e, roughness: 0.8 });
mat('cable', { color: 0x2b2b2b, roughness: 0.6 });

const CAT = [ // 4 kategori Perban + non-pangan
  { name: 'Karbohidrat', color: 0xe8b923 },
  { name: 'Protein', color: 0xc8372d },
  { name: 'Sayur', color: 0x3c9a4a },
  { name: 'Buah', color: 0xe9792b },
  { name: 'Non-pangan', color: 0x6b7178 },
];

// ---------------------------------------------------------------- helper geometri
function mesh(geo, material, x = 0, y = 0, z = 0) {
  const m = new THREE.Mesh(geo, material);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}
function label(text, cls = 'lbl') {
  const d = document.createElement('div');
  d.className = cls;
  d.textContent = text;
  const o = new CSS2DObject(d);
  o.userData.isLabel = true;
  o.userData.kind = cls;
  return o;
}
function tube(points, radius, material) {
  const curve = new THREE.CatmullRomCurve3(points.map(p => new THREE.Vector3(...p)));
  return mesh(new THREE.TubeGeometry(curve, 48, radius, 8, false), material);
}
function ballValve(horizontal = false) {
  // katup bola PVC 1/2": badan abu (bukan kuningan), gagang merah
  const g = new THREE.Group();
  const body = mesh(new THREE.CylinderGeometry(1.5, 1.5, 6, 16), M.pvc);
  const ball = mesh(new THREE.SphereGeometry(2, 16, 12), M.pvc);
  const stem = mesh(new THREE.CylinderGeometry(0.35, 0.35, 1.6, 8), M.steel, 0, 0, 0);
  stem.rotation.x = Math.PI / 2; stem.position.z = 2.4;
  const handle = mesh(new THREE.BoxGeometry(0.6, 6, 1), M.handleRed, 0, 2, 3.3);
  g.add(body, ball, stem, handle);
  if (horizontal) g.rotation.z = Math.PI / 2;
  return g;
}

// ---------------------------------------------------------------- profil tong
// Badan menggembung: alas (baseD) -> perut (bellyD) di ±45% tinggi -> leher (mouthD) di bawah ring.
const LID_T = 3;
function drumProfile() {
  const bodyH = P.drumH - LID_T;
  const rb = P.baseD / 2, rm = P.bellyD / 2, rt = P.mouthD / 2;
  const yBelly = bodyH * 0.45;
  const smooth = t => t * t * (3 - 2 * t);
  const rAt = y => {
    if (y <= 0) return rb;
    if (y < yBelly) return rb + (rm - rb) * Math.sin((y / yBelly) * Math.PI / 2);
    if (y < bodyH) return rm - (rm - rt) * smooth((y - yBelly) / (bodyH - yBelly));
    return rt;
  };
  return { bodyH, rAt, rMax: Math.max(rb, rm, rt) };
}
function latheFor(rAt, y0, y1, grow = 0, n = 40) {
  const pts = [];
  for (let i = 0; i <= n; i++) { const y = y0 + (y1 - y0) * (i / n); pts.push(new THREE.Vector2(rAt(y) + grow, y)); }
  return new THREE.LatheGeometry(pts, 56);
}
function volumeUpTo(rAt, h, inset = 0.4) { // liter
  let v = 0; const n = 200;
  for (let i = 0; i < n; i++) { const y = (i + 0.5) * h / n; v += Math.PI * (rAt(y) - inset) ** 2 * (h / n); }
  return v / 1000;
}

// ---------------------------------------------------------------- 1 sel uji
function buildCell(name, partLabels = true) {
  const g = new THREE.Group();
  g.name = name;
  const { bodyH, rAt, rMax } = drumProfile();
  const R = P.mouthD / 2; // komponen di tutup harus muat di dalam radius mulut
  const Rb = P.baseD / 2;
  const H = P.drumH;
  const lidT = LID_T;
  const xr = STATE.xray;

  const drumMat = M.drum.clone();
  const foilMat = M.foil.clone();
  if (xr) {
    Object.assign(drumMat, { transparent: true, opacity: 0.22, depthWrite: false });
    Object.assign(foilMat, { transparent: true, opacity: 0.15, depthWrite: false });
  }
  // badan tong (profil menggembung, dari foto listing)
  drumMat.side = THREE.DoubleSide;
  const body = mesh(latheFor(rAt, 1.2, bodyH), drumMat);
  const heel = mesh(latheFor(y => Rb - 1.2 + Math.sqrt(Math.max(0, 1.44 - (1.2 - y) ** 2)), 0, 1.2, 0, 8), drumMat);
  const bottom = mesh(new THREE.CircleGeometry(Rb - 1.2, 48), drumMat, 0, 0.05, 0);
  bottom.rotation.x = -Math.PI / 2;
  g.add(body, heel, bottom);
  // 2 kuping pegangan di samping atas
  const yEar = bodyH * 0.8;
  [-1, 1].forEach(sx => {
    const ear = mesh(new THREE.TorusGeometry(3.2, 0.9, 8, 16, Math.PI), drumMat, sx * (rAt(yEar) - 0.5), yEar, 0);
    ear.rotation.set(0, 0, sx > 0 ? -Math.PI / 2 : Math.PI / 2);
    ear.scale.set(1, Math.max(P.earW + 0.5, 0.5) / 4.1, 1);
    g.add(ear);
  });
  // isolasi foil mengikuti profil
  if (STATE.insulation && P.insul > 0) {
    foilMat.side = THREE.DoubleSide;
    g.add(mesh(latheFor(rAt, 2, bodyH * 0.74, P.insul), foilMat));
  }
  // tutup hitam + ring pengunci
  const lidR = R + P.ringT * 0.5 + 0.8;
  const lid = mesh(new THREE.CylinderGeometry(lidR - 0.6, lidR, lidT, 56), M.dark, 0, bodyH + lidT / 2, 0);
  const ring = mesh(new THREE.TorusGeometry(R + 0.8, Math.max(P.ringT, 0.4) / 2, 10, 56), M.dark, 0, bodyH + 0.8, 0);
  ring.rotation.x = Math.PI / 2;
  const clamp = mesh(new THREE.BoxGeometry(5, 3, 2.4), M.ring, R + P.ringT + 0.6, bodyH + 0.8, 0);
  g.add(lid, ring, clamp);
  const top = H; // permukaan atas tutup

  // isi (lumpur) sesuai volume kerja
  let fillH = 0;
  while (fillH < bodyH - 3 && volumeUpTo(rAt, fillH) < P.workL) fillH += 0.25;
  const slurry = mesh(latheFor(y => rAt(y) - 0.5, 0.3, Math.max(fillH, 0.5), 0, 24), M.slurry);
  const slurryTop = mesh(new THREE.CircleGeometry(rAt(fillH) - 0.5, 40), M.slurry, 0, fillH, 0);
  slurryTop.rotation.x = -Math.PI / 2;
  slurry.visible = slurryTop.visible = xr;
  g.add(slurry, slurryTop);

  // motor gearbox 4632-370 (motor rebah, poros keluaran tegak ke bawah)
  const mount = mesh(new THREE.BoxGeometry(7, 2, 6), M.dark, 0, top + 1, 0);
  const gearbox = mesh(new THREE.BoxGeometry(4.6, Math.max(P.motorH - 3, 2), 3.2), M.steel, 0, top + 2 + Math.max(P.motorH - 3, 2) / 2, 0);
  const motor = mesh(new THREE.CylinderGeometry(1.25, 1.25, 4.5, 20), M.steel, 4.6, top + P.motorH - 1.6, 0);
  motor.rotation.z = Math.PI / 2;
  const motorCap = mesh(new THREE.CylinderGeometry(1.25, 1.25, 0.6, 20), M.dark, 7.1, top + P.motorH - 1.6, 0);
  motorCap.rotation.z = Math.PI / 2;
  g.add(mount, gearbox, motor, motorCap);
  // poros dan pengaduk (terlihat saat transparan)
  const shaftLen = Math.min(30, bodyH - 4);
  const shaft = mesh(new THREE.CylinderGeometry(0.4, 0.4, shaftLen, 10), M.steel, 0, top - shaftLen / 2, 0);
  const paddle1 = mesh(new THREE.BoxGeometry(R * 1.1, 4, 0.4), M.pvc, 0, top - shaftLen + 3, 0);
  const paddle2 = paddle1.clone(); paddle2.position.y = top - shaftLen * 0.55; paddle2.rotation.y = Math.PI / 2;
  [shaft, paddle1, paddle2].forEach(o => { o.visible = xr; g.add(o); });

  // pemanas akuarium 300 W
  const hx = -R * 0.52, hz = -R * 0.2;
  const heaterHead = mesh(new THREE.CylinderGeometry(1.5, 1.5, P.heaterUp, 16), M.dark, hx, top + P.heaterUp / 2, hz);
  const knob = mesh(new THREE.CylinderGeometry(1.1, 1.1, 0.8, 16), M.handleRed, hx, top + P.heaterUp + 0.4, hz);
  const heater = mesh(new THREE.CylinderGeometry(1.1, 1.1, P.heaterL, 16), M.steel, hx, top - P.heaterL / 2, hz);
  heater.visible = xr;
  g.add(heaterHead, knob, heater);

  // probe pH dan DS18B20 (lewat tutup, dudukan cetak 3D)
  const px = R * 0.15, pz = -R * 0.6;
  const phHolder = mesh(new THREE.CylinderGeometry(1.4, 1.4, 3, 12), M.dark, px, top + 1.5, pz);
  const phProbe = mesh(new THREE.CylinderGeometry(0.6, 0.6, 16, 12), M.dark, px, top - 7, pz);
  const tx = -R * 0.1, tz = R * 0.55;
  const tHolder = mesh(new THREE.CylinderGeometry(0.9, 0.9, 2.5, 12), M.dark, tx, top + 1.25, tz);
  const tProbe = mesh(new THREE.CylinderGeometry(0.3, 0.3, 20, 8), M.steel, tx, top - 10, tz);
  phProbe.visible = tProbe.visible = xr;
  g.add(phHolder, phProbe, tHolder, tProbe);

  // katup gas di tutup + katup digestat di bawah samping
  const gx = R * 0.5, gz = R * 0.25;
  const gasValve = ballValve(); gasValve.position.set(gx, top + 4, gz);
  const gasNipple = mesh(new THREE.CylinderGeometry(0.6, 0.6, 3, 10), M.pvc, gx, top + 8.2, gz);
  g.add(gasValve, gasNipple);
  const drain = ballValve(true);
  const da = Math.PI / 4; // menghadap depan-kanan
  drain.position.set(Math.sin(da) * (rAt(6) + P.insul + 3.5), 6, Math.cos(da) * (rAt(6) + P.insul + 3.5));
  drain.rotation.y = da - Math.PI / 2;
  g.add(drain);

  // jerigen (botol perpindahan, larutan garam jenuh) di depan kiri, gelas ukur depan kanan
  const front = rMax + P.insul + 4;
  const jx = -R * 0.38, jz = front + P.jerD / 2;
  const jer = mesh(new RoundedBoxGeometry(P.jerW, P.jerH - 3, P.jerD, 3, 1.5), M.hdpe, jx, (P.jerH - 3) / 2, jz);
  const brine = mesh(new THREE.BoxGeometry(P.jerW - 1.5, (P.jerH - 3) * 0.72, P.jerD - 1.5), M.brine, jx, (P.jerH - 3) * 0.36 + 0.5, jz);
  const neck = mesh(new THREE.CylinderGeometry(2, 2, 3, 16), M.hdpe, jx + P.jerW * 0.22, P.jerH - 1.5, jz);
  const cap = mesh(new THREE.CylinderGeometry(2.1, 2.1, 1.6, 16), M.dark, jx + P.jerW * 0.22, P.jerH - 0.2, jz);
  const jhandle = mesh(new THREE.TorusGeometry(3, 0.8, 8, 20, Math.PI), M.hdpe, jx - P.jerW * 0.18, P.jerH - 3, jz);
  g.add(jer, brine, neck, cap, jhandle);
  const capTop = new THREE.Vector3(jx + P.jerW * 0.22, P.jerH + 0.6, jz);

  const kx = R * 0.55, kz = front + P.jugD / 2 + 1;
  const jug = mesh(new THREE.CylinderGeometry(P.jugD / 2, P.jugD / 2 * 0.9, P.jugH, 28, 1, true), M.jug, kx, P.jugH / 2, kz);
  const jugBase = mesh(new THREE.CircleGeometry(P.jugD / 2 * 0.9, 28), M.jug, kx, 0.2, kz);
  jugBase.rotation.x = -Math.PI / 2;
  const jugWater = mesh(new THREE.CylinderGeometry(P.jugD / 2 * 0.93, P.jugD / 2 * 0.9, P.jugH * 0.3, 28), M.brine, kx, P.jugH * 0.15 + 0.2, kz);
  const jugHandle = mesh(new THREE.TorusGeometry(P.jugH * 0.22, 0.6, 8, 16, Math.PI), M.jug, kx + P.jugD / 2, P.jugH * 0.55, kz);
  jugHandle.rotation.z = -Math.PI / 2;
  g.add(jug, jugBase, jugWater, jugHandle);

  // selang silikon: katup gas -> tutup jerigen; jerigen -> gelas ukur
  const s = [gx, top + 9.5, gz];
  g.add(tube([s, [gx, top + 14, gz + 2], [(gx + capTop.x) / 2, top + 12, (gz + capTop.z) / 2],
    [capTop.x, capTop.y + 10, capTop.z - 2], [capTop.x, capTop.y, capTop.z]], 0.5, M.hose));
  g.add(tube([[capTop.x + 0.8, capTop.y, capTop.z], [capTop.x + 1.5, capTop.y + 6, capTop.z],
    [kx, P.jugH + 6, kz], [kx, P.jugH - 2, kz]], 0.5, M.hose));

  // casing kontroler di sisi belakang drum + adaptor 12 V di lantai
  const bz = -(rAt(bodyH * 0.62) + P.insul + P.boxT / 2 + 0.5);
  const box = mesh(new RoundedBoxGeometry(P.boxW, P.boxW, P.boxT, 2, 0.8), M.dark, 0, bodyH * 0.62, bz);
  const led = mesh(new THREE.BoxGeometry(3, 1, 0.3), M.screen, 0, bodyH * 0.62 + 3, bz - P.boxT / 2);
  const bmp = tube([[px, top + 3, pz], [px * 0.5, top + 6, bz + 2], [0, bodyH * 0.62 + P.boxW / 2, bz]], 0.35, M.cable);
  const adaptor = mesh(new THREE.BoxGeometry(13, 3.5, 6), M.dark, R * 0.3, 1.75, -(rMax + P.insul + 10));
  const cable = tube([[R * 0.3, 3.5, -(rMax + P.insul + 7)], [R * 0.2, 12, bz - 1], [0, bodyH * 0.62 - P.boxW / 2, bz]], 0.3, M.cable);
  g.add(box, led, bmp, adaptor, cable);

  // label
  const lName = label(name, 'lbl lbl-name'); lName.position.set(0, top + P.motorH + 9, 0); g.add(lName);
  const parts = [
    ['Jerigen 5 L', jx, P.jerH + 4, jz + 3],
    ['Gelas ukur', kx, P.jugH + 3, kz + 3],
    ['Kontroler', 0, bodyH * 0.62 + P.boxW / 2 + 3, bz - 3],
    ['Pemanas', hx, top + P.heaterUp + 3, hz],
  ];
  if (partLabels) parts.forEach(([t, x, y, z]) => { const l = label(t, 'lbl lbl-part'); l.position.set(x, y, z); g.add(l); });
  return g;
}

// ---------------------------------------------------------------- ember
function buildBucket(cat, withLid = true) {
  const g = new THREE.Group();
  const rt = P.bucketTop / 2, rb = P.bucketBot / 2, h = P.bucketH - (withLid ? 2 : 0);
  const m = new THREE.MeshStandardMaterial({ color: cat.color, roughness: 0.55, side: THREE.DoubleSide });
  g.add(mesh(new THREE.CylinderGeometry(rt, rb, h, 36, 1, true), m, 0, h / 2, 0));
  const b = mesh(new THREE.CircleGeometry(rb, 36), m, 0, 0.2, 0); b.rotation.x = -Math.PI / 2; g.add(b);
  const rim = mesh(new THREE.TorusGeometry(rt, 0.6, 8, 36), m, 0, h, 0); rim.rotation.x = Math.PI / 2; g.add(rim);
  if (withLid) g.add(mesh(new THREE.CylinderGeometry(rt + 0.8, rt + 0.8, 2, 36), m, 0, h + 1, 0));
  const handle = mesh(new THREE.TorusGeometry(rt + 0.8, 0.3, 6, 32, Math.PI), M.dark);
  handle.rotation.y = Math.PI / 2;
  const hinge = new THREE.Group(); hinge.position.y = h - 1; hinge.rotation.z = -1.45; // gagang rebah
  hinge.add(handle); g.add(hinge);
  return g;
}
function buildBucketStack() { // 5 ember ditumpuk (bersarang) untuk transport
  const g = new THREE.Group();
  CAT.forEach((c, i) => { const b = buildBucket(c, i === CAT.length - 1); b.position.y = i * P.nestStep; g.add(b); });
  return g;
}

// ---------------------------------------------------------------- stasiun timbang
function buildScaleStation(withBucket = true) {
  const g = new THREE.Group();
  const w = P.platW, t = 0.5;
  g.add(mesh(new THREE.BoxGeometry(w, t, w), M.acrylic, 0, t / 2 + 1, 0));
  [-1, 1].forEach(sx => [-1, 1].forEach(sz => g.add(mesh(new THREE.CylinderGeometry(1.2, 1.2, 1, 12), M.dark, sx * (w / 2 - 3), 0.5, sz * (w / 2 - 3)))));
  const lcH = Math.max(P.platH - 2 - 2 * t, 1);
  g.add(mesh(new THREE.BoxGeometry(13, lcH, 3), M.steel, 0, 1 + t + lcH / 2, 0)); // load cell 60 kg
  g.add(mesh(new THREE.BoxGeometry(w, t, w), M.acrylic, 0, P.platH - t / 2, 0));
  if (withBucket) { const b = buildBucket(CAT[0]); b.position.y = P.platH; g.add(b); }
  const l = label('Platform timbang', 'lbl lbl-part'); l.position.set(0, P.platH + (withBucket ? P.bucketH : 0) + 4, w / 2); g.add(l);
  return g;
}
function buildButtonPanel() { // panel 5 tombol arcade 30 mm + OLED + ESP32 + RTC
  const g = new THREE.Group();
  const w = 26, d = 12, h = 7;
  const body = mesh(new RoundedBoxGeometry(w, h, d, 2, 1), M.dark, 0, h / 2, 0);
  g.add(body);
  CAT.forEach((c, i) => {
    const btn = mesh(new THREE.CylinderGeometry(1.5, 1.5, 1.2, 20), new THREE.MeshStandardMaterial({ color: c.color, roughness: 0.4 }), -10 + i * 5, h + 0.6, 2);
    g.add(btn);
  });
  g.add(mesh(new THREE.BoxGeometry(3, 0.2, 1.6), M.screen, 7, h + 0.1, -3.5));
  const l = label('Panel 5 tombol + OLED', 'lbl lbl-part'); l.position.set(0, h + 6, 0); g.add(l);
  return g;
}

// ---------------------------------------------------------------- meja, laptop, RPi, manusia
function buildTable(w = P.tableW, d = P.tableD, h = P.tableH) {
  const g = new THREE.Group();
  g.add(mesh(new THREE.BoxGeometry(w, 2.5, d), M.wood, 0, h - 1.25, 0));
  [-1, 1].forEach(sx => [-1, 1].forEach(sz => g.add(mesh(new THREE.CylinderGeometry(1.6, 1.6, h - 2.5, 10), M.tableLeg, sx * (w / 2 - 6), (h - 2.5) / 2, sz * (d / 2 - 6)))));
  return g;
}
function buildLaptop(tex = null) {
  const g = new THREE.Group();
  g.add(mesh(new THREE.BoxGeometry(34, 2, 24), M.laptop, 0, 1, 0));
  const scr = new THREE.Group();
  scr.add(mesh(new THREE.BoxGeometry(34, 22, 1), M.laptop, 0, 11, 0));
  scr.add(mesh(new THREE.PlaneGeometry(31, 19), tex ? new THREE.MeshBasicMaterial({ map: tex }) : M.screen, 0, 11, 0.55));
  scr.position.set(0, 2, -12); scr.rotation.x = -0.25;
  g.add(scr);
  const l = label('Laptop dasbor', 'lbl lbl-part'); l.position.set(0, 28, -10); g.add(l);
  return g;
}
function buildRPi() {
  const g = new THREE.Group();
  g.add(mesh(new RoundedBoxGeometry(10, 3.2, 7, 2, 0.6), M.dark, 0, 1.6, 0));
  g.add(mesh(new THREE.BoxGeometry(8.5, 0.2, 5.6), M.pcb, 0, 3.3, 0));
  const l = label('Raspberry Pi', 'lbl lbl-part'); l.position.set(0, 8, 0); g.add(l);
  return g;
}
function buildPartsBox() {
  const g = new THREE.Group();
  g.add(mesh(new THREE.BoxGeometry(50, 30, 40), M.cardboard, 0, 15, 0));
  const l = label('Kardus: platform, panel, laptop, RPi, adaptor', 'lbl lbl-part'); l.position.set(0, 36, 0); g.add(l);
  return g;
}
function buildHuman(text = 'Orang 170 cm') {
  const g = new THREE.Group();
  const s = 170 / 175;
  const add = (geo, x, y, z) => g.add(mesh(geo, M.human, x * s, y * s, z * s));
  add(new THREE.CapsuleGeometry(6, 70, 4, 12), -9, 42, 0);
  add(new THREE.CapsuleGeometry(6, 70, 4, 12), 9, 42, 0);
  add(new THREE.CapsuleGeometry(17, 40, 6, 16), 0, 112, 0);
  add(new THREE.CapsuleGeometry(4.5, 55, 4, 10), -24, 112, 0);
  add(new THREE.CapsuleGeometry(4.5, 55, 4, 10), 24, 112, 0);
  add(new THREE.SphereGeometry(10.5, 20, 16), 0, 162, 0);
  g.traverse(o => { o.castShadow = false; });
  const l = label(text, 'lbl lbl-part'); l.position.set(0, 180, 0); g.add(l);
  return g;
}

// ---------------------------------------------------------------- tata letak
let root = null, dimGroup = null, human = null, boothInfo = null;
const box3 = new THREE.Box3();
const groupsForSummary = {};

function measure(obj) { obj.updateMatrixWorld(true); return new THREE.Box3().setFromObject(obj); }
function size(b) { return b.getSize(new THREE.Vector3()); }

function placeOnFloor(obj, x, z) { // geser obj supaya kotak luarnya mulai di (x, z) pojok kiri-belakang
  const b = measure(obj);
  obj.position.x += x - b.min.x;
  obj.position.z += z - b.min.z;
}

function buildCellRow(gap, n = Math.min(3, Math.max(1, Math.round(P.cellCount)))) {
  const row = new THREE.Group(); row.name = n === 1 ? '1 sel' : `Deret ${n} sel`;
  let x = 0;
  ['Sel A', 'Sel B', 'Sel C'].slice(0, n).forEach((nm, i) => {
    const c = buildCell(nm, i === 0);
    const b = measure(c);
    c.position.x = x - b.min.x;
    x += b.max.x - b.min.x + gap;
    row.add(c);
  });
  row.position.y = P.lift;
  return row;
}

function layoutDepan(root) {
  // meja di belakang; di atasnya laptop, RPi, platform timbang + panel. Ember di kolong meja. Sel di depan meja.
  const table = buildTable(); table.name = 'Meja demo'; root.add(table);
  const top = P.tableH;
  const lap = buildLaptop(); lap.position.set(-P.tableW / 2 + 30, top, -5); root.add(lap);
  const rpi = buildRPi(); rpi.position.set(-P.tableW / 2 + 58, top, 8); root.add(rpi);
  const station = new THREE.Group(); station.name = 'Stasiun timbang';
  const sc = buildScaleStation(true); station.add(sc);
  const pan = buildButtonPanel(); pan.position.set(-P.platW / 2 - 18, 0, P.platW / 2 - 10); station.add(pan);
  station.position.set(P.tableW / 2 - P.platW / 2 - 8, top, -P.tableD / 2 + P.platW / 2 + 6);
  root.add(station);
  const under = new THREE.Group(); under.name = '4 ember (kolong meja)';
  CAT.slice(1).forEach((c, i) => { const b = buildBucket(c); b.position.x = i * (P.bucketTop + 4); under.add(b); });
  const ub = measure(under); under.position.set(-(ub.min.x + ub.max.x) / 2, 0, 0); root.add(under);
  const row = buildCellRow(P.cellGap);
  const rb = measure(row);
  row.position.x = -(rb.min.x + rb.max.x) / 2;
  row.position.z = P.tableD / 2 + P.zoneGap - rb.min.z;
  root.add(row);
  Object.assign(groupsForSummary, { row, station, table, buckets: under });
}

function layoutSamping(root) {
  // sel berjajar di lantai sebelah kiri meja; 4 ember di lantai sebelah kanan meja
  const table = buildTable(); table.name = 'Meja demo'; root.add(table);
  const top = P.tableH;
  const lap = buildLaptop(); lap.position.set(-P.tableW / 2 + 30, top, -5); root.add(lap);
  const rpi = buildRPi(); rpi.position.set(-P.tableW / 2 + 58, top, 8); root.add(rpi);
  const station = new THREE.Group(); station.name = 'Stasiun timbang';
  station.add(buildScaleStation(true));
  const pan = buildButtonPanel(); pan.position.set(-P.platW / 2 - 18, 0, P.platW / 2 - 10); station.add(pan);
  station.position.set(P.tableW / 2 - P.platW / 2 - 8, top, -P.tableD / 2 + P.platW / 2 + 6);
  root.add(station);
  const row = buildCellRow(P.cellGap);
  const rb = measure(row);
  row.position.x = -P.tableW / 2 - P.zoneGap - rb.max.x;
  row.position.z = P.tableD / 2 - rb.max.z;
  root.add(row);
  const side = new THREE.Group(); side.name = '4 ember';
  CAT.slice(1).forEach((c, i) => { const b = buildBucket(c); b.position.set((i % 2) * (P.bucketTop + 4), 0, Math.floor(i / 2) * (P.bucketTop + 4)); side.add(b); });
  const sb = measure(side);
  side.position.set(P.tableW / 2 + P.zoneGap - sb.min.x, 0, P.tableD / 2 - sb.max.z);
  root.add(side);
  Object.assign(groupsForSummary, { row, station, table, buckets: side });
}

function layoutTransport(root) {
  // dikemas untuk diangkut: 3 sel rapat, ember ditumpuk, barang kecil di kardus. Meja tidak dibawa.
  const row = buildCellRow(2);
  const rb = measure(row);
  row.position.x = -rb.min.x; row.position.z = -rb.min.z;
  root.add(row);
  const stack = buildBucketStack(); stack.name = 'Tumpukan 5 ember';
  root.add(stack);
  placeOnFloor(stack, rb.max.x - rb.min.x + 6, 0);
  const sb = measure(stack);
  const box = buildPartsBox(); box.name = 'Kardus barang kecil';
  root.add(box);
  placeOnFloor(box, sb.max.x + 6, 0);
  const all = measure(root);
  root.position.x = -(all.min.x + all.max.x) / 2;
  root.position.z = -(all.min.z + all.max.z) / 2;
  Object.assign(groupsForSummary, { row, station: null, table: null, buckets: stack });
}

// ---------------------------------------------------------------- booth hackathon (info panitia 12 Des 2026)
// Pusat booth di (0, 0). +z = depan (sisi pengunjung). Dinding belakang dan posisi stopkontak belum dipastikan panitia.
const LISTRIK_W = 2 * 220; // 1 stopkontak 2 A
const TEX = {};
function dasborTexture() {
  if (!TEX.dasbor) { TEX.dasbor = new THREE.TextureLoader().load(dasborJpg); TEX.dasbor.colorSpace = THREE.SRGBColorSpace; }
  return TEX.dasbor;
}
function posterTexture() {
  if (TEX.poster) return TEX.poster;
  const c = document.createElement('canvas'); c.width = 1200; c.height = 800;
  const x = c.getContext('2d');
  x.fillStyle = '#ffffff'; x.fillRect(0, 0, 1200, 800);
  x.fillStyle = '#2358A4'; x.fillRect(0, 770, 1200, 30);
  x.fillStyle = '#16324a'; x.font = '700 78px system-ui, "Segoe UI", sans-serif';
  x.fillText('Sisa makanan', 80, 420); x.fillText('jadi gas masak.', 80, 515);
  x.fillStyle = '#2358A4'; x.font = '600 44px system-ui, "Segoe UI", sans-serif';
  x.fillText('digestra.pages.dev', 80, 640);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const draw = (src, ...r) => { const i = new Image(); i.onload = () => { x.drawImage(i, ...r); t.needsUpdate = true; }; i.src = src; };
  draw(lockupSvg, 80, 90, 720, 170);
  draw(qrSvg, 850, 380, 270, 270);
  return (TEX.poster = t);
}
function buildChair() { // kursi menghadap +z
  const g = new THREE.Group();
  const w = P.chairW, d = P.chairD;
  g.add(mesh(new RoundedBoxGeometry(w, 4, d, 2, 1.5), M.chair, 0, 43, 0));
  const back = mesh(new RoundedBoxGeometry(w, 30, 3, 2, 1.2), M.chair, 0, 68, -d / 2 + 1.5);
  g.add(back);
  [-1, 1].forEach(sx => {
    g.add(mesh(new THREE.CylinderGeometry(1, 1, 41, 8), M.tableLeg, sx * (w / 2 - 2), 20.5, d / 2 - 2));
    g.add(mesh(new THREE.CylinderGeometry(1, 1, 80, 8), M.tableLeg, sx * (w / 2 - 2), 40, -d / 2 + 1.5));
  });
  return g;
}
function buildSeated(text) { // orang duduk, menghadap +z, pusat = pusat kursi
  const g = new THREE.Group();
  const add = (geo, x, y, z, rx = 0) => { const m = mesh(geo, M.human, x, y, z); m.rotation.x = rx; m.castShadow = false; g.add(m); };
  [-9, 9].forEach(x => {
    add(new THREE.CapsuleGeometry(6, 32, 4, 12), x, 51, 8, Math.PI / 2);
    add(new THREE.CapsuleGeometry(5, 32, 4, 12), x, 22, 26);
  });
  add(new THREE.CapsuleGeometry(15, 34, 6, 16), 0, 76, -6);
  [-21, 21].forEach(x => add(new THREE.CapsuleGeometry(4, 40, 4, 10), x, 78, -2, -0.35));
  add(new THREE.SphereGeometry(10.5, 20, 16), 0, 120, -4);
  const l = label(text, 'lbl lbl-part'); l.position.set(0, 137, -4); g.add(l);
  return g;
}
function layoutBooth(root, nCell) {
  const W = P.boothW, D = P.boothD, tw = P.btW, td = P.btD, top = P.btH;
  const gap = 3; // celah antar barang
  const isi = new THREE.Group(); isi.name = 'Isi booth'; // barang yang harus muat di batas booth
  root.add(isi);

  // lantai booth
  const lantai = mesh(new THREE.BoxGeometry(W, 0.4, D), M.carpet, 0, 0.1, 0);
  lantai.castShadow = false; root.add(lantai);

  // dinding belakang + poster
  if (STATE.wall) {
    const wall = new THREE.Group();
    wall.add(mesh(new THREE.BoxGeometry(W, 200, 2), M.wall, 0, 100, -D / 2 - 1.2));
    const ps = mesh(new THREE.PlaneGeometry(105, 70), new THREE.MeshStandardMaterial({ map: posterTexture(), roughness: 0.9 }), 0, 155, -D / 2);
    ps.castShadow = false; wall.add(ps);
    const l = label('Dinding belakang: belum dipastikan panitia', 'lbl lbl-part'); l.position.set(0, 206, -D / 2); wall.add(l);
    root.add(wall);
  }

  // meja panitia di belakang, di atasnya: laptop (kiri), timbang (tengah), panel tombol (kanan)
  const zt = -D / 2 + td / 2;
  const table = buildTable(tw, td, top); table.name = 'Meja panitia'; table.position.z = zt; isi.add(table);
  const lap = buildLaptop(dasborTexture()); lap.position.set(-tw / 2 + 20, top, zt + 2); isi.add(lap);
  const station = new THREE.Group(); station.name = 'Stasiun timbang';
  station.add(buildScaleStation(true));
  const pan = buildButtonPanel(); pan.position.set(P.platW / 2 + 16, 0, td / 2 - 10); station.add(pan);
  station.position.set(-tw / 2 + 41 + P.platW / 2, top, zt); isi.add(station);
  const rpi = buildRPi(); rpi.position.set(tw / 2 - 12, top, zt - td / 2 + 9); isi.add(rpi);

  // 4 ember lain di kolong meja (dua yang terakhir ditumpuk)
  const under = new THREE.Group(); under.name = 'Ember (kolong meja)';
  const step = P.bucketTop + 2;
  CAT.slice(1).forEach((c, i) => {
    const b = buildBucket(c, i !== 2);
    b.position.set((Math.min(i, 2) - 1) * step, i === 3 ? P.nestStep : 0, zt); under.add(b);
  });
  isi.add(under);

  // sel uji di lantai
  const row = buildCellRow(nCell === 1 ? 0 : P.cellGap, nCell);
  const rb = measure(row), rs = size(rb);
  const zRow = -D / 2 + td + gap;
  row.position.z = zRow - rb.min.z;
  row.position.x = nCell === 1 ? -W / 2 + 2 - rb.min.x : -(rb.min.x + rb.max.x) / 2;
  isi.add(row);

  // 2 kursi panitia
  const { chairW: cw, chairD: cd } = P;
  const spots = [0, 1].map(i => nCell === 1
    ? { x: W / 2 - 1 - cd / 2, z: zRow + cw / 2 + i * (cw + gap), ry: -Math.PI / 2 } // deret kanan, menghadap ke tengah
    : { x: (i ? 1 : -1) * (cw / 2 + gap), z: zRow + rs.z + gap + cd / 2, ry: 0 });
  spots.forEach(s => { const c = buildChair(); c.position.set(s.x, 0, s.z); c.rotation.y = s.ry; isi.add(c); });

  // stopkontak 2 A
  const sock = new THREE.Group();
  sock.add(mesh(new RoundedBoxGeometry(9, 9, 4, 2, 1), M.hdpe, 0, 4.7, 0));
  const ls = label('Stopkontak 2 A (posisi belum pasti)', 'lbl lbl-part'); ls.position.set(0, 14, 0); sock.add(ls);
  sock.position.set(tw / 2 + 8, 0, -D / 2 + 4); isi.add(sock);

  const jalan = nCell === 1 ? (W / 2 - 1 - cd) - (-W / 2 + 2 + rs.x) : 0;
  const b = measure(isi);
  const lewat = Math.max(0, -W / 2 - b.min.x, b.max.x - W / 2, -D / 2 - b.min.z, b.max.z - D / 2);
  const bebas = W * D - tw * td - rs.x * rs.z - 2 * cw * cd;
  Object.assign(groupsForSummary, { row, station, table, buckets: under });
  boothInfo = { nCell, W, D, jalan, lewat, bebas, isi: b, cell: measure(row), spots };
}
function boothPeople() {
  const g = new THREE.Group();
  const { D, spots, nCell, cell } = boothInfo;
  const seat = buildSeated(nCell === 1 ? 'Operator timbang' : 'Penjaga booth'); seat.position.set(spots[0].x, 0, spots[0].z); seat.rotation.y = spots[0].ry; g.add(seat);
  if (nCell === 1) {
    const t = buildHuman('Penjaga booth'); t.position.set(cell.max.x + boothInfo.jalan / 2, 0, 18); g.add(t);
  }
  const v = buildHuman('Pengunjung'); v.position.set(nCell === 1 ? -78 : -95, 0, D / 2 + 40); g.add(v);
  return g;
}
function drawBoothDims() {
  dimGroup = new THREE.Group();
  const { W, D, jalan, lewat, isi, cell, nCell } = boothInfo;
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const x1 = W / 2, z1 = D / 2, y = 0.8, off = 14;
  const edge = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints([
    V(-x1, y, -z1), V(x1, y, -z1), V(x1, y, -z1), V(x1, y, z1), V(x1, y, z1), V(-x1, y, z1), V(-x1, y, z1), V(-x1, y, -z1)]),
  new THREE.LineBasicMaterial({ color: 0x2358a4 }));
  dimGroup.add(edge);
  const zf = z1 + lewat + off;
  dimGroup.add(dimLine(V(-x1, y, zf), V(x1, y, zf), `Booth ${fmt(W)} cm`));
  dimGroup.add(dimLine(V(x1 + off, y, -z1), V(x1 + off, y, z1), `Booth ${fmt(D)} cm`));
  if (nCell === 1) dimGroup.add(dimLine(V(cell.max.x, y, z1 - 8), V(cell.max.x + jalan, y, z1 - 8), `Ruang berdiri ${fmt(jalan)} cm`, 0xb5651d));
  if (lewat > 0.5) dimGroup.add(dimLine(V(x1 - 12, y, z1), V(x1 - 12, y, isi.max.z), `Lewat ${fmt(lewat)} cm`, 0xb33a2a, 'lbl lbl-over'));
  scene.add(dimGroup);
}
function boothSummary() {
  const { nCell, W, D, jalan, lewat, bebas, cell } = boothInfo;
  const rows = [];
  const add = (k, v, note = '') => rows.push(`<tr><td>${k}</td><td>${v}${note ? `<div class="note">${note}</div>` : ''}</td></tr>`);
  add('<b>Booth</b>', `<b>${fmt(W)} × ${fmt(D)} cm</b>`, 'ketentuan panitia 12 Des');
  add('Muat?', lewat > 0.5 ? `<span class="warn">Tidak, lewat ${fmt(lewat)} cm</span>` : '<b>Ya</b>', lewat > 0.5 ? 'kursi keluar dari batas depan booth' : 'meja, sel, dan 2 kursi ada di dalam batas');
  add('Ruang berdiri', nCell === 1 ? `lebar ${fmt(jalan)} cm` : '<span class="warn">tidak ada</span>', `lantai kosong ${fmt2(Math.max(bebas, 0) / 10000)} dari ${fmt2(W * D / 10000)} m²`);
  add(nCell === 1 ? '1 sel' : `${nCell} sel`, dimsText(size(cell)), `± ${fmt((1.8 + P.workL * 1.03 + 1.5) * nCell)} kg kalau terisi ${fmt(P.workL)} L per sel`);
  add('Meja panitia', `${fmt(P.btW)} × ${fmt(P.btD)} × ${fmt(P.btH)} cm`, 'laptop, timbang, panel tombol, Raspberry Pi');
  const w = nCell * 300;
  add('Listrik', `batas ± ${LISTRIK_W} W`, `${nCell} pemanas menyala = ${w} W${w > LISTRIK_W ? ' <span class="warn">melebihi batas</span>' : `, sisa ${LISTRIK_W - w} W. Saran: pemanas tidak dinyalakan di booth`}`);
  document.getElementById('summary-title').textContent = 'Booth hackathon';
  document.getElementById('summary-body').innerHTML = rows.join('');
}

// ---------------------------------------------------------------- garis ukur
function dimLine(a, b, text, color = 0x1b6f5a, cls = 'lbl lbl-dim') {
  const g = new THREE.Group();
  const lm = new THREE.LineBasicMaterial({ color, depthTest: false });
  const pts = [a, b];
  const dir = new THREE.Vector3().subVectors(b, a).normalize();
  const perp = Math.abs(dir.y) > 0.9 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0);
  const tick = perp.clone().multiplyScalar(4);
  const line = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints([
    ...pts, a.clone().add(tick), a.clone().sub(tick), b.clone().add(tick), b.clone().sub(tick)]), lm);
  line.renderOrder = 10;
  g.add(line);
  const l = label(text, cls);
  l.position.copy(a).add(b).multiplyScalar(0.5);
  g.add(l);
  return g;
}
function boxOutline(b, color, text) {
  const g = new THREE.Group();
  const geo = new THREE.EdgesGeometry(new THREE.BoxGeometry(...size(b).toArray()));
  const lines = new THREE.LineSegments(geo, new THREE.LineDashedMaterial({ color, dashSize: 4, gapSize: 3, transparent: true, opacity: 0.8 }));
  lines.computeLineDistances();
  lines.position.copy(b.getCenter(new THREE.Vector3()));
  g.add(lines);
  if (text) { const l = label(text, 'lbl lbl-box'); l.position.set(b.min.x, b.max.y + 3, b.max.z); g.add(l); }
  return g;
}

const fmt = n => n.toLocaleString('id-ID', { maximumFractionDigits: 1 });
const fmt2 = n => n.toLocaleString('id-ID', { maximumFractionDigits: 2 });
const dimsText = v => `${fmt(v.x)} × ${fmt(v.z)} × ${fmt(v.y)} cm`;

function drawDims(total) {
  dimGroup = new THREE.Group();
  const s = size(total);
  const off = 18;
  const y0 = 0.5;
  dimGroup.add(dimLine(new THREE.Vector3(total.min.x, y0, total.max.z + off), new THREE.Vector3(total.max.x, y0, total.max.z + off), `P ${fmt(s.x)} cm`));
  dimGroup.add(dimLine(new THREE.Vector3(total.max.x + off, y0, total.min.z), new THREE.Vector3(total.max.x + off, y0, total.max.z), `L ${fmt(s.z)} cm`));
  dimGroup.add(dimLine(new THREE.Vector3(total.min.x - off, 0, total.max.z + off), new THREE.Vector3(total.min.x - off, total.max.y, total.max.z + off), `T ${fmt(s.y)} cm`));
  dimGroup.add(boxOutline(total, 0x1b6f5a));
  const groupColors = { row: 0x2f6fc0, station: 0xb5651d, buckets: 0x7a4fa3 };
  Object.entries(groupColors).forEach(([k, c]) => {
    const g = groupsForSummary[k];
    if (!g) return;
    const b = measure(g);
    dimGroup.add(boxOutline(b, c, `${g.name}: ${dimsText(size(b))}`));
  });
  scene.add(dimGroup);
}

// ---------------------------------------------------------------- bangun ulang
function disposeTree(o) {
  o.traverse(c => {
    if (c.geometry) c.geometry.dispose();
    if (c.material && !Object.values(M).includes(c.material)) c.material.dispose?.();
    if (c.isCSS2DObject && c.element.parentNode) c.element.parentNode.removeChild(c.element);
  });
}

function rebuild() {
  if (root) { scene.remove(root); disposeTree(root); }
  if (dimGroup) { scene.remove(dimGroup); disposeTree(dimGroup); dimGroup = null; }
  if (human) { scene.remove(human); disposeTree(human); human = null; }
  Object.keys(groupsForSummary).forEach(k => delete groupsForSummary[k]);
  root = new THREE.Group();
  scene.add(root);
  boothInfo = null;
  ({ booth1: r => layoutBooth(r, 1), booth3: r => layoutBooth(r, 3), depan: layoutDepan, samping: layoutSamping, transport: layoutTransport })[STATE.layout](root);

  const total = measure(root);
  if (STATE.dims) { if (boothInfo) drawBoothDims(); else drawDims(total); }
  if (STATE.human && boothInfo) {
    human = boothPeople();
    scene.add(human);
  } else if (STATE.human) {
    human = buildHuman();
    human.position.set(total.max.x + 70, 0, (total.min.z + total.max.z) / 2);
    scene.add(human);
  }
  applyLabelVisibility();
  if (boothInfo) boothSummary(); else updateSummary(total);
}

function applyLabelVisibility() {
  scene.traverse(o => {
    if (!o.isCSS2DObject) return;
    const isPart = o.element.classList.contains('lbl-part') || o.element.classList.contains('lbl-name');
    o.visible = isPart ? STATE.labels : true;
  });
}

// ---------------------------------------------------------------- ringkasan
function drumVolumeL() {
  const { bodyH, rAt } = drumProfile();
  return volumeUpTo(rAt, bodyH, 0.3);
}
function updateSummary(total) {
  const s = size(total);
  const one = buildCell('tmp', false);
  const oneSize = size(measure(one));
  disposeTree(one);
  const pr = drumProfile();
  const drumOuter = Math.max(2 * pr.rMax + (STATE.insulation ? 2 * P.insul : 0), P.mouthD + 2 * P.ringT + 1.6);
  const drumEars = Math.max(drumOuter, 2 * (pr.rAt(pr.bodyH * 0.8) + P.earW));
  const heightTop = P.drumH + Math.max(P.motorH, P.heaterUp + 0.8, 14);
  const massCell = 1.8 + P.workL * 1.03 + 1.5; // drum kosong + isi + sensor/motor/pemanas (estimasi)
  const vol = drumVolumeL();
  const rows = [];
  const add = (k, v, note = '') => rows.push(`<tr><td>${k}</td><td>${v}${note ? `<div class="note">${note}</div>` : ''}</td></tr>`);
  const layoutName = { depan: 'Meja demo, sel di depan meja', samping: 'Meja demo, sel di samping meja', transport: 'Dikemas untuk diangkut' }[STATE.layout];
  add('<b>Total setup</b>', `<b>${dimsText(s)}</b>`, `P × L × T, ${layoutName}. Luas lantai ${fmt((s.x * s.z) / 10000)} m²`);
  if (groupsForSummary.row) add(groupsForSummary.row.name, dimsText(size(measure(groupsForSummary.row))));
  add('1 sel lengkap', dimsText(oneSize), 'drum + motor + selang + jerigen + gelas ukur + kontroler');
  add('Drum saja', `Ø ${fmt(drumOuter)} × ${fmt(heightTop)} cm`, `Ø terluar badan/ring/isolasi; lebar dengan kuping ${fmt(drumEars)} cm. Tinggi sampai puncak selang/motor`);
  add('Volume geometri drum', `${fmt(vol)} L`, Math.abs(vol - 30) > 5 ? '<span class="warn">jauh dari 30 L: cek Ø dan tinggi drum</span>' : 'cocok dengan kelas 30 L');
  const nC = Math.min(3, Math.max(1, Math.round(P.cellCount)));
  add('Massa 1 sel terisi', `± ${fmt(massCell)} kg`, `isi ${fmt(P.workL)} L; ${nC} sel ± ${fmt(massCell * nC)} kg`);
  if (groupsForSummary.station) add('Stasiun timbang', dimsText(size(measure(groupsForSummary.station))), 'platform + 1 ember di atasnya + panel tombol');
  if (groupsForSummary.buckets) add(groupsForSummary.buckets.name, dimsText(size(measure(groupsForSummary.buckets))));
  if (groupsForSummary.table) add('Meja demo (acuan)', `${fmt(P.tableW)} × ${fmt(P.tableD)} × ${fmt(P.tableH)} cm`);
  document.getElementById('summary-title').textContent = 'Ukuran total';
  document.getElementById('summary-body').innerHTML = rows.join('');
}

// ---------------------------------------------------------------- UI
function buildPanel() {
  const host = document.getElementById('params');
  let sec = null;
  PARAMS.forEach(p => {
    if (p.sec) {
      sec = document.createElement('details');
      sec.open = p.sec.startsWith('Booth');
      sec.innerHTML = `<summary>${p.sec}</summary>`;
      host.appendChild(sec);
      return;
    }
    const row = document.createElement('label');
    row.className = 'prow';
    const tag = p.src.startsWith('estimasi') ? 'est' : p.src.startsWith('atur') ? 'set' : 'lst';
    row.innerHTML = `<span class="pl">${p.label}<span class="tag ${tag}">${p.src}</span></span>`;
    const inp = document.createElement('input');
    inp.type = 'number'; inp.value = p.v; inp.step = p.step; inp.min = 0;
    inp.addEventListener('input', () => {
      const v = parseFloat(String(inp.value).replace(',', '.'));
      if (!Number.isFinite(v)) return;
      P[p.k] = v;
      scheduleRebuild();
    });
    inp.dataset.key = p.k;
    row.appendChild(inp);
    sec.appendChild(row);
  });
  document.getElementById('reset').addEventListener('click', () => {
    PARAMS.forEach(p => { if (p.k) P[p.k] = p.v; });
    host.querySelectorAll('input').forEach(i => { i.value = P[i.dataset.key]; });
    rebuild();
  });
}
let rebuildTimer = null;
function scheduleRebuild() { clearTimeout(rebuildTimer); rebuildTimer = setTimeout(rebuild, 120); }

document.querySelectorAll('[data-layout]').forEach(b => b.addEventListener('click', () => {
  STATE.layout = b.dataset.layout;
  document.querySelectorAll('[data-layout]').forEach(x => x.classList.toggle('on', x === b));
  rebuild();
  frame('iso');
}));
document.querySelectorAll('[data-toggle]').forEach(cb => {
  cb.checked = STATE[cb.dataset.toggle];
  cb.addEventListener('change', () => {
    STATE[cb.dataset.toggle] = cb.checked;
    if (cb.dataset.toggle === 'ortho') setOrtho(cb.checked); else rebuild();
  });
});
document.querySelectorAll('[data-view]').forEach(b => b.addEventListener('click', () => frame(b.dataset.view)));
document.getElementById('shot').addEventListener('click', () => {
  renderer.render(scene, camera);
  const a = document.createElement('a');
  a.download = `digestra_3d_${STATE.layout}.png`;
  a.href = renderer.domElement.toDataURL('image/png');
  a.click();
});

const VIEW_DIRS = {
  iso: [0.75, 0.62, 1], depan: [0, 0, 1], belakang: [0, 0, -1],
  samping: [1, 0, 0], kiri: [-1, 0, 0], atas: [0, 1, 0.0001],
};
const FOV_TAN = Math.tan(THREE.MathUtils.degToRad(perspCam.fov / 2));
function frame(view) {
  const b = measure(root);
  if (human && STATE.human) b.union(measure(human));
  const c = b.getCenter(new THREE.Vector3());
  const r = size(b).length() * 0.5;
  // view 'fit' = pas layar dengan arah pandang sekarang
  const d = view === 'fit'
    ? camera.position.clone().sub(controls.target).normalize()
    : new THREE.Vector3(...(view === 'iso' && boothInfo ? [0.3, 0.5, 1] : VIEW_DIRS[view])).normalize();
  const dist = (r / FOV_TAN) * 1.05;
  camera.position.copy(c).addScaledVector(d, dist);
  controls.target.copy(c);
  if (camera.isOrthographicCamera) { camera.zoom = 1; setOrthoFrustum(dist); }
  camera.up.set(0, 1, 0);
  controls.update();
}
function setOrthoFrustum(dist) {
  // tinggi pandang ortografis = tinggi pandang perspektif pada jarak target
  const halfH = dist * FOV_TAN;
  const aspect = app.clientWidth / Math.max(app.clientHeight, 1);
  Object.assign(orthoCam, { left: -halfH * aspect, right: halfH * aspect, top: halfH, bottom: -halfH });
  orthoCam.updateProjectionMatrix();
}
function setOrtho(on) {
  const from = camera, to = on ? orthoCam : perspCam;
  if (from === to) return;
  const dist = from.position.distanceTo(controls.target);
  to.position.copy(from.position);
  to.quaternion.copy(from.quaternion);
  if (on) { orthoCam.zoom = 1; setOrthoFrustum(dist / Math.max(from.zoom, 1e-3)); }
  else {
    // jaga besar tampilan: jarak perspektif menyesuaikan zoom ortografis
    const d = (orthoCam.top / orthoCam.zoom) / FOV_TAN;
    const dir = from.position.clone().sub(controls.target).normalize();
    to.position.copy(controls.target).addScaledVector(dir, d);
  }
  camera = to;
  controls.object = camera;
  resize();
  controls.update();
}

function resize() {
  const w = app.clientWidth, h = app.clientHeight;
  renderer.setSize(w, h);
  labelRenderer.setSize(w, h);
  perspCam.aspect = w / h;
  if (camera.isOrthographicCamera) setOrthoFrustum(orthoCam.top / FOV_TAN);
  const shift = w > 900 && !document.body.classList.contains('bersih') ? Math.min(200, w * 0.14) : 0;
  [perspCam, orthoCam].forEach(cam => {
    if (shift) cam.setViewOffset(w, h, shift, 0, w, h); else cam.clearViewOffset();
    cam.updateProjectionMatrix();
  });
}
window.addEventListener('resize', resize);

// Klik dua kali: jadikan titik yang diklik sebagai pusat putar (kamera ikut bergeser)
const ray = new THREE.Raycaster();
renderer.domElement.addEventListener('dblclick', e => {
  const r = renderer.domElement.getBoundingClientRect();
  const ndc = new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(ndc, camera);
  const hits = ray.intersectObjects([root, ground], true);
  if (!hits.length) return;
  const delta = hits[0].point.clone().sub(controls.target);
  controls.target.add(delta);
  camera.position.add(delta);
  controls.update();
});
// Pintasan keyboard
window.addEventListener('keydown', e => {
  if (e.target.tagName === 'INPUT') return;
  const map = { '1': 'iso', '2': 'depan', '3': 'samping', '4': 'atas', '5': 'belakang', '6': 'kiri', f: 'fit', F: 'fit' };
  if (map[e.key]) frame(map[e.key]);
  if (e.key === 'o' || e.key === 'O') { const cb = document.querySelector('[data-toggle=ortho]'); cb.checked = !cb.checked; cb.dispatchEvent(new Event('change')); }
});

// Tautan langsung, mis. #layout=booth3&view=atas&bersih=1 (bersih = tanpa panel, untuk gambar)
const hash = new URLSearchParams(location.hash.slice(1));
const layoutBtn = document.querySelector(`[data-layout="${hash.get('layout')}"]`);
if (layoutBtn) {
  STATE.layout = layoutBtn.dataset.layout;
  document.querySelectorAll('[data-layout]').forEach(x => x.classList.toggle('on', x === layoutBtn));
}
if (hash.get('bersih')) document.body.classList.add('bersih');

buildPanel();
resize();
rebuild();
frame(VIEW_DIRS[hash.get('view')] ? hash.get('view') : 'iso');
renderer.setAnimationLoop(() => {
  controls.update();
  renderer.render(scene, camera);
  labelRenderer.render(scene, camera);
});
window.__digestra = { P, STATE, rebuild, frame, measure: () => size(measure(root)), cam: () => ({ type: camera.type, pos: camera.position.toArray().map(Math.round), target: controls.target.toArray().map(Math.round) }) };
