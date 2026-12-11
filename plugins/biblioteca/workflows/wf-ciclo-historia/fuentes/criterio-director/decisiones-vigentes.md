# Decisiones vigentes del equipo

Decisiones que prevalecen sobre reglas generales y **no se reportan como falla**. Cada una con su origen. Si una decisión cambia, se actualiza aquí con la fecha (no se borra el historial: se marca como "Revertida el ...").

| # | Decisión | Origen | Efecto en la revisión |
|---|---|---|---|
| D1 | La auditoría (`LogAudit`) está **pausada**. | Decisión del equipo; skill `nuevo-modulo-capas` paso 8; nota [[Auditoria]] | No reportar su ausencia; mencionarla en una línea como pendiente. Implementarla sin que se pida sí es hallazgo (inconsistencia). |
| D2 | La rama base es `<rama-principal>`; no existe `<rama-integración>`. **Excepción:** las actividades de una feature de integración (`feature/<nombre>`) salen de esa feature y su PR tiene base `feature/<nombre>`; la feature va a `<rama-principal>` cuando todas están completas. | Skill `nuevo-modulo-capas` paso 10; `git-carpeta-sincronizada` (sección feature, añadida 2026-10-20 por el usuario) | Es hallazgo un PR con base `<rama-integración>`, o con base `<rama-principal>` cuando la actividad pertenece a una feature. No es hallazgo un PR de actividad con base `feature/<nombre>`. |
| D3 | `.claude/`, `CLAUDE.md`, `cerebro-obsidian/` y documentos de sesión no van en los commits del código. | `git-carpeta-sincronizada`, regla 3 | Si aparecen en el diff del PR, es hallazgo Alta. |
| D4 | TICKET-115 se dejó fuera a propósito de la sincronización del vault. | `cerebro-obsidian/00 Home.md` (verificación 2026-09-24) | No tratar su ausencia en el vault como error. |
| D5 | La expulsión inmediata de sesión y el aviso en Login de TICKET-101 se **revirtieron**. | Commit `0000001`; `references/cuentas-y-autenticacion.md` | No exigir esa expulsión aunque alguna nota vieja la describa. |
| D6 | Campos numéricos del ViewModel se quedan numéricos (`decimal?`/`int`); no se traducen mensajes de model binding en `Program.cs`; el texto no numérico se evita con `type="number" step="any"`. | PR #1 (TICKET-103) | Que una petición manipulada muestre el mensaje por defecto en inglés es un límite **aceptado**, no un hallazgo. |
| D7 | La validación de unicidad en el servicio usa **exactamente la misma transformación que la entidad**. Hoy es `Trim().ToUpperInvariant()` en `Item` y `AreaService` (commit `0000004`, dentro del PR #3); la normalización puede repetirse en el servicio (variable local, sin mutar el DTO) o compararse contra la propiedad de la entidad ya construida. | Plan TICKET-109 / PR #3 (`0000005` + `0000004`). Corregida el 2026-10-20: antes decía "no `ToUpperInvariant()`", lo que contradecía el código | No exigir un método de normalización expuesto en la entidad. Sí es hallazgo que servicio y entidad usen transformaciones distintas. |
| D8 | Es un MVP: SOLID con criterio y KISS/YAGNI. | Skill `nuevo-modulo-capas` | No pedir capas, patrones o interfaces "por si acaso". |
| D9 | **Mientras el sistema no esté en producción**, el equipo puede reestructurar la BD libremente: regenerar `InitialMigration` (borrar las migraciones previas y consolidarlas en una sola) y recrear las bases de datos. | Confirmado por el usuario el 2026-10-20; práctica ya usada en `0000006`, `0000007` y `0000008` (TICKET-116) | No es hallazgo regenerar migraciones ni exigir migraciones incrementales. Sí lo es que el modelo, la migración y el snapshot no coincidan. **Caduca al salir a producción**: desde entonces todo cambio de esquema va como migración incremental y reescribir el historial pasa a ser Alta (integridad de datos). |
| D10 | Las pruebas que escribe `probador-pruebas` (`Domain.Tests/`, `Application.Tests/`) y el cambio en `<proyecto>.slnx` que las referencia son **personales y locales**: no van al commit ni al PR. | Indicación del usuario, 2026-10-22 (TICKET-112); corrige la recomendación del Director de commitearlas | No recomendar commitearlas. No es hallazgo que no estén en el diff ni que `Application.Tests` falte en el `.slnx` del PR. Sí lo es que un `.slnx` en el PR apunte a un proyecto que no está en el repo. |

## Desviaciones conocidas (no son decisiones)
Están documentadas pero nadie las aprobó como regla. Repórtalas como observación (Media) solo si el cambio revisado las toca, y sugiere confirmarlas con el equipo.

| Desviación | Dónde está documentada |
|---|---|
| `Record.SetResult` ya no valida `Result >= 0` (commit `0000009`); la captura acepta cero o negativos. | `cerebro-obsidian/02 Entidades/Record.md` |
| La regla "la meta es obligatoria y mayor a cero" está duplicada en `ItemService.AssignGoalAsync` / `UpdateGoalAsync` y `StaffItem.SetGoal` no la protege. | `documentation/Claude outputs/Spike_Reglas_Negocio*.md` (D6/R2) |
