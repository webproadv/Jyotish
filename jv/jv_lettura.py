"""Lettura relazionale del tema: nessun punteggio. Ogni conclusione nasce da relazioni (chi governa, chi abita, chi aspetta,
dove stanno i segni governati, quali case si collegano) e viene motivata. Metodo ricavato dalle lezioni 42–47."""
import jv_rules as R
from jv_calc import SEGNI
from jv_analyze import ORDINE, CLASSICI, ordinale, dist

MALEFICI = R.AFFLITTORI            # Marte, Saturno, Rahu, Ketu, Plutone, Urano (corso)
BENEFICI = R.BENEFICI              # Giove, Luna

EFFETTO_IN_CASA = {
    'Sole': "porta in primo piano l'individualità e l'ego: la casa diventa «luminosa» e centrale, imperante nel bene e nel male",
    'Luna': "porta emotività, memoria affettiva e sensibilità: l'area diventa un punto di vincolo emotivo, legato alla madre",
    'Marte': "accende la casa: la rende reattiva, conflittuale, capace di separare ciò che serve da ciò che non serve",
    'Mercurio': "porta comunicazione e dialettica; riflette i caratteri dei pianeti vicini senza avere un'impronta propria forte",
    'Giove': "espande e protegge: porta senso di giustizia, fiducia e orientamento dharmico",
    'Venere': "porta relazione, desiderio di armonia, bellezza e attaccamento",
    'Saturno': "rallenta, comprime e ostacola: dà rigore e responsabilità ma anche privazione e blocco",
    'Rahu': "porta illusione e oscuramento (tamas): enfatizza ciò che è irreale, segreto o ambiguo",
    'Ketu': "porta distacco e distruzione improvvisa (Rudra): rompe per liberare, ma l'esperienza è traumatica",
    'Urano': "porta rottura degli schemi e impulso al cambiamento, in modo improvviso",
    'Nettuno': "dissolve i confini: dà sensibilità, empatia e percezione, ma anche confusione e dispersione",
    'Plutone': "inabissa e contrae: analizza in profondità, complica e rende pesante la casa in cui sta",
}

def lista(x, e='e'):
    x = [str(i) for i in x]
    return '' if not x else x[0] if len(x) == 1 else ', '.join(x[:-1]) + f' {e} ' + x[-1]

TEMA = {1: "identità e corpo", 2: "famiglia d'origine e bisogni primari", 3: "fratelli, scuola e primi contatti", 4: "madre e ambiente emotivo",
        5: "espressione di sé, creatività e figli", 6: "lavoro quotidiano e norme", 7: "relazioni di coppia e legami", 8: "inconscio e trasformazione",
        9: "svadharma, fede e guru", 10: "azione, status e realizzazione", 11: "collettività e amicizie", 12: "ritiro e trascendenza"}
def breve(n): return TEMA[n]
def case_txt(hs): return ('la ' + ordinale(hs[0]) + ' casa') if len(hs) == 1 else ('le case ' + lista(ordinale(h) for h in hs))

def casa_di_segno(C, nome_segno): return C.casa_del_segno(nome_segno)

# ------------------------------------------------------------------ condizione di un pianeta (relazioni, non punti)
def condizione(C, p):
    """Restituisce dict(sostegni=[testi], pressioni=[testi]) per il pianeta p."""
    d = C.pl[p]; seg = SEGNI[d['segno']]; S = []; P = []
    nodo = p in ('Rahu', 'Ketu')
    dg = R.dignita(p, seg)[0]
    if dg == 'domicilio': S.append(f"in casa propria ({seg})")
    elif dg == 'esaltazione': S.append(f"esaltato in {seg}")
    elif dg == 'esilio': P.append(f"in esilio in {seg}")
    elif dg == 'caduta': P.append(f"in caduta in {seg}")
    if not nodo and d['stato'] == 'R' and p not in ('Sole', 'Luna'):
        P.append("retrogrado: non funziona come dovrebbe (se benefico diventa in parte malefico, se malefico lo diventa di più)")
    osc = [x for x in C.oscuramenti() if x['luminare'] == p]
    for x in osc: P.append(x['testo'])
    if not nodo:
        for q, o in C.congiunzioni(p):
            if q in ('Rahu', 'Ketu') and any(x['nodo'] == q and x['caso'] == 'stesso segno' for x in osc): continue
            if q in MALEFICI: P.append(f"congiunto a {q} ({o}°, {'molto vicino' if o <= 3 else 'vicino'})")
            elif q in BENEFICI: S.append(f"congiunto a {q} ({o}°)")
        for q, off in C.aspetti_su_pianeta(p):
            if q in MALEFICI: P.append(f"aspettato da {q} (aspetto {off}ª, BPHS)")
            elif q in BENEFICI: S.append(f"aspettato da {q} (aspetto {off}ª, BPHS)")
        cb = C.combustione(p)
        if cb and cb['combusto'] and p != 'Mercurio': P.append(f"molto vicino al Sole ({cb['orbe']}°): combusto (BPHS)")
        if p == 'Mercurio' and cb and cb['combusto']: S.append(f"vicino al Sole ({cb['orbe']}°): non è combusto ma ne assume e amplifica i caratteri (L47)")
        if d['casa'] in R.DUSTHANA: P.append(f"in {ordinale(d['casa'])} casa, una casa di limite da oltrepassare")
        if d['casa'] in R.KENDRA: S.append(f"in {ordinale(d['casa'])} casa (kendra): mantiene la forza nel tempo")
    return dict(sostegni=S, pressioni=P)

def frase_condizione(C, p):
    c = condizione(C, p)
    if not c['sostegni'] and not c['pressioni']: return 'senza particolari sostegni né afflizioni'
    parts = []
    if c['sostegni']: parts.append('sostenuto da: ' + '; '.join(c['sostegni']))
    if c['pressioni']: parts.append('messo sotto pressione da: ' + '; '.join(c['pressioni']))
    return ' — '.join(parts)

def _corto(t):
    t = t.split(': ')[0] if t.startswith('retrogrado') else t
    return t.split(' (BPHS')[0].replace(', BPHS','')

def frase_breve(C, p):
    c = condizione(C, p); S = [_corto(x) for x in c['sostegni'] if 'kendra' not in x][:3]; P = [_corto(x) for x in c['pressioni']][:3]
    if not S and not P: return 'senza sostegni né afflizioni particolari'
    return (('sostegni: ' + '; '.join(S)) if S else '') + (' | ' if S and P else '') + (('pressioni: ' + '; '.join(P)) if P else '')

def tono(C, p):
    """Parola riassuntiva, non numerica: come arriva il pianeta alla casa che influenza."""
    c = condizione(C, p); s, pr = len(c['sostegni']), len(c['pressioni'])
    if p in ('Rahu', 'Ketu'): return 'nodo (agisce per oscuramento)'
    if s and not pr: return 'sostenuto'
    if pr and not s: return 'sotto pressione'
    if s and pr: return 'ambivalente (sostegni e pressioni insieme)'
    return 'neutro'

# ------------------------------------------------------------------ descrizioni discorsive: palesato o modificato
VOLTI = {
 'Sole': ("individualità forte, centralità e senso di autorità", "ego ipertrofico, bisogno di conferme e dominanza"),
 'Luna': ("sensibilità, empatia e memoria affettiva che nutre", "dipendenza emotiva, umore instabile e ferite legate alla madre"),
 'Marte': ("coraggio, determinazione e capacità di separare ciò che non serve", "collera, impulsività e conflitto che distrugge"),
 'Mercurio': ("comunicazione, adattabilità e intelligenza di relazione", "dispersione, ambiguità e nervosismo"),
 'Giove': ("fiducia, senso di giustizia, guida ed espansione", "eccesso, dogmatismo e ottimismo ingenuo"),
 'Venere': ("armonia, capacità di legame e gusto", "attaccamento, dipendenza dall'approvazione e illusione affettiva"),
 'Saturno': ("rigore, responsabilità, resistenza e distacco lucido", "chiusura, privazione, freddezza e blocco"),
 'Rahu': ("ambizione che spinge oltre i confini e curiosità per l'ignoto", "illusione, ossessione e oscuramento"),
 'Ketu': ("distacco, intuizione spirituale e capacità di tagliare", "rotture traumatiche e svuotamento"),
 'Urano': ("originalità, libertà e intuito che rinnova", "rottura improvvisa, instabilità e ribellione"),
 'Nettuno': ("sensibilità sottile, ispirazione e compassione", "confusione, evasione e dissoluzione dei confini"),
 'Plutone': ("profondità, capacità di trasformare e di guardare l'ombra", "ossessione, controllo e crisi che inabissano"),
}
LUCE_ST = ('luce', 'prev_luce'); OMBRA_ST = ('ombra', 'prev_ombra')

def _flat(t):
    import re
    t = t.split(': ')[0] if t.startswith('vicino al Sole') else t
    t = re.sub(r"\s*\((?:[^()]*(?:aspetto|BPHS|\d+\.\d+°)[^()]*)\)", '', t)
    t = re.sub(r"\s*\(([^()]*)\)", r" in \1" if t.startswith('in casa') or t.startswith('esaltato') or t.startswith('in esilio') or t.startswith('in caduta') else r" (\1)", t)
    return t.replace('(molto vicino)', 'molto vicino').strip()

def _peso(t):
    t0 = t.lower()
    if t0.startswith(('in casa propria', 'esaltato')): return 2
    if t0.startswith(('in esilio', 'in caduta')): return 2
    if 'oscura' in t0 or 'oscurato' in t0 or 'eclissi' in t0: return 2
    if 'molto vicino' in t0 or '(1.' in t0 or '(0.' in t0 or '(2.' in t0 or '(3.' in t0: return 2
    if t0.startswith('retrogrado'): return 1
    return 1

def esito(C, p):
    """Come arriva un pianeta: luce / prev_luce / equilibrio / prev_ombra / ombra / neutro. Valutazione interna, non mostrata."""
    c = condizione(C, p)
    S = [x for x in c['sostegni'] if 'kendra' not in x]; P = c['pressioni']
    ws = sum(_peso(x) for x in S); wp = sum(_peso(x) for x in P)
    if p in ('Rahu', 'Ketu'): wp += 1
    if p in ('Rahu', 'Ketu') and not S and not P:
        return 'ombra', '', 'per sua natura agisce per oscuramento e distacco, senza nulla che ne attenui l\'effetto'
    if not S and not P: st = 'neutro'
    elif ws and not wp: st = 'luce'
    elif wp and not ws: st = 'ombra'
    elif ws >= wp + 2: st = 'prev_luce'
    elif wp >= ws + 2: st = 'prev_ombra'
    else: st = 'equilibrio'
    S = sorted(S, key=lambda x: -_peso(x)); P = sorted(P, key=lambda x: -_peso(x))
    return st, (_flat(_corto(S[0])) if S else ''), (_flat(_corto(P[0])) if P else '')

def volto(C, p):
    """Quale volto del pianeta si manifesta e che cosa lo modifica."""
    luce, ombra = VOLTI[p]; st, s, pr = esito(C, p)
    if st == 'luce': return f"{p} si manifesta nel suo volto migliore ({luce}), perché {s}"
    if st == 'prev_luce': return f"in {p} prevale il lato positivo ({luce}), perché {s}; ma {pr} lo modifica e può farne affiorare {ombra}"
    if st == 'equilibrio': return f"{p} oscilla tra due volti: {luce} (perché {s}) e {ombra} (perché {pr})"
    if st == 'prev_ombra': return f"in {p} emerge soprattutto il lato difficile ({ombra}), perché {pr}; il sostegno ({s}) attenua ma non rovescia il quadro"
    if st == 'ombra': return f"{p} porta soprattutto il lato difficile ({ombra}), perché {pr}; le qualità ({luce}) restano possibili ma non si manifestano da sole"
    return f"{p} agisce in modo diretto ({luce}); il lato d'ombra ({ombra}) si accende solo se altre forze lo spingono"

def _items(txt, n=3):
    parti = [x.strip().rstrip('.') for x in (txt or '').replace(' — ', '; ').split(';') if x.strip()]
    parti = [p[0].lower() + p[1:] if p and not p[:2].isupper() else p for p in parti]
    return ', '.join(parti[:n])

def _segno_testo(C, n, nome_seg, lord_list, nat=False):
    a = R.SEGNO_ATTR[nome_seg]; tr = _items(a.get('tratti'), 3); om = _items(a.get('ombra'), 2)
    stati = [(L,) + esito(C, L) for L in lord_list if L in C.pl]
    pre = f"il segno naturale {nome_seg}" if nat else f"il segno {nome_seg}"
    if not stati: return f"{pre} porta {tr}."
    sig = lista(x[0] for x in stati)
    luci = [x for x in stati if x[1] in LUCE_ST]; ombre = [x for x in stati if x[1] in OMBRA_ST]; altri = [x for x in stati if x[1] in ('equilibrio', 'neutro')]
    if luci and not ombre and not altri:
        return f"{pre} porta {tr}, e il suo signore ({sig}) sta bene ({luci[0][2]}): questi tratti si palesano con chiarezza."
    if ombre and not luci and not altri:
        return f"{pre} porta {tr}, ma il suo signore ({sig}) è in difficoltà ({ombre[0][3]}): i tratti faticano a palesarsi e prende spazio il lato d'ombra del segno ({om})."
    ps = [x[2] for x in stati if x[2]]; pp = [x[3] for x in stati if x[3]]
    return f"{pre} porta {tr}; il suo signore ({sig}) però ha sostegni ({ps[0] if ps else 'pochi'}) e difficoltà ({pp[0] if pp else 'lievi'}) insieme: i tratti si vedono ma vengono modificati, e nelle situazioni di pressione affiora il lato d'ombra ({om})."

def descrizione_casa(C, n):
    seg = C.segno_casa(n); nat = SEGNI[n-1]; sl_seg, sl_nat = C.signori_casa(n)
    par = []
    t = _segno_testo(C, n, seg, [L for L in sl_seg if L in C.pl])
    par.append(f"La {ordinale(n)} casa ({TEMA[n]}) cade in {seg}: " + t)
    if nat != seg:
        t2 = _segno_testo(C, n, nat, [L for L in sl_nat if L in C.pl and L not in sl_seg], nat=True)
        par[-1] += ' Inoltre ' + t2
    occ = C.occupanti(n)
    if occ:
        fr = []
        for p in occ:
            sh = [L for L in C.signori_casa(C.pl[p]['casa'])[0] if L != p and L in C.pl]
            x = volto(C, p)
            if sh:
                st = esito(C, sh[0])[0]
                x += f" (ombreggiato da {sh[0]}, che è {'sostenuto' if st in LUCE_ST else 'in difficoltà' if st in OMBRA_ST else 'ambivalente' if st == 'equilibrio' else 'senza modifiche forti'})"
            fr.append(x[0].upper() + x[1:] + '.')
        par.append("Chi abita la casa. " + ' '.join(fr))
    else:
        par.append("Nessun pianeta abita la casa: i suoi temi passano dai signori e da chi la aspetta.")
    seen = set(); fl = []
    for L in sl_seg + sl_nat:
        if L in seen or L not in C.pl: continue
        seen.add(L); X = C.pl[L]['casa']; st, s, pr = esito(C, L)
        occX = C.occupanti(X, escludi=(L,))
        dove = 'resta nella casa stessa' if X == n else f"porta i temi della casa in {ordinale(X)} ({TEMA[X]}{', con ' + lista(occX) if occX else ''})"
        eff = {'luce': 'dove sta bene', 'prev_luce': 'dove prevalgono i sostegni', 'equilibrio': 'dove sostegni e difficoltà si equivalgono',
               'prev_ombra': 'dove prevalgono le difficoltà', 'ombra': 'dove è in difficoltà', 'neutro': 'senza modifiche forti'}[st]
        fl.append(f"{L} {dove}, {eff}")
    if fl: par.append("Dove portano i signori. " + (lambda z: z[0].upper() + z[1:])('; '.join(fl)) + '.')
    rel = []
    for (casa, da, nota) in R.DIPENDENZE:
        if casa == n:
            o = C.occupanti(da); rel.append(f"dipende dalla {ordinale(da)} ({TEMA[da]}; {'vi stanno ' + lista(o) if o else 'vuota'})")
    am = [q for q, o in C.aspetti_su_casa(n) if q in MALEFICI]; ab = [q for q, o in C.aspetti_su_casa(n) if q in BENEFICI]
    if am: rel.append(f"è premuta da {lista(am)}")
    if ab: rel.append(f"è sostenuta da {lista(ab)}")
    for k in [k for k in R.KARAKA_CASA.get(n, []) if k in C.pl][:2]:
        st = esito(C, k)[0]
        rel.append(f"il suo significatore naturale {k} {'sta bene' if st in LUCE_ST else 'è in difficoltà' if st in OMBRA_ST else 'è ambivalente' if st == 'equilibrio' else 'non ha modifiche forti'}")
    if rel: par.append("Relazioni con il resto del tema. La casa " + '; '.join(rel) + '.')
    pal, mod = [], []
    for L in dict.fromkeys(sl_seg + sl_nat + occ):
        if L not in C.pl: continue
        st = esito(C, L)[0]
        if st in LUCE_ST: pal.append(L)
        elif st in OMBRA_ST or st == 'equilibrio': mod.append(L)
    if pal or mod:
        s_ = "In sintesi, "
        if pal: s_ += f"ciò che portano {lista(pal)} si palesa con più chiarezza"
        if pal and mod: s_ += ", mentre "
        if mod: s_ += f"ciò che portano {lista(mod)} arriva modificato, e spesso nel suo lato d'ombra"
        s_ += ". La casa va letta tenendo insieme ciò che il segno promette e ciò che le forze che la attraversano le concedono davvero."
        par.append(s_)
    return '\n\n'.join(par)

def descrizione_pianeta(C, p):
    d = C.pl[p]; casa = d['casa']; seg = SEGNI[d['segno']]
    t = volto(C, p)[0].upper() + volto(C, p)[1:] + '.'
    sh = [L for L in C.signori_casa(casa)[0] if L != p and L in C.pl]
    if sh:
        st = esito(C, sh[0])[0]
        t += f" Sta in {seg}, in {ordinale(casa)} casa ({TEMA[casa]}); il signore {sh[0]} lo ombreggia e, " + ('essendo sostenuto, ne favorisce l\'espressione' if st in LUCE_ST else 'essendo in difficoltà, ne devia l\'espressione' if st in OMBRA_ST else 'essendo ambivalente, ne rende l\'espressione incostante' if st == 'equilibrio' else 'senza modifiche forti, non ne cambia il carattere') + '.'
    gov = C.case_governate(p)
    if gov: t += f" Governa {case_txt(gov)} ({lista(TEMA[h] for h in gov)}): quello che accade a {p} si riflette su queste aree."
    return t

# ------------------------------------------------------------------ una casa
def forze_casa(C, n):
    """Liste (testo) di ciò che sostiene e di ciò che preme sulla casa, con le motivazioni."""
    S, P = [], []
    for p in C.occupanti(n):
        if p in MALEFICI: P.append(f"{p} (malefico) è nella casa")
        elif p in BENEFICI: S.append(f"{p} (benefico) è nella casa")
    for q, off in C.aspetti_su_casa(n):
        if q in MALEFICI: P.append(f"{q} la aspetta (BPHS, aspetto {off}ª)")
        elif q in BENEFICI: S.append(f"{q} la aspetta (BPHS, aspetto {off}ª)")
    if n == 7:
        for p in C.occupanti(7):
            if p in ('Marte', 'Saturno', 'Ketu'): P.append(f"Kuja-doṣa: {p} nella casa dei legami (corso, L47)")
    sl_seg, sl_nat = C.signori_casa(n)
    visti = set()
    for L in list(dict.fromkeys(sl_seg + sl_nat)):
        if L not in C.pl or L in visti: continue
        visti.add(L)
        c = condizione(C, L)
        ruolo = 'signore del segno' if L in sl_seg else 'signore del segno naturale'
        if c['pressioni'] and not c['sostegni']: P.append(f"il {ruolo} {L} è sotto pressione ({c['pressioni'][0]})")
        elif c['sostegni'] and not c['pressioni']: S.append(f"il {ruolo} {L} è sostenuto ({c['sostegni'][0]})")
        elif c['pressioni'] and c['sostegni']: P.append(f"il {ruolo} {L} è ambivalente: {c['sostegni'][0]}, ma {c['pressioni'][0]}")
    if n in R.DUSTHANA and not C.occupanti(n): pass
    return S, P

def nodo_casa(C, n):
    """Frase di lettura: dove portano i signori e che cosa preme o sostiene, senza conteggi."""
    sl_seg, sl_nat = C.signori_casa(n)
    pr = [L for L in dict.fromkeys(sl_seg + sl_nat) if L in C.pl]
    parti = []
    for L in pr[:3]:
        X = C.pl[L]['casa']; c = condizione(C, L)
        dove = 'resta nella casa stessa' if X == n else f"porta i suoi temi in {ordinale(X)} ({breve(X)})"
        extra = ''
        if c['pressioni']: extra = f", e qui è sotto pressione ({_corto(c['pressioni'][0])})"
        elif c['sostegni']: extra = f", e qui è sostenuto ({_corto(c['sostegni'][0])})"
        parti.append(f"{L} {dove}{extra}")
    occ = C.occupanti(n)
    t = f"I signori della {ordinale(n)} ({breve(n)}): " + '; '.join(parti) + '.' if parti else ''
    if occ:
        mal = [p for p in occ if p in MALEFICI]; ben = [p for p in occ if p in BENEFICI]
        if mal and not ben: t += f" Dentro la casa {'agisce' if len(mal)==1 else 'agiscono'} {lista(mal)}, che {'la rende' if len(mal)==1 else 'la rendono'} più sensibile e meno protetta."
        elif ben and not mal: t += f" Dentro la casa {'agisce' if len(ben)==1 else 'agiscono'} {lista(ben)}, che {'la protegge' if len(ben)==1 else 'la proteggono'}."
        elif mal and ben: t += f" Dentro la casa convivono {lista(ben)} (protezione) e {lista(mal)} (tensione)."
    asp_m = [q for q, o in C.aspetti_su_casa(n) if q in MALEFICI]; asp_b = [q for q, o in C.aspetti_su_casa(n) if q in BENEFICI]
    if asp_m: t += f" Da fuori {'la preme' if len(asp_m)==1 else 'la premono'} {lista(asp_m)}."
    if asp_b: t += f" Da fuori {'la sostiene' if len(asp_b)==1 else 'la sostengono'} {lista(asp_b)}."
    for (casa, da, nota) in R.DIPENDENZE:
        if casa == n:
            o = C.occupanti(da)
            t += f" Dipende dalla {ordinale(da)} ({breve(da)}), dove {'stanno ' + lista(o) if o else 'non sta nessuno'}."
    return t.strip()

def lettura_casa(C, n, calc0=None):
    seg = C.segno_casa(n); nat = SEGNI[n-1]; sl_seg, sl_nat = C.signori_casa(n)
    tag = []
    if n in R.KENDRA: tag.append('kendra')
    if n in R.DUSTHANA: tag.append('dusthāna (casa da oltrepassare)')
    out = [f"### {n}ª casa — {seg} (cosignificatore: {nat})" + (f" — {R.CASE[n]['sanscrito']}" if R.CASE[n].get('sanscrito') not in (None, '', '—') else '') + "\n"]
    out.append(f"*{R.CASE[n]['significato']}.* Gruppo {R.GRUPPO[n]}{(' · ' + ', '.join(tag)) if tag else ''}.\n")
    out.append(f"La casa si legge con due significatori: il segno in cui cade ({seg}) e il segno naturale ({nat}), «perché la prima casa è sempre legata ad Ariete, la seconda al Toro e così via» (L42).\n")
    # -------- occupanti
    out.append("**Chi la abita**\n")
    occ = C.occupanti(n)
    if not occ:
        out.append(f"- Nessun pianeta: la casa è vuota, ma non per questo inattiva. Si legge dai suoi signori e da chi la aspetta (R016, L42).")
    for p in occ:
        d = C.pl[p]; gov = C.case_governate(p)
        riga = f"- **{p}** a {d['gradi']:.1f}°: {EFFETTO_IN_CASA[p]}."
        out.append(riga)
        out.append(f"  - Condizione: {frase_condizione(C, p)}.")
        if p in ('Rahu', 'Ketu'):
            lum = 'Luna' if p == 'Rahu' else 'Sole'
            out.append(f"  - Come nodo, {p} {'oscura la Luna' if p == 'Rahu' else 'oscura il Sole'} (L42, L47); qui sta in {seg}.")
        if gov:
            parti = []
            for h in gov:
                o = C.occupanti(h, escludi=(p,))
                parti.append(f"la {ordinale(h)} ({C.segno_casa(h)}; {breve(h)}; {'vi stanno ' + lista(o) if o else 'vuota'})")
            altre = [h for h in gov if h != n]
            chiusa = f" Governa anche la {ordinale(n)}: la casa si regge in parte su ciò che lo abita." if n in gov else ''
            if altre: out.append(f"  - Governa {lista(parti)}: collega la {ordinale(n)} casa {'a questa casa' if len(altre)==1 else 'a queste case'}, perché ciò che accade a {p} si riflette {'su di essa' if len(altre)==1 else 'su di esse'} (L47).{chiusa}")
            else: out.append(f"  - Governa solo {lista(parti)}: sta nella casa che governa.")
        elif p not in ('Rahu', 'Ketu'):
            out.append(f"  - Non governa segni del tema: agisce soprattutto per la casa in cui sta.")
        for L in sl_seg:
            if L != p and L in C.pl:
                out.append(f"  - Il signore del segno in cui sta, {L}, lo «ombreggia» (R018): {L} è in {ordinale(C.pl[L]['casa'])} casa ({frase_breve(C, L)}).")
    out.append('')
    # -------- signori
    out.append("**Chi la governa**\n")
    visti = set()
    for L in sl_seg + sl_nat:
        if L in visti: continue
        visti.add(L)
        ruoli = []
        if L in sl_seg: ruoli.append(f"signore del segno {seg}")
        if L in sl_nat: ruoli.append(f"signore del segno naturale {nat}")
        if L not in C.pl: out.append(f"- **{L}** ({' e '.join(ruoli)}) non è presente nel tema."); continue
        d = C.pl[L]; X = d['casa']
        if X == n: rel = f"sta nella casa stessa: la casa si regge su sé stessa e ne porta in pieno carattere e condizione"
        elif X == 1: rel = f"sta in 1ª casa: i temi della {ordinale(n)} sono vissuti in prima persona e toccano l'identità"
        elif X in R.DUSTHANA: rel = f"sta in {ordinale(X)} casa ({breve(X)}): i temi della {ordinale(n)} passano per una casa di limite, di prova o di trasformazione"
        else: rel = f"sta in {ordinale(X)} casa ({breve(X)}): lega i temi della {ordinale(n)} a quelli della {ordinale(X)}"
        out.append(f"- **{L}** ({' e '.join(ruoli)}) — {SEGNI[d['segno']]} {d['gradi']:.1f}°, {rel}. Condizione: {frase_breve(C, L)}.")
    out.append('')
    # -------- influenze
    asp = C.aspetti_su_casa(n)
    if asp:
        out.append("**Chi la aspetta (aspetti, dal BPHS)**\n")
        for q, off in asp:
            nat_q = R.NATURA[q]
            out.append(f"- {q} ({nat_q}) dalla {ordinale(C.pl[q]['casa'])} casa, aspetto {off}ª: " + ("porta pressione sui temi della casa." if q in MALEFICI else "porta sostegno e apertura." if q in BENEFICI else "porta il suo carattere senza spostare l'equilibrio."))
        out.append('')
    # -------- collegamenti
    out.append("**Collegamenti con altre case**\n")
    def contenuto(h):
        o = C.occupanti(h)
        return f"{ordinale(h)} casa ({C.segno_casa(h)}; {breve(h)}): " + (f"vi stanno {lista(o)}" if o else "vuota")
    ci = 0
    for (casa, da, nota) in R.DIPENDENZE:
        if casa == n: out.append(f"- Dipende dalla {contenuto(da)}. {nota[0].upper()+nota[1:]}."); ci += 1
        elif da == n: out.append(f"- Alimenta la {contenuto(casa)}. {nota[0].upper()+nota[1:]}."); ci += 1
    gr = [h for h in range(1, 13) if R.GRUPPO[h] == R.GRUPPO[n] and h != n]
    out.append(f"- Stesso gruppo ({R.GRUPPO[n]}): " + '; '.join(contenuto(h) for h in gr) + '.')
    opp = R.COMPLEMENTARI[n]
    out.append(f"- Asse complementare: la {contenuto(opp)}. «Ogni segno ha il suo complementare, quello che gli manca per completarsi» (L42).")
    out.append('')
    # -------- significatore naturale
    kar = R.KARAKA_CASA.get(n, [])
    kar = [k for k in kar if k in C.pl]
    if kar:
        out.append("**Significatori naturali della casa (BPHS)**\n")
        for k in kar:
            d = C.pl[k]
            out.append(f"- **{k}**: sta in {SEGNI[d['segno']]}, {ordinale(d['casa'])} casa; {frase_condizione(C, k)}.")
        out.append('')
    # -------- equilibrio
    S, P = forze_casa(C, n)
    out.append("**Come si distribuiscono le forze**\n")
    if S: out.append("- Sostegni: " + '; '.join(S) + '.')
    if P: out.append("- Pressioni: " + '; '.join(P) + '.')
    out.append('')
    out.append(f"**Nodo di lettura**: {nodo_casa(C, n)}\n")
    out.append("**Descrizione della casa** (dopo aver messo in relazione tutti gli elementi sopra)\n")
    out.append(descrizione_casa(C, n) + '\n')
    return '\n'.join(out)

# ------------------------------------------------------------------ un pianeta
def lettura_pianeta(C, p, calc0=None, d9m=False):
    d = C.pl[p]; seg = SEGNI[d['segno']]; casa = d['casa']
    out = [f"### {p} — {seg} {d['gradi']:.1f}° — {ordinale(casa)} casa\n"]
    P0 = calc0['punti'][p] if calc0 else None
    riga = f"- **Posizione**: {ordinale(casa)} casa ({C.segno_casa(casa)}; {breve(casa)})"
    if P0: riga += f"; nakṣatra {P0['nakshatra']} pāda {P0['pada']}"
    if d['stato'] == 'R' and p not in ('Rahu', 'Ketu'): riga += '; retrogrado'
    if P0 and P0['vargottama']: riga += '; vargottama (stesso segno nel Rāśi e nel Navāṃśa)'
    out.append(riga + '.')
    out.append(f"- **Natura (corso)**: {R.PIANETA_ATTR[p]['natura']}.")
    out.append(f"- **Condizione**: {frase_condizione(C, p)}.")
    sg, nt = C.signori_casa(casa)
    for L in sg:
        if L != p and L in C.pl:
            extra = ''
            if p in C.NODO_LUM and C.NODO_LUM[p] == L: extra = f" Qui è {p} a oscurare {L}, non il contrario."
            out.append(f"- **Signore del segno in cui sta**: {L} ({ordinale(C.pl[L]['casa'])} casa; {frase_breve(C, L)}). Lo «ombreggia» (R018): ciò che {p} fa dipende anche da come sta {L}.{extra}")
    cos = [L for L in nt if L != p and L in C.pl]
    if cos: out.append(f"- **Cogovernatore della casa** (segno naturale {SEGNI[casa-1]}): " + '; '.join(f"{L} ({ordinale(C.pl[L]['casa'])} casa; {frase_breve(C, L)})" for L in cos) + '.')
    gov = C.case_governate(p)
    if gov:
        parti = []
        for h in gov:
            o = C.occupanti(h, escludi=(p,))
            parti.append(f"la {ordinale(h)} ({C.segno_casa(h)}; {'vi stanno ' + lista(o) if o else 'vuota'})")
        out.append(f"- **Case che governa**: {lista(parti)}. Le case governate sono collegate fra loro e alla casa dove {p} sta: ciò che accade a {p} si riflette su tutte (L47).")
    elif p not in ('Rahu', 'Ketu'):
        out.append("- **Case che governa**: nessun segno del tema è nel suo domicilio.")
    cj = [f"{q} ({o}°)" for q, o in C.congiunzioni(p)]
    if cj: out.append("- **Congiunzioni**: " + ', '.join(cj) + '.')
    asp = C.aspetti_su_pianeta(p)
    if asp: out.append("- **Aspettato da (BPHS)**: " + ', '.join(f"{q} ({off}ª)" for q, off in asp) + '.')
    if casa == 7 and p in ('Marte', 'Saturno', 'Ketu'): out.append(f"- **Kuja-doṣa (corso)**: {p} è in 7ª, la casa delle relazioni: la «compromette» (L47).")
    for x in C.oscuramenti():
        if p in (x['nodo'], x['luminare']): out.append(f"- **Oscuramento**: {x['testo']}.")
    for path in C.catene_governo(p)[:3]:
        steps = [s for s in path if s.get('verso')]
        if steps and any('in 1ª casa' in (s.get('nota') or '') for s in path):
            out.append("- **Catena di governo (metodo del docente)**: " + ' → '.join(f"{s['passo']} → {s['verso']} ({s['dove']})" for s in steps) + " → il cerchio si chiude in 1ª casa: l'esito ricade sull'identità."); break
    out.append(f"- **Significatore naturale (corso)**: {R.KARAKA_PIANETA.get(p, '—')}.\n")
    out.append('**Descrizione**\n')
    out.append(descrizione_pianeta(C, p) + '\n')
    return '\n'.join(out)

# ------------------------------------------------------------------ relazioni fra case
def sezione_relazioni(C):
    out = []
    out.append("Il docente chiede di non guardare le case una per una: i pianeti collegano le case che governano e quelle in cui stanno. Qui sono raccolti i legami principali.\n")
    out.append("### Case unite da uno stesso signore\n")
    trov = False
    for p in ORDINE:
        if p in ('Rahu', 'Ketu') or p not in C.pl: continue
        gov = C.case_governate(p)
        if len(gov) >= 2:
            trov = True
            casa = C.pl[p]['casa']
            temi = ' e '.join(f"{ordinale(h)} ({breve(h)})" for h in gov)
            out.append(f"- **{p}** governa {temi} e sta in {ordinale(casa)} casa ({breve(casa)}). Le tre aree sono legate: ciò che pesa su {p} ({frase_breve(C, p)}) ricade su tutte. " + ("Governa anche la casa in cui sta." if casa in gov else ""))
    if not trov: out.append("- Nessun pianeta governa due case del tema.")
    out.append('')
    out.append("### Dove vanno a finire i pianeti dell'ascendente\n")
    l1 = [p for p in C.occupanti(1)]
    if not l1: out.append("- La 1ª casa è vuota: si legge dai suoi signori.")
    for p in l1:
        gov = C.case_governate(p)
        if gov:
            out.append(f"- **{p}** è in 1ª e governa " + lista(f"la {ordinale(h)} ({breve(h)}; {'vi stanno ' + lista(C.occupanti(h, escludi=(p,))) if C.occupanti(h, escludi=(p,)) else 'senza altri occupanti'})" for h in gov) + ": le case che interagiscono subito con la prima (L47).")
    out.append('')
    out.append("### Catene di governo\n")
    fatte = 0
    for p in ORDINE:
        if p in ('Rahu', 'Ketu') or p not in C.pl: continue
        for path in C.catene_governo(p)[:4]:
            steps = [s for s in path if s.get('verso')]
            if len(steps) >= 2 and any('in 1ª casa' in (s.get('nota') or '') for s in path):
                out.append(f"- **{p}**: " + ' → '.join(f"{s['passo']} ({s['verso']}, {s['dove']})" for s in steps) + " → si chiude in 1ª casa. " + f"Il fattore finale pesa su {p} e su ciò che esso governa.")
                fatte += 1; break
        if fatte >= 6: break
    if not fatte: out.append("- Nessuna catena lunga si chiude in 1ª casa.")
    out.append('')
    out.append("### Significatori naturali sotto afflizione\n")
    sig = [('Luna', 'la madre e la memoria emotiva'), ('Sole', 'il padre e l\'individualità'), ('Venere', 'la partner e le relazioni'), ('Giove', 'la guida, la tradizione e i figli'), ('Marte', 'le relazioni maschili e l\'energia d\'azione'), ('Saturno', 'il distacco e il rigore')]
    for p, tema in sig:
        if p not in C.pl: continue
        c = condizione(C, p)
        if c['pressioni']: out.append(f"- **{p}** ({tema}) sta in {ordinale(C.pl[p]['casa'])} casa, sotto pressione da: {'; '.join(_corto(x) for x in c['pressioni'])}.")
    out.append('')
    return '\n'.join(out)

# ------------------------------------------------------------------ sintesi finale
def sintesi(C, A, calc0, d9m, dasha):
    P0 = calc0['punti']; out = []; ap = out.append
    nm = 'Navāṃśa' if d9m else 'Rāśi'
    ap("## 12. Sintesi finale\n")
    ap(f"Il quadro è ricavato dalle relazioni descritte nelle sezioni precedenti ({nm}). Ogni punto indica da quali relazioni nasce; non è una predizione e non sostituisce la lettura di un astrologo.\n")
    lag = SEGNI[C.asc]; sa = R.SEGNO_ATTR[lag]; l_seg, l_nat = C.signori_casa(1)
    ap(f"### 1. L'impronta di base: ascendente {lag}\n")
    ap(descrizione_casa(C, 1)); ap('')
    ap(f"*Di cui il segno ha bisogno (corso): {sa.get('manca','')}.*")
    ap('')
    ln = C.pl['Luna']; sl = C.pl['Sole']
    ap("### 2. Emotività e identità: Luna, Sole, Ātma-kāraka\n")
    ap(f"- **Luna** in {SEGNI[ln['segno']]}, {ordinale(ln['casa'])} casa, nakṣatra {P0['Luna']['nakshatra']}: {frase_condizione(C, 'Luna')}.")
    ap(f"- **Sole** in {SEGNI[sl['segno']]}, {ordinale(sl['casa'])} casa: {frase_condizione(C, 'Sole')}.")
    if sl['segno'] == C.asc: ap("- Ascendente e Sole nello stesso segno: la visione di sé e l'immagine esterna dicono la stessa cosa, quindi un'individualità forte e poco incline a cambiare idea (L47).")
    ak = A['atma_karaka']['pianeta']
    ap(f"- **Ātma-kāraka**: {ak}, il pianeta più avanzato per grado: {frase_condizione(C, ak)}. Indica le caratteristiche orientative dell'anima, ma si legge insieme a ascendente e Navāṃśa (L42).")
    ap('')
    ap("### 3. Come si distribuiscono le forze tra le aree della vita\n")
    nomi = {'dharma': 'Dharma (identità, creatività, svadharma)', 'artha': 'Artha (mezzi, quotidianità, azione)', 'kama': 'Kama (relazioni, desiderio, collettività)', 'moksha': 'Mokṣa (radici, trasformazione, liberazione)'}
    for g in ('dharma', 'artha', 'kama', 'moksha'):
        hs = [h for h in range(1, 13) if R.GRUPPO[h] == g]
        ap(f"**{nomi[g]}**\n")
        for h in hs:
            ap(f"- **{ordinale(h)} casa** ({C.segno_casa(h)}; {breve(h)}). {nodo_casa(C, h)}")
        ap('')
    ap("### 4. Relazioni chiave\n")
    chiavi = []
    for p in ORDINE:
        if p in ('Rahu', 'Ketu') or p not in C.pl: continue
        gov = C.case_governate(p)
        if len(gov) >= 2: chiavi.append(f"**{p}** unisce la {' e la '.join(ordinale(h) for h in gov)}: le aree «{'» e «'.join(breve(h) for h in gov)}» si influenzano a vicenda e dipendono da {p}, che sta in {ordinale(C.pl[p]['casa'])} casa ({frase_breve(C, p)}).")
    for x in C.oscuramenti(): chiavi.append(f"**{x['testo']}**: per il docente Rahu oscura la Luna e Ketu il Sole; il luminare oscurato non può essere letto come un signore che sostiene.")
    for e in A['eclissi']:
        if e['tipo'] == 'indiretta': chiavi.append(f"**{e['nodo']} sull'ascendente**, che è governato da {e['luminare']}: oscura il signore dell'ascendente (L42).")
    for p in C.occupanti(7):
        if p in ('Marte', 'Saturno', 'Ketu'): chiavi.append(f"**Kuja-doṣa**: {p} in 7ª casa mette sotto pressione le relazioni stabili (L47).")
    for p in ORDINE:
        if p not in ('Rahu', 'Ketu', 'Sole', 'Luna') and p in C.pl and C.pl[p]['stato'] == 'R': chiavi.append(f"**{p} retrogrado** in {ordinale(C.pl[p]['casa'])} casa: la sua azione funziona male e porta forza retrograda nei suoi periodi (R013, R020).")
    for k in A['nodi_karmici'][:3]:
        chiavi.append(f"**{k['pianeta']}** è un punto di convergenza: " + '; '.join(k['motivi'][:3]) + '.')
    if not chiavi: chiavi.append("Nessuna relazione si impone sulle altre: il quadro è distribuito.")
    for c in chiavi: ap('- ' + c)
    ap('')
    cur = dasha['corrente']
    if cur:
        ap("### 5. Il periodo in corso (daśā Vimśottarī, calcolato sul Rāśi)\n")
        pm = cur['maha']['pianeta']; pa = cur['antar']['pianeta']
        gm = C.case_governate(pm); ga = C.case_governate(pa)
        ap(f"- **Mahādaśā di {pm}**: dà il quadro generale. {pm} sta in {ordinale(C.pl[pm]['casa'])} casa ({breve(C.pl[pm]['casa'])}) e governa {case_txt(gm) if gm else 'nessuna casa del tema'}: sono queste le aree che il periodo mette in primo piano. Condizione: {frase_condizione(C, pm)}.")
        ap(f"- **Antardaśā di {pa}**: porta i karma in corso. {pa} sta in {ordinale(C.pl[pa]['casa'])} casa e governa {case_txt(ga) if ga else 'nessuna casa del tema'}. Condizione: {frase_condizione(C, pa)}.")
        ap('')
    ap("*Il docente avverte che ogni tema è un caso a sé e che la lettura va rifinita con il Navāṃśa, i periodi e il libero arbitrio (svatantrya). Nulla qui è ineluttabile.*\n")
    return '\n'.join(out)
