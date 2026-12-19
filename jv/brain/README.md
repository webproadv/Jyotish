# Jyotish Vedanga — Brain (grafo di conoscenza)

Base di conoscenza estratta dagli appunti delle lezioni (lezioni 11–47) e dal Brihat Parāśara Horā Śāstra, pensata come fondamento di una futura app che costruisca un **Rāśi-chakra** a partire da uno schema di posizioni.

## Contenuto
| File | A cosa serve |
|---|---|
| `jyotish_brain.json` | Grafo completo: 351 nodi, 1371 archi tipizzati; ogni nodo/arco ha `sources` (lezioni) |
| `reading_rules.json` | Pipeline di lettura in 10 passi, regole R001–R020 (condizione → interpretazione), lacune dati |
| `rashi_chakra_test_cases.json` | Tema didattico L47 anonimizzato (solo posizioni) con risultati attesi |
| `lessons_kb.json` | Riassunti delle lezioni in markdown, per ricerca testuale / RAG |
| `bphs_lord_in_house.json` | BPHS cap. 24: 144 effetti «signore della casa N nella casa M» in italiano |
| `viewer.html` | Visualizzatore interattivo offline (apri con doppio clic) |
| `vault/` | Vault Obsidian: una nota per nodo con link `[[...]]` |

## Struttura del grafo
Nodi per tipo: concept 70, bphs_yoga 32, lesson 31, nakshatra 27, bphs_capitolo 23, bphs_varga 16, loka 14, sign 12, house 12, planet 12, myth 12, bphs_segno 12, text 11, bphs_profilo 9, dikpala 8, chakra 6, element 5, kosha 5, quadrant 4, house_group 4, avastha 4, antahkarana 4, modality 3, guna 3, house_class 3, nadi 3, body 3, level 3.

Relazioni principali: `documented_in` (667), `relates_to` (40), `nakshatra_in_sign` (36), `rashi_drishti` (36), `functional_malefic_for` (34), `belongs_to` (31), `dignity_domicile` (29), `dignity_fall` (27), `lord_of_nakshatra` (27), `functional_benefic_for` (26), `natural_friend` (23), `dignity_exalted` (21), `profile_of` (21), `dignity_exile` (20), `natural_neutral` (17), `has_element` (16), `ruled_by` (16), `natural_enemy` (16), `in_nadi` (13), `graha_drishti` (13), `has_modality` (12), `natural_house` (12), `in_quadrant` (12), `next_sign` (12), `contrasts_with` (12).

### Come usarlo nell'app
1. Carica `jyotish_brain.json`; indicizza i nodi per `id` (`sign:leone`, `planet:sole`, `house:7`…).
2. Dato l'ascendente, assegna `house:N` ↔ `sign:X` in ordine zodiacale (`next_sign`).
3. Per ogni pianeta leggi: `ruled_by` (inverso), `dignity_*`, `karaka_of`, `mitra_of/shatru_of`.
4. Applica `reading_rules.json` seguendo `pipeline`.
5. Verifica con `rashi_chakra_test_cases.json`.

## Avvertenze
- **Dignità planetarie**: lo schema principale ha `schema='corso'`; le 13 varianti del docente sono archi `schema='variante_docente'` da validare.
- **Fonti citate** (BPHS, Frawley, Tolomeo…): non sono state caricate; il brain contiene solo ciò che è nelle lezioni.
- Il tema di esempio è anonimizzato (nessun nome, data o luogo di nascita).
- **BPHS (v1.1)**: nodi `bphs_*`, `nakshatra:*`, `varga:*`, `yoga:nabhasa:*` e archi con `schema='bphs'` (dignità con gradi, mūlatrikoṇa, amicizie, aspetti, benefici funzionali, daśā Vimśottarī, karaka). Regole `bphs_rules` (B001–B014) in `reading_rules.json`.
- Dove lo schema del corso e quello BPHS divergono, entrambi sono nel grafo (`schema='corso'` / `'variante_docente'` / `'bphs'`).
- Lacune residue: vedi `reading_rules.json → data_gaps` (capitoli BPHS non schematizzati, effemeridi).
