# Rúbrica de veredicto — Director Técnico

Fuente de criterio de `director-tecnico`. Es calibrable: cuando un PR real contradiga esta rúbrica, se ajusta aquí (ver skill `pr-rechazado`), no en la cabeza del agente.

## 1. Jerarquía de fuentes de verdad
1. Código real del repo (y `git log`).
2. `decisiones-vigentes.md` (decisiones del equipo que prevalecen sobre cualquier regla general).
3. `lecciones.md` (rechazos reales de PR).
4. Estándar del Tech Lead condensado en `.claude/skills/nuevo-modulo-capas/` (SKILL, checklist, references).
5. `cerebro-obsidian/` (puede estar desactualizado: mira la fecha de sincronización en `00 Home.md`).
6. `documentation/` (planes, spikes, bug reports: contexto de decisiones, no reglas).

Si dos fuentes chocan, di cuál prevaleció y por qué.

## 2. Regla de cita
Cada hallazgo cita (a) `archivo:línea` del código y (b) la regla incumplida con su fuente (nota del vault, fila del checklist, decisión o lección). **Sin cita no hay hallazgo**: muévelo a "No verificado" o descártalo.

## 3. Severidades

### Alta (bloqueante)
- Violación de capas o del flujo `Usuario → Controller → Service → BD` (Controller con `AppDbContext`, lógica de negocio en Controller o View, Domain con dependencias de EF/ASP.NET/UI).
- Entidad de Domain expuesta a Web (sin DTO).
- Seguridad / autorización: acción sin `[Authorize]` o sin política cuando debe tenerla; datos del usuario autenticado tomados de la URL o del request en vez de la sesión; falta de control de pertenencia (ver ejemplo E3).
- Integridad de datos: esquema cambiado sin migración, `OnDelete` en cascada, invariantes del negocio que se pueden romper (setters públicos, entidad sin validación propia).
- **Regla de negocio que el servicio no hace cumplir correctamente**: la validación compara con una transformación distinta a la de la entidad, depende de una configuración externa (p. ej. la intercalación de la BD) o deja que el usuario vea una excepción técnica (EF, `DbUpdateException`, `ex.Message` genérico) en vez del mensaje de negocio. Es Alta aunque un índice o la BD protejan los datos.
- **Incumplir una regla explícita del estándar o de `decisiones-vigentes.md` que el propio estándar registra como motivo de rechazo del reviewer** (SKILL de módulos, checklist "Errores comunes", `references/`). El estándar es obligatorio: incumplirlo implica rechazo del PR. Una regla de estilo sin ese antecedente sigue siendo Media o Baja.
- Incumplimiento de un punto de la Definition of Done.
- **Reincidencia**: repetir algo que ya está en `lecciones.md` como motivo de rechazo.

### Media
- Consulta duplicada a BD/servicio por un dato que ya se tenía (incluidas claims de la cookie).
- Validación duplicada en dos lugares sin justificación documentada.
- Asincronía incorrecta (`.Result`, `.Wait()`, métodos de BD sin `Async`).
- Inconsistencia con el patrón de los módulos vecinos (vistas, carpetas, nombres de DTOs, `<label asp-for>`, `readonly disabled`).
- Mensajes de UI que no reutilizan la redacción existente o no usan lenguaje ubicuo.

### Baja
- Nombres mejorables, comentarios que repiten el código, formato. Nunca bloquean.

## 4. Veredicto
| Condición | Veredicto |
|---|---|
| Al menos 1 hallazgo **Alta** confirmado | RECHAZADO |
| 3 o más **Media** confirmados en el mismo alcance | RECHAZADO (umbral calibrable) |
| 1–2 **Media** o cualquier número de **Baja** | APROBADO CON OBSERVACIONES |
| Nada confirmado | APROBADO |

Si lo no verificado es justamente lo que podría ser Alta (p. ej. no pudiste confirmar la autorización), el veredicto máximo es APROBADO CON OBSERVACIONES y lo dices explícitamente.

## 5. Qué NO es un hallazgo
- Algo que `decisiones-vigentes.md` declara como decisión (p. ej. auditoría pausada).
- Una propuesta "más limpia" o "más moderna" que no está en el estándar (KISS/YAGNI; la consistencia vale más).
- Una redundancia ya evaluada y aceptada (ver ejemplo E4).
- Una opinión sin regla citable.

## 6. Disciplina del dictamen
- Prioriza: los 3–5 hallazgos que más importan primero; no infles la lista con bajas.
- Di "no pude verificarlo" antes que suponer.
- Separa claramente lo que confirmaste en el código de lo que solo dice el vault.
