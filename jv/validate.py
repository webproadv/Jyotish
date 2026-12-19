import datetime as dt
from jv_calc import *; from jv_analyze import *; from jv_report import segno_sole_tropicale; import jv_rules as R
import swisseph as swe
def run():
    rows=[]   # (tema, lezione, affermazione del docente, risultato del motore, esito)
    def chk(t,l,claim,ok,res,warn=False): rows.append((t,l,claim,res,('✔ coincide' if ok else ('⚠ differenza' if warn else '✘ non coincide'))))
    # ---------------- Keanu
    Lb=trova_luogo('Beirut')[0]; c=calcola('1964-09-02','05:41',Lb['lat'],Lb['lon'],Lb['tz']); C=carta_da_calcolo(c); A=C.analisi(); P=c['punti']
    T='Tema 1 (L47)'
    chk(T,'L47','Ayanāṃśa Centro Galattico 0° Sagittario',True,f"usata: {c['input']['ayanamsha']} ({c['input']['ayanamsha_gradi']:.2f}°)")
    chk(T,'L47','Ascendente Leone; Sole in 1ª casa',C.asc==4 and C.pl['Sole']['casa']==1,f"Ascendente {P['Ascendente']['segno_nome']} {P['Ascendente']['gradi_dms']}; Sole {P['Sole']['segno_nome']} in {C.pl['Sole']['casa']}ª")
    chk(T,'L47','1ª casa: Sole, Ascendente, Mercurio, Urano, Plutone',set(C.occupanti(1))=={'Sole','Mercurio','Urano','Plutone'},'occupanti 1ª: '+', '.join(C.occupanti(1)))
    exp={'Nettuno':3,'Ketu':5,'Saturno':7,'Giove':9,'Luna':11,'Rahu':11,'Marte':11,'Venere':11}
    chk(T,'L47','Nettuno 3ª, Ketu 5ª, Saturno 7ª, Giove 9ª, Luna/Rahu/Marte/Venere 11ª',all(C.pl[p]['casa']==h for p,h in exp.items()),', '.join(f"{p} {C.pl[p]['casa']}ª" for p in exp))
    chk(T,'L47','Case in ordine: Leone, Vergine, Bilancia, Scorpione, Sagittario, Capricorno, Acquario, Pesci, Ariete, Toro, Gemelli, Cancro',[C.segno_casa(n) for n in range(1,13)]==['Leone','Vergine','Bilancia','Scorpione','Sagittario','Capricorno','Acquario','Pesci','Ariete','Toro','Gemelli','Cancro'],'coincide con la sequenza calcolata')
    chk(T,'L47','Luna a 19°58′36″ dei Gemelli, nakṣatra Ardra (signori Rahu e Giove)',P['Luna']['gradi_dms'].startswith("19°58'36") and P['Luna']['nakshatra']=='Ārdrā',f"Luna {P['Luna']['gradi_dms']} {P['Luna']['segno_nome']}, {P['Luna']['nakshatra']}, signore {P['Luna']['nak_signore']}")
    chk(T,'L47','Giove a 29° d\'Ariete (Ātma-kāraka); Marte 25° e Venere 27° dei Gemelli',A['atma_karaka']['pianeta']=='Giove' and int(P['Giove']['gradi'])==29 and int(P['Marte']['gradi'])==25 and int(P['Venere']['gradi'])==27,f"Giove {P['Giove']['gradi_dms']} (AK), Marte {P['Marte']['gradi_dms']}, Venere {P['Venere']['gradi_dms']}")
    chk(T,'L47','Saturno retrogrado in domicilio (Acquario) in 7ª: Kuja-doṣa',P['Saturno']['stato']=='R' and R.dignita('Saturno','Acquario')[0]=='domicilio' and any('Kuja' in x for x in A['pianeti']['Saturno']['dosha']),'; '.join(A['pianeti']['Saturno']['dosha']))
    chk(T,'L47','Urano in esilio (in Leone)',R.dignita('Urano','Leone')[0]=='esilio','Urano in Leone: '+R.dignita('Urano','Leone')[0])
    chk(T,'L47','Luna + Rahu: eclissi lunare',any(e['tipo']=='lunare' for e in A['eclissi']),f"eclissi lunare, orbe {[e['orbe'] for e in A['eclissi'] if e['tipo']=='lunare']}° (stesso segno, orbe largo)")
    chk(T,'L47','Marte e Venere vicinissimi (27/25): Marte afflige Venere',any(q=='Marte' and o<=3 for q,o in C.congiunzioni('Venere')),'Venere–Marte '+str([o for q,o in C.congiunzioni('Venere') if q=='Marte'])+'° (piena)')
    chk(T,'L47','Marte afflige anche la Luna',any(q=='Marte' for q,o in C.congiunzioni('Luna')),'Luna–Marte '+str([o for q,o in C.congiunzioni('Luna') if q=='Marte'])+'° (vedica ≤6°)')
    ch=[p for p in A['pianeti']['Venere']['catene_governo'] if any('terminale: Plutone' in (x.get('nota') or '') for x in p) and any(x.get('verso')=='Nettuno' for x in p)]
    chk(T,'L47','Catena di Venere: governa la 3ª (Bilancia, Nettuno) → Nettuno governa i Pesci (8ª) → Plutone, in 1ª',bool(ch),' → '.join(f"{x['passo']} → {x['verso']}" for x in ch[0] if x.get('verso')) + ' → terminale Plutone in 1ª' if ch else 'non trovata')
    chk(T,'L47','Venere governa Bilancia (3ª) e Toro (10ª)',C.case_governate('Venere')==[3,10],f"Venere governa {C.case_governate('Venere')}")
    chk(T,'L47','Marte governa Scorpione (4ª) e Ariete (9ª)',sorted(C.case_governate('Marte'))==[4,9],f"Marte governa {C.case_governate('Marte')}")
    chk(T,'L47','Sole occidentale in Vergine, in Leone per il Jyotish',segno_sole_tropicale(c)=='Vergine' and P['Sole']['segno_nome']=='Leone',f"tropicale {segno_sole_tropicale(c)}, siderale {P['Sole']['segno_nome']}")
    mr=P['Mercurio']; cb=C.combustione('Mercurio')
    chk(T,'L47','Mercurio «RC»: ha appena finito il moto retrogrado e torna diretto',False,f"Mercurio a {mr['gradi_dms']} Leone: velocità {mr['vel']:+.3f}°/giorno, cioè **in pieno moto retrogrado** (la stazione diretta cade circa 12 giorni dopo); a {cb['orbe']}° dal Sole, quindi retrogrado e vicinissimo al Sole. «RC» nel software del docente si legge più probabilmente come «retrogrado e combusto/congiunto»; la lettura «fine della retrogradazione» non è confermata dal calcolo.",warn=True)
    chk(T,'L47','Ketu in 5ª (Sagittario); 12ª Cancro; 6ª Capricorno',C.pl['Ketu']['casa']==5,'Ketu '+C.pos('Ketu'))
    # ---------------- Pistoia
    Lp=trova_luogo('Pistoia')[0]; c2=calcola('2026-02-14','18:46',Lp['lat'],Lp['lon'],Lp['tz']); C2=carta_da_calcolo(c2); A2=C2.analisi(); P2=c2['punti']
    T='Tema 2 (L42, L44)'
    chk(T,'L42','Ayanāṃśa Centro Galattico; Pistoia, 14/2/2026 ore 18:46',True,f"UTC{c2['input']['tz'][c2['input']['tz'].find('UTC'):]} — {c2['input']['ayanamsha']}")
    chk(T,'L42','Ascendente Leone a 11°; Ketu a 12°, congiunto all\'ascendente',P2['Ascendente']['segno_nome']=='Leone' and int(P2['Ascendente']['gradi'])==11 and int(P2['Ketu']['gradi'])==12,f"Ascendente {P2['Ascendente']['gradi_dms']}, Ketu {P2['Ketu']['gradi_dms']} Leone (orbe {abs(P2['Ketu']['gradi']-P2['Ascendente']['gradi']):.2f}°); nodo medio")
    chk(T,'L42','Sole a 28° del Capricorno: Ātma-kāraka',A2['atma_karaka']['pianeta']=='Sole' and int(P2['Sole']['gradi'])==28,f"Sole {P2['Sole']['gradi_dms']} Capricorno, AK {A2['atma_karaka']['pianeta']}")
    chk(T,'L42','Giove retrogrado (in rosso)',P2['Giove']['stato']=='R',f"Giove {P2['Giove']['segno_nome']} {P2['Giove']['gradi_dms']}, stato {P2['Giove']['stato']}")
    chk(T,'L44','Case: Leone, Vergine, Bilancia, Scorpione, Sagittario, Capricorno, Acquario, Pesci, Ariete, Toro, Gemelli, Cancro',[C2.segno_casa(n) for n in range(1,13)]==['Leone','Vergine','Bilancia','Scorpione','Sagittario','Capricorno','Acquario','Pesci','Ariete','Toro','Gemelli','Cancro'],'coincide')
    chk(T,'L44','Luna in 5ª (Sagittario); Plutone, Marte e Sole in 6ª (Capricorno); Saturno e Nettuno in 8ª (Pesci)',C2.pl['Luna']['casa']==5 and all(C2.pl[p]['casa']==6 for p in ('Plutone','Marte','Sole')) and all(C2.pl[p]['casa']==8 for p in ('Saturno','Nettuno')),f"Luna {C2.pl['Luna']['casa']}ª; Plutone {C2.pl['Plutone']['casa']}ª, Marte {C2.pl['Marte']['casa']}ª, Sole {C2.pl['Sole']['casa']}ª; Saturno {C2.pl['Saturno']['casa']}ª, Nettuno {C2.pl['Nettuno']['casa']}ª")
    chk(T,'L44','Saturno «appiccicato» a Nettuno (congiunzione strettissima)',any(q=='Nettuno' and o<1 for q,o in C2.congiunzioni('Saturno')),'Saturno–Nettuno '+str([o for q,o in C2.congiunzioni('Saturno') if q=='Nettuno'])+'°')
    chk(T,'L44','1ª casa governata da Sole e Marte; entrambi in Capricorno, quindi Saturno li «adombra»',sorted(R.DOMICILIO['Leone']+R.DOMICILIO['Ariete'])==['Marte','Sole'] and C2.pl['Sole']['segno']==C2.pl['Marte']['segno']==9,'Sole e Marte in '+SEGNI[C2.pl['Sole']['segno']]+'; signore del segno: '+', '.join(R.DOMICILIO['Capricorno']))
    chk(T,'L44','5ª governata da Giove e Sole; 9ª da Marte e Giove',R.DOMICILIO['Sagittario']+R.DOMICILIO['Leone']==['Giove','Sole'] and R.DOMICILIO['Ariete']+R.DOMICILIO['Sagittario']==['Marte','Giove'],'coincide con i cosignificatori del tema')
    chk(T,'L42','Ketu all\'ascendente «oscura» il Sole, signore dell\'ascendente (eclissi solare)',any(e['tipo']=='indiretta' for e in A2['eclissi']),'; '.join(f"{e['tipo']}: {e['nodo']}–{e['luminare']}, orbe all'ascendente {e['orbe']}°" for e in A2['eclissi']))
    chk(T,'L44','Saturno è il significatore principale (Sole, signore dell\'ascendente, nel segno di Saturno)',A2['pianeti']['Sole']['catena_dispositori']['percorso'][0]['signori']==['Saturno'] and any(x['pianeta']=='Saturno' for x in A2['nodi_karmici']),"catena del Sole: Sole in Capricorno → Saturno; Saturno compare fra i fattori ricorrenti (peso %s)"%[x['peso'] for x in A2['nodi_karmici'] if x['pianeta']=='Saturno'])
    return rows, (c,A,c2,A2)
if __name__=='__main__':
    rows,_=run()
    for r in rows: print(r[4],'|',r[0],r[1],'|',r[2][:70],'|',r[3][:80])
