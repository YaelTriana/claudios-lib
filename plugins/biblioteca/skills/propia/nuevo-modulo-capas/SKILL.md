---
name: "nuevo-modulo-capas"
description: "Estándar de arquitectura obligatorio para crear, editar o revisar módulos en <proyecto> (ASP.NET Core .NET 10 por capas Domain/Application/Infrastructure/Web, EF Core con AppDbContext y ASP.NET Identity). Úsala cuando el usuario pida agregar una entidad, catálogo, CRUD o funcionalidad nueva aunque no diga 'módulo' (ej. 'agrega un catálogo de X', 'necesito guardar Y por colaborador', 'crea el CRUD de Z'); modificar una entidad, servicio, controller, ViewModel o vista existente; o revisar si el código sigue el estándar. NO la uses para: depurar un error de ejecución sin cambio de diseño, operaciones de git (usa git-carpeta-sincronizada) ni preguntas conceptuales de .NET que no cambien código de este repo."
---

# Módulos en <proyecto>

El estándar del Tech Lead es **obligatorio**: no seguirlo implica rechazo del PR. Esta skill lo condensa junto con los patrones reales del repo, que en algunos detalles difieren de los documentos originales. No inventes una estructura "más limpia" o "más moderna": la consistencia con los ~20 módulos existentes vale más que una idea nueva.

## Qué abrir según la tarea

| Necesitas… | Abre |
|---|---|
| Escribir el código de una capa (entidad, AppDbContext, servicio, controller, ViewModel, vista) | `references/patrones-codigo.md` (moldes calcados del repo) |
| Tocar cuentas, login, roles, contraseñas, sesión o confirmar una acción sensible | `references/cuentas-y-autenticacion.md` |
| Un caso que no es un catálogo simple: qué excepción lanzar, un servicio que usa otro servicio, un cálculo sin BD, un enum inferido, tipos internos; o tocar `StaffItemService`, `RecordDto`, `Period` o `LogAudit` | `references/patrones-avanzados.md` |
| Dar un módulo por terminado o revisar código contra el estándar | `scripts/revisar_modulo.py` + `references/checklist.md` |
| Commit, push, ramas o PR | skill `git-carpeta-sincronizada` |

## Flujo obligatorio

`Domain → Infrastructure → Application → Web`; en ejecución `Usuario → Controller → Service → BD`. Nunca `Controller → BD`, ni lógica de negocio en el Controller o la View: solo Domain y Application tienen lógica.

## Paso a paso (rutas REALES)

Los documentos originales usan rutas de ejemplo que aquí **no existen** (`Domain/Entities/`, `Application/DTOs/`, `Infrastructure/Persistence/AppDbContext.cs`). Usa estas:

0. **Revisa si el caso de uso ya existe.** Busca en `Application/Interfaces` y `Application/Services` y lee la interfaz completa, no solo los métodos cuyo nombre se parece a la historia. Casos reales: `IAccountService.ResetPasswordAsync` (TICKET-101) y `ChangeRoleAsync` ("Editar información de la cuenta") ya existían; solo faltaba la capa Web o invocarlos. Reimplementar lógica ya revisada es trabajo de más y puede divergir de la versión aprobada.
1. **Entidad**: `Domain/<Entidad>.cs`. Nombres en inglés con el término del negocio; nada de EF, ASP.NET ni UI. Propiedades con `private set`, constructor **privado** sin parámetros (para EF) + constructor público que valida con métodos privados, y comportamiento como métodos (`Activate()`, `Deactivate()`, `UpdateXxx()`), nunca setters públicos. También aplica al **editar** una entidad existente: agrega métodos de comportamiento que reutilicen sus validadores (ej. `UserAccount.UpdateEmail` reutiliza `ValidateEmail`).
2. **DbContext**: `Infrastructure/AppDbContext.cs`. `DbSet` + bloque `builder.Entity<X>(...)` en `OnModelCreating` con `HasKey`, `HasMaxLength`, índices únicos y relaciones con `.OnDelete(DeleteBehavior.Restrict)` (sin cascada, para no perder historial). El esquema solo cambia por migración:
   ```
   dotnet ef migrations add NombreDescriptivo --project Infrastructure\Infrastructure.csproj --startup-project Web\Web.csproj
   dotnet ef database update --project Infrastructure\Infrastructure.csproj --startup-project Web\Web.csproj
   ```
3. **Interfaz + servicio**: `Application/Interfaces/I<X>Service.cs` y `Application/Services/<X>Service.cs` (`namespace Application.Services`). El servicio recibe `AppDbContext` (o interfaces de otros servicios) por constructor y concentra la lógica: validar duplicados, construir la entidad, `Add` + `SaveChangesAsync`, proyectar a DTO. Todo lo que toca BD es `async`, termina en `Async` y usa los métodos async de EF; nunca `.Result` ni `.Wait()`. **No modifiques una interfaz que ya se implementa o se consume sin avisarle antes al usuario:** es un contrato compartido. Regístralo en `Web/Program.cs`: `builder.Services.AddScoped<I<X>Service, <X>Service>();`
4. **DTOs**: `Application/UseCases/<Modulo>/`. Uno de entrada (`Create<X>Request`/`Update<X>Request`) y uno de salida (`<X>Dto`) aplanado (`DepartmentName`, no el objeto `Department`). Nunca pases una entidad de Domain a Web.
5. **ViewModel**: `Web/ViewModels/<Modulo>/`, con `[Required]`, `[Display(Name = "...")]` y demás DataAnnotations. Es la única capa con validación de UI.
6. **Controller**: `Web/Controllers/<X>Controller.cs`. ViewModel → Request → servicio → ViewModel → View, sin lógica ni `AppDbContext`. Las acciones administrativas llevan `[Authorize(Policy = "...")]` con una política de `Program.cs` (`AdministrarCatalogos`, `AsignarItems`…); propón una nueva si hace falta. Los datos del usuario autenticado salen siempre de la sesión, nunca de un id en la URL.
7. **Vista**: `Web/Views/<X>/`. Copia la vista vecina más parecida: para un catálogo, `AreasAdmin/` o `PositionsAdmin/`; para un detalle, `DepartmentAdmin/DepartmentDetail.cshtml`. Las etiquetas siempre van como `<label asp-for="Prop">`, nunca `@Html.DisplayNameFor`. Los valores de solo lectura van en `<input type="text" class="form-control" value="@Model.Prop" readonly disabled />`; usa `<div>` solo para contenido que no es texto (badges).
8. **Auditoría (`LogAudit`): PAUSADA por decisión del equipo.** No la implementes ni preguntes por ella; si es relevante, menciona en una línea que queda pendiente, igual que en el resto del repo. Si el usuario dice que se retoma, vuelve a ser obligatoria.
9. **Antes de darlo por terminado**: corre `python .claude/skills/nuevo-modulo-capas/scripts/revisar_modulo.py <Modulo>` y repasa `references/checklist.md`. Si el módulo viola algo, dilo, no lo escondas.
10. **Git**: la rama sale de `<rama-principal>`; no existe `<rama-integración>`, aunque el documento original lo diga. Todo lo demás está en `git-carpeta-sincronizada`. Nunca hagas commit ni push sin permiso explícito en ese momento.

## Reglas transversales

- Es un MVP: aplica SOLID con criterio y KISS/YAGNI. Nada de capas, patrones o interfaces "por si acaso".
- Nombres en inglés. Comentarios solo para explicar una decisión de negocio o una restricción no obvia. No dupliques validaciones: extráelas a un método compartido.
- **No dupliques consultas a BD.** Antes de llamar a un servicio, revisa si un objeto que ya obtuviste en la acción, o una claim de la cookie (ej. `User.FindFirstValue(ClaimTypes.Role)`), ya trae el dato. Es de lo primero que marca un reviewer.
- **Campos numéricos se quedan numéricos.** No cambies un `decimal`/`int` del ViewModel a `string` para personalizar un error, y no pongas mensajes de model binding en `Program.cs` (el reviewer lo rechazó en el PR #1). El texto no numérico se evita en la vista con `type="number" step="any"`; las reglas de negocio van en DataAnnotations con lenguaje ubicuo. Detalle en `references/patrones-codigo.md`, sección "Tipos numéricos".
- **Mensajes de UI.** Antes de redactar uno (`TempData["Success"]`, errores, avisos), busca en el repo (`TempData[`, `alert-`) uno de un caso parecido y reutiliza su redacción (ej. "Inicia sesión con tu nueva contraseña.").

## Si piden "revisar" en vez de "crear"

Corre el script con el nombre del módulo y usa el checklist. Sé específico: cita el archivo y la línea de cada problema, no des una opinión general. El script solo cubre lo verificable por texto; la separación de capas, el uso de DTOs y las consultas duplicadas se revisan leyendo el código.

## Contexto del proyecto y datos que caducan

`cerebro-obsidian/00 Home.md` mapea entidades, capas y módulos, y dice hasta qué fecha o commit está sincronizado. El repo avanza más rápido que el vault. Si algo del vault suena a una decisión de arquitectura importante, o el usuario menciona una historia <TICKET> que no aparece en él, confírmalo contra el código actual (`git log`, el archivo real) antes de darlo por vigente. Ya pasó: la expulsión inmediata de sesión se revirtió y el vault la seguía describiendo (ver `references/cuentas-y-autenticacion.md`).
