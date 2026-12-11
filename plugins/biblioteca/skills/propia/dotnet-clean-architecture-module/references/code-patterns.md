# Moldes de código — referencia completa

Este archivo tiene el código concreto que `SKILL.md` referencia. Úsalo como
plantilla, no como copia literal: los nombres de clase, propiedades y reglas
de negocio son de ejemplo — adapta todo al dominio real del módulo que estás
construyendo, y a la convención de carpetas que el repo ya tenga.

## Índice

1. Entidad DDD (`Domain/`)
2. Registro en el `DbContext` (`Infrastructure/`)
3. Interfaz + Servicio (`Application/`)
4. DTOs
5. ViewModel (`Web/ViewModels/`)
6. Controller (`Web/Controllers/`)
7. Vista Razor de solo lectura
8. Qué excepción lanzar — las tres variantes
9. Servicio que depende de otro servicio (orquestación cross-módulo)
10. Servicio calculador puro (sin `DbContext`)
11. DTO público vs. record interno privado
12. Confirmación de acción sensible — modal Bootstrap client-side

---

## 1. Entidad DDD (`Domain/Category.cs`)

Sin setters públicos, constructor privado sin parámetros para EF Core,
constructor público que valida vía métodos `SetXxx`, comportamiento como
métodos con nombre de verbo.

```csharp
namespace MyProject.Domain;

public class Category
{
    public int Id { get; private set; }
    public string Name { get; private set; } = string.Empty;
    public string? Description { get; private set; }
    public bool IsActive { get; private set; }
    public DateTime CreatedAt { get; private set; }

    // Constructor privado sin parámetros: lo requiere EF Core, nunca se usa desde código propio.
    private Category() { }

    public Category(string name, string? description)
    {
        SetName(name);
        SetDescription(description);
        IsActive = true;
        CreatedAt = DateTime.UtcNow;
    }

    public void SetName(string name)
    {
        if (string.IsNullOrWhiteSpace(name))
            throw new ArgumentException("El nombre de la categoría es obligatorio.", nameof(name));
        if (name.Length > 100)
            throw new ArgumentException("El nombre no puede superar 100 caracteres.", nameof(name));
        Name = name.Trim();
    }

    public void SetDescription(string? description)
    {
        Description = string.IsNullOrWhiteSpace(description) ? null : description.Trim();
    }

    public void Activate() => IsActive = true;

    public void Deactivate() => IsActive = false;
}
```

## 2. Registro en el `DbContext` (`Infrastructure/AppDbContext.cs`)

```csharp
public class AppDbContext : DbContext
{
    public AppDbContext(DbContextOptions<AppDbContext> options) : base(options) { }

    public DbSet<Category> Categories { get; set; } = null!;

    protected override void OnModelCreating(ModelBuilder builder)
    {
        builder.Entity<Category>(e =>
        {
            e.HasKey(c => c.Id);
            e.Property(c => c.Name).HasMaxLength(100).IsRequired();
            e.HasIndex(c => c.Name).IsUnique();
            // Ejemplo de relación con borrado restringido (conserva historial):
            // e.HasMany(c => c.Products)
            //  .WithOne()
            //  .HasForeignKey(p => p.CategoryId)
            //  .OnDelete(DeleteBehavior.Restrict);
        });

        base.OnModelCreating(builder);
    }
}
```

Comandos de migración (ajusta rutas de proyecto a las reales del `.sln`):

```
dotnet ef migrations add AddCategory --project Infrastructure\Infrastructure.csproj --startup-project Web\Web.csproj
dotnet ef database update --project Infrastructure\Infrastructure.csproj --startup-project Web\Web.csproj
```

## 3. Interfaz + Servicio (`Application/`)

```csharp
// Application/Interfaces/ICategoryService.cs
public interface ICategoryService
{
    Task<CategoryDto> CreateAsync(CreateCategoryRequest request);
    Task<CategoryDto?> GetByIdAsync(int id);
    Task<List<CategoryDto>> GetAllAsync();
    Task UpdateAsync(int id, UpdateCategoryRequest request);
    Task DeactivateAsync(int id);
}

// Application/Services/CategoryService.cs
public class CategoryService : ICategoryService
{
    private readonly AppDbContext _context;

    public CategoryService(AppDbContext context)
    {
        _context = context;
    }

    public async Task<CategoryDto> CreateAsync(CreateCategoryRequest request)
    {
        var alreadyExists = await _context.Categories
            .AnyAsync(c => c.Name == request.Name);
        if (alreadyExists)
            throw new InvalidOperationException($"Ya existe una categoría con el nombre '{request.Name}'.");

        var category = new Category(request.Name, request.Description);
        _context.Categories.Add(category);
        await _context.SaveChangesAsync();

        return ToDto(category);
    }

    public async Task<CategoryDto?> GetByIdAsync(int id)
    {
        var category = await _context.Categories.FirstOrDefaultAsync(c => c.Id == id);
        return category is null ? null : ToDto(category);
    }

    public async Task<List<CategoryDto>> GetAllAsync()
    {
        return await _context.Categories
            .Select(c => new CategoryDto(c.Id, c.Name, c.Description, c.IsActive))
            .ToListAsync();
    }

    public async Task UpdateAsync(int id, UpdateCategoryRequest request)
    {
        var category = await _context.Categories.FirstOrDefaultAsync(c => c.Id == id)
            ?? throw new KeyNotFoundException($"No existe una categoría con id {id}.");

        category.SetName(request.Name);
        category.SetDescription(request.Description);
        await _context.SaveChangesAsync();
    }

    public async Task DeactivateAsync(int id)
    {
        var category = await _context.Categories.FirstOrDefaultAsync(c => c.Id == id)
            ?? throw new KeyNotFoundException($"No existe una categoría con id {id}.");

        category.Deactivate();
        await _context.SaveChangesAsync();
    }

    private static CategoryDto ToDto(Category c) => new(c.Id, c.Name, c.Description, c.IsActive);
}
```

Registro en `Web/Program.cs`:

```csharp
builder.Services.AddScoped<ICategoryService, CategoryService>();
```

## 4. DTOs

```csharp
public record CreateCategoryRequest(string Name, string? Description);
public record UpdateCategoryRequest(string Name, string? Description);
public record CategoryDto(int Id, string Name, string? Description, bool IsActive);
```

## 5. ViewModel (`Web/ViewModels/Categories/CategoryFormViewModel.cs`)

```csharp
public class CategoryFormViewModel
{
    public int Id { get; set; }

    [Required(ErrorMessage = "El nombre es obligatorio.")]
    [Display(Name = "Nombre")]
    [StringLength(100)]
    public string Name { get; set; } = string.Empty;

    [Display(Name = "Descripción")]
    public string? Description { get; set; }
}
```

## 6. Controller (`Web/Controllers/CategoryController.cs`)

```csharp
public class CategoryController : Controller
{
    private readonly ICategoryService _categoryService;

    public CategoryController(ICategoryService categoryService)
    {
        _categoryService = categoryService;
    }

    [Authorize(Policy = "CatalogAdmin")]
    [HttpGet]
    public async Task<IActionResult> Create() => View(new CategoryFormViewModel());

    [Authorize(Policy = "CatalogAdmin")]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Create(CategoryFormViewModel vm)
    {
        if (!ModelState.IsValid) return View(vm);

        await _categoryService.CreateAsync(new CreateCategoryRequest(vm.Name, vm.Description));
        TempData["Success"] = "Categoría creada correctamente.";
        return RedirectToAction(nameof(Index));
    }

    public async Task<IActionResult> Index()
    {
        var categories = await _categoryService.GetAllAsync();
        return View(categories);
    }
}
```

## 7. Vista Razor de solo lectura (detalle)

```cshtml
<div class="mb-3">
    <label asp-for="Name" class="form-label"></label>
    <input asp-for="Name" class="form-control" readonly disabled />
</div>
<div class="mb-3">
    <label asp-for="Description" class="form-label"></label>
    <input asp-for="Description" class="form-control" readonly disabled />
</div>
```

Nunca `@Html.DisplayNameFor(...)` para la etiqueta, y nunca un `<div>` para
un valor de texto plano de solo lectura — reserva el `<div>` para contenido
que no es texto plano (un badge de estado, un ícono).

## 8. Qué excepción lanzar — las tres variantes

```csharp
// El id no corresponde a nada.
throw new KeyNotFoundException($"No existe una categoría con id {id}.");

// El dato existe, pero la operación viola una regla de negocio.
throw new InvalidOperationException($"Ya existe una categoría con el nombre '{name}'.");

// Varios mensajes de validación simultáneos (una excepción propia).
public class DomainValidationException : Exception
{
    public IReadOnlyList<string> Errors { get; }

    public DomainValidationException(string message) : base(message)
    {
        Errors = new[] { message };
    }

    public DomainValidationException(IReadOnlyList<string> errors)
        : base(string.Join(" ", errors))
    {
        Errors = errors;
    }
}
```

## 9. Servicio que depende de otro servicio (orquestación cross-módulo)

Un servicio de Application puede inyectar la interfaz de OTRO servicio de
Application por constructor, igual que inyectaría el `DbContext`, para
disparar un efecto relacionado en otro módulo:

```csharp
public class EmployeeService : IEmployeeService
{
    private readonly AppDbContext _context;
    private readonly IIndicatorService _indicatorService;

    public EmployeeService(AppDbContext context, IIndicatorService indicatorService)
    {
        _context = context;
        _indicatorService = indicatorService;
    }

    public async Task ChangePositionAsync(int employeeId, int newPositionId)
    {
        var employee = await _context.Employees.FirstOrDefaultAsync(e => e.Id == employeeId)
            ?? throw new KeyNotFoundException($"No existe el empleado {employeeId}.");

        employee.ChangePosition(newPositionId);
        await _context.SaveChangesAsync();

        // Efecto en otro módulo, orquestado desde aquí en vez de duplicar la lógica:
        await _indicatorService.DeactivateIndicatorsByPositionAsync(employeeId);
        await _indicatorService.AssignIndicatorsToEmployeeAsync(employeeId, newPositionId);
    }
}
```

## 10. Servicio calculador puro (sin `DbContext`)

Lógica de cálculo reutilizable, sin acceso a datos — no la metas a la
fuerza dentro de un servicio CRUD:

```csharp
public interface IReportingPeriodCalculator
{
    (DateTime Start, DateTime End) GetCurrentPeriod(DateTime referenceDate);
}

public class ReportingPeriodCalculator : IReportingPeriodCalculator
{
    public (DateTime Start, DateTime End) GetCurrentPeriod(DateTime referenceDate)
    {
        var start = new DateTime(referenceDate.Year, referenceDate.Month, 1);
        var end = start.AddMonths(1).AddDays(-1);
        return (start, end);
    }
}

// Otro servicio lo inyecta igual que a cualquier otra dependencia:
public class ReportService : IReportService
{
    private readonly AppDbContext _context;
    private readonly IReportingPeriodCalculator _periodCalculator;

    public ReportService(AppDbContext context, IReportingPeriodCalculator periodCalculator)
    {
        _context = context;
        _periodCalculator = periodCalculator;
    }
}
```

Un estatus calculado, no persistido, sigue el mismo espíritu — se infiere en
vez de guardarse en BD:

```csharp
var status = result?.Status ?? ResultStatus.Pending;
```

## 11. DTO público vs. record interno privado

DTOs que cruzan hacia `Web` van en la carpeta del módulo (`Application/UseCases/<Modulo>/`
o `Application/DTOs/`, según la convención del repo). Un tipo que solo
ordena datos DENTRO de un método de servicio, y que nunca sale de ahí, no
necesita ese formalismo:

```csharp
public class ReportService : IReportService
{
    public async Task<ReportSummaryDto> BuildSummaryAsync(int year)
    {
        var rows = await GetApplicableRowsAsync(year); // usa el record interno
        // ... construir y regresar el DTO público
    }

    // Nunca cruza el límite Application → Web: no necesita ir en la carpeta de DTOs.
    private sealed record ApplicableRow(int Id, decimal Amount, DateTime Date);
}
```

## 12. Confirmación de acción sensible — modal Bootstrap client-side

Evita una segunda pantalla server-side (que expondría el dato sensible en
un `<input type="hidden">` visible con "Ver código fuente"). El modal es un
gate del lado cliente; sigue siendo un solo POST real.

```html
<form id="resetPasswordForm" method="post" asp-action="ResetPassword">
    <input type="hidden" asp-for="UserId" />
    <button type="button" class="btn btn-danger" onclick="confirmReset()">
        Restablecer contraseña
    </button>
</form>

<div class="modal fade" id="confirmModal" tabindex="-1">
    <div class="modal-dialog">
        <div class="modal-content">
            <div class="modal-body">
                ¿Confirmas que quieres restablecer la contraseña de este usuario?
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancelar</button>
                <button type="button" class="btn btn-danger" onclick="submitReset()">Confirmar</button>
            </div>
        </div>
    </div>
</div>

<script>
    function confirmReset() {
        const form = document.getElementById('resetPasswordForm');
        if (!form.checkValidity()) {
            form.reportValidity();
            return;
        }
        new bootstrap.Modal(document.getElementById('confirmModal')).show();
    }

    function submitReset() {
        document.getElementById('resetPasswordForm').submit();
    }
</script>
```

El botón "Cancelar" del modal es `data-bs-dismiss="modal"` — no submitea
nada, solo cierra. El único submit real ocurre en `submitReset()`.
