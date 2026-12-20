"""Elenco persone: i dati stanno nella variabile d'ambiente PERSONE_JSON (non nel repository) e si leggono solo con il codice PERSONE_CODICE."""
import json, os, hmac, time
from http.server import BaseHTTPRequestHandler


class handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        try:
            n = int(self.headers.get('Content-Length') or 0)
            d = json.loads(self.rfile.read(min(n, 2000)) or b'{}')
        except Exception:
            return self._send(400, {'ok': False, 'errore': 'Richiesta non valida.'})
        atteso = os.environ.get('PERSONE_CODICE', '')
        dato = str(d.get('codice', ''))
        if not atteso or not hmac.compare_digest(dato.encode(), atteso.encode()):
            time.sleep(1.5)
            return self._send(403, {'ok': False, 'errore': 'Codice non valido.'})
        try:
            persone = json.loads(os.environ.get('PERSONE_JSON', '[]'))
        except Exception:
            persone = []
        self._send(200, {'ok': True, 'persone': persone})

    def do_GET(self):
        self._send(405, {'ok': False, 'errore': 'Usa POST.'})
