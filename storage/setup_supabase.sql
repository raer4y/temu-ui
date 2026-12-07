-- Jalankan seluruh script ini di Supabase Dashboard -> SQL Editor -> New Query

create table if not exists public.users (
    username text primary key,
    data jsonb not null
);

create table if not exists public.items (
    item_id text primary key,
    data jsonb not null
);

create table if not exists public.claims (
    claim_id text primary key,
    data jsonb not null
);

-- Aktifkan RLS agar tabel aman dari akses anonim langsung via browser
-- Server Streamlit menggunakan SUPABASE_KEY (service_role / secret) di st.secrets
alter table public.users enable row level security;
alter table public.items enable row level security;
alter table public.claims enable row level security;

-- Buat bucket publik 'uploads' untuk menyimpan foto original & versi blur
insert into storage.buckets (id, name, public)
values ('uploads', 'uploads', true)
on conflict (id) do nothing;
