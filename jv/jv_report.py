"""Generatore del rapporto (Markdown → DOCX) dal calcolo + analisi."""
import datetime as dt, os, subprocess, tempfile
import swisseph as swe
from jv_calc import SEGNI, PIANETI, NAKSHATRA, NAK_LORD, DASHA_YEARS, dms, calc_navamsha
import jv_rules as R
import jv_lettura as LT
import jv_docente as LD
import jv_analisi_docente as AD
import jv_profilo as PF
import jv_dati as DT
import jv_riscontro as RS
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
def rapporto(calc, dasha_rif=None, titolo=None, nome=None, nota_extra='', carta='rashi', eventi=None):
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
    MAIN = M; M = []; ap = M.append   # le posizioni vanno dopo il profilo e la verifica
    ap("## 4. Posizioni (" + ("Navāṃśa, con il Rāśi di riferimento" if d9m else "Rāśi-chakra e Navāṃśa") + ")\n")
    if d9m: ap("Questa lettura tratta il **Navāṃśa (D9) come carta principale**: segni, gradi e case sono quelli del D9 (ogni segno è diviso in 9 parti di 3°20′; segni mobili partono dal segno stesso, fissi dal nono, doppi dal quinto). Le regole di forza e di casa sono le stesse del Rāśi. Nakṣatra, pāda e daśā restano quelli del Rāśi, perché si calcolano sulla longitudine della Luna nel Rāśi. Uso il Navāṃśa come lettura complementare: il suo ascendente («ascendente spirituale») orienta l'Ātman (L42), quindi va letto insieme al Rāśi e non al suo posto.\n")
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
    POS = M; M = MAIN; ap = M.append
    # ---------------- profilo dettagliato (prima persona) subito sotto lo schema
    C1 = C if not d9m else carta_da_calcolo(calc0); A1 = A if not d9m else C1.analisi()
    C9 = C9 if not d9m else C; A9 = A9 if not d9m else A
    PP = calc0['punti']
    LD.USATE.clear()
    prof, pts = LD.profilo(C1, A1, C9, A9, PP)
    import re as _re
    prof = _re.sub(r'^### \d+\. ', '### ', prof, flags=_re.M)
    ap("## 1. Il profilo dettagliato\n")
    ap("Lo scrivo io, in tre strati. Il primo è ciò che le regole fissano: ogni affermazione porta tra parentesi l'id della regola (D, E, K; la tabella è nella sezione 10). Il secondo è ciò che ne deduco incrociando i fattori. Il terzo è una lettura intuitiva, che dichiaro come tale. **Non assegno punteggi**: descrivo che cosa c'è, chi governa che cosa e dove portano le catene.\n")
    ap("### Sintesi d'insieme\n"); [ap(x + '\n') for x in PF.sintesi(C1, A1, PP, C9, A9)]
    ap("### Identità e carattere\n"); [ap(x + '\n') for x in PF.identita(C1, A1, PP)]
    ap("### Mente ed emozioni\n"); [ap(x + '\n') for x in PF.mente(C1, A1, PP)]
    ap("### Polarizzazione solare o lunare (Horā, D2)\n")
    try:
        _ph, _H = DT.testo_hora(C1)
        for x in _ph: ap(x + '\n')
        ap(tab(['Punto', 'Posizione nel Rāśi', 'Horā'], [['Ascendente', f"{SEGNI[C1.asc]} {C1.asc_lon % 30:.1f}°", _H['asc']]] + [[a, b, c] for a, b, c in _H['righe']]))
    except Exception as _e:  # la Horā non deve mai bloccare il rapporto
        ap(f"Non sono riuscito a calcolare la Horā ({type(_e).__name__}).\n")
    ap("### Come ci arrivo: fattori principali, luminari, genitori, femminile\n")
    ap(_re.sub(r'^### ', '#### ', prof, flags=_re.M))
    agg = AD.profilo_aggiuntivo(C1, A1, PP)
    if agg:
        ap("#### Altre relazioni che osservo\n")
        for x in agg: ap(x + '\n')
    ap("### Relazioni e affetti\n"); [ap(x + '\n') for x in PF.relazioni(C1, A1, PP)]
    ap("### Lavoro, società e scopo\n"); [ap(x + '\n') for x in PF.lavoro(C1, A1, PP)]
    ap("### Inconscio, trasformazione e liberazione\n"); [ap(x + '\n') for x in PF.profondo(C1, A1, PP)]
    ap("### Periodi di vita\n"); [ap(x + '\n') for x in PF.periodi(C1, A1, PP, dasha)]
    ap("### La mia lettura intuitiva\n"); [ap(x + '\n') for x in PF.intuizione(C1, A1, PP)]
    ap("### Come lo restituirei alla persona\n"); [ap(x + '\n') for x in PF.comunicare()]
    # ---------------- verifica delle regole
    rows_v, n_ok, n_ec, n_nv = PF.verifica(C1, A1, PP, C9, A9, list(LD.USATE))
    ap("## 2. Verifica dei dati e delle regole\n")
    ap("### Controllo dei dati del tema\n")
    ap("Prima di fidarmi di qualunque lettura ricontrollo i dati su cui poggia: case, occupanti, signori, case collegate, cosignificatori, dipendenze e congiunzioni, ricalcolati dalle longitudini.\n")
    ap(tab(['Controllo', 'Esito', 'Dettaglio'], DT.controllo(C1, A1)))
    ap("**Case collegate e cosignificatori**: per ogni casa indico i signori del segno in cui cade e del segno naturale (con la casa dove stanno), chi la occupa e chi la aspetta.\n")
    ap(tab(['Casa', 'Signori e dove stanno', 'Occupanti', 'Aspetti ricevuti da'], DT.collegamenti(C1, A1)))
    ap("### Verifica delle regole\n")
    ap(f"Dopo aver scritto il profilo ricontrollo ogni regola che ho usato, ricalcolando la condizione direttamente dai dati del tema (non dal testo). Risultato: **{n_ok} rispettate**, **{n_ec} con eccezione**, {n_nv} non verificabili in modo numerico. Le regole per me sono indicazioni, non verdetti: ogni rashi è un caso a sé. Dove c'è un'eccezione l'ho indicata sotto e il testo del profilo va letto tenendone conto.\n")
    ap(tab(['Regola', 'Titolo', 'Esito', 'Verifica'], rows_v))
    ec = [r for r in rows_v if r[2].startswith('⚠')]
    if ec:
        ap("**Eccezioni da tenere presenti**\n"); [ap(f"- **{r[0]}** ({r[1]}): {r[3]}.") for r in ec]; ap('')
    pts = pts
    if eventi:
        ap("## Riscontro con gli eventi noti\n"); [ap(x + '\n') for x in RS.riscontro(C1, calc0, eventi)]
    ap("## 3. Come leggere questo rapporto\n")
    ap("Parto dal colpo d'occhio sui fattori principali, li metto in relazione tra loro e ne ricavo un quadro. **Non assegno punteggi.** Uso le regole del corso (lezioni 11–47) come indicazioni, con la priorità sul BPHS, che è secondario; ogni rashi resta un caso a sé. La tabella delle regole usate è nella sezione 10.\n")
    M.extend(POS)
    if d9m:
        ap("## Nota sul Navāṃśa\n"); ap("Il Navāṃśa non è la kuṇḍalī: mostra l'essenza nativa e si legge in modo spirituale. Il Rāśi di riferimento è più sotto.\n")
    # ---------------- 3. case in sintesi
    ap("## 5. Le dodici case\n")
    ap("Per ogni casa: significato, chi la abita e cosa fa, signori e dove stanno, da chi dipendono, casa complementare e aspetti. Leggo così: il segno della casa, il suo signore e il cosignificatore (segno naturale), e poi dove portano.\n")
    for x in AD.lettura_case(C, A, d9=d9m): ap(x)
    ap("## 6. I pianeti uno per uno\n")
    ap("Posizione, dignità, case governate, signore del segno in cui stanno, catena dei signori, vicinanze, oscuramenti e aspetti.\n")
    for x in AD.lettura_pianeti(C, A): ap(x)
    ap("## 7. Relazioni e dipendenze\n")
    for x in AD.lettura_relazioni(C, A): ap(x)
    # ---------------- 4. dasha
    ap("## 8. Daśā Vimśottarī\n")
    ap(f"Nakṣatra della Luna: **{dasha['nakshatra']}**, signore **{dasha['signore']}**; saldo alla nascita {dasha['saldo_anni']} anni. Convenzione: {dasha['convenzione']}. I periodi sono individuali e si calcolano sul Rāśi.\n")
    rows = [[m['pianeta'], m['anni'], m['inizio'].strftime('%d/%m/%Y'), m['fine'].strftime('%d/%m/%Y'), ('retrogrado alla nascita' if C1.pl[m['pianeta']]['stato'] == 'R' else ''), f"{ordinale(C1.pl[m['pianeta']]['casa'])} casa, {C1.segno_casa(C1.pl[m['pianeta']]['casa'])}"] for m in dasha['mahadasha']]
    ap(tab(['Mahādaśā', 'Anni', 'Inizio', 'Fine', 'Nota', 'Posizione natale'], rows))
    cur = dasha['corrente']
    if cur:
        ap(f"**In corso al {(dasha_rif or dt.datetime.utcnow()).strftime('%d/%m/%Y')}**: Mahādaśā **{cur['maha']['pianeta']}** ({cur['maha']['inizio'].strftime('%m/%Y')}–{cur['maha']['fine'].strftime('%m/%Y')}), Antardaśā **{cur['antar']['pianeta']}** ({cur['antar']['inizio'].strftime('%m/%Y')}–{cur['antar']['fine'].strftime('%m/%Y')}).\n")
    for x in AD.note_periodi(C1, dasha): ap(x + '\n')
    # ---------------- 5. D9
    if not d9m:
        ap("## 9. Navāṃśa (D9): l'essenza\n")
        ap(f"Il Navāṃśa (ascendente **{A9['lagna']}**) si legge come essenza nativa e in modo spirituale; non è la kuṇḍalī (D24). Il Rāśi dice come ci si manifesta, il Navāṃśa che cosa si è.\n")
        ap(tab(['Pianeta', 'Rāśi', 'Navāṃśa', 'Casa D9', 'Dignità in D9', 'Vargottama'], [[p, PP[p]['segno_nome'], A9['pianeti'][p]['segno'], cs(A9['pianeti'][p]['casa']), A9['pianeti'][p]['dignita'] if A9['pianeti'][p]['dignita'] not in ('neutro', 'nd') else '', 'sì' if PP[p]['vargottama'] else ''] for p in ORDINE]))
        ess = LD.essenza_d9(C1, C9, A1, A9, PP)
    else:
        ap("## 9. Rāśi di riferimento\n")
        ap(tab(['Pianeta', 'Segno Rāśi', 'Casa Rāśi', 'Segno Navāṃśa', 'Casa Navāṃśa', 'Vargottama'], [[p, PP[p]['segno_nome'], C1.pl[p]['casa'], SEGNI[C9.pl[p]['segno']], C9.pl[p]['casa'], 'sì' if PP[p]['vargottama'] else ''] for p in ORDINE]))
        ess = LD.essenza_d9(C1, C9, A1, A9, PP)
    for x in ess: ap(x + '\n')
    # ---------------- 6. regole
    ap("## 10. Regole applicate\n")
    ap(tab(['Regola', 'Fonte', 'Titolo', 'Enunciato (dalle lezioni)', 'Applicata a'], [list(r) for r in LD.tabella_regole()]))
    # ---------------- 7. limiti
    ap("## 11. Limiti e note metodologiche\n")
    ap("- **Come si comunica**: non si dice la prima percezione; delicatezza e niente proiezioni della propria esperienza; niente diagnosi mediche, sulla salute si resta vaghi; morte, allontanamento o distacco di un genitore hanno lo stesso aspetto nel tema (L45–L47)." + LD.T('K13') + "\n")
    ap("- **Ora e luogo**: ogni pochi minuti l'ascendente e il Navāṃśa possono cambiare; verificare l'ora (L19, L47).\n- **Ayanāṃśa**: uso il Centro Galattico 0° Sagittario e riconosce valido anche Lahiri (circa 3° di differenza).\n- **Regole**: D01–D25 vengono dalla lezione del 20/12/2026, E01–E16 da un esempio di lezione (lezioni 42–46), K01–K13 da un altro caso di studio (lezione 47). Sono scritte in forma generale ma nate su casi singoli: ogni tema è un caso a sé, e il profilo è un'ipotesi ragionata, non una predizione.\n- **Horā e dati**: la Horā (D2) la calcolo con lo schema parāśarico (segni dispari: prima metà Sole, seconda Luna; segni pari: il contrario) e la leggo come indicazione di polarizzazione; prima di scrivere il profilo ricontrollo case, signori, dipendenze e congiunzioni (sezione 2).\n- **Interpretazioni**: le frasi marcate «interpretazione» sono mie inferenze psicologiche; le propongo solo se le condizioni del tema coincidono; la lettura intuitiva è dichiarata a parte.\n")
    if d9m: ap("- **Navāṃśa come carta principale**: segno e case sono quelli del Navāṃśa; nakṣatra, pāda e daśā restano quelli del Rāśi.\n")
    # ---------------- 8. sintesi
    ap("## 12. Sintesi finale\n")
    for x in pts: ap(f"- {x}")
    for x in ess[-2:-1]: ap(f"- {x.replace('**', '')}")
    if cur: ap(f"- Periodo in corso: Mahādaśā di {cur['maha']['pianeta']}, Antardaśā di {cur['antar']['pianeta']}.")
    ap("\n*Ogni tema è un caso a sé: la lettura va rifinita con il libero arbitrio (svatantrya). Nulla qui è ineluttabile.*\n")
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
