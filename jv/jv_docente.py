"""Ragionamento del docente (lezione del 20/12/2026, dal minuto 23:14: lettura del tema di Adolf e del suo Navāṃśa).

Le regole D01–D25 sono tratte riga per riga dal discorso del docente (lezione del 20/12/2026); le E e le K dalle lezioni 42–47 (esempio di Pistoia e Keanu Reeves) e sono scritte in forma generale, così da valere per ogni tema.
Ogni regola ha: id, minuto della registrazione, titolo, enunciato. Il motore le applica solo se le condizioni ci sono nel tema
e cita l'id accanto a ogni affermazione. Nessun punteggio: si mettono in relazione i fattori e si ricava un quadro.
"""
import jv_rules as R
from jv_calc import SEGNI
from jv_analyze import ORDINE, ordinale

REGOLE = {
 'D01': ('23:14', 'Colpo d\'occhio', 'Si guarda prima dove si concentrano i fattori principali: signore dell\'ascendente, Sole e Luna (secondo luminare). Se convergono nella stessa casa, o in una casa difficile, la persona è «immersa» nel tema di quella casa e lo legge attraverso quella lente.'),
 'D02': ('23:14', 'Ketu si collega alla casa di Marte', 'Ketu è l\'aspetto oscuro di Marte: una Luna o un pianeta vicini a Ketu si collegano alle case di Marte (e alla dodicesima).'),
 'D03': ('23:14', 'Malefico in domicilio', 'Un malefico in domicilio è forte e si esprime pienamente: chi ha Marte in domicilio non vede la luce se il quadro è già oscuro.'),
 'D04': ('24:30', 'Sole e Marte: individualismo', 'Sole e Marte insieme rappresentano l\'individualismo; Sole esaltato con Marte in domicilio lo portano all\'estremo.'),
 'D05': ('24:30', 'Luminari adombrati dai nodi', 'Ketu (e Rahu) adombrano i luminari in modo diverso ma li adombrano entrambi; un luminare oscurato non è un buon significatore.'),
 'D06': ('25:30', 'Ketu è Rudra', 'Ketu è l\'unico fattore astrologico collegato a Rudra: distrugge e dà distacco. La distruzione è deflagrante ma pianificata e strategica, non disorganizzata. È mokṣa-kāraka (non ātma-kāraka): alimenta il distacco dell\'anima, ma in modo distruttivo se non è equilibrato.'),
 'D07': ('26:30', 'Rudra e Viṣṇu', 'Rudra distrugge ciò che non serve ed è l\'opposto polare di Viṣṇu (conservazione), più di Śiva. Il Cancro è l\'emblema di Viṣṇu (sattvico, conservativo): Ketu nel Cancro o nella quarta casa fa un disastro.'),
 'D08': ('27:31', 'Ketu e la dodicesima', 'Ketu si collega anche alla dodicesima casa, oltre a quella in cui sta: nella quarta dà un padre assente o distaccato, nonostante questo molto condizionante a livello inconscio.'),
 'D09': ('28:31', 'Il padre', 'Il padre è il Sole (la madre è la Luna). Saturno dice l\'azione del padre: autorità, autoritarismo, tradizione, educazione; indica anche nonni, zii, persone anziane. Un Sole in casa inconscia (8ª) o legato alla 12ª agisce a livello inconscio. Le vāsanā possono essere un\'imitazione distorta del padre.'),
 'D10': ('29:31', 'La madre', 'La quarta casa e la Luna dicono la madre. Se ci sono benefici forti (Luna e Giove nel proprio segno) e un malefico che li distrugge, la madre è ambivalente: due tendenze opposte, istinto materno forte distrutto da Ketu. Il bambino non trova un porto sicuro e sviluppa una vāsanā: ci si abitua che la sicurezza emotiva viene meno.'),
 'D11': ('32:52', 'Il malefico distrugge prima la casa in cui sta', 'Qualsiasi malefico distrugge anzitutto la casa in cui si trova; solo dopo, trasversalmente, si guarda cosa fa nelle altre case a cui si collega. La casa va letta a partire da quel presupposto.'),
 'D12': ('35:05', 'Il signore del segno governa il pianeta', 'Un pianeta in un segno è governato dal signore di quel segno (Saturno in Cancro è governato dalla Luna), e questo riporta al principio di quel signore.'),
 'D13': ('35:05', 'Venere e il femminile', 'Venere rappresenta il femminile in senso lato ed è fortemente collegata alla Luna: il rapporto con la madre condiziona karmicamente il rapporto con le donne. La seconda casa (infanzia) e il suo signore mostrano come questo si è formato.'),
 'D14': ('37:11', 'Anticipare e controllare', 'Quando un\'infanzia ha lasciato un nodo karmico potente (manipolazione, distacco, indifferenza) e la persona ha strategia e contatto con gli abissi, tende a creare lei le situazioni prima che arrivino: da controllato vuole diventare controllore. È un meccanismo che, se non viene spezzato, si reitera.'),
 'D15': ('44:40', 'Malefico in esilio', 'I malefici in esilio non si depotenziano: depotenziano la casa in cui si trovano e ciò che rappresenta. Si collegano al signore del segno in cui stanno e ne minano le case e i significati.'),
 'D16': ('43:38', 'Plutone e la nona casa', 'Una nona casa (svadharma, dharma) oscurata da Plutone manca di discriminazione tra dharma e adharma. Se si invertisse, sarebbe un individuo che mette gli abissi al servizio della luce, ma richiede uno sforzo notevole.'),
 'D17': ('45:43', 'Terza casa e ottava forte', 'La terza casa è l\'adolescenza e i primi legami fuori dalla famiglia. Con la terza in Scorpione e un\'ottava forte, la persona ha difficoltà a esternare ciò che è: l\'ottava è intima, inconscia, riservata. La rabbia non è evidente: è un fuoco che brucia dentro. Nella prima parte della vita prevale il tipo mercuriano, poi gli abissi prendono il controllo.'),
 'D18': ('49:12', 'Rahu in decima', 'Rahu in decima è un favore karmico a «attecchire» a livello collettivo, attraverso un\'influenza manipolatrice. Insieme a un\'ottava forte, la battaglia personale diventa la battaglia di tutti; se non è risolta dentro, diventa un problema collettivo.'),
 'D19': ('50:17', 'Saturno in esilio', 'Saturno in esilio tende a rompere con la tradizione precedente: non permette alla struttura che c\'era prima di attecchire nel presente e nel futuro (uno stabile costruito sulla sabbia).'),
 'D20': ('52:25', 'Sesta casa: si legge dai signori del segno', 'La sesta casa (quotidianità, lavoro, salute) non è determinata dal segno in sé, ma dai pianeti che governano quel segno. Se i signori sono in esilio o retrogradi, l\'inserimento nella società ordinaria e nel lavoro è difficile; Urano retrogrado dà problemi di salute strani e di difficile diagnosi.'),
 'D21': ('54:27', 'Urano retrogrado', 'Urano retrogrado non funziona correttamente: cambiamenti improvvisi e destabilizzanti (lavoro, casa, economia); in prima casa dà una personalità ambivalente, con sbalzi dall\'euforia alla depressione.'),
 'D22': ('12:24', 'Mercurio vicino al Sole', 'Mercurio vicino al Sole (entro circa 6°) non è combusto: potenzia la comunicazione e la capacità di imporsi, ma segue l\'ego del Sole.'),
 'D23': ('57:29', 'Ascendente vargottama', 'Se l\'ascendente è lo stesso nel Rāśi e nel Navāṃśa la natura profonda è fortemente quella del suo signore.'),
 'D24': ('58:31', 'Il Navāṃśa è l\'essenza', 'Il Navāṃśa non è la kuṇḍalī: si legge in modo spirituale, come essenza nativa. Si cerca il signore dell\'ascendente nel Navāṃśa e si risale ai signori dei segni in cui stanno i pianeti (Mercurio in Ariete → Marte in Bilancia → Venere). I pianeti determinanti nel Rāśi (qui Marte e Plutone) vanno confrontati con quelli del Navāṃśa: un malefico in esilio o con Ketu è depotenziato.'),
 'D25': ('59:35', 'Nativo della luce / degli abissi', 'Se nel Navāṃśa l\'essenza è luminosa (signori benefici in domicilio) e nel Rāśi il quadro è abissale, la persona è nativa della luce che si è persa negli abissi: lo svadharma potrebbe essere quello di un ponte, ma non ha gli anticorpi per reggere l\'impatto.'),
}

REGOLE.update({
 'E01': ('L42', 'Ordine dei fattori; apparire ed essere', "Nel Rāśi il fattore principale è l'ascendente (come ci si percepisce davvero), il secondo la Luna (Chandra Lagna), il terzo il Sole, che è il biglietto da visita: come gli altri ci percepiscono. Si parte sempre dalla prima casa. Se il Sole sta in un segno diverso dall'ascendente, fuori si appare in un modo e dentro si è in un altro: c'è discontinuità tra apparire ed essere."),
 'E02': ('L42–L44', 'Ketu sull\'ascendente', "Più Ketu è vicino all'ascendente più pesa (congiunzione piena 0–3°; nella vedica anche fino a 6°). Se il signore dell'ascendente è il Sole, Ketu lo eclissa. Dà un temperamento che fatica a far emergere la propria natura, reazioni di rabbia dirompenti e imprevedibili e, nel periodo di Ketu, maggiore esposizione a eventi improvvisi e incidenti."),
 'E03': ('L42–L44', 'Ātma-kāraka: solo se è forte', "Il pianeta più alto in grado (Ātma-kāraka) indica l'anima solo se è forte di per sé; se affoga nel segno di un malefico più forte la regola da banco è smentita. I nodi non sono mai Ātma-kāraka: si prende il successivo. L'ascendente del Navāṃśa pesa più dell'Ātma-kāraka."),
 'E04': ('L44', 'Il governatore generale', "Si guarda dove sta il signore dell'ascendente e chi governa quel segno: il pianeta che governa il segno è più forte di chi lo abita e lo adombra (è il pianeta a essere a casa dell'altro). Se vicino al governatore c'è un pianeta forte (Nettuno in domicilio su Saturno), ne condiziona tutte le case."),
 'E05': ('L42–L44', 'Nettuno e Saturno nei Pesci', "Nettuno è l'amplificatore della Luna (l'acqua). In domicilio nei Pesci, sovrapposto a un altro pianeta, rende inconscia e turbolenta la sensibilità: permeabilità, perdita di confini, umore che cambia, non necessariamente empatia. Saturno nei Pesci non è una buona posizione: il distacco di Saturno nell'acqua emotiva."),
 'E06': ('L43', 'Luna in casa dharma', "Una Luna in una casa dharma (1ª, 5ª, 9ª) è centrale e mitiga il resto del tema. Se governa la 12ª (mokṣa) la via di liberazione passa dalla Luna: bisogna recuperare l'energia lunare (empatia, sensibilità) per non subire passivamente le spinte di Marte e Plutone."),
 'E07': ('L43', 'Marte con Plutone o con Ketu', "Marte e Plutone vicini danno una sessualità forte e strategica, manipolatrice: Plutone oscura le intenzioni che Marte da solo lascerebbe percepire. Questa sessualità passa sempre da Marte, Plutone, Rahu o in parte Ketu (la Venere del Toro mira invece alla famiglia). Ketu vicino a Marte, se nulla mitiga, dà violenza senza maschera."),
 'E08': ('L45', 'Seconda casa occupata', "Sole, Marte, Saturno o Ketu in 2ª: infanzia turbolenta. Plutone: isolamento forte (orfanotrofi, case famiglia). Rahu: illusione che nasconde la verità, legami familiari falsi, segreti, amanti. Ketu è forse il fattore più devastante nelle case benefiche."),
 'E09': ('L44–L47', 'Ketu in quinta casa', "Ketu in 5ª è un buco nero per il prana: ci si sente deboli. Può dare problemi ad avere figli, con i figli o la loro perdita: si guardano Giove, Mercurio e il Sole, significatori dei figli, perché dipende dalla configurazione. Ma Ketu è mokṣa-kāraka e rompe per liberare: con un Giove in 9ª dà carica ascetica e capacità di rinunciare."),
 'E10': ('L43', 'Rahu in settima casa', "Rahu in 7ª porta rapporti distruttivi e autodistruttivi (masochismo, sadismo) ed entra in contrasto con Venere, Luna, 11ª e 2ª. I due nodi sono interrelati (1ª e 7ª sono opposte e complementari): a volte il nodo decisivo non è Ketu in 1ª ma Rahu in 7ª, che impedisce alla forza dell'ascendente di liberarsi."),
 'E11': ('L44–L45', 'Nona casa: segno e compromissione', "Il segno della 9ª colora lo svadharma: in Ariete è spiritualità guerriera e individualista, che non segue religioni «amore e pace» e deve smascherare l'ipocrisia prima su di sé. Una 9ª compromessa fa perdere la discriminazione tra dharma e adharma: ci si fa manipolare da falsi guru. Ketu in 9ª dà una forte spinta spirituale, ma estrema."),
 'E12': ('L45–L46', 'Gruppi di case e case complementari', "Le case si leggono per gruppi: dharma 1-5-9 (fuoco), artha 2-6-10 (terra), kama 3-7-11 (aria), mokṣa 4-8-12 (acqua); le case dello stesso gruppo sono collegate. Ogni casa va letta anche con la sua complementare (1/7, 2/8, 3/9, 4/10, 5/11, 6/12). La 6ª e la 12ª attingono forza dall'8ª, la più dusthāna; la 12ª è l'unica mokṣa-kāraka; la 4ª è la base emotiva per entrare nell'inconscio (8ª)."),
 'E13': ('L42–L44', 'Sesta casa e salute', "I fattori in 6ª si vivono ogni giorno. Malefici in 6ª danno costanza, capacità di sacrificio, di accettare un lavoro non realizzante per arrivare altrove, e ambizione. Sulla salute non si fanno diagnosi: si indicano i chakra dove si accumulano tossine (Marte e Sole: Maṇipūra, stomaco; Plutone: Svādhiṣṭhāna, organi riproduttivi; Marte: testa e occhi; Sole: cuore) restando vaghi."),
 'E14': ('L42–L47', 'Il retrogrado', "Un pianeta retrogrado non funziona: un benefico diventa in parte malefico, un malefico più malefico. Non è soffocato ma anomalo: alterna picchi e cadute in modo discontinuo. Il suo effetto va cercato nel karma passato. Se è retrogrado dalla nascita porta la forza retrograda in ogni suo daśā. RC (appena tornato diretto) è un karma in esaurimento: porta con sé il movimento precedente e alterna apertura e chiusura. Sole, Luna e nodi non sono mai retrogradi."),
 'E15': ('L45', 'Plutone in una casa', "Plutone in una casa ne evidenzia il lato nascosto e insidioso, ciò che in quella casa non si manifesta in modo evidente: mette in luce l'ombra e la oscura."),
 'E16': ('L42', 'Il padre dal Sole nel segno e nella casa', "Il segno del Sole dice il tipo di padre: in Capricorno è rigido, disciplinato, autoritario, distaccato sul piano emotivo. La casa lo precisa: in 6ª (il normato, la quotidianità) è un padre abitudinario che difende la versione ufficiale delle cose e pretende che il figlio si omologhi a una vita normale (lavoro in ufficio o in azienda, anche da subordinato); non tollera né comprende chi è fuori dalle righe, e questo crea conflitto con un figlio diverso."),
 'K01': ('L47', 'Giove in nona casa', "Giove in 9ª (specie in segno di Marte o del Sole, o se è Ātma-kāraka) dà un forte senso di giustizia, interesse per filosofia e metafisica e un lascito spirituale dal padre: la 9ª è anche la casa del padre."),
 'K02': ('L47', 'I genitori dai segni di 4ª e 9ª', "La madre si legge dalla 4ª e dalla Luna, il padre dalla 9ª e dal Sole. Se la 4ª e la 9ª hanno lo stesso signore (Marte per Scorpione e Ariete) quel pianeta porta con sé entrambi i genitori e dove sta mostra come la famiglia entra nella vita. Un malefico in 1ª che governa il segno della 4ª (Plutone in 1ª con la 4ª in Scorpione) vincola il rapporto con la madre: poco istinto materno, perché Plutone contrae e inabissa."),
 'K03': ('L47', 'Luna con Rahu', "Luna con Rahu (eclisse lunare) oscura empatia ed emotività: tendenza depressiva, illusione, distacco freddo verso chi sta intorno, madre centrale e legame morboso, perdita di obiettività su di lei. Nei periodi di Rahu il rischio depressivo è più forte."),
 'K04': ('L47', 'Luna e Venere con Marte', "Marte vicino alla Luna e a Venere afflige insieme madre e partner e le connette. Luna e Venere vicine fanno somigliare le compagne alla madre: si cerca una figura materna."),
 'K05': ('L47', 'Venere e il partner', "Venere dice il partner. Si segue dove sta, quali case governa e chi le occupa, fino al governatore finale: se la catena passa dall'8ª e arriva a Plutone, e Venere è anche vicina a Marte, il legame è colpito da due parti: morte, distanza o separazione (nel tema il vissuto è lo stesso)."),
 'K06': ('L47', 'Malefico in settima casa', "Un malefico in 7ª (Marte, Saturno, Ketu) è Kuja-doṣa: distrugge la casa dei legami anche se è nel proprio segno (Saturno in Acquario). Difficoltà a mantenere legami di coppia e amicizie importanti. Se il signore della 7ª sta in 1ª o in esilio, il disturbo parte dal nativo."),
 'K07': ('L47', 'Sole e ascendente insieme: rigidità', "Ascendente e Sole nello stesso segno (Sole in 1ª) danno individualità forte e rigida: ricevono la stessa informazione e non cambiano idea. Una Luna in Gemelli ammorbidisce (comunicativa, mediatrice); una Luna in Ariete rende impossibile ragionarci."),
 'K08': ('L47', 'Prima casa affollata; Plutone in 1ª', "Molti fattori in 1ª: nascita che non passa inosservata. Plutone in 1ª complica la casa: parto sofferto o rischio alla nascita, vāsanā profonde e ricorrenti, sguardo chirurgico su di sé e sugli altri, intolleranza all'ipocrisia."),
 'K09': ('L47', 'Urano e Plutone in 1ª', "Urano in 1ª spinge a rompere gli schemi; con Plutone è un'azione costante e pesante: ribellione a un sistema precostituito percepito come illusorio, rigidità anche verso di sé. Non è ribellione verso i propri attaccamenti emotivi, che restano."),
 'K10': ('L47', 'Malefico funzionale', "Un malefico per natura può essere benefico per quel tema: Marte che governa la 9ª con Giove dentro e la 5ª fa emergere lo svadharma pur portando rotture. Mercurio è neutro: dipende. Per questo si guarda sempre cosa governa e dove sta il pianeta."),
 'K11': ('L47', 'Decima casa in Toro', "Una 10ª in Toro porta la forza di Venere: arte in tutte le sue forme (musica, pittura, recitazione); con Venere in 11ª ha impatto sociale. Mercurio vicino al Sole ne amplifica la comunicazione."),
 'K12': ('L44–L47', 'Nakṣatra e periodi', "Il nakṣatra della Luna indica i pianeti karmicamente potenti (il suo signore e quello del periodo che segue), che confermano la lettura. I periodi sono individuali, non transiti: i maggiori si spalmano su anni (meno intensi), gli intermedi durano 2–3 anni, i minori mesi (come saette). Il pianeta del periodo porta in primo piano le case che governa e quella in cui sta."),
 'K13': ('L45–L47', 'Come si comunica', "Non si dice la prima percezione: si lavora con delicatezza e senza proiettare la propria esperienza (la madre perfetta non esiste). Niente diagnosi mediche: sulla salute si resta vaghi. Morte, allontanamento o distacco totale di un genitore hanno lo stesso aspetto nel tema: non saltare a conclusioni. Tutti i fattori convergono in due-tre nodi karmici."),
})

DUSTHANA = {6, 8, 12}
TEMI = R.CASE  # significati del corso per casa
TEMA_BREVE = {1: "identità e corpo", 2: "infanzia, famiglia d'origine e bisogni primari", 3: "adolescenza, fratelli e primi legami fuori casa",
              4: "madre, radici, vita interiore", 5: "creatività, figli, carisma e direttive", 6: "quotidianità, lavoro, salute e società ordinaria",
              7: "relazioni e l'altro", 8: "abissi, inconscio, occulto e sessualità", 9: "dharma, svadharma e senso della giustizia",
              10: "ruolo pubblico e riconoscimento", 11: "collettività, ideali, tradizione e reti", 12: "distacco, perdita, padre lontano e mokṣa"}
USATE = []

def _o(n): return ordinale(n) + ' casa'
def _lista(x):
    x = list(x)
    return x[0] if len(x) == 1 else (', '.join(x[:-1]) + ' e ' + x[-1] if x else '')
def _sn(C, p): return SEGNI[C.pl[p]['segno']]
def _dg(C, p): return R.dignita(p, _sn(C, p))[0]
def _retro(C, p): return C.pl[p]['stato'] in ('R', 'RC') and p not in ('Rahu', 'Ketu')
def _signori(sn):
    return R.signori(sn)
def _siglord(sn): return R.signore_classico(sn)
def _casa(C, p): return C.pl[p]['casa']

def _tag(rid, out=None):
    if rid not in [u[0] for u in USATE]: USATE.append((rid, None))
    return f" *({rid}, {REGOLE[rid][0]})*"

def _registra(rid, applicata):
    for i, u in enumerate(USATE):
        if u[0] == rid:
            if applicata and applicata not in (u[1] or ''):
                USATE[i] = (rid, (u[1] + '; ' if u[1] else '') + applicata)
            return
    USATE.append((rid, applicata))

def T(rid, applicata=''):
    _registra(rid, applicata)
    m = REGOLE[rid][0]
    return f" *({rid}, min {m})*" if m[:2].isdigit() else f" *({rid}, {m})*"

# ------------------------------------------------------------------ elementi comuni
def signori_asc(C):
    return [p for p in _signori(SEGNI[C.asc]) if p in C.pl]

def principali(C):
    """Signore dell'ascendente (classico), Sole, Luna."""
    ls = _siglord(SEGNI[C.asc])
    return dict(signore=ls, sole='Sole', luna='Luna')

def casa_dominante(C):
    """Casa dove convergono almeno due tra signore dell'ascendente, Sole, Luna (D01). Ritorna (casa, [pianeti], motivi_extra)."""
    ls = _siglord(SEGNI[C.asc])
    conteggio = {}
    for p in dict.fromkeys([ls, 'Sole', 'Luna']):
        conteggio.setdefault(_casa(C, p), []).append(p)
    # Ketu si collega alle case di Marte (D02) e alla 12ª: una Luna/pianeta congiunta a Ketu porta con sé quel collegamento
    extra = {}
    if 'Ketu' in C.pl:
        ketu_case = set(C.case_governate('Marte')) if 'Marte' in C.pl else set()
        ketu_case.add(12)
        for p in ('Luna', 'Sole', ls):
            if p in C.pl and any(q == 'Ketu' for q, o in C.congiunzioni(p)):
                for h in ketu_case:
                    extra.setdefault(h, []).append(p)
    best = None
    for h, ps in conteggio.items():
        n = len(ps) + len(extra.get(h, []))
        if len(ps) >= 2 or (ps and extra.get(h)):
            if best is None or n > best[0] or (n == best[0] and h in DUSTHANA): best = (n, h, ps, extra.get(h, []))
    if best: return best[1], best[2], best[3]
    return None, [], []

def malefici_forti(C):
    out = []
    for p in ('Marte', 'Saturno', 'Plutone', 'Urano', 'Rahu', 'Ketu'):
        if p in C.pl and _dg(C, p) in ('domicilio', 'esaltazione'): out.append(p)
    return out

def _nodo_vicino(C, p):
    return [q for q, o in C.congiunzioni(p) if q in ('Rahu', 'Ketu')]

def _case_gov(C, p): return C.case_governate(p) if p in C.pl else []

def _phrase_pos(C, p):
    d = C.pl[p]; txt = f"{p} in {SEGNI[d['segno']]} ({_o(d['casa'])})"
    dg = _dg(C, p)
    if dg in ('domicilio', 'esaltazione', 'esilio', 'caduta'): txt += f", {dg}"
    if _retro(C, p): txt += ", retrogrado"
    return txt

# ------------------------------------------------------------------ sezioni del profilo (Rāśi)
def s_colpo(C, A):
    out = []
    h, ps, extra = casa_dominante(C)
    ls = _siglord(SEGNI[C.asc])
    pos = [f"il signore dell'ascendente ({_phrase_pos(C, ls)})", f"il Sole ({_phrase_pos(C, 'Sole')})", f"la Luna ({_phrase_pos(C, 'Luna')})"]
    out.append("**Prima cosa che salta all'occhio.** Si guardano i fattori principali: " + _lista(pos) + "." + T('D01', 'signore ascendente, Sole, Luna'))
    for L in signori_asc(C):
        if L != ls: out.append(f"Cosignificatore dell'ascendente: {_phrase_pos(C, L)}.")
    if h:
        txt = f"I fattori convergono in **{_o(h)}** ({SEGNI[(C.asc + h - 1) % 12]}): {_lista(ps)}"
        if extra:
            txt += f"; inoltre {_lista(dict.fromkeys(extra))} è vicino a Ketu, che si collega alle case di Marte ({_lista(_o(x) for x in sorted(set(_case_gov(C, 'Marte')))) if 'Marte' in C.pl else '—'}) e alla {_o(12)}" + T('D02', 'Ketu vicino a ' + ', '.join(dict.fromkeys(extra)))
        txt += f". Tema della casa: {TEMA_BREVE[h]}."
        out.append(txt)
        if h in DUSTHANA:
            forti = [p for p in malefici_forti(C) if _casa(C, p) == h]
            if h == 8:
                out.append("Una persona così è **immersa negli abissi**: legge la realtà attraverso inconscio, occulto, sessualità e distruzione, e fatica a comprendere il registro luminoso." + (f" {_lista(forti)} in domicilio o esaltazione nella casa rende questa lente piena e non attenuata." + T('D03', ', '.join(forti)) if forti else ''))
            else:
                out.append(f"La persona è «immersa» in {TEMA_BREVE[h]}: la {_o(h)} è una casa difficile e i suoi significati colorano l'intero tema." + (f" {_lista(forti)} nella casa, forte per dignità, la rende piena." + T('D03', ', '.join(forti)) if forti else ''))
    else:
        out.append("I tre fattori non convergono in una stessa casa: nessun tema domina sugli altri e va letto ciascuno per sé.")
    return out, h

def s_luminari(C, A):
    out = []
    if _casa(C, 'Sole') == _casa(C, 'Marte') or _sn(C, 'Sole') == _sn(C, 'Marte'):
        ext = ' (Sole esaltato, Marte in domicilio: all\'estremo)' if _dg(C, 'Sole') == 'esaltazione' and _dg(C, 'Marte') == 'domicilio' else ''
        out.append(f"Sole e Marte sono insieme in {SEGNI[C.pl['Sole']['segno']]}: **individualismo**{ext}." + T('D04', 'Sole+Marte'))
    osc = []
    for lum in ('Luna', 'Sole'):
        nodi = _nodo_vicino(C, lum)
        for n in nodi: osc.append((lum, n))
    for x in A['oscuramenti']:
        if (x['luminare'], x['nodo']) not in osc and x['caso'] == 'nel segno del luminare': osc.append((x['luminare'], x['nodo']))
    if osc:
        out.append("**Luminari adombrati**: " + '; '.join(f"{'il Sole è adombrato' if l == 'Sole' else 'la Luna è adombrata'} da {n}" for l, n in osc) + ". Un luminare adombrato non sostiene: non è un buon significatore" + (" e l'altro luminare è adombrato in modo diverso." if len(osc) > 1 else ".") + T('D05', ', '.join(f'{l}/{n}' for l, n in osc)))
    return out

def s_ketu_rahu(C, A):
    out = []
    k = _casa(C, 'Ketu'); sk = _sn(C, 'Ketu')
    t = f"**Ketu** in {sk} ({_o(k)}): distruzione deflagrante ma pianificata e distacco (Rudra), mokṣa-kāraka." + T('D06', f'Ketu in {_o(k)}')
    if sk == 'Cancro' or k == 4:
        t += " Rudra è l'opposto polare di Viṣṇu, e il Cancro (segno naturale della quarta casa) è l'emblema della conservazione: Ketu lì «fa un disastro»." + T('D07', 'Ketu in Cancro/4ª')
    t += f" Ketu si collega anche alla {_o(12)}" + (f" e alle case di Marte ({_lista(_o(x) for x in sorted(set(C.case_governate('Marte'))))})" if 'Marte' in C.pl else '') + "." + T('D08', f'Ketu in {_o(k)}')
    t += f" Per la regola D11, un malefico distrugge anzitutto la casa in cui sta: {TEMA_BREVE[k]}." + T('D11', f'Ketu in {_o(k)}')
    out.append(t)
    r = _casa(C, 'Rahu')
    if r == 10:
        t = f"**Rahu in decima**: favorisce karmicamente l'attecchire a livello collettivo, con un'influenza manipolatrice; magari la persona non ci pensa nemmeno." + T('D18', 'Rahu in 10ª')
        if casa_dominante(C)[0] == 8: t += " Unito a un'ottava così forte, la sua battaglia personale diventa la battaglia di tutti; se non è risolta dentro, diventa un problema collettivo."
        out.append(t)
    return out

def s_madre(C, A):
    out = []
    occ = C.occupanti(4)
    ben = [p for p in occ if p in ('Luna', 'Giove')]
    mal = [p for p in occ if p in R.AFFLITTORI]
    sg4 = SEGNI[(C.asc + 3) % 12]
    luna_oscura = bool(_nodo_vicino(C, 'Luna'))
    if not occ and not luna_oscura: return out
    ben_forti = [p for p in ben if _dg(C, p) in ('domicilio', 'esaltazione')]
    if ben_forti and mal:
        t = f"**La madre.** La quarta casa ({sg4}) ha {_lista(ben)}{', di cui ' + _lista(ben_forti) + ' nel proprio segno' if set(ben) != set(ben_forti) else ', nel proprio segno'}, e insieme {_lista(mal)}. Il quadro è di una madre **ambivalente**: due tendenze opposte"
        t += ", un istinto materno forte che viene distrutto da " + mal[0]
        t += ". Il bambino non riesce a costruirsi un porto sicuro: quando la madre mostra l'aspetto benevolo, poi esce quello distruttivo (distacco, aggressività, rabbia), e così si innesca una **vāsanā**: ci si abitua a non fidarsi della sicurezza e dell'affetto altrui." + T('D10', f'4ª casa: {_lista(ben_forti)} + {_lista(mal)}')
        out.append(t)
    elif mal:
        out.append(f"**La madre.** La quarta casa ({sg4}) ospita {_lista(mal)}: la figura materna e la sicurezza interiore sono colpite, perché un malefico distrugge anzitutto la casa in cui sta." + T('D11', f'4ª casa: {_lista(mal)}'))
    elif luna_oscura:
        out.append(f"**La madre.** La Luna (madre) è adombrata da {_lista(_nodo_vicino(C, 'Luna'))}: la figura materna non sostiene come dovrebbe." + T('D05', 'Luna adombrata'))
    return out

def s_padre(C, A, madre_difficile):
    out = []
    sole_casa = _casa(C, 'Sole'); gov = _case_gov(C, 'Sole')
    t = f"**Il padre.** Il padre è il Sole: {_phrase_pos(C, 'Sole')}"
    if gov: t += f", signore della {_lista(_o(x) for x in gov)}"
    t += "."
    lontano = sole_casa in (8, 12) or 12 in gov
    if lontano:
        t += f" Il Sole in {_o(sole_casa)}" + (f" (e signore della {_o(12)}, la casa del distacco)" if 12 in gov and sole_casa != 12 else '') + " indica una figura distante o assente (anche morta presto): c'è un forte distacco, ma agisce a livello **inconscio**" + (", proprio perché il Sole sta nella casa dell'inconscio" if sole_casa == 8 else '') + "." + T('D09', f'Sole in {_o(sole_casa)}')
    if sole_casa == 6:
        t += " Il Sole in 6ª, la casa del normato e della quotidianità, descrive un padre " + ("rigido, disciplinato, autoritario e distaccato sul piano emotivo (Capricorno), " if _sn(C, 'Sole') == 'Capricorno' else '') + "abitudinario, che difende la versione ufficiale delle cose e pretende che il figlio si omologhi a una vita normale (lavoro in ufficio o in azienda, anche da subordinato); non tollera chi è fuori dalle righe, e questo può creare conflitto con un figlio diverso." + T('E16', 'Sole in 6ª')
    if _casa(C, 'Ketu') == 4 or 'Ketu' in C.occupanti(4): t += " Ketu in quarta, collegato alla dodicesima, accentua il padre devastante/assente." + T('D08', 'Ketu in 4ª')
    out.append(t)
    sat = _casa(C, 'Saturno'); ss = _sn(C, 'Saturno'); lord = _siglord(ss)
    t = f"**Saturno** ({_phrase_pos(C, 'Saturno')}) non è il padre: dice l'**azione** del padre, cioè autorità, autoritarismo, tradizione, educazione (e può indicare nonni, zii, persone anziane)." + T('D09', 'Saturno')
    if lord != 'Saturno' and lord in C.pl:
        t += f" Il signore del segno, {lord} ({_phrase_pos(C, lord)}), governa Saturno: la tradizione e l'educazione tornano al principio di {lord}" + (" (la madre, che diventa il principio che scoordina la stabilità emotiva)" if lord == 'Luna' else '') + "." + T('D12', f'Saturno in {ss}→{lord}')
    if _dg(C, 'Saturno') == 'esilio':
        t += f" In esilio, la presenza che impone un'educazione o una struttura è quasi insignificante, o impone male; non è autorevole." + T('D15', 'Saturno in esilio')
        t += f" Rompe con la tradizione precedente (**{_o(sat)}**): lo schema che c'era prima non riesce ad attecchire nel presente e nel futuro, come uno stabile costruito sulla sabbia." + T('D19', 'Saturno in esilio')
        q5 = SEGNI[(C.asc + 4) % 12]
        if _siglord(q5) in ('Saturno',): t += f" La quinta casa è {q5}, governata proprio da Saturno: la persona tende a non dare nemmeno le giuste direttive."
    out.append(t)
    if lontano and sole_casa == 8:
        out.append("Pur così, il padre è molto radicato nell'inconscio: ci può essere stata una sorta di ammirazione per certi suoi tratti (visto come più libero dall'azione della madre), che da adulto vengono imitati ed estremizzati: **vāsanā come imitazione distorta** della figura paterna." + T('D09', 'imitazione'))
    return out

def s_femminile(C, A, madre_difficile):
    out = []
    ven = 'Venere'
    cond = []
    if _retro(C, ven): cond.append('retrogrado')
    if _casa(C, ven) in DUSTHANA: cond.append(f'in {_o(_casa(C, ven))}')
    if _dg(C, ven) in ('esilio', 'caduta'): cond.append(_dg(C, ven))
    if _nodo_vicino(C, ven): cond.append('vicina a un nodo')
    l2 = [p for p in _signori(SEGNI[(C.asc + 1) % 12]) if p in C.pl]
    l2p = l2[0] if l2 else None
    l2_cond = l2p and (_casa(C, l2p) in DUSTHANA or _retro(C, l2p) or _dg(C, l2p) in ('esilio', 'caduta'))
    if not cond and not l2_cond: return out
    t = f"**Il femminile.** Venere ({_phrase_pos(C, ven)}) rappresenta l'aspetto femminile in senso lato ed è fortemente collegata alla Luna." + T('D13', 'Venere')
    if cond: t += f" È {', '.join(cond)}: il rapporto con il femminile non funziona come dovrebbe."
    if l2p: t += f" La seconda casa ({SEGNI[(C.asc + 1) % 12]}, l'infanzia e la famiglia d'origine) è governata da {l2p} ({_phrase_pos(C, l2p)})" + (f": il rapporto con l'universo femminile è **il diretto risultato** di ciò che è stato vissuto nell'infanzia." if l2_cond else '.')
    if madre_difficile: t += " Poiché il primo rapporto con la figura femminile (la madre) è stato segnato, il contatto con gli aspetti femminili ne è condizionato karmicamente: si porta dietro vāsanā forti, e può diventare manipolazione e sessualità distruttiva o autodistruttiva (soprattutto se l'ottava è forte)."
    out.append(t)
    if madre_difficile and casa_dominante(C)[0] == 8 and cond:
        out.append("Così la persona, avendo contatto con gli abissi e individualità che si muove negli abissi, percepisce movimenti che gli altri non vedono e **anticipa**: prima che sia il femminile a innescare un distacco o un'aggressività, crea lei la situazione, per non subirla di nuovo. Da controllato vuole diventare controllore: è un nodo karmico che, se non viene spezzato, si reitera (interpretazione del docente)." + T('D14', 'madre difficile + femminile + 8ª'))
    return out

def s_esilio_malefici(C, A):
    out = []
    for p in ('Marte', 'Saturno', 'Urano', 'Plutone', 'Nettuno'):
        if p not in C.pl or p == 'Saturno': continue
        if _dg(C, p) != 'esilio': continue
        sn = _sn(C, p); lord = _siglord(sn); h = _casa(C, p)
        t = f"**{p} in esilio** in {sn} ({_o(h)}): non si depotenzia, ma depotenzia la casa in cui si trova ({TEMA_BREVE[h]}) e ciò che rappresenta." + T('D15', f'{p} in esilio')
        if lord in C.pl and lord != p:
            gl = _case_gov_ok(C, lord)
            t += f" Si collega al signore del segno, {lord} ({_phrase_pos(C, lord)}), e ne mina i significati" + (f" sia nella {_o(h)}, sia nelle case che {lord} governa ({_lista(_o(x) for x in gl)})" if gl else '') + "."
        if p == 'Plutone' and h == 9:
            t += " Nella nona casa (svadharma) il senso del dharma viene oscurato da Plutone: manca una corretta **discriminazione tra dharma e adharma**; se si invertisse, la persona metterebbe gli abissi al servizio della luce, ma richiederebbe uno sforzo notevole." + T('D16', 'Plutone in 9ª')
        out.append(t)
    return out

def _case_gov_ok(C, p):
    try: return sorted(set(C.case_governate(p)))
    except Exception: return []

def s_terza(C, A, h_dom):
    out = []
    sg3 = SEGNI[(C.asc + 2) % 12]
    if sg3 == 'Scorpione' and h_dom == 8:
        out.append("**Terza casa in Scorpione con ottava forte.** La terza è l'adolescenza e i primi legami fuori dalla famiglia; l'ottava è intima, inconscia, riservata, una casa che «rimane tra te e te». La persona ha difficoltà a esternare ciò che è e a socializzare con i coetanei: la rabbia non è evidente, è un fuoco che brucia dentro. Nella prima parte della vita prevale il tipo mercuriano (non i tratti plutoniani o marziani); poi gli abissi prendono il controllo e cambia anche l'espressività del corpo." + T('D17', 'terza in Scorpione + ottava dominante'))
    return out

def s_mercurio(C, A):
    out = []
    if 'Mercurio' in C.pl:
        cb = C.combustione('Mercurio')
        if cb and cb['orbe'] <= 6:
            out.append(f"**Mercurio vicino al Sole** ({cb['orbe']}°): non è combusto; alimenta il Sole, cioè l'ego rivolto all'esterno: comunicazione e carisma usati anche per imporsi sugli altri." + T('D22', f"{cb['orbe']}°"))
    return out

def s_sesta_urano(C, A):
    out = []
    sg6 = SEGNI[(C.asc + 5) % 12]; lords = [p for p in _signori(sg6) if p in C.pl]
    def _motivo(p):
        m = []
        if _dg(C, p) in ('esilio', 'caduta'): m.append(_dg(C, p))
        if _retro(C, p): m.append('retrogrado')
        if _casa(C, p) in DUSTHANA: m.append(f'in {_o(_casa(C, p))}, casa difficile')
        return m
    deboli = [p for p in lords if _motivo(p)]
    if lords and len(deboli) * 2 > len(lords):
        t = f"**Sesta casa ({sg6})**: non si legge dal segno in sé ma dai pianeti che lo governano: " + '; '.join(_phrase_pos(C, p) for p in lords) + ". "
        t += f"{_lista(f'{p} ({chr(44).join(_motivo(p))})' for p in deboli)} {'è' if len(deboli) == 1 else 'sono'} in posizione sfavorevole: la persona fatica a radicarsi nella quotidianità, ha difficoltà di adattamento e karmicamente non è favorita nei lavori ordinari che strutturano la società." + T('D20', f'6ª casa {sg6}, signori deboli')
        if 'Urano' in lords and _retro(C, 'Urano'): t += " Urano retrogrado fa aspettare problemi di salute strani, di difficile diagnosi."
        out.append(t)
    if 'Urano' in C.pl and _retro(C, 'Urano'):
        t = f"**Urano retrogrado** ({_o(_casa(C, 'Urano'))}): non funziona correttamente; cambiamenti improvvisi e destabilizzanti (lavoro, casa, economia)." + T('D21', 'Urano R')
        if _casa(C, 'Urano') == 1: t += " In prima casa: personalità ambivalente con sbalzi di umore, dall'euforia allo stato depressivo, difficilmente prevedibile."
        out.append(t)
    return out

# ------------------------------------------------------------------ D9
def essenza_d9(C1, C9, A1, A9, P):
    """Lettura del Navāṃśa come essenza (D23–D25)."""
    out = []
    ls = _siglord(SEGNI[C1.asc])
    vargo = P['Ascendente'].get('vargottama')
    if vargo:
        out.append(f"L'ascendente è **vargottama** ({SEGNI[C1.asc]} sia nel Rāśi sia nel Navāṃśa): la sua natura profonda è fortemente quella di {ls}." + T('D23', f'ascendente {SEGNI[C1.asc]}'))
    sn9 = _sn(C9, ls); l2 = _siglord(sn9)
    t = f"Il signore dell'ascendente, **{ls}**, nel Navāṃśa è in {sn9} ({_o(C9.pl[ls]['casa'])} del D9)"
    nod = _nodo_vicino(C9, ls)
    if nod: t += f", insieme a {_lista(nod)}"
    t += f". Il signore di quel segno è {l2}, che nel D9 sta in {_sn(C9, l2)}" + (f", {_dg(C9, l2)}" if _dg(C9, l2) in ('domicilio', 'esaltazione', 'esilio', 'caduta') else '') + (f" (insieme a {_lista(q for q, o in C9.congiunzioni(l2))})" if C9.congiunzioni(l2) else '') + "."
    l3 = _siglord(_sn(C9, l2))
    if l3 != l2 and l3 in C9.pl:
        t += f" A sua volta il signore di quel segno è {l3}, che sta in {_sn(C9, l3)}" + (f", {_dg(C9, l3)}" if _dg(C9, l3) in ('domicilio', 'esaltazione', 'esilio', 'caduta') else '') + "."
    t += T('D24', 'catena dei signori del D9')
    out.append(t)
    # pianeti determinanti nel Rāśi
    det = []
    dom = casa_dominante(C1)[0]
    if dom:   # i due significatori della casa dominante: signore del segno e del segno naturale (corso)
        for p in _signori(SEGNI[(C1.asc + dom - 1) % 12]) + _signori(SEGNI[dom - 1]):
            if p in C1.pl and p not in ('Rahu', 'Ketu') and p in R.AFFLITTORI and p not in det: det.append(p)
    for k in A1['nodi_karmici']:
        if len(det) >= 2: break
        if k['pianeta'] not in ('Rahu', 'Ketu', 'Sole', 'Luna') and k['pianeta'] in R.AFFLITTORI and k['pianeta'] not in det: det.append(k['pianeta'])
    luce_p = []; ombra_p = []
    for p in det:
        d9 = f"{p} nel D9: {_sn(C9, p)}" + (f" ({_dg(C9, p)})" if _dg(C9, p) in ('domicilio', 'esaltazione', 'esilio', 'caduta') else '')
        k9 = [q for q, o in C9.congiunzioni(p) if q == 'Ketu']
        deb = _dg(C9, p) in ('esilio', 'caduta') or bool(k9)
        if k9: d9 += ", con Ketu"
        (luce_p if deb else ombra_p).append(d9 + (' → depotenziato' if deb else ' → resta forte'))
    if det:
        out.append(f"I pianeti determinanti nel Rāśi (i significatori della casa dominante) sono **{_lista(det)}**. Nel Navāṃśa: " + '; '.join(luce_p + ombra_p) + "." + T('D24', 'determinanti D1 vs D9'))
    # essenza luminosa?
    ess_ben = [p for p in (ls, l2, l3) if p in C9.pl and _dg(C9, p) in ('domicilio', 'esaltazione') and p not in R.AFFLITTORI]
    mal_forti9 = [p for p in malefici_forti(C9) if p not in ('Rahu', 'Ketu')]
    dom1 = casa_dominante(C1)[0]
    ab_d1 = dom1 in DUSTHANA or len([p for p in malefici_forti(C1) if p not in ('Rahu', 'Ketu')]) >= 1
    if ess_ben and (len(luce_p) >= len(ombra_p)) and not mal_forti9:
        t = f"**Lettura dell'essenza.** Nel Navāṃśa i signori dell'ascendente sono benefici e in dignità ({_lista(ess_ben)}) e i malefici determinanti sono depotenziati: l'anima è di natura **luminosa**" + (f" (natura di {' e '.join(dict.fromkeys([ls, l3]))})" if l3 != ls else '') + "."
        if ab_d1: t += " Nel Rāśi, invece, il quadro è abissale: è un individuo **nativo della luce che si è perso negli abissi**, con uno svadharma che potrebbe essere di ponte tra luce e abissi, ma senza gli anticorpi per reggere la forza degli abissi; ne è travolto e non assolve correttamente il suo ruolo, anche perché karmicamente non è stato favorito fin dall'infanzia."
        else: t += " Il Rāśi non contraddice questa natura."
        t += T('D25', 'essenza luminosa')
        out.append(t)
    elif mal_forti9 and ab_d1:
        out.append(f"**Lettura dell'essenza.** Nel Navāṃśa i malefici {_lista(mal_forti9)} sono in dignità: l'essenza non è luminosa ma già affine agli abissi, in continuità con il Rāśi (**nativo degli abissi**: regge meglio l'impatto delle forze abissali)." + T('D25', 'essenza abissale'))
    else:
        out.append("**Lettura dell'essenza.** Il Navāṃśa non indica con chiarezza un'essenza solo luminosa o solo abissale: si legge come natura mista, da pesare con il Rāśi." + T('D25', 'essenza mista'))
    out.append("Il Navāṃśa va letto in modo spirituale, non come la kuṇḍalī." + T('D24'))
    return out

# ------------------------------------------------------------------ profilo
def profilo(C1, A1, C9, A9, P, calc0=None):
    """Ritorna (markdown_profilo, sintesi_punti). C1/A1: Rāśi; C9/A9: Navāṃśa."""
    USATE.clear()
    M = []; ap = M.append; pts = []
    s, hdom = s_colpo(C1, A1)
    ap("### 1. Il colpo d'occhio\n"); [ap(x + '\n') for x in s]
    if hdom: pts.append(f"Fattori principali concentrati in {_o(hdom)} ({TEMA_BREVE[hdom]}).")
    s = s_luminari(C1, A1) + s_ketu_rahu(C1, A1) + s_mercurio(C1, A1)
    ap("### 2. Luminari, nodi e fattori forti\n"); [ap(x + '\n') for x in s]
    madre = s_madre(C1, A1); madre_diff = bool(madre)
    ap("### 3. Genitori e infanzia\n")
    for x in madre + s_padre(C1, A1, madre_diff): ap(x + '\n')
    fem = s_femminile(C1, A1, madre_diff)
    if fem:
        ap("### 4. Il rapporto con il femminile\n"); [ap(x + '\n') for x in fem]
    resto = s_terza(C1, A1, hdom) + s_esilio_malefici(C1, A1) + s_sesta_urano(C1, A1)
    if resto:
        ap("### 5. Carattere, dharma, società e salute\n"); [ap(x + '\n') for x in resto]
    if madre: pts.append("Infanzia: figura materna segnata (vedi punto 3).")
    if fem: pts.append("Rapporto con il femminile condizionato dall'infanzia.")
    if resto: pts.append("Segnali su dharma, società, lavoro e salute (punto 5).")
    return '\n'.join(M), pts

def tabella_regole():
    return [(rid, REGOLE[rid][0], REGOLE[rid][1], REGOLE[rid][2], appl or '') for rid, appl in USATE]

# ------------------------------------------------------------------ case in forma compatta (app)
def casa_breve(C, n, d9=False):
    sg = SEGNI[(C.asc + n - 1) % 12]
    occ = C.occupanti(n)
    lords = [p for p in _signori(sg) if p in C.pl]
    nat = SEGNI[n - 1]
    s = f"- **{_o(n)}** · {sg} · *{TEMA_BREVE[n]}*"
    if occ:
        s += ": " + ', '.join(f"{p}" + (' (R)' if _retro(C, p) else '') for p in occ)
    else: s += ": vuota"
    gov = []
    for L in lords:
        gov.append(f"{L} in {_o(_casa(C, L))}" + (f" ({_dg(C, L)})" if _dg(C, L) in ('domicilio', 'esaltazione', 'esilio', 'caduta') else ''))
    if gov: s += f" — signore: {_lista(gov)}"
    if nat != sg:
        nl = [p for p in _signori(nat) if p in C.pl and p not in lords]
        if nl: s += f" — cosignificatore ({nat}): {_lista(f'{L} in ' + _o(_casa(C, L)) for L in nl)}"
    return s
