Referencia de `nuevo-modulo-capas`. Corre primero `python .claude/skills/nuevo-modulo-capas/scripts/revisar_modulo.py <Modulo>`: cubre lo verificable por texto (marcado con [script]). El resto se revisa leyendo el código.

# Checklist antes de dar un módulo por terminado

Combina la Definition of Done, el checklist de "Crear nuevo módulo" y los errores comunes documentados por el Tech Lead y por revisiones de código reales del equipo. Revisa cada punto explícitamente antes de decir que el módulo está listo.

## Definition of Done
- [ ] [script parcial] Entidad creada en `Domain/` siguiendo el patrón de encapsulación (constructor + métodos, sin setters públicos).
- [ ] `DbSet` agregado y configurado con Fluent API en `Infrastructure/AppDbContext.cs`.
- [ ] Migración de EF Core generada y aplicada (no se editó la BD a mano).
- [ ] Interfaz `I<Nombre>Service` en `Application/Interfaces/` + implementación en `Application/Services/`.
- [ ] DTOs de entrada y salida en `Application/UseCases/<Modulo>/`.
- [ ] ViewModel(s) en `Web/ViewModels/<Modulo>/` con `DataAnnotations`.
- [ ] [script parcial] Controller en `Web/Controllers/` sin lógica de negocio ni acceso a `AppDbContext`, y sin llamadas duplicadas a servicios que ya te dieron el dato.
- [ ] [script parcial] Vista(s) Razor creadas, con `<label asp-for="Prop">` y `<input readonly disabled>` en vistas de solo detalle.
- [ ] [script] Servicio registrado en `Web/Program.cs` (`AddScoped<IXxx, Xxx>`).
- [ ] Auditoría: **pausada por decisión del equipo** — no implementarla en módulos nuevos por ahora (no es un pendiente por descuido).
- [ ] [script] Todo método que toca la BD es `async`, termina en `Async`, usa métodos `Async` de EF.

## Errores comunes a evitar (y por qué)
| Error | Por qué importa |
|---|---|
| Lógica de negocio en el Controller | Rompe la separación de capas; hace el código imposible de reusar o probar sin HTTP |
| Controller usando `AppDbContext` directo | Acopla la capa Web a EF Core; si cambia el ORM, hay que tocar Web también |
| No usar DTOs (pasar la entidad de Domain directo a la vista) | Expone propiedades internas y de negocio a la UI innecesariamente |
| Duplicar una validación en dos lugares | El día que cambie la regla, alguien va a olvidar actualizar una de las dos copias |
| Calcular "hoy" en el Controller, o filtrar en memoria (`ToListAsync` + `Include`) lo que SQL puede filtrar | Acopla cada punto de entrada (incluido un futuro job) y carga/rastrea de más; el servicio resuelve la fecha con el `TimeProvider` inyectado (sobrecarga con fecha explícita para pruebas) y el filtro SQL debe traer al menos lo que la entidad acepta, con prueba de caso límite (PR #2, TICKET-102) |
| Volver a consultar un servicio/BD por un dato que un método ya llamado en la misma acción ya trae (ej. pedir el `UserName`/`Email` a otro servicio cuando el objeto que ya obtuviste ya los incluye), o pedir a BD un dato que ya está disponible en la cookie de sesión (ej. el rol vía claims) | Duplica carga a BD sin necesidad; es de los primeros señalamientos que hace un reviewer en este equipo |
| Usar `@Html.DisplayNameFor(m => m.Prop)` en vez de `<label asp-for="Prop">` | Rompe la coherencia con el resto de las vistas del repo, que usan consistentemente el tag helper `asp-for` |
| Mostrar un valor de solo lectura en un `<div>` en vez de un `<input readonly disabled>` en una vista de detalle | Inconsistente con el patrón real de vistas de solo lectura del repo (ej. `DepartmentAdmin/DepartmentDetail.cshtml`), aunque visualmente se vea igual |
| Implementar auditoría mientras está pausada, o reactivarla sin que te lo pidan | El equipo la pausó a propósito; agregarla por tu cuenta genera inconsistencia con el resto de los módulos pausados |
| Crear carpetas/patrones nuevos no usados en otros módulos | Rompe la consistencia que hace que cualquier dev pueda navegar cualquier módulo |
| Saltarse una capa (`Controller → BD`) | El flujo `Usuario → Controller → Service → BD` es la regla #1 de la arquitectura |
| Copiar un patrón distinto al de módulos existentes | Aumenta la curva de aprendizaje del equipo, cada módulo se siente distinto |
| Cambiar un campo numérico del ViewModel a `string`, o traducir mensajes de model binding en `Program.cs` (TICKET-103 / PR #1) | El reviewer rechaza ambos: el tipo debe reflejar que el dato es numérico y no va lógica de mensajes en `Program.cs`. Usa `decimal?` con `[Required]`/`[Display]` y `type="number" step="any"` en la vista |
| No validar en el ViewModel ni en la entidad | Los datos malos llegan a la base de datos |
| Enviar un PR sin haber probado (guarda en BD, sin errores, flujo correcto) | Genera rechazos y retrabajo |

## Antes de un commit (Clean Code)
- [ ] Nombres claros y en inglés (clases, métodos, variables).
- [ ] Métodos pequeños, una responsabilidad cada uno.
- [ ] Sin comentarios que solo repiten lo que la línea ya dice.
- [ ] Sin duplicación evidente (DRY).
- [ ] La solución es la más simple que resuelve el problema (KISS/YAGNI) — no se agregaron patrones ni abstracciones que nadie pidió.
- [ ] Ninguna acción del Controller vuelve a pedir a un servicio/BD un dato que ya tenía disponible de una llamada anterior en la misma acción, o en la cookie de sesión.
