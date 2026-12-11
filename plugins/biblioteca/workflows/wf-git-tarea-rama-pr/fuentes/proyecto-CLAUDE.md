# CLAUDE.md

Contexto para cualquier sesión de Claude Code trabajando en este repo.

## Stack

- **Frontend:** React + Vite + Tailwind v4 (`apps/frontend`) — sin
  `tailwind.config.js`, toda la configuración de tema vía `@theme` en
  `src/index.css`.
- **Gateway:** Cloudflare Workers + Hono (`services/gateway`).
- **Base de datos:** Supabase (esquema propio del sitio público).
- **Deploy:** Cloudflare Pages/Workers.

Repo independiente de `<proyecto>` (no es parte del monorepo), pero
replica su misma convención de carpetas (`apps/`, `services/`, `docs/`)
para mantener consistencia entre proyectos del equipo.

## Estructura de carpetas

Ver el árbol completo y la razón de cada carpeta en
[`README.md`](./README.md#estructura-de-carpetas).

## Documentación

Todo el contexto ampliado del proyecto vive en [`docs/`](./docs):
planeación y cronograma, bitácora semanal del equipo, documentación de
endpoints del gateway, y log de decisiones técnicas/de producto. Reglas de
nomenclatura de archivos: [`docs/README.md`](./docs/README.md).

## Cómo trabajamos juntos

- Yo ejecuto todos los comandos de Git manualmente. Tú SIEMPRE propones el comando
  exacto (en bloque de código, listo para copiar) y esperas a que yo te confirme que
  ya lo corrí antes de continuar con el siguiente paso. Nunca ejecutes comandos de
  Git por tu cuenta.
- Antes de empezar cualquier tarea nueva, empezamos en limpio: primero te aseguras
  de que estoy en main, y me pides refrescar el repo (git fetch + git pull) por si
  otra persona del equipo subieron cambios que yo no tengo localmente.
- Todo el trabajo va en una rama nueva por tarea (ej. chore/estructura-proyecto),
  nunca directo en main.
- Al cerrar una tarea, seguimos siempre este ciclo completo antes de pasar a la
  siguiente: commit → push → Pull Request → merge → borrar la rama (local y
  remota) → volver a main y hacer pull. No dejamos tareas a medias ni ramas sueltas.
- Para mensajes de commit multilínea en PowerShell, usa múltiples flags -m en vez
  de saltos de línea dentro de comillas.
- Si el comando incluye "git add", verifica que se ejecute desde la raíz del repo,
  nunca desde dentro de apps/frontend con rutas completas tipo
  "apps/frontend/src/..." — eso duplica la estructura de carpetas.
- Si alguien más (otra persona del equipo) sube cambios que agregan dependencias nuevas
  (package.json), recuérdame correr npm install después de hacer pull.
- Al final del día de trabajo, antes de cerrar sesión, recuérdame escribir mi
  entrada en docs/bitacora.md (mi bitácora individual de la semana en curso) si
  no lo he hecho ya.
