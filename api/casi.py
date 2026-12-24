"""Casi di studio su Supabase (tabelle casi, eventi, osservazioni_regole).

Accesso solo con il codice PERSONE_CODICE. Le chiavi stanno nelle variabili d'ambiente di Vercel,
mai nel repository: SUPABASE_URL e SUPABASE_SERVICE_KEY (la chiave «service_role»).
POST JSON: {codice, azione, ...} con azione in: elenca, salva_caso, aggiungi_evento, elimina_caso,
registra_osservazione, vedi_caso.
"""
import json, os, hmac, time, re, urllib.request, urllib.error, urllib.parse
from http.server import BaseHTTPRequestHandler

CAMPI_CASO = ('nome', 'data_nascita', 'ora_nascita', 'luogo', 'lat', 'lon', 'tz', 'ayanamsha', 'nodo',
              'affidabilita_ora', 'pubblico', 'consenso', 'fonte', 'note')
CAMPI_EVENTO = ('caso_id', 'data', 'precisione', 'categoria', 'descrizione', 'fonte')
CAMPI_OSS = ('caso_id', 'regola_id', 'esito_verifica', 'riscontro', 'evento_id', 'nota')
UUID = re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$')


def _rest(metodo, tabella, corpo=None, query=''):
    url = os.environ['SUPABASE_URL'].rstrip('/') + '/rest/v1/' + tabella + query
    chiave = os.environ['SUPABASE_SERVICE_KEY']
    h = {'apikey': chiave, 'Content-Type': 'application/json', 'Prefer': 'return=representation'}
    if not chiave.startswith('sb_'):          # le nuove chiavi sb_secret_... non sono JWT: vanno solo in apikey
        h['Authorization'] = 'Bearer ' + chiave
    req = urllib.request.Request(url, method=metodo, data=json.dumps(corpo).encode() if corpo is not None else None, headers=h)
    with urllib.request.urlopen(req, timeout=15) as r:
        t = r.read()
        return json.loads(t) if t else []


def _pulisci(d, campi):
    return {k: d[k] for k in campi if k in d and d[k] not in (None, '')}


def esegui(d, rest=_rest):
    a = d.get('azione')
    if a == 'elenca':
        return {'casi': rest('GET', 'casi', query='?select=*&order=nome.asc')}
    if a == 'vedi_caso':
        cid = str(d.get('caso_id', ''))
        if not UUID.match(cid): raise ValueError('caso_id non valido')
        q = '?caso_id=eq.' + urllib.parse.quote(cid)
        return {'caso': rest('GET', 'casi', query='?id=eq.' + urllib.parse.quote(cid)),
                'eventi': rest('GET', 'eventi', query=q + '&order=data.asc'),
                'osservazioni': rest('GET', 'osservazioni_regole', query=q)}
    if a == 'salva_caso':
        c = _pulisci(d.get('caso') or {}, CAMPI_CASO)
        for k in ('nome', 'data_nascita', 'ora_nascita', 'luogo', 'lat', 'lon', 'tz'):
            if k not in c: raise ValueError('campo mancante: ' + k)
        if not c.get('pubblico') and not c.get('consenso'):
            raise ValueError('serve «pubblico» (personaggio pubblico) oppure «consenso» della persona')
        r = rest('POST', 'casi', c, '?on_conflict=nome,data_nascita,ora_nascita')
        return {'caso': r}
    if a == 'aggiungi_evento':
        e = _pulisci(d.get('evento') or {}, CAMPI_EVENTO)
        if not UUID.match(str(e.get('caso_id', ''))): raise ValueError('caso_id non valido')
        for k in ('data', 'categoria', 'descrizione'):
            if k not in e: raise ValueError('campo mancante: ' + k)
        return {'evento': rest('POST', 'eventi', e)}
    if a == 'registra_osservazione':
        o = _pulisci(d.get('osservazione') or {}, CAMPI_OSS)
        if not UUID.match(str(o.get('caso_id', ''))) or 'regola_id' not in o: raise ValueError('dati non validi')
        return {'osservazione': rest('POST', 'osservazioni_regole', o, '?on_conflict=caso_id,regola_id,evento_id')}
    if a == 'elimina_caso':
        cid = str(d.get('caso_id', ''))
        if not UUID.match(cid): raise ValueError('caso_id non valido')
        rest('DELETE', 'casi', query='?id=eq.' + urllib.parse.quote(cid))
        return {'eliminato': cid}
    raise ValueError('azione sconosciuta')


class handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False, default=str).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        try:
            n = int(self.headers.get('Content-Length') or 0)
            d = json.loads(self.rfile.read(min(n, 20000)) or b'{}')
        except Exception:
            return self._send(400, {'ok': False, 'errore': 'Richiesta non valida.'})
        atteso = os.environ.get('PERSONE_CODICE', '')
        if not atteso or not hmac.compare_digest(str(d.get('codice', '')).encode(), atteso.encode()):
            time.sleep(1.5)
            return self._send(403, {'ok': False, 'errore': 'Codice non valido.'})
        if not os.environ.get('SUPABASE_URL') or not os.environ.get('SUPABASE_SERVICE_KEY'):
            return self._send(503, {'ok': False, 'errore': 'Database non configurato (variabili SUPABASE_URL e SUPABASE_SERVICE_KEY).'})
        try:
            self._send(200, dict(ok=True, **esegui(d)))
        except ValueError as e:
            self._send(400, {'ok': False, 'errore': str(e)})
        except urllib.error.HTTPError as e:
            try:
                b = json.loads(e.read() or b'{}')
                dettaglio = ' (%s: %s)' % (b.get('code', ''), str(b.get('message', ''))[:160])
            except Exception:
                dettaglio = ''
            self._send(502, {'ok': False, 'errore': 'Il database ha risposto con errore %s%s.' % (e.code, dettaglio)})
        except Exception:
            self._send(502, {'ok': False, 'errore': 'Database non raggiungibile.'})

    def do_GET(self):
        self._send(405, {'ok': False, 'errore': 'Usa POST.'})
