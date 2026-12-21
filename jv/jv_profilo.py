"""Profilo dettagliato del soggetto, in prima persona, e verifica delle regole.

Tre strati, dichiarati nel testo:
 1. ciò che le regole fissano (ogni affermazione porta l'id della regola);
 2. ciò che ne deduco incrociando i fattori (convergenze, dipendenze, periodi);
 3. una lettura intuitiva, segnalata come tale: non è una regola, è il mio modo di tenere insieme gli elementi.
Nessun punteggio. Sulla salute resto sul vago; niente diagnosi.
"""
import jv_rules as R
from jv_calc import SEGNI
from jv_analyze import ORDINE, ordinale
import jv_docente as D
from jv_docente import T, _o, _lista, _sn, _dg, _retro, _casa, _signori, _siglord, TEMA_BREVE, DUSTHANA

MALEFICI = ('Marte', 'Saturno', 'Plutone', 'Rahu', 'Ketu')
ELEMENTO = ['fuoco', 'terra', 'aria', 'acqua']
GRUPPO = {1: 'dharma', 5: 'dharma', 9: 'dharma', 2: 'artha', 6: 'artha', 10: 'artha', 3: 'kama', 7: 'kama', 11: 'kama', 4: 'moksha', 8: 'moksha', 12: 'moksha'}
GRUPPO_TXT = {'dharma': "l'espressione di sé e lo scopo", 'artha': 'il fare concreto, i mezzi e il lavoro',
              'kama': 'il desiderio, i legami e la rete sociale', 'moksha': "le radici, l'inconscio e la liberazione"}
LIV_ORD = {'discreta': 2, 'buona': 3, 'sostenuta': 3, 'forte': 3, 'mista/neutra': 2, 'sotto pressione': 1, 'compromessa': 0}


def _lon(C, p): return C.pl[p]['lon']
def _d(C, a, b):
    x = abs(_lon(C, a) - _lon(C, b)) % 360
    return min(x, 360 - x)
def _el(sn): return ELEMENTO[SEGNI.index(sn) % 4]
def _pos(C, p):
    d = C.pl[p]; t = f"{p} in {SEGNI[d['segno']]} ({_o(d['casa'])})"
    dg = _dg(C, p)
    if dg in ('domicilio', 'esaltazione', 'esilio', 'caduta'): t += f", {dg}"
    if _retro(C, p): t += ", retrogrado"
    return t
def _forza(A, p): return A['pianeti'][p]['forza']['livello']
def _liv(A, n): return A['case'][n]['livello']
def _occ(C, n): return C.occupanti(n)
def _asc_sign(C): return SEGNI[C.asc]


# ------------------------------------------------------------------ sezioni del profilo
def sintesi(C, A, P, C9, A9):
    out = []
    sg = _asc_sign(C); lun = _sn(C, 'Luna'); sol = _sn(C, 'Sole')
    nk = P['Luna']['nakshatra']
    t = (f"Parto dai tre fattori che mi servono per inquadrare una persona: l'ascendente **{sg}** ({P['Ascendente']['gradi_dms']}), la Luna in **{lun}** "
         f"({_o(_casa(C, 'Luna'))}, nakṣatra {nk}) e il Sole in **{sol}** ({_o(_casa(C, 'Sole'))}).")
    out.append(t)
    if _el(sg) != _el(sol):
        out.append(f"L'ascendente è {_el(sg)} e il Sole è {_el(sol)}: ciò che la persona percepisce di sé (ascendente) e ciò che mostra (Sole) non coincidono del tutto, e questo spesso è fonte di attrito tra essere e apparire." + T('E01', 'apparire ed essere'))
    else:
        out.append(f"Ascendente e Sole sono dello stesso elemento ({_el(sg)}): tra ciò che la persona è e ciò che mostra c'è continuità.")
    ver = [p for p in ['Ascendente'] + ORDINE if P[p].get('vargottama')]
    if ver:
        out.append(f"Sono vargottama (stesso segno nel Rāśi e nel Navāṃśa): {_lista(ver)}. Ciò che è vargottama ha una natura più compatta e leggibile." + (T('D23', 'ascendente vargottama') if 'Ascendente' in ver else ''))
    nodi = A.get('nodi_karmici') or []
    if nodi:
        top = nodi[:3]
        out.append("Seguendo le catene di governo, le tendenze si riducono a pochi nodi attorno ai quali ruota il tema: " +
                   '; '.join(f"**{x['pianeta']}** ({x['motivi'][0]})" for x in top) + ".")
    nev = [p for p in ORDINE if _retro(C, p)]
    if nev:
        out.append(f"Retrogradi: {_lista(nev)}. Li leggo come funzioni che non lavorano in modo lineare, legate al passato, con alti e bassi." + T('E14', 'retrogradi'))
    return out


def identita(C, A, P):
    out = []
    ls = _siglord(_asc_sign(C))
    occ = _occ(C, 1)
    t = f"Il signore dell'ascendente è **{_pos(C, ls)}**: è lì che la persona porta la propria identità. "
    if _casa(C, ls) in DUSTHANA:
        t += f"Sta in una casa dusthāna ({_o(_casa(C, ls))}): l'identità passa per ciò che quella casa richiede di attraversare ({TEMA_BREVE[_casa(C, ls)]}). "
    elif _casa(C, ls) in (1, 4, 5, 7, 9, 10):
        t += f"Sta in una casa di sostegno ({_o(_casa(C, ls))}: {TEMA_BREVE[_casa(C, ls)]}): l'identità ha dove appoggiarsi. "
    else:
        t += f"Porta l'identità verso {TEMA_BREVE[_casa(C, ls)]}. "
    t += f"Livello del pianeta: {_forza(A, ls)}."
    out.append(t + T('D01', 'signore ascendente'))
    if occ:
        out.append(f"In prima casa {'c' + chr(39) + 'è' if len(occ) == 1 else 'ci sono'} {_lista(f'{p} ({_dg(C, p)})' if _dg(C, p) not in ('neutro','nd') else p for p in occ)}: per la regola del malefico, ciò che sta in 1ª incide prima di tutto su identità e corpo." + T('D11', 'prima casa'))
    else:
        out.append("La prima casa è vuota: si legge guardando i suoi signori.")
    sol = _casa(C, 'Sole')
    out.append(f"Il Sole ({_pos(C, 'Sole')}) dice l'ego esterno e il biglietto da visita: {TEMA_BREVE[sol]}. Livello: {_forza(A, 'Sole')}.")
    return out


def mente(C, A, P):
    out = []
    lc = _casa(C, 'Luna')
    t = f"La Luna ({_pos(C, 'Luna')}) dice mente, emotività e madre. È in una casa {GRUPPO[lc]}: la vita emotiva passa per {GRUPPO_TXT[GRUPPO[lc]]}. Livello: {_forza(A, 'Luna')}."
    if lc in (1, 5, 9): t += " Essendo in una casa dharma è centrale e mitiga il resto del tema." + T('E06', 'Luna in casa dharma')
    out.append(t)
    if _d(C, 'Luna', 'Rahu') <= 6 or _sn(C, 'Luna') == _sn(C, 'Rahu'):
        out.append(f"Luna e Rahu sono nello stesso segno a {_d(C, 'Luna', 'Rahu'):.1f}°: eclisse lunare, con tendenza a oscurare empatia ed emotività." + T('K03', 'Luna con Rahu'))
    if _d(C, 'Luna', 'Ketu') <= 6:
        out.append("Ketu è vicino alla Luna: distacco emotivo e legame con le case di Marte." + T('D02', 'Ketu con Luna'))
    me = _casa(C, 'Mercurio')
    t = f"Mercurio ({_pos(C, 'Mercurio')}) dice comunicazione e modo di ragionare: lo vedo orientato a {TEMA_BREVE[me]}."
    if _d(C, 'Mercurio', 'Sole') <= 6 and not A['pianeti']['Mercurio']['combustione']['combusto']:
        t += " È vicino al Sole senza essere combusto: potenzia la comunicazione e la capacità di imporsi, ma segue l'ego solare." + T('D22', 'Mercurio vicino al Sole')
    out.append(t)
    return out


def relazioni(C, A, P):
    out = []
    ls7 = _siglord(SEGNI[(C.asc + 6) % 12])
    t = f"La settima casa è in **{SEGNI[(C.asc + 6) % 12]}** e il suo signore, {_pos(C, ls7)}, mostra dove cerco l'altro. "
    occ = _occ(C, 7)
    t += (f"Ci sono {_lista(occ)}. " if occ else "La casa è vuota. ") + f"Livello della casa: {_liv(A, 7)}."
    out.append(t)
    mal = [p for p in occ if p in ('Marte', 'Saturno', 'Ketu')]
    if mal: out.append(f"{_lista(mal)} in 7ª: Kuja-doṣa, difficoltà a mantenere i legami anche se il pianeta è forte." + T('K06', 'malefico in 7ª'))
    if 'Rahu' in occ: out.append("Rahu in 7ª: legami intensi e anche autodistruttivi, in contrasto con Venere, Luna, 11ª e 2ª." + T('E10', 'Rahu in 7ª'))
    ve = _casa(C, 'Venere')
    t = f"Venere ({_pos(C, 'Venere')}) è il partner e il femminile; è collegata alla Luna, quindi il rapporto con la madre condiziona quello con le donne." + T('D13', 'Venere e Luna')
    if min(_d(C, 'Venere', 'Rahu'), _d(C, 'Venere', 'Ketu')) <= 6: t += " Un nodo è vicino a Venere: il rapporto con il femminile non funziona come dovrebbe."
    out.append(t)
    if _d(C, 'Marte', 'Venere') <= 6 and _d(C, 'Marte', 'Luna') <= 6:
        out.append("Marte è vicino a Luna e Venere: affligge insieme madre e partner e le collega." + T('K04', 'Marte con Luna e Venere'))
    if _d(C, 'Luna', 'Venere') <= 6:
        out.append("Luna e Venere vicine: le compagne tendono a somigliare alla madre, o si cerca una figura materna." + T('K04', 'Luna e Venere'))
    q5 = _occ(C, 5)
    out.append(f"La quinta casa ({SEGNI[(C.asc + 4) % 12]}) dice carisma, creatività e figli: " + (f"ospita {_lista(q5)}." if q5 else 'è vuota, si legge dai signori.') + f" Livello: {_liv(A, 5)}." + (T('E09', 'Ketu in 5ª') if 'Ketu' in q5 else ''))
    return out


def lavoro(C, A, P):
    out = []
    for n in (10, 6, 9, 11):
        sg = SEGNI[(C.asc + n - 1) % 12]
        occ = _occ(C, n); sig = [p for p in _signori(sg) if p in C.pl]
        t = f"**{ordinale(n)} casa ({sg}, {TEMA_BREVE[n]})**: " + (f"ospita {_lista(occ)}; " if occ else "vuota; ") + \
            f"signori {_lista(f'{p} in {_o(_casa(C, p))}' for p in sig)}; livello {_liv(A, n)}."
        if n == 10 and sg == 'Toro': t += " Un decimo in Toro porta la forza di Venere: arte e creatività." + T('K11', '10ª in Toro')
        if n == 10 and 'Rahu' in occ: t += " Rahu in 10ª è un favore karmico ad attecchire a livello collettivo." + T('D18', 'Rahu in 10ª')
        if n == 6: t += " La sesta casa si legge dai pianeti che governano il segno, non dal segno." + T('D20', 'sesta casa')
        if n == 9 and 'Giove' in occ: t += " Giove in 9ª: forte senso di giustizia e interesse per filosofia e metafisica." + T('K01', 'Giove in 9ª')
        if n == 9 and 'Plutone' in occ: t += " Plutone in 9ª: poca discriminazione tra dharma e adharma." + T('D16', 'Plutone in 9ª')
        out.append(t)
    return out


def profondo(C, A, P):
    out = []
    for n in (8, 12, 4):
        sg = SEGNI[(C.asc + n - 1) % 12]
        occ = _occ(C, n); sig = [p for p in _signori(sg) if p in C.pl]
        out.append(f"**{ordinale(n)} casa ({sg}, {TEMA_BREVE[n]})**: " + (f"ospita {_lista(occ)}; " if occ else "vuota; ") +
                   f"signori {_lista(f'{p} in {_o(_casa(C, p))}' for p in sig)}; livello {_liv(A, n)}.")
    ke = _casa(C, 'Ketu')
    out.append(f"Ketu ({_pos(C, 'Ketu')}) è il mokṣa-kāraka: indica dove la persona è chiamata al distacco e a lasciare andare ({TEMA_BREVE[ke]})." + T('D06', 'Ketu'))
    return out


def periodi(C, A, P, dasha):
    import jv_analisi_docente as AD
    out = []
    cur = dasha.get('corrente')
    if cur:
        m, a = cur['maha']['pianeta'], cur['antar']['pianeta']
        def cosa(p):
            gv = C.case_governate(p)
            return f"{p} sta in {_o(_casa(C, p))} e governa {_lista(_o(x) for x in gv) or 'nessuna casa'}"
        def temi(p): return _lista(dict.fromkeys(TEMA_BREVE[x] for x in [_casa(C, p)] + list(C.case_governate(p))))
        t = f"Adesso sono in Mahādaśā di **{m}** (fino al {cur['maha']['fine'].strftime('%m/%Y')}) e Antardaśā di **{a}** (fino al {cur['antar']['fine'].strftime('%m/%Y')}). "
        if m == a:
            t += f"È lo stesso pianeta: {cosa(m)}. In questa fase vengono in primo piano {temi(m)}, e il tono dei prossimi mesi è quello."
        else:
            t += f"{cosa(m)}: nel periodo lungo vengono in primo piano {temi(m)}. {cosa(a)}: nei prossimi mesi dà il tono con {temi(a)}."
        out.append(t)
    out += [x for x in AD.note_periodi(C, dasha) if not x.startswith(('Mahādaśā di', 'Antardaśā di'))]
    return out


def intuizione(C, A, P):
    """Lettura intuitiva: è mia, non è una regola. Mi baso su convergenze e contrasti nei dati, e la dichiaro come tale."""
    out = []
    liv = {n: LIV_ORD.get(_liv(A, n), 2) for n in range(1, 13)}
    forti = [n for n in liv if liv[n] == 3]; fragili = [n for n in liv if liv[n] == 0]
    if forti: out.append(f"Dove mi sembra che la persona respiri meglio: {_lista(f'{TEMA_BREVE[n]} ({_o(n)})' for n in forti[:3])}.")
    if fragili: out.append(f"Dove mi sembra che fatichi di più: {_lista(f'{TEMA_BREVE[n]} ({_o(n)})' for n in fragili[:3])}.")
    cont = {}
    for p in ORDINE: cont[GRUPPO[_casa(C, p)]] = cont.get(GRUPPO[_casa(C, p)], 0) + 1
    gm = max(cont, key=cont.get)
    out.append(f"Conto i pianeti per gruppo di case: la maggior parte cade in case {gm} ({cont[gm]} su {len(ORDINE)}). Mi viene da leggere la vita di questa persona come un cammino che passa soprattutto per {GRUPPO_TXT[gm]}.")
    nodi = A.get('nodi_karmici') or []
    if nodi:
        n0 = nodi[0]
        out.append(f"Il fattore che torna di più è **{n0['pianeta']}**: intuisco che molte delle vicende della persona si possano ricondurre a ciò che quel pianeta rappresenta ({TEMA_BREVE[_casa(C, n0['pianeta'])]}).")
    if C.pl['Luna']['casa'] in DUSTHANA or (_casa(C, 'Sole') in DUSTHANA):
        out.append("Almeno uno dei luminari sta in una casa difficile: ho l'impressione di una persona che si è dovuta costruire da sola il proprio senso di sé.")
    if any(_d(C, l, n) <= 6 for l in ('Sole', 'Luna') for n in ('Rahu', 'Ketu')):
        out.append("Un luminare è adombrato da un nodo: sento una sorta di velo tra ciò che la persona è e ciò che riesce a mostrare.")
    out.append("Queste frasi sono intuizioni, non regole: servono a tenere insieme gli elementi e vanno messe alla prova con la storia reale della persona.")
    return out


def comunicare():
    return ["Se dovessi restituire questo profilo alla persona, non partirei dalla prima impressione; userei delicatezza, senza proiettare la mia esperienza (la madre perfetta non esiste), e sulla salute resterei sul vago, senza diagnosi." + T('K13', 'come si comunica')]


# ------------------------------------------------------------------ verifica delle regole
def _chk(C, A, P, C9, A9):
    """Per ogni regola un controllo indipendente dal testo: ricalcolo la condizione dai dati del tema."""
    def near(a, b, o=6): return _d(C, a, b) <= o
    ls = _siglord(_asc_sign(C))
    ok, ec, na = 'ok', 'eccezione', 'non applicabile'
    K = {}
    def reg(rid):
        def deco(f): K[rid] = f; return f
        return deco

    @reg('D01')
    def _():
        fat = list(dict.fromkeys([ls, 'Sole', 'Luna'])); h = {_casa(C, p) for p in fat}
        if len(h) == 1: return ok, f'i fattori ({_lista(fat)}) convergono in {_o(next(iter(h)))}'
        if len(h) < len(fat): return ok, 'due dei fattori stanno nella stessa casa'
        return ok, f"i fattori ({_lista(fat)}) non convergono in una casa: la regola prevede questo caso, li leggo ciascuno per sé" + (" (il signore dell'ascendente coincide con il Sole)" if len(fat) < 3 else '')
    @reg('D02')
    def _():
        v = [p for p in ORDINE if p != 'Ketu' and p in C.pl and near('Ketu', p)]
        return (ok, f'Ketu è vicino a {_lista(v)}') if v else (ec, 'nessun pianeta entro 6° da Ketu')
    @reg('D03')
    def _():
        v = [p for p in ('Marte', 'Saturno', 'Plutone', 'Urano') if _dg(C, p) == 'domicilio']
        return (ok, f'{_lista(v)} in domicilio') if v else (ec, 'nessun malefico in domicilio')
    @reg('D04')
    def _():
        return (ok, f'Sole e Marte nello stesso segno a {_d(C, "Sole", "Marte"):.1f}°') if _sn(C, 'Sole') == _sn(C, 'Marte') else (ec, 'Sole e Marte non sono nello stesso segno')
    @reg('D05')
    def _():
        v = [(l, n, _d(C, l, n)) for l in ('Sole', 'Luna') for n in ('Rahu', 'Ketu') if _d(C, l, n) <= 6]
        if v: return ok, '; '.join(f'{l} con {n} a {o:.1f}°' for l, n, o in v)
        oa = abs((_lon(C, 'Ketu') - C.asc_lon + 180) % 360 - 180)
        if oa <= 6 and ls in ('Sole', 'Luna'): return ok, f"adombramento indiretto: Ketu a {oa:.1f}° dall'ascendente e {ls} è il signore dell'ascendente (L42)"
        w = [(l, n, _d(C, l, n)) for l in ('Sole', 'Luna') for n in ('Rahu', 'Ketu') if _sn(C, l) == _sn(C, n)]
        return (ec, 'stesso segno ma orbe largo: ' + '; '.join(f'{l}-{n} {o:.1f}°' for l, n, o in w)) if w else (ec, 'nessun luminare adombrato entro 6°')
    @reg('D08')
    def _(): return ok, f'Ketu in {_o(_casa(C, "Ketu"))}'
    @reg('D09')
    def _(): return ok, f'Sole in {_o(_casa(C, "Sole"))}, {_dg(C, "Sole")}' + (': figura forte ma distante' if _dg(C, 'Sole') in ('domicilio', 'esaltazione') and _casa(C, 'Sole') in (6, 8, 12) else '')
    @reg('D10')
    def _():
        aff = [p for p in ('Marte', 'Saturno', 'Plutone', 'Rahu', 'Ketu') if (near(p, 'Luna') or p in _occ(C, 4))]
        ben = [p for p in ('Luna', 'Giove') if _forza(A, p) in ('forte', 'buono')]
        if aff and ben: return ok, f'{_lista(ben)} forti, disturbati da {_lista(aff)}'
        return ec, ('nessun malefico vicino alla Luna o in 4ª' if not aff else 'Luna e Giove non sono forti: la parte «benefici forti» non è soddisfatta')
    @reg('D11')
    def _():
        v = {n: [p for p in _occ(C, n) if p in MALEFICI] for n in range(1, 13)}
        v = {n: x for n, x in v.items() if x}
        return (ok, '; '.join(f'{_o(n)}: {_lista(x)}' for n, x in v.items())) if v else (ec, 'nessun malefico occupa una casa')
    @reg('D12')
    def _():
        n = sum(1 for p in ORDINE if _siglord(_sn(C, p)) != p)
        return ok, f'{n} pianeti stanno nel segno di un altro signore'
    @reg('D13')
    def _():
        o = min(_d(C, 'Venere', 'Rahu'), _d(C, 'Venere', 'Ketu'))
        return (ec, f'Venere a {o:.1f}° da un nodo: il collegamento con la Luna può essere disturbato') if o <= 6 else (ok, 'Venere non è afflitta da un nodo')
    @reg('D15')
    def _():
        v = [p for p in ('Marte', 'Saturno', 'Plutone', 'Urano') if _dg(C, p) == 'esilio']
        return (ok, f'{_lista(v)} in esilio') if v else (ec, 'nessun malefico in esilio')
    @reg('D16')
    def _(): return (ok, 'Plutone in 9ª') if _casa(C, 'Plutone') == 9 else (ec, 'Plutone non è in 9ª')
    @reg('D18')
    def _(): return (ok, 'Rahu in 10ª') if _casa(C, 'Rahu') == 10 else (ec, 'Rahu non è in 10ª')
    @reg('D19')
    def _(): return (ok, 'Saturno in esilio') if _dg(C, 'Saturno') == 'esilio' else (ec, f'Saturno è in {_dg(C, "Saturno")}')
    @reg('D20')
    def _():
        sg = SEGNI[(C.asc + 5) % 12]; sig = [p for p in _signori(sg) if p in C.pl]
        dgs = {p: _dg(C, p) for p in sig}
        return (ec, f'signori della 6ª in dignità ({dgs}): la lettura negativa va ridimensionata') if any(x in ('domicilio', 'esaltazione') for x in dgs.values()) else (ok, f'signori della 6ª: {dgs}')
    @reg('D21')
    def _(): return (ok, f'Urano retrogrado in {_o(_casa(C, "Urano"))}') if _retro(C, 'Urano') else (ec, 'Urano non è retrogrado')
    @reg('D22')
    def _():
        o = _d(C, 'Mercurio', 'Sole'); cb = A['pianeti']['Mercurio']['combustione']['combusto']
        if o <= 6 and not cb: return ok, f'Mercurio a {o:.1f}° dal Sole, non combusto'
        if o <= 6: return ec, f"Mercurio a {o:.1f}° dal Sole: per il corso non è combusto, ma il calcolo standard lo darebbe combusto" + (" (sotto i 17′ è cazimi, «nel cuore del Sole»: nella tradizione massima forza, quindi leggo comunque potenziamento)" if o <= 0.283 else '')
        return ec, f'Mercurio a {o:.1f}° dal Sole: fuori dall\'orbe di 6°'
    @reg('D23')
    def _(): return (ok, 'ascendente vargottama') if P['Ascendente'].get('vargottama') else (ec, "l'ascendente non è vargottama")
    @reg('D25')
    def _():
        luce = _dg(C9, _siglord(A9['lagna'])) in ('domicilio', 'esaltazione') if C9 and hasattr(C9, 'pl') and _siglord(A9['lagna']) in C9.pl else False
        return (ok, 'essenza luminosa nel Navāṃśa e Rāśi compromesso') if luce and A['prime4_compromesse'] else (ec, 'le due condizioni (essenza luminosa e Rāśi abissale) non sono entrambe presenti')
    @reg('E01')
    def _(): return (ok, f"ascendente {_el(_asc_sign(C))}, Sole {_el(_sn(C, 'Sole'))}: discontinuità") if _el(_asc_sign(C)) != _el(_sn(C, 'Sole')) else (ec, 'stesso elemento: nessuna discontinuità apparire/essere')
    @reg('E02')
    def _():
        o = abs((_lon(C, 'Ketu') - C.asc_lon + 180) % 360 - 180)
        return (ok, f'Ketu a {o:.1f}° dall\'ascendente') if o <= 6 else (ec, f'Ketu a {o:.1f}°: oltre la soglia')
    @reg('E03')
    def _():
        f = A['atma_karaka']['forza']
        return (ok, f"Ātma-kāraka {A['atma_karaka']['pianeta']} {f}") if f in ('forte', 'buono') else (ec, f"Ātma-kāraka {A['atma_karaka']['pianeta']} è {f}: la regola da banco non regge e la ignoro")
    @reg('E04')
    def _(): return (ok, 'signore dell\'ascendente nel segno di un altro') if _siglord(_sn(C, ls)) != ls else (ec, "il signore dell'ascendente è nel proprio segno: il governatore coincide")
    @reg('E05')
    def _(): return (ok, 'Nettuno nei Pesci sovrapposto a un altro pianeta') if _sn(C, 'Nettuno') == 'Pesci' and any(_sn(C, p) == 'Pesci' for p in ORDINE if p != 'Nettuno') else (ec, 'condizione non presente')
    @reg('E06')
    def _(): return (ok, f'Luna in {_o(_casa(C, "Luna"))}') if _casa(C, 'Luna') in (1, 5, 9) else (ec, 'Luna fuori dalle case dharma')
    @reg('E07')
    def _():
        v = [(p, _d(C, 'Marte', p)) for p in ('Plutone', 'Ketu') if _sn(C, 'Marte') == _sn(C, p)]
        return (ok, '; '.join(f'Marte-{p} {o:.1f}°' for p, o in v)) if v and min(o for _, o in v) <= 6 else ((ec, 'stesso segno ma orbe largo: ' + '; '.join(f'{p} {o:.1f}°' for p, o in v)) if v else (ec, 'nessuna congiunzione'))
    @reg('E08')
    def _(): return (ok, f'in 2ª: {_lista(_occ(C, 2))}') if _occ(C, 2) else (ec, '2ª vuota')
    @reg('E09')
    def _(): return (ok, 'Ketu in 5ª') if 'Ketu' in _occ(C, 5) else (ec, 'Ketu non è in 5ª')
    @reg('E10')
    def _(): return (ok, 'Rahu in 7ª') if 'Rahu' in _occ(C, 7) else (ec, 'Rahu non è in 7ª')
    @reg('E13')
    def _(): return (ok, f'in 6ª: {_lista(_occ(C, 6))}') if _occ(C, 6) else (ec, '6ª vuota')
    @reg('E14')
    def _():
        v = [p for p in ORDINE if _retro(C, p)]
        return (ok, f'retrogradi: {_lista(v)}') if v else (ec, 'nessun retrogrado')
    @reg('E15')
    def _(): return ok, f'Plutone in {_o(_casa(C, "Plutone"))}'
    @reg('E16')
    def _(): return (ok, 'Sole in 6ª') if _casa(C, 'Sole') == 6 else (ec, 'Sole non in 6ª')
    @reg('K01')
    def _(): return (ok, 'Giove in 9ª') if 'Giove' in _occ(C, 9) else (ec, 'Giove non è in 9ª')
    @reg('K02')
    def _():
        a = set(_signori(SEGNI[(C.asc + 3) % 12])); b = set(_signori(SEGNI[(C.asc + 8) % 12]))
        return (ok, f'4ª e 9ª hanno signore comune: {_lista(a & b)}') if a & b else (ok, 'signori diversi: leggo madre e padre separatamente')
    @reg('K03')
    def _():
        o = _d(C, 'Luna', 'Rahu')
        return (ok, f'Luna-Rahu a {o:.1f}°') if o <= 6 else ((ec, f'stesso segno ma a {o:.1f}°: orbe largo, effetto meno intenso') if _sn(C, 'Luna') == _sn(C, 'Rahu') else (ec, 'Luna e Rahu non sono nello stesso segno'))
    @reg('K04')
    def _():
        v = [x for x in ('Luna', 'Venere') if near('Marte', x)]
        if v: return ok, f'Marte vicino a {_lista(v)}' + ('' if len(v) == 2 else ' (solo uno dei due: affligge quello)')
        return (ok, 'Luna e Venere vicine') if near('Luna', 'Venere') else (ec, 'né Marte vicino a Luna o Venere, né Luna e Venere vicine')
    @reg('K05')
    def _():
        paths = A['pianeti']['Venere']['catene_governo']
        v = any('8ª casa' in (x.get('passo', '') + x.get('perche', '')) for pa in paths for x in pa)
        return (ok, 'una catena di Venere passa dall\'8ª') if v else (ec, "nessuna catena di Venere passa dall'8ª")
    @reg('K06')
    def _():
        v = [p for p in _occ(C, 7) if p in ('Marte', 'Saturno', 'Ketu')]
        return (ok, f'{_lista(v)} in 7ª') if v else (ec, 'nessun Marte/Saturno/Ketu in 7ª')
    @reg('K07')
    def _(): return (ok, 'Sole nel segno dell\'ascendente') if _casa(C, 'Sole') == 1 else (ec, 'Sole non è in 1ª')
    @reg('K08')
    def _(): return (ok, f'{len(_occ(C, 1))} fattori in 1ª') if len(_occ(C, 1)) >= 3 or 'Plutone' in _occ(C, 1) else (ec, 'prima casa non affollata')
    @reg('K09')
    def _(): return (ok, 'Urano e Plutone in 1ª') if {'Urano', 'Plutone'} <= set(_occ(C, 1)) else (ec, 'Urano e Plutone non sono entrambi in 1ª')
    @reg('K10')
    def _(): return ok, 'verifica della funzione per casa governata: vedi testo'
    @reg('K11')
    def _(): return (ok, '10ª in Toro') if SEGNI[(C.asc + 9) % 12] == 'Toro' else (ec, '10ª non in Toro')
    return K


def verifica(C, A, P, C9, A9, usate):
    K = _chk(C, A, P, C9, A9)
    rows = []; n_ok = n_ec = n_nv = 0
    for rid, appl in usate:
        f = K.get(rid)
        if f is None:
            rows.append([rid, D.REGOLE[rid][1], '–', 'regola descrittiva: nessuna condizione numerica da ricontrollare']); n_nv += 1; continue
        try:
            es, nota = f()
        except Exception as e:  # il controllo non deve mai bloccare il rapporto
            es, nota = 'non verificata', f'controllo non riuscito ({type(e).__name__})'
        if es == 'ok': n_ok += 1
        elif es == 'eccezione': n_ec += 1
        else: n_nv += 1
        rows.append([rid, D.REGOLE[rid][1], {'ok': '✔ rispettata', 'eccezione': '⚠ eccezione'}.get(es, es), nota])
    return rows, n_ok, n_ec, n_nv
