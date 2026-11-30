"""Reçoit les images envoyées par la page Flow (POST /save?f=assets/raw/<nom>.jpg) et les écrit dans le projet.

Repris de KungFuMaster/tools/flow_receiver.py. Usage : python tools/flow_receiver.py .   (port 8766, CORS ouvert)
Sert aussi les fichiers en GET (jobs.json, images à importer dans Flow).
"""
import http.server, sys, os, urllib.parse
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.'); os.chdir(ROOT)
RAW = os.path.join(ROOT, 'assets', 'raw') + os.sep


class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204); self.end_headers()

    def do_POST(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        dst = os.path.abspath(os.path.join(ROOT, q.get('f', [''])[0]))
        if not dst.startswith(RAW):
            self.send_response(403); self.end_headers(); return
        data = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(data)
        self.send_response(200); self.end_headers(); self.wfile.write(str(len(data)).encode())


http.server.ThreadingHTTPServer(('127.0.0.1', 8766), H).serve_forever()
