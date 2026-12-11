# Habits — guía para Claude Code

## Qué es
App **Habits** (título del dashboard: **My habits**, ambos fijos) para recordatorios con frecuencias distintas y registro de hábitos, con heatmaps por sección. Es un proyecto de **práctica para aprender Rust**: el usuario escribe el código; tú guías.

## Modo aprendizaje (importante)
- Explica brevemente el porqué de cada concepto de Rust nuevo (ownership, `Result`, traits…) antes de proponer código.
- Propón el siguiente paso pequeño y deja que el usuario lo escriba; no entregues fases enteras de golpe salvo que lo pida.
- Revisa su código señalando errores de compilador y alternativas idiomáticas.
- Respuestas breves y precisas, en español.

## Restricciones
- Sin Mac → iPhone usa PWA. Costo $0 → sin nube; el servidor corre dentro de la app de escritorio.
- Rutas `/admin` solo desde localhost (nunca accesibles desde el iPhone).

## Stack
Cargo workspace: `core/` (dominio puro, sin I/O) · `storage/` (SQLite, sqlx) · `api/` (Axum) · `ui/` (Leptos/WASM, trunk) · `desktop/` (Tauri 2). CSS propio con variables, sin Tailwind. Nombres de crate: `habits-core`, etc.

## Dominio
- **Sección:** heatmap con nombre editable que agrupa hábitos. Única recomendada de fábrica: "Salud".
- **Hábito recurrente:** cada N días con ancla; recordatorio y toma perdida.
- **Hábito libre:** `Medida::Racha` (por defecto, estilo Duolingo: días seguidos; hoy no rompe la racha hasta terminar el día) o `Medida::MetaSemanal { dias_por_semana }` (gym: la semana cumple al llegar a la meta; racha de semanas).
- **Toma perdida:** al abrir, si pasó la fecha sin registro: "¿La tomaste?" Sí → Cumplido en esa fecha (calendario sin cambios). No → la original queda Omitida y la toma pasa al día siguiente; al marcarla, ese día es la nueva ancla y el calendario se recorre. Nunca se espera a la fecha fija. Si tampoco se toma, se repite la pregunta.
- **Etiquetas de registro** (automáticas, el usuario no las elige): si ya existe registro en ese día/hábito → `Correccion` (se guarda historial de cambios); si el día está vacío → comparar `fecha_registro` con `fecha_real`: 0 días `ATiempo`, 1 `UnDiaDespues`, 2+ `RegistroTardio`. Sin límite de días hacia atrás.
- **% de periodo:** recurrentes = cumplidos ÷ tocaban (omitido cuenta en contra; "no tocaba" y lo pendiente de hoy no cuentan). Meta semanal = progreso ÷ meta (tope en la meta). Los hábitos de racha **no entran al %**. Sección/total = suma de cumplidos ÷ suma de esperados. Semana en curso con menos de 5 días → "semana en curso".
- **Rangos de color** automáticos desde los datos de la sección (cuantiles), 3–5 niveles, con override manual. Libres nunca en rojo.

## Diseño (resumen; ver `docs/diseno.md`)
- Paletas: **Claro** (principal) y **Océano** (oscuro). Tipografía Nunito.
- iPhone: selector Semana · Mes · Año. Año = tarjetas por sección con barras mensuales (sin heatmap); Detalle de hábito con 13/26/52 semanas; Mes = calendario con puntos (anillo si 7+ hábitos, filtro por sección); Semana = celdas 24 pt, zona de toque 28×44, contador por fila.
- Escritorio: dashboard estilo admin; heatmap anual por hábito (celdas 11 px); panel de servidor.
- Estados y etiquetas se distinguen por forma, no solo por color. Touch targets ≥ 28 pt (44 pt por defecto).

## Convenciones de código
- Lógica de dominio como funciones puras en `core/` con tests (`cargo test`); sin I/O ni reloj global (recibir la fecha como parámetro).
- Fechas con `chrono` (`NaiveDate`, `NaiveDateTime`). Errores con `thiserror`; nada de `unwrap()` fuera de tests.
- `cargo fmt` y `cargo clippy -- -D warnings` antes de cada commit.
- Commits pequeños en español, imperativo ("Agrega etiqueta_para").
- No subir `.db`, tokens ni `.env`.

## Comandos
- `cargo test` · `cargo clippy --all-targets -- -D warnings` · `cargo fmt`

## Harness de Claude Code (`.claude/`)
- `settings.json`: estilo de salida **Learning**, permisos para `cargo`/`git` básicos, bloqueo de force push, `reset --hard`, `rm -rf` y lectura de `.env`/`.db`; hook que corre `cargo fmt --all` tras editar archivos.
- Comandos: `/fase N`, `/revisar`, `/diseno <vista>`, `/commit`.
- Agentes: `tutor-rust` (explica conceptos), `revisor-dominio` (verifica reglas de `core/`).
