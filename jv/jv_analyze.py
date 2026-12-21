"""Motore di analisi del Rāśi-chakra (e del Navāṃśa) secondo il corso (priorità) + BPHS.
Ogni conclusione porta con sé le fattori/fonti che l'hanno prodotta (tracciabilità)."""
import datetime as dt
from jv_calc import SEGNI, PIANETI, NAKSHATRA, NAK_LORD, DASHA_ORDER, DASHA_YEARS, segno_di
import jv_rules as R

CLASSICI = ['Sole','Luna','Marte','Mercurio','Giove','Venere','Saturno']
ORDINE = ['Sole','Luna','Marte','Mercurio','Giove','Venere','Saturno','Rahu','Ketu','Urano','Nettuno','Plutone']

def ordinale(n): return f'{n}ª'
def dist(a, b):
    """distanza angolare minima in gradi tra due longitudini"""
    d = abs(a-b) % 360
    return min(d, 360-d)

class Carta:
    """asc: indice segno 0..11; pl: {pianeta: dict(lon=float assoluta 0..360, stato='')}"""
    def __init__(self, asc_lon, pl, nome='Rāśi (D1)'):
        self.nome = nome
        self.asc_lon = asc_lon
        self.asc = segno_di(asc_lon)
        self.pl = {p: dict(d) for p, d in pl.items()}
        for p, d in self.pl.items():
            d['segno'] = segno_di(d['lon']); d['gradi'] = d['lon'] % 30
            d['casa'] = (d['segno'] - self.asc) % 12 + 1
            d.setdefault('stato', '')
        self.__cache = {}

    # ---------- elementari
    def segno_casa(self, n): return SEGNI[(self.asc + n - 1) % 12]
    def segno_naturale(self, n): return SEGNI[n-1]
    def casa_del_segno(self, segno): return (SEGNI.index(segno) - self.asc) % 12 + 1
    def occupanti(self, n, escludi=()): return [p for p in ORDINE if p in self.pl and self.pl[p]['casa']==n and p not in escludi]
    def case_governate(self, p):
        """case (numeri) i cui segni sono in domicilio di p (schema del corso, con co-governatori moderni)"""
        return [n for n in range(1,13) if p in R.DOMICILIO[self.segno_casa(n)]]
    def case_naturali_governate(self, p):
        return [n for n in range(1,13) if p in R.DOMICILIO[SEGNI[n-1]]]
    def signori_casa(self, n):
        """(signori del segno in cui cade la casa, signori del segno naturale n)"""
        return list(R.DOMICILIO[self.segno_casa(n)]), list(R.DOMICILIO[SEGNI[n-1]])
    def pos(self, p):
        d = self.pl[p]; return f"{SEGNI[d['segno']]} {d['gradi']:.1f}°, {ordinale(d['casa'])} casa"

    # ---------- aspetti (BPHS)
    def aspetti_su_casa(self, n):
        out = []
        for p, d in self.pl.items():
            for off in R.ASPETTI_BPHS.get(p, [7]):
                if (d['casa'] + off - 2) % 12 + 1 == n and d['casa'] != n:
                    out.append((p, off))
        return out
    def aspetti_su_pianeta(self, p): return [(q,off) for (q,off) in self.aspetti_su_casa(self.pl[p]['casa']) if q != p]

    # ---------- congiunzioni
    def congiunzioni(self, p, max_orb=6.0):
        out = []
        for q, d in self.pl.items():
            if q == p: continue
            if d['segno'] == self.pl[p]['segno']:
                o = dist(d['lon'], self.pl[p]['lon'])
                if o <= max_orb: out.append((q, round(o, 2)))
        return sorted(out, key=lambda x: x[1])
    def eclissi(self):
        out = []
        for (a, b, t) in (('Luna','Rahu','lunare'), ('Sole','Ketu','solare'), ('Luna','Ketu','lunare (Ketu)'), ('Sole','Rahu','solare (Rahu)')):
            if a in self.pl and b in self.pl and self.pl[a]['segno']==self.pl[b]['segno']:
                o = round(dist(self.pl[a]['lon'], self.pl[b]['lon']),2)
                inten = 'vicinissimi: effetto molto potente' if o <= 3 else 'vicini (≤6°): effetto forte' if o <= 6 else 'stesso segno ma orbe largo: effetto presente ma meno intenso (L42: più vicini sono, più è potente)'
                out.append(dict(tipo=t, luminare=a, nodo=b, orbe=o, intensita=inten,
                                nota=('definita dal docente (L47/L42)' if t in ('lunare','solare') else 'estensione: nel corso sono citate solo Luna+Rahu e Sole+Ketu')))
        lagna_signori = [x for x in R.DOMICILIO[SEGNI[self.asc]] if x in ('Sole','Luna')]
        for nodo in ('Ketu','Rahu'):
            if nodo in self.pl and self.pl[nodo]['segno'] == self.asc and lagna_signori:
                lum = lagna_signori[0]
                if self.pl[lum]['segno'] != self.asc:      # se fosse nello stesso segno sarebbe già una eclissi diretta
                    o = round(dist(self.pl[nodo]['lon'], self.asc_lon), 2)
                    out.append(dict(tipo='indiretta', luminare=lum, nodo=nodo, orbe=o,
                                    intensita='vicinissimo all\'ascendente: effetto molto potente' if o <= 3 else 'nello stesso segno dell\'ascendente',
                                    nota=f'{nodo} è sull\'ascendente e il segno dell\'ascendente è governato da {lum}: il docente lo legge come oscuramento del signore dell\'ascendente («eclissi», L42)'))
        return out
    NODO_LUM = {'Rahu': 'Luna', 'Ketu': 'Sole'}
    def oscuramenti(self):
        """Regola del corso: Rahu oscura la Luna, Ketu oscura il Sole. Tre casi:
        1) nodo e luminare nello stesso segno (eclissi: più sono vicini, più pesa);
        2) il nodo sta in un segno governato dal luminare che oscura (es. Ketu in Leone): il luminare «padrone di casa» è oscurato;
        3) il nodo è sul segno dell'ascendente e il luminare ne è signore (eclissi indiretta)."""
        out = []
        for nodo, lum in self.NODO_LUM.items():
            if nodo not in self.pl or lum not in self.pl: continue
            sn = self.pl[nodo]['segno']
            if sn == self.pl[lum]['segno']:
                o = round(dist(self.pl[lum]['lon'], self.pl[nodo]['lon']), 2)
                out.append(dict(nodo=nodo, luminare=lum, caso='stesso segno', orbe=o, peso=(-3 if o <= 3 else -2 if o <= 6 else -1),
                                testo=f"{nodo} oscura {lum}: stesso segno, orbe {o}° (eclissi)"))
            elif lum in R.DOMICILIO[SEGNI[sn]]:
                out.append(dict(nodo=nodo, luminare=lum, caso='nel segno del luminare', orbe=None, peso=-2,
                                testo=f"{nodo} oscura {lum}: sta in {SEGNI[sn]}, segno governato da {lum}"))
            if sn == self.asc and lum in R.DOMICILIO[SEGNI[self.asc]] and self.pl[lum]['segno'] != self.asc and sn != self.pl[lum]['segno'] and not any(x['nodo'] == nodo and x['caso'] == 'nel segno del luminare' for x in out):
                out.append(dict(nodo=nodo, luminare=lum, caso='sull\'ascendente', orbe=round(dist(self.pl[nodo]['lon'], self.asc_lon), 2), peso=-1,
                                testo=f"{nodo} è sull'ascendente governato da {lum}: oscura il signore dell'ascendente"))
        return out
    def combustione(self, p):
        if p not in R.COMBUST: return None
        orb_d, orb_r = R.COMBUST[p]
        o = dist(self.pl[p]['lon'], self.pl['Sole']['lon'])
        lim = orb_r if self.pl[p]['stato'].startswith('R') else orb_d
        return dict(orbe=round(o,2), limite=lim, combusto=o <= lim)

    # ---------- forza di un pianeta (tabella trasparente)
    def forza(self, p):
        d = self.pl[p]; F = []   # (peso, testo, fonte)
        dg, dtxt = R.dignita(p, SEGNI[d['segno']])
        if dg == 'domicilio': F.append((2, dtxt, 'corso R009'))
        elif dg == 'esaltazione': F.append((1, dtxt, 'corso R010'))
        elif dg == 'esilio': F.append((-1, dtxt, 'corso R011'))
        elif dg == 'caduta': F.append((-2, dtxt, 'corso R012'))
        if p not in ('Rahu','Ketu'):
            for L in R.DOMICILIO[SEGNI[d['segno']]]:
                if L == p: continue
                if L in R.AMICI.get(p, ()): F.append((1, f'nel segno di {L}, suo amico naturale', 'BPHS (amicizie)'))
                elif L in R.NEMICI.get(p, ()) or L in R.NEMICI_CORSO.get(p, ()): F.append((-1, f'nel segno di {L}, suo nemico', 'BPHS/corso (amicizie)'))
            if p in R.KARAKA_CASA.get(d['casa'], []): F.append((1, f"significatore naturale della {ordinale(d['casa'])} casa in cui si trova", 'BPHS cap. 32'))
        if d['stato'] in ('R','RC') and p not in ('Rahu','Ketu'):
            F.append((-1, 'retrogrado: funziona male (benefico → in parte malefico; malefico → più malefico)', 'corso R013'))
        if d['casa'] in R.DUSTHANA: F.append((-1, f"in {ordinale(d['casa'])} casa (dusthāna): casa che limita e va oltrepassata", 'corso L25/L30/L43'))
        if d['casa'] in R.KENDRA: F.append((1, f"in {ordinale(d['casa'])} casa (kendra): mantiene forza nel tempo", 'corso L20/L46'))
        osc = [x for x in self.oscuramenti() if x['luminare'] == p]
        for x in osc: F.append((x['peso'], x['testo'], 'corso L42/L47 (Rahu oscura la Luna, Ketu il Sole)'))
        for q, o in self.congiunzioni(p):
            if q == p: continue
            if any(x['nodo'] == q and x['caso'] == 'stesso segno' for x in osc): continue
            peso = 0
            if q in R.AFFLITTORI and p not in ('Rahu','Ketu'): peso = -2 if o <= 3 else -1
            elif q in R.BENEFICI: peso = 1
            if p == 'Sole' and q == 'Mercurio': peso = 0
            if peso: F.append((peso, f"congiunto a {q} ({o}°, {'piena' if o<=3 else 'vedica ≤6°'})", 'corso L36/L44/L47'))
        for q, off in self.aspetti_su_pianeta(p):
            if q in R.AFFLITTORI and p not in ('Rahu','Ketu'): F.append((-1, f"aspettato da {q} ({off}ª)", 'BPHS (aspetti)'))
            elif q in R.BENEFICI: F.append((1, f"aspettato da {q} ({off}ª)", 'BPHS (aspetti)'))
        cb = self.combustione(p)
        if cb and cb['combusto']:
            if p == 'Mercurio': F.append((0, f"vicino al Sole ({cb['orbe']}°): nel corso non è «combusto», ma assume e amplifica i caratteri solari", 'corso L47'))
            else: F.append((-1, f"combusto dal Sole ({cb['orbe']}° ≤ {cb['limite']}°)", 'BPHS'))
        s = sum(f[0] for f in F)
        lab = 'forte' if s >= 3 else 'buono' if s >= 1 else 'medio' if s == 0 else 'debole' if s == -1 else 'compromesso'
        if p in ('Rahu','Ketu'): lab = 'n.d. (nodo)'
        return dict(punteggio=s, livello=lab, fattori=[dict(peso=a, testo=b, fonte=c) for a,b,c in F])

    # ---------- casa
    def analisi_casa(self, n):
        seg = self.segno_casa(n); nat = SEGNI[n-1]
        occ = self.occupanti(n)
        l_seg, l_nat = self.signori_casa(n)
        lords = []
        for L in dict.fromkeys(l_seg + l_nat):
            if L not in self.pl: continue
            ruoli = []
            if L in l_seg: ruoli.append(f'signore del segno {seg} (segno in cui cade la casa)')
            if L in l_nat: ruoli.append(f'cosignificatore: signore del segno naturale {nat}')
            f = self.forza(L)
            lords.append(dict(pianeta=L, ruoli=ruoli, dove=self.pos(L), casa=self.pl[L]['casa'], dignita=R.dignita(L, SEGNI[self.pl[L]['segno']])[0],
                              stato=self.pl[L]['stato'], forza=f['livello'], punteggio=f['punteggio']))
        asp = self.aspetti_su_casa(n)
        F = []
        for p in occ:
            nat_p = R.NATURA[p]
            if p in R.AFFLITTORI: F.append((-1, f'{p} ({nat_p}) occupa la casa: la «complica»' + (' (R001: nascita/esordio con tratti forti)' if n==1 else ''), 'corso R001/L45'))
            elif p in R.BENEFICI: F.append((1, f'{p} (benefico) occupa la casa', 'corso'))
            else: F.append((0, f'{p} ({nat_p}) occupa la casa', 'corso'))
        for q, off in asp:
            if q in R.AFFLITTORI: F.append((-1, f'aspettata da {q} ({off}ª)', 'BPHS (aspetti)'))
            elif q in R.BENEFICI: F.append((1, f'aspettata da {q} ({off}ª)', 'BPHS (aspetti)'))
        for L in lords:
            lv = L['livello'] if 'livello' in L else L['forza']
            w = {'forte':1,'buono':1,'medio':0,'debole':-1,'compromesso':-1}[lv]
            if w: F.append((w, f"{L['pianeta']} ({' / '.join(L['ruoli'])}) è {lv}: {L['dove']}", 'corso R016/R018'))
        if n == 2:
            for L in lords:
                if L['casa'] == 8 and 'signore del segno' in ' '.join(L['ruoli']): F.append((-2, f"il signore della 2ª ({L['pianeta']}) è nell'8ª: forte destabilizzazione (catena 2→4→8)", 'corso R008'))
        if n == 7:
            mal = [p for p in occ if p in ('Marte','Saturno','Ketu')]
            if mal: F.append((-2, f"Kuja-doṣa (corso): {', '.join(mal)} in 7ª: la casa dei legami è messa sotto pressione", 'corso L47/R002'))
        s = sum(a for a,_,_ in F)
        lab = 'sostenuta' if s >= 2 else 'discreta' if s == 1 else 'mista/neutra' if s >= -1 else 'sotto pressione' if s >= -3 else 'compromessa'
        note = []
        if not occ: note.append('casa vuota: si legge guardando i governatori; se sono forti la casa è comunque importante (R016)')
        if len(occ) >= 2: note.append('casa attenzionata (più fattori): ma non si legge «prima» delle altre (L42)')
        return dict(casa=n, segno=seg, segno_naturale=nat, gruppo=R.GRUPPO[n], kendra=n in R.KENDRA, dusthana=n in R.DUSTHANA,
                    significato=R.CASE[n]['significato'], sanscrito=R.CASE[n]['sanscrito'], occupanti=[dict(pianeta=p, gradi=round(self.pl[p]['gradi'],2)) for p in occ],
                    signori=lords, aspetti_ricevuti=[dict(da=q, aspetto=o) for q,o in asp], fattori=[dict(peso=a, testo=b, fonte=c) for a,b,c in F],
                    punteggio=s, livello=lab, note=note)

    # ---------- catene
    def catena_dispositori(self, p):
        """p → segno → signore classico → … fino a un pianeta in domicilio (fattore finale) o a un ciclo. Co-governatori elencati ad ogni passo."""
        path, seen, cur = [], [p], p
        while True:
            sg = SEGNI[self.pl[cur]['segno']]
            lords = R.DOMICILIO[sg]
            if cur in lords:
                path.append(dict(da=cur, segno=sg, signori=lords, esito='in domicilio: fattore finale')); break
            nxt = R.signore_classico(sg)
            if nxt not in self.pl: break
            path.append(dict(da=cur, segno=sg, signori=lords, esito=''))
            if nxt in seen:
                ciclo = seen[seen.index(nxt):]
                path[-1]['esito'] = 'ciclo: ' + ' → '.join(ciclo + [nxt]); return dict(percorso=path, finale=None, ciclo=ciclo)
            seen.append(nxt); cur = nxt
        return dict(percorso=path, finale=cur, ciclo=None)

    def catene_governo(self, p, max_depth=4, max_paths=8):
        """Catena dei signori secondo il docente (L46–L47): pianeta → case che governa → chi vi sta (o, se vuota, i signori del segno naturale) → …
        Termina quando arriva in 1ª casa, quando ripete un pianeta o a profondità massima."""
        paths = []
        def rec(cur, path, seen, depth):
            if len(paths) >= max_paths: return
            hs = self.case_governate(cur)
            if not hs: paths.append(path + [dict(nota=f'{cur} non governa segni (punto focale)')]); return
            for h in hs:
                occ = self.occupanti(h, escludi=seen)
                if occ:
                    nxt = [(q, f'{q} occupa la {ordinale(h)} casa ({self.segno_casa(h)})') for q in occ]
                else:
                    nat = [q for q in R.DOMICILIO[SEGNI[h-1]] if q in self.pl and q not in seen]
                    nxt = [(q, f'{ordinale(h)} casa vuota → si passa ai signori del segno naturale {SEGNI[h-1]}: {q}') for q in nat]
                if not nxt:
                    paths.append(path + [dict(passo=f'{cur} governa {ordinale(h)} casa ({self.segno_casa(h)})', nota='nessun nuovo fattore: fine')]); continue
                for q, why in nxt:
                    step = dict(passo=f'{cur} governa {ordinale(h)} casa ({self.segno_casa(h)})', verso=q, perche=why, dove=self.pos(q))
                    term = self.pl[q]['casa'] == 1 or depth+1 >= max_depth
                    if term: paths.append(path + [step, dict(nota=('terminale: ' + q + ' è in 1ª casa' if self.pl[q]['casa']==1 else 'profondità massima'))])
                    else: rec(q, path + [step], seen + [q], depth+1)
        rec(p, [], [p], 0)
        paths.sort(key=lambda pa: (0 if any('terminale' in (x.get('nota') or '') and 'in 1ª casa' in (x.get('nota') or '') for x in pa) else 1, len(pa)))
        return paths

    # ---------- analisi di un pianeta (le verifiche richieste dall'utente)
    def analisi_pianeta(self, p):
        d = self.pl[p]; seg = SEGNI[d['segno']]; casa = d['casa']
        dg = R.dignita(p, seg)
        f = self.forza(p)
        cg_seg, cg_nat = self.signori_casa(casa)
        # signore del segno dove sta (≡ signori del segno della casa in whole-sign)
        disp = []
        for L in cg_seg:
            if L == p or L not in self.pl: continue
            fl = self.forza(L)
            infl = 'positiva' if fl['livello'] in ('forte','buono') else 'negativa' if fl['livello'] in ('debole','compromesso') else 'neutra/mista'
            if R.NATURA[L] in ('malefico','dirompente') and fl['livello'] in ('forte','buono'):
                infl = 'forte ma di natura malefica: «ombreggia» il pianeta, pesa più del pianeta ospitato (R018)'
            elif fl['livello'] in ('forte','buono'):
                infl = 'positiva (signore forte)'
            elif fl['livello'] in ('debole','compromesso'):
                infl = 'negativa: signore debole/compromesso, non sostiene ciò che ospita'
            if p in self.NODO_LUM and self.NODO_LUM[p] == L:
                infl = f'negativa: {p} oscura {L}, signore del segno in cui sta' + (f'; anche se {L} è {fl["livello"]}, il nodo ne offusca la luce e non ne riceve sostegno' if fl['livello'] in ('forte', 'buono') else '; il signore non può sostenerlo')
            disp.append(dict(pianeta=L, dove=self.pos(L), forza=fl['livello'], natura=R.NATURA[L], influenza=infl, fattori=fl['fattori']))
        cosign = []
        for L in cg_nat:
            if L == p or L not in self.pl: continue
            fl = self.forza(L)
            cosign.append(dict(pianeta=L, dove=self.pos(L), forza=fl['livello'], natura=R.NATURA[L]))
        gov = []
        for n in self.case_governate(p):
            a = self.analisi_casa(n)
            gov.append(dict(casa=n, segno=self.segno_casa(n), livello=a['livello'], occupanti=[o['pianeta'] for o in a['occupanti']]))
        gov_nat = [n for n in self.case_naturali_governate(p) if n not in self.case_governate(p)]
        dosha = []
        if casa == 7 and p in ('Marte','Saturno','Ketu'): dosha.append('Kuja-doṣa (corso): malefico in 7ª, la casa dei legami è messa sotto pressione (L47)')
        if casa in (1,2,4,7,8,12) and p == 'Marte': dosha.append('Maṅgala/Kuja-doṣa tradizionale: Marte in ' + ordinale(casa) + ' dal Lagna (annotazione; il corso lo estende ai malefici in 7ª)')
        for e in self.eclissi():
            if p in (e['luminare'], e['nodo']): dosha.append(f"eclissi {e['tipo']}: {e['luminare']} + {e['nodo']} nello stesso segno (orbe {e['orbe']}°) — {e['nota']}")
        for x in self.oscuramenti():
            if p in (x['nodo'], x['luminare']) and x['caso'] != 'stesso segno': dosha.append('oscuramento: ' + x['testo'])
        return dict(pianeta=p, segno=seg, gradi=round(d['gradi'],2), casa=casa, stato=d['stato'], natura=R.NATURA[p], dignita=dg[0], dignita_testo=dg[1],
                    divergenze_bphs=R.note_divergenza_bphs(p, seg), forza=f, casa_info=dict(significato=R.CASE[casa]['significato'], gruppo=R.GRUPPO[casa], kendra=casa in R.KENDRA, dusthana=casa in R.DUSTHANA,
                    segno_casa=self.segno_casa(casa), segno_naturale=SEGNI[casa-1]),
                    signore_del_segno=disp, cosignificatore_casa=cosign, case_governate=gov, case_naturali_governate_senza_segno=gov_nat,
                    congiunzioni=[dict(con=q, orbe=o, piena=o<=3) for q,o in self.congiunzioni(p)], aspetti_ricevuti=[dict(da=q, aspetto=o) for q,o in self.aspetti_su_pianeta(p)],
                    combustione=self.combustione(p), dosha=dosha, catena_dispositori=self.catena_dispositori(p), catene_governo=self.catene_governo(p))

    def dipendenze(self, livelli):
        out = []
        for casa, da, nota in R.DIPENDENZE:
            out.append(dict(casa=casa, dipende_da=da, nota=nota, stato_casa=livelli[casa], stato_origine=livelli[da]))
        # regola «prime 4 case compromesse ⇒ 5ª compromessa»
        compr = [n for n in (1,2,3,4) if livelli[n] in ('compromessa','sotto pressione')]
        return out, compr

    def atma_karaka(self):
        cand = sorted(CLASSICI, key=lambda p: -self.pl[p]['gradi'])
        ak = cand[0]
        mod = [p for p in ('Urano','Nettuno','Plutone') if p in self.pl and self.pl[p]['gradi'] > self.pl[ak]['gradi']]
        return dict(pianeta=ak, gradi=round(self.pl[ak]['gradi'],2), seconda=cand[1], seconda_gradi=round(self.pl[cand[1]]['gradi'],2),
                    forza=self.forza(ak)['livello'], moderni_piu_alti=mod,
                    nota='grado più alto tra i 7 classici (esclusi nodi e ascendente); vale solo se il fattore è forte; non applicare meccanicamente (L47)')

    def analisi(self):
        casi = {n: self.analisi_casa(n) for n in range(1,13)}
        livelli = {n: casi[n]['livello'] for n in casi}
        dip, compr = self.dipendenze(livelli)
        pian = {p: self.analisi_pianeta(p) for p in ORDINE if p in self.pl}
        lagna_lords = [L for L in R.DOMICILIO[SEGNI[self.asc]] ] + [L for L in R.DOMICILIO['Ariete']]
        return dict(nome=self.nome, lagna=SEGNI[self.asc], asc_gradi=round(self.asc_lon % 30, 2), case=casi, pianeti=pian, dipendenze=dip, prime4_compromesse=compr,
                    atma_karaka=self.atma_karaka(), eclissi=self.eclissi(), oscuramenti=self.oscuramenti(), nodi_karmici=self.nodi_karmici(pian, casi))

    # ---------- convergenze: pochi fattori che si ripetono (L42: «da tante tendenze a due-tre nodi karmici»)
    def nodi_karmici(self, pian, casi):
        ev = {p: [] for p in self.pl}
        def add(p, peso, testo):
            if p in ev: ev[p].append((peso, testo))
        l1 = R.DOMICILIO[SEGNI[self.asc]]
        for L in l1: add(L, 3, f'governa l\'ascendente ({SEGNI[self.asc]})')
        for L in R.DOMICILIO['Ariete']: add(L, 1, 'cosignificatore della 1ª (Ariete)')
        for p in self.occupanti(1): add(p, 2, 'occupa la 1ª casa')
        for p in self.pl:
            if p == 'Ascendente': continue
            d = self.pl[p]
        for p, d in self.pl.items():
            o = dist(d['lon'], self.asc_lon)
            if segno_di(d['lon']) == self.asc and o <= 6: add(p, 3 if o <= 3 else 2, f'congiunto all\'ascendente ({o:.1f}°)')
        luna = self.pl['Luna']
        for L in R.DOMICILIO[SEGNI[luna['segno']]]: add(L, 2, f'signore del segno della Luna ({SEGNI[luna["segno"]]}), Candra-lagna')
        for p in self.occupanti(luna['casa']):
            if p != 'Luna': add(p, 1, 'congiunto alla Luna (stessa casa)')
        ak = self.atma_karaka()['pianeta']; add(ak, 2, 'Ātma-kāraka (grado più alto)')
        sole = self.pl['Sole']
        for L in R.DOMICILIO[SEGNI[sole['segno']]]: add(L, 1, f'signore del segno del Sole ({SEGNI[sole["segno"]]})')
        for e in self.eclissi():
            add(e['nodo'], 2, f"eclissi {e['tipo']}"); add(e['luminare'], 1, f"eclissi {e['tipo']}")
        # signori finali delle catene
        cnt = {}
        for p in self.pl:
            if p in ('Rahu','Ketu'): continue
            fin = pian[p]['catena_dispositori']['finale']
            if fin: cnt.setdefault(fin, []).append(p)
        for fin, lst in cnt.items():
            if fin and len(lst) >= 3: add(fin, 1, f'fattore finale di {len(lst)} catene di dipendenza ({", ".join(lst)})')
        # chi afflige i punti cardine
        cardine = [('Lagna', None)] + [(L, 'signore dell\'ascendente') for L in l1 if L in self.pl] + [('Luna','Luna')]
        for L in l1:
            if L in self.pl:
                for q, o in self.congiunzioni(L):
                    if q in R.AFFLITTORI: add(q, 2, f'congiunto a {L} (signore dell\'ascendente, {o}°)')
        for q,o in self.congiunzioni('Luna'):
            if q in R.AFFLITTORI: add(q, 2, f'congiunto alla Luna ({o}°)')
        for q,o in self.congiunzioni('Sole'):
            if q in R.AFFLITTORI: add(q, 1, f'congiunto al Sole ({o}°)')
        for p in self.pl:
            for n in self.case_governate(p):
                if n in (1,5,9) and self.pl[p]['casa'] in R.DUSTHANA: add(p, 1, f'governa la {ordinale(n)} (dharma) ma sta in {ordinale(self.pl[p]["casa"])} (dusthāna)')
        # chi «ombreggia» il signore dell'ascendente (signore del segno in cui sta) – L44
        for w, grp in ((2, R.DOMICILIO[SEGNI[self.asc]]), (1, R.DOMICILIO['Ariete'])):
            for L in grp:
                if L in self.pl:
                    for D in R.DOMICILIO[SEGNI[self.pl[L]['segno']]]:
                        if D != L: add(D, w, f"signore del segno in cui sta {L}, {'signore' if w==2 else 'cosignificatore'} dell'ascendente ({SEGNI[self.pl[L]['segno']]}): lo «adombra»")
        # casa naturale del segno dell'ascendente (es. Leone → 5ª): «ancora più importante» (L47)
        n_nat = self.asc + 1
        for p in self.occupanti(n_nat): add(p, 2, f'occupa la {ordinale(n_nat)} casa, naturale espansione della 1ª ({SEGNI[self.asc]} è il {n_nat}º segno)')
        # Kuja-doṣa (corso): malefico in 7ª
        for p in self.occupanti(7):
            if p in ('Marte','Saturno','Ketu'): add(p, 2, 'Kuja-doṣa: malefico in 7ª')
        # catene di governo che terminano in 1ª casa
        term = {}
        for p, a in pian.items():
            for path in a['catene_governo']:
                last = [x for x in path if x.get('verso')]
                if last and 'in 1ª casa' in (path[-1].get('nota') or ''): term.setdefault(last[-1]['verso'], set()).add(p)
        for q, src in term.items():
            if len(src) >= 1: add(q, 1 + (len(src) >= 3), f'terminale delle catene di governo di {", ".join(sorted(src))} (si chiude in 1ª casa)')
        # significatori naturali compromessi
        for p in ('Luna','Venere','Sole','Giove'):
            if p in self.pl and self.forza(p)['livello'] == 'compromesso': add(p, 1, f'significatore naturale ({R.KARAKA_PIANETA[p].split(";")[0]}) compromesso')
        res = []
        for p, e in ev.items():
            tot = sum(w for w,_ in e)
            if tot: res.append(dict(pianeta=p, peso=tot, motivi=[t for _,t in e]))
        return sorted(res, key=lambda x: -x['peso'])

# ============================================================ costruzione carta da calcolo / da input manuale
def carta_da_calcolo(calc, d9=False):
    pt = calc['punti']
    if not d9:
        pl = {p: dict(lon=pt[p]['lon'], stato=pt[p]['stato']) for p in pt if p != 'Ascendente'}
        return Carta(pt['Ascendente']['lon'], pl, 'Rāśi (D1)')
    pl = {}
    for p in pt:
        if p == 'Ascendente': continue
        d = pt[p]; sub = (d['lon'] % 30) % (30/9) * 9
        pl[p] = dict(lon=d['d9']*30 + sub, stato='')   # nel Navāṃśa la retrogradazione non conta (D26)
    a = pt['Ascendente']; sub = (a['lon'] % 30) % (30/9) * 9
    return Carta(a['d9']*30 + sub, pl, 'Navāṃśa (D9)')

def carta_manuale(ascendente, pianeti, nome='Carta inserita'):
    """ascendente: 'Leone' oppure (segno, gradi); pianeti: {nome: (segno, gradi, stato)} — per carte senza gradi usare gradi=15"""
    def lon(seg, g): return SEGNI.index(seg)*30 + g
    asc = ascendente if isinstance(ascendente, tuple) else (ascendente, 15.0)
    pl = {p: dict(lon=lon(v[0], v[1] if len(v) > 1 and v[1] is not None else 15.0), stato=(v[2] if len(v) > 2 else '')) for p, v in pianeti.items()}
    return Carta(lon(*asc), pl, nome)

# ============================================================ Vimśottarī
def vimshottari(calc, riferimento=None):
    mp = calc['punti']['Luna']; lon = mp['lon']; n = mp['nak_idx']
    amp = 360/27; frac = (lon % amp)/amp
    lord = NAK_LORD[n]; anni = DASHA_YEARS[lord]
    nascita = dt.datetime.fromisoformat(calc['input']['utc'])
    Y = 365.2425
    resto = anni*(1-frac)
    seq = DASHA_ORDER[DASHA_ORDER.index(lord):] + DASHA_ORDER[:DASHA_ORDER.index(lord)]
    # mahadasha: la prima è parziale (già trascorsa la parte frac)
    maha = []; t = nascita - dt.timedelta(days=anni*frac*Y)
    for i in range(9):
        pl = seq[i % 9]; dur = DASHA_YEARS[pl]
        inizio = t; fine = t + dt.timedelta(days=dur*Y); maha.append(dict(pianeta=pl, anni=dur, inizio=inizio, fine=fine)); t = fine
    def sub(periodo, livello):
        out = []; pl0 = periodo['pianeta']; i0 = DASHA_ORDER.index(pl0); tt = periodo['inizio']; tot = (periodo['fine'] - periodo['inizio'])
        for k in range(9):
            q = DASHA_ORDER[(i0+k) % 9]; dur = tot * DASHA_YEARS[q]/120
            out.append(dict(pianeta=q, inizio=tt, fine=tt+dur)); tt += dur
        return out
    rif = riferimento or dt.datetime.utcnow()
    cur = None
    for m in maha:
        if m['inizio'] <= rif < m['fine']:
            antar = sub(m, 2); a_cur = next(a for a in antar if a['inizio'] <= rif < a['fine'])
            prat = sub(a_cur, 3); p_cur = next(x for x in prat if x['inizio'] <= rif < x['fine'])
            cur = dict(maha=m, antar=a_cur, pratyantar=p_cur, antar_lista=antar); break
    return dict(nakshatra=NAKSHATRA[n], signore=lord, frazione_trascorsa=round(frac,4), saldo_anni=round(resto,2), mahadasha=maha, corrente=cur, convenzione=f'anno = {Y} giorni; sequenza Ketu→Venere→Sole→Luna→Marte→Rahu→Giove→Saturno→Mercurio (BPHS cap. 47)')
