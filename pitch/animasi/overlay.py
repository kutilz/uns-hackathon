"""Komposit render 3D + overlay 2D (teks, callout, UI contoh). py -3.12 overlay.py [f1,f2,...]"""
import glob, json, math, os, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
import story as S

W, H, SS = S.W, S.H, 2
FR, OUT = os.path.join(DIR, "frames"), os.path.join(DIR, "comp")
os.makedirs(OUT, exist_ok=True)

NAVY, TEAL, SLATE, AMBER, RED, MINT, WHITE, GREEN = (
    (15, 23, 42), (13, 148, 136), (71, 85, 105), (217, 119, 6), (220, 38, 38), (204, 251, 241), (255, 255, 255), (5, 150, 105))
WA = (37, 211, 102)
BLUE = (0x23, 0x58, 0xA4)   # biru DIGESTRA
FD = "C:/Windows/Fonts/"
FONTS = {"r": "segoeui.ttf", "s": "seguisb.ttf", "b": "segoeuib.ttf"}
_fc = {}
# logo dari brand/make_logo.py (PNG di brand/png/, jalankan node brand/render_png.js dulu).
# Di PC (folder datar digestra_anim) PNG disalin ke subfolder brand/.
BRAND = next(p for p in (os.path.join(DIR, "brand"), os.path.join(DIR, "..", "..", "brand", "png"))
             if os.path.isdir(p))
LOCKUP, LOCKUP_W = "digestra-lockup-2000.png", "digestra-lockup-white-2000.png"
MARK, MARK_W = "digestra-mark-small-1024.png", "digestra-mark-small-white-1024.png"
_lc = {}

def logo_img(name, h):
    k = (name, h)
    if k not in _lc:
        im = Image.open(os.path.join(BRAND, name)).convert("RGBA")
        hh = int(h * SS)
        _lc[k] = im.resize((round(im.width * hh / im.height), hh), Image.LANCZOS)
    return _lc[k]

def font(wt, size):
    k = (wt, size)
    if k not in _fc:
        try: _fc[k] = ImageFont.truetype(FD + FONTS[wt], size * SS)
        except OSError: _fc[k] = ImageFont.truetype(FD + "segoeuib.ttf", size * SS)
    return _fc[k]

def ss(t): return t * t * (3 - 2 * t)
def ramp(f, a, b): return 0.0 if f <= a else 1.0 if f >= b else ss((f - a) / (b - a))
def vis(f, a, b, fi=10, fo=8): return ramp(f, a, a + fi) * (1 - ramp(f, b - fo, b))

def C(c, a): return (*c, max(0, min(255, int(255 * a))))
def mixw(c, t): return tuple(int(255 + (v - 255) * t) for v in c)

class Ctx:
    def __init__(self):
        self.img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img, "RGBA")
    def rr(self, x0, y0, x1, y1, r, fill, a, outline=None, ow=0):
        self.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], r * SS, fill=C(fill, a) if fill else None,
                                 outline=C(outline, a) if outline else None, width=ow * SS)
    def t(self, x, y, s, wt, size, col, a, anchor="la"):
        self.d.text((x * SS, y * SS), s, font=font(wt, size), fill=C(col, a), anchor=anchor)
    def tw(self, s, wt, size): return self.d.textlength(s, font=font(wt, size)) / SS
    def line(self, pts, col, a, w=3):
        self.d.line([(x * SS, y * SS) for x, y in pts], fill=C(col, a), width=int(w * SS), joint="curve")
    def logo(self, x, y, h, a, anchor="la", name=LOCKUP):
        """Tempel PNG logo setinggi h px; anchor seperti teks PIL (l/m/r + t/m/b)."""
        im = logo_img(name, h)
        if a < 1:
            im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
        w = im.width / SS
        ox = {"l": 0, "m": w / 2, "r": w}[anchor[0]]; oy = {"t": 0, "m": h / 2, "b": h}[anchor[1]]
        self.img.alpha_composite(im, (max(0, int((x - ox) * SS)), max(0, int((y - oy) * SS))))
    def circ(self, x, y, r, col, a):
        self.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=C(col, a))
    def shadow_card(self, x0, y0, x1, y1, a, r=16, fill=WHITE, fa=0.95):
        self.rr(x0 + 2, y0 + 6, x1 + 2, y1 + 8, r, NAVY, 0.08 * a)
        self.rr(x0, y0, x1, y1, r, fill, fa * a)

def bg():
    g = Image.new("RGBA", (W, H))
    top, bot = (241, 245, 249), (214, 223, 233)
    px = g.load()
    for y in range(H):
        t = y / H
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,)
        for x in range(W): px[x, y] = c
    return g

ANCH = {}
def load_anchors():
    for p in glob.glob(os.path.join(DIR, "anchors_*.json")):
        for k, v in json.load(open(p)).items(): ANCH[int(k)] = v

# ---------------- elemen ----------------
def section(c, f):
    for num, title, a, b in S.SECTIONS:
        k = vis(f, a, b, 12, 10)
        if k <= 0: continue
        dy = (1 - ss(min(1, (f - a) / 12))) * -14
        w = c.tw(title, "s", 30) + 110
        c.shadow_card(48, 40 + dy, 48 + w, 112 + dy, k, r=18)
        c.circ(88, 76 + dy, 24, TEAL, k)
        c.t(88, 77 + dy, num, "b", 22, WHITE, k, "mm")
        c.t(126, 76 + dy, title, "s", 30, NAVY, k, "lm")

def brand(c, f):
    k = 1 - ramp(f, 1688, 1705)
    if k <= 0: return
    c.logo(W - 56, 64, 52, 0.9 * k, "rm")
    c.t(56, H - 34, "Visualisasi rancangan pilot. Angka produksi biogas adalah hasil simulasi; tampilan aplikasi adalah contoh.",
        "r", 17, SLATE, 0.9 * k, "lm")

def callouts(c, f):
    an = ANCH.get(f)
    if not an: return
    for cid, _, title, sub, a, b, (dx, dy) in S.CALLOUTS:
        k = vis(f, a, b, 14, 10)
        if k <= 0 or not an[cid][2]: continue
        ax, ay = an[cid][0], an[cid][1]
        g = ss(min(1, (f - a) / 10))
        lx, ly = ax + dx * g, ay + dy * g
        c.line([(ax, ay), (lx, ly)], TEAL, k, 3)
        c.circ(ax, ay, 11, WHITE, k); c.circ(ax, ay, 7, TEAL, k)
        kb = k * ramp(f, a + 6, a + 16)
        if kb <= 0: continue
        tw = max(c.tw(title, "s", 23), c.tw(sub, "r", 18)) + 30
        x0 = lx - tw if dx < 0 else lx
        y0 = ly - 34
        c.shadow_card(x0, y0, x0 + tw, y0 + 68, kb, r=12)
        c.rr(x0, y0, x0 + 5, y0 + 68, 2, TEAL, kb)
        c.t(x0 + 16, y0 + 20, title, "s", 23, NAVY, kb, "lm")
        c.t(x0 + 16, y0 + 48, sub, "r", 18, SLATE, kb, "lm")

def captions(c, f):
    for s_, a, b in S.CAPTIONS:
        k = vis(f, a, b, 12, 10)
        if k <= 0: continue
        w = c.tw(s_, "s", 24) + 60
        x0 = (W - w) / 2
        c.rr(x0, H - 132, x0 + w, H - 78, 27, NAVY, 0.88 * k)
        c.t(W / 2, H - 105, s_, "s", 24, WHITE, k, "mm")

def title(c, f):
    k = 1 - ramp(f, 132, 156)
    if k <= 0: return
    k *= ramp(f, 0, 14)
    x, y = 96, 330
    chip = "RANCANGAN PILOT  \u00b7  SPPG CIBABAT 3, CIMAHI"
    cw = c.tw(chip, "s", 19) + 36
    c.rr(x, y, x + cw, y + 40, 20, TEAL, k)
    c.t(x + 18, y + 20, chip, "s", 19, WHITE, k, "lm")
    c.logo(x - 4, y + 44, 180, k, "lt")
    c.t(x, y + 230, "Digester anaerob cerdas berbasis IoT dan AI", "s", 36, NAVY, k, "lt")
    c.t(x, y + 280, "untuk sisa pangan dapur Makan Bergizi Gratis", "r", 32, SLATE, k, "lt")

def wa_card(c, x, y, w, k, lines, when="06.30", foot=None):
    h = 78 + 36 * len(lines) + (40 if foot else 0)
    c.shadow_card(x, y, x + w, y + h, k, r=16)
    c.circ(x + 34, y + 36, 18, BLUE, k); c.logo(x + 34, y + 36, 26, k, "mm", MARK_W)
    c.t(x + 64, y + 36, "Asisten DIGESTRA", "b", 22, NAVY, k, "lm")
    c.t(x + w - 22, y + 36, f"WhatsApp \u00b7 {when}", "r", 17, SLATE, k, "rm")
    c.rr(x + 18, y + 64, x + w - 18, y + 64 + 36 * len(lines) + 4, 12, (220, 248, 230), k)
    for i, (s_, wt) in enumerate(lines):
        c.t(x + 34, y + 84 + 36 * i, s_, wt, 21, NAVY, k, "lm")
    if foot: c.t(x + 22, y + h - 24, foot, "r", 16, SLATE, k, "lm")
    return h

def scene_b(c, f):
    end = 392
    x, w = 56, 600
    k1 = vis(f, 178, end, 12, 10)
    if k1 > 0:
        y = 150
        c.shadow_card(x, y, x + w, y + 126, k1)
        c.t(x + 24, y + 30, "MENU BESOK (H-1)", "s", 18, TEAL, k1, "lm")
        c.t(x + 24, y + 68, "Nasi, ayam goreng, sayur sop, pisang", "s", 27, NAVY, k1, "lm")
        c.t(x + 24, y + 102, "Diambil dari rencana menu SPPG sebelum dimasak", "r", 18, SLATE, k1, "lm")
    k2 = vis(f, 214, end, 12, 10)
    if k2 > 0:
        y = 296
        c.shadow_card(x, y, x + w, y + 170, k2)
        c.t(x + 24, y + 30, "PREDIKSI SISA BESOK  \u00b7  AI", "s", 18, TEAL, k2, "lm")
        x0, x1, yb = x + 40, x + w - 40, y + 86
        lo, hi = 5.0, 11.0
        X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)
        c.rr(x0, yb - 6, x1, yb + 6, 6, (226, 232, 240), k2)
        g = ramp(f, 222, 246)
        c.rr(X(6.9), yb - 12, X(6.9) + (X(9.2) - X(6.9)) * g, yb + 12, 10, mixw(TEAL, 0.35), k2)
        if g > 0.9:
            c.rr(X(8.0) - 4, yb - 20, X(8.0) + 4, yb + 20, 3, TEAL, k2)
        for v, lab in ((6.9, "P10  6,9 kg"), (8.0, "P50  8,0 kg"), (9.2, "P90  9,2 kg")):
            c.t(X(v), yb + 40, lab, "s" if v == 8.0 else "r", 19, NAVY if v == 8.0 else SLATE, k2 * g, "mm")
        c.t(x + 24, y + 150, "Model kuantil dari riwayat menu dan data timbangan", "r", 17, SLATE, k2, "lm")
    k3 = vis(f, 262, end, 12, 10)
    if k3 > 0:
        wa_card(c, x, 486, w, k3, [("Resep umpan hari ini (contoh)", "s"),
                                    ("\u2022  Digester: 8,3 kg, kategori 1-3", "r"),
                                    ("\u2022  Air pengencer: 14 L ke TK-100", "r"),
                                    ("\u2022  Komposter: 1,4 kg sisa berserat", "r")],
                foot="Angka dari optimasi resep; LLM lokal hanya menulis pesannya.")

GAS_D = [0.97, 0.99, 0.95, 1.01, 0.98, 0.96, 0.98, 0.94, 0.90, 0.83, 0.76, 0.80, 0.88, 0.95]
PH_D = [7.20, 7.20, 7.15, 7.20, 7.10, 7.10, 7.05, 6.98, 6.90, 6.82, 6.78, 6.80, 6.92, 7.02]

def scene_e(c, f):
    end = 1292
    k = vis(f, 1000, end, 12, 10)
    if k <= 0: return
    x, y, w, h = 56, 150, 720, 450
    c.shadow_card(x, y, x + w, y + h, k)
    c.t(x + 24, y + 30, "DASBOR R-101  \u00b7  14 HARI (CONTOH SIMULASI)", "s", 18, TEAL, k, "lm")
    if f < 1150: rev = 10 * min(1, max(0, (f - 1012) / 138))
    elif f < 1215: rev = 10
    else: rev = 10 + 3 * min(1, (f - 1215) / 50)
    gx0, gx1 = x + 70, x + w - 30
    X = lambda i: gx0 + i / 13 * (gx1 - gx0)
    # grafik gas
    gy0, gy1, lo, hi = y + 70, y + 240, 0.65, 1.12
    Y = lambda v: gy1 - (v - lo) / (hi - lo) * (gy1 - gy0)
    c.t(x + 24, gy0 - 6, "Biogas (m\u00b3/hari)", "s", 17, NAVY, k, "lm")
    band = [(X(i), Y(0.97 + 0.09)) for i in range(14)] + [(X(i), Y(0.97 - 0.09)) for i in range(13, -1, -1)]
    c.d.polygon([(px * SS, py * SS) for px, py in band], fill=C(mixw(TEAL, 0.16), k))
    c.line([(X(i), Y(0.97)) for i in range(14)], TEAL, 0.6 * k, 2)
    c.t(gx1, Y(1.06) - 12, "pita prediksi P10-P90", "r", 15, TEAL, k, "rm")
    def series(data, Yf, col):
        n = int(rev)
        pts = [(X(i), Yf(data[i])) for i in range(n + 1)]
        if rev < 13 and n < 13:
            fr = rev - n
            pts.append((X(n + fr), Yf(data[n] + (data[n + 1] - data[n]) * fr)))
        if len(pts) > 1: c.line(pts, col, k, 4)
        for px, py in pts[:n + 1]: c.circ(px, py, 5, col, k)
    series(GAS_D, Y, NAVY)
    # grafik pH
    py0, py1, plo, phi = y + 280, y + 410, 6.4, 7.35
    P = lambda v: py1 - (v - plo) / (phi - plo) * (py1 - py0)
    c.t(x + 24, py0 - 8, "pH slurry", "s", 17, NAVY, k, "lm")
    for xx in range(int(gx0), int(gx1), 18):
        c.line([(xx, P(6.5)), (xx + 9, P(6.5))], RED, 0.8 * k, 2)
    c.t(gx1, P(6.5) + 14, "batas pH 6,5", "r", 15, RED, k, "rm")
    series(PH_D, P, AMBER)
    if f >= 1150:
        ka = k * ramp(f, 1150, 1160)
        c.rr(X(9.6), Y(0.97 + 0.1), X(10.4), py1, 8, mixw(RED, 0.12), ka)
    if f >= 1222:
        kr = k * ramp(f, 1222, 1236)
        c.t(X(11.3), Y(0.685), "umpan ditahan, gas pulih", "s", 16, GREEN, kr, "mm")
    # alert
    ka = vis(f, 1150, end, 10, 10)
    if ka > 0:
        ay = y + h + 18
        c.shadow_card(x, ay, x + w, ay + 96, ka, r=14)
        c.rr(x, ay, x + 8, ay + 96, 3, AMBER, ka)
        c.t(x + 26, ay + 30, "Peringatan dini: risiko pengasaman naik", "b", 23, NAVY, ka, "lm")
        c.t(x + 26, ay + 66, "Gas di bawah pita prediksi dan pH turun 48 jam. pH masih 6,8.", "r", 19, SLATE, ka, "lm")
    kw = vis(f, 1172, end, 10, 10)
    if kw > 0:
        wa_card(c, x, y + h + 130, w, kw, [("\u2022  Tahan sisa berminyak hari ini", "s"),
                                            ("\u2022  Kurangi umpan, tambah NaHCO\u2083", "r"),
                                            ("Alasan: pH turun dalam 48 jam terakhir.", "r")], when="11.05")

ROWS = [("I-1", "Tekanan > 1,8 kPa", "Water seal 18 cm melepas gas ke cerobong, tanpa listrik"),
        ("I-2", "H\u2082S tembus atau bocor", "Sensor AT-102/AT-104 langsung menutup katup NC XV-101/102"),
        ("I-3", "Suhu lewat batas atau pH < 6,5", "Termostat TSH-101 memutus pemanas, pompa P-101 berhenti"),
        ("I-4", "Listrik padam atau api mati", "Solenoid NC terkunci, pemutus api FFD-101 menutup gas")]

def scene_f(c, f):
    end = 1560
    k = vis(f, 1312, end, 12, 10)
    if k <= 0: return
    x, y, w = 56, 150, 790
    h = 140 + 104 * 4 + 20
    c.shadow_card(x, y, x + w, y + h, k)
    c.t(x + 28, y + 44, "Keselamatan tidak bergantung pada AI", "b", 32, NAVY, k, "lm")
    c.t(x + 28, y + 88, "Jalur pengaman deterministik, terpisah dari AI dan Raspberry Pi", "r", 20, SLATE, k, "lm")
    for i, (tag, cond, act) in enumerate(ROWS):
        kr = k * ramp(f, 1335 + 28 * i, 1350 + 28 * i)
        if kr <= 0: continue
        ry = y + 130 + 104 * i
        c.rr(x + 24, ry, x + w - 24, ry + 90, 12, (248, 250, 252), kr, outline=(226, 232, 240), ow=1)
        c.rr(x + 42, ry + 24, x + 102, ry + 66, 10, AMBER, kr)
        c.t(x + 72, ry + 45, tag, "b", 20, WHITE, kr, "mm")
        c.t(x + 124, ry + 30, cond, "s", 22, NAVY, kr, "lm")
        c.t(x + 124, ry + 62, act, "r", 19, SLATE, kr, "lm")
    kf = vis(f, 1460, end, 12, 10)
    if kf > 0:
        fy = y + h + 18
        s_ = "AI hanya memberi rekomendasi ke petugas."
        c.rr(x, fy, x + w, fy + 64, 14, TEAL, kf)
        c.t(x + w / 2, fy + 32, s_, "s", 24, WHITE, kf, "mm")

TILES = [("Mini 30 L", "3 sel uji, sisa pangan asli", "Hackathon, Des 2026"),
         ("Drum 220 L", "Rumah warga \u00b11 km", "Tanpa listrik pemanas"),
         ("Tote 1.000 L", "Pilot SPPG Cibabat 3", "Setelah lolos uji keselamatan")]

def end_card(c, f):
    k = ramp(f, 1690, 1712)
    if k <= 0: return
    k1 = ramp(f, 1702, 1716)
    c.logo(W / 2, 318, 150, k1, "mm", LOCKUP_W)
    c.t(W / 2, 430, "Satu kontroler ESP32, tiga skala reaktor", "s", 32, MINT, k1, "mm")
    tw, gap = 440, 40
    x0 = (W - (3 * tw + 2 * gap)) / 2
    for i, (a, b, cc) in enumerate(TILES):
        kt = ramp(f, 1712 + 10 * i, 1726 + 10 * i)
        tx = x0 + i * (tw + gap); ty = 500 + (1 - kt) * 20
        c.rr(tx, ty, tx + tw, ty + 200, 18, (255, 255, 255), 0.06 * kt, outline=TEAL, ow=2)
        c.t(tx + tw / 2, ty + 58, a, "b", 42, WHITE, kt, "mm")
        c.t(tx + tw / 2, ty + 116, b, "r", 23, (203, 213, 225), kt, "mm")
        c.t(tx + tw / 2, ty + 156, cc, "s", 21, (94, 234, 212), kt, "mm")
    kb = ramp(f, 1745, 1760)
    c.t(W / 2, 800, "Sisa pangan SPPG \u2192 biogas, pupuk cair, dan laporan Perban BGN No. 1/2026 otomatis",
        "s", 25, MINT, kb, "mm")

BG = None
def compose(f):
    global BG
    if BG is None: BG = bg()
    p = os.path.join(FR, f"{f:04d}.png")
    fr = BG.copy()
    if os.path.exists(p):
        r = Image.open(p).convert("RGBA")
        if r.size != (W, H): r = r.resize((W, H), Image.LANCZOS)
        fr.alpha_composite(r)
    kd = ramp(f, 1690, 1712)
    if kd > 0:
        fr.alpha_composite(Image.new("RGBA", (W, H), C(NAVY, 0.90 * kd)))
    c = Ctx()
    title(c, f); section(c, f); callouts(c, f); captions(c, f)
    scene_b(c, f); scene_e(c, f); scene_f(c, f); brand(c, f); end_card(c, f)
    fr.alpha_composite(c.img.resize((W, H), Image.LANCZOS))
    fr.convert("RGB").save(os.path.join(OUT, f"{f:04d}.png"))
    return f

if __name__ == "__main__":
    load_anchors()
    frames = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else list(range(S.N))
    with Pool(16, initializer=load_anchors) as pool:
        for i, _ in enumerate(pool.imap_unordered(compose, frames, chunksize=4)):
            if i % 200 == 0: print("comp", i, flush=True)
    print("COMP DONE", len(frames))
