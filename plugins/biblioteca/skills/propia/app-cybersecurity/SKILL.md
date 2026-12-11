---
name: cybersecurity
description: >
  Seguridad integral para proyectos de software. Activa esta skill SIEMPRE que
  escribas código de autenticación, autorización, manejo de sesiones, inputs de
  usuario, APIs públicas, manejo de archivos, queries a DB, configuración de
  servidores, variables de entorno, o cualquier flujo que toque datos sensibles.
  Cubre OWASP Top 10, hardening, gestión de secretos y auditoría de código.
---

# Cybersecurity Skill

## Regla de oro
**Nunca confíes en input externo. Valida, sanitiza y escapa TODO.**

---

## OWASP Top 10 — Checklist obligatorio

### A01 — Broken Access Control
- [ ] Implementar RBAC/ABAC en cada endpoint
- [ ] Validar propiedad del recurso antes de cada operación (user owns resource?)
- [ ] Denegar por defecto, permitir explícitamente
- [ ] No exponer IDs secuenciales (usa UUIDs)
- [ ] Proteger rutas admin con middleware separado

```typescript
// ✅ Correcto
async function getDocument(userId: string, docId: string) {
  const doc = await db.documents.findFirst({
    where: { id: docId, ownerId: userId } // siempre filtrar por owner
  });
  if (!doc) throw new ForbiddenError();
  return doc;
}

// ❌ Incorrecto
async function getDocument(docId: string) {
  return await db.documents.findById(docId); // cualquiera puede acceder
}
```

### A02 — Cryptographic Failures
- [ ] Nunca almacenar passwords en texto plano
- [ ] Usar bcrypt (cost ≥12), argon2id, o scrypt para passwords
- [ ] TLS 1.2+ en todos los transportes
- [ ] Cifrar datos sensibles en reposo (PII, tokens, keys)
- [ ] Nunca loggear datos sensibles

```typescript
// ✅ Hashing de password
import { hash, verify } from '@node-rs/argon2';
const hashed = await hash(password, { memoryCost: 19456, timeCost: 2, parallelism: 1 });

// ✅ Cifrado de datos sensibles en DB
const encrypted = encrypt(sensitiveData, process.env.ENCRYPTION_KEY);
```

### A03 — Injection (SQL, NoSQL, Command, LDAP)
- [ ] SIEMPRE usar prepared statements o ORMs con parameterized queries
- [ ] Nunca concatenar strings para construir queries
- [ ] Validar y sanitizar antes de pasar a cualquier sistema externo
- [ ] Usar librerías de sanitización para HTML (DOMPurify, etc.)

```typescript
// ✅ Parameterized query
const user = await db.query('SELECT * FROM users WHERE email = $1', [email]);

// ❌ NUNCA esto
const user = await db.query(`SELECT * FROM users WHERE email = '${email}'`);
```

### A04 — Insecure Design
- [ ] Threat modeling antes de implementar features críticas
- [ ] Rate limiting en todos los endpoints de auth
- [ ] Límites de intentos en login (account lockout)
- [ ] Flujos de recuperación de cuenta sin revelar si el email existe

### A05 — Security Misconfiguration
- [ ] Deshabilitar features no usadas en frameworks
- [ ] Headers de seguridad HTTP (ver sección Headers)
- [ ] Error messages genéricos en producción (nunca stack traces)
- [ ] Auditar dependencias regularmente (`npm audit`, `pip-audit`)

### A06 — Vulnerable and Outdated Components
- [ ] Lockfile en control de versiones (package-lock.json, yarn.lock)
- [ ] Dependabot o Renovate habilitado
- [ ] Nunca instalar dependencias de fuentes no confiables
- [ ] Revisar licencias de dependencias

### A07 — Authentication Failures
- [ ] MFA disponible y recomendado para usuarios
- [ ] Tokens JWT con expiración corta (access: 15min, refresh: 7d)
- [ ] Invalidar tokens en logout (blacklist o rotación)
- [ ] Proteger contra timing attacks en comparación de tokens

```typescript
// ✅ Comparación segura de tokens (timing-safe)
import { timingSafeEqual } from 'crypto';
const valid = timingSafeEqual(Buffer.from(token), Buffer.from(expectedToken));
```

### A08 — Software and Data Integrity Failures
- [ ] Verificar integridad de assets descargados (checksums)
- [ ] Firmar releases/builds en CI/CD
- [ ] Validar webhooks con HMAC signature
- [ ] Deshabilitar deserialización de datos no confiables

```typescript
// ✅ Verificar webhook de GitHub/Stripe
function verifyWebhook(payload: Buffer, signature: string, secret: string): boolean {
  const hmac = createHmac('sha256', secret).update(payload).digest('hex');
  const expected = `sha256=${hmac}`;
  return timingSafeEqual(Buffer.from(signature), Buffer.from(expected));
}
```

### A09 — Security Logging and Monitoring Failures
- [ ] Loggear eventos de seguridad: login, logout, fallos, cambios de permisos
- [ ] Incluir: timestamp, userId, IP, acción, resultado
- [ ] Nunca loggear passwords, tokens, o datos PII en logs
- [ ] Alertas para patrones anómalos (brute force, scraping)

```typescript
// ✅ Structured security log
logger.info('auth.login.failed', {
  email: maskEmail(email), // nunca el email completo
  ip: req.ip,
  userAgent: req.headers['user-agent'],
  timestamp: new Date().toISOString(),
  reason: 'invalid_password'
});
```

### A10 — SSRF (Server-Side Request Forgery)
- [ ] Validar y sanitizar URLs antes de hacer fetch desde el servidor
- [ ] Whitelist de dominios permitidos para requests externos
- [ ] Bloquear IPs privadas/locales (169.254.x.x, 10.x.x.x, 127.x.x.x)

---

## Headers de Seguridad HTTP (obligatorios)

```typescript
// Express / Next.js middleware
app.use((req, res, next) => {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('X-Frame-Options', 'DENY');
  res.setHeader('X-XSS-Protection', '1; mode=block');
  res.setHeader('Referrer-Policy', 'strict-origin-when-cross-origin');
  res.setHeader('Permissions-Policy', 'camera=(), microphone=(), geolocation=()');
  res.setHeader('Strict-Transport-Security', 'max-age=63072000; includeSubDomains; preload');
  res.setHeader('Content-Security-Policy', buildCSP()); // ver sección Frontend
  next();
});
```

---

## Gestión de Secretos

```
# ✅ Variables de entorno — estructura recomendada
DATABASE_URL=                # Nunca hardcodear
JWT_SECRET=                  # Mínimo 256 bits de entropía
ENCRYPTION_KEY=              # Para cifrado de datos en reposo
WEBHOOK_SECRET=              # Para verificar webhooks

# ❌ NUNCA en el código fuente
const JWT_SECRET = "mi-secreto-super-seguro-123";
```

- Usar `.env.example` con valores vacíos en el repo
- `.env` en `.gitignore` SIEMPRE
- En producción: HashiCorp Vault, AWS Secrets Manager, o equivalente
- Rotar secretos periódicamente y tras cualquier exposición accidental

---

## Checklist pre-deploy

- [ ] `npm audit` / `pip-audit` sin vulnerabilidades críticas o altas
- [ ] Variables de entorno sensibles configuradas fuera del código
- [ ] Headers de seguridad HTTP verificados (https://securityheaders.com)
- [ ] Rate limiting activo en auth endpoints
- [ ] Logs de seguridad funcionando y enviando a sistema centralizado
- [ ] Error handling no expone stack traces en producción
- [ ] HTTPS forzado, no HTTP
- [ ] CORS configurado con whitelist explícita (no `*`)
