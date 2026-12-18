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

-- ------------------------------------------------------------------
-- Ventas en tiempo real (alimentadas por el consumer de Redpanda)
-- El id es GENERATED ALWAYS: el código NUNCA lo inserta.
-- ------------------------------------------------------------------
create table if not exists public.ventas_tiempo_real (
  id bigint generated always as identity primary key,
  order_id bigint,
  producto text,
  tienda text,
  cantidad integer,
  precio numeric,
  monto numeric,
  timestamp text
);

create index if not exists ventas_tiempo_real_timestamp_idx
on public.ventas_tiempo_real (timestamp desc);

alter table public.ventas_tiempo_real enable row level security;

drop policy if exists "demo_insert_ventas_tiempo_real" on public.ventas_tiempo_real;
create policy "demo_insert_ventas_tiempo_real"
on public.ventas_tiempo_real for insert
to anon, authenticated
with check (true);

drop policy if exists "demo_select_ventas_tiempo_real" on public.ventas_tiempo_real;
create policy "demo_select_ventas_tiempo_real"
on public.ventas_tiempo_real for select
to anon, authenticated
using (true);
