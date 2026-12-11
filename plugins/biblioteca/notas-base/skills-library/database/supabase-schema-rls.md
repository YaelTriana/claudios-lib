---
type: skill
nombre: Supabase Schema + RLS + Realtime
dominio: database
version: 1.0
origen: [[proyectos/app/<app>]]
tags: [#skill/database, #stack/supabase, #stack/postgresql]
dependencias: []
reutilizable: true
---

# 🗃️ Supabase Schema + RLS + Realtime

## ¿Qué resuelve?

Patrón de schema SQL para Supabase con: tablas de datos, tabla de config, triggers de `updated_at`, RLS habilitado, y Realtime activado para sync en tiempo real entre dispositivos.

**Cuándo usarlo:** cualquier proyecto Supabase que necesite sincronización en tiempo real y buenas prácticas de estructura desde el inicio.

---

## Schema base (copiar y adaptar)

```sql
-- ── Config global de la app ──
-- Una sola fila por key. Para metadatos no sensibles (feature flags, versión, etc.)
create table if not exists app_config (
  id         uuid primary key default gen_random_uuid(),
  key        text unique not null,
  value      text not null,
  created_at timestamptz default now()
);

-- ── Entidad principal ── (adaptar campos según el dominio)
create table if not exists products (
  id                uuid primary key,           -- generado en cliente (crypto.randomUUID())
  encrypted_payload text not null,              -- quitar si datos no son sensibles
  -- O con campos explícitos si no hay cifrado:
  -- name     text not null,
  -- category text,
  -- stock    integer default 0,
  updated_at timestamptz default now(),
  created_at timestamptz default now()
);

-- ── Entidad relacionada (append-only) ──
create table if not exists movements (
  id                uuid primary key,
  product_id        uuid references products(id) on delete cascade,
  encrypted_payload text not null,
  updated_at        timestamptz default now(),
  created_at        timestamptz default now()
);

-- ── Trigger updated_at (reutilizable para todas las tablas) ──
create or replace function update_updated_at()
returns trigger as $$
begin
  new.updated_at = now();
  return new;
end;
$$ language plpgsql;

-- Aplicar a cada tabla que lo necesite:
create trigger products_updated_at
  before update on products
  for each row execute function update_updated_at();

create trigger movements_updated_at
  before update on movements
  for each row execute function update_updated_at();

-- ── Habilitar Realtime ──
alter publication supabase_realtime add table products;
alter publication supabase_realtime add table movements;

-- ── Row Level Security ──
alter table app_config enable row level security;
alter table products    enable row level security;
alter table movements   enable row level security;

-- Política permisiva (cuando la seguridad es cifrado, no RLS):
create policy "allow_all_app_config" on app_config for all using (true);
create policy "allow_all_products"   on products   for all using (true);
create policy "allow_all_movements"  on movements  for all using (true);

-- Política restrictiva (cuando hay usuarios con Supabase Auth):
-- create policy "own_data" on products for all using (auth.uid() = user_id);
```

---

## Tipos TypeScript para las filas DB

```typescript
// src/types/database.ts
// Separar tipos de DB de tipos de dominio (Product ≠ DbProduct)

interface DbProduct {
  id: string
  encrypted_payload: string   // o los campos directos si no hay cifrado
  updated_at: string
  created_at: string
}

interface DbMovement {
  id: string
  product_id: string
  encrypted_payload: string
  updated_at: string
  created_at: string
}

interface DbAppConfig {
  id: string
  key: string
  value: string
  created_at: string
}
```

---

## Setup en Supabase Dashboard

```
1. Crear proyecto en supabase.com (tier gratuito ok para empezar)
2. SQL Editor → pegar y ejecutar el migration
3. Settings → API → copiar URL y anon key
4. Realtime → verificar que las tablas aparecen en la lista de publicaciones
5. Table Editor → verificar que RLS está habilitado (candado cerrado)
```

---

## Adaptar a nuevo proyecto

**Escenario A: datos no sensibles (sin cifrado)**
- Quitar `encrypted_payload`, agregar columnas normales con tipos SQL apropiados
- La política RLS puede seguir siendo permisiva si la seguridad es por otro medio

**Escenario B: usuarios con Supabase Auth**
- Agregar columna `user_id uuid references auth.users(id)`
- Cambiar política RLS a: `using (auth.uid() = user_id)`
- Quitar `auth: { persistSession: false }` del cliente

**Escenario C: multi-tenant**
- Agregar `tenant_id uuid` a todas las tablas
- RLS por tenant: `using (auth.jwt() ->> 'tenant_id' = tenant_id::text)`

### Checklist de integración
- [ ] Escribir migration en `supabase/migrations/001_initial.sql`
- [ ] Aplicar trigger `update_updated_at` a todas las tablas con `updated_at`
- [ ] Verificar Realtime habilitado para las tablas que necesiten sync
- [ ] Definir política RLS correcta según el modelo de auth del proyecto
- [ ] Generar tipos TypeScript: `npx supabase gen types typescript --local`
