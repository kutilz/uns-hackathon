"""Timeline bersama untuk render 3D (Blender) dan overlay 2D (PIL). 30 fps."""
FPS = 30
N = 1800  # 60 detik
W, H = 1920, 1080

# ---- kamera: (frame, target xyz, azimuth, elevasi, jarak, shift_x) ----
CAM = [
    (0,    (2.1, 1.6, 0.7),   -80, 34, 9.2, -0.20),
    (140,  (2.1, 1.6, 0.7),   -64, 31, 8.0, -0.20),
    (190,  (0.85, 1.45, 0.55), -118, 27, 4.8, -0.17),   # 01 umpan
    (375,  (0.85, 1.45, 0.55), -104, 29, 4.6, -0.17),
    (425,  (2.0, 1.5, 0.65),  -80, 26, 4.6, 0.0),      # 02 reaktor
    (645,  (2.0, 1.5, 0.65),  -64, 30, 4.0, 0.0),
    (705,  (3.15, 2.0, 1.15), -38, 20, 4.5, 0.0),      # 03 gas
    (945,  (3.10, 2.2, 1.15), -24, 24, 4.7, 0.0),
    (1005, (1.45, 1.15, 0.9),  -108, 33, 4.9, -0.21),   # 04 AI
    (1285, (1.45, 1.15, 0.9),  -96, 35, 4.7, -0.21),
    (1335, (2.2, 1.7, 0.9),   -62, 32, 7.0, -0.19),    # 05 keselamatan
    (1555, (2.2, 1.7, 0.9),   -53, 32, 6.8, -0.19),
    (1605, (1.7, 1.0, 0.6),   -72, 28, 3.9, 0.0),      # 06 digestat
    (1690, (2.1, 1.6, 0.7),   -56, 34, 8.8, 0.0),
    (1800, (2.1, 1.6, 0.7),   -46, 36, 9.6, 0.0),
]

# ---- jendela aktif ----
FEED_ON = [(250, 1180), (1255, N)]
GAS_ON = [(660, N)]
GAS2_ON = [(790, N)]
DATA_ON = [(985, 1290)]
DIG_ON = [(1570, N)]
TOTE_FADE = (405, 440, 1290, 1325)  # mulai transparan, penuh, mulai pulih, opak
ACID = (1095, 1145, 1225, 1275)     # tint asam naik/turun
BAG = (660, 900)                    # kantong gas mengembang

TEAL = (0.05, 0.75, 0.62)
BLUE = (0.10, 0.50, 1.00)
AMBER = (1.00, 0.55, 0.08)
HILITE = [  # grup, warna, mulai, selesai
    ("Bak umpan dan pompa P-101", TEAL, 175, 385),
    ("Pengaduk M-101 dan sensor", TEAL, 520, 650),
    ("Jalur biogas", TEAL, 680, 950),
    ("Rak dan kantong gas TK-101", TEAL, 800, 950),
    ("Pengaduk M-101 dan sensor", BLUE, 985, 1285),
    ("Panel kontrol CP-101", BLUE, 1000, 1285),
    ("Panel kontrol CP-101", AMBER, 1340, 1550),
    ("Jalur biogas", AMBER, 1360, 1550),
    ("Bak digestat TK-102", TEAL, 1580, 1690),
]

# ---- callout 3D: id, titik xyz, judul, sub, mulai, selesai, (dx, dy) piksel ----
CALLOUTS = [
    ("tk100", (0.62, 1.40, 0.74), "Bak umpan TK-100", "Sisa kat. 1-3 + air pengencer", 195, 385, (-40, -150)),
    ("p101", (1.11, 1.44, 0.14), "Pompa umpan P-101", "Jalur interlock: berhenti bila pH < 6,5", 225, 385, (120, 90)),
    ("r101", (2.0, 0.99, 0.95), "Reaktor R-101", "Tote IBC 1.000 L, anaerob 35 °C", 445, 650, (-260, -170)),
    ("insul", (1.42, 1.30, 0.45), "Insulasi termal 50 mm", "Menjaga suhu mesofilik", 480, 650, (-330, 60)),
    ("m101", (2.0, 1.50, 1.50), "Pengaduk M-101", "DC 12 V", 520, 650, (150, -60)),
    ("trap", (3.0, 1.53, 0.55), "Penangkap kondensat", "Air dibuang lewat katup bawah", 690, 950, (-330, 90)),
    ("scrub", (3.30, 1.56, 1.20), "Scrubber H₂S", "PVC 4 inci, wol baja 1,5 m", 720, 950, (-380, -60)),
    ("meter", (3.55, 1.76, 2.00), "Meter gas FQ-101", "Volume biogas tercatat", 760, 842, (190, -50)),
    ("bag", (3.25, 2.60, 1.30), "Kantong gas TK-101", "Cadangan untuk jam masak", 800, 950, (150, -110)),
    ("kitchen", (2.45, 3.05, 1.10), "Ke kompor dapur SPPG", "Lewat pemutus api FFD-101", 850, 950, (-120, -170)),
    ("sensor", (2.34, 1.26, 1.26), "Sensor slurry & gas", "pH, suhu, tekanan, H₂S", 995, 1280, (-160, -170)),
    ("cp101", (0.93, 0.60, 1.30), "Kontroler CP-101", "ESP32 + Raspberry Pi (offline)", 1015, 1280, (150, 120)),
    ("tk102", (1.60, 0.37, 0.45), "Bak digestat TK-102", "Menjadi pupuk cair", 1580, 1690, (-300, 60)),
]

SECTIONS = [  # nomor, judul, mulai, selesai
    ("01", "Menu besok jadi resep umpan pagi ini", 160, 392),
    ("02", "Umpan dicerna tanpa oksigen pada 35 °C", 402, 652),
    ("03", "Biogas dimurnikan, disimpan, lalu ke kompor", 662, 955),
    ("04", "AI memberi peringatan dini sebelum digester gagal", 965, 1292),
    ("05", "Pengaman fisik bekerja tanpa AI", 1302, 1560),
    ("06", "Digestat menjadi pupuk cair", 1570, 1690),
]

CAPTIONS = [
    ("HRT ±70 hari  ·  OLR ±1,35 kg VS/m³·hari  ·  pemanas 300 W dengan termostat", 470, 650),
    ("Simulasi: ±0,97 m³ biogas/hari (P10-P90: 0,63-1,32)  ≈  0,42 kg LPG/hari", 730, 950),
    ("Sisa pangan tidak dibuang ke TPA; cairan sisa cerna kembali ke tanah", 1600, 1690),
]
