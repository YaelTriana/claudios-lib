---
type: skill
nombre: Supabase Encrypted Store
dominio: backend
version: 1.0
origen: [[proyectos/app/<app>]]
tags: [#skill/backend, #patron/encrypt-at-rest, #stack/supabase]
dependencias: [[[skills-library/security/pin-auth-webcrypto]]]
reutilizable: true
---

# 🗄️ Supabase Encrypted Store

## ¿Qué resuelve?

Almacenar datos sensibles en Supabase sin que Supabase (ni nadie con acceso a la DB) pueda leerlos. Toda la fila es un `encrypted_payload text` con el JSON cifrado en AES-GCM. La clave de cifrado nunca sale del dispositivo.

**Cuándo usarlo:** datos personales o de negocio que no deben ser legibles en reposo, incluso por el proveedor de cloud.

---

## Schema SQL

```sql
-- Patrón: columna encrypted_payload + id externo para Realtime
create table products (
  id                uuid primary key,         -- ID generado en cliente (crypto.randomUUID())
  encrypted_payload text not null,            -- JSON cifrado AES-GCM
  updated_at        timestamptz default now(),
  created_at        timestamptz default now()
);

-- Para relaciones, se expone solo el FK — el contenido sigue cifrado
create table movements (
  id                uuid primary key,
  product_id        uuid references products(id) on delete cascade,
  encrypted_payload text not null,
  updated_at        timestamptz default now(),
  created_at        timestamptz default now()
);

-- RLS habilitado pero permisivo — la seguridad es el cifrado, no RLS
alter table products enable row level security;
create policy "allow_all" on products for all using (true);
```

> **Por qué RLS permisivo:** Con AES-GCM, Supabase solo almacena ciphertext. RLS añade una capa extra, pero no es la defensa principal.

---

## Operación de escritura (cliente)

```typescript
// Al hacer upsert: cifrar el objeto completo antes de enviarlo
async function upsertProduct(product: Product, cryptoKey: CryptoKey) {
  const encrypted = await encryptData(JSON.stringify(product), cryptoKey)
  const { error } = await supabase
    .from('products')
    .upsert({ id: product.id, encrypted_payload: encrypted })
  if (error) throw new Error(error.message)
}
```

## Operación de lectura (cliente)

```typescript
// Al leer: descifrar payload por fila
async function loadProducts(cryptoKey: CryptoKey): Promise<Product[]> {
  const { data, error } = await supabase.from('products').select('*')
  if (error) throw new Error(error.message)
  return Promise.all(
    data.map(async row => {
      const json = await decryptData(row.encrypted_payload, cryptoKey)
      return JSON.parse(json) as Product
    })
  )
}
```

---

## Realtime con payload cifrado

```typescript
supabase.channel('sync')
  .on('postgres_changes', { event: '*', schema: 'public', table: 'products' },
    async (payload) => {
      if (payload.eventType === 'DELETE') { /* manejar delete local */ return }
      const row = payload.new as { id: string; encrypted_payload: string }
      const json = await decryptData(row.encrypted_payload, cryptoKey)
      store.mergeRemoteProducts([JSON.parse(json)])
    }
  )
  .subscribe()
```

---

## app_config — metadatos no sensibles

```sql
-- Para guardar salt, config de la app, etc.
-- El salt NO es secreto — puede estar en texto plano
create table app_config (
  id         uuid primary key default gen_random_uuid(),
  key        text unique not null,
  value      text not null,
  created_at timestamptz default now()
);
```

```typescript
// Guardar salt y pinHash al hacer setup
await supabase.from('app_config').upsert([
  { key: 'salt',     value: saltB64 },
  { key: 'pin_hash', value: pinHash },
], { onConflict: 'key' })

// Leer al arrancar (multi-dispositivo)
const { data } = await supabase.from('app_config').select('key, value').in('key', ['salt', 'pin_hash'])
```

---

## Cliente Supabase

```typescript
// src/lib/supabase.ts
import { createClient } from '@supabase/supabase-js'

export const supabase = createClient(
  import.meta.env.VITE_SUPABASE_URL,
  import.meta.env.VITE_SUPABASE_ANON_KEY,
  {
    auth: { persistSession: false, autoRefreshToken: false }, // sin Supabase Auth
    realtime: { params: { eventsPerSecond: 10 } }
  }
)
```

---

## Adaptar a nuevo proyecto

**Cambiar:** nombres de tablas, columnas de FK, campos del payload
**No cambiar:** patrón `encrypted_payload text` + descifrado en cliente
**Agregar:** columnas de metadatos no sensibles para queries del lado del servidor (p.ej. `tenant_id`, `category` en texto plano para filtrar sin descifrar todo)
**Quitar:** `app_config` si el salt/hash se guarda solo en el dispositivo (sin multi-dispositivo)

### Checklist de integración
- [ ] Crear tablas con columna `encrypted_payload text`
- [ ] Habilitar Realtime en las tablas que necesiten sync
- [ ] Agregar triggers `update_updated_at` para cada tabla
- [ ] Configurar variables de entorno `VITE_SUPABASE_URL` / `VITE_SUPABASE_ANON_KEY`
- [ ] Nunca pasar la CryptoKey a Supabase — solo el ciphertext
