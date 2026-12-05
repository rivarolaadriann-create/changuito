-- Changuito: datos de cada cuenta. Pegar entero en Supabase → SQL Editor → Run. Se puede correr más de una vez.
-- Cada persona solo puede ver, cambiar o borrar su propia fila (Row Level Security).

create table if not exists public.perfiles (
  user_id            uuid primary key references auth.users(id) on delete cascade,
  bancos             text[]      not null default '{}',   -- ids de bancos y billeteras (ej.: bancor, macro)
  supers             text[]      not null default '{}',   -- ids de los súpers elegidos
  lista              jsonb       not null default '[]',   -- productos (código EAN y cantidad)
  usado              jsonb       not null default '{}',   -- cuánto del tope de cada promo ya usó este mes
  pago_qr            boolean     not null default true,
  ofertas_gondola    boolean     not null default true,
  avisos             boolean     not null default false,  -- aceptó recibir avisos de promos por email
  acepto_privacidad  timestamptz not null,                -- cuándo aceptó la política
  version_privacidad text        not null,                -- qué versión aceptó
  creado             timestamptz not null default now(),
  actualizado        timestamptz not null default now()
);

alter table public.perfiles enable row level security;

revoke all on public.perfiles from anon;
grant select, insert, update, delete on public.perfiles to authenticated;

drop policy if exists "ver lo propio" on public.perfiles;
drop policy if exists "crear lo propio" on public.perfiles;
drop policy if exists "cambiar lo propio" on public.perfiles;
drop policy if exists "borrar lo propio" on public.perfiles;
create policy "ver lo propio" on public.perfiles for select to authenticated
  using ((select auth.uid()) = user_id);
create policy "crear lo propio" on public.perfiles for insert to authenticated
  with check ((select auth.uid()) = user_id);
create policy "cambiar lo propio" on public.perfiles for update to authenticated
  using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "borrar lo propio" on public.perfiles for delete to authenticated
  using ((select auth.uid()) = user_id);

-- Borrar la cuenta entera desde la app (derecho de supresión). Al borrar el usuario se borra su perfil (on delete cascade).
create or replace function public.borrar_mi_cuenta() returns void
language sql security definer set search_path = '' as $$
  delete from auth.users where id = (select auth.uid());
$$;
revoke all on function public.borrar_mi_cuenta() from public, anon;
grant execute on function public.borrar_mi_cuenta() to authenticated;
