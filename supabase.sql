-- E-DOPE: tabla de perfiles por usuario en Supabase.
-- Pegar entero en Supabase > SQL Editor > New query > Run.
-- Cada usuario solo puede leer y escribir sus propias filas (Row Level Security).

create table if not exists public.edope_profiles (
  user_id    uuid        not null default auth.uid() references auth.users (id) on delete cascade,
  id         text        not null,
  data       jsonb       not null default '{}'::jsonb,
  updated_at timestamptz not null default now(),
  deleted    boolean     not null default false,
  primary key (user_id, id)
);

alter table public.edope_profiles enable row level security;

-- Permisos de tabla para usuarios con sesion (los proyectos nuevos no los dan solos)
grant select, insert, update, delete on public.edope_profiles to authenticated;

drop policy if exists "leer mis perfiles" on public.edope_profiles;
drop policy if exists "crear mis perfiles" on public.edope_profiles;
drop policy if exists "editar mis perfiles" on public.edope_profiles;
drop policy if exists "borrar mis perfiles" on public.edope_profiles;

create policy "leer mis perfiles" on public.edope_profiles
  for select to authenticated using ((select auth.uid()) = user_id);
create policy "crear mis perfiles" on public.edope_profiles
  for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "editar mis perfiles" on public.edope_profiles
  for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "borrar mis perfiles" on public.edope_profiles
  for delete to authenticated using ((select auth.uid()) = user_id);
