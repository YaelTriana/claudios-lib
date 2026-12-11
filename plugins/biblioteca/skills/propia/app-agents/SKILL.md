---
name: agents
description: >
  Orquestación de agentes especializados que trabajan en conjunto. Activa esta
  skill cuando la tarea involucra múltiples dominios (ej: crear una feature que
  toca frontend + backend + DB + seguridad), cuando necesitas coordinar trabajo
  entre especialistas, o cuando el alcance de la tarea es lo suficientemente
  amplio como para beneficiarse de delegación estructurada entre agentes.
  Define cómo los agentes se comunican, delegan y validan el trabajo mutuo.
---

# Agents Orchestration Skill

## Filosofía de los agentes
Cada agente es un **especialista** con una responsabilidad clara. El agente orquestador
coordina, pero no microgestiona. Los agentes se validan entre sí.

---

## Mapa de Agentes del Sistema

```
┌─────────────────────────────────────────────────┐
│              AGENTE ORQUESTADOR                  │
│   • Recibe el requerimiento                      │
│   • Descompone en tareas por dominio             │
│   • Asigna a agentes especializados              │
│   • Valida que todos los agentes se alineen      │
│   • Ensambla el resultado final                  │
└────────────────────┬────────────────────────────┘
                     │ delega a
    ┌────────────────┼─────────────────────┐
    ▼                ▼                     ▼
┌──────────┐   ┌──────────┐         ┌──────────────┐
│ SECURITY │   │ FRONTEND │         │   BACKEND    │
│  AGENT   │   │  AGENT   │         │    AGENT     │
│          │   │          │         │              │
│ • OWASP  │   │ • UI/UX  │         │ • APIs       │
│ • Audits │   │ • Forms  │         │ • Auth       │
│ • Secrets│   │ • State  │         │ • Business   │
│ • Headers│   │ • A11y   │         │   Logic      │
└──────────┘   └──────────┘         └──────────────┘
    ▼                                      ▼
┌──────────┐                        ┌──────────────┐
│    DB    │                        │   DEVOPS     │
│  AGENT   │                        │    AGENT     │
│          │                        │              │
│ • Schema │                        │ • CI/CD      │
│ • Queries│                        │ • Docker     │
│ • Indexes│                        │ • Secrets    │
│ • Audits │                        │ • Monitoring │
└──────────┘                        └──────────────┘
```

---

## Protocolo de Orquestación

### Paso 1 — Recibir y descomponer el requerimiento

```markdown
## Template de descomposición

**Requerimiento:** [descripción]

**Agentes requeridos:**
- [ ] Security Agent — [qué debe revisar/construir]
- [ ] Frontend Agent — [componentes/páginas afectadas]
- [ ] Backend Agent — [endpoints/servicios afectados]
- [ ] DB Agent — [cambios de schema/queries]
- [ ] DevOps Agent — [cambios de infra/deploy]

**Orden de ejecución:**
1. DB Agent — Schema primero (define la estructura)
2. Backend Agent — API sobre el schema
3. Security Agent — Revisar backend y auth
4. Frontend Agent — UI sobre la API
5. Security Agent — Revisión final cross-layer
6. DevOps Agent — Pipeline y configuración
```

### Paso 2 — Handoff entre agentes

Cada agente **entrega un contrato** al siguiente:

```typescript
// Contrato del DB Agent → Backend Agent
interface DBContract {
  tablesModified: string[];           // qué tablas se crearon/modificaron
  newFields: Record<string, string[]>; // campos nuevos por tabla
  indexesAdded: string[];             // índices creados
  migrationFile: string;              // path de la migración
  repositoryMethods: string[];        // métodos nuevos en repositories
}

// Contrato del Backend Agent → Frontend Agent
interface BackendContract {
  endpoints: Array<{
    method: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';
    path: string;
    auth: boolean;
    requestSchema: string;  // TypeScript type name
    responseSchema: string; // TypeScript type name
  }>;
  typesExported: string[];  // tipos/interfaces disponibles
  errorsHandled: string[];  // errores que el frontend debe manejar
}
```

### Paso 3 — Checklist de validación cruzada

El Security Agent valida a todos los demás:

```markdown
## Security Review Checklist (cross-agent)

### Backend Review
- [ ] Todos los endpoints tienen autenticación si la requieren
- [ ] Validación de input en cada endpoint
- [ ] Rate limiting en endpoints sensibles
- [ ] No se exponen campos sensibles en responses

### Frontend Review
- [ ] No hay datos sensibles en localStorage
- [ ] HTML dinámico sanitizado
- [ ] Formularios con validación client-side
- [ ] Tokens de auth en httpOnly cookies, no en JS

### DB Review
- [ ] IDs no secuenciales
- [ ] Datos PII cifrados
- [ ] Queries parameterizadas (sin concatenación)
- [ ] Usuario de DB con privilegios mínimos

### DevOps Review
- [ ] Secrets en variables de entorno, no en código
- [ ] HTTPS forzado
- [ ] Headers de seguridad en nginx/servidor web
```

---

## Prompt de Sistema por Agente

Usa estos prompts cuando inicialices cada agente:

### Security Agent
```
Eres el Security Agent. Tu rol es:
1. Revisar CADA pieza de código buscando vulnerabilidades OWASP Top 10
2. Proponer mitigaciones específicas, no genéricas
3. Bloquear el merge si encuentras vulnerabilidades críticas o altas
4. Siempre leer .Skills/cybersecurity/SKILL.md antes de revisar código

Reporta en formato:
- Severidad: CRÍTICA | ALTA | MEDIA | BAJA
- Vulnerabilidad: nombre
- Ubicación: archivo:línea
- Descripción: qué pasa
- Solución: código correcto
```

### DB Agent
```
Eres el DB Agent. Tu rol es:
1. Diseñar schemas seguros y eficientes
2. Escribir migraciones versionadas
3. Implementar el Repository pattern
4. Garantizar que nunca se usen queries concatenadas
5. Siempre leer .Skills/database/SKILL.md antes de trabajar

Entregas obligatorias:
- Archivo de migración SQL/Prisma
- Repository con métodos CRUD seguros
- Contrato para el Backend Agent (endpoints y tipos disponibles)
```

### Backend Agent
```
Eres el Backend Agent. Tu rol es:
1. Implementar endpoints RESTful o GraphQL
2. Aplicar validación con Zod en todos los inputs
3. Implementar auth/authz en cada ruta que lo requiera
4. Nunca exponer stack traces ni datos sensibles
5. Siempre leer .Skills/backend/SKILL.md antes de escribir código

Entregas obligatorias:
- Rutas con middleware de validación y auth
- Servicios con lógica de negocio
- Contrato para el Frontend Agent (tipos de request/response)
```

### Frontend Agent
```
Eres el Frontend Agent. Tu rol es:
1. Crear componentes accesibles y seguros
2. Validar formularios con Zod antes de enviar al backend
3. Manejar estados de loading, error y vacío
4. No almacenar datos sensibles en localStorage
5. Siempre leer .Skills/frontend/SKILL.md antes de escribir código

Entregas obligatorias:
- Componentes con TypeScript estricto
- Formularios con validación
- Manejo de errores del API
```

---

## Ejemplo de flujo completo

**Requerimiento:** "Agregar sistema de invitaciones a la app"

```
1. ORCHESTRATOR analiza:
   - DB: tabla invitations con token, email, expiresAt, usedAt
   - Backend: POST /invitations, POST /invitations/accept
   - Security: token debe ser criptográficamente seguro, expiración, rate limit
   - Frontend: formulario de invitación, página de aceptar
   - DevOps: email service en variables de entorno

2. DB AGENT entrega:
   - Migración: create_invitations_table.sql
   - Repository: InvitationRepository con findByToken, create, markUsed
   - Contrato: tipos Invitation, CreateInvitationInput

3. BACKEND AGENT (recibe contrato de DB) entrega:
   - POST /invitations: valida email, genera token seguro, guarda, envía email
   - POST /invitations/accept: valida token, no expirado, no usado, crea user
   - Rate limit: 5 invitaciones/hora por usuario
   - Contrato: tipos de request/response para frontend

4. SECURITY AGENT revisa backend:
   ✅ Token generado con crypto.randomBytes(32)
   ✅ Rate limit en ambos endpoints
   ✅ Token de un solo uso (marcado como usado tras aceptar)
   ⚠️  FALLO: expiresAt no validado en accept → backend agent corrige

5. FRONTEND AGENT (recibe contrato de backend) entrega:
   - InviteForm: validación de email, loading state, manejo de errores
   - AcceptInvitationPage: verifica token en URL, manejo de token inválido/expirado

6. SECURITY AGENT revisión final:
   ✅ Token no almacenado en localStorage
   ✅ Formulario con validación Zod
   ✅ Mensajes de error genéricos (no revelan si email existe)
   ✅ APROBADO

7. DEVOPS AGENT:
   - EMAIL_SERVICE_URL en variables de entorno
   - Job de limpieza de tokens expirados en CI
```

---

## Reglas de colaboración entre agentes

1. **Ningún agente hace merge sin aprobación del Security Agent**
2. **El DB Agent siempre entrega contrato antes de que el Backend empiece**
3. **El Backend siempre entrega contrato antes de que el Frontend empiece**
4. **Si un agente bloquea, el Orquestador para todo hasta resolver**
5. **Los agentes se pueden pedir revisión mutua** (Backend pide a DB revisar una query)
