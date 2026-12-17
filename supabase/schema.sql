create table if not exists public.naval_rooms (
  code text primary key check (code ~ '^[A-Z0-9]{4,8}$'),
  rev integer not null default 0 check (rev >= 0),
  expires_at timestamptz not null,
  state jsonb not null
);
alter table public.naval_rooms enable row level security;
revoke all on public.naval_rooms from public, anon, authenticated;
grant select, insert, update, delete on public.naval_rooms to service_role;
create index if not exists naval_rooms_expiry_idx on public.naval_rooms (expires_at);
-- Limpieza manual opcional: delete from public.naval_rooms where expires_at < now();

-- Migración para proyectos ya creados:
alter table public.naval_rooms drop constraint if exists naval_rooms_code_check;
alter table public.naval_rooms add constraint naval_rooms_code_check check (code ~ '^[A-Z0-9]{4,8}$');
