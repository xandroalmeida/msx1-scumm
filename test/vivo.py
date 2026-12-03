"""Modo ao vivo do playthrough (VIVO=1 make test GAME=...): roda o MSX em tempo real e transmite a tela
num servidor HTTP local (MJPEG) para acompanhar no navegador, com o log dos passos ao lado.

VIVO=<velocidade> (1 = tempo real, 2 = o dobro...). Porta: VIVO_PORTA (padrao 8767).
"""
import io
import os
import sys
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from PIL import Image

PAGINA = b"""<!doctype html><html><head><meta charset="utf-8"><title>MSX ao vivo</title>
<style>body{background:#111;color:#ddd;font:14px monospace;display:flex;gap:16px;margin:16px}
img{width:768px;height:576px;image-rendering:pixelated;border:2px solid #333}
#log{white-space:pre-wrap;height:576px;overflow:auto;flex:1}.f{color:#f66}</style></head>
<body><img src="/stream"><div id="log"></div><script>
setInterval(async()=>{const r=await fetch('/log');const t=await r.text();const d=document.getElementById('log');
const fim=d.scrollTop+d.clientHeight>=d.scrollHeight-20;d.textContent=t;if(fim)d.scrollTop=d.scrollHeight;},500);
</script></body></html>"""


class Vivo:
    def __init__(self, msx, velocidade, porta):
        self.msx, self.vel = msx, velocidade
        self.jpeg = b''
        self.cond = threading.Condition()
        self.log = deque(maxlen=400)
        self.t0, self.f0 = time.time(), msx.frame
        vivo = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                if self.path == '/stream':
                    self.send_response(200)
                    self.send_header('Content-Type', 'multipart/x-mixed-replace; boundary=f')
                    self.end_headers()
                    try:
                        while True:
                            with vivo.cond:
                                vivo.cond.wait(1)
                                j = vivo.jpeg
                            self.wfile.write(b'--f\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n' % len(j) + j + b'\r\n')
                    except (BrokenPipeError, ConnectionResetError):
                        return
                body = PAGINA if self.path in ('/', '/index.html') else '\n'.join(vivo.log).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8' if body is PAGINA else 'text/plain; charset=utf-8')
                self.end_headers()
                self.wfile.write(body)

        ThreadingHTTPServer.allow_reuse_address = True
        srv = ThreadingHTTPServer(('127.0.0.1', porta), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        print(f'AO VIVO: http://127.0.0.1:{porta}/  (abra no navegador; o jogo comeca em 5 s)', flush=True)
        self.publica()
        time.sleep(5)
        self.t0 = time.time()

    def publica(self):
        b = io.BytesIO()
        self.msx.render().resize((768, 576), Image.NEAREST).save(b, 'JPEG', quality=85)
        with self.cond:
            self.jpeg = b.getvalue()
            self.cond.notify_all()

    def frame(self):
        """chamado a cada frame emulado: publica a tela a cada 3 frames e segura no tempo real."""
        f = self.msx.frame - self.f0
        if f % 3:
            return
        self.publica()
        atraso = self.t0 + f / 60 / self.vel - time.time()
        if atraso > 0:
            time.sleep(atraso)
        elif atraso < -0.5:                  # ficou para tras (render lento): nao tenta recuperar
            self.t0 -= atraso


def liga(msx):
    v = os.environ.get('VIVO')
    if not v:
        return None
    vivo = Vivo(msx, float(v) if v.replace('.', '', 1).isdigit() else 1.0, int(os.environ.get('VIVO_PORTA', 8767)))
    orig = msx.run_frames

    def run_frames(n=1):
        for _ in range(n):
            orig(1)
            vivo.frame()
    msx.run_frames = run_frames

    class Tee:                               # o log do play.py vai tambem para a pagina
        def __init__(self, s):
            self.s = s

        def write(self, t):
            for ln in t.splitlines():
                if ln.strip():
                    vivo.log.append(ln)
            return self.s.write(t)

        def flush(self):
            self.s.flush()
    sys.stdout = Tee(sys.stdout)
    return vivo
