"""Funzione Vercel: suggerimenti di città per il campo luogo."""
import sys, os, json
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'jv'))
from jv_calc import cerca_prefisso

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        q = (parse_qs(urlparse(self.path).query).get('q') or [''])[0][:60]
        b = json.dumps([dict(nome=c['nome'], paese=c['paese'], lat=c['lat'], lon=c['lon'], tz=c['tz']) for c in cerca_prefisso(q)], ensure_ascii=False).encode()
        self.send_response(200); self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'public, max-age=86400'); self.end_headers(); self.wfile.write(b)
