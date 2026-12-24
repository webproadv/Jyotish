"""Riscontro tra gli eventi noti di un caso e i periodi (daśā) del suo tema.

Le regole sono indicazioni, non verdetti: ogni tema è un caso a sé. Qui non dico che «la regola è giusta»:
mostro quali periodi erano in corso, quali case toccavano i loro signori e quanto spesso, nello stesso tema,
quel collegamento sarebbe comparso comunque (frequenza di base). Un riscontro vale solo rispetto a questa frequenza.
Non uso ancora i transiti.
"""
import datetime as dt
import jv_rules as R
from jv_analyze import vimshottari, ordinale
from jv_calc import SEGNI

CASE_ATTESE = {'famiglia': {2, 4, 9}, 'lutto': {4, 8, 12}, 'relazione': {5, 7}, 'lavoro': {2, 6, 10, 11},
               'carriera_pubblica': {1, 10, 11}, 'trasferimento': {3, 4, 12}, 'svolta': {1, 8, 10},
               'salute_generica': {1, 6, 8, 12}}
NODI = ('Rahu', 'Ketu')


def _case_pianeta(C, p):
    """Case che un pianeta mette in gioco: dove sta e quelle che governa (i nodi, anche quelle del signore del loro segno)."""
    h = {C.pl[p]['casa']} | set(C.case_governate(p))
    if p in NODI:
        sg = SEGNI[C.pl[p]['segno']]
        for s in R.signori(sg):
            if s in C.pl and s not in NODI: h |= {C.pl[s]['casa']} | set(C.case_governate(s))
    return h


def _periodo_a(C, calc0, quando):
    cur = vimshottari(calc0, quando)['corrente']
    return (cur['maha']['pianeta'], cur['antar']['pianeta']) if cur else (None, None)


def _legami(C, calc0, quando, attese):
    m, a = _periodo_a(C, calc0, quando)
    if not m: return None
    cm = _case_pianeta(C, m) & attese; ca = _case_pianeta(C, a) & attese
    return m, a, cm, ca


def _frequenza_base(C, calc0, nascita, attese):
    uno = due = n = 0
    d = nascita
    while d < nascita + dt.timedelta(days=365.25 * 80):
        r = _legami(C, calc0, d, attese)
        if r:
            n += 1; k = (1 if r[2] else 0) + (1 if r[3] else 0); uno += k >= 1; due += k == 2
        d += dt.timedelta(days=30)
    return (uno / n, due / n) if n else (0, 0)


def riscontro(C, calc0, eventi):
    out = []
    nasc = dt.datetime.strptime(calc0['input']['data'], '%Y-%m-%d')
    righe = []; esiti = {'entrambi': 0, 'uno': 0, 'nessuno': 0}; n_val = 0
    freq = {}
    for e in sorted(eventi, key=lambda x: x['data']):
        attese = CASE_ATTESE.get(e.get('categoria'))
        d = dt.datetime.strptime(e['data'][:10], '%Y-%m-%d')
        etichetta = {'giorno': d.strftime('%d/%m/%Y'), 'mese': d.strftime('%m/%Y'), 'anno': d.strftime('%Y')}.get(e.get('precisione'), d.strftime('%d/%m/%Y'))
        if e.get('precisione') == 'anno': d = d.replace(month=7, day=1)
        if not attese:
            righe.append([etichetta, e['descrizione'], e.get('categoria', ''), '–', 'categoria senza case di riferimento: non valuto']); continue
        r = _legami(C, calc0, d, attese)
        if not r:
            righe.append([etichetta, e['descrizione'], e['categoria'], '–', 'fuori dai periodi calcolati']); continue
        m, a, cm, ca = r
        if e['categoria'] not in freq: freq[e['categoria']] = _frequenza_base(C, calc0, nasc, attese)
        k = (1 if cm else 0) + (1 if ca else 0); n_val += 1
        esiti['entrambi' if k == 2 else 'uno' if k == 1 else 'nessuno'] += 1
        def f(p, c): return f"{p}" + (f" → {', '.join(ordinale(x) for x in sorted(c))}" if c else ' → nessuna casa attesa')
        righe.append([etichetta, e['descrizione'], e['categoria'], f"Maha {f(m, cm)}; Antar {f(a, ca)}",
                      {2: 'collegamento di entrambi i signori', 1: 'collegamento di un signore', 0: 'nessun collegamento'}[k]])
    out.append("Per ogni evento noto guardo quale Mahādaśā e Antardaśā erano in corso e se i loro signori toccano (perché ci stanno o le governano) le case che di solito si associano a quel tipo di evento.")
    out.append('| Data | Evento | Tipo | Periodo e case toccate | Esito |\n|---|---|---|---|---|\n' +
               '\n'.join('| ' + ' | '.join(str(x).replace('|', '/') for x in r) + ' |' for r in righe))
    if n_val:
        out.append(f"Su {n_val} eventi valutati: **{esiti['entrambi']}** con collegamento di entrambi i signori, **{esiti['uno']}** di uno solo, **{esiti['nessuno']}** senza collegamento.")
        base = '; '.join(f"{c.replace('_', ' ')}: almeno un signore collegato nel {u * 100:.0f}% dei mesi, entrambi nel {d2 * 100:.0f}%" for c, (u, d2) in freq.items())
        out.append(f"**Come leggere il risultato.** Nello stesso tema, senza guardare gli eventi, il collegamento compare comunque con questa frequenza ({base}). Un riscontro ha peso solo se supera quella frequenza; il campione è piccolo e gli eventi sono tratti da cronache pubbliche. Le regole sono indicazioni, non verdetti: ogni rashi è un caso a sé e questo riscontro non dimostra né smentisce nulla da solo.")
    return out
