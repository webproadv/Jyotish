"""Carica le regole (D, E, K) nella tabella `regole` di Supabase. Da lanciare in locale:
   SUPABASE_URL=... SUPABASE_SERVICE_KEY=... python3 scripts/carica_regole.py
La chiave non va mai scritta nel repository."""
import os, sys, json, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'jv'))
import jv_docente as D

righe = [{'id': k, 'fonte': v[0], 'titolo': v[1], 'enunciato': v[2]} for k, v in D.REGOLE.items()]
url = os.environ['SUPABASE_URL'].rstrip('/') + '/rest/v1/regole?on_conflict=id'
ch = os.environ['SUPABASE_SERVICE_KEY']
req = urllib.request.Request(url, method='POST', data=json.dumps(righe).encode(),
    headers={'apikey': ch, 'Authorization': 'Bearer ' + ch, 'Content-Type': 'application/json',
             'Prefer': 'resolution=merge-duplicates,return=minimal'})
urllib.request.urlopen(req, timeout=30)
print('Regole caricate:', len(righe))
