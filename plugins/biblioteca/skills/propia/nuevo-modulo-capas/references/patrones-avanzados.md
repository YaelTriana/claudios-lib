# Patrones más allá del catálogo simple — <proyecto>

Referencia de `nuevo-modulo-capas`. Léela si el caso no es un CRUD de catálogo: excepciones, servicios que dependen de otros servicios, cálculos sin BD, enums inferidos, tipos internos, o si vas a tocar `StaffItemService`, `RecordDto` o `Period`.

## Patrones más allá del catálogo simple (agregados tras auditar TICKET-105/TICKET-106, TICKET-107/179 y TICKET-108)

La sección de "Referencia" más abajo usa un catálogo simple (`Category`) como molde porque cubre la mayoría de los casos. Pero el repo ya tiene módulos más complejos (captura de resultados, reportes por usuario) con patrones legítimos que ese molde no muestra. No los inventes desde cero si el caso los necesita — ya están probados en el repo:

### Qué excepción lanzar, según el caso
El repo distingue tres situaciones distintas, no usa `InvalidOperationException` para todo:
- **`KeyNotFoundException`** — cuando el id que te pasaron no corresponde a nada (ej. `RecordService.CreateRecordAsync`: si el `StaffItemId` recibido no existe, `throw new KeyNotFoundException("El indicador asignado no existe.")`).
- **`InvalidOperationException`** — cuando el dato existe pero la operación viola una regla de negocio (falta una meta asignada, ya existe un registro para ese periodo, etc.).
- **Excepción propia** (ver `Application/Services/AccountValidationException.cs`) — cuando un flujo necesita mostrar **varios** mensajes de validación a la vez (ej. varias reglas de política de contraseña incumplidas simultáneamente), algo que una sola `InvalidOperationException` con un solo mensaje no puede expresar bien. Sigue este molde si te topas con un caso similar: una lista `IReadOnlyList<string> Errors`, constructor que acepta un mensaje o una colección.

### Un servicio puede depender de otro servicio de Application, no solo de `AppDbContext`
No todo servicio es un wrapper directo de `AppDbContext`. Dos patrones reales:
- **Orquestar una regla que cruza módulos**: `StaffService` (cambio de puesto de un colaborador, TICKET-108) inyecta `IItemService` por constructor y, tras guardar el cambio, llama a `DeactivateItemsByPositionAsync(...)` y `AssignItemToEmployeeAsync(...)` para mantener consistentes los KPIs asignados. Un servicio puede depender de la interfaz de otro servicio igual que dependería de `AppDbContext`.
- **Lógica de cálculo sin tocar la BD**: `IReportingPeriodCalculator`/`ReportingPeriodCalculator` es un servicio sin `AppDbContext` — solo lógica pura (convertir nombre de mes a número, saber si un periodo contiene un mes, saber si la captura está disponible). `StaffItemService` lo inyecta junto con `AppDbContext`. Si el caso que estás resolviendo es lógica de cálculo reutilizable sin acceso a datos, no la metas a la fuerza dentro de un servicio CRUD — considera un servicio aparte como este.

### Un valor de enum puede ser calculado, no persistido
`RecordStatus.Pending` no se guarda nunca en la tabla `Record` — se infiere cuando NO existe una fila para ese `StaffItemId`/`PeriodId`/`Year`: `RecordStatus domainStatus = result?.Status ?? RecordStatus.Pending;` (ver `StaffItemService.GetIndicatorsAsync`). Si agregas un estatus nuevo, decide explícitamente si se persiste o se infiere por ausencia de registro — ambos son patrones válidos en este repo, pero hay que saber cuál aplica antes de escribir la migración.

### DTO público (UseCases) vs. tipo interno de cálculo (privado, dentro del servicio)
Los DTOs de `Application/UseCases/<Modulo>/` son el contrato que cruza hacia `Web` — esos si van ahí siempre. Pero un tipo que solo existe para ordenar datos DENTRO del propio método de un servicio, y que nunca sale de ahí, no necesita ir a `UseCases/`: `StaffItemService` define `private sealed record ApplicableItem(...)` al final de la clase, solo para uso interno. Si el tipo nunca cruza el límite Application→Web, puede quedarse como un record privado junto al servicio.

### Dos inconsistencias reales detectadas al auditar — no las repliques
- Cuatro servicios están físicamente dentro del proyecto `Application` pero declaran `namespace Infrastructure.Services`: `StaffItemService`, `AdminDashboardService`, `StaffDashboardService` y `SupervisorDashboardService` (detectado con `scripts/revisar_modulo.py`, 2026-09-24). Parece un descuido, no un patrón a seguir: un servicio nuevo va en `namespace Application.Services`. Si tocas uno de estos archivos, coméntaselo al usuario en vez de asumir que es intencional.
- Existen DOS clases `RecordDto` distintas en namespaces distintos: `Application.UseCases.Records.RecordDto` y `Application.UseCases.Items.RecordDto`. Si necesitas ese DTO, confirma cuál de los dos namespaces es el correcto para tu caso antes de importar — el nombre solo no basta para distinguirlos.

### Entidades del repo que no siguen el patrón de encapsulación estándar
`Domain/Period.cs` tiene constructor público sin parámetros (no privado) y sin validación en el constructor con argumentos — se desvía del molde de `Item.cs`/`Staff.cs`/`Category` que el resto de esta skill documenta. No es el patrón a copiar para una entidad nueva; es una desviación puntual ya existente en el repo, no una segunda convención válida.

`Domain/LogAudit.cs` tampoco lo sigue: todas sus propiedades tienen `{ get; set; }` públicos. Está ligada a la auditoría pausada; no la tomes como molde.
