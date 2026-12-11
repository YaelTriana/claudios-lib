---
name: dotnet-clean-architecture-module
description: "Molde de arquitectura por capas (Domain/Application/Infrastructure/Web) para proyectos ASP.NET Core + EF Core — cómo agregar una entidad, servicio, controller y vista nuevos siguiendo Clean Architecture con entidades DDD encapsuladas, sin acoplar capas entre sí. Usa esta skill SIEMPRE que el usuario esté empezando un servicio web nuevo en .NET, pida agregar una entidad/catálogo/módulo/funcionalidad a un proyecto ASP.NET Core existente, pida revisar si código sigue el estándar de capas, o mencione Domain/Application/Infrastructure/Web, DbContext, Entity Framework, DTOs, ViewModels, o el flujo Controller→Service→BD — incluso si no usa la palabra \"módulo\" explícitamente (ej. \"agrega un catálogo de X\", \"necesito un CRUD de Y\", \"arranca un servicio nuevo para Z\"). No sustituye al flujo de Git del usuario — para eso existe la skill git-workflow-protocol, úsala en conjunto si está disponible."
---

# Módulo nuevo en un proyecto ASP.NET Core por capas

## Por qué existe esta skill

Este molde viene de un estándar de arquitectura ya probado en producción: cuando todos los módulos de un proyecto siguen la misma estructura, cualquier desarrollador (o Claude) puede tocar cualquier parte del código sin tener que redescubrir las convenciones cada vez, y los módulos nuevos se sienten consistentes con los que ya existen. Úsalo como punto de partida por default para un servicio web nuevo en .NET, o para agregar módulos a uno que ya sigue este patrón — pero si el repo en el que estás trabajando ya tiene su propia convención (nombres de carpetas distintos, un `DbContext` con otro nombre, etc.), sigue SIEMPRE la convención real del repo por encima de las rutas de ejemplo de aquí. Este molde es el default razonable cuando no hay precedente todavía, no una regla rígida que deba imponerse sobre código existente.

## El flujo obligatorio

```
Domain → Infrastructure → Application → Web
```
y en tiempo de ejecución:
```
Usuario → Controller → Service → BD
```

Nunca: `Controller → BD` directo, ni lógica de negocio en `Controller` o en la `View`. La entidad (`Domain`) y el servicio (`Application`) son los únicos lugares con lógica de negocio.

## Paso a paso

Antes de seguir estos pasos al pie de la letra, revisa la estructura real del repo — algunos proyectos usan `Application/DTOs/` en vez de `Application/UseCases/<Modulo>/`, o tienen el `DbContext` dentro de una carpeta `Persistence/` en vez de directo en `Infrastructure/`. Adapta las rutas de abajo a lo que ya existe; si el proyecto es nuevo y no hay ninguna convención todavía, usa estas rutas como el default.

### 0. Antes que nada — revisa si el caso de uso ya existe
No asumas que toca crear Entidad → Servicio → Controller → Vista completos desde cero. Revisa primero `Application/Interfaces` y `Application/Services` por si el método que necesitas ya está implementado y solo falta exponerlo en `Web` (Controller/ViewModel/Vista). Reimplementar lógica que ya pasó por revisión de código es trabajo de más y abre la puerta a que la nueva versión no coincida con la ya aprobada.

### 1. Entidad — `Domain/<Entidad>.cs`
Clase pura de negocio, sin dependencias de infraestructura ni de UI. Sigue el patrón de encapsulación DDD (ver `references/code-patterns.md` para el ejemplo completo):
- Propiedades con `private set`.
- Constructor **privado sin parámetros** (lo necesita EF Core) + constructor público que llama a métodos `SetXxx`/verbo que validan cada campo.
- Comportamiento como métodos públicos (`Activate()`, `Deactivate()`, `UpdateXxx(...)`), nunca setters públicos.
- Nombres de clase, propiedades y métodos en inglés, con el mismo término que usa el negocio (lenguaje ubicuo).
- No importar nada de EF Core, ASP.NET ni UI aquí — el Domain no sabe que existen.

### 2. Registrar en el DbContext — `Infrastructure/<NombreContext>.cs`
- `public DbSet<Entidad> Entidad { get; set; }`
- Un bloque `builder.Entity<Entidad>(e => { ... })` dentro de `OnModelCreating` con `HasKey`, longitudes máximas (`HasMaxLength`), índices únicos si aplica, y relaciones (`HasOne`/`HasMany`) — piensa explícitamente si el borrado debe ser en cascada o no (`DeleteBehavior.Restrict` si quieres conservar historial, evitar perder datos relacionados por accidente).
- El cambio de esquema se aplica con una migración de EF Core, nunca editando tablas a mano:
  ```
  dotnet ef migrations add NombreDescriptivo --project Infrastructure\Infrastructure.csproj --startup-project Web\Web.csproj
  dotnet ef database update --project Infrastructure\Infrastructure.csproj --startup-project Web\Web.csproj
  ```
  (ajusta los nombres de proyecto a los reales del `.sln`/`.slnx` si son distintos)

### 3. Interfaz + Servicio — `Application/Interfaces/I<Entidad>Service.cs` y `Application/Services/<Entidad>Service.cs`
- La interfaz define el contrato (métodos con nombres, parámetros y tipo de retorno exactos). **No la modifiques una vez que otra parte del código ya la implementa o la consume, sin decírselo antes al usuario** — es un contrato compartido.
- El servicio implementa la interfaz, recibe el `DbContext` por constructor (inyección de dependencias), y ahí va **toda** la lógica: validar duplicados/precondiciones, construir la entidad de Domain, `Add` + `SaveChangesAsync`, proyectar a DTO de salida.
- Todo método que toque la base de datos es `async Task`/`async Task<T>`, termina en `Async`, y usa los métodos async de EF (`SaveChangesAsync`, `ToListAsync`, `FirstOrDefaultAsync`, `AnyAsync`...). Nunca `.Result`, `.Wait()`, ni mezclar código síncrono y asíncrono en el mismo flujo.
- **Antes de agregar una llamada nueva a otro servicio o a la BD, revisa si un método que ya llamaste en esa misma acción ya te dio ese dato.** Es un error común pedir dos veces a BD (o a otro servicio) información que un objeto que ya tienes en memoria ya incluye — o que ya viaja en la cookie de sesión (ej. el rol del usuario autenticado como claim: `User.FindFirstValue(ClaimTypes.Role)`). Menos llamadas a BD por request es parte del estándar, no un "nice to have".
- Registrar en `Web/Program.cs`: `builder.Services.AddScoped<I<Entidad>Service, <Entidad>Service>();`

### 4. DTOs — junto al caso de uso
Uno de entrada (`Create<X>Request`/`Update<X>Request`) y uno de salida (`<X>Dto`), aplanando lo que necesite mostrarse (ej. `DepartmentName` en vez del objeto `Department` completo). Nunca pases una entidad de `Domain` directo a `Web`.

### 5. ViewModel — `Web/ViewModels/<Modulo>/`
Con `[Required]`, `[Display(Name = "...")]` y demás `DataAnnotations` para el formulario. Es la única capa que sabe de validación de UI.

### 6. Controller — `Web/Controllers/<Entidad>Controller.cs`
Recibe la interfaz del servicio por constructor. Cada acción: recibe `ViewModel` → lo mapea a `Request`/DTO → llama al servicio → mapea el resultado a otro `ViewModel` → regresa `View`. Nada de lógica de negocio ni del `DbContext` aquí. Protege las acciones administrativas con `[Authorize(Policy = "...")]` usando una política ya definida en `Program.cs`, o propone una nueva si el caso lo amerita.

Cuando una acción necesita datos del usuario autenticado (no de un id recibido por parámetro), resuélvelos siempre desde la sesión actual — nunca aceptes un id por query string para "la cuenta o el perfil propio".

### 7. Vista — `Web/Views/<Entidad>/`
Formulario/listado Razor, siguiendo el estilo de las vistas ya existentes del módulo "vecino" más parecido. Etiquetas siempre con el tag helper `<label asp-for="Prop" class="...">`, nunca `@Html.DisplayNameFor(...)` — es una diferencia sutil que rompe la coherencia con el resto de vistas del repo si se usa el helper equivocado. Para un valor de solo lectura (vista de detalle, no formulario editable), usa `<input type="text" readonly disabled value="@Model.Prop" />`, no un `<div>` con el valor adentro — reserva el `<div>` para contenido que no es texto plano (ej. un badge de estado).

### 8. Auditoría (si el proyecto la tiene)
Si el proyecto registra `Usuario | Acción | Fecha` por cada creación/edición/borrado relevante, revisa primero si esa pieza está implementada de verdad en los módulos existentes o si es un estándar documentado pero pausado — no la implementes "porque el documento lo pide" si en la práctica el resto del repo no la tiene todavía; pregúntale al usuario si tiene duda. Si sí está activa en otros módulos, replica exactamente ese patrón.

### 9. Antes de darlo por terminado
Revisa contra la sección "Checklist antes de dar un módulo por terminado" más abajo.

### 10. Git
Para el flujo de ramas, commits y Pull Request, sigue el protocolo de la skill `git-workflow-protocol` si está disponible en esta cuenta/proyecto — no lo dupliques aquí. Si no está disponible, como mínimo: nunca corras comandos de git por tu cuenta sin que el usuario confirme, y confirma con el usuario cuál es la rama base real del repo (no asumas `main`/`master`/`develop` — verifícalo, ej. con `git branch -a`).

## Reglas transversales que aplican a todo el código que escribas aquí

- **SOLID con criterio, no como checklist**: un servicio = una responsabilidad de negocio; controllers solo coordinan HTTP; interfaces pequeñas y específicas; depender de interfaces, nunca instanciar dependencias con `new` dentro de lógica de negocio. No crees una interfaz o clase nueva "por si acaso" (YAGNI) ni fragmentes de más "por cumplir SOLID" si eso hace el código más difícil de seguir (KISS).
- **Clean Code**: nombres descriptivos en inglés; métodos pequeños con una sola responsabilidad; comentarios solo si explican una decisión de negocio o una restricción no obvia (nunca "qué hace la línea", eso ya lo dice el código); sin duplicación.
- **No sobre-ingeniería**: si el requerimiento se resuelve con la entidad + servicio + controller de siempre, no metas patrones de diseño, capas nuevas ni abstracciones que nadie pidió.
- **No dupliques consultas a BD**: antes de llamar a un servicio, revisa si algo que ya tienes en memoria (un objeto ya obtenido, una claim de la cookie de sesión) ya trae ese dato.
- **Reutiliza los textos de UI ya existentes** en vez de redactar mensajes nuevos desde cero para una situación parecida (`TempData`, alertas, avisos de confirmación) — busca en el repo antes de inventar una redacción nueva.

## Patrones más allá del catálogo simple

El paso a paso de arriba cubre bien un catálogo CRUD normal, pero no todo módulo es tan simple. Estos patrones ya están probados en proyectos reales que usan este molde — no los inventes desde cero si el caso los necesita:

### Qué excepción lanzar, según el caso
- **`KeyNotFoundException`** — cuando el id que te pasaron no corresponde a nada.
- **`InvalidOperationException`** — cuando el dato existe pero la operación viola una regla de negocio (falta una precondición, ya existe un registro duplicado, etc.).
- **Excepción propia** — cuando un flujo necesita mostrar varios mensajes de validación a la vez (ej. varias reglas de una política incumplidas simultáneamente), algo que un solo mensaje no puede expresar bien. Ver `references/code-patterns.md` para el molde (una lista `IReadOnlyList<string> Errors`, constructor que acepta un mensaje o una colección).

### Un servicio puede depender de otro servicio de Application, no solo del DbContext
No todo servicio es un wrapper directo de BD. Dos patrones válidos:
- **Orquestar una regla que cruza módulos**: un servicio puede inyectar la interfaz de OTRO servicio por constructor para disparar un efecto relacionado (ej. al cambiar el puesto de un empleado, desactivar y reasignar sus indicadores desde el mismo flujo). Un servicio puede depender de la interfaz de otro servicio igual que dependería del `DbContext`.
- **Lógica de cálculo sin tocar la BD**: un servicio sin `DbContext`, solo lógica pura reutilizable (ej. un calculador de periodos/fechas), inyectado por otros servicios que sí tocan BD. Si el caso es lógica de cálculo reutilizable sin acceso a datos, no la metas a la fuerza dentro de un servicio CRUD — considera un servicio aparte.

### Un valor de enum puede ser calculado, no persistido
Un estatus como "Pendiente" no siempre necesita guardarse en la BD — puede inferirse de la ausencia de un registro relacionado (`var status = registro?.Status ?? EstatusEnum.Pendiente;`). Si agregas un estatus nuevo, decide explícitamente si se persiste o se infiere, y documenta cuál elegiste.

### DTO público (contrato Application→Web) vs. tipo interno de cálculo
Los DTOs que cruzan hacia `Web` sí van en la carpeta de DTOs del módulo. Pero un tipo que solo existe para ordenar datos DENTRO del propio método de un servicio, y que nunca sale de ahí, no necesita ese formalismo — un `private sealed record` al final de la clase del servicio es suficiente si el tipo nunca cruza el límite Application→Web.

### Confirmación explícita antes de una acción sensible/destructiva
Cuando una acción necesita "confirmar antes de aplicar" (ej. restablecer la contraseña de otro usuario, desactivar una cuenta), el patrón recomendado es un **modal de Bootstrap del lado cliente**, no una segunda pantalla server-side. Dos razones concretas:
- Evita que un dato sensible se reenvíe/renderice en el HTML de una segunda página — con una pantalla de confirmación server-side, el valor termina viajando en un `<input type="hidden">` visible con "Ver código fuente".
- Sigue siendo un solo POST real al servidor; la "confirmación" es un gate del lado cliente que abre el modal solo si el formulario ya es válido, y el botón "Cancelar" del modal es un link normal de regreso, sin submitear nada.

Ver `references/code-patterns.md` para el HTML/JS del molde.

## Checklist antes de dar un módulo por terminado

### Definition of Done
- [ ] Entidad creada en `Domain/` siguiendo el patrón de encapsulación (constructor + métodos, sin setters públicos).
- [ ] `DbSet` agregado y configurado con Fluent API en el `DbContext`.
- [ ] Migración de EF Core generada y aplicada (no se editó la BD a mano).
- [ ] Interfaz `I<Entidad>Service` + implementación.
- [ ] DTOs de entrada y salida.
- [ ] ViewModel(s) con `DataAnnotations`.
- [ ] Controller sin lógica de negocio ni acceso directo a BD, y sin llamadas duplicadas a servicios que ya te dieron el dato.
- [ ] Vista(s) Razor con `<label asp-for="Prop">` y `<input readonly disabled>` en vistas de solo detalle.
- [ ] Servicio registrado en `Web/Program.cs`.
- [ ] Todo método que toca la BD es `async`, termina en `Async`, usa métodos `Async` de EF.

### Errores comunes a evitar
| Error | Por qué importa |
|---|---|
| Lógica de negocio en el Controller | Rompe la separación de capas; imposible de reusar o probar sin HTTP |
| Controller usando el `DbContext` directo | Acopla la capa Web a EF Core; si cambia el ORM, hay que tocar Web también |
| No usar DTOs (pasar la entidad de Domain directo a la vista) | Expone propiedades internas y de negocio a la UI innecesariamente |
| Duplicar una validación en dos lugares | El día que cambie la regla, alguien olvida actualizar una de las dos copias |
| Volver a consultar un servicio/BD por un dato que ya tenías en memoria o en la cookie de sesión | Duplica carga a BD sin necesidad |
| Usar `@Html.DisplayNameFor` en vez de `<label asp-for>` | Rompe la coherencia con el resto de vistas del repo |
| Mostrar un valor de solo lectura en un `<div>` en vez de `<input readonly disabled>` | Inconsistente con el patrón real de vistas de solo lectura |
| Crear carpetas/patrones nuevos no usados en otros módulos | Rompe la consistencia que permite a cualquier dev navegar cualquier módulo |
| Saltarse una capa (`Controller → BD`) | El flujo `Usuario → Controller → Service → BD` es la regla #1 |
| Copiar un patrón distinto al de módulos existentes | Aumenta la curva de aprendizaje del equipo |
| No validar en el ViewModel ni en la entidad | Los datos malos llegan a la base de datos |
| Enviar un PR sin haber probado el flujo completo | Genera rechazos y retrabajo |

## Adaptar este molde a un proyecto nuevo

1. Confirma el nombre real del `DbContext` y dónde vive (`Infrastructure/` directo, o dentro de `Persistence/`).
2. Confirma si los DTOs viven junto al caso de uso (`Application/UseCases/<Modulo>/`) o en una carpeta `DTOs/` separada — usa la convención que el repo ya tenga, o la de `UseCases/` si el proyecto es nuevo.
3. Revisa las políticas de autorización ya definidas en `Program.cs` antes de inventar una nueva.
4. Si el proyecto es nuevo de verdad (sin ningún módulo previo), este molde completo es un buen punto de partida — pero dilo explícitamente al usuario y déjalo decidir si quiere ajustar algo (ej. otro proveedor de auth, otra convención de nombres) antes de replicarlo en los siguientes 10-20 módulos.
