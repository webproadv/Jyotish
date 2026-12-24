"""Genera supabase_casi_studio.sql dal file scripts/casi_studio.json (fonte unica dei dati)."""
import json, os
base = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(base, 'casi_studio.json'), encoding='utf-8'))
q = lambda s: '$q$' + str(s) + '$q$'
out = ['-- Casi di studio con fonte e affidabilità. Da incollare nel SQL Editor di Supabase.',
       '-- Sicuro da rieseguire: non duplica i casi già presenti.',
       'alter table public.casi add column if not exists rodden text;',
       'alter table public.eventi add column if not exists verificato boolean not null default false;', '']
for c in d['casi']:
    out.append(
        'insert into public.casi (nome, data_nascita, ora_nascita, luogo, lat, lon, tz, affidabilita_ora, rodden, pubblico, fonte, note) values '
        f"({q(c['nome'])}, '{c['data']}', '{c['ora']}', {q(c['luogo'])}, {c['lat']}, {c['lon']}, {q(c['tz'])}, "
        f"{q(c['affidabilita_ora'])}, {q(c['rodden'])}, true, {q(c['fonte'])}, {q(c['note'])}) "
        'on conflict (nome, data_nascita, ora_nascita) do update set affidabilita_ora = excluded.affidabilita_ora, '
        'rodden = excluded.rodden, fonte = excluded.fonte, note = excluded.note, pubblico = true;')
    for e in c['eventi']:
        out.append(
            'insert into public.eventi (caso_id, data, precisione, categoria, descrizione, fonte, verificato) '
            f"select id, '{e['data']}', {q(e['precisione'])}, {q(e['categoria'])}, {q(e['descrizione'])}, {q(e['fonte'])}, {str(e['verificato']).lower()} "
            f"from public.casi where nome = {q(c['nome'])} and data_nascita = '{c['data']}' "
            f"and not exists (select 1 from public.eventi x join public.casi y on y.id = x.caso_id where y.nome = {q(c['nome'])} and x.data = '{e['data']}' and x.descrizione = {q(e['descrizione'])});")
    out.append('')
open(os.path.join(base, '..', 'supabase_casi_studio.sql'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('casi', len(d['casi']), 'eventi', sum(len(c['eventi']) for c in d['casi']))
