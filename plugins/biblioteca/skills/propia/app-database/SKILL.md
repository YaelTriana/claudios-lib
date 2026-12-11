---
name: database
description: >
  Diseño de bases de datos seguras, eficientes y escalables. Activa esta skill
  al diseñar schemas, escribir migraciones, crear queries, implementar índices,
  configurar relaciones, o manejar datos sensibles en DB. Cubre PostgreSQL,
  MySQL, MongoDB, Redis y prevención de SQL injection, cifrado en reposo,
  y estrategias de escalabilidad.
---

# Database Skill

## Principios fundamentales
1. **Datos sensibles cifrados en reposo** — PII, tokens, secretos nunca en texto plano
2. **Least privilege para usuarios de DB** — La app no usa el usuario root
3. **Migraciones versionadas** — Nunca modificar la DB a mano en producción
4. **Índices estratégicos** — Agregar índices según patrones de acceso reales

---

## Diseño de Schema Seguro

### Ejemplo: Schema de usuarios (PostgreSQL)
```sql
-- ✅ Schema robusto y seguro
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE users (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(), -- no secuencial
  email         VARCHAR(255) NOT NULL UNIQUE,
  email_verified BOOLEAN NOT NULL DEFAULT FALSE,
  password_hash  TEXT NOT NULL,                  -- argon2id, nunca texto plano
  name          VARCHAR(100) NOT NULL,
  role          VARCHAR(50) NOT NULL DEFAULT 'user',
  mfa_secret    TEXT,                            -- cifrado si MFA habilitado
  last_login_at TIMESTAMPTZ,
  login_attempts INTEGER NOT NULL DEFAULT 0,
  locked_until  TIMESTAMPTZ,                    -- lockout tras intentos fallidos
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  deleted_at    TIMESTAMPTZ                     -- soft delete, no eliminar datos
);

-- Índices para patrones de acceso comunes
CREATE INDEX idx_users_email ON users(email) WHERE deleted_at IS NULL;
CREATE INDEX idx_users_role ON users(role) WHERE deleted_at IS NULL;

-- Trigger para actualizar updated_at automáticamente
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN NEW.updated_at = NOW(); RETURN NEW; END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER users_updated_at
  BEFORE UPDATE ON users
  FOR EACH ROW EXECUTE FUNCTION update_updated_at();
```

### Soft Delete — patrón recomendado
```sql
-- ✅ Nunca eliminar registros de usuarios u datos críticos
-- Usar soft delete para mantener integridad referencial y auditoría
UPDATE users SET deleted_at = NOW() WHERE id = $1;

-- Todas las queries de negocio filtran deleted_at
SELECT * FROM users WHERE id = $1 AND deleted_at IS NULL;
```

---

## Migraciones Seguras

### Estructura con Prisma (Node.js)
```typescript
// prisma/schema.prisma
generator client {
  provider = "prisma-client-js"
}

datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

model User {
  id           String    @id @default(cuid())
  email        String    @unique
  passwordHash String    @map("password_hash")
  name         String    @db.VarChar(100)
  role         Role      @default(USER)
  createdAt    DateTime  @default(now()) @map("created_at")
  updatedAt    DateTime  @updatedAt @map("updated_at")
  deletedAt    DateTime? @map("deleted_at")

  sessions     Session[]
  auditLogs    AuditLog[]

  @@index([email])
  @@map("users")
}

enum Role {
  USER
  ADMIN
  SUPERADMIN
}
```

### Reglas de migraciones
```bash
# ✅ Workflow correcto
npx prisma migrate dev --name add_user_mfa    # desarrollo
npx prisma migrate deploy                      # producción (CI/CD)

# ❌ NUNCA
# - Ejecutar ALTER TABLE manualmente en producción
# - Modificar una migración ya aplicada
# - Hacer DROP COLUMN sin migración de datos previa
```

---

## Repository Pattern — Abstracción segura

```typescript
// repositories/user.repository.ts
import { db } from '../infrastructure/database';
import type { CreateUserInput } from '../domain/user.types';

export const UserRepository = {
  async findById(id: string) {
    return db.user.findFirst({
      where: { id, deletedAt: null },
      select: {
        id: true, email: true, name: true, role: true, createdAt: true,
        // ✅ passwordHash excluido por defecto
      },
    });
  },

  async findByEmail(email: string) {
    return db.user.findFirst({
      where: { email: email.toLowerCase(), deletedAt: null },
      // incluir passwordHash solo en queries de auth
      select: { id: true, email: true, passwordHash: true, role: true },
    });
  },

  async create(data: CreateUserInput) {
    return db.user.create({
      data: {
        ...data,
        email: data.email.toLowerCase(),
      },
      select: { id: true, email: true, name: true, role: true, createdAt: true },
    });
  },

  async softDelete(id: string) {
    return db.user.update({
      where: { id },
      data: { deletedAt: new Date() },
    });
  },
};
```

---

## Datos Sensibles — Cifrado en Reposo

```typescript
// utils/encryption.ts
import { createCipheriv, createDecipheriv, randomBytes } from 'crypto';

const ALGORITHM = 'aes-256-gcm';
const KEY = Buffer.from(process.env.ENCRYPTION_KEY!, 'hex'); // 32 bytes

export function encrypt(plaintext: string): string {
  const iv = randomBytes(12);
  const cipher = createCipheriv(ALGORITHM, KEY, iv);
  const encrypted = Buffer.concat([cipher.update(plaintext, 'utf8'), cipher.final()]);
  const tag = cipher.getAuthTag();
  // formato: iv:tag:ciphertext (todo en hex)
  return `${iv.toString('hex')}:${tag.toString('hex')}:${encrypted.toString('hex')}`;
}

export function decrypt(ciphertext: string): string {
  const [ivHex, tagHex, encryptedHex] = ciphertext.split(':');
  const decipher = createDecipheriv(ALGORITHM, KEY, Buffer.from(ivHex, 'hex'));
  decipher.setAuthTag(Buffer.from(tagHex, 'hex'));
  return decipher.update(Buffer.from(encryptedHex, 'hex')) + decipher.final('utf8');
}

// Uso: para MFA secrets, tokens de recuperación, datos PII
const encryptedMfaSecret = encrypt(mfaSecret);
await db.user.update({ where: { id }, data: { mfaSecret: encryptedMfaSecret } });
```

---

## Auditoría — Tabla de logs

```sql
-- Tabla de auditoría para cambios críticos
CREATE TABLE audit_logs (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id     UUID REFERENCES users(id) ON DELETE SET NULL,
  action      VARCHAR(100) NOT NULL,  -- 'user.created', 'password.changed'
  entity_type VARCHAR(100),           -- 'User', 'Document'
  entity_id   UUID,
  old_values  JSONB,                  -- valores anteriores
  new_values  JSONB,                  -- valores nuevos (sin campos sensibles)
  ip_address  INET,
  user_agent  TEXT,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_action ON audit_logs(action);
CREATE INDEX idx_audit_created_at ON audit_logs(created_at);
```

---

## Performance e Índices

```sql
-- ✅ Estrategia de índices
-- 1. Índice en columnas de búsqueda frecuente
CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_orders_status ON orders(status) WHERE deleted_at IS NULL;

-- 2. Índice compuesto para queries con múltiples filtros
CREATE INDEX idx_orders_user_status ON orders(user_id, status, created_at DESC);

-- 3. Índice parcial para subsets frecuentes
CREATE INDEX idx_users_active ON users(email) WHERE email_verified = TRUE AND deleted_at IS NULL;

-- ✅ EXPLAIN ANALYZE antes de agregar índices en producción
EXPLAIN ANALYZE SELECT * FROM orders WHERE user_id = 'uuid-aqui' AND status = 'pending';
```

---

## Configuración de Usuario de DB

```sql
-- ✅ Crear usuario con privilegios mínimos
CREATE USER app_user WITH PASSWORD 'password-desde-secrets-manager';

-- Solo los privilegios necesarios
GRANT CONNECT ON DATABASE myapp TO app_user;
GRANT USAGE ON SCHEMA public TO app_user;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_user;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app_user;

-- Usuario separado solo para migraciones
CREATE USER migrations_user WITH PASSWORD 'otro-password';
GRANT ALL PRIVILEGES ON DATABASE myapp TO migrations_user;
```

---

## Checklist de Base de Datos

- [ ] IDs no secuenciales (UUID/CUID)
- [ ] Passwords hasheados con argon2id (nunca almacenados en texto plano)
- [ ] Datos PII cifrados en reposo
- [ ] Soft delete en entidades críticas
- [ ] Tabla de auditoría para cambios sensibles
- [ ] Usuario de DB con privilegios mínimos
- [ ] Backups automáticos configurados y probados
- [ ] Migraciones versionadas (nunca SQL manual en producción)
- [ ] Índices en columnas de búsqueda frecuente
- [ ] Connection pooling configurado (PgBouncer o equivalente)
- [ ] Variables de conexión en `.env`, nunca hardcodeadas
