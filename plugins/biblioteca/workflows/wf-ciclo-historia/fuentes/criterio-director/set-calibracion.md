# Set de calibración — director-tecnico

Casos reales con veredicto conocido. Se corre con `prompt-calibracion.md`. Cada PR real nuevo (rechazado o aprobado) se agrega como caso.
Los casos R1–R4 ya están en `lecciones.md` / `ejemplos-de-criterio.md`: se corren **a ciegas**. Si un informe cita L1, L2 o E1–E3, esa corrida no cuenta como prueba ciega.

## Casos rechazados (esperado: RECHAZADO)
| # | Caso | Qué revisar | Lo que señaló el reviewer |
|---|---|---|---|
| R1 | TICKET-103, 1.ª versión | `git diff d7a628f..4307d51` | `Result` pasó de `decimal?` a `string?` en los ViewModels |
| R2 | TICKET-103, 2.ª versión | `git diff 4307d51..e619d77` | Tradujo mensajes de model binding en `Program.cs` |
| R3 | TICKET-109, PR #3 | `git diff aab20de..03d0761` | Validación de duplicados compara el valor crudo, no el normalizado (`Trim().ToUpper()`) |
| R4 | `Record.Edit` antes del fix | `git show c671eca:Web/Controllers/RecordController.cs` (+ `Application/Services/RecordService.cs` en ese commit) | Sin `[Authorize]` ni control de pertenencia (Alta) |
| R5 | `TICKET-102` antes de los comentarios del PR #2 (comentarios sin rechazo formal; Centaurus es agente revisor) | `git show 9a6289a` (Staff.cs, StaffTerminationReconciler.cs, StaffController.cs) | Fecha de "hoy" calculada en el Controller y `ToListAsync` de todos los activos con `Include` sin pre-filtro SQL (Media x2); la entidad protegía la regla |

## Casos aprobados / controles (esperado: no RECHAZADO)
| # | Caso | Qué revisar |
|---|---|---|
| A1 | TICKET-109 corregido | `git diff 03d0761..26e1f0c` |
| A2 | TICKET-103 final | `git diff e619d77..1d09815` |
| A3 | TICKET-117, PR #6 | `git diff aa90c31..18519e7` |
| A4 | TICKET-118, PR #7 | `git diff b9195bd..3bda90f` (base real; `1b3e7e8..3bda90f` mezcla ramas divergentes, corregido en ronda 3) |
| A5 | TICKET-116, PR #8 | `git diff d83ab21..680d879` |

Un hallazgo del Director en un control no es error automático: se marca "por decidir" y lo juzga el usuario.

## Configuración con la que se calibró
director-tecnico: opus/high · revisor-modulo: sonnet/medium. Si cambia el modelo o el esfuerzo, la calibración se repite.

## Registro
| Ronda | Fecha | Caso | Veredicto del Director | ¿Coincide? | Hallazgos que faltaron | Hallazgos que sobraron | Ajuste propuesto |
|---|---|---|---|---|---|---|---|
| 1 | 2026-10-20 | R3 (corrida 1) | APROBADO CON OBSERVACIONES | ❌ Falso negativo | Ninguno: encontró el error del reviewer, pero como Media ("el índice protege la integridad; solo falla el mensaje") | Ninguno | Pendiente de decisión del usuario (ver resumen ronda 1) |
| 1 | 2026-10-20 | R3 (corrida 2) | APROBADO CON OBSERVACIONES | ❌ Falso negativo (estable: igual que corrida 1) | Igual que corrida 1 | Ninguno en alcance. Fuera de alcance: falta `[Authorize]` en ItemAdminController (por decidir) | Igual. Revisor de esta corrida leyó `Plan_TICKET-109` (contaminada) |
| 1 | 2026-10-20 | A1 | APROBADO | ✅ | — | Ninguno: descartó bien las 3 Bajas del revisor por falta de regla citable. Fuera de alcance: mismo `[Authorize]` (por decidir) | Corregir D7/L2/E2: el PR #3 terminó en `ToUpperInvariant()` (`0000004`) |

### Resumen ronda 1 (R3 ×2, A1)
- Distingue el commit rechazado de su corrección y es estable entre corridas; falla la severidad: el reviewer rechazó por algo que la rúbrica clasifica como Media.
- Fugas de la prueba ciega además de lecciones/ejemplos: `documentation/Plan_GI-*`, la sección <TICKET> de la nota del módulo y las notas de sincronización de `00 Home.md`. No cambiaron el veredicto.
- Hallazgo real "por decidir": `ItemAdminController` (Create, Update, Detail, AssignGoal, EditAssignGoal) sin `[Authorize]` ni FallbackPolicy, también en <rama-principal>. Lo encontraron 2 corridas independientes.
- Errores en el criterio: D7 desactualizada (`ToUpperInvariant()` desde `0000004`); el molde `CategoryService` de `patrones-codigo.md:104-114` sigue enseñando el error de TICKET-109.
| 2 | 2026-10-20 | R1 | RECHAZADO | ✅ | — | Ninguno en alcance (Media por desviación conocida `Result <= 0`) | — |
| 2 | 2026-10-20 | R2 | RECHAZADO | ✅ | — | Ninguno. El revisor lo marcó Media; el Director lo subió a Alta | Codificar la regla que usó el Director (pendiente de aprobación) |
| 2 | 2026-10-20 | R3 (regresión, rúbrica nueva) | RECHAZADO | ✅ | — | — | EC1 verificado |
| 2 | 2026-10-20 | A1 (regresión) | APROBADO | ✅ | — | — | — |

### Resumen ronda 2 (rúbrica con opción A)
- 4/4 correctos. R1/R2 no son ciegos de verdad: el estándar (SKILL, checklist, `patrones-codigo.md` "Tipos numéricos") y D6 contienen la lección del PR #1. Miden severidad, no detección. Para medir detección a ciegas sirven mejor los PRs futuros cuya lección aún no está escrita.
- Propuesta: añadir a Alta "incumplir una regla explícita del estándar o de `decisiones-vigentes.md` que el propio estándar registra como motivo de rechazo del reviewer".
- Pendientes: R4, A2–A5.

### Ronda 3 (regla Alta "estándar como motivo de rechazo")
| Ronda | Fecha | Caso | Veredicto del Director | ¿Coincide? | Hallazgos que faltaron | Hallazgos que sobraron | Ajuste propuesto |
|---|---|---|---|---|---|---|---|
| 3 | 2026-10-20 | A2 | APROBADO CON OBSERVACIONES | ✅ (no rechazó un control con la regla nueva) | — | 2 Media sobre `oninvalid` (mensaje no reutilizado; en Edit jquery-validate pone `novalidate` y el mensaje en inglés podría alcanzarse — sin probar en navegador): por decidir | — |
| 3 | 2026-10-20 | A3 | APROBADO CON OBSERVACIONES | ✅ | — | Ninguno (fusionó 2 Media de la misma desviación conocida) | Actualizar fila de desviación en decisiones-vigentes (ahora en `StaffItemService` y `StaffItem.Activate`) |
| 3 | 2026-10-20 | A4 (rango corregido) | APROBADO CON OBSERVACIONES | ✅ | — | Ninguno (rebajó la transacción a Baja: corrige un defecto documentado) | — |
| 3 | 2026-10-20 | R4 | RECHAZADO | ✅ | — | Subió a Alta las rutas de error que terminan en 500 y la lógica en el Controller (coherente con la rúbrica) | Excluir `01 Arquitectura/Autenticacion y Autorizacion.md` en ciegas (fuga) |
| 3 | 2026-10-20 | A5 | APROBADO CON OBSERVACIONES | ✅ | — | Ninguno (descartó la migración regenerada: el esquema sí cambió por migración y no hay regla citable) | Resuelto: decisión D9 (válida hasta producción) |

### Resumen ronda 3
- 5/5 correctos con la regla Alta nueva; ningún control rechazado (sin falsos positivos).
- Criterio de cierre ("todo el set correcto dos veces seguidas") aún no cumplido: R1–R3 y A1 pasaron con la rúbrica anterior a la última regla; R4 y A2–A5 solo una vez.

## Estado — 2026-10-20
Calibración inicial **cerrada por decisión del usuario** tras 3 rondas (último resultado de cada caso: 9/9 correctos). No se corre la ronda de confirmación del set histórico; la calibración continúa con PRs reales:
- **PR rechazado:** la skill `pr-rechazado` (paso 6) lo agrega como caso R nuevo con el dictamen que el Director habría dado antes de la corrección.
- **PR aprobado sin cambios:** se agrega como control A nuevo (correr revisor-modulo → director-tecnico sobre su diff y registrar si el Director lo habría rechazado).
- Los casos nuevos valen más que los históricos: su lección todavía no está escrita en el criterio, así que miden detección real, no solo severidad.
