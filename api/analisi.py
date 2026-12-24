"""Funzione Vercel: dati di nascita -> analisi completa del Rāśi-chakra (Markdown + riepilogo)."""
import sys, os, json, datetime as dt
from http.server import BaseHTTPRequestHandler
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'jv'))
from jv_calc import calcola, trova_luogo, geocodifica_online
from jv_report import rapporto, dati_grafico
from jv_calc import calc_navamsha
from jv_analyze import carta_da_calcolo
from jv_db import eventi_noti

def _risposta(h, code, obj):
    b = json.dumps(obj, ensure_ascii=False).encode('utf-8')
    h.send_response(code); h.send_header('Content-Type', 'application/json; charset=utf-8')
    h.send_header('Cache-Control', 'no-store'); h.end_headers(); h.wfile.write(b)

def esegui(d):
    data = (d.get('data') or '').strip(); ora = (d.get('ora') or '').strip()
    if not data or not ora: raise ValueError('Servono data e ora di nascita.')
    dt.datetime.strptime(data, '%Y-%m-%d'); dt.datetime.strptime(ora[:5], '%H:%M')
    ay = d.get('ayanamsha') or 'centro_galattico'
    if ay not in ('centro_galattico', 'lahiri'): raise ValueError('Ayanāṃśa non valida.')
    carta = d.get('carta') or 'rashi'
    if carta not in ('rashi', 'navamsha'): raise ValueError('Carta non valida.')
    nodo = d.get('nodo') or 'medio'
    if nodo not in ('medio', 'vero'): raise ValueError('Nodo non valido.')
    if d.get('lat') not in (None, '') and d.get('lon') not in (None, '') and d.get('tz'):
        lat, lon, tz, luogo = float(d['lat']), float(d['lon']), d['tz'], d.get('luogo') or 'coordinate inserite'
    else:
        nome = (d.get('luogo') or '').strip()
        if not nome: raise ValueError('Indica il luogo di nascita.')
        cand = trova_luogo(nome.split(',')[0].strip(), (nome.split(',')[1].strip() if ',' in nome and len(nome.split(',')[1].strip()) == 2 else None))
        if not cand:
            cc2 = nome.split(',')[1].strip() if ',' in nome and len(nome.split(',')[1].strip()) == 2 else None
            g = geocodifica_online(nome.split(',')[0].strip(), cc2)
            if g: cand = [g]
        if not cand: raise ValueError(f'Luogo «{nome}» non trovato. Prova con il nome della città più vicina o inserisci le coordinate.')
        c = cand[0]; lat, lon, tz, luogo = c['lat'], c['lon'], c['tz'], f"{c['nome']} ({c['paese']})"
    c = calcola(data, ora, lat, lon, tz, ayanamsha=ay, nodo=nodo)
    nome = (d.get('nome') or '').strip()
    md, A, A9, dasha = rapporto(c, dasha_rif=dt.datetime.utcnow(), carta=carta, eventi=eventi_noti(data, ora),
                                nome=(nome + ' — ' if nome else '') + f"nato il {data} alle {ora}, {luogo}")
    P = c['punti']
    graf = dati_grafico(carta_da_calcolo(calc_navamsha(c) if carta == 'navamsha' else c), 'Navāṃśa (D9)' if carta == 'navamsha' else 'Rāśi (D1)')
    ris = dict(luogo=luogo, ascendente=f"{P['Ascendente']['segno_nome']} {P['Ascendente']['gradi_dms']}",
               luna=f"{P['Luna']['segno_nome']} {P['Luna']['gradi_dms']} · {P['Luna']['nakshatra']}",
               sole=f"{P['Sole']['segno_nome']} {P['Sole']['gradi_dms']}", ayanamsha=c['input']['ayanamsha'])
    return dict(ok=True, markdown=md, riepilogo=ris, grafico=graf)

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            n = int(self.headers.get('content-length') or 0)
            if n > 20000: raise ValueError('Richiesta troppo grande.')
            _risposta(self, 200, esegui(json.loads(self.rfile.read(n) or b'{}')))
        except ValueError as e: _risposta(self, 400, dict(ok=False, errore=str(e)))
        except Exception as e: _risposta(self, 500, dict(ok=False, errore='Errore di calcolo: ' + str(e)))
    def do_GET(self): _risposta(self, 405, dict(ok=False, errore='Usa POST.'))
