"""Analisi completa come la fa il docente: tutte le posizioni, i pianeti, le case, le dipendenze e le relazioni.

Nessun punteggio: si descrive cosa c'è, chi governa cosa, dove porta ogni catena e quali regole del docente si applicano.
Le regole E (esempio di Pistoia, lezioni 42–46) e K (Keanu Reeves, lezione 47) si aggiungono alle D01–D25 di jv_docente.
"""
import jv_rules as R
from jv_calc import SEGNI
from jv_analyze import ORDINE, ordinale, dist
import jv_docente as D
from jv_docente import T, _o, _lista, _sn, _dg, _retro, _casa, _signori, _siglord, TEMA_BREVE, DUSTHANA

ELEM = {'Ariete': 'fuoco', 'Leone': 'fuoco', 'Sagittario': 'fuoco', 'Toro': 'terra', 'Vergine': 'terra', 'Capricorno': 'terra',
        'Gemelli': 'aria', 'Bilancia': 'aria', 'Acquario': 'aria', 'Cancro': 'acqua', 'Scorpione': 'acqua', 'Pesci': 'acqua'}
MALEFICI = ('Marte', 'Saturno', 'Plutone', 'Rahu', 'Ketu')
FUNZIONE = {  # cosa fa un fattore in una casa (lezioni)
    'Marte': "distrugge ciò che è fermo e ostacola; come ogni malefico compromette anzitutto la casa in cui sta",
    'Saturno': "porta limite, distacco e conservazione; come malefico compromette la casa in cui sta",
    'Plutone': "inabissa e contrae; mette in luce l'ombra e il lato nascosto della casa",
    'Rahu': "oscura e dà illusione: ciò che la casa rappresenta si ammanta di falsità o desiderio smodato",
    'Ketu': "rompe per liberare (è Rudra, mokṣa-kāraka): distrugge la casa e la svuota, ma spinge al distacco",
    'Urano': "porta rotture improvvise e spinta a cambiare gli schemi",
    'Nettuno': "scioglie i confini e amplifica la sensibilità inconscia",
    'Sole': "illumina e dà ego; come ambivalente può bruciare la casa che abita",
    'Luna': "benefica: porta sensibilità, nutrimento ed empatia, se non è oscurata",
    'Giove': "benefico: espande e protegge ciò che la casa rappresenta",
    'Venere': "porta relazione, armonia e arte; il suo effetto dipende da chi la affligge",
    'Mercurio': "è riflettente: prende il carattere del pianeta a cui è vicino e porta comunicazione",
}


def _pos(C, p):
    d = C.pl[p]; t = f"{SEGNI[d['segno']]} {d['gradi']:.1f}°, {_o(d['casa'])}"
    dg = _dg(C, p)
    if dg in ('domicilio', 'esaltazione', 'esilio', 'caduta'): t += f", {dg}"
    if _retro(C, p): t += ", retrogrado" if d['stato'] == 'R' else ", RC (appena tornato diretto)"
    return t


def _vicini(C, p, orb=6.0):
    return [(q, o) for q, o in C.congiunzioni(p, orb)]


def _gov_case(C, p): return sorted(C.case_governate(p)) if p in C.pl else []


def _orbe(C, a, b): return dist(C.pl[a]['lon'], C.pl[b]['lon'])


def _stesso_seg(C, a, b): return a in C.pl and b in C.pl and C.pl[a]['segno'] == C.pl[b]['segno']


def _stesso_segno(C, a, b, orb=6.0):
    return a in C.pl and b in C.pl and C.pl[a]['segno'] == C.pl[b]['segno'] and _orbe(C, a, b) <= orb


# ====================================================================== LE DODICI CASE
def _occupanti_testo(C, n):
    occ = C.occupanti(n); out = []
    for p in occ:
        t = f"**{p}** ({_pos(C, p).split(', ', 1)[0]}"
        dg = _dg(C, p)
        if dg in ('domicilio', 'esaltazione', 'esilio', 'caduta'): t += f", {dg}"
        if _retro(C, p): t += ", ℞" if C.pl[p]['stato'] == 'R' else ", RC"
        t += f"): {FUNZIONE.get(p, '')}"
        out.append(t)
    return out


def _regole_casa(C, n):
    """Frasi del docente specifiche per casa e occupanti."""
    out = []; occ = C.occupanti(n)
    if n == 1:
        altri = [p for p in occ]
        if len(altri) >= 3: out.append(f"Molti fattori in 1ª ({_lista(altri)}): la nascita non passa inosservata." + T('K08', 'più fattori in 1ª'))
        if 'Plutone' in occ: out.append("Plutone in 1ª complica la casa: parto sofferto o rischio alla nascita, vāsanā profonde e ricorrenti, sguardo chirurgico su di sé e sugli altri, intolleranza all'ipocrisia." + T('K08', 'Plutone in 1ª'))
        if 'Urano' in occ and 'Plutone' in occ: out.append("Urano guidato da Plutone: spinta costante a rompere gli schemi, ribellione a un sistema che percepisce illusorio, rigidità anche verso di sé." + T('K09', 'Urano e Plutone in 1ª'))
        if 'Ketu' in occ: out.append("Ketu in 1ª: la natura fatica a emergere; reazioni dirompenti e imprevedibili." + T('E02', 'Ketu in 1ª'))
        if 'Sole' in occ: out.append("Sole e ascendente insieme: individualità forte e rigida." + T('K07', 'Sole in 1ª'))
    if n == 2:
        for p in occ:
            if p in ('Sole', 'Marte', 'Saturno', 'Ketu'): out.append(f"{p} in 2ª: infanzia turbolenta" + (" (Ketu qui è devastante)" if p == 'Ketu' else '') + "." + T('E08', f'{p} in 2ª'))
            if p == 'Plutone': out.append("Plutone in 2ª: isolamento forte nell'infanzia (orfanotrofi, case famiglia)." + T('E08', 'Plutone in 2ª'))
            if p == 'Rahu': out.append("Rahu in 2ª: illusione che nasconde la verità; legami familiari falsi, segreti, amanti." + T('E08', 'Rahu in 2ª'))
    if n == 5 and 'Ketu' in occ:
        out.append("Ketu in 5ª: il prana viene assorbito (vitalità bassa); possibili problemi con i figli, ad averli o la loro perdita: si guardano Giove, Mercurio e il Sole. Ketu rompe per liberare: spinta ascetica." + T('E09'))
    if n == 6:
        mal = [p for p in occ if p in ('Sole', 'Marte', 'Saturno', 'Plutone', 'Rahu', 'Ketu')]
        if mal:
            ch = []
            if 'Sole' in mal or 'Marte' in mal: ch.append("Maṇipūra, stomaco (fuoco)")
            if 'Plutone' in mal: ch.append("Svādhiṣṭhāna, organi riproduttivi")
            if 'Marte' in mal: ch.append("testa e occhi")
            if 'Sole' in mal: ch.append("cuore")
            out.append(f"{_lista(mal)} in 6ª: routine, capacità di sacrificio e di reggere la fatica, ambizione. Sulla salute non si diagnostica: si indicano solo i chakra dove si accumulano tossine ({'; '.join(ch)}), restando vaghi." + T('E13', f"{_lista(mal)} in 6ª") if ch else f"{_lista(mal)} in 6ª: routine e capacità di sacrificio." + T('E13'))
    if n == 7:
        mal = [p for p in occ if p in ('Marte', 'Saturno', 'Ketu')]
        if mal: out.append(f"{_lista(mal)} in 7ª: Kuja-doṣa. La casa dei legami è distrutta anche se il pianeta è nel proprio segno: difficoltà a mantenere legami di coppia e amicizie importanti." + T('K06', 'malefico in 7ª'))
        if 'Rahu' in occ: out.append("Rahu in 7ª: rapporti distruttivi e autodistruttivi (masochismo, sadismo); il nodo opposto in 1ª è interrelato." + T('E10'))
        lord7 = [L for L in _signori(C.segno_casa(7)) if L in C.pl]
        for L in lord7:
            if C.pl[L]['casa'] == 1 or _dg(C, L) == 'esilio':
                out.append(f"Il signore della 7ª ({L}) è {'in 1ª' if C.pl[L]['casa'] == 1 else 'in esilio'}: il disturbo nelle relazioni parte dal nativo." + T('K06', 'signore 7ª in 1ª/esilio'))
    if n == 9:
        if 'Giove' in occ: out.append("Giove in 9ª: forte senso di giustizia, interesse per filosofia e metafisica; lascito spirituale dal padre." + T('K01'))
        if 'Ketu' in occ: out.append("Ketu in 9ª: forte spinta spirituale, ma estrema." + T('E11', 'Ketu in 9ª'))
        comp = [p for p in occ if p in ('Rahu', 'Saturno', 'Urano')]
        if comp: out.append(f"{_lista(comp)} in 9ª: la discriminazione tra dharma e adharma è compromessa; rischio di farsi manipolare da falsi guru." + T('E11', 'nona compromessa'))
        if C.segno_casa(9) == 'Ariete': out.append("Nona in Ariete: spiritualità guerriera e individualista; non segue religioni «amore e pace» e deve smascherare l'ipocrisia prima su di sé." + T('E11', 'nona in Ariete'))
    if n == 10 and C.segno_casa(10) == 'Toro':
        out.append("Decima in Toro: porta la forza di Venere, arte in tutte le sue forme (musica, pittura, recitazione)." + T('K11'))
    if any(p == 'Plutone' for p in occ) and n not in (1,):
        out.append(f"Plutone in {_o(n)}: evidenzia il lato nascosto e insidioso di ciò che la casa rappresenta." + T('E15'))
    return out


def lettura_case(C, A, d9=False):
    """Una sezione per ogni casa: significato, occupanti, signori e dipendenze, relazioni."""
    M = []
    for n in range(1, 13):
        sg = C.segno_casa(n); nat = SEGNI[n - 1]; info = R.CASE[n]; a = A['case'][n]
        M.append(f"### {_o(n).capitalize()} · {sg}" + (f" — {info['sanscrito']}" if info['sanscrito'] not in ('', '—') else ''))
        etichette = [f"gruppo {R.GRUPPO[n]} ({ELEM[nat]})"]
        if n in R.KENDRA: etichette.append('kendra')
        if n in R.TRIKONA: etichette.append('trikoṇa')
        if n in R.DUSTHANA: etichette.append('dusthāna')
        M.append(f"*{', '.join(etichette)}.* {info['significato']}\n")
        # occupanti
        occ = _occupanti_testo(C, n)
        if occ:
            M.append("- **Chi la abita.** " + '. '.join(x.rstrip('.') for x in occ) + "." + (" Come ogni malefico, distrugge anzitutto la casa in cui sta." + T('D11') if any(p in MALEFICI for p in C.occupanti(n)) else ''))
        else:
            M.append("- **Chi la abita.** Nessuno: la casa si legge dai suoi signori.")
        extra = _regole_casa(C, n)
        for x in extra: M.append("- " + x)
        # signori e cosignificatore
        l_seg = [L for L in _signori(sg) if L in C.pl]
        l_nat = [L for L in _signori(nat) if L in C.pl and L not in l_seg]
        righe = []
        for L in l_seg:
            h = _casa(C, L)
            r = f"**{L}**, signore del segno {sg}, sta in {_pos(C, L)}"
            r += f": la casa si collega a *{TEMA_BREVE[h]}*" if h != n else ": è nella casa stessa"
            if h in DUSTHANA and h != n: r += " (casa dusthāna: il signore porta lì la casa)"
            viciniL = [f"{q} ({o:.1f}°)" for q, o in _vicini(C, L) if q in MALEFICI or q in ('Sole', 'Luna', 'Giove', 'Venere')]
            if viciniL: r += f"; vicino a {_lista(viciniL)}"
            righe.append(r)
        for L in l_nat:
            h = _casa(C, L)
            righe.append(f"**{L}**, cosignificatore (segno naturale {nat}), sta in {_pos(C, L)}: aggiunge *{TEMA_BREVE[h]}*")
        if righe: M.append("- **Signori.** " + '; '.join(righe) + ".")
        # dipendenza (signore del segno in cui sta il signore) – D12
        dip = {}
        for L in l_seg[:2]:
            sgL = _sn(C, L)
            for g in [g for g in _signori(sgL) if g != L and g in C.pl]:
                dip.setdefault((g, sgL), []).append(L)
        dip_t = [f"{_lista(Ls)} {'sta' if len(Ls) == 1 else 'stanno'} nel segno {sgL}, governato da {g} ({_pos(C, g)}): {g} {'li' if len(Ls) > 1 else 'lo'} governa" + (", ed essendo malefico " + ('li ombreggia' if len(Ls) > 1 else 'lo ombreggia') if g in MALEFICI or g == 'Sole' else '') for (g, sgL), Ls in dip.items()]
        if dip_t: M.append("- **Dipendenze.** " + '; '.join(dip_t) + "." + T('D12'))
        # complementare e aspetti
        comp = (n + 5) % 12 + 1
        oc = C.occupanti(comp)
        M.append(f"- **Relazioni.** Complementare: {_o(comp)} ({C.segno_casa(comp)}), " + (f"con {_lista(oc)}" if oc else "vuota") + T('E12', 'coppia complementare')
                 + (f". Aspetti ricevuti (BPHS): {_lista(f'{x['da']} ({x['aspetto']}ª)' for x in a['aspetti_ricevuti'])}" if a['aspetti_ricevuti'] else '') + ".")
        M.append(f"- **Quadro.** {a['livello'].capitalize()}" + (f"; {'; '.join(a['note'])}" if a['note'] else '') + ".\n")
    return M


# ====================================================================== I PIANETI UNO PER UNO
def lettura_pianeti(C, A):
    M = []
    for p in ORDINE:
        if p not in C.pl: continue
        a = A['pianeti'][p]; d = C.pl[p]
        M.append(f"### {p}")
        riga = f"{_pos(C, p)} · natura: {R.NATURA[p]}"
        M.append(f"**Posizione.** {riga}. " + (a['dignita_testo'] if a['dignita'] not in ('neutro', 'nd') else '') + (f" {'; '.join(a['divergenze_bphs'])}." if a['divergenze_bphs'] else ''))
        gov = _gov_case(C, p)
        if gov:
            M.append(f"**Governa** {_lista(_o(h) + ' (' + C.segno_casa(h) + ')' for h in gov)}: porta in {_o(d['casa'])} l'influsso di quelle case, e viceversa quelle case dipendono da dove sta.")
        else:
            M.append("**Governa** nessun segno: è un punto focale (nodo).")
        sig = [x for x in a['signore_del_segno']]
        for x in sig: M.append(f"**Signore del segno in cui sta.** {x['pianeta']} ({x['dove']}): {x['influenza']}." + T('D12'))
        ch = a['catena_dispositori']
        if ch['percorso']:
            M.append("**Catena dei signori.** " + ' → '.join(f"{x['da']} ({x['segno']})" for x in ch['percorso']) + (f" → **{ch['finale']}** (fattore finale)" if ch['finale'] else f" → ciclo ({' → '.join(ch['ciclo'] + [ch['ciclo'][0]])})") + ".")
        v = _vicini(C, p)
        if v: M.append("**Vicino a** " + _lista(f"{q} ({o:.1f}°{', piena' if o <= 3 else ''})" for q, o in v) + ".")
        osc = [x['testo'] for x in A['oscuramenti'] if p in (x['nodo'], x['luminare'])]
        if osc: M.append("**Oscuramento.** " + '; '.join(osc) + "." + T('D05'))
        if a['aspetti_ricevuti']: M.append("**Aspetti ricevuti** (BPHS): " + _lista(f"{x['da']} ({x['aspetto']}ª)" for x in a['aspetti_ricevuti']) + ".")
        cb = a['combustione']
        if cb and cb['combusto'] and p != 'Mercurio': M.append(f"**Combusto** dal Sole ({cb['orbe']}°).")
        if p == 'Mercurio' and cb and cb['combusto']: M.append("**Vicino al Sole**: non è combusto, prende e amplifica i caratteri solari." + T('D22'))
        if _retro(C, p):
            if d['stato'] == 'R': M.append(f"**Retrogrado.** Non funziona come dovrebbe: {'essendo benefico diventa in parte malefico' if R.NATURA[p] == 'benefico' else 'essendo malefico è più malefico' if p in MALEFICI or R.NATURA[p] == 'dirompente' else 'la sua manifestazione è alterata'}; alterna picchi e cadute in modo discontinuo e porta la forza retrograda in ogni suo daśā. Agisce su {_lista(_o(h) for h in gov) or _o(d['casa'])} e su {_o(d['casa'])}." + T('E14', f'{p} retrogrado'))
            else: M.append("**RC**: ha appena finito il movimento retrogrado; si porta dietro il movimento precedente e alterna apertura e chiusura; karma in esaurimento." + T('E14', f'{p} RC'))
        f = a['forza']['fattori']
        M.append("**Forza.** " + a['forza']['livello'].capitalize() + ": " + '; '.join(x['testo'] for x in f[:5]) + ".\n")
    return M


# ====================================================================== RELAZIONI E DIPENDENZE
def lettura_relazioni(C, A):
    M = []
    L = _siglord(SEGNI[C.asc])
    # governatore generale
    sgL = _sn(C, L); gov = [g for g in _signori(sgL) if g != L and g in C.pl]
    M.append("### Il governatore generale\n")
    if gov:
        g = gov[0]
        vic = [f"{q} ({_dg(C, q)})" for q, o in _vicini(C, g) if _dg(C, q) in ('domicilio', 'esaltazione')]
        t = f"Il signore dell'ascendente, {L}, sta in {_pos(C, L)}, nel segno di {g}: {g} lo adombra (è {L} a essere a casa di {g}). {g} sta in {_pos(C, g)}."
        if vic: t += f" Vicino a {g} c'è {_lista(vic)}, che ne condiziona le case."
        M.append(t + T('E04'))
    else:
        M.append(f"Il signore dell'ascendente, {L}, sta nel proprio segno ({_pos(C, L)}): governa se stesso e non è adombrato." + T('E04'))
    M.append('')
    # gruppi
    M.append("### Le case per gruppo (puruṣārtha)\n")
    for g, nome in (('dharma', 'fuoco'), ('artha', 'terra'), ('kama', 'aria'), ('moksha', 'acqua')):
        hs = [n for n in range(1, 13) if R.GRUPPO[n] == g]
        det = []
        for n in hs:
            oc = C.occupanti(n)
            det.append(f"{_o(n)} ({C.segno_casa(n)}): {_lista(oc) if oc else 'vuota'}; {A['case'][n]['livello']}")
        M.append(f"- **{g.capitalize()}** ({nome}): " + ' · '.join(det) + ".")
    M.append("\nLe case dello stesso gruppo sono collegate: se una è compromessa le altre ne risentono. La 6ª e la 12ª attingono forza dall'8ª; la 12ª è l'unica mokṣa-kāraka." + T('E12') + "\n")
    # complementari
    M.append("### Le coppie complementari\n")
    for n in range(1, 7):
        m = n + 6
        M.append(f"- **{_o(n)} / {_o(m)}** ({C.segno_casa(n)} / {C.segno_casa(m)}): {_lista(C.occupanti(n)) or 'vuota'} / {_lista(C.occupanti(m)) or 'vuota'}; {A['case'][n]['livello']} / {A['case'][m]['livello']}.")
    M.append('')
    # dipendenze
    M.append("### Le dipendenze tra case\n")
    for x in A['dipendenze']:
        M.append(f"- {_o(x['casa'])} dipende dalla {_o(x['dipende_da'])}: {x['nota']} (oggi {x['stato_casa']} / {x['stato_origine']}).")
    if A['prime4_compromesse']: M.append(f"\nCase tra le prime quattro in difficoltà: {_lista(_o(n) for n in A['prime4_compromesse'])}: la 5ª ne risente.")
    M.append('')
    # catene di governo del partner
    # nodi karmici
    M.append("### Dove convergono le tendenze (nodi karmici)\n")
    M.append("Si parte da molte tendenze, anche contrastanti: seguendo i passaggi giusti diventano due o tre nodi karmici da cui si dipana il resto." + T('K13') + "\n")
    for x in A['nodi_karmici'][:4]:
        M.append(f"- **{x['pianeta']}** — " + '; '.join(x['motivi'][:5]) + ".")
    ecl = A['eclissi']
    if ecl:
        M.append("\n**Eclissi.** " + ' '.join(f"{e['luminare']} con {e['nodo']} ({e['tipo']}, {e['orbe']}°): {e['intensita']}." for e in ecl) + T('D05'))
    return M


# ====================================================================== REGOLE DALLE LEZIONI 42–47 (profilo aggiuntivo)
def profilo_aggiuntivo(C, A, P):
    """Applica E01–E14 e K01–K11 al Rāśi. Ritorna lista di paragrafi."""
    out = []
    asc = SEGNI[C.asc]
    # E01 apparire / essere
    sole = C.pl['Sole']
    if sole['segno'] != C.asc and 'Sole' in C.pl:
        t = f"L'ascendente ({asc}) è come la persona si percepisce davvero; il Sole in {_sn(C, 'Sole')} ({_o(sole['casa'])}) è il biglietto da visita: gli altri la vedono {_sn(C, 'Sole')}."
        if ELEM[_sn(C, 'Sole')] != ELEM[asc]: t += f" {ELEM[asc].capitalize()} dentro e {ELEM[_sn(C, 'Sole')]} fuori: c'è discontinuità tra apparire ed essere."
        out.append(t + T('E01'))
    # E02 Ketu all'ascendente
    if 'Ketu' in C.pl and C.pl['Ketu']['segno'] == C.asc:
        o = dist(C.pl['Ketu']['lon'], C.asc_lon)
        if o <= 6:
            t = f"Ketu è a {o:.1f}° dall'ascendente ({'congiunzione piena' if o <= 3 else 'congiunzione vedica'}): la natura fatica a emergere, la rabbia può essere dirompente e imprevedibile, e nel periodo di Ketu c'è maggiore esposizione a eventi improvvisi e incidenti."
            if _siglord(asc) == 'Sole': t += " Il signore dell'ascendente è il Sole: Ketu lo eclissa."
            out.append(t + T('E02', f'Ketu a {o:.1f}° dall’ascendente'))
    # E03 atma karaka
    ak = A['atma_karaka']; akp = ak['pianeta']; lord = [g for g in _signori(_sn(C, akp)) if g != akp and g in C.pl]
    deb = ak['forza'] in ('debole', 'compromesso') or (lord and lord[0] in MALEFICI + ('Sole',) and A['pianeti'][lord[0]]['forza']['livello'] in ('forte', 'buono') and A['pianeti'][akp]['forza']['livello'] != 'forte')
    if deb:
        out.append(f"Il pianeta più alto in grado è **{akp}** ({ak['gradi']}°), ma non è forte di per sé" + (f" (sta nel segno di {lord[0]})" if lord else '') + ": la regola da banco dell'Ātma-kāraka qui non regge e non va presa come indicatore dell'anima." + T('E03', f'Ātma-kāraka {akp} debole'))
    else:
        out.append(f"Il pianeta più alto in grado (Ātma-kāraka) è **{akp}** ({ak['gradi']}°), {ak['forza']}: qui la regola regge. I nodi non contano come Ātma-kāraka; l'ascendente del Navāṃśa pesa di più." + T('E03', f'Ātma-kāraka {akp}'))
    # E05 Nettuno/Saturno
    if 'Nettuno' in C.pl and _dg(C, 'Nettuno') == 'domicilio':
        v = [q for q, o in _vicini(C, 'Nettuno')]
        t = "Nettuno è in domicilio nei Pesci: amplifica la Luna (l'acqua)"
        if v: t += f" e si sovrappone a {_lista(v)}"
        t += ": sensibilità inconscia e permeabile, perdita di confini, umore che cambia."
        if C.pl.get('Saturno') and _sn(C, 'Saturno') == 'Pesci': t += " Saturno nei Pesci non è una buona posizione: il distacco di Saturno nell'acqua emotiva."
        out.append(t + T('E05'))
    elif 'Saturno' in C.pl and _sn(C, 'Saturno') == 'Pesci':
        out.append("Saturno nei Pesci non è una buona posizione: il distacco di Saturno nell'acqua emotiva." + T('E05', 'Saturno nei Pesci'))
    # E06 Luna
    lu = C.pl['Luna']
    if lu['casa'] in (1, 5, 9):
        t = f"La Luna è in {_o(lu['casa'])}, una casa dharma: è centrale e mitiga il resto del tema."
        if 12 in _gov_case(C, 'Luna'): t += " Governa la 12ª (mokṣa): la via di liberazione passa dalla Luna, cioè dall'energia lunare di empatia e sensibilità."
        out.append(t + T('E06'))
    # E07
    def _tier(o): return 'molto vicini' if o <= 3 else 'vicini' if o <= 6 else 'nello stesso segno, orbe largo'
    if _stesso_seg(C, 'Marte', 'Plutone'): out.append(f"Marte e Plutone insieme ({_orbe(C, 'Marte', 'Plutone'):.1f}°, {_tier(_orbe(C, 'Marte', 'Plutone'))}): sessualità forte e strategica, manipolatrice; Plutone oscura le intenzioni che Marte da solo lascerebbe percepire." + T('E07', 'Marte+Plutone'))
    if _stesso_seg(C, 'Marte', 'Ketu'): out.append(f"Marte e Ketu insieme ({_orbe(C, 'Marte', 'Ketu'):.1f}°, {_tier(_orbe(C, 'Marte', 'Ketu'))}): se nulla mitiga, violenza senza maschera." + T('E07', 'Marte+Ketu'))
    # K03 Luna con Rahu, K04
    if _stesso_seg(C, 'Luna', 'Rahu'):
        o = _orbe(C, 'Luna', 'Rahu'); forza = 'molto vicini' if o <= 3 else 'vicini' if o <= 6 else 'stesso segno, orbe largo: effetto presente ma meno intenso'
        out.append(f"Luna con Rahu a {o:.1f}° ({forza}): eclisse lunare. Empatia ed emotività oscurate, tendenza depressiva, illusione, distacco freddo verso chi sta intorno; la madre è centrale, con un legame morboso che toglie obiettività. Nei periodi di Rahu il rischio depressivo è più forte." + T('K03'))
    mv = []
    if _stesso_segno(C, 'Marte', 'Luna'): mv.append('Luna')
    if _stesso_segno(C, 'Marte', 'Venere'): mv.append('Venere')
    if mv: out.append(f"Marte è vicino a {_lista(mv)}: afflige {'la madre e il partner insieme e le connette' if len(mv) == 2 else ('la madre' if mv[0] == 'Luna' else 'il partner')}." + T('K04', 'Marte vicino'))
    if C.pl['Luna']['segno'] == C.pl['Venere']['segno']: out.append("Luna e Venere vicine: le compagne tendono a somigliare alla madre; si cerca una figura materna." + T('K04', 'Luna+Venere'))
    # K02 genitori
    l4 = _siglord(C.segno_casa(4)); l9 = _siglord(C.segno_casa(9))
    t = f"Madre: 4ª in {C.segno_casa(4)}, signore {l4} in {_o(_casa(C, l4))}. Padre: 9ª in {C.segno_casa(9)}, signore {l9} in {_o(_casa(C, l9))}."
    if l4 == l9: t += f" Lo stesso pianeta, {l4}, governa entrambe: porta con sé i due genitori e, stando in {_o(_casa(C, l4))}, mostra come la famiglia entra nella vita."
    for p in C.occupanti(1):
        if p in MALEFICI + ('Urano',) and C.segno_casa(4) in [SEGNI[i] for i in range(12) if p in R.DOMICILIO[SEGNI[i]]]:
            t += f" {p} in 1ª governa il segno della 4ª: vincola il rapporto con la madre (poco istinto materno)."
    out.append(t + T('K02'))
    # K05 Venere
    paths = A['pianeti']['Venere']['catene_governo']
    via8 = [pa for pa in paths if any('8ª casa' in (x.get('passo', '') + x.get('perche', '')) for x in pa)]
    afl = [q for q in ('Marte', 'Rahu', 'Ketu') if _stesso_segno(C, 'Venere', q)]
    if via8 and afl:
        steps = [x for x in via8[0] if x.get('verso')]
        cat = ' → '.join(f"{x['passo']} (dentro {x['verso']})" for x in steps[:3])
        t = f"Venere, significatrice del partner, è vicina a {_lista(f'{q} ({_orbe(C, 'Venere', q):.1f}°)' for q in afl)}; la catena dei signori passa dall'8ª, la casa dei distacchi e dell'inconscio: {cat}. Il legame è esposto a perdita, distanza o separazione (nel tema il vissuto è lo stesso)."
        out.append(t + T('K05'))
    # K07
    if sole['casa'] == 1:
        t = "Sole e ascendente nello stesso segno: individualità forte e rigida, difficile da far cambiare idea."
        if lu['segno'] == SEGNI.index('Gemelli'): t += " La Luna in Gemelli (comunicativa, mediatrice) ammorbidisce molto."
        if lu['segno'] == SEGNI.index('Ariete'): t += " Con la Luna in Ariete sarebbe impossibile ragionarci."
        out.append(t + T('K07'))
    # K10 malefico funzionale
    for p in ('Marte', 'Saturno'):
        g = [h for h in _gov_case(C, p) if h in (1, 5, 9) and any(q in ('Giove', 'Luna') for q in C.occupanti(h))]
        if g: out.append(f"{p} è un malefico per natura, ma qui governa {_lista(_o(h) for h in g)} con un benefico dentro: per questo tema fa emergere il dharma pur portando rotture." + T('K10', f'{p} funzionale'))
    return out


# ====================================================================== PERIODI (K12) E LIMITI (K13)
def note_periodi(C, dasha):
    out = []
    mah = dasha['mahadasha']
    if len(mah) >= 2:
        out.append(f"Pianeti karmicamente potenti dal nakṣatra della Luna ({dasha['nakshatra']}): **{mah[0]['pianeta']}** (signore del nakṣatra, periodo di nascita) e **{mah[1]['pianeta']}** (il periodo che segue): confermano o aggiungono qualcosa alla lettura." + T('K12'))
    cur = dasha['corrente']
    if cur:
        for lab, x in (('Mahādaśā', cur['maha']), ('Antardaśā', cur['antar'])):
            p = x['pianeta']
            if p not in C.pl: continue
            gov = _gov_case(C, p)
            t = f"{lab} di **{p}**: porta in primo piano {_lista(_o(h) for h in gov) or 'i temi del nodo'} (le case che governa) e {_o(_casa(C, p))} (dove sta)."
            if C.pl[p]['stato'] == 'R': t += " È retrogrado dalla nascita: porta la forza retrograda ogni volta che entra in manifestazione." + T('E14', f'{p} retrogrado nel daśā')
            if p == 'Ketu': t += " Con Ketu: rotture improvvise e maggiore esposizione agli incidenti." + T('E02', 'periodo di Ketu')
            if p == 'Rahu' and _stesso_seg(C, 'Luna', 'Rahu'): t += " Con la Luna oscurata da Rahu il rischio depressivo è più forte." + T('K03', 'periodo di Rahu')
            out.append(t)
        out.append("I periodi maggiori si spalmano su anni (meno intensi), i minori su mesi sono come saette." + T('K12'))
    return out
