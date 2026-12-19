"""Base di regole: tabelle del corso (priorità) + BPHS (secondario). Le fonti sono sempre indicate.
Fonti: 'corso' = LezioniJV (L11–L47) e schema di dignità confermato dall'utente; 'BPHS' = Brihat Parāśara Horā Śāstra (Santhanam)."""
import json, os
from jv_calc import SEGNI

HERE = os.path.dirname(os.path.abspath(__file__))
BRAIN = json.load(open(os.path.join(HERE, 'brain', 'jyotish_brain.json'), encoding='utf-8'))
LORD_IN_HOUSE = json.load(open(os.path.join(HERE, 'brain', 'bphs_lord_in_house.json'), encoding='utf-8'))
NODES = {n['id']: n for n in BRAIN['nodes']}
def _slug(s): return s.lower()

# ------------------------------------------------------------------ dignità (schema del corso, confermato dall'utente)
DOMICILIO = {'Ariete':['Marte'],'Toro':['Venere'],'Gemelli':['Mercurio'],'Cancro':['Luna'],'Leone':['Sole'],'Vergine':['Mercurio'],
             'Bilancia':['Venere'],'Scorpione':['Marte','Plutone'],'Sagittario':['Giove'],'Capricorno':['Saturno'],
             'Acquario':['Saturno','Urano'],'Pesci':['Giove','Nettuno']}
ESILIO = {'Ariete':['Venere'],'Toro':['Marte','Plutone'],'Gemelli':['Giove','Urano'],'Cancro':['Saturno'],'Leone':['Urano','Saturno'],
          'Vergine':['Giove','Nettuno'],'Bilancia':['Marte','Plutone'],'Scorpione':['Venere'],'Sagittario':['Mercurio'],
          'Capricorno':['Luna'],'Acquario':['Sole'],'Pesci':['Mercurio']}
ESALTAZIONE = {'Ariete':['Sole'],'Toro':['Luna','Giove'],'Gemelli':['Plutone'],'Cancro':['Venere'],'Leone':[],'Vergine':['Mercurio','Urano'],
               'Bilancia':['Saturno'],'Scorpione':['Mercurio'],'Sagittario':[],'Capricorno':['Marte'],'Acquario':['Nettuno'],'Pesci':['Luna','Venere']}
CADUTA = {'Ariete':['Saturno'],'Toro':[],'Gemelli':['Nettuno'],'Cancro':['Marte'],'Leone':['Nettuno'],'Vergine':['Venere','Luna'],
          'Bilancia':['Sole'],'Scorpione':['Giove','Luna'],'Sagittario':[],'Capricorno':['Venere'],'Acquario':['Marte','Plutone'],'Pesci':['Urano']}
# dignità classiche BPHS (solo per annotare le divergenze dal corso; i 7 pianeti)
BPHS_ESALT = {'Sole':'Ariete','Luna':'Toro','Marte':'Capricorno','Mercurio':'Vergine','Giove':'Cancro','Venere':'Pesci','Saturno':'Bilancia'}
BPHS_CADUTA = {'Sole':'Bilancia','Luna':'Scorpione','Marte':'Cancro','Mercurio':'Pesci','Giove':'Capricorno','Venere':'Vergine','Saturno':'Ariete'}

def dignita(pianeta, segno):
    """Restituisce (codice, testo) secondo lo schema del corso. Nodi: nessuna dignità definita nel corso."""
    if pianeta in ('Rahu','Ketu'): return ('nd', 'nessuna dignità definita nel corso')
    if pianeta in DOMICILIO[segno]: return ('domicilio', 'domicilio (equilibrio: «scalda ma non brucia»)')
    if pianeta in ESALTAZIONE[segno]: return ('esaltazione', 'esaltazione (manifestazione invasiva/eccessiva: pro e contro)')
    if pianeta in ESILIO[segno]: return ('esilio', 'esilio (si manifesta POCO: lontano da casa)')
    if pianeta in CADUTA[segno]: return ('caduta', 'caduta (si manifesta MALE: picchi distorti e vuoti)')
    return ('neutro', 'nessuna dignità particolare nel segno')

def note_divergenza_bphs(pianeta, segno):
    """Annota dove il BPHS dà un giudizio diverso da quello del corso (il corso ha la priorità)."""
    out = []
    if BPHS_ESALT.get(pianeta) == segno and pianeta not in ESALTAZIONE[segno]:
        out.append(f'BPHS: {pianeta} è esaltato in {segno} (nel corso non lo è)')
    if BPHS_CADUTA.get(pianeta) == segno and pianeta not in CADUTA[segno]:
        out.append(f'BPHS: {pianeta} è in caduta in {segno} (nel corso no)')
    if pianeta in ESALTAZIONE[segno] and BPHS_ESALT.get(pianeta) != segno and pianeta in BPHS_ESALT:
        out.append(f'corso: esaltazione di {pianeta} in {segno} (variante rispetto al BPHS, che lo esalta in {BPHS_ESALT[pianeta]})')
    if pianeta in CADUTA[segno] and BPHS_CADUTA.get(pianeta) != segno and pianeta in BPHS_CADUTA:
        out.append(f'corso: caduta di {pianeta} in {segno} (variante rispetto al BPHS, che la pone in {BPHS_CADUTA[pianeta]})')
    return out

# ------------------------------------------------------------------ natura dei pianeti (corso)
NATURA = {'Sole':'ambivalente','Luna':'benefico','Marte':'malefico','Mercurio':'riflettente','Giove':'benefico','Venere':'riflettente',
          'Saturno':'malefico','Rahu':'malefico','Ketu':'malefico','Urano':'dirompente','Nettuno':'dissolvente','Plutone':'malefico'}
NATURA_TESTO = {n: NODES['planet:'+n.lower()]['attrs'].get('natura','') for n in NATURA}
AFFLITTORI = {'Marte','Saturno','Rahu','Ketu','Plutone','Urano'}      # pianeti che «complicano» la casa/pianeta (corso)
BENEFICI = {'Giove','Luna'}
KARAKA_PIANETA = {  # significatori naturali (corso L47, L45) – persone
    'Sole':'padre; individualità/ahaṃkāra', 'Luna':'madre; emotività; memoria affettiva', 'Venere':'partner (aspetto femminile); arte, relazione',
    'Marte':'relazioni maschili dopo il padre; partner maschile', 'Giove':'guru/tradizione; figli (5ª); svadharma (9ª)', 'Saturno':'distacco, rigore, tradizione; karma',
    'Mercurio':'comunicazione, dialettica; 3ª casa', 'Ketu':'mokṣa-kāraka (liberazione) e distruzione (Rudra)', 'Rahu':'illusione materiale, segreti',
    'Plutone':'abissi, morte, segreti; oscura la casa in cui sta','Urano':'rottura degli schemi; collettività','Nettuno':'empatia, percezione; medianità'}

# ------------------------------------------------------------------ case
CASE = {int(n['id'].split(':')[1]): n['attrs'] for n in BRAIN['nodes'] if n['type']=='house'}
KENDRA = {1,4,7,10}; TRIKONA = {1,5,9}; DUSTHANA = {6,8,12}
GRUPPO = {1:'dharma',5:'dharma',9:'dharma',2:'artha',6:'artha',10:'artha',3:'kama',7:'kama',11:'kama',4:'moksha',8:'moksha',12:'moksha'}
# catene di dipendenza (corso L25, L28, L36, L44, L45)
DIPENDENZE = [
    (4, 2, 'la sicurezza emotiva (4ª) è solida quanto la 2ª (habitat, famiglia, infanzia)'),
    (8, 4, 'l\'8ª (inconscio, vāsanā) è condizionata dalla 4ª e, a monte, dalla 2ª: catena 2→4→8'),
    (7, 3, 'la 7ª (gli altri) porta le vāsanā dei primi contatti sociali della 3ª'),
    (11, 7, 'l\'11ª (collettività) è l\'estensione naturale della 7ª e della 3ª: catena 3→7→11'),
    (5, 1, 'la 5ª è la naturale espansione della 1ª; se le prime 4 case sono compromesse lo è anche la 5ª'),
    (6, 8, 'la 6ª attinge dall\'8ª'),
    (12, 8, 'la 12ª attinge dall\'8ª'),
    (12, 9, 'vivere lo svadharma (9ª) realizza lo scopo della 12ª'),
]
COMPLEMENTARI = {1:7,2:8,3:9,4:10,5:11,6:12,7:1,8:2,9:3,10:4,11:5,12:6}   # assi (L25, L44)

# ------------------------------------------------------------------ aspetti (BPHS: il corso non li schematizza) — case contate dal pianeta
ASPETTI_BPHS = {p:[7] for p in ['Sole','Luna','Mercurio','Venere','Urano','Nettuno','Plutone','Rahu','Ketu']}
ASPETTI_BPHS.update({'Marte':[4,7,8],'Giove':[5,7,9],'Saturno':[3,7,10]})

# combustione solare (BPHS, orbe in gradi; ridotto se retrogrado)
COMBUST = {'Luna':(12,12),'Marte':(17,17),'Mercurio':(14,12),'Giove':(11,11),'Venere':(10,8),'Saturno':(15,15)}

# amicizie
def _rel(rel, schema=None):
    out = {}
    for e in BRAIN['edges']:
        if e['rel']==rel and (schema is None or (e.get('attrs') or {}).get('schema')==schema):
            a = e['source'].split(':')[1].capitalize(); b = e['target'].split(':')[1].capitalize()
            out.setdefault(a, set()).add(b)
    return out
AMICI = _rel('natural_friend','bphs'); NEMICI = _rel('natural_enemy','bphs'); NEUTRI = _rel('natural_neutral','bphs')
NEMICI_CORSO = {}
for e in BRAIN['edges']:
    if e['rel']=='shatru_of':
        a = e['source'].split(':')[1].capitalize(); b = e['target'].split(':')[1].capitalize()
        NEMICI_CORSO.setdefault(a,set()).add(b); NEMICI_CORSO.setdefault(b,set()).add(a)

def benefici_funzionali(lagna_segno):
    sid = 'sign:'+lagna_segno.lower()
    ben = [e['source'].split(':')[1].capitalize() for e in BRAIN['edges'] if e['rel']=='functional_benefic_for' and e['target']==sid]
    mal = [e['source'].split(':')[1].capitalize() for e in BRAIN['edges'] if e['rel']=='functional_malefic_for' and e['target']==sid]
    return ben, mal

SEGNO_ATTR = {SEGNI[i]: NODES['sign:'+SEGNI[i].lower()]['attrs'] for i in range(12)}
PIANETA_ATTR = {n: NODES['planet:'+n.lower()]['attrs'] for n in NATURA}
NAK_ATTR = {}
for n in BRAIN['nodes']:
    if n['type']=='nakshatra': NAK_ATTR[n['label']] = n['attrs']

def signori(segno, classici_prima=True):
    """Signori del segno nello schema del corso (con i co-governatori moderni)."""
    return list(DOMICILIO[segno])
def signore_classico(segno):
    for p in DOMICILIO[segno]:
        if p not in ('Urano','Nettuno','Plutone'): return p
    return DOMICILIO[segno][0]

def bphs_signore_in_casa(casa_governata, in_casa):
    for v in LORD_IN_HOUSE['voci']:
        if v['signore_casa']==casa_governata and v['in_casa']==in_casa: return v['testo'], v.get('incompleto', False)
    return None, False

KARAKA_CASA = {}
for e in BRAIN['edges']:
    if e['rel']=='bphs_house_karaka':
        KARAKA_CASA.setdefault(int(e['target'].split(':')[1]), []).append(e['source'].split(':')[1].capitalize())
