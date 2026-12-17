"""Render promo iPad (www/promo.js) menjadi MP4, bingkai demi bingkai. Sebaiknya di PC; di laptop pakai 2 pekerja.
   python render_video.py <folder www> <lebar> <tinggi> <keluaran.mp4> [fps] [pekerja]
Butuh: pip install playwright, Google Chrome, ffmpeg (WinGet Gyan.FFmpeg)."""
import sys, os, glob, math, shutil, subprocess, threading, functools, http.server, multiprocessing as mp

TEMPO = 1.4  # harus sama dengan TEMPO di www/promo.js

def kerja(a):
    from playwright.sync_api import sync_playwright
    url, W, H, fps, bingkai, d = a
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--force-color-profile=srgb', '--hide-scrollbars'])
        g = b.new_page(viewport={'width': W, 'height': H}); galat = []
        g.on('pageerror', lambda e: galat.append(str(e)))
        for _ in range(5):  # kadang satu berkas gagal termuat; muat ulang sampai promo siap
            g.goto(url)
            if g.evaluate("!!(window.Promo && Promo.tl && window.LOGO && window.qrcode)"): break
            g.wait_for_timeout(1000)
        g.evaluate('document.fonts.ready.then(() => 1)')
        # tanpa server booth, layar.js menunggu sambungan dulu; di sini promo langsung ditampilkan
        g.add_style_tag(content='.tampil{opacity:0!important} #v-promo{opacity:1!important;visibility:visible!important;display:block!important;transition:none!important}')
        g.wait_for_timeout(800)
        for i in bingkai:
            g.evaluate(f'new Promise(r => {{ Promo.ke({i / fps * TEMPO}); requestAnimationFrame(() => requestAnimationFrame(() => r(1))); }})')
            g.screenshot(path=os.path.join(d, f'{i:05d}.png'))
        b.close()
    return galat

if __name__ == '__main__':
    www, W, H, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    fps, n = int((sys.argv[5:6] or [60])[0]), int((sys.argv[6:7] or [8])[0])
    class Diam(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    http.server.ThreadingHTTPServer.request_queue_size = 128
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Diam, directory=www))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{srv.server_port}/layar.html?d=ipad'
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome'); g = b.new_page(); g.goto(url)
        lama, tempo = g.evaluate('[Promo.lama, Promo.tl.timeScale()]'); b.close()
    assert tempo == TEMPO, f'TEMPO di promo.js = {tempo}'
    total = math.floor(lama / TEMPO * fps); d = out + '_frames'
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    # potongan kecil berurutan supaya beban pekerja rata
    k = 60 if n > 2 else math.ceil(total / n); tugas = [(url, W, H, fps, range(i, min(i + k, total)), d) for i in range(0, total, k)]
    with mp.Pool(n) as p:
        galat = sum(p.map(kerja, tugas, chunksize=1), [])
    ada = len(os.listdir(d)); print('bingkai', ada, 'dari', total, '| galat', galat[:3]); assert ada == total
    ff = (glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_*\*\bin\ffmpeg.exe')) or [shutil.which('ffmpeg')])[0]
    subprocess.run([ff, '-v', 'error', '-y', '-framerate', str(fps), '-i', os.path.join(d, '%05d.png'),
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out], check=True)
    shutil.rmtree(d); print('selesai', out, round(os.path.getsize(out) / 1e6, 1), 'MB')
