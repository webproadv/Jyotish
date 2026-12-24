"""Lettura degli eventi noti dal database (solo casi pubblici). Silenzioso se il database non c'è."""
import os, json, urllib.request, urllib.parse


def _rest(metodo, tabella, query=''):
    url = os.environ['SUPABASE_URL'].rstrip('/') + '/rest/v1/' + tabella + query
    chiave = os.environ['SUPABASE_SERVICE_KEY']
    h = {'apikey': chiave}
    if not chiave.startswith('sb_'): h['Authorization'] = 'Bearer ' + chiave
    with urllib.request.urlopen(urllib.request.Request(url, method=metodo, headers=h), timeout=6) as r:
        return json.loads(r.read() or b'[]')


def eventi_noti(data, ora):
    """Eventi di un caso pubblico che coincide con data e ora di nascita. Vuoto se il database non c'è o non risponde."""
    try:
        if not os.environ.get('SUPABASE_URL') or not os.environ.get('SUPABASE_SERVICE_KEY'): return []
        o = ora[:5] + ':00'
        q = '?select=id&pubblico=eq.true&data_nascita=eq.%s&ora_nascita=eq.%s' % (urllib.parse.quote(data), urllib.parse.quote(o))
        casi = _rest('GET', 'casi', q)
        if not casi: return []
        return _rest('GET', 'eventi', '?select=data,precisione,categoria,descrizione&caso_id=eq.%s&order=data.asc' % casi[0]['id'])
    except Exception:
        return []
