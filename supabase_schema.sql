-- Jyotish: casi di studio, eventi di vita e verifica delle regole.
-- Da eseguire nel SQL Editor del progetto Supabase. Nessun accesso pubblico:
-- RLS attiva e nessuna policy, quindi si legge e scrive solo con la service role dalle funzioni API.

create table if not exists public.casi (
  id            uuid primary key default gen_random_uuid(),
  nome          text not null,
  data_nascita  date not null,
  ora_nascita   time not null,
  luogo         text not null,
  lat           double precision not null,
  lon           double precision not null,
  tz            text not null,
  ayanamsha     text not null default 'galactic' check (ayanamsha in ('galactic','lahiri')),
  nodo          text not null default 'medio'    check (nodo in ('medio','vero')),
  affidabilita_ora text not null default 'sconosciuta' check (affidabilita_ora in ('certificata','dichiarata','approssimata','sconosciuta')),
  pubblico      boolean not null default false,   -- true solo per personaggi pubblici o consenso esplicito
  consenso      boolean not null default false,
  fonte         text,
  note          text,
  creato_il     timestamptz not null default now(),
  unique (nome, data_nascita, ora_nascita)
);

create table if not exists public.eventi (
  id          uuid primary key default gen_random_uuid(),
  caso_id     uuid not null references public.casi(id) on delete cascade,
  data        date not null,
  precisione  text not null default 'giorno' check (precisione in ('giorno','mese','anno')),
  categoria   text not null check (categoria in ('famiglia','salute_generica','relazione','lavoro','carriera_pubblica','trasferimento','lutto','svolta','altro')),
  descrizione text not null,
  fonte       text,
  creato_il   timestamptz not null default now()
);
create index if not exists eventi_caso_data on public.eventi (caso_id, data);

create table if not exists public.regole (
  id         text primary key,          -- D01, E02, K05...
  fonte      text,
  titolo     text not null,
  enunciato  text not null
);

-- Quando una regola si applica a un caso: l'esito reale la conferma, la smentisce o è neutro.
create table if not exists public.osservazioni_regole (
  id         uuid primary key default gen_random_uuid(),
  caso_id    uuid not null references public.casi(id) on delete cascade,
  regola_id  text not null references public.regole(id),
  esito_verifica text check (esito_verifica in ('rispettata','eccezione','non_verificabile')),
  riscontro  text not null default 'da_valutare' check (riscontro in ('conferma','smentita','parziale','neutro','da_valutare')),
  evento_id  uuid references public.eventi(id) on delete set null,
  nota       text,
  creato_il  timestamptz not null default now(),
  unique (caso_id, regola_id, evento_id)
);

-- Profili generati, per confrontarli nel tempo con gli eventi.
create table if not exists public.profili (
  id         uuid primary key default gen_random_uuid(),
  caso_id    uuid not null references public.casi(id) on delete cascade,
  versione   text not null,             -- es. hash o data del motore
  carta      text not null default 'rashi' check (carta in ('rashi','navamsha')),
  markdown   text not null,
  creato_il  timestamptz not null default now()
);

-- Sicurezza: RLS attiva, nessuna policy = nessun accesso con la chiave anon.
alter table public.casi                enable row level security;
alter table public.eventi              enable row level security;
alter table public.regole              enable row level security;
alter table public.osservazioni_regole enable row level security;
alter table public.profili             enable row level security;
