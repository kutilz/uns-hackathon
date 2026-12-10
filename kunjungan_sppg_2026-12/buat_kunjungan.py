"""Buat LOI SPPG Cibabat 3 + lembar wawancara kunjungan (masing-masing 1 halaman A4)."""
import sys
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

OUT = sys.argv[1]
KOTAK = "☐"


def setup(doc, size=11):
    s = doc.sections[0]
    s.page_height, s.page_width = Cm(29.7), Cm(21.0)
    s.top_margin = s.bottom_margin = Cm(1.8)
    s.left_margin = s.right_margin = Cm(2.2)
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    st.font.size = Pt(size)
    st.paragraph_format.space_after = Pt(3)
    st.paragraph_format.line_spacing = 1.08


def p(doc, text="", bold=False, size=None, align=None, after=None, before=None, italic=False):
    par = doc.add_paragraph()
    if text:
        r = par.add_run(text)
        r.bold, r.italic = bold, italic
        if size:
            r.font.size = Pt(size)
    if align:
        par.alignment = align
    if after is not None:
        par.paragraph_format.space_after = Pt(after)
    if before is not None:
        par.paragraph_format.space_before = Pt(before)
    return par


def borders(table):
    tbl = table._tbl
    pr = tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:color"), "808080")
        b.append(e)
    pr.append(b)


def cell(c, text, bold=False, size=None):
    c.text = ""
    par = c.paragraphs[0]
    par.paragraph_format.space_after = Pt(0)
    r = par.add_run(text)
    r.bold = bold
    if size:
        r.font.size = Pt(size)


doc = Document()
setup(doc, 11)

# ---------------- Halaman 1: Surat pernyataan dukungan ----------------
p(doc, "SURAT PERNYATAAN DUKUNGAN MITRA", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
p(doc, "Pengembangan Purwarupa DIGESTRA, UNS Innovation Hackathon 2026", align=WD_ALIGN_PARAGRAPH.CENTER, after=12)

p(doc, "Yang bertanda tangan di bawah ini:", after=4)
t = doc.add_table(rows=4, cols=3)
rows = [
    ("Nama", "...................................................................................."),
    ("Jabatan", "Kepala SPPG Unit Kota Cimahi, Cimahi Utara (Cibabat 3)"),
    ("Alamat", "Jl. Sentral No. 117 RT 001 RW 005, Kel. Cibabat, Kec. Cimahi Utara, Kota Cimahi"),
    ("No. HP", "...................................................................................."),
]
for i, (a, b) in enumerate(rows):
    cell(t.cell(i, 0), a)
    cell(t.cell(i, 1), ":")
    cell(t.cell(i, 2), b)
for r in t.rows:
    r.cells[0].width, r.cells[1].width, r.cells[2].width = Cm(2.6), Cm(0.5), Cm(13.4)

p(doc,
  "menyatakan bahwa SPPG Cibabat 3 mendukung pengembangan DIGESTRA, yaitu sistem pencatatan sisa pangan per "
  "kategori dan pengolahan sisa pangan menjadi biogas dengan peringatan dini, oleh Tim DIGESTRA (Universitas "
  "Pendidikan Indonesia; ketua tim Ayu Laksmi Padmadewi, S.T., M.T.) dalam UNS Innovation Hackathon 2026.",
  before=8, after=6).alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

p(doc, "Dukungan kami berupa (beri tanda ✓ pada butir yang disetujui):", after=4)
butir = [
    "Tim telah berkunjung dan berdiskusi dengan pengelola SPPG Cibabat 3 pada 18 Agustus 2026, "
    "20 September 2026, dan ........ Desember 2026.",
    "Kami mengizinkan tim mengambil sampel sisa pangan untuk pengujian tangki biogas skala kecil.",
    "Kami bersedia berbagi data berat sisa pangan harian dan rencana menu untuk keperluan pengembangan.",
    "Kami bersedia menjadi lokasi uji coba stasiun timbang-pilah sisa pangan pada tahap pengembangan "
    "lanjutan (Januari sampai Mei 2027).",
    "Pengolahan sisa pangan (tangki biogas) ditempatkan di luar area dapur SPPG.",
]
for b in butir:
    par = p(doc, f"{KOTAK}  {b}", after=3)
    par.paragraph_format.left_indent = Cm(0.9)
    par.paragraph_format.first_line_indent = Cm(-0.6)

p(doc, "Kendala pengelolaan sisa pangan yang paling ingin kami selesaikan:", before=8, after=2)
for _ in range(3):
    p(doc, "." * 150, after=2, size=9)

p(doc,
  "Surat ini merupakan pernyataan minat dan dukungan. Surat ini tidak menimbulkan kewajiban pembiayaan bagi "
  "SPPG Cibabat 3 dan tidak mengikat secara hukum.",
  before=8, italic=True, size=10).alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

sig = doc.add_table(rows=1, cols=2)
left, right = sig.cell(0, 0), sig.cell(0, 1)
left.width, right.width = Cm(8.3), Cm(8.3)
cell(left, "")
cell(right, "Cimahi, ........ Desember 2026")
right.add_paragraph("Kepala SPPG Cibabat 3")
for _ in range(4):
    right.add_paragraph("")
right.add_paragraph("(cap SPPG, bila ada)").runs[0].font.size = Pt(9)
right.add_paragraph("(.......................................................)")
for par in right.paragraphs:
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(0)
sig.alignment = WD_TABLE_ALIGNMENT.CENTER
doc.paragraphs[-1].paragraph_format.space_before = Pt(10)

# ---------------- Halaman 2: Lembar wawancara ----------------
br = doc.add_paragraph()
br.add_run().add_break(WD_BREAK.PAGE)
br.paragraph_format.space_after = Pt(0)

p(doc, "LEMBAR KUNJUNGAN SPPG CIBABAT 3  (pegangan tim, tidak diserahkan)", bold=True, size=12, after=0)
p(doc, "Tanggal: ........ Des 2026    Jam: ........    Tim: ..................................    "
       "Narasumber: ..................................", size=9.5, after=2)
p(doc, "Buka dengan ngobrol dan tanya kendala beliau dulu, jangan langsung jualan (saran Pak Ben). "
       "Minta izin sebelum merekam, memotret, dan mengutip.", italic=True, size=9.5, after=4)

def h(text):
    p(doc, text, bold=True, size=10.5, before=4, after=2)

h("A. Timbang hari ini (sisa setelah ompreng kembali)")
tt = doc.add_table(rows=2, cols=7)
borders(tt)
heads = ["", "Karbohidrat (nasi)", "Protein (lauk)", "Sayur", "Buah", "Non-pangan", "Total"]
for i, x in enumerate(heads):
    cell(tt.cell(0, i), x, bold=True, size=9)
cell(tt.cell(1, 0), "kg", size=9)
for c in tt.rows[1].cells:
    c.paragraphs[0].paragraph_format.space_after = Pt(9)
p(doc, "Ditiriskan?  ya / tidak     Foto timbangan tiap kategori: ☐     Porsi dimasak hari ini: ........",
  size=9.5, before=2, after=2)

h("B. Pertanyaan (catat angka dan kata-kata beliau apa adanya)")
qs = [
    "Biasanya sisa per hari berapa kg? Setelah ditiriskan dan dipilah tinggal berapa? Hari apa paling banyak?",
    "Pencatatan sisa sekarang: siapa yang mencatat, berapa orang, berapa menit per hari, formatnya apa, "
    "dilaporkan ke siapa?",
    "Sisa dibuang ke mana dan diangkut siapa? Biaya angkut atau retribusi per bulan berapa, dan siapa yang bayar?",
    "Sudah ada maggot, komposter, atau pengepul yang mengambil sisa? Kalau ada, sisa jenis apa yang mereka tolak?",
    "Dari kewajiban sisa pangan di Perban BGN 1/2026, bagian mana yang paling sulit dipenuhi? "
    "Pernah ada teguran atau pemeriksaan soal sisa/sampah?",
    "Kenapa tangki pengolahan tidak boleh ada di dapur? (minta izin mengutip kalimatnya untuk presentasi)",
    "Kalau ada alat yang mencatat sisa per kategori secara otomatis dan sisanya diolah di luar dapur, "
    "siapa yang memutuskan pengadaannya (kepala SPPG, yayasan, BGN)? Kisaran biaya yang masuk akal?",
    "Bersedia mengirim foto timbangan sisa harian lewat WA sampai Kamis 10 Des? Kontak petugas: ..................",
]
for i, q in enumerate(qs, 1):
    par = p(doc, f"{i}. {q}", size=9.5, after=0)
    par.paragraph_format.left_indent = Cm(0.5)
    par.paragraph_format.first_line_indent = Cm(-0.5)
    p(doc, "." * 190, size=8, after=0)
    p(doc, "." * 190, size=8, after=3)

h("C. Dokumentasi")
doks = [
    "Foto/video alur sisa: ompreng kembali, dikerok, dipilah, ditampung, diangkut (video 30 detik cukup)",
    "Foto tempat penampungan sisa dan titik angkut DLH",
    "Tanpa wajah anak penerima MBG; area dapur hanya bila diizinkan",
    "Sampel sisa untuk sel uji 30 L: kantong/ember tertutup, catat berat dan kategori, simpan dingin",
    "Surat pernyataan dukungan (halaman 1) ditandatangani; kalau tidak berwenang, minta nama pejabat yang berwenang",
]
for d in doks:
    par = p(doc, f"{KOTAK}  {d}", size=9.5, after=1)
    par.paragraph_format.left_indent = Cm(0.5)
    par.paragraph_format.first_line_indent = Cm(-0.5)

doc.save(OUT)
print("OK", OUT)
