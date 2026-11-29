"""Animasi v2: fokus gerak 3D. blender -b --python render2.py -- <start> <end> [step] [samples] [scale%]"""
import bpy, sys, math, json, os, random
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
import story2 as S

argv = sys.argv[sys.argv.index("--") + 1:]
F0, F1 = int(argv[0]), int(argv[1])
STEP = int(argv[2]) if len(argv) > 2 else 1
SAMPLES = int(argv[3]) if len(argv) > 3 else 48
SCALE = int(argv[4]) if len(argv) > 4 else 100
OUT = os.path.join(DIR, "frames2")
os.makedirs(OUT, exist_ok=True)
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(DIR, "tote.glb"))
sc = bpy.context.scene
col = sc.collection

# ---------- render ----------
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = SAMPLES
try:
    sc.eevee.use_raytracing = True
except Exception:
    pass
sc.render.resolution_x, sc.render.resolution_y = S.W, S.H
sc.render.resolution_percentage = SCALE
sc.render.film_transparent = True
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "AgX"
sc.view_settings.exposure = -0.35
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass

w = bpy.data.worlds.new("w"); sc.world = w
bgn = w.node_tree.nodes["Background"]
bgn.inputs[0].default_value = (0.86, 0.90, 0.95, 1); bgn.inputs[1].default_value = 0.55
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); col.objects.link(sun)
sun.data.energy = 3.6; sun.data.angle = math.radians(6)
sun.rotation_euler = (math.radians(48), 0, math.radians(-35))
fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "AREA")); col.objects.link(fill)
fill.data.energy = 150; fill.data.size = 4; fill.location = (2.0, -2.5, 3.0)
fill.rotation_euler = (math.radians(55), 0, 0)

def bsdf(m): return m.node_tree.nodes.get("Principled BSDF")

def tune(name, **kw):
    m = bpy.data.materials.get(name)
    if not m: return
    for k, v in kw.items(): bsdf(m).inputs[k].default_value = v

tune("SS Kuningan", **{"Base Color": (0.55, 0.57, 0.60, 1)})
tune("SS Galvanis", **{"Base Color": (0.42, 0.44, 0.46, 1), "Metallic": 0.6, "Roughness": 0.42})
tune("SS HDPE", **{"Base Color": (0.86, 0.87, 0.86, 1)})
tune("SS Insulasi foil", **{"Base Color": (0.80, 0.82, 0.84, 1), "Metallic": 0.5, "Roughness": 0.35})
tune("SS Stainless", **{"Metallic": 0.85, "Roughness": 0.28})
tune("SS Kantong", **{"Base Color": (0.16, 0.17, 0.18, 1), "Roughness": 0.4})
tune("SS Layar", **{"Base Color": (0.05, 0.25, 0.30, 1), "Emission Color": (0.1, 0.9, 0.75, 1), "Emission Strength": 0.6})
tune("SS Beton", **{"Base Color": (0.80, 0.81, 0.80, 1)})

def ss(t): return t * t * (3 - 2 * t)
def ramp(f, a, b): return 0.0 if f <= a else 1.0 if f >= b else ss((f - a) / (b - a))
def lin(f, a, b): return 0.0 if f <= a else 1.0 if f >= b else (f - a) / (b - a)
def on(f, wins): return any(a <= f < b for a, b in wins)
def lerp(a, b, t): return a + (b - a) * t
def win4(f, q): return ramp(f, q[0], q[1]) * (1 - ramp(f, q[2], q[3]))

def bounce(t):  # easeOutBounce
    n, d = 7.5625, 2.75
    if t < 1 / d: return n * t * t
    if t < 2 / d: t -= 1.5 / d; return n * t * t + 0.75
    if t < 2.5 / d: t -= 2.25 / d; return n * t * t + 0.9375
    t -= 2.625 / d; return n * t * t + 0.984375

def back(t):  # easeOutBack
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

def mat(name, color, emis=0.0, alpha=1.0, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name); b = bsdf(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emis:
        b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = emis
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha; m.surface_render_method = "BLENDED"
    return m

def box(name, mn, mx, m):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object; o.name = name
    o.location = [(a + b) / 2 for a, b in zip(mn, mx)]; o.scale = [(b - a) for a, b in zip(mn, mx)]
    o.data.materials.append(m); return o

def cyl(name, r, h, loc, m, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=verts)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(m)
    bpy.ops.object.shade_smooth(); return o

def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); col.objects.link(e); e.location = loc; return e

def parent_keep(o, p):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); o.matrix_world = mw

# ---------- grup ----------
groups, tops = {}, {}
for o in bpy.data.objects:
    if o.type == "EMPTY" and o.parent and o.parent.name.endswith(":1"):
        groups[o.name] = [c for c in o.children_recursive if c.type == "MESH"]
    if o.type == "EMPTY" and o.name.endswith(":1"):
        tops[o.name] = o
bpy.context.view_layer.update()
top_mw = {n: o.matrix_world.copy() for n, o in tops.items()}
obj = bpy.data.objects

hl_mats = {}
for g in {h[0] for h in S.HILITE}:
    cache = {}
    for o in groups[g]:
        for slot in o.material_slots:
            m = slot.material
            if m is None: continue
            if m.name not in cache:
                c = m.copy(); c.name = f"{m.name}|{g}"; cache[m.name] = c
            slot.link = "OBJECT"; slot.material = cache[m.name]
    hl_mats[g] = [bsdf(c) for c in cache.values()]

def blended(names):
    out = []
    for n in names:
        for m in bpy.data.materials:
            if m.name == n or m.name.startswith(n + "|"):
                m.surface_render_method = "BLENDED"; out.append(bsdf(m))
    return out
tote_b = blended(["SS HDPE", "SS Insulasi foil"])
wall_b = blended(["SS Dinding", "SS Dinding bawah"])
buck_b = blended(["SS Bak digestat"])

# kantong gas: pivot dasar
bag = next(o for o in groups["Rak dan kantong gas TK-101"]
           if o.material_slots and o.material_slots[0].material and "Kantong" in o.material_slots[0].material.name)
piv = empty("bagpivot", (3.25, 2.60, 0.91))
parent_keep(bag, piv)
piv.parent = tops["Rak dan kantong gas TK-101:1"]; piv.matrix_parent_inverse = tops["Rak dan kantong gas TK-101:1"].matrix_world.inverted()

# tutup TK-100 & tuas katup
lid = [obj[n] for n in ("Body2.003", "Body3.003") if n in obj]
lid_mw = {o.name: o.matrix_world.copy() for o in lid}
def lever(name, pivot, axis):
    o = obj.get(name)
    return (o, o.matrix_world.copy(), Vector(pivot), axis) if o else None
LEV_FEED = lever("Body16.001", (1.265, 1.505, 0.70), "Y")
LEV_GAS = lever("Body9.003", (2.54, 1.62, 1.22), "Y")

# ---------- objek tambahan ----------
slurry_m = mat("slurry", (0.22, 0.12, 0.04), alpha=0.86, rough=0.25)
slurry = box("slurry", (1.50, 1.10, 0.17), (2.51, 1.91, 0.92), slurry_m); sl_b = bsdf(slurry_m)
heat_m = mat("heat", (1.0, 0.35, 0.05), emis=0.0)
heater = box("heater", (1.50, 1.10, 0.155), (2.51, 1.91, 0.17), heat_m); heat_b = bsdf(heat_m)

steel = bpy.data.materials["SS Stainless"]
mixer = empty("mixer", (2.0, 1.5, 0))
shaft = cyl("shaft", 0.014, 0.88, (2.0, 1.5, 0.78), steel, 16)
blades = [box(f"blade{z}", (1.86, 1.48, z - 0.03), (2.14, 1.52, z + 0.03), steel) for z in (0.42, 0.70)]
for o in [shaft] + blades:
    o.parent = mixer; o.location = o.location - Vector((2.0, 1.5, 0))

bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=12, ring_count=8)
sph = bpy.context.active_object.data; bpy.data.objects.remove(bpy.context.active_object)
bubble_m = mat("bubble", (1.0, 0.92, 0.6), emis=2.0); sph.materials.append(bubble_m)
bubbles = []
for i in range(45):
    o = bpy.data.objects.new(f"bub{i}", sph); col.objects.link(o)
    r = random.uniform(0.010, 0.022); o.scale = (r, r, r)
    bubbles.append((o, random.uniform(1.56, 2.45), random.uniform(1.16, 1.85), random.uniform(0.06, 0.14), random.random()))

# ember + sisa pangan
bucket_e = empty("bucket")
bk = bpy.data.materials.new("bucketm"); bsdf(bk).inputs["Base Color"].default_value = (0.95, 0.42, 0.08, 1)
bpy.ops.mesh.primitive_cone_add(radius1=0.12, radius2=0.155, depth=0.30, vertices=40, end_fill_type="NOTHING", location=(0, -0.15, -0.15))
bko = bpy.context.active_object; bko.data.materials.append(bk); bpy.ops.object.shade_smooth()
bko.modifiers.new("solid", "SOLIDIFY").thickness = 0.008
bko.parent = bucket_e
bpy.ops.mesh.primitive_circle_add(radius=0.12, vertices=40, fill_type="NGON", location=(0, -0.15, -0.30))
bbot = bpy.context.active_object; bbot.data.materials.append(bk); bbot.parent = bucket_e
bpy.ops.mesh.primitive_torus_add(major_radius=0.155, minor_radius=0.009, location=(0, -0.15, 0.0))
brim = bpy.context.active_object; brim.data.materials.append(bk); brim.parent = bucket_e
bpy.ops.mesh.primitive_circle_add(radius=0.13, vertices=40, fill_type="NGON", location=(0, -0.15, -0.07))
bfood = bpy.context.active_object; bfood.data.materials.append(mat("foodtop", (0.55, 0.40, 0.18), rough=0.8)); bfood.parent = bucket_e
bucket_parts = [bko, bbot, brim, bfood]
food_cols = [(0.95, 0.93, 0.85), (0.30, 0.60, 0.20), (0.62, 0.38, 0.18), (0.95, 0.50, 0.10)]
food_m = [mat(f"food{i}", c, rough=0.6) for i, c in enumerate(food_cols)]
bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=1)
ico = bpy.context.active_object.data; bpy.data.objects.remove(bpy.context.active_object); ico.materials.append(food_m[0])
chunks = []
pa, pb = S.BUCKET["pour"]
for i in range(70):
    o = bpy.data.objects.new(f"food{i}", ico); col.objects.link(o)
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = random.choice(food_m)
    r = random.uniform(0.018, 0.034); o.scale = (r * random.uniform(0.8, 1.3), r, r * random.uniform(0.7, 1.1))
    o.rotation_euler = [random.uniform(0, 6.28) for _ in range(3)]
    chunks.append((o, pa + (pb - pa - 12) * i / 70, Vector((random.uniform(-0.12, 0.12), random.uniform(0.25, 0.45), random.uniform(0.0, 0.2)))))

# dapur di balik dinding + kompor + api
beton = bpy.data.materials["SS Beton"]
box("kitchen_floor", (0.0, 3.31, -0.08), (4.15, 4.4, 0.0), beton)
counter_m = mat("counter", (0.78, 0.80, 0.82), rough=0.4)
box("counter", (1.95, 3.45, 0.0), (2.95, 4.05, 0.80), counter_m)
stove_m = mat("stove", (0.08, 0.08, 0.09), rough=0.3, metal=0.4)
box("stove", (2.22, 3.50, 0.80), (2.68, 3.86, 0.88), stove_m)
bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.012, location=(2.45, 3.68, 0.895))
burner = bpy.context.active_object; burner.data.materials.append(steel)
pipe_m = bpy.data.materials["SS Pipa gas"]
cu = bpy.data.curves.new("kpipe", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.02
sp = cu.splines.new("POLY"); pts = [(2.45, 3.15, 1.10), (2.45, 3.60, 1.10), (2.45, 3.60, 0.92)]
sp.points.add(len(pts) - 1)
for i, q in enumerate(pts): sp.points[i].co = (*q, 1)
kp = bpy.data.objects.new("kpipe", cu); col.objects.link(kp); cu.materials.append(pipe_m)
flame_m = mat("flame", (0.25, 0.55, 1.0), emis=6.0)
core_m = mat("flamecore", (0.9, 0.95, 1.0), emis=8.0)
flames = []
for i in range(10):
    a = i / 10 * 2 * math.pi
    bpy.ops.mesh.primitive_cone_add(radius1=0.016, radius2=0.0, depth=0.07, vertices=12,
                                    location=(2.45 + 0.07 * math.cos(a), 3.68 + 0.07 * math.sin(a), 0.93))
    o = bpy.context.active_object; o.data.materials.append(flame_m if i % 3 else core_m)
    flames.append((o, i))
flight = bpy.data.objects.new("flight", bpy.data.lights.new("flight", "POINT")); col.objects.link(flight)
flight.location = (2.45, 3.68, 1.0); flight.data.color = (0.5, 0.7, 1.0); flight.data.shadow_soft_size = 0.05

# HP asisten AI
phone = empty("phone", (0.30, 0.45, 1.45))
body_m = mat("phonebody", (0.06, 0.07, 0.09), rough=0.3, metal=0.3)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); pb_ = bpy.context.active_object
pb_.scale = (0.21, 0.42, 0.022); pb_.data.materials.append(body_m); pb_.parent = phone
bv = pb_.modifiers.new("bev", "BEVEL"); bv.width = 0.02; bv.segments = 4; bv.affect = "EDGES"
screens = {}
for key in ("ok", "alert"):
    m = bpy.data.materials.new(f"scr_{key}"); nt = m.node_tree; b = bsdf(m)
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(os.path.join(DIR, f"phone_{key}.png"))
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"]); nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.9; b.inputs["Roughness"].default_value = 0.2
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.0125)); pl = bpy.context.active_object
    pl.scale = (0.185, 0.38, 1); pl.data.materials.append(m); pl.parent = phone
    screens[key] = pl
phone_parts = [pb_] + list(screens.values())

# cincin penanda katup
ring_m = mat("ring", (1.0, 0.12, 0.08), emis=4.0)
def ring(loc, r=0.07):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.008, location=loc)
    o = bpy.context.active_object; o.data.materials.append(ring_m); return o
RING_FEED = ring((1.22, 1.51, 0.70)); RING_GAS = ring((2.50, 1.62, 1.24))

# digestat: cairan naik di TK-102 + tanaman
liq_m = mat("liquid", (0.20, 0.17, 0.06), rough=0.15)
liquid = cyl("liquid", 0.205, 1.0, (1.60, 0.60, 0.5), liq_m)
pot_m = mat("pot", (0.62, 0.30, 0.16), rough=0.7)
pot_e = empty("pot_e", (1.15, 0.35, 0.0))
for o_ in (cyl("pot", 0.09, 0.14, (1.15, 0.35, 0.07), pot_m), cyl("soil", 0.082, 0.01, (1.15, 0.35, 0.14), mat("soil", (0.18, 0.11, 0.06)))):
    o_.parent = pot_e; o_.location = o_.location - Vector((1.15, 0.35, 0.0))
pot_parts = list(pot_e.children)
leaf_m = mat("leaf", (0.20, 0.62, 0.22), emis=0.15, rough=0.5)
plant = empty("plant", (1.15, 0.35, 0.145))
st = cyl("stem", 0.008, 0.24, (1.15, 0.35, 0.145 + 0.12), leaf_m, 12); st.parent = plant; st.location = (0, 0, 0.12)
leaves = []
for i, (z, a) in enumerate([(0.10, 0.4), (0.15, 2.5), (0.20, 4.4), (0.24, 1.2)]):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=8)
    lf = bpy.context.active_object; lf.data.materials.append(leaf_m); bpy.ops.object.shade_smooth()
    lf.parent = plant; lf.location = (0.045 * math.cos(a), 0.045 * math.sin(a), z)
    lf.rotation_euler = (0.5, 0, a); leaves.append((lf, i))

# jajaran skala (Mini 30 L x3, Drum 220 L)
line_e = []
slab = box("slab2", (-1.95, 0.10, -0.08), (-0.20, 2.55, 0.0), beton)
drum_m = bpy.data.materials["SS Drum biru"]; blk = bpy.data.materials["SS Hitam"]
def drum(name, x, y, r, h):
    e = empty(name, (x, y, 0))
    b = cyl(name + "b", r, h, (x, y, h / 2), drum_m); b.parent = e; b.location = (0, 0, h / 2)
    t = cyl(name + "t", r * 1.02, 0.02, (x, y, h + 0.01), blk); t.parent = e; t.location = (0, 0, h + 0.01)
    return e
lineup = [(slab, 0)] + [(drum(f"mini{i}", -1.45 + 0.40 * i, 0.55, 0.155, 0.42), 1 + i) for i in range(3)] + \
         [(drum("drum220", -1.05, 1.80, 0.29, 0.88), 4)]
slab_scale = slab.scale.copy()

# ---------- jalur aliran ----------
class Path:
    def __init__(self, pts, color, speed, spacing, radius, emis=2.2, tube=0.0, color2=None, split=None):
        self.p = [Vector(p) for p in pts]
        self.seg = [(self.p[i + 1] - self.p[i]).length for i in range(len(self.p) - 1)]
        self.L = sum(self.seg); self.speed = speed; self.spacing = spacing
        self.m1 = mat("pulse", color, emis=emis)
        self.m2 = mat("pulse2", color2, emis=emis) if color2 else None
        self.split = sum(self.seg[:split]) if split else None
        self.objs = []
        for i in range(max(1, int(self.L / spacing))):
            o = bpy.data.objects.new("pulse", sph); col.objects.link(o)
            o.scale = (radius,) * 3; o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = self.m1
            self.objs.append(o)
        self.tube = None
        if tube:
            c = bpy.data.curves.new("tube", "CURVE"); c.dimensions = "3D"; c.bevel_depth = tube
            s_ = c.splines.new("POLY"); s_.points.add(len(self.p) - 1)
            for i, q in enumerate(self.p): s_.points[i].co = (*q, 1)
            self.tube = bpy.data.objects.new("tube", c); col.objects.link(self.tube)
            c.materials.append(mat("tube", color, emis=0.8))
    def at(self, s):
        for i, L in enumerate(self.seg):
            if s <= L: return self.p[i].lerp(self.p[i + 1], s / L if L else 0)
            s -= L
        return self.p[-1]
    def update(self, f, active, speed_k=1.0):
        if self.tube: self.tube.hide_render = not active
        off = (f / S.FPS * self.speed * speed_k) % self.spacing
        for i, o in enumerate(self.objs):
            o.hide_render = not active
            if active:
                s = off + i * self.spacing
                o.location = self.at(s)
                if self.m2: o.material_slots[0].material = self.m1 if s < self.split else self.m2

FEED = Path([(0.93, 1.51, 0.10), (1.22, 1.51, 0.10), (1.22, 1.51, 1.32), (1.60, 1.51, 1.33), (1.60, 1.51, 1.10)],
            (1.0, 0.38, 0.02), 0.28, 0.17, 0.032)
GAS = Path([(2.50, 1.62, 1.12), (2.50, 1.62, 1.45), (3.00, 1.62, 1.45), (3.00, 1.62, 0.80), (3.00, 1.62, 0.70),
            (3.20, 1.62, 0.70), (3.20, 1.62, 0.27), (3.30, 1.62, 0.27), (3.30, 1.62, 1.97), (3.31, 1.62, 2.06),
            (3.55, 1.62, 2.06), (3.55, 1.74, 2.06), (3.59, 1.83, 2.14), (3.59, 1.84, 2.22), (3.59, 2.59, 2.22),
            (3.59, 2.60, 1.25)], (1.0, 0.72, 0.05), 0.40, 0.17, 0.034, color2=(0.0, 0.85, 0.60), split=9)
GAS2 = Path([(2.66, 2.60, 1.10), (2.45, 2.61, 1.10), (2.45, 3.60, 1.10), (2.45, 3.60, 0.93)],
            (0.0, 0.85, 0.60), 0.40, 0.17, 0.034)
DIG = Path([(1.70, 1.07, 0.96), (1.70, 0.66, 0.96), (1.70, 0.64, 0.50)], (0.55, 0.70, 0.20), 0.22, 0.16, 0.030)
DATA = [Path(p, (0.05, 0.40, 1.0), 0.7, 0.14, 0.016, emis=3.0, tube=0.005) for p in [
    [(1.66, 1.26, 1.30), (1.66, 1.26, 1.62), (0.93, 0.73, 1.62), (0.93, 0.73, 1.42)],
    [(2.34, 1.26, 1.26), (2.34, 1.26, 1.62), (1.66, 1.26, 1.62)],
    [(2.34, 1.76, 1.30), (2.34, 1.76, 1.62), (2.34, 1.26, 1.62)],
    [(1.66, 1.42, 1.29), (1.66, 1.42, 1.62), (1.66, 1.26, 1.62)]]]
WIFI = Path([(0.93, 0.66, 1.45), (0.62, 0.55, 1.50), (0.34, 0.47, 1.45)], (0.2, 0.6, 1.0), 0.8, 0.07, 0.018, emis=4.0)

# ---------- kamera ----------
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); col.objects.link(cam); sc.camera = cam
cam.data.lens = 36; cam.data.clip_start = 0.05

def cam_at(f):
    K = S.CAM
    if f <= K[0][0]: k0 = k1 = K[0]; t = 0
    elif f >= K[-1][0]: k0 = k1 = K[-1]; t = 0
    else:
        i = max(j for j in range(len(K)) if K[j][0] <= f)
        k0, k1 = K[i], K[i + 1]; t = ss((f - k0[0]) / (k1[0] - k0[0]))
    tgt = Vector(k0[1]).lerp(Vector(k1[1]), t)
    az, el, d, sh = (lerp(k0[j], k1[j], t) for j in (2, 3, 4, 5))
    a, e = math.radians(az), math.radians(el)
    return tgt + Vector((d * math.cos(e) * math.cos(a), d * math.cos(e) * math.sin(a), d * math.sin(e))), tgt, sh

def place(o, mw0, offset=Vector(), rot=None, pivot=None):
    m = mw0
    if rot is not None: m = Matrix.Translation(pivot) @ rot @ Matrix.Translation(-pivot) @ m
    o.matrix_world = Matrix.Translation(offset) @ m

def apply(f):
    loc, tgt, sh = cam_at(f)
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); cam.data.shift_x = sh
    # perakitan
    for name, a, b in S.DROP:
        t = lin(f, a, b)
        dz = 2.4 * (1 - bounce(t)) if t < 1 else 0.0
        if f < a: dz = 40.0  # di luar layar sebelum jatuh
        tops[name].matrix_world = Matrix.Translation((0, 0, dz)) @ top_mw[name]
    # highlight
    for g, bl in hl_mats.items():
        strength, colr = 0.0, (0, 0, 0)
        for gg, c, a, b in S.HILITE:
            if gg != g: continue
            k = ramp(f, a, a + 12) * (1 - ramp(f, b - 12, b))
            if k > 0: strength, colr = 0.35 * k * (0.75 + 0.25 * math.sin((f - a) / S.FPS * 5)), c
        for b_ in bl:
            b_.inputs["Emission Color"].default_value = (*colr, 1); b_.inputs["Emission Strength"].default_value = strength
    # tutup TK-100
    lo = ramp(f, S.LID_OFF[0], S.LID_OFF[1]) * (1 - ramp(f, S.LID_OFF[2], S.LID_OFF[3]))
    if f >= 140:  # setelah perakitan; sebelum itu ikut grup yang jatuh
        for o in lid:
            place(o, lid_mw[o.name], rot=Matrix.Rotation(math.radians(-105) * lo, 4, "Y"), pivot=Vector((0.36, 1.50, 0.725)))
    # ember
    B = S.BUCKET
    vis_b = B["enter"][0] <= f < B["leave"][1]
    for o in bucket_parts: o.hide_render = not vis_b
    bfood.hide_render = not vis_b or f > S.BUCKET["pour"][0] + 25
    if vis_b:
        p_out, p_in = Vector((0.65, 0.40, 1.75)), Vector((0.65, 1.28, 1.30))
        k = ramp(f, *B["enter"]) * (1 - ramp(f, *B["leave"]))
        bucket_e.location = p_out.lerp(p_in, k)
        tilt = ramp(f, *B["tilt"]) * (1 - ramp(f, *B["untilt"]))
        bucket_e.rotation_euler = (-1.9 * tilt, 0, 0)
    lip = Vector((0.65, 1.30, 1.27))
    for o, t0, v in chunks:
        t = (f - t0) / S.FPS
        if t < 0: o.hide_render = True; continue
        p = lip + v * t + Vector((0, 0, -4.9 * t * t))
        o.hide_render = p.z < 0.62
        o.location = p
    # tote transparan, isi
    tr = win4(f, S.TOTE_FADE)
    for b_ in tote_b: b_.inputs["Alpha"].default_value = 1 - 0.88 * tr
    inside = tr > 0.05
    for o in (slurry, heater, shaft, *blades): o.hide_render = not inside
    ac = win4(f, S.ACID)
    sl_b.inputs["Base Color"].default_value = (*Vector((0.22, 0.12, 0.04)).lerp(Vector((0.60, 0.20, 0.03)), ac), 1)
    sl_b.inputs["Emission Color"].default_value = (0.9, 0.35, 0.05, 1); sl_b.inputs["Emission Strength"].default_value = 0.6 * ac
    hk = ramp(f, S.HEAT[0], S.HEAT[0] + 15) * (1 - ramp(f, S.HEAT[1] - 15, S.HEAT[1]))
    heat_b.inputs["Emission Color"].default_value = (1.0, 0.35, 0.05, 1)
    heat_b.inputs["Emission Strength"].default_value = hk * (3.0 + 1.2 * math.sin(f * 0.25))
    for o, x, y, v, ph in bubbles:
        o.hide_render = not inside
        o.location = (x + 0.01 * math.sin(f * 0.1 + ph * 9), y, 0.20 + ((f / S.FPS * v * (1 - 0.6 * ac) + ph * 0.7) % 0.70))
    mixer.rotation_euler = (0, 0, f * 0.09)
    # kantong gas
    over = win4(f, S.BAG_OVER)
    piv.scale = (1 + 0.06 * over, 1 + 0.06 * over, 0.45 + 0.55 * ramp(f, *S.BAG) + 0.22 * over)
    # dinding & api
    wf = max(win4(f, q) for q in S.WALL_FADE)
    for b_ in wall_b: b_.inputs["Alpha"].default_value = 1 - 0.85 * wf
    fl = on(f, S.FLAME)
    ign = max([ramp(f, a, a + 10) for a, b in S.FLAME if a <= f < b] or [0])
    for o, i in flames:
        o.hide_render = not fl
        o.scale = (1, 1, max(0.05, ign * (1 + 0.25 * math.sin(f * 0.9 + i * 1.7))))
    flight.data.energy = 25 * ign if fl else 0
    # HP
    pk = win4(f, S.PHONE)
    for o in phone_parts: o.hide_render = pk <= 0.01
    phone.location = (0.30, 0.45, 1.45 + 0.02 * math.sin(f * 0.08))
    sk = 0.2 + 0.8 * back(min(1, pk)) if pk < 1 else 1.0
    phone.scale = (sk, sk, sk)
    phone.rotation_euler = (loc - phone.location).to_track_quat("Z", "Y").to_euler()
    alert = 1132 <= f < 1240
    screens["ok"].hide_render = pk <= 0.01 or alert
    screens["alert"].hide_render = pk <= 0.01 or not alert
    # katup
    for L, q in ((LEV_FEED, S.FEED_VALVE), (LEV_GAS, S.GAS_VALVE)):
        if not L or f < 140: continue
        o, mw0, pv, ax = L
        place(o, mw0, rot=Matrix.Rotation(math.radians(90) * win4(f, q), 4, ax), pivot=pv)
    for rg, wn in ((RING_FEED, S.RED_FEED), (RING_GAS, S.RED_GAS)):
        rk = ramp(f, wn[0], wn[0] + 8) * (1 - ramp(f, wn[1] - 8, wn[1]))
        rg.hide_render = rk <= 0.01
        s_ = rk * (1 + 0.25 * math.sin(f * 0.5)); rg.scale = (s_, s_, s_)
    # TK-102 & tanaman
    for b_ in buck_b: b_.inputs["Alpha"].default_value = 1 - 0.7 * win4(f, S.BUCKET2_FADE)
    bf = win4(f, S.BUCKET2_FADE)
    liquid.hide_render = bf < 0.05
    pk2 = lin(f, S.PLANT[0] - 14, S.PLANT[0] + 4)
    for o_ in pot_parts: o_.hide_render = pk2 <= 0
    s2 = 0.001 if pk2 <= 0 else back(pk2); pot_e.scale = (s2, s2, s2)
    lv = 0.06 + 0.28 * ramp(f, *S.LEVEL)
    liquid.scale = (1, 1, lv); liquid.location = (1.60, 0.60, 0.012 + lv / 2)
    g = ramp(f, *S.PLANT)
    plant.scale = (max(0.001, min(1, g * 1.4)), max(0.001, min(1, g * 1.4)), max(0.001, g))
    for lf, i in leaves:
        k = lin(f, S.PLANT[0] + 20 + 8 * i, S.PLANT[0] + 38 + 8 * i)
        s_ = 0.001 if k <= 0 else back(k)
        lf.scale = (0.055 * s_, 0.022 * s_, 0.006 * s_ + 0.0001)
    # jajaran
    for o, i in lineup:
        k = lin(f, S.LINEUP[0] + 9 * i, S.LINEUP[0] + 9 * i + 20)
        s_ = 0.0001 if k <= 0 else back(k)
        if o is slab: o.scale = (slab_scale.x * s_, slab_scale.y * s_, slab_scale.z)
        else: o.scale = (s_, s_, s_)
        o.hide_render = k <= 0
    # aliran
    FEED.update(f, on(f, S.FEED_ON))
    GAS.update(f, on(f, S.GAS_ON), 1 - 0.5 * ac); GAS2.update(f, on(f, S.GAS2_ON), 1 - 0.5 * ac)
    DIG.update(f, on(f, S.DIG_ON))
    for p in DATA: p.update(f, on(f, S.DATA_ON))
    WIFI.update(f, on(f, S.WIFI_ON))

anchors = {}
for f in range(F0, F1 + 1, STEP):
    apply(f); bpy.context.view_layer.update(); sc.frame_current = f
    if "--anchors-only" not in argv:
        sc.render.filepath = os.path.join(OUT, f"{f:04d}.png"); bpy.ops.render.render(write_still=True)
    a = {}
    for cid, xyz, *_ in S.CALLOUTS:
        v = world_to_camera_view(sc, cam, Vector(xyz))
        a[cid] = (round(v.x * S.W, 1), round((1 - v.y) * S.H, 1), v.z > 0)
    anchors[f] = a
json.dump(anchors, open(os.path.join(DIR, f"anchors2_{F0}_{F1}_{STEP}.json"), "w"))
print("DONE", F0, F1)
