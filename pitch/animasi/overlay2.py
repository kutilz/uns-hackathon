"""Overlay v2: hanya label nama pendek + judul. py -3.12 overlay2.py [f1,f2,...]"""
import glob, json, os, sys
from multiprocessing import Pool
from PIL import Image

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
import story2 as S
from overlay import Ctx, ramp, vis, ss, bg, NAVY, TEAL, SLATE, WHITE

W, H = S.W, S.H
FR, OUT = os.path.join(DIR, "frames2"), os.path.join(DIR, "comp2")
os.makedirs(OUT, exist_ok=True)
ANCH = {}

def load_anchors():
    for p in glob.glob(os.path.join(DIR, "anchors2_*.json")):
        for k, v in json.load(open(p)).items(): ANCH[int(k)] = v

def labels(c, f):
    an = ANCH.get(f)
    if not an: return
    for cid, _, text, a, b, (dx, dy) in S.CALLOUTS:
        k = vis(f, a, b, 12, 10)
        if k <= 0 or not an[cid][2]: continue
        ax, ay = an[cid][0], an[cid][1]
        g = ss(min(1, (f - a) / 10))
        lx, ly = ax + dx * g, ay + dy * g
        c.line([(ax, ay), (lx, ly)], WHITE, 0.9 * k, 5)
        c.line([(ax, ay), (lx, ly)], TEAL, k, 3)
        c.circ(ax, ay, 10, WHITE, k); c.circ(ax, ay, 6, TEAL, k)
        kb = k * ramp(f, a + 6, a + 15)
        if kb <= 0: continue
        tw = c.tw(text, "s", 26) + 36
        x0 = lx - tw if dx < 0 else lx
        c.shadow_card(x0, ly - 24, x0 + tw, ly + 24, kb, r=24)
        c.t(x0 + tw / 2, ly, text, "s", 26, NAVY, kb, "mm")

def title(c, f):
    a, b = S.TITLE[0]
    k = vis(f, a, b, 14, 14)
    if k > 0:
        dy = (1 - ss(min(1, (f - a) / 14))) * 16
        c.t(80, 860 + dy, "DIGESTRA", "b", 96, NAVY, k, "ls")
        c.t(84, 910 + dy, "Digester anaerob cerdas untuk sisa pangan SPPG", "s", 30, SLATE, k, "ls")
    a, b = S.TITLE[1]
    k = ramp(f, a, a + 16)
    if k > 0:
        c.t(80, 150, "DIGESTRA", "b", 88, NAVY, k, "ls")
        c.t(84, 196, "Satu kontroler, tiga skala reaktor", "s", 30, SLATE, k, "ls")
    c.t(56, H - 34, "Visualisasi rancangan", "r", 16, SLATE, 0.8, "lm")

BG = None
def compose(f):
    global BG
    if BG is None: BG = bg()
    fr = BG.copy()
    p = os.path.join(FR, f"{f:04d}.png")
    if os.path.exists(p):
        r = Image.open(p).convert("RGBA")
        if r.size != (W, H): r = r.resize((W, H), Image.LANCZOS)
        fr.alpha_composite(r)
    c = Ctx(); labels(c, f); title(c, f)
    fr.alpha_composite(c.img.resize((W, H), Image.LANCZOS))
    fr.convert("RGB").save(os.path.join(OUT, f"{f:04d}.png"))
    return f

if __name__ == "__main__":
    load_anchors()
    frames = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else list(range(S.N))
    with Pool(16, initializer=load_anchors) as pool:
        for i, _ in enumerate(pool.imap_unordered(compose, frames, chunksize=4)):
            if i % 300 == 0: print("comp", i, flush=True)
    print("COMP DONE", len(frames))
