---
name: architecture
description: >
  Diseño de arquitectura escalable y decisiones técnicas de alto nivel. Activa
  esta skill al comenzar un nuevo proyecto, definir la estructura del sistema,
  elegir entre patrones (monolito vs microservicios, REST vs GraphQL, SQL vs NoSQL),
  planear la escalabilidad, o cuando cualquier decisión técnica afecte el sistema
  de forma transversal. Activa TODOS los demás agentes cuando sea una feature compleja.
---

# Architecture Skill

## Principios de arquitectura
1. **YAGNI** — No construir lo que no necesitas aún (pero dejar espacio para crecer)
2. **Separation of concerns** — Cada capa con su responsabilidad
3. **Dependency inversion** — Depender de abstracciones, no implementaciones
4. **Design for failure** — Asumir que los servicios externos van a fallar

---

## Cuándo usar qué arquitectura

### Monolito modular (recomendado para iniciar)
**Úsalo cuando:** equipo pequeño (<10 devs), MVP, producto aún no validado, presupuesto limitado.

```
Monolito modular
├── Módulo Auth
├── Módulo Users
├── Módulo Products
├── Módulo Orders
└── Módulo Notifications
    (cada módulo con su propio dominio, repositorio y servicio)
```

**Ventajas:** Simplicidad operacional, un solo deploy, transacciones atómicas, fácil debugging.
**Cuando migrar:** Cuellos de botella claros, equipos independientes, necesidad de escala diferencial.

### Microservicios
**Úsalo cuando:** Equipos grandes independientes, necesidades de escala muy diferentes por servicio, producto maduro.

**Regla:** Empieza con monolito modular → extrae servicios cuando el dolor sea real y medible.

---

## Estructura de proyecto estándar

```
proyecto/
├── .Skills/                    # Este folder de skills
├── .github/
│   └── workflows/              # CI/CD pipelines
├── apps/
│   ├── web/                    # Frontend (Next.js)
│   └── api/                    # Backend (Node.js/Python)
├── packages/
│   ├── types/                  # Tipos compartidos (TypeScript)
│   ├── utils/                  # Utilidades compartidas
│   └── ui/                     # Design system compartido (si aplica)
├── infrastructure/
│   ├── docker/
│   ├── nginx/
│   └── terraform/              # IaC (si aplica)
├── docs/
│   ├── architecture.md         # Decisiones de arquitectura (ADRs)
│   ├── api.md                  # Documentación de API
│   └── runbooks/               # Guías de operación
├── .env.example
├── docker-compose.yml
└── README.md
```

---

## Architecture Decision Records (ADRs)

Documenta cada decisión importante en `docs/architecture/`:

```markdown
# ADR-001: Base de datos relacional vs NoSQL

**Fecha:** 2025-01-15
**Estado:** Aceptado

## Contexto
Necesitamos elegir la base de datos para el sistema de gestión de pedidos.

## Decisión
Usar PostgreSQL (relacional).

## Justificación
- Los pedidos tienen relaciones claras entre entidades (users, products, orders, items)
- Necesitamos transacciones ACID para garantizar consistencia en pagos
- El equipo ya conoce SQL
- PostgreSQL soporta JSONB para datos semi-estructurados cuando sea necesario

## Consecuencias
+ Integridad referencial garantizada
+ Transacciones ACID
- Menos flexibilidad para cambios de schema frecuentes
- Escalabilidad horizontal más compleja (mitigado con read replicas)

## Alternativas consideradas
- MongoDB: descartado por falta de transacciones multi-documento en nuestra versión
- PlanetScale: considerado, pero vendor lock-in es una preocupación
```

---

## Capas de la aplicación

```
┌──────────────────────────────────────┐
│           Presentation Layer          │ ← HTTP controllers, GraphQL resolvers
├──────────────────────────────────────┤
│           Application Layer           │ ← Use cases, orchestration, DTOs
├──────────────────────────────────────┤
│             Domain Layer              │ ← Business logic, entities, rules
├──────────────────────────────────────┤
│          Infrastructure Layer         │ ← DB, external APIs, email, cache
└──────────────────────────────────────┘
```

### Regla de dependencias
Las capas externas dependen de las internas. **Nunca al revés.**
- Infrastructure implementa interfaces definidas en Domain
- Application orquesta Domain sin conocer Infrastructure
- Presentation solo conoce Application

```typescript
// ✅ Domain define la interfaz (no sabe nada de Prisma/PostgreSQL)
interface UserRepository {
  findById(id: string): Promise<User | null>;
  save(user: User): Promise<User>;
}

// ✅ Infrastructure implementa la interfaz
class PrismaUserRepository implements UserRepository {
  async findById(id: string) { return db.user.findUnique({ where: { id } }); }
  async save(user: User) { return db.user.upsert({ ... }); }
}

// ✅ Application usa la interfaz, no la implementación
class CreateUserUseCase {
  constructor(private userRepo: UserRepository) {} // inyección de dependencias
  async execute(input: CreateUserInput) { ... }
}
```

---

## Patrones de escalabilidad

### Cache estratégico
```typescript
// Patrón Cache-Aside
async function getUser(id: string): Promise<User> {
  const cached = await redis.get(`user:${id}`);
  if (cached) return JSON.parse(cached);

  const user = await db.users.findById(id);
  if (user) await redis.setex(`user:${id}`, 300, JSON.stringify(user)); // TTL 5min

  return user;
}

// Invalidar cache en actualización
async function updateUser(id: string, data: Partial<User>) {
  const updated = await db.users.update({ where: { id }, data });
  await redis.del(`user:${id}`); // invalidar
  return updated;
}
```

### Queue para operaciones asíncronas
```typescript
// ✅ No bloquear la respuesta HTTP para operaciones lentas
// Usar colas para: emails, notificaciones push, procesamiento de imágenes,
// reportes, webhooks hacia terceros

// En el endpoint
async function registerUser(req, res) {
  const user = await UserService.create(req.body);
  await emailQueue.add('welcome-email', { userId: user.id }); // asíncrono
  res.status(201).json({ id: user.id }); // responde inmediatamente
}

// Worker independiente
emailQueue.process('welcome-email', async (job) => {
  const user = await UserService.findById(job.data.userId);
  await EmailService.sendWelcome(user);
});
```

---

## Checklist de arquitectura para features nuevas

Antes de implementar, responder:

- [ ] **¿Qué problema resuelve?** — Definir el scope claramente
- [ ] **¿Qué capa lo maneja?** — Domain / Application / Infrastructure / Presentation
- [ ] **¿Qué agentes necesito?** — Activar skills relevantes
- [ ] **¿Cómo falla?** — Definir comportamiento en caso de error
- [ ] **¿Cómo se prueba?** — Unit + integration + e2e
- [ ] **¿Cómo se monitorea?** — Logs, métricas, alertas
- [ ] **¿Afecta la seguridad?** — Activar Security Agent
- [ ] **¿Requiere cambio de DB?** — Activar DB Agent primero
- [ ] **¿Necesita documentación?** — ADR si es decisión importante
