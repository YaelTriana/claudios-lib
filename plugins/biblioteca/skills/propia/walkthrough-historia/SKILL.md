---
name: "walkthrough-historia"
description: "Genera el walkthrough en PDF de una historia <TICKET> de <proyecto>: capturas reales anotadas del recorrido del usuario final, una sección por escenario de aceptación. Se corre SOLO después de que director-tecnico acepta la historia (aprobado o aprobado con observaciones) y el usuario lo pide. Úsala con frases como 'haz el walkthrough de <TICKET>', 'genera el PDF de la historia'. NO la uses antes del veredicto del Director ni para documentación técnica de código."
---

# Walkthrough de una historia (PDF con capturas)

Flujo: implementación → `probador-pruebas` → `revisor-modulo` → `director-tecnico` → **walkthrough** (esta skill). No empieces si el Director rechazó la historia.

## Antes de empezar
1. Reúne: número y rama de la historia, y sus escenarios de aceptación (si faltan, pídelos al usuario; no inventes).
2. **Dile al usuario qué escenarios no se podrán mostrar con los datos del seed** (`Infrastructure/Seed/IdentitySeeder.cs` y `CatalogSeeder.cs`: 4 colaboradores activos con cuenta: Administrador, Staff, Supervisor, Gerente) y cómo se cubrirán (prueba automática, etc.). Espera su visto bueno antes de seguir.

## Reglas
1. **No toques datos del usuario.** Crea una base aparte `AppWalkthrough<ticket>` en su SQL Server local: `dotnet ef database update --project Infrastructure/Infrastructure.csproj --startup-project Web/Web.csproj --connection "<cadena a esa base>"`. Levanta la app con `ConnectionStrings__Local` apuntando a ella (`ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS=http://localhost:<puerto>`, `dotnet run --no-launch-profile`). Nunca `AppDev`.
2. Credenciales del seed solo por variables de entorno (`~/.<proyecto>-e2e/env.sh`: `APP_ADMIN_EMAIL`, `APP_PASS`, `APP_STAFF_EMAIL`, `APP_STAFF_PASS`); no las escribas en guiones ni en el PDF.
3. Navega la app real con Playwright; espacio de trabajo en `~/.<proyecto>-e2e/` (fuera del repo). Nada de pantallas simuladas ni datos inventados. La preparación (bajas, altas, intentos fallidos) también se hace por la UI, sin capturas.
4. Una sección por escenario, con el criterio en una frase. Por escenario solo: el formulario con el dato clave, el resultado/mensaje, y la pantalla que prueba el efecto. Omite login, detalles previos y modales de confirmación salvo que sean el punto.
5. Cada captura lleva recuadro rojo numerado sobre el elemento relevante y, debajo, una línea por número. Una nota solo si su marcador es visible en la captura.
6. Si un escenario no se puede mostrar, dilo en la portada y cómo se cubre; no lo inventes.
7. Portada breve en la primera página: rama, rol del recorrido, entorno, escenarios, no incluido, desviaciones o límites conocidos. Sin documentación técnica.
8. PDF en `documentation/Walkthrough_GI-<n>_<nombre>.pdf` (HTML + impresión con Edge headless). Revísalo y envíalo con `SendUserFile`. Borra el HTML intermedio.
9. Al terminar: detén el servidor y pregunta al usuario si borras la base `AppWalkthrough<ticket>`; bórrala solo si dice que sí.
10. **Sin commit ni push** del PDF, guiones ni capturas: son tooling local (no van al PR).

## Scripts de referencia (calcados del walkthrough de TICKET-110)
- `scripts/ejemplo-walkthrough.mjs`: Playwright con anotaciones (`shot(page, escenario, título, caption, [{loc, note}])`), preparación por UI y escenarios. Cópialo a `~/.<proyecto>-e2e/<ticket>.mjs` y adáptalo.
- `scripts/ejemplo-pdf.mjs`: arma el HTML (portada + secciones) a partir de `meta.json`.

## Lecciones (cosas que ya fallaron)
- Marca elementos con un atributo `data-ann`, **no** cambiando su `id`: sobrescribir el id rompe los selectores siguientes (`#btn...`).
- Si el elemento a anotar queda fuera de la ventana, el marcador no se ve: no listes una nota para él o captura otra vista.
- Anota la etiqueta (`.badge`) y no la celda completa.
- Selectores útiles: `tr[data-staff-row]` con `a[title="Dar de baja"]` / `a[title="Reingresar"]`; `#btnOpenConfirmTerminateStaff` → `#btnConfirmTerminateStaff`; `#btnOpenConfirmRehireStaff` → `#btnConfirmRehireStaff`; `#btnOpenResetPasswordConfirm` → `#confirmResetPasswordModal button[type=submit]`; login `#Email`/`#Password`; alta desde "Registrar empleado" (ver `scripts/ejemplo-walkthrough.mjs`).
- En Git Bash, `rm -rf` puede quedar bloqueado por el hook de seguridad: usa un directorio de salida nuevo, o PowerShell `Remove-Item -Confirm:$false` solo para el HTML intermedio.
- Edge: `--print-to-pdf` funciona mejor lanzado con PowerShell `Start-Process ... -Wait` y ruta con `file:///`. No hay `pdftoppm`: revisa las capturas con `Read` y la maquetación renderizando el HTML con Playwright (`emulateMedia print`).
- Borrar la base de prueba: `ALTER DATABASE ... SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE ...` con `sqlcmd -S localhost -d <rama-principal> -E -C`, tras detener la app.
- Las fechas de baja/reingreso se calculan relativas a hoy (baja = hoy−2, reingreso = hoy−1) para que la baja sea efectiva.
