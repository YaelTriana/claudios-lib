Referencia de `nuevo-modulo-capas`. Moldes calcados del repo para cada capa; ábrela al escribir código de una capa y copia el molde de la capa que estés tocando.

# Referencia: Patrones de código reales del repo

## Entidad de Domain (encapsulación DDD)

Tomado casi literal de `Domain/Item.cs` — este es el molde para cualquier entidad nueva:

```csharp
namespace Domain
{
    public class Category
    {
        public int CategoryId { get; private set; }
        public string CategoryName { get; private set; } = string.Empty;
        public bool IsActive { get; private set; } = true;

        private Category() { } // constructor vacío, lo usa EF Core

        public Category(string categoryName)
        {
            Rename(categoryName);
        }

        public void Rename(string newCategoryName)
        {
            ValidateName(newCategoryName);
            var normalized = newCategoryName.Trim().ToUpperInvariant();
            if (CategoryName == normalized) return;
            CategoryName = normalized;
        }

        public void Activate()
        {
            if (IsActive) return;
            IsActive = true;
        }

        public void Deactivate()
        {
            if (!IsActive) return;
            IsActive = false;
        }

        private const int MaxNameLength = 50;
        private void ValidateName(string name)
        {
            if (name is null) throw new ArgumentNullException(nameof(name));
            if (string.IsNullOrWhiteSpace(name))
                throw new ArgumentException("El nombre de la categoría es requerido", nameof(name));
            if (name.Trim().Length > MaxNameLength)
                throw new ArgumentException($"El nombre no puede exceder {MaxNameLength} caracteres", nameof(name));
        }
    }
}
```

Puntos clave a replicar:
- `private set` en todas las propiedades.
- Constructor privado sin parámetros, adicional al constructor público.
- El constructor público delega en métodos `SetXxx`/verbo que validan.
- Nombres normalizados a MAYÚSCULAS cuando el resto del dominio lo hace (es el patrón dominante en catálogos: `Rename`, `Activate`, `Deactivate` con guardas idempotentes `if (ya está así) return;`).

## DbContext (Infrastructure/AppDbContext.cs)

```csharp
public DbSet<Category> Category { get; set; }

// dentro de OnModelCreating(ModelBuilder builder)
builder.Entity<Category>(e =>
{
    e.HasKey(x => x.CategoryId);
    e.HasIndex(x => x.CategoryName).IsUnique();
    e.Property(x => x.CategoryName).IsRequired().HasMaxLength(50);
    e.ToTable("Category");
});
```

## Interfaz + Servicio (Application)

```csharp
// Application/Interfaces/ICategoryService.cs
namespace Application.Interfaces
{
    public interface ICategoryService
    {
        Task<int> CreateCategoryAsync(CreateCategoryRequest request);
        Task<IReadOnlyList<CategoryDto>> GetAllCategoriesAsync();
    }
}

// Application/Services/CategoryService.cs
namespace Application.Services
{
    public class CategoryService : ICategoryService
    {
        private readonly AppDbContext _context;

        public CategoryService(AppDbContext context)
        {
            _context = context;
        }

        public async Task<int> CreateCategoryAsync(CreateCategoryRequest request)
        {
            ArgumentNullException.ThrowIfNull(request);

            // La entidad valida y normaliza el nombre; el duplicado se busca contra ese valor
            // normalizado, nunca contra el request crudo (rechazo del PR #3, TICKET-109).
            var category = new Category(request.CategoryName);

            var exists = await _context.Category
                .AsNoTracking()
                .AnyAsync(c => c.CategoryName == category.CategoryName);
            if (exists)
                throw new InvalidOperationException("Ya existe una categoría con ese nombre.");

            _context.Category.Add(category);
            await _context.SaveChangesAsync();

            return category.CategoryId;
        }

        public async Task<IReadOnlyList<CategoryDto>> GetAllCategoriesAsync()
        {
            return await _context.Category
                .AsNoTracking()
                .OrderBy(c => c.CategoryName)
                .Select(c => new CategoryDto
                {
                    CategoryId = c.CategoryId,
                    CategoryName = c.CategoryName,
                    IsActive = c.IsActive
                })
                .ToListAsync();
        }
    }
}
```

Registro en `Web/Program.cs`, junto a los demás:
```csharp
builder.Services.AddScoped<ICategoryService, CategoryService>();
```

## Controller (Web) — delgado, sin lógica

```csharp
public class CategoryAdminController : Controller
{
    private readonly ICategoryService _categoryService;

    public CategoryAdminController(ICategoryService categoryService)
    {
        _categoryService = categoryService;
    }

    [Authorize(Policy = "AdministrarCatalogos")]
    [HttpGet]
    public async Task<IActionResult> Index()
    {
        var categories = await _categoryService.GetAllCategoriesAsync();
        var vm = categories.Select(c => new CategoryIndexViewModel
        {
            CategoryId = c.CategoryId,
            CategoryName = c.CategoryName,
            IsActive = c.IsActive
        }).ToList();

        return View(vm);
    }

    [HttpGet]
    public IActionResult Create() => View(new CreateCategoryViewModel());

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Create(CreateCategoryViewModel vm)
    {
        if (!ModelState.IsValid)
            return View(vm);

        try
        {
            await _categoryService.CreateCategoryAsync(new CreateCategoryRequest
            {
                CategoryName = vm.CategoryName
            });

            return RedirectToAction(nameof(Index));
        }
        catch (Exception ex)
        {
            ModelState.AddModelError(string.Empty, ex.Message);
            return View(vm);
        }
    }
}
```

Cuando una acción necesita datos del usuario autenticado (no de un `id` recibido por parámetro), resuélvelos siempre desde la sesión actual — nunca aceptes un `staffId`/`id` por query string para "la cuenta o el perfil propio" — y evita volver a pedirle a un servicio datos que un método ya llamado en esa misma acción ya trae:

```csharp
[HttpGet]
public async Task<IActionResult> MyAccount()
{
    // Sin parámetros a propósito: siempre es la cuenta del usuario autenticado.
    var currentAccount = await _accountService.GetCurrentAccountAsync();
    if (currentAccount is null)
    {
        return NotFound("No fue posible identificar la cuenta del usuario autenticado.");
    }

    // El rol ya viene en la cookie de autenticación (Identity lo agrega al hacer login),
    // así se evita una segunda consulta a BD solo para obtener el rol.
    var roleName = User.FindFirstValue(ClaimTypes.Role) ?? string.Empty;

    var vm = new MyAccountViewModel
    {
        UserName = currentAccount.UserName ?? string.Empty,
        Email = currentAccount.Email ?? string.Empty,
        RoleName = roleName,
        IsActive = currentAccount.IsActive
    };
    return View(vm);
}
```

## ViewModel (Web)

```csharp
public class CreateCategoryViewModel
{
    [Required(ErrorMessage = "El nombre de la categoría es requerido")]
    [Display(Name = "Nombre de la categoría")]
    [StringLength(50)]
    public string CategoryName { get; set; } = string.Empty;
}
```

### Tipos numéricos: el tipo del ViewModel refleja el dato real (aprendido en TICKET-103 / PR #1)

Un campo numérico (resultado de un KPI, meta, salario…) se declara `decimal`/`decimal?`/`int` en el ViewModel, **nunca `string`**, aunque el objetivo sea controlar un mensaje de error. El reviewer lo rechazó en el PR #1: todos los indicadores manejan resultados numéricos para homologar cómo se miden, y un `string` en el ViewModel oculta eso, aunque una `[RegularExpression]` + `decimal.TryParse` en el controller impidan guardar texto. Además duplica la validación (regex + parseo) y obliga a cada módulo nuevo a recordar el truco.

Por qué existía la tentación: con un tipo numérico, si el usuario escribe texto ("abc"), el error lo genera el **model binding** de ASP.NET *antes* de las DataAnnotations, en inglés ("The value 'abc' is not valid for…"), y `[Required(ErrorMessage = ...)]` no lo controla.

Solución (PR #1, 2.º comentario del reviewer): el tipo numérico se queda, **no** se traducen mensajes de model binding en `Program.cs` (el reviewer rechazó esa lógica de presentación global; si algún día hace falta, hay que justificarla y ponerla en una clase independiente, con una sola línea de registro en `Program.cs`). En su lugar:

- Las reglas de negocio van como DataAnnotations en el ViewModel, con lenguaje ubicuo ("resultado", no "campo"/"valor").
- El caso "texto en un campo numérico" se evita desde la vista: `type="number" step="any"` en el `<input asp-for>`. El navegador no deja teclear letras y bloquea valores mal formados con su propio aviso; `step="any"` permite decimales. No pongas `data-val-number` a mano. Ojo: jquery-validate solo se carga en `Record/Edit.cshtml` (`_ValidationScriptsPartial`, línea 347); `Create.cshtml` no lo carga, así que la validación de cliente no es igual en ambas vistas (corregido el 2026-10-20; antes decía que no se cargaba en ninguna).

```csharp
[Required(ErrorMessage = "El resultado es requerido.")]
[Display(Name = "Resultado")]
public decimal? Result { get; set; }   // nullable para que [Required] aplique con el campo vacío
```

```html
<input asp-for="Result" type="number" step="any" class="form-control" />
```

Límite conocido: una petición manipulada fuera del navegador mostraría el mensaje por defecto en inglés ("The value 'abc' is not valid for…"). Es aceptado; no cambies el tipo del ViewModel a `string` para evitarlo.

## Vista de solo detalle/lectura (Web/Views)

Patrón real tomado de `DepartmentAdmin/DepartmentDetail.cshtml` — labels con `asp-for`, valores en `<input readonly disabled>`, y un `<div>` solo para el caso especial de un badge de estado:

```cshtml
<div class="row mb-3">
    <div class="col-md-4">
        <label asp-for="CategoryName" class="form-label fw-bold"></label>
    </div>
    <div class="col-md-8">
        <input type="text" class="form-control" value="@Model.CategoryName" readonly disabled />
    </div>
</div>

<div class="row mb-4">
    <div class="col-md-4">
        <label asp-for="IsActive" class="form-label fw-bold"></label>
    </div>
    <div class="col-md-8">
        @if (Model.IsActive)
        {
            <span class="badge bg-success fs-6">Activo</span>
        }
        else
        {
            <span class="badge bg-secondary fs-6">Inactivo</span>
        }
    </div>
</div>
```

---
