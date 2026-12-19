"""Generatore del rapporto (Markdown → DOCX) dal calcolo + analisi."""
import datetime as dt, os, subprocess, tempfile
import swisseph as swe
from jv_calc import SEGNI, PIANETI, NAKSHATRA, NAK_LORD, DASHA_YEARS, dms, calc_navamsha
import jv_rules as R
import jv_lettura as LT
from jv_analyze import ORDINE, CLASSICI, carta_da_calcolo, vimshottari, ordinale

def cs(n): return f'{n}ª casa'
def in_cs(n): return f'in {n}ª casa'
def pct(x): return f'{x:.1f}°'
def stato_txt(st):
    return {'R': 'retrogrado (R)', 'RC': 'RC', 'R(nodo)': 'moto medio dei nodi', '': 'diretto'}.get(st, st)
def segno_sole_tropicale(calc):
    swe.set_sid_mode(swe.SIDM_FAGAN_BRADLEY)  # irrilevante: si legge il tropicale
    r, _ = swe.calc_ut(calc['input']['jd'], swe.SUN, swe.FLG_MOSEPH)
    return SEGNI[int(r[0] // 30)]

def tab(headers, rows, aligns=None):
    out = ['| ' + ' | '.join(headers) + ' |', '|' + '|'.join('---' for _ in headers) + '|']
    for r in rows: out.append('| ' + ' | '.join(str(x).replace('|', '/') for x in r) + ' |')
    return '\n'.join(out) + '\n'

def fattori_txt(fs, indent=''):
    return '\n'.join(f"{indent}- **{'+' if f['peso']>0 else ('−' if f['peso']<0 else '±')}{abs(f['peso'])}** · {f['testo']} *[{f['fonte']}]*" for f in fs) + '\n'

# ------------------------------------------------------------------ regole del corso attivate (R001–R020 + estensioni dichiarate)
def regole_attivate(C, A, calc):
    out = []
    reg = {r['id']: r for r in __import__('json').load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'brain', 'reading_rules.json'), encoding='utf-8'))['rules']}
    def add(rid, a): out.append((rid, reg[rid]['when'], reg[rid]['then'], reg[rid]['confidence'], ', '.join(reg[rid]['src']), a))
    for p in C.occupanti(1):
        if p in R.AFFLITTORI: add('R001', f'{p} in 1ª casa')
    for p in C.occupanti(7):
        if p in ('Marte','Saturno','Ketu'): add('R002', f'{p} in 7ª casa')
    for e in A['eclissi']:
        if e['tipo'] == 'lunare': add('R003', f"Luna e Rahu nello stesso segno (orbe {e['orbe']}°)")
    for p in ('Ketu',):
        if p in C.pl: add('R004', f"Ketu in {cs(C.pl[p]['casa'])}")
    if C.pl['Sole']['casa'] == 2: add('R005', 'Sole in 2ª casa')
    if C.pl['Marte']['casa'] == 9: add('R006', 'Marte in 9ª casa')
    if C.pl['Luna']['casa'] == 10: add('R007', 'Luna in 10ª casa')
    for l in A['case'][2]['signori']:
        if l['casa'] == 8 and any('signore del segno' in r for r in l['ruoli']): add('R008', f"{l['pianeta']} (signore della 2ª) nell'8ª")
    for p in ORDINE:
        d = A['pianeti'][p]
        if d['dignita'] == 'domicilio': add('R009', f'{p} in {d["segno"]}')
        elif d['dignita'] == 'esaltazione': add('R010', f'{p} in {d["segno"]}')
        elif d['dignita'] == 'esilio': add('R011', f'{p} in {d["segno"]}')
        elif d['dignita'] == 'caduta': add('R012', f'{p} in {d["segno"]}')
        if d['stato'] == 'R': add('R013', f'{p} retrogrado (R) — vale anche per R020: forza retrograda nel suo daśā')
    if C.pl['Sole']['segno'] == C.asc: add('R015', f'Ascendente e Sole entrambi in {SEGNI[C.asc]}')
    for n in range(1, 13):
        if not C.occupanti(n): add('R016', f'{cs(n)} ({C.segno_casa(n)}) vuota')
    return out

# ------------------------------------------------------------------ costruzione del documento
def rapporto(calc, dasha_rif=None, titolo=None, nome=None, nota_extra='', carta='rashi'):
    d9m = (carta == 'navamsha')
    calc0 = calc; P0 = calc0['punti']
    if d9m: calc = calc_navamsha(calc0)
    C = carta_da_calcolo(calc); A = C.analisi()
    if d9m: C9 = A9 = None
    else: C9 = carta_da_calcolo(calc, d9=True); A9 = C9.analisi()
    dasha = vimshottari(calc0, dasha_rif)
    I = calc['input']; P = calc['punti']
    M = []
    ap = M.append
    ap(f"# {titolo or ('Navāṃśa (D9): analisi completa' if d9m else 'Rāśi-chakra: analisi completa')}\n")
    if nome: ap(f"**{nome}**\n")
    ap(f"Data **{I['data']}**, ora locale **{I['ora']}**, coordinate **{I['lat']:.4f}° N, {I['lon']:.4f}° E**. Fuso: {I['tz']}. Tempo universale: {I['utc']}.\n")
    ap(f"Ayanāṃśa: **{I['ayanamsha']}** ({I['ayanamsha_gradi']:.4f}°). Nodo lunare: **{I['nodo']}**. Effemeridi: Swiss Ephemeris (modulo Moshier). Case a segno intero. Posizioni calcolate, non lette da un grafico.\n")
    if nota_extra: ap(nota_extra + '\n')
    # ---------------- 0. come leggere
    ap("## 0. Come leggere questo rapporto\n")
    ap("Le **regole del corso** (lezioni 11–47 e schema di dignità confermato) hanno la priorità. Il **BPHS** è usato per ciò che il corso non schematizza (aspetti dei pianeti, orbe di combustione, amicizie naturali, «signore della casa N nella casa M») ed è sempre indicato come tale. Dove i due divergono, il rapporto lo segnala.\n")
    ap("Il rapporto **non assegna punteggi**. Segue il metodo del docente (L42–L47): si parte dall'ascendente, si guarda chi governa ogni casa e **dove si trovano i segni governati**, chi li abita, chi li aspetta e come i pianeti si ombreggiano a vicenda (il signore del segno in cui sta un pianeta ne influenza l'azione). Per ogni casa e ogni pianeta sono descritti i **sostegni** e le **pressioni** con il loro motivo, e come le forze si distribuiscono. Il docente avverte che «ogni tema è un caso a sé», che non esiste una ricetta e che nessun fattore si legge da solo: la sintesi finale è un'ipotesi ragionata da verificare con un astrologo.\n")
    ap("## 1. Posizioni (" + ("Navāṃśa, con il Rāśi di riferimento" if d9m else "Rāśi-chakra e Navāṃśa") + ")\n")
    if d9m: ap("Questa lettura tratta il **Navāṃśa (D9) come carta principale**: segni, gradi e case sono quelli del D9 (ogni segno è diviso in 9 parti di 3°20′; segni mobili partono dal segno stesso, fissi dal nono, doppi dal quinto). Le regole di forza e di casa sono le stesse del Rāśi. Nakṣatra, pāda e daśā restano quelli del Rāśi, perché si calcolano sulla longitudine della Luna nel Rāśi. Il docente usa il Navāṃśa come lettura complementare: il suo ascendente («ascendente spirituale») orienta l'Ātman (L42), quindi va letto insieme al Rāśi e non al suo posto.\n")
    rows = []
    for p in ['Ascendente'] + ORDINE:
        d = P[p]; dg = R.dignita(p, d['segno_nome'])[0] if p != 'Ascendente' else ''
        rows.append([p, d['segno_nome'], d['gradi_dms'], d['casa'], f"{d['nakshatra']} {d['pada']}", stato_txt(d['stato']) if d['stato'] else '', dg if dg not in ('neutro','nd') else '', d['d9_nome'] + (' (vargottama)' if d['vargottama'] else '')])
    ap(tab(['Punto', 'Segno', 'Gradi', 'Casa', 'Nakṣatra e pāda', 'Stato', 'Dignità (corso)', 'Rāśi (D1)' if d9m else 'Navāṃśa (D9)'], rows))
    ap(f"Segno solare **vedico** (siderale, Rāśi): **{SEGNI[P0['Sole']['segno']]}**. Segno solare occidentale (tropicale): {segno_sole_tropicale(calc)}. Nel Jyotish il «segno» di una persona è quello dell'ascendente, poi la Luna, poi il Sole (L19, L42).\n")
    avvisi = []
    a = P['Ascendente']
    if a['gradi'] < 1 or a['gradi'] > 29: avvisi.append(f"L'ascendente è a {a['gradi_dms']} di {a['segno_nome']}: **cuspide di segno**, l'intero tema cambia con pochi minuti di differenza nell'ora.")
    elif a['gradi'] < 2 or a['gradi'] > 28: avvisi.append(f"L'ascendente è vicino al confine di segno ({a['gradi_dms']} di {a['segno_nome']}): controllare l'ora di nascita.")
    if d9m: avvisi.append("Il Navāṃśa è molto sensibile all'ora: l'ascendente del D9 cambia segno ogni 13 minuti circa.")
    ln = P['Luna']; l0 = P0['Luna']; amp = 360/27; fr = (l0['lon'] % amp)
    if fr < 0.5 or amp - fr < 0.5: avvisi.append(f"La Luna è a {l0['gradi_dms']} {l0['segno_nome']}, a meno di mezzo grado dal confine tra due nakṣatra: **il nakṣatra e il daśā dipendono da pochi minuti d'ora**.")
    for p in ([] if d9m else ORDINE):
        if P[p]['gradi'] < 0.5 or P[p]['gradi'] > 29.5: avvisi.append(f"{p} è a {P[p]['gradi_dms']} {P[p]['segno_nome']}: cuspide di segno.")
    if avvisi:
        ap("**Attenzioni sulla precisione**\n"); [ap(f'- {x}') for x in avvisi]; ap('')
    # ---------------- 2. fattori principali
    ap("## 2. Fattori principali: Lagna, Candra-lagna, Sole\n")
    lag = SEGNI[C.asc]; sa = R.SEGNO_ATTR[lag]
    l_seg, l_nat = C.signori_casa(1)
    ap(f"### Ascendente (Lagna): {lag} {a['gradi_dms']}\n")
    ap(f"Nakṣatra **{a['nakshatra']}** pāda {a['pada']} (signore {a['nak_signore']}). {('Ascendente del Rāśi: **' + a['d9_nome'] + '**.') if d9m else ('Navāṃśa dell\'ascendente: **' + a['d9_nome'] + '**' + (' (vargottama: conferma il Rāśi)' if a['vargottama'] else ' (l\'«ascendente spirituale» orienta l\'Ātman; il Rāśi è l\'ego incarnato, L42)') + '.')}\n")
    ap(f"- Segno: {sa['elemento']}, {sa['modalita']}. Codice: {sa.get('codice','')}.\n- Tratti (corso): {sa.get('tratti','')}\n- Ombra: {sa.get('ombra','')}\n- Cosa manca: {sa.get('manca','')}\n")
    for L in dict.fromkeys(l_seg + l_nat):
        if L in C.pl:
            ruolo = 'signore del segno ' + lag if L in l_seg else 'cosignificatore: Ariete'
            if L in l_seg and L in l_nat: ruolo = f'signore del segno {lag} e di Ariete'
            ap(f"- **{L}** ({ruolo}): {C.pos(L)}; dignità {R.dignita(L, SEGNI[C.pl[L]['segno']])[0]}; {LT.frase_breve(C, L)}.")
    ap('')
    ben, mal = R.benefici_funzionali(lag)
    ap(f"Benefici e malefici funzionali per l'ascendente {lag} (BPHS cap. 34, informativo): benefici **{', '.join(ben) or '—'}**; malefici **{', '.join(mal) or '—'}**.\n")
    ap(f"### Candra-lagna (Luna): {SEGNI[ln['segno']]} {ln['gradi_dms']}, {cs(ln['casa'])}\n")
    nk = R.NAK_ATTR.get(ln['nakshatra'])
    ap(f"Nakṣatra **{ln['nakshatra']}** pāda {ln['pada']}; signori del nakṣatra: **{ln['nak_signore']}** (e i pianeti associati dal corso). Il nakṣatra e il daśā sono **individuali**, non sono transiti (L42, L47).\n")
    for e in A['eclissi']:
        ap(f"- **Eclissi {e['tipo']}**: {e['luminare']} + {e['nodo']} (orbe {e['orbe']}°). {e['intensita'].capitalize()}. {e['nota']}.")
    for x in A['oscuramenti']:
        if x['caso'] != 'stesso segno': ap(f"- **Oscuramento**: {x['testo']} (regola del corso: Rahu oscura la Luna, Ketu oscura il Sole).")
    ap('')
    s = P['Sole']
    ap(f"### Sole: {s['segno_nome']} {s['gradi_dms']}, {cs(s['casa'])}\n")
    if C.pl['Sole']['segno'] == C.asc: ap("Ascendente e Sole nello stesso segno: **individualità forte** (non «persona forte»): difficile che cambi idea, perché Sole e Ascendente dicono la stessa cosa (R015, L47).\n")
    ak = A['atma_karaka']
    ap(f"### Ātma-kāraka: {ak['pianeta']} ({ak['gradi']}° nel segno)\n")
    ap(f"Grado più alto tra i sette pianeti classici (secondo: {ak['seconda']} a {ak['seconda_gradi']}°). Condizione: {LT.frase_breve(C, ak['pianeta'])}. {ak['nota']}.\n")
    # ---------------- 3. segnali speciali
    ap("## 3. Segnali speciali\n")
    sp = []
    for p in ORDINE:
        d = C.pl[p]
        if d['stato'] in ('R', 'RC') and p not in ('Rahu', 'Ketu'):
            sp.append(f"**{p} retrogrado** ({d['stato']}) in {SEGNI[d['segno']]}: nel corso il retrogrado «funziona male» e porta forza retrograda in ogni suo daśā (R013, R020).")
    for p in C.pl:
        cb = C.combustione(p)
        if cb and cb['combusto']: sp.append(f"**{p}**: a {cb['orbe']}° dal Sole (soglia BPHS {cb['limite']}°). " + ('Nel corso Mercurio vicino al Sole non è «combusto» ma assume e amplifica i caratteri solari (L47).' if p == 'Mercurio' else 'Combustione secondo il BPHS.'))
    for p in ORDINE:
        for q, o in C.congiunzioni(p):
            if ORDINE.index(q) > ORDINE.index(p) and o <= 6: sp.append(f"Congiunzione **{p}–{q}**: {o}° ({'piena' if o <= 3 else 'vedica, ≤6°'}) in {SEGNI[C.pl[p]['segno']]}, {cs(C.pl[p]['casa'])}.")
    for p in C.occupanti(7):
        if p in ('Marte','Saturno','Ketu'): sp.append(f"**Kuja-doṣa (corso)**: {p} in 7ª casa, la casa dei legami (L47).")
    if C.pl['Marte']['casa'] in (1, 2, 4, 7, 8, 12): sp.append(f"Maṅgala-doṣa tradizionale: Marte in {cs(C.pl['Marte']['casa'])} dal Lagna.")
    for p in ORDINE:
        if P[p]['vargottama']: sp.append(f"**{p} vargottama** ({P[p]['segno_nome']} anche nel Navāṃśa): posizione rafforzata.")
    for e in A['eclissi']: sp.append(f"Eclissi {e['tipo']}: {e['luminare']}–{e['nodo']}, orbe {e['orbe']}°.")
    for x in A['oscuramenti']:
        if x['caso'] != 'stesso segno': sp.append(f"**Oscuramento**: {x['testo']}.")
    for x in sp: ap(f'- {x}')
    ap('')
    # ---------------- 4. case
    ap("## 4. Le dodici case\n")
    ap("Ogni casa è letta con **due significatori**: il segno in cui cade e il segno naturale (1ª = Ariete, 2ª = Toro, …). Se la casa è vuota si guardano i signori; se sono forti la casa è importante (R016).\n")
    ap("Prima di entrare nelle case, la mappa dell'ascendente e dei signori; poi ogni casa con chi la abita, chi la governa, chi la aspetta, i collegamenti con le altre case e come le forze si distribuiscono.\n")
    for n in range(1, 13):
        ap(LT.lettura_casa(C, n, calc0))
        L = R.signore_classico(C.segno_casa(n))
        if L in C.pl:
            t, inc = R.bphs_signore_in_casa(n, C.pl[L]['casa'])
            if t: ap(f"*BPHS cap. 24 (secondario)*: signore della {cs(n)} ({L}) {in_cs(C.pl[L]['casa'])}: {t}{' (verso frammentario nella fonte)' if inc else ''}\n")
    # dipendenze generali
    ap("## 5. Relazioni tra le case e tra le forze\n")
    ap(LT.sezione_relazioni(C))
    rows = [[f"{d['casa']}ª ← {d['dipende_da']}ª", d['nota']] for d in A['dipendenze']]
    ap(tab(['Dipendenza', 'Significato (corso)'], rows))
    # ---------------- 6. pianeti
    ap("## 6. Pianeta per pianeta\n")
    ap("Per ogni pianeta: posizione, natura, condizione (sostegni e pressioni), signore del segno in cui sta, cogovernatore della casa, case che governa, congiunzioni, aspetti, oscuramenti e catena di governo.\n")
    for p in ORDINE:
        ap(LT.lettura_pianeta(C, p, calc0, d9m))
        if p in CLASSICI:
            for g in A['pianeti'][p]['case_governate']:
                if R.signore_classico(g['segno']) == p:
                    t, inc = R.bphs_signore_in_casa(g['casa'], C.pl[p]['casa'])
                    if t: ap(f"*BPHS cap. 24*: signore della {cs(g['casa'])} {in_cs(C.pl[p]['casa'])}: {t}\n")
    # ---------------- 7. nodi
    ap("## 7. Fattori che si ripetono\n")
    ap("Il docente invita a far convergere le tante tendenze in due-tre nodi karmici (L42). Qui sono elencati i pianeti verso cui convergono più relazioni, con i motivi.\n")
    for x in A['nodi_karmici'][:6]:
        ap(f"**{x['pianeta']}**: " + '; '.join(x['motivi']) + '.\n')
    # ---------------- 8. regole
    ap("## 8. Regole del corso attivate\n")
    rr = regole_attivate(C, A, calc)
    ap(tab(['Regola', 'Condizione', 'Effetto (corso)', 'Affid.', 'Fonte', 'Applicata a'], [[a, b, c_, d, e, f] for a, b, c_, d, e, f in rr]))
    # ---------------- 9. dasha
    ap("## 9. Daśā Vimśottarī\n")
    ap(f"Nakṣatra della Luna: **{dasha['nakshatra']}**, signore **{dasha['signore']}**; frazione già trascorsa {dasha['frazione_trascorsa']:.4f}; saldo alla nascita {dasha['saldo_anni']} anni. Convenzione: {dasha['convenzione']}. I periodi sono individuali (L47): il maggiore dà il quadro, l'intermedio i karma conflittuali, il minore ciò che è immediato.\n")
    rows = [[m['pianeta'], m['anni'], m['inizio'].strftime('%d/%m/%Y'), m['fine'].strftime('%d/%m/%Y'), ('retrogrado alla nascita: porta forza retrograda' if C.pl[m['pianeta']]['stato'] == 'R' else ''), f"{ordinale(C.pl[m['pianeta']]['casa'])} casa, {C.pl[m['pianeta']]['segno'] and SEGNI[C.pl[m['pianeta']]['segno']]}"] for m in dasha['mahadasha']]
    ap(tab(['Mahādaśā', 'Anni', 'Inizio', 'Fine', 'Nota', 'Posizione natale'], rows))
    cur = dasha['corrente']
    if cur:
        ap(f"**In corso al {(dasha_rif or dt.datetime.utcnow()).strftime('%d/%m/%Y')}**: Mahādaśā **{cur['maha']['pianeta']}** ({cur['maha']['inizio'].strftime('%m/%Y')}–{cur['maha']['fine'].strftime('%m/%Y')}), Antardaśā **{cur['antar']['pianeta']}** ({cur['antar']['inizio'].strftime('%d/%m/%Y')}–{cur['antar']['fine'].strftime('%d/%m/%Y')}), Pratyantardaśā **{cur['pratyantar']['pianeta']}** ({cur['pratyantar']['inizio'].strftime('%d/%m/%Y')}–{cur['pratyantar']['fine'].strftime('%d/%m/%Y')}).\n")
        for lv, key in (('maggiore', 'maha'), ('intermedio', 'antar'), ('minore', 'pratyantar')):
            pl = cur[key]['pianeta']; d = A['pianeti'][pl]
            ap(f"- Periodo {lv} di **{pl}**: in {d['segno']}, {cs(d['casa'])}, governa " + (', '.join(f"{g['casa']}ª" for g in d['case_governate']) or 'nessuna casa del tema') + '.')
        ap('')
        ap('Antardaśā del Mahādaśā in corso\n')
        ap(tab(['Antardaśā', 'Inizio', 'Fine'], [[x['pianeta'], x['inizio'].strftime('%d/%m/%Y'), x['fine'].strftime('%d/%m/%Y')] for x in cur['antar_lista']]))
    # ---------------- 10. D9
    if not d9m:
        ap("## 10. Navāṃśa (D9)\n")
        ap(f"Il Navāṃśa dà significati più profondi e va letto in modo complementare al Rāśi; il suo ascendente («ascendente spirituale») orienta l'Ātman (L42). Ascendente D9: **{A9['lagna']}**. Divisione: ogni segno in 9 parti di 3°20′; segni mobili partono dal segno stesso, fissi dal nono, doppi dal quinto.\n")
        rows = []
        for p in ORDINE:
            d9 = A9['pianeti'][p]
            rows.append([p, P[p]['segno_nome'], d9['segno'], cs(d9['casa']), d9['dignita'] if d9['dignita'] not in ('neutro', 'nd') else '', 'sì' if P[p]['vargottama'] else ''])
        ap(tab(['Pianeta', 'Rāśi', 'Navāṃśa', 'Casa D9', 'Dignità in D9', 'Vargottama'], rows))
        ap("Segnali nel Navāṃśa\n")
        for p in ORDINE:
            for x in A9['pianeti'][p]['dosha']: ap(f"- {p} (D9): {x}.")
        ap(f"- Ātma-kāraka nel Rāśi: {ak['pianeta']}; nel Navāṃśa si trova in **{A9['pianeti'][ak['pianeta']]['segno']}** ({A9['pianeti'][ak['pianeta']]['dignita']}).")
        ap(f"- Luna nel Navāṃśa: {A9['pianeti']['Luna']['segno']}, {cs(A9['pianeti']['Luna']['casa'])}.\n")
    else:
        ap("## 10. Rāśi di riferimento\n")
        ap("Posizione dei pianeti nel Rāśi, per confronto con il Navāṃśa letto sopra. Un pianeta vargottama occupa lo stesso segno in entrambe le carte.\n")
        ap(tab(['Pianeta', 'Segno Rāśi', 'Casa Rāśi', 'Segno Navāṃśa', 'Casa Navāṃśa', 'Vargottama'], [[p, P0[p]['segno_nome'], P0[p]['casa'], P[p]['segno_nome'], P[p]['casa'], 'sì' if P0[p]['vargottama'] else ''] for p in ORDINE]))
    ap("## 11. Limiti e note metodologiche\n")
    ap("- **Ora e luogo**: ogni pochi minuti l'ascendente e il Navāṃśa possono cambiare; verificare l'ora (L19, L47).\n- **Ayanāṃśa**: il docente usa il Centro Galattico 0° Sagittario e riconosce valido anche Lahiri (circa 3° di differenza). Con l'altra scelta cambiano gradi e talvolta segni.\n- **Nodi**: usato il nodo medio; la differenza dal nodo vero è di circa 1° e non cambia la lettura nei casi controllati.\n- **Aspetti, orbe di combustione, amicizie, «signore della casa N nella M»**: dal BPHS, perché il corso non li schematizza.\n- **Pianeti moderni** (Urano, Nettuno, Plutone): trattati come nel corso (co-governatori, dignità); il BPHS non li contempla.\n- **Lettura**: ragionata sulle relazioni, non è una predizione; la sintesi di un astrologo resta necessaria.\n- **Salute**: nessuna diagnosi medica (L42, L47).\n")
    if d9m: ap("- **Navāṃśa come carta principale**: la lettura relazionale vale per il segno e le case del Navāṃśa; nakṣatra, pāda e daśā restano quelli del Rāśi.\n")
    ap(sintesi_finale(C, A, calc0, d9m, dasha))
    return '\n'.join(M), A, A9, dasha


# ------------------------------------------------------------------ DOCX
def a_docx(md, out_path, titolo='Rāśi-chakra', autore=''):
    from docx import Document
    from docx.shared import Pt, RGBColor, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    tmpd = tempfile.mkdtemp(); mdp = os.path.join(tmpd, 'r.md'); raw = os.path.join(tmpd, 'raw.docx')
    open(mdp, 'w', encoding='utf-8').write(md)
    subprocess.run(['pandoc', mdp, '-f', 'markdown+pipe_tables', '-t', 'docx', '-o', raw], check=True)
    d = Document(raw)
    for s in d.sections:
        s.left_margin = s.right_margin = Cm(1.9); s.top_margin = Cm(1.8); s.bottom_margin = Cm(1.8)
    ST = {x.name.lower(): x for x in d.styles}
    for name in ('normal', 'body text', 'first paragraph', 'compact'):
        if name in ST:
            sty = ST[name]; f = sty.font; f.name = 'Calibri'; f.size = Pt(9.5)
            sty.paragraph_format.space_after = Pt(4); sty.paragraph_format.space_before = Pt(0)
    col = {'heading 1': (22, '1F3864'), 'heading 2': (15, '1F3864'), 'heading 3': (11.5, '8A5A00')}
    for h, (sz, c) in col.items():
        if h in ST:
            sty = ST[h]; f = sty.font; f.name = 'Calibri'; f.size = Pt(sz); f.bold = True; f.color.rgb = RGBColor.from_string(c)
            sty.paragraph_format.space_before = Pt(14 if h != 'heading 3' else 10); sty.paragraph_format.space_after = Pt(5)
            sty.paragraph_format.keep_with_next = True
    def shade(cell, hexc):
        tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexc); tcPr.append(sh)
    for t in d.tables:
        tblPr = t._tbl.tblPr
        b = OxmlElement('w:tblBorders')
        for k in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
            e = OxmlElement(f'w:{k}'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '4'); e.set(qn('w:color'), 'BFBFBF'); b.append(e)
        tblPr.append(b)
        for i, r in enumerate(t.rows):
            trPr = r._tr.get_or_add_trPr(); cx = OxmlElement('w:cantSplit'); trPr.append(cx)
            if i == 0:
                th = OxmlElement('w:tblHeader'); trPr.append(th)
            for c in r.cells:
                if i == 0: shade(c, '1F3864')
                elif i % 2 == 0: shade(c, 'F3F6FB')
                for pp in c.paragraphs:
                    pp.paragraph_format.space_after = Pt(1)
                    if len(t.rows) <= 16 and i < len(t.rows) - 1: pp.paragraph_format.keep_with_next = True
                    for run in pp.runs:
                        run.font.size = Pt(8.5)
                        if i == 0: run.font.color.rgb = RGBColor(255, 255, 255); run.font.bold = True
    d.core_properties.title = titolo; d.core_properties.author = autore or 'Jyotish Vedanga — motore di analisi'
    d.save(out_path)


# ------------------------------------------------------------------ grafico (diamante nord-indiano)
SIGLE = {'Sole': 'Sol', 'Luna': 'Lun', 'Marte': 'Mar', 'Mercurio': 'Mer', 'Giove': 'Gio', 'Venere': 'Ven', 'Saturno': 'Sat',
         'Rahu': 'Rah', 'Ketu': 'Ket', 'Urano': 'Ura', 'Nettuno': 'Net', 'Plutone': 'Plu'}
SIMBOLI = {'Sole': '☉', 'Luna': '☽', 'Marte': '♂', 'Mercurio': '☿', 'Giove': '♃', 'Venere': '♀', 'Saturno': '♄',
            'Rahu': '☊', 'Ketu': '☋', 'Urano': '♅', 'Nettuno': '♆', 'Plutone': '♇'}

def _gms(x):
    t = int(round(x * 3600)); t = min(t, 30 * 3600 - 1)
    return f"{t // 3600}°{(t % 3600) // 60:02d}′{t % 60:02d}″"

def dati_grafico(C, titolo):
    case = []
    for n in range(1, 13):
        sg = (C.asc + n - 1) % 12
        pl = [dict(sigla=SIGLE[p], nome=p, simbolo=SIMBOLI[p], gradi=int(C.pl[p]['lon'] % 30), gms=_gms(C.pl[p]['lon'] % 30), r=(C.pl[p]['stato'] == 'R'))
              for p in C.occupanti(n)]
        case.append(dict(n=n, segno=sg + 1, segno_nome=SEGNI[sg], pianeti=pl))
    return dict(titolo=titolo, ascendente=SEGNI[C.asc], asc_gms=_gms(C.asc_lon % 30), case=case)

# ------------------------------------------------------------------ sintesi finale
def _motivi(fs, n=3, segno=None):
    fs = [f for f in fs if f['peso'] != 0 and (segno is None or (f['peso'] > 0) == (segno > 0))]
    fs = sorted(fs, key=lambda f: -abs(f['peso']))[:n]
    return '; '.join(f"{f['testo']} ({'+' if f['peso'] > 0 else '−'}{abs(f['peso'])}, {f['fonte']})" for f in fs)

def sintesi_finale(C, A, calc0, d9m, dasha):
    return LT.sintesi(C, A, calc0, d9m, dasha)
