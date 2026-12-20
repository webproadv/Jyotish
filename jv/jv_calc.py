"""Calcolo astronomico per il Rāśi-chakra: posizioni siderali, Lagna, nakṣatra, D9, daśā.
Effemeridi: Swiss Ephemeris (modulo Moshier integrato, precisione ~1 arcsec per i pianeti)."""
import datetime as dt, math, unicodedata
import pytz, swisseph as swe
import json, os

AYANAMSHA = {
    'centro_galattico': (swe.SIDM_GALCENT_0SAG, 'Centro Galattico (0° Sagittario)'),
    'lahiri': (swe.SIDM_LAHIRI, 'Lahiri (Chitrapaksha)'),
}
DEFAULT_AYANAMSHA = 'centro_galattico'

SEGNI = ['Ariete','Toro','Gemelli','Cancro','Leone','Vergine','Bilancia','Scorpione','Sagittario','Capricorno','Acquario','Pesci']
PIANETI = ['Sole','Luna','Marte','Mercurio','Giove','Venere','Saturno','Rahu','Ketu','Urano','Nettuno','Plutone']
_SWE = {'Sole':swe.SUN,'Luna':swe.MOON,'Marte':swe.MARS,'Mercurio':swe.MERCURY,'Giove':swe.JUPITER,'Venere':swe.VENUS,
        'Saturno':swe.SATURN,'Urano':swe.URANUS,'Nettuno':swe.NEPTUNE,'Plutone':swe.PLUTO}

NAKSHATRA = ['Aśvinī','Bharaṇī','Kṛttikā','Rohiṇī','Mṛgaśirā','Ārdrā','Punarvasu','Puṣya','Āśleṣā','Maghā','Pūrva Phalgunī','Uttara Phalgunī',
 'Hasta','Citrā','Svātī','Viśākhā','Anurādhā','Jyeṣṭhā','Mūla','Pūrva Āṣāḍhā','Uttara Āṣāḍhā','Śravaṇa','Dhaniṣṭhā','Śatabhiṣā',
 'Pūrva Bhādrapadā','Uttara Bhādrapadā','Revatī']
NAK_LORD = ['Ketu','Venere','Sole','Luna','Marte','Rahu','Giove','Saturno','Mercurio']*3   # ciclo Vimśottarī
DASHA_ORDER = ['Ketu','Venere','Sole','Luna','Marte','Rahu','Giove','Saturno','Mercurio']
DASHA_YEARS = {'Sole':6,'Luna':10,'Marte':7,'Rahu':18,'Giove':16,'Saturno':19,'Mercurio':17,'Ketu':7,'Venere':20}

_LUOGHI = None
def _luoghi():
    global _LUOGHI
    if _LUOGHI is None:
        _LUOGHI = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'luoghi.json'), encoding='utf-8'))
    return _LUOGHI

def _norm(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c)!='Mn').strip()

ALIAS_IT = {'roma':'rome','napoli':'naples','milano':'milan','torino':'turin','firenze':'florence','venezia':'venice','genova':'genoa',
            'padova':'padua','mantova':'mantua','siracusa':'syracuse','la spezia':'la spezia','pisa':'pisa'}

def trova_luogo(nome, paese=None):
    """Cerca una città (elenco GeoNames incluso). Restituisce i candidati ordinati per popolazione."""
    q = _norm(nome); q = ALIAS_IT.get(q, q); out=[]
    for n,cc,lat,lon,tz,pop,al in _luoghi():
        if q == _norm(n) or q in al.split('|'):
            if paese and cc.lower()!=paese.lower(): continue
            out.append(dict(nome=n, paese=cc, lat=lat, lon=lon, tz=tz, pop=pop))
    return sorted(out, key=lambda x:-x['pop'])

def geocodifica_online(nome, paese=None, timeout=8):
    """Per i luoghi non presenti nell'elenco: cerca le coordinate su OpenStreetMap (Nominatim) e prende il fuso della città più vicina dell'elenco (stesso paese)."""
    import json, math, urllib.request, urllib.parse
    q = nome + (', ' + paese if paese else '')
    url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'jsonv2', 'limit': 1, 'addressdetails': 1, 'accept-language': 'it'})
    req = urllib.request.Request(url, headers={'User-Agent': 'JyotishVedanga/1.0 (https://jyotishvedanga.vercel.app)'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: res = json.load(r)
    except Exception:
        return None
    if not res: return None
    x = res[0]; lat, lon = float(x['lat']), float(x['lon']); cc = (x.get('address', {}).get('country_code') or '').upper()
    def dist(a, b, c, d):
        p = math.pi / 180; h = math.sin((c-a)*p/2)**2 + math.cos(a*p)*math.cos(c*p)*math.sin((d-b)*p/2)**2
        return 2 * 6371 * math.asin(math.sqrt(h))
    best = None
    for n, c_, la, lo, tz, pop, al in _luoghi():
        if cc and c_ != cc: continue
        dd = dist(lat, lon, la, lo)
        if best is None or dd < best[0]: best = (dd, tz, n)
    if not best: return None
    nome_ok = x.get('name') or nome
    return dict(nome=nome_ok, paese=cc or '??', lat=round(lat, 4), lon=round(lon, 4), tz=best[1], vicina=best[2], km=round(best[0]))

def cerca_prefisso(prefisso, n=8):
    q = _norm(prefisso); out=[]
    inv = [it for it, en in ALIAS_IT.items() if it.startswith(q) and it != en]
    if inv: q = ALIAS_IT[inv[0]]
    if len(q) < 2: return out
    for nm,cc,lat,lon,tz,pop,al in _luoghi():
        if _norm(nm).startswith(q) or any(a.startswith(q) for a in al.split('|')):
            out.append(dict(nome=nm, paese=cc, lat=lat, lon=lon, tz=tz, pop=pop))
    return sorted(out, key=lambda x:-x['pop'])[:n]

def utc_da_locale(data, ora, tzname, tz_override_hours=None):
    """data 'YYYY-MM-DD', ora 'HH:MM[:SS]'. Usa il database storico dei fusi (ora legale inclusa)."""
    y,m,d = map(int,data.split('-')); parts=[int(x) for x in ora.split(':')]; hh,mm = parts[0],parts[1]; ss = parts[2] if len(parts)>2 else 0
    naive = dt.datetime(y,m,d,hh,mm,ss)
    if tz_override_hours is not None:
        return naive - dt.timedelta(hours=tz_override_hours), tz_override_hours, 'offset forzato'
    tz = pytz.timezone(tzname)
    try:
        loc = tz.localize(naive, is_dst=None)
    except pytz.AmbiguousTimeError:
        loc = tz.localize(naive, is_dst=False)
    except pytz.NonExistentTimeError:
        loc = tz.localize(naive, is_dst=True)
    off = loc.utcoffset().total_seconds()/3600
    return naive - dt.timedelta(hours=off), off, f"{tzname} (UTC{off:+g}, DST={'sì' if loc.dst() else 'no'})"

def segno_di(lon): return int(lon//30) % 12
def dms(x):
    d=int(x); m=int((x-d)*60); s=round(((x-d)*60-m)*60,1)
    if s>=60: s-=60; m+=1
    if m>=60: m-=60; d+=1
    return f"{d}°{m:02d}'{s:04.1f}\""

def navamsha(lon):
    """D9 (Parāśara): ogni segno in 9 parti di 3°20'. Segni mobili: parte dal segno stesso; fissi: dal 9°; doppi: dal 5°."""
    s = segno_di(lon); k = int((lon%30)/(30/9))
    start = {0:s, 1:(s+8)%12, 2:(s+4)%12}[s%3]
    return (start+k) % 12

def nakshatra(lon):
    n = int(lon/(360/27)); pada = int((lon%(360/27))/(360/108))+1
    return n, pada

def calcola(data, ora, lat, lon, tzname=None, ayanamsha=DEFAULT_AYANAMSHA, nodo='medio', tz_override_hours=None, alt=0):
    utc, off, tzdesc = utc_da_locale(data, ora, tzname, tz_override_hours)
    jd = swe.julday(utc.year, utc.month, utc.day, utc.hour+utc.minute/60+utc.second/3600)
    mode, nome_ay = AYANAMSHA[ayanamsha]
    swe.set_sid_mode(mode)
    ay = swe.get_ayanamsa_ut(jd)
    flags = swe.FLG_MOSEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED
    pos = {}
    for p, ip in _SWE.items():
        r, _ = swe.calc_ut(jd, ip, flags)
        pos[p] = dict(lon=r[0], vel=r[3], lat=r[1])
    r,_ = swe.calc_ut(jd, swe.MEAN_NODE if nodo=='medio' else swe.TRUE_NODE, flags)
    pos['Rahu'] = dict(lon=r[0], vel=r[3], lat=0.0)
    pos['Ketu'] = dict(lon=(r[0]+180)%360, vel=r[3], lat=0.0)
    cusps, ascmc = swe.houses_ex(jd, lat, lon, b'W', swe.FLG_SIDEREAL | swe.FLG_MOSEPH)
    asc = ascmc[0]
    # retrogradazione: R se la velocità è negativa (la sigla «RC» del docente non è riprodotta: vedi validazione)
    for p in pos:
        v = pos[p]['vel']
        stato = ''
        if p in ('Rahu','Ketu'): stato = 'R(nodo)'
        elif p in ('Sole','Luna'): stato=''
        elif v < 0: stato = 'R'
        pos[p]['stato'] = stato
    pt = {}
    allp = dict(pos); allp['Ascendente'] = dict(lon=asc, vel=0, lat=0, stato='')
    for p, d in allp.items():
        L = d['lon']; s = segno_di(L); n,pada = nakshatra(L)
        pt[p] = dict(lon=L, segno=s, segno_nome=SEGNI[s], gradi=L%30, gradi_dms=dms(L%30), nakshatra=NAKSHATRA[n], nak_idx=n, pada=pada,
                     nak_signore=NAK_LORD[n], stato=d['stato'], vel=d['vel'], d9=navamsha(L), d9_nome=SEGNI[navamsha(L)],
                     vargottama = navamsha(L)==s)
    lagna = pt['Ascendente']['segno']
    for p,d in pt.items(): d['casa'] = (d['segno']-lagna) % 12 + 1
    return dict(input=dict(data=data, ora=ora, lat=lat, lon=lon, tz=tzdesc, utc=utc.isoformat(sep=' '), jd=jd, ayanamsha=nome_ay, ayanamsha_gradi=ay, nodo=nodo),
                punti=pt, lagna=lagna)

def calc_navamsha(calc):
    """Copia del calcolo in cui segni, gradi e case sono quelli del Navāṃśa (D9). Nakṣatra e pāda restano quelli del Rāśi."""
    import copy
    c = copy.deepcopy(calc); pt = c['punti']
    for p, d in pt.items():
        L = d['lon']; sub = (L % 30) % (30/9) * 9
        n9 = d['d9']; lon9 = n9*30 + sub
        d['segno_rashi'] = d['segno']; d['rashi_nome'] = d['segno_nome']
        d['lon'] = lon9; d['segno'] = n9; d['segno_nome'] = SEGNI[n9]; d['gradi'] = lon9 % 30; d['gradi_dms'] = dms(lon9 % 30)
        d['d9_nome'] = d['rashi_nome']
    lag = pt['Ascendente']['segno']
    for p, d in pt.items(): d['casa'] = (d['segno']-lag) % 12 + 1
    c['lagna'] = lag
    return c

if __name__=='__main__':
    import json,sys
    print(json.dumps(trova_luogo('Beirut')[:2]), json.dumps(trova_luogo('Pistoia')[:2]))
