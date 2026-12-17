"""Rakit web pitching DIGESTRA ke web/public/ (yang di-deploy ke Cloudflare Pages).

    python web/build.py                      # tombol Windows -> GitHub Release kutilz/digestra-app
    python web/build.py --win-url ""         # tombol Windows = "Segera tersedia"
    python web/build.py --zip-win            # juga buat web/bin/DIGESTRA-Windows.zip dari app/dist

Deploy: npx wrangler pages deploy web/public --project-name digestra --branch main
Zip Windows (125 MB) terlalu besar untuk Pages (25 MiB/berkas), jadi di-host di GitHub Release.
Hanya berkas yang disalin di sini yang ikut ter-upload. Jangan deploy dari root repo:
repo ini memuat NIK, NIM, alamat, dan nomor HP anggota.
"""
import argparse, datetime, json, os, shutil, subprocess, sys, zipfile
from pathlib import Path

WEB = Path(__file__).resolve().parent
ROOT = WEB.parent
OUT = WEB / "public"
APP = ROOT / "app"
SITE = "https://digestra.pages.dev"
WIN_URL = "https://github.com/kutilz/digestra-app/releases/latest/download/DIGESTRA-Windows.zip"
LIMIT_FILE_MB = 25  # batas per berkas Cloudflare Pages

ap = argparse.ArgumentParser()
ap.add_argument("--win-url", default=WIN_URL)
ap.add_argument("--zip-win", action="store_true")
ap.add_argument("--site", default=SITE)
a = ap.parse_args()

OUT.mkdir(exist_ok=True)
for p in OUT.iterdir():  # .vercel (tautan proyek) dipertahankan
    if p.name != ".vercel":
        shutil.rmtree(p) if p.is_dir() else p.unlink()

# halaman
for f in (WEB / "src").iterdir():
    shutil.copy2(f, OUT / f.name)
shutil.copytree(APP / "www" / "fonts", OUT / "fonts")
img = OUT / "img"; img.mkdir()
shutil.copy2(ROOT / "brand/digestra-mark.svg", img / "mark.svg")
shutil.copy2(ROOT / "brand/digestra-mark-white.svg", img / "mark-white.svg")
shutil.copy2(ROOT / "brand/digestra-lockup-white.svg", img / "lockup-white.svg")
shutil.copy2(ROOT / "brand/png/preview-1280.png", img / "og.png")

# dasbor langsung = UI aplikasi (data bawaan, badge DATA CONTOH tetap)
shutil.copytree(APP / "www", OUT / "demo")

# video + poster
media = OUT / "media"; media.mkdir()
vid = ROOT / "pitch/animasi/DIGESTRA_animasi_v2.mp4"
shutil.copy2(vid, media / "digestra-animasi.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "8", "-i", str(vid), "-frames:v", "1",
                "-vf", "scale=1280:-2", "-q:v", "4", str(media / "animasi-poster.jpg")], check=True)

# QR ke situs
import qrcode, qrcode.image.svg
qr = qrcode.QRCode(border=1, error_correction=qrcode.constants.ERROR_CORRECT_M)
qr.add_data(a.site); qr.make(fit=True)
qr.make_image(image_factory=qrcode.image.svg.SvgPathFillImage).save(str(img / "qr.svg"))

# unduhan
dl = OUT / "unduh"; dl.mkdir()
apk = APP / "dist/DIGESTRA-android-debug.apk"
shutil.copy2(apk, dl / "DIGESTRA-Android.apk")
build_date = datetime.date.fromtimestamp(apk.stat().st_mtime)
BULAN = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()

def mb(n):
    return f"{n / 1e6:.1f}".replace(".", ",") + " MB"

win_dir = APP / "dist/DIGESTRA-win32-x64"
win_zip = WEB / "bin/DIGESTRA-Windows.zip"
if a.zip_win:
    win_zip.parent.mkdir(exist_ok=True)
    keep = {"en-US.pak", "id.pak"}  # locale lain tidak dipakai; Electron jatuh ke en-US
    with zipfile.ZipFile(win_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for r, _, fs in os.walk(win_dir):
            for f in fs:
                if Path(r).name == "locales" and f not in keep:
                    continue
                p = Path(r) / f
                z.write(p, Path("DIGESTRA") / p.relative_to(win_dir))
    print("zip Windows:", win_zip, mb(win_zip.stat().st_size))

win_size = mb(win_zip.stat().st_size) if win_zip.exists() else "±125 MB"
html = (OUT / "index.html").read_text(encoding="utf-8")
html = (html.replace("__APK_SIZE__", mb(apk.stat().st_size))
            .replace("__WIN_SIZE__", win_size)
            .replace("__BUILD_DATE__", f"{build_date.day} {BULAN[build_date.month - 1]} {build_date.year}")
            .replace("__SITE_HOST__", a.site.split("://")[-1].rstrip("/")))
if a.win_url:
    html = html.replace("__WIN_URL__", a.win_url).replace("__WIN_ATTR__", "").replace("__WIN_LABEL__", "Unduh ZIP")
else:
    html = (html.replace('class="btn" href="__WIN_URL__"', 'class="btn off" href="#unduh"')
                .replace("__WIN_ATTR__", 'aria-disabled="true"').replace("__WIN_LABEL__", "Segera tersedia"))
(OUT / "index.html").write_text(html, encoding="utf-8")

# header Cloudflare Pages
(OUT / "_headers").write_text(
    "/unduh/*.apk\n  Content-Type: application/vnd.android.package-archive\n  Content-Disposition: attachment\n"
    "/media/*\n  Cache-Control: public, max-age=86400\n", encoding="utf-8")

total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
print(f"web/public: {total / 1e6:.1f} MB")
big = [p for p in OUT.rglob("*") if p.is_file() and ".vercel" not in p.parts and p.stat().st_size > LIMIT_FILE_MB * 2**20]
if big:
    sys.exit(f"Berkas > {LIMIT_FILE_MB} MiB (batas Cloudflare Pages): {big}")
