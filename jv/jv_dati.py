"""Controllo dei dati del tema (sempre eseguito) e carta Horā (D2).

Il controllo ricalcola dalle longitudini, in modo indipendente dal testo, case, occupanti,
signori, catene di dipendenza e congiunzioni, così che il profilo poggi su dati coerenti.
"""
import re
import jv_rules as R
from jv_calc import SEGNI
from jv_analyze import ORDINE, ordinale

SEGNI_DISPARI = {0, 2, 4, 6, 8, 10}   # Ariete, Gemelli, Leone, Bilancia, Sagittario, Acquario
LUMINARI_E_PIANETI = ['Sole', 'Luna', 'Marte', 'Mercurio', 'Giove', 'Venere', 'Saturno']


# ------------------------------------------------------------------ Horā (D2)
def hora_di(lon):
    """Horā parāśarica: nei segni dispari i primi 15° sono del Sole (Leone), i secondi della Luna (Cancro);
    nei segni pari è il contrario."""
    sn = int(lon // 30) % 12
    prima = (lon % 30) < 15
    if sn in SEGNI_DISPARI:
        return 'Leone' if prima else 'Cancro'
    return 'Cancro' if prima else 'Leone'


def hora(C):
    """Restituisce asc, tabella pianeti e conteggio della polarizzazione."""
    asc = hora_di(C.asc_lon)
    righe = []
    n_leone = n_cancro = 0
    for p in LUMINARI_E_PIANETI:
        if p not in C.pl:
            continue
        d = C.pl[p]
        h = hora_di(d['lon'])
        righe.append((p, f"{SEGNI[d['segno']]} {d['gradi']:.1f}°", h))
        if h == 'Leone':
            n_leone += 1
        else:
            n_cancro += 1
    return dict(asc=asc, righe=righe, leone=n_leone, cancro=n_cancro,
                luna=hora_di(C.pl['Luna']['lon']), sole=hora_di(C.pl['Sole']['lon']))


def testo_hora(C):
    """Paragrafi in prima persona sulla polarizzazione solare o lunare."""
    H = hora(C)
    tot = H['leone'] + H['cancro']
    out = []
    out.append("Calcolo anche la carta Horā (D2), che per me indica se la persona è polarizzata in modo più solare (Leone) o più lunare (Cancro). "
               "Non coincide con il sesso biologico: dice la tendenza astrologica profonda, tra principio attivo e individuale (Sole) e principio ricettivo ed emotivo (Luna).")
    out.append(f"L'ascendente cade nella Horā del {'Sole (Leone)' if H['asc'] == 'Leone' else 'la Luna (Cancro)'}, il Sole nella Horā di "
               f"{'Leone' if H['sole'] == 'Leone' else 'Cancro'} e la Luna nella Horā di {'Leone' if H['luna'] == 'Leone' else 'Cancro'}. "
               f"Tra i sette pianeti da Sole a Saturno, {H['leone']} sono in Horā solare e {H['cancro']} in Horā lunare.")
    if H['leone'] - H['cancro'] >= 3:
        verso = "Leggo una polarizzazione nettamente solare: spinta a distinguersi, a decidere da sé, bisogno di riconoscimento."
    elif H['cancro'] - H['leone'] >= 3:
        verso = "Leggo una polarizzazione nettamente lunare: sensibilità, bisogno di protezione e di appartenenza, decisioni prese ascoltando l'emotività."
    elif H['asc'] == 'Leone' and H['luna'] == 'Cancro' or H['asc'] == 'Cancro' and H['luna'] == 'Leone':
        verso = "Il quadro è misto: ascendente e Luna stanno in Horā opposte, quindi apparenza ed emotività tirano in direzioni diverse."
    else:
        verso = "Il quadro è equilibrato, senza una polarizzazione netta: la tendenza solare o lunare cambia secondo il contesto."
    out.append(verso + " La propongo come indicazione, da pesare con il resto del tema: ogni rashi è un caso a sé.")
    return out, H


# ------------------------------------------------------------------ controllo dati
def _ok(nome, cond, dettaglio_ok, dettaglio_ko):
    return [nome, '✔ coerente' if cond else '⚠ incoerente', dettaglio_ok if cond else dettaglio_ko]


def controllo(C, A):
    """Righe [controllo, esito, dettaglio]; non solleva mai eccezioni."""
    rows = []

    def prova(nome, f):
        try:
            rows.append(f())
        except Exception as e:  # il controllo non deve mai bloccare il rapporto
            rows.append([nome, 'non verificato', f'controllo non riuscito ({type(e).__name__})'])

    # 1. ascendente e case dai segni
    def c1():
        sn = int(C.asc_lon // 30) % 12
        bad = [n for n in range(1, 13) if C.segno_casa(n) != SEGNI[(sn + n - 1) % 12]
               or A['case'][n]['segno'] != SEGNI[(sn + n - 1) % 12] or A['case'][n]['segno_naturale'] != SEGNI[n - 1]]
        return _ok('Ascendente e segni delle case', C.asc == sn and not bad,
                   f"ascendente {SEGNI[sn]} {C.asc_lon % 30:.1f}°; i dodici segni delle case seguono l'ordine dello zodiaco a partire da lì",
                   f"segni non coerenti nelle case {bad}")
    prova('Ascendente e segni delle case', c1)

    # 2. ogni pianeta nella casa giusta e presente tra gli occupanti
    def c2():
        bad = []
        for p, d in C.pl.items():
            n = (int(d['lon'] // 30) - C.asc) % 12 + 1
            occ = [o if isinstance(o, str) else o.get('pianeta') for o in A['case'][d['casa']]['occupanti']]
            if n != d['casa'] or p not in occ or not (0 <= d['lon'] < 360):
                bad.append(p)
        tot = sum(len(A['case'][n]['occupanti']) for n in range(1, 13))
        return _ok('Pianeti nelle case', not bad and tot == len(C.pl),
                   f"{len(C.pl)} pianeti collocati ognuno nella casa del suo segno; occupanti totali {tot}",
                   f"pianeti non coerenti: {bad}; occupanti totali {tot} su {len(C.pl)}")
    prova('Pianeti nelle case', c2)

    # 3. signori delle case: dal segno e dal segno naturale, controllati anche all'inverso
    def c3():
        bad = []
        for n in range(1, 13):
            dal_segno, naturali = C.signori_casa(n)
            for p in dal_segno + naturali:
                if p in C.pl and n not in set(C.case_governate(p)) | set(C.case_naturali_governate(p)):
                    bad.append((n, p))
            elenco = {s['pianeta'] for s in A['case'][n]['signori']}
            mancanti = [p for p in dal_segno + naturali if p in C.pl and p not in elenco]
            bad += [(n, p) for p in mancanti]
        return _ok('Signori e cosignificatori delle case', not bad,
                   'per ogni casa i signori del segno e del segno naturale coincidono con le case che ciascun pianeta governa',
                   f"signori non reciproci: {bad[:6]}")
    prova('Signori e cosignificatori delle case', c3)

    # 4. catene di dipendenza: ogni passo deve essere un governo reale e il pianeta di arrivo esistere
    def c4():
        bad, n_passi = [], 0
        for p, a in A['pianeti'].items():
            for path in a['catene_governo']:
                for st in path:
                    m = re.match(r'^(\w+) governa (\d+)ª casa', st.get('passo', ''))
                    if not m:
                        continue
                    n_passi += 1
                    src, casa = m.group(1), int(m.group(2))
                    ok_gov = casa in set(C.case_governate(src)) | set(C.case_naturali_governate(src))
                    vp = st.get('verso')
                    if vp is None:   # passaggio di chiusura («nessun nuovo fattore»): resta da verificare solo il governo
                        ok_vp = bool(st.get('nota'))
                    else:
                        ok_vp = vp in C.pl and (C.pl[vp]['casa'] == casa or vp in R.DOMICILIO[SEGNI[casa - 1]])
                    if not (ok_gov and ok_vp):
                        bad.append((p, src, casa, vp))
        return _ok('Catene di dipendenza', not bad,
                   f"{n_passi} passaggi di governo ricontrollati: ogni pianeta governa davvero la casa indicata e il passaggio porta a un pianeta che la occupa o la co-governa",
                   f"passaggi non coerenti: {bad[:4]}")
    prova('Catene di dipendenza', c4)

    # 5. congiunzioni reciproche
    def c5():
        bad = [(p, q) for p in C.pl for q, _ in C.congiunzioni(p) if p not in [x for x, _ in C.congiunzioni(q)]]
        n = sum(len(C.congiunzioni(p)) for p in C.pl) // 2
        return _ok('Congiunzioni', not bad, f"{n} congiunzioni entro 6°, tutte reciproche", f"congiunzioni non reciproche: {bad[:4]}")
    prova('Congiunzioni', c5)

    # 6. nodi opposti
    def c6():
        d = abs((C.pl['Rahu']['lon'] - C.pl['Ketu']['lon']) % 360)
        return _ok('Nodi lunari', abs(d - 180) < 0.01, 'Rahu e Ketu sono esattamente opposti', f"distanza tra i nodi {d:.2f}°, non 180°")
    prova('Nodi lunari', c6)

    # 7. carta Horā calcolata
    def c7():
        H = hora(C)
        return ['Horā (D2)', '✔ calcolata', f"ascendente in Horā {H['asc']}; {H['leone']} pianeti in Horā solare e {H['cancro']} in Horā lunare"]
    prova('Horā (D2)', c7)
    return rows


def collegamenti(C, A):
    """Per ogni casa: signori (dal segno e dal segno naturale), dove stanno, occupanti e aspetti ricevuti."""
    righe = []
    for n in range(1, 13):
        h = A['case'][n]
        lord = '; '.join(f"{s['pianeta']} in {ordinale(s['casa'])}" for s in h['signori']) or '–'
        occ = ', '.join(o if isinstance(o, str) else o.get('pianeta', '?') for o in h['occupanti']) or 'vuota'
        asp = ', '.join(f"{a['da']}" for a in h['aspetti_ricevuti']) or '–'
        righe.append([f"{ordinale(n)} ({h['segno']}, nat. {h['segno_naturale']})", lord, occ, asp])
    return righe
