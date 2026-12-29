-- License Drift Watch — Supabase schema (free tier is enough)
-- Run once in Supabase Dashboard → SQL Editor → New query → Run.
-- Safe to re-run: every statement is idempotent where practical.
--
-- SHARED PROJECT: this site shares the `pipeline-sites` Supabase project
-- (https://wieryznmofwrrvdiqmyw.supabase.co) with 3 other sites, so every
-- public object owned by this site carries the `ldw_` prefix to avoid
-- collisions. auth.users itself is shared across all 4 sites; only this
-- site's trigger on it is prefixed (ldw_on_auth_user_created) so the other
-- sites' triggers coexist untouched. Do not rename/drop other sites'
-- objects from here.
--
-- Model:
--   auth.users          (managed by Supabase Auth, email + password)
--   public.ldw_profiles     1 row per user; `plan` is the paid gate:
--                       'free' | 'indie' | 'team'. Only the service role
--                       (Gumroad webhook / manual SQL by Sung) may change
--                       plan columns — see column grants below.
--   public.ldw_watchlist    packages a user watches; alert_enabled = the
--                       per-package alert signup. Row cap enforced by
--                       trigger per plan: free 10 / indie 100 / team 1000.
--   public.ldw_alert_events log the future alert sender writes to
--                       (service role only; users can read their own).
--
-- Security: RLS on every table, users only ever see their own rows.
-- The anon key in the browser is fine because of these policies.

create extension if not exists pgcrypto;

-- ---------------------------------------------------------------- ldw_profiles
create table if not exists public.ldw_profiles (
  id               uuid primary key references auth.users (id) on delete cascade,
  email            text not null,
  display_name     text,
  plan             text not null default 'free'
                     check (plan in ('free', 'indie', 'team')),
  plan_expires_at  timestamptz,              -- null = no expiry (free / lifetime)
  gumroad_sale_id  text,                     -- filled by the Gumroad webhook later
  gumroad_email    text,                     -- buyer email if it differs from login email
  alert_email      boolean not null default true,   -- master email-alert switch
  alert_webhook_url text,                    -- Team plan; validated in UI, re-check server-side
  created_at       timestamptz not null default now(),
  updated_at       timestamptz not null default now()
);

-- --------------------------------------------------------------- ldw_watchlist
create table if not exists public.ldw_watchlist (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null references public.ldw_profiles (id) on delete cascade,
  system        text not null check (system in
                  ('go', 'npm', 'pypi', 'maven', 'cargo', 'nuget', 'rubygems', 'other')),
  package_name  text not null check (char_length(package_name) between 1 and 300),
  display_name  text,
  package_url   text,                        -- site-relative page, if a public one exists
  alert_enabled boolean not null default true,
  created_at    timestamptz not null default now(),
  unique (user_id, system, package_name)
);
create index if not exists ldw_watchlist_user_idx on public.ldw_watchlist (user_id);

-- ------------------------------------------------------------ ldw_alert_events
-- Written by the future alert job (service role) when a watched package
-- changes label / mismatches. Users can read their own history.
create table if not exists public.ldw_alert_events (
  id           uuid primary key default gen_random_uuid(),
  user_id      uuid not null references public.ldw_profiles (id) on delete cascade,
  system       text not null,
  package_name text not null,
  event_type   text not null check (event_type in
                 ('label_change', 'risk_escalation', 'mismatch', 'curated_event')),
  detail       jsonb not null default '{}'::jsonb,
  sent_at      timestamptz,                  -- null until the sender delivers it
  created_at   timestamptz not null default now()
);
create index if not exists ldw_alert_events_user_idx
  on public.ldw_alert_events (user_id, created_at desc);

-- ------------------------------------------------- profile auto-creation
create or replace function public.ldw_handle_new_user()
returns trigger
language plpgsql
security definer set search_path = public
as $$
begin
  insert into public.ldw_profiles (id, email)
  values (new.id, new.email)
  on conflict (id) do nothing;
  return new;
end;
$$;

drop trigger if exists ldw_on_auth_user_created on auth.users;
create trigger ldw_on_auth_user_created
  after insert on auth.users
  for each row execute function public.ldw_handle_new_user();

-- ------------------------------------------------------- updated_at touch
create or replace function public.ldw_touch_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

drop trigger if exists ldw_profiles_touch on public.ldw_profiles;
create trigger ldw_profiles_touch
  before update on public.ldw_profiles
  for each row execute function public.ldw_touch_updated_at();

-- --------------------------------------- ldw_watchlist cap by plan (gate)
-- This is the server-side paid gate for watchlist size: even a tampered
-- browser cannot exceed the cap, because the trigger checks ldw_profiles.plan.
-- Expired paid plans fall back to the free cap for NEW rows (existing
-- rows are kept, just not extendable).
create or replace function public.ldw_enforce_watchlist_limit()
returns trigger
language plpgsql
security definer set search_path = public
as $$
declare
  v_plan text;
  v_expires timestamptz;
  v_limit int;
  v_count int;
begin
  select plan, plan_expires_at into v_plan, v_expires
    from public.ldw_profiles where id = new.user_id;
  if v_plan is null then
    raise exception 'profile not found';
  end if;
  if v_plan <> 'free' and v_expires is not null and v_expires < now() then
    v_plan := 'free';
  end if;
  v_limit := case v_plan when 'team' then 1000 when 'indie' then 100 else 10 end;
  select count(*) into v_count from public.ldw_watchlist where user_id = new.user_id;
  if v_count >= v_limit then
    raise exception 'watchlist limit reached for plan % (max %)', v_plan, v_limit
      using errcode = 'check_violation';
  end if;
  return new;
end;
$$;

drop trigger if exists ldw_watchlist_limit on public.ldw_watchlist;
create trigger ldw_watchlist_limit
  before insert on public.ldw_watchlist
  for each row execute function public.ldw_enforce_watchlist_limit();

-- --------------------------------------------------------------------- RLS
alter table public.ldw_profiles     enable row level security;
alter table public.ldw_watchlist    enable row level security;
alter table public.ldw_alert_events enable row level security;

drop policy if exists "ldw_profiles: read own"   on public.ldw_profiles;
drop policy if exists "ldw_profiles: update own" on public.ldw_profiles;
create policy "ldw_profiles: read own" on public.ldw_profiles
  for select using (auth.uid() = id);
create policy "ldw_profiles: update own" on public.ldw_profiles
  for update using (auth.uid() = id) with check (auth.uid() = id);
-- No insert/delete policy: rows are created by the auth trigger and
-- removed by cascade when the auth user is deleted.

-- Column-level grants: a signed-in user may edit only these profile
-- columns. plan / plan_expires_at / gumroad_* stay writable ONLY by the
-- service role (Gumroad webhook) or Sung's manual SQL — this is what
-- stops a user from upgrading themselves from the browser console.
revoke insert, update, delete on public.ldw_profiles from anon, authenticated;
grant select on public.ldw_profiles to authenticated;
grant update (display_name, alert_email, alert_webhook_url)
  on public.ldw_profiles to authenticated;

drop policy if exists "ldw_watchlist: read own"   on public.ldw_watchlist;
drop policy if exists "ldw_watchlist: insert own" on public.ldw_watchlist;
drop policy if exists "ldw_watchlist: update own" on public.ldw_watchlist;
drop policy if exists "ldw_watchlist: delete own" on public.ldw_watchlist;
create policy "ldw_watchlist: read own" on public.ldw_watchlist
  for select using (auth.uid() = user_id);
create policy "ldw_watchlist: insert own" on public.ldw_watchlist
  for insert with check (auth.uid() = user_id);
create policy "ldw_watchlist: update own" on public.ldw_watchlist
  for update using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "ldw_watchlist: delete own" on public.ldw_watchlist
  for delete using (auth.uid() = user_id);
grant select, insert, update, delete on public.ldw_watchlist to authenticated;

drop policy if exists "ldw_alert_events: read own" on public.ldw_alert_events;
create policy "ldw_alert_events: read own" on public.ldw_alert_events
  for select using (auth.uid() = user_id);
grant select on public.ldw_alert_events to authenticated;
-- ldw_alert_events inserts: service role only (no policy/grant for users).

-- ------------------------------------------------------------------ checks
-- After running, verify in Table Editor: ldw_profiles / ldw_watchlist /
-- ldw_alert_events exist, each shows "RLS enabled".
--
-- Manual paid-unlock test (Sung, SQL Editor — replace the email):
--   update public.ldw_profiles
--      set plan = 'indie', plan_expires_at = now() + interval '30 days'
--    where email = 'you@example.com';
-- Back to free:
--   update public.ldw_profiles set plan = 'free', plan_expires_at = null
--    where email = 'you@example.com';

