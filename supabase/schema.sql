-- Ejecutar esto en Supabase: SQL Editor -> New query

create table if not exists public.accesos (
  id bigint generated always as identity primary key,
  usuario text not null,
  evento text not null,
  detalle text,
  fecha timestamptz not null default now()
);

-- Índice para consultar últimos accesos rápido
create index if not exists accesos_fecha_idx on public.accesos (fecha desc);

-- Para demo (rápido). En producción ajustar RLS/policies.
alter table public.accesos enable row level security;

create policy "demo_insert_accesos"
on public.accesos for insert
to anon, authenticated
with check (true);

create policy "demo_select_accesos"
on public.accesos for select
to anon, authenticated
using (true);
