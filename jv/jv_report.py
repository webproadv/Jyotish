"""Generatore del rapporto (Markdown → DOCX) dal calcolo + analisi."""
import datetime as dt, os, subprocess, tempfile
import swisseph as swe
from jv_calc import SEGNI, PIANETI, NAKSHATRA, NAK_LORD, DASHA_YEARS, dms, calc_navamsha
import jv_rules as R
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
    ap("Ogni conclusione ha i suoi **fattori** con il peso e la fonte. I livelli (forte, medio, debole, compromesso; sostenuta, mista, sotto pressione, compromessa) sono **riassunti indicativi** di una somma dichiarata: servono a capire dove guardare e **non sostituiscono la sintesi di un astrologo**. Il docente stesso avverte che non esiste una ricetta e che nessun fattore si legge da solo (L42).\n")
    ap("Pesi usati per i pianeti: domicilio +2, esaltazione +1, esilio −1, caduta −2, retrogrado −1, in dusthāna −1, in kendra +1, congiunzione con un malefico −2 (≤3°) o −1 (≤6°), con Giove/Luna +1, aspetto di un malefico −1 o di Giove/Luna +1 (BPHS), combustione −1 (BPHS), oscuramento di Sole (da Ketu) o Luna (da Rahu): −3 se stesso segno entro 3°, −2 entro 6°, −1 con orbe largo, −2 se il nodo sta in un segno governato dal luminare, −1 se il nodo è sull'ascendente governato dal luminare, segno di un amico +1 o di un nemico −1, significatore naturale della casa in cui sta +1. Livello: ≥3 forte, 1–2 buono, 0 medio, −1 debole, ≤−2 compromesso. Per le case: occupanti, aspetti, forza dei signori (sia del segno in cui cade la casa sia del segno naturale), Kuja-doṣa e catena 2→4→8. Livello: ≥2 sostenuta, 1 discreta, 0/−1 mista, −2/−3 sotto pressione, ≤−4 compromessa.\n")
    # ---------------- 1. posizioni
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
            f = C.forza(L); ruolo = 'signore del segno ' + lag if L in l_seg else 'cosignificatore: Ariete'
            if L in l_seg and L in l_nat: ruolo = f'signore del segno {lag} e di Ariete'
            ap(f"- **{L}** ({ruolo}): {C.pos(L)}; dignità {R.dignita(L, SEGNI[C.pl[L]['segno']])[0]}; forza **{f['livello']}**; {', '.join(x['testo'] for x in f['fattori'][:4])}.")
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
    ap(f"Grado più alto tra i sette pianeti classici (secondo: {ak['seconda']} a {ak['seconda_gradi']}°). Forza del pianeta: **{ak['forza']}**. {ak['nota']}.\n")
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
    for n in range(1, 13):
        a_ = A['case'][n]
        ap(f"### {n}ª casa — {a_['segno']} (cosignificatore: {a_['segno_naturale']}) — {a_['sanscrito']} — **{a_['livello']}** ({a_['punteggio']:+d})\n")
        ap(f"*{a_['significato']}.* Gruppo {a_['gruppo']}{' · kendra' if a_['kendra'] else ''}{' · dusthāna' if a_['dusthana'] else ''}.\n")
        ap('**Occupanti**: ' + (', '.join(f"{o['pianeta']} {o['gradi']}°" for o in a_['occupanti']) if a_['occupanti'] else 'nessuno') + '.\n')
        ap('**Signori e cosignificatori**\n')
        for l in a_['signori']:
            ap(f"- **{l['pianeta']}** — {'; '.join(l['ruoli'])}: {l['dove']}; dignità {l['dignita']}; stato {stato_txt(l['stato'])}; forza **{l['forza']}**.")
        ap('')
        if a_['aspetti_ricevuti']: ap('**Aspetti ricevuti (BPHS)**: ' + ', '.join(f"{x['da']} ({x['aspetto']}ª)" for x in a_['aspetti_ricevuti']) + '.\n')
        # pianeti ospitati: signore del segno
        for o in a_['occupanti']:
            ap_p = A['pianeti'][o['pianeta']]
            for sg in ap_p['signore_del_segno']:
                ap(f"- Ospitato **{o['pianeta']}**: il signore del segno ({sg['pianeta']}, {sg['natura']}) è {sg['forza']} ({sg['dove']}). Influenza: {sg['influenza']}.")
        ap('')
        ap('**Fattori** (peso e fonte)\n'); ap(fattori_txt(a_['fattori']) if a_['fattori'] else '- nessun fattore rilevante\n')
        dep = [d for d in A['dipendenze'] if d['casa'] == n]
        for d in dep: ap(f"*Dipendenza*: la {cs(n)} dipende dalla {cs(d['dipende_da'])} ({d['stato_origine']}). {d['nota']}.\n")
        # BPHS: signore classico della casa
        L = R.signore_classico(a_['segno'])
        if L in C.pl:
            t, inc = R.bphs_signore_in_casa(n, C.pl[L]['casa'])
            if t: ap(f"*BPHS cap. 24 (secondario)*: signore della {cs(n)} ({L}) {in_cs(C.pl[L]['casa'])}: {t}{' (verso frammentario nella fonte)' if inc else ''}\n")
        for nt in a_['note']: ap(f'*{nt}*\n')
    # dipendenze generali
    ap("## 5. Dipendenze tra le case\n")
    rows = [[f"{d['casa']}ª ← {d['dipende_da']}ª", A['case'][d['casa']]['livello'], A['case'][d['dipende_da']]['livello'], d['nota']] for d in A['dipendenze']]
    ap(tab(['Dipendenza', 'Casa', 'Origine', 'Significato (corso)'], rows))
    if A['prime4_compromesse']: ap(f"Prime quattro case sotto pressione o compromesse: **{', '.join(cs(x) for x in A['prime4_compromesse'])}**. Se mancano i valori primari delle prime quattro case, anche la 5ª ne risente (L28).\n")
    ap(f"Assi complementari (1/7, 2/8, 3/9, 4/10, 5/11, 6/12): " + '; '.join(f"{n}ª ({A['case'][n]['livello']}) ↔ {R.COMPLEMENTARI[n]}ª ({A['case'][R.COMPLEMENTARI[n]]['livello']})" for n in range(1, 7)) + '.\n')
    # ---------------- 6. pianeti
    ap("## 6. Pianeta per pianeta\n")
    ap("Per ogni pianeta: segno, casa, dignità, **cogovernatore della casa** (segno naturale), **signore del segno** in cui sta (forza e influenza sulla casa), case che governa, congiunzioni, aspetti e doṣa.\n")
    for p in ORDINE:
        d = A['pianeti'][p]; pp = P[p]
        ap(f"### {p} — {d['segno']} {pp['gradi_dms']} — {cs(d['casa'])} — **{d['forza']['livello']}** ({d['forza']['punteggio']:+d})\n")
        ap(f"- **Posizione**: nakṣatra {pp['nakshatra']} pāda {pp['pada']}; stato {stato_txt(d['stato'])}; Navāṃśa {pp['d9_nome']}{' (vargottama)' if pp['vargottama'] else ''}. Natura (corso): {d['natura']}.")
        ap(f"- **Dignità (corso)**: {d['dignita_testo']}." + (' ' + ' '.join(d['divergenze_bphs']) + '.' if d['divergenze_bphs'] else ''))
        ci = d['casa_info']
        ap(f"- **Casa occupata**: {cs(d['casa'])} ({ci['segno_casa']}) — {ci['significato']}. Gruppo {ci['gruppo']}{', kendra' if ci['kendra'] else ''}{', dusthāna' if ci['dusthana'] else ''}.")
        if d['cosignificatore_casa']:
            ap(f"- **Cogovernatore della casa** (segno naturale {ci['segno_naturale']}): " + '; '.join(f"{c['pianeta']} ({c['dove']}, {c['forza']})" for c in d['cosignificatore_casa']) + '.')
        else: ap(f"- **Cogovernatore della casa** (segno naturale {ci['segno_naturale']}): il pianeta stesso o un fattore non presente nel tema.")
        if d['signore_del_segno']:
            for sg in d['signore_del_segno']:
                ap(f"- **Signore del segno** ({d['segno']}): **{sg['pianeta']}** — {sg['dove']}; forza {sg['forza']}; natura {sg['natura']}. Influenza sulla casa: {sg['influenza']}.")
        else: ap(f"- **Signore del segno**: {p} è in un segno che governa (domicilio).")
        if d['case_governate']:
            ap('- **Case che governa**: ' + '; '.join(f"{g['casa']}ª ({g['segno']}, {g['livello']}{', occupata da ' + '/'.join(g['occupanti']) if g['occupanti'] else ', vuota'})" for g in d['case_governate']) + '.')
        elif p not in ('Rahu', 'Ketu'):
            ap(f"- **Case che governa**: nessun segno di questo tema nel suo domicilio (governa solo case naturali: {', '.join(str(x) + 'ª' for x in d['case_naturali_governate_senza_segno']) or 'nessuna'}).")
        if d['congiunzioni']: ap('- **Congiunzioni**: ' + ', '.join(f"{c['con']} {c['orbe']}° ({'piena' if c['piena'] else 'vedica'})" for c in d['congiunzioni']) + '.')
        if d['aspetti_ricevuti']: ap('- **Aspetti ricevuti (BPHS)**: ' + ', '.join(f"{c['da']} ({c['aspetto']}ª)" for c in d['aspetti_ricevuti']) + '.')
        if d['dosha']:
            for x in d['dosha']: ap(f'- **Doṣa/segnale**: {x}.')
        cd = d['catena_dispositori']
        ap('- **Catena dei signori del segno**: ' + ' → '.join(f"{s['da']} in {s['segno']}" for s in cd['percorso']) + (f" → **fattore finale {cd['finale']}** (in domicilio)." if cd['finale'] else f" — {cd['percorso'][-1]['esito']}."))
        for path in d['catene_governo'][:2]:
            steps = [x for x in path if x.get('verso')]
            if steps and 'in 1ª casa' in (path[-1].get('nota') or ''):
                ap('- **Catena di governo (metodo del docente, L46–L47)**: ' + ' → '.join(f"{s['passo']} → {s['verso']} ({s['dove']})" for s in steps) + ' → terminale in 1ª casa.')
        ap(f"- **Significatore naturale (corso)**: {R.KARAKA_PIANETA[p]}.")
        # BPHS signore in casa (solo classici e solo se è signore classico del segno)
        if p in CLASSICI:
            for g in d['case_governate']:
                if R.signore_classico(g['segno']) == p:
                    t, inc = R.bphs_signore_in_casa(g['casa'], d['casa'])
                    if t: ap(f"- *BPHS cap. 24*: signore della {cs(g['casa'])} {in_cs(d['casa'])}: {t}")
        ap('\n**Fattori di forza**\n'); ap(fattori_txt(d['forza']['fattori']) if d['forza']['fattori'] else '- nessun fattore rilevante\n')
    # ---------------- 7. nodi
    ap("## 7. Fattori che si ripetono\n")
    ap("Il docente invita a far convergere le tante tendenze in due-tre nodi karmici (L42). Qui sono elencati i pianeti per **numero e peso dei motivi** per cui compaiono; il peso è un conteggio, non un giudizio.\n")
    for x in A['nodi_karmici'][:6]:
        ap(f"**{x['pianeta']}** (peso {x['peso']}): " + '; '.join(x['motivi']) + '.\n')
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
            ap(f"- Periodo {lv} di **{pl}**: in {d['segno']}, {cs(d['casa'])}, forza {d['forza']['livello']}, governa " + (', '.join(f"{g['casa']}ª" for g in d['case_governate']) or 'nessuna casa del tema') + '.')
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
            rows.append([p, P[p]['segno_nome'], d9['segno'], cs(d9['casa']), d9['dignita'] if d9['dignita'] not in ('neutro', 'nd') else '', 'sì' if P[p]['vargottama'] else '', d9['forza']['livello']])
        ap(tab(['Pianeta', 'Rāśi', 'Navāṃśa', 'Casa D9', 'Dignità in D9', 'Vargottama', 'Forza in D9'], rows))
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
    ap("- **Ora e luogo**: ogni pochi minuti l'ascendente e il Navāṃśa possono cambiare; verificare l'ora (L19, L47).\n- **Ayanāṃśa**: il docente usa il Centro Galattico 0° Sagittario e riconosce valido anche Lahiri (circa 3° di differenza). Con l'altra scelta cambiano gradi e talvolta segni.\n- **Nodi**: usato il nodo medio; la differenza dal nodo vero è di circa 1° e non cambia la lettura nei casi controllati.\n- **Aspetti, orbe di combustione, amicizie, «signore della casa N nella M»**: dal BPHS, perché il corso non li schematizza.\n- **Pianeti moderni** (Urano, Nettuno, Plutone): trattati come nel corso (co-governatori, dignità); il BPHS non li contempla.\n- **Livelli e pesi**: indicativi. La lettura finale richiede la sintesi di un astrologo; qui sono riportati tutti i fattori, così da poterla controllare.\n- **Salute**: nessuna diagnosi medica (L42, L47).\n")
    if d9m: ap("- **Navāṃśa come carta principale**: i pesi sono quelli del Rāśi; il docente non ha uno schema di punteggio dedicato al D9, quindi i livelli qui valgono come confronto interno alla carta.\n")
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
    P0 = calc0['punti']; out = []; ap = out.append
    nm = 'Navāṃśa' if d9m else 'Rāśi'
    ap(f"## 12. Sintesi finale: le caratteristiche principali e perché\n")
    ap(f"Ogni punto qui sotto è ricavato dai fattori elencati nelle sezioni precedenti; dopo «Perché» ci sono i motivi con il loro peso e la fonte. È una sintesi dei dati del {nm}, non una predizione: la lettura finale spetta a un astrologo.\n")
    lag = SEGNI[C.asc]; sa = R.SEGNO_ATTR[lag]; l_seg, l_nat = C.signori_casa(1)
    # 1. impronta
    ap(f"### 1. Impronta di base: ascendente {lag}\n")
    ap(f"- **Tratti (corso)**: {sa.get('tratti','')}. **Ombra**: {sa.get('ombra','')}.")
    sig = []
    for L in dict.fromkeys(l_seg + l_nat):
        if L in C.pl:
            f = C.forza(L)
            sig.append(f"{L} ({f['livello']}; {C.pos(L)})")
    ap(f"- **Perché**: l'ascendente è {lag}; i suoi significatori sono " + '; '.join(sig) + '. Per la forza si vedano i fattori del singolo pianeta.')
    occ1 = C.occupanti(1)
    if occ1: ap(f"- In 1ª casa: **{', '.join(occ1)}**. Il docente parte da ciò che sta sull'ascendente perché lo colora direttamente (L47).")
    ap('')
    # 2. Luna e Sole
    ln = C.pl['Luna']; sl = C.pl['Sole']
    ap(f"### 2. Mondo emotivo e identità: Luna e Sole\n")
    fL = C.forza('Luna'); fS = C.forza('Sole')
    ap(f"- **Luna** in {SEGNI[ln['segno']]}, {cs(ln['casa'])}, nakṣatra {P0['Luna']['nakshatra']}: forza **{fL['livello']}**. Perché: {_motivi(fL['fattori'], 3) or 'nessun fattore di rilievo'}.")
    ap(f"- **Sole** in {SEGNI[sl['segno']]}, {cs(sl['casa'])}: forza **{fS['livello']}**. Perché: {_motivi(fS['fattori'], 3) or 'nessun fattore di rilievo'}.")
    if sl['segno'] == C.asc: ap("- Ascendente e Sole nello stesso segno: individualità marcata e poco incline a cambiare idea (R015, L47).")
    ak = A['atma_karaka']; ap(f"- **Ātma-kāraka**: {ak['pianeta']} ({ak['gradi']}° nel segno), il pianeta più avanzato per grado, indicatore dell'anima; forza **{ak['forza']}**.")
    ap('')
    # 3. case
    cs_ = A['case']; ordc = sorted(range(1, 13), key=lambda n: -cs_[n]['punteggio'])
    forti = [n for n in ordc if cs_[n]['punteggio'] >= 1][:3]; deb = [n for n in reversed(ordc) if cs_[n]['punteggio'] <= -2][:3]
    ap("### 3. Aree della vita più sostenute e più sotto pressione\n")
    if forti:
        ap("**Più sostenute**\n")
        for n in forti:
            c = cs_[n]; ap(f"- **{n}ª casa** ({c['segno']}; {c['significato'].split(';')[0]}): {c['livello']} ({c['punteggio']:+d}). Perché: {_motivi(c['fattori'], 3, +1) or 'equilibrio dei signori'}.")
        ap('')
    if deb:
        ap("**Più sotto pressione**\n")
        for n in deb:
            c = cs_[n]; ap(f"- **{n}ª casa** ({c['segno']}; {c['significato'].split(';')[0]}): {c['livello']} ({c['punteggio']:+d}). Perché: {_motivi(c['fattori'], 3, -1) or 'pressione dei signori'}.")
        ap('')
    if not forti and not deb: ap("Nessuna casa si distingue nettamente: il quadro è misto e va letto caso per caso.\n")
    # 4. pianeti
    pf = sorted([p for p in ORDINE if p not in ('Rahu', 'Ketu')], key=lambda p: -A['pianeti'][p]['forza']['punteggio'])
    forti_p = [p for p in pf if A['pianeti'][p]['forza']['punteggio'] >= 1][:3]; deb_p = [p for p in reversed(pf) if A['pianeti'][p]['forza']['punteggio'] <= -1][:3]
    ap("### 4. Pianeti più forti e più fragili\n")
    for p in forti_p:
        d = A['pianeti'][p]; ap(f"- **{p}** forte: {d['segno']}, {cs(d['casa'])}, {d['forza']['livello']} ({d['forza']['punteggio']:+d}). Perché: {_motivi(d['forza']['fattori'], 3, +1)}.")
    for p in deb_p:
        d = A['pianeti'][p]; ap(f"- **{p}** fragile: {d['segno']}, {cs(d['casa'])}, {d['forza']['livello']} ({d['forza']['punteggio']:+d}). Perché: {_motivi(d['forza']['fattori'], 3, -1)}.")
    if not forti_p and not deb_p: ap("- Nessun pianeta si distingue per forza o debolezza: il quadro è equilibrato.")
    ap('')
    # 5. segnali speciali
    sp = []
    for e in A['eclissi']: sp.append(f"**Eclissi {e['tipo']}** ({e['luminare']}–{e['nodo']}, orbe {e['orbe']}°): {e['nota']}.")
    for x in A['oscuramenti']:
        if x['caso'] != 'stesso segno': sp.append(f"**Oscuramento**: {x['testo']}. Perché: per il docente Rahu oscura la Luna e Ketu il Sole; il luminare oscurato non può essere letto come un signore forte (−{abs(x['peso'])} sulla sua forza).")
    for p in C.occupanti(7):
        if p in ('Marte', 'Saturno', 'Ketu'): sp.append(f"**Kuja-doṣa (corso)**: {p} in 7ª casa. Perché: per il docente un malefico nella casa dei legami la mette sotto pressione (L47).")
    for p in ORDINE:
        if p not in ('Rahu', 'Ketu', 'Sole', 'Luna') and C.pl[p]['stato'] == 'R': sp.append(f"**{p} retrogrado**: nel corso porta forza retrograda nei suoi periodi (R013, R020).")
    for p in ORDINE:
        if P0[p]['vargottama']: sp.append(f"**{p} vargottama**: stesso segno nel Rāśi e nel Navāṃśa, quindi posizione rafforzata.")
    if sp:
        ap("### 5. Segnali speciali\n"); [ap('- ' + x) for x in sp]; ap('')
    # 6. nodi
    nk = A['nodi_karmici'][:3]
    if nk:
        ap("### 6. Fattori che si ripetono (nodi karmici)\n")
        for x in nk: ap(f"- **{x['pianeta']}** (peso {x['peso']}). Perché: " + '; '.join(x['motivi'][:4]) + '.')
        ap('')
    # 7. daśā
    cur = dasha['corrente']
    if cur:
        ap("### 7. Periodo in corso (daśā Vimśottarī, calcolato sul Rāśi)\n")
        pm = cur['maha']['pianeta']; pa = cur['antar']['pianeta']; d = A['pianeti'].get(pm) if not d9m else None
        ap(f"- Mahādaśā **{pm}** / antardaśā **{pa}**. Il periodo maggiore dà il quadro generale e quello intermedio i karma in corso; per leggerli si guardano la forza e le case governate da questi pianeti (sezione 6).")
    ap("\n*Questa sintesi riassume i fattori calcolati e non li sostituisce. Per i dettagli si rimanda alle sezioni 4 e 6.*\n")
    return '\n'.join(out)
