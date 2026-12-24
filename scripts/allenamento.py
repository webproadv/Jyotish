"""Allenamento offline sui casi di studio (scripts/casi_studio.json).

Per ogni caso: controllo dei dati del tema, Horā, verifica delle regole usate, riscontro degli eventi
con i periodi (daśā) confrontato con la frequenza di base dello stesso tema.
Uso: python3 scripts/allenamento.py [--tutti]   (di default solo gli eventi con verificato=true)
I casi servono solo a verificare il motore: non vanno mai citati nei testi dell'app.
"""
import sys, os, json, re, datetime as dt, importlib.util
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, 'jv'))
if os.environ.get('JV_EXTRA'): sys.path.insert(0, os.environ['JV_EXTRA'])
import jv_calc as K, jv_analyze as AN, jv_dati as DT
try:
    import jv_riscontro as RI
except ImportError:
    RI = None
spec = importlib.util.spec_from_file_location('an', os.path.join(RADICE, 'api', 'analisi.py'))
AP = importlib.util.module_from_spec(spec); spec.loader.exec_module(AP)

tutti = '--tutti' in sys.argv
dati = json.load(open(os.path.join(RADICE, 'scripts', 'casi_studio.json'), encoding='utf-8'))
tot = dict(n=0, hit1=0, hit2=0, atteso1=0.0, atteso2=0.0)
per_cat = {}
for c in dati['casi']:
    for ay in ('centro_galattico', 'lahiri'):
        calc = K.calcola(c['data'], c['ora'], c['lat'], c['lon'], c['tz'], ayanamsha=ay, nodo='medio')
        C = AN.carta_da_calcolo(calc); A = C.analisi()
        bad = [r for r in DT.controllo(C, A) if not r[1].startswith('✔')]
        H = DT.hora(C)
        rep = AP.esegui(dict(data=c['data'], ora=c['ora'], lat=c['lat'], lon=c['lon'], tz=c['tz'], luogo=c['luogo'], carta='rashi', ayanamsha=ay))['markdown']
        ok = len(re.findall(r'✔ rispettata', rep)); ec = len(re.findall(r'⚠ eccezione', rep))
        print(f"{c['nome']:<16} {ay:<17} asc {K.SEGNI[C.asc]:<11} controlli dati: {'tutti coerenti' if not bad else bad}; Horā solare/lunare {H['leone']}/{H['cancro']}; regole ✔ {ok} ⚠ {ec}")
        if ay != 'centro_galattico' or RI is None:
            continue
        nasc = dt.datetime.strptime(c['data'], '%Y-%m-%d'); base = {}
        for e in c['eventi']:
            if not (tutti or e['verificato']): continue
            att = RI.CASE_ATTESE.get(e['categoria'])
            if not att: continue
            d = dt.datetime.strptime(e['data'], '%Y-%m-%d')
            if e['precisione'] == 'anno': d = d.replace(month=7, day=1)
            r = RI._legami(C, calc, d, att)
            if not r: continue
            if e['categoria'] not in base: base[e['categoria']] = RI._frequenza_base(C, calc, nasc, att)
            k = (1 if r[2] else 0) + (1 if r[3] else 0); b1, b2 = base[e['categoria']]
            for T in (tot, per_cat.setdefault(e['categoria'], dict(n=0, hit1=0, hit2=0, atteso1=0.0, atteso2=0.0))):
                T['n'] += 1; T['hit1'] += k >= 1; T['hit2'] += k == 2; T['atteso1'] += b1; T['atteso2'] += b2
if RI is None:
    print('\nModulo jv_riscontro non disponibile: salto il riscontro degli eventi.')
else:
    print(f"\nRiscontro eventi ({'tutti' if tutti else 'solo verificati'}), Galactic Center, nodo medio")
    print(f"{'Categoria':<20}{'N':>3}  {'≥1 signore':>11} {'atteso':>7}   {'entrambi':>9} {'atteso':>7}")
    for cat, T in sorted(per_cat.items()) + [('TOTALE', tot)]:
        print(f"{cat:<20}{T['n']:>3}  {T['hit1']:>11} {T['atteso1']:>7.1f}   {T['hit2']:>9} {T['atteso2']:>7.1f}")
    print("Un riscontro conta solo se supera in modo netto l'atteso (frequenza di base dello stesso tema). Campione piccolo: nessuna conclusione statistica.")
