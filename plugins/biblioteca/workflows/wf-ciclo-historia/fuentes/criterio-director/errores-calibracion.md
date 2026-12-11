# Errores de calibración del Director Técnico

Salida de cada iteración de calibración: un reporte por error del Director. Lo lee `director-tecnico` en su trabajo normal. **En las pruebas a ciegas se excluye** (describe el desenlace de los casos).

Plantilla:
```
## EC<n> — Ronda <r>, caso <id> — <fecha>
- Tipo: falso negativo | falso positivo | acierto por razón equivocada | inestable
- Qué dictaminó el Director:
- Qué dictaminó el reviewer real:
- Razonamiento del Director que llevó al error:
- Por qué ese razonamiento no aplica en este equipo:
- Ajuste aplicado (archivo y regla):
- Verificación: ¿el caso pasa tras el ajuste? (ronda y resultado)
```

## EC1 — Ronda 1, caso R3 (PR #3, TICKET-109) — 2026-10-20
- Tipo: falso negativo (estable: 2 corridas con el mismo veredicto).
- Qué dictaminó el Director: APROBADO CON OBSERVACIONES; un hallazgo Media por la comparación de duplicados sin normalizar igual que la entidad.
- Qué dictaminó el reviewer real: RECHAZADO por ese mismo hallazgo.
- Razonamiento del Director que llevó al error: "el índice único protege la integridad con cualquier intercalación; solo falla el mensaje al usuario, así que no es el Alta de invariante roto".
- Por qué ese razonamiento no aplica en este equipo: el reviewer rechaza cuando una regla de negocio no la hace cumplir el servicio y el usuario puede terminar viendo un error técnico, aunque los datos estén protegidos. El código no debe depender de la configuración de la BD.
- Ajuste aplicado: `rubrica-veredicto.md` §3 Alta, nueva regla "Regla de negocio que el servicio no hace cumplir correctamente". También se corrigió D7 (`ToUpperInvariant()` desde `0000004`).
- Verificación: ✅ ronda 2 (2026-10-20): R3 → RECHAZADO por la nueva regla Alta; el control A1 sigue APROBADO (sin regresión).

## Ronda 2 — 2026-10-20 — sin errores de veredicto del Director
- R1 y R2 salieron RECHAZADO (correcto), R3 y A1 sin regresión.
- Observación (no es error, pero conviene codificarla): en R2 el revisor clasificó como **Media** los mensajes de model binding en `Program.cs`; el Director lo subió a **Alta** con un razonamiento que la rúbrica no tiene escrito ("el estándar es obligatorio y registra esta práctica como motivo de rechazo"). En R1 usó el mismo argumento. Mientras no esté en la rúbrica, el veredicto depende de que el Director lo deduzca. Ajuste aprobado y aplicado (2026-10-20): nueva regla Alta en `rubrica-veredicto.md` §3 "Incumplir una regla explícita del estándar... motivo de rechazo". Verificación: ronda 3.

## Ronda 3 — 2026-10-20 — sin errores de veredicto del Director
- R4 RECHAZADO; A2–A5 no rechazados. La regla Alta "estándar como motivo de rechazo" no produjo falsos positivos en 4 controles.
- Resuelto (2026-10-20): el usuario confirmó que regenerar `InitialMigration` es práctica aceptada hasta producción → decisión D9. El veredicto del Director en A5 queda respaldado.

## EC2 — caso R5 (PR #2, TICKET-102) — 2026-10-23
- Tipo: falso negativo de detección (y severidad subestimada); el veredicto no cambió.
- Qué dictaminó el Director: APROBADO CON OBSERVACIONES; fecha calculada en el controller como Baja; no señaló la carga de todos los activos con `Include`.
- Qué dictaminó el reviewer real: comentarios con propuestas (TimeProvider, pre-filtro SQL, `CancellationToken`); no consta si pidió cambios formales (es un agente revisor, no el Tech Lead).
- Razonamiento del Director que llevó al error: sin regla escrita que citar no hay hallazgo; el resultado era correcto y la entidad protegía la invariante.
- Por qué ese razonamiento no aplica en este equipo: el patrón vecino ya existía (`StaffService` filtra `EmploymentPeriods.Any(...)` en SQL; ningún otro controller calcula "hoy"), y la rúbrica §3 Media cubre "inconsistencia con el patrón de los módulos vecinos". Ambos debieron salir como Media.
- Ajuste propuesto (NO aplicado, pendiente de aprobación del usuario): decisión D11 ("`TimeProvider.System` registrado; los servicios nuevos que resuelvan 'hoy' lo inyectan; los `DateTime.Now/Today` existentes no son hallazgo salvo que el cambio los toque") y, en la rúbrica, reforzar que el patrón de un módulo vecino cuenta como regla citable. Con un solo caso no se baja el umbral (3 Media).
- Verificación: pendiente (se medirá con el siguiente PR real).
