# Lecciones de PR rechazados

Registro de cada rechazo o comentario de revisión real. Lo alimenta la skill `pr-rechazado`; lo leen `revisor-modulo` y `director-tecnico`. Repetir una lección registrada es hallazgo **Alta** (reincidencia).

Plantilla:
```
## L<n> — <PR #> / <<TICKET>> — <fecha>
- Comentario del reviewer (literal):
- Causa raíz:
- Corrección aceptada (commit):
- Regla general aprendida:
- ¿El Director lo había aprobado? (sí = falso negativo → qué se ajustó en la rúbrica):
- Archivos de criterio actualizados:
```

## L1 — PR #1 / TICKET-103 — 2026-10
- Comentario del reviewer: rechazó el `string` en el ViewModel para un campo numérico y la traducción de mensajes de model binding en `Program.cs`.
- Causa raíz: se cambió el tipo para controlar un mensaje de error.
- Corrección aceptada: `000000a`, `000000b`.
- Regla general aprendida: el tipo del ViewModel refleja el dato real; no hay lógica de presentación global en `Program.cs`.
- ¿El Director lo había aprobado?: no existía el Director.
- Archivos de criterio actualizados: `decisiones-vigentes.md` D6, `ejemplos-de-criterio.md` E1.

## L2 — PR #3 / TICKET-109 — 2026-10-06
- Comentario del reviewer (literal): "En la entidad Item se usa `.ToUpper()`, por lo que en esta línea un ItemName en minúsculas no será igual al de la base de datos ya normalizado." / "Modificar la validación, ya que en base de datos se normaliza los nombres usando Trim y ToUpper en la entidad."
- Causa raíz: el servicio comparaba el valor crudo del request contra el valor normalizado de la entidad.
- Corrección aceptada: `0000005` (comparar contra el valor normalizado) + `0000004` (`ToUpperInvariant()` en entidad y servicio).
- Regla general aprendida: toda comparación previa usa la misma transformación que la entidad.
- ¿El Director lo había aprobado?: no existía el Director.
- Archivos de criterio actualizados: `decisiones-vigentes.md` D7, `ejemplos-de-criterio.md` E2.

## L3 — PR #2 / TICKET-102 — 2026-10-23
- Comentario del reviewer (literal): "Encapsular la obtención de la fecha en el Servicio (`TimeProvider`)" — "el servicio debería ser autosuficiente para resolver la fecha actual por defecto". / "Pre-filtrado en base de datos para optimizar la consulta LINQ" — "implica que EF Core descargue y rastree en el Change Tracker a todos los empleados activos". / el controller "propagando el token de cancelación de la petición HTTP".
- Causa raíz: el caso de uso recibía "hoy" del controller (acoplaba cada punto de entrada, incluido el futuro `BackgroundService`) y filtraba en memoria algo que SQL resuelve; el vecino `StaffService` ya usaba `EmploymentPeriods.Any(...)` en la consulta.
- Corrección aceptada: sin commit todavía (cambios sin commitear sobre `000000c`): `TimeProvider.System` registrado en `Program.cs`, sobrecargas `ReconcileAsync(ct)` y `ReconcileAsync(DateOnly, ct)`, pre-filtro `IsActive && EmploymentPeriods.Any(TerminationDate <= asOfDate)`, token propagado.
- Regla general aprendida: (1) el servicio resuelve "hoy" con el `TimeProvider` inyectado y conserva una sobrecarga con fecha explícita; el controller no calcula fechas de negocio. (2) Antes de `ToListAsync` (sobre todo con `Include` de colecciones) se aplica en SQL todo filtro que SQL pueda resolver; el filtro debe traer al menos todos los casos que la entidad acepta, la entidad sigue decidiendo, y se prueba un caso límite (reingreso con periodo abierto). (3) Si el servicio acepta `CancellationToken`, la acción lo recibe y lo pasa.
- ¿El Director lo había aprobado? Sí (APROBADO CON OBSERVACIONES; marcó la fecha en el controller como Baja y no señaló el pre-filtro): falso negativo de detección y severidad subestimada, ver EC2. Sin cambio de veredicto.
- Archivos de criterio actualizados: `lecciones.md` L3, `set-calibracion.md` R5, `errores-calibracion.md` EC2, `checklist.md` (fila nueva). Pendiente de aprobación del usuario: D11 en `decisiones-vigentes.md` y ajuste de rúbrica.
