# Ejemplos de criterio (casos reales del repo)

Casos ya juzgados por el reviewer del equipo o analizados en el repo. Úsalos como referencia de **severidad y veredicto**, no como lista cerrada de reglas.

## E1 — Campo numérico convertido a `string` (PR #1, TICKET-103) → RECHAZADO
- **Qué pasó:** para personalizar el error de texto no numérico, `Result` se cambió a `string` en el ViewModel con `[RegularExpression]` + `decimal.TryParse` en el controller; después se intentó traducir los mensajes de model binding en `Program.cs`.
- **Por qué se rechazó:** el tipo debe reflejar que el dato es numérico (todos los indicadores se miden igual); duplicaba validación (regex + parseo); y `Program.cs` no es lugar para lógica de presentación global.
- **Corrección aceptada:** `decimal?` + `[Required]`/`[Display]` con lenguaje ubicuo y `type="number" step="any"` en la vista (commits `000000a`, `000000b`).
- **Severidad:** Alta (el reviewer bloqueó el PR). Regla: `references/patrones-codigo.md` "Tipos numéricos"; decisión D6.

## E2 — Validación de duplicados contra el valor crudo (PR #3, TICKET-109) → RECHAZADO
- **Qué pasó:** `ItemService` solo hacía `Trim()` y comparaba `k.ItemName == request.ItemName`, pero `Item.SetItemName` guarda `Trim().ToUpper()`. Con `VENTAS MENSUALES` en BD y `ventas mensuales` capturado, la validación no veía el duplicado y el índice único lanzaba un `DbUpdateException` con mensaje genérico de EF.
- **Por qué se rechazó:** la validación del servicio no usa la misma normalización que la entidad; el código no debe depender de la intercalación de SQL Server.
- **Corrección aceptada:** normalizar igual que la entidad antes de comparar (commit `0000005`) y unificar ambos en `ToUpperInvariant()` (commit `0000004`). Decisión D7.
- **Severidad:** Alta (regla de negocio que el servicio no hace cumplir; ver rúbrica §3).
- **Lección general:** cuando la entidad transforma un dato (normaliza, redondea, recorta), toda comparación previa en el servicio debe aplicar la misma transformación.

## E3 — `RecordController.Edit` sin control de pertenencia → Alta
- **Qué pasó:** sin `[Authorize]` y sin validar que el `recordId` de la URL perteneciera al Staff autenticado; cualquier usuario podía ver y editar resultados e historial ajenos.
- **Regla:** "los datos del usuario autenticado salen siempre de la sesión, nunca de un id en la URL" (skill de módulos, paso 6).
- **Veredicto esperado:** RECHAZADO aunque todo lo demás cumpla. Fuente: `documentation/bug-report-record-edit-autorizacion.md`.

## E4 — Redundancia defendible (TICKET-111) → NO es hallazgo
- `SupervisorDashboardService.RequestCorrectionAsync` y `RecordHistoryEvent.SetComment` validan ambos el comentario no vacío para `CorrectionRequested`. Se evaluó como redundancia defendible (la entidad protege su invariante; el servicio da un mensaje claro antes).
- **Criterio:** una validación en la entidad + en el servicio no es "duplicación" si la entidad protege un invariante y el análisis ya la aceptó. Fuente: `documentation/reporte-general-bugs-TICKET-111.md`.

## E5 — Consulta duplicada por un dato ya disponible → Media
- Pedir a otro servicio el `UserName`/`Email` cuando el objeto ya obtenido en la acción lo trae, o consultar el rol en BD cuando ya está en la claim (`User.FindFirstValue(ClaimTypes.Role)`).
- Es de lo primero que señala el reviewer del equipo. Fuente: `references/checklist.md`.

## E6 — Patrón DDD a imitar (TICKET-117, TICKET-116) → referencia positiva
- TICKET-117 encapsuló la activación de `StaffItem` en la entidad con `Activate()`; TICKET-116 refactorizó `Staff` como Aggregate Root (PRs #70 y #71).
- **Criterio:** el comportamiento se expresa como métodos de la entidad, no como asignación de propiedades desde el servicio. Si un cambio nuevo hace lo contrario sobre estas entidades, es retroceso (Alta si rompe un invariante, Media si solo es inconsistencia).
