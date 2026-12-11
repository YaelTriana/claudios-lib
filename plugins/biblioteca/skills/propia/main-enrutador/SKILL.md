---
name: "main-enrutador"
description: "Índice/enrutador de skills de este repo (<proyecto>). Léela SIEMPRE primero, antes de cualquier otra acción en este proyecto — es el punto de entrada obligatorio que dirige a la skill específica correcta (crear/editar módulos, límites al operar git en esta carpeta, cierre de sesión, u otras que se agreguen después) y al cerebro de Obsidian para navegar el código. Úsala para cualquier tarea sobre este repo, sin importar si el usuario menciona la palabra 'skill' o no."
---

# Índice de skills — <proyecto>

Esta skill no resuelve nada por sí misma: es el mapa que dice cuál otra skill leer según la tarea. `CLAUDE.md` en la raíz del repo apunta aquí para que se lea siempre, en cualquier tarea, antes de escribir código o tocar git.

## Cómo usar este índice

1. Identifica qué tipo de tarea te están pidiendo (ver tabla abajo).
2. Lee **completa** la skill correspondiente antes de actuar — no actúes solo con la descripción de una línea de esta tabla.
3. Si la tarea cruza más de una categoría (ej. "crea el módulo X y súbelo en un PR"), lee todas las skills que apliquen, en el orden en que las vas a necesitar.
4. Si ninguna fila aplica y la tarea es sobre arquitectura/entidades/módulos ya existentes (no crear uno nuevo), ve directo al cerebro de Obsidian (`cerebro-obsidian/00 Home.md`) antes de asumir cómo funciona algo.
5. Esta tabla no es solo para el inicio de una tarea: la fila de cierre de sesión se revisa contra CADA mensaje del usuario en este repo, porque su disparador (una despedida) puede aparecer en cualquier momento, no solo al principio.

## Tabla de ruteo

| Si la tarea es... | Lee esta skill |
|---|---|
| Crear, editar o auditar un módulo (entidad, servicio, controller, ViewModel, vista, catálogo, CRUD nuevo) | `.claude/skills/nuevo-modulo-capas/SKILL.md` |
| Cualquier operación de `git` sobre esta carpeta: commit, push, merge, cambio de rama, resolver locks, recuperar commits, force-push, etc. | `.claude/skills/git-carpeta-sincronizada/SKILL.md` |
| Entender cómo funciona algo que ya existe en el código (una entidad, un flujo, una decisión de arquitectura) antes de tocarlo | `cerebro-obsidian/00 Home.md` (y desde ahí navega a la nota específica) |
| Atender un PR rechazado o con comentarios del reviewer ("me rechazaron el PR", "atiende los comentarios del PR #N") | `.claude/skills/pr-rechazado/SKILL.md` (y después las de módulos y git que indica) |
| Generar el walkthrough en PDF de una historia (capturas anotadas por escenario), **solo después de que `director-tecnico` la acepta** | `.claude/skills/walkthrough-historia/SKILL.md` |
| El usuario cierra la sesión de trabajo (dice "eso es todo" o variantes de despedida, no como parte de una instrucción) | `.claude/skills/cierre-sesion-actualizar-cerebro/SKILL.md` |

## Agentes disponibles (`.claude/agents/`; todos de solo lectura salvo `probador-pruebas`)

Flujo de una historia: **aplanar git** (ver "Regla de inicio de tarea") → implementación → `probador-pruebas` → `revisor-modulo` → `director-tecnico` → (si el Director acepta y el usuario lo pide) skill `walkthrough-historia`.

| Cuándo | Agente |
|---|---|
| Probar una historia implementada: xUnit de Domain y Application, y navegación real en localhost | `probador-pruebas` (escribe en `Domain.Tests/`, `Application.Tests/` y su reporte; su reporte pasa a `revisor-modulo`) |
| Revisar un módulo contra el estándar, DDD y la documentación del vault | `revisor-modulo` (entrega su informe a `director-tecnico`) |
| Validar el informe del revisor y emitir el veredicto final | `director-tecnico` (revisa toda la documentación técnica de `cerebro-obsidian/`) |
| Entender cómo funciona algo que ya existe | `explorador-cerebro` |
| Detectar violaciones de dependencias entre capas | `guardian-capas` |

El criterio del Director (rúbrica, decisiones vigentes, ejemplos y lecciones de PR rechazados) vive en `.claude/criterio-director/` y se alimenta con la skill `pr-rechazado`.

Calibración continua: cada PR real alimenta `.claude/criterio-director/set-calibracion.md` — los rechazados vía `pr-rechazado`; los aprobados sin cambios se agregan como control (revisor-modulo → director-tecnico sobre su diff) cuando el usuario lo pida.

Un subagente no puede invocar a otro: tras `revisor-modulo`, la conversación principal debe pasar su informe completo a `director-tecnico`.

## Regla de inicio de tarea: aplanar git (paso 0 de todo el flujo)

Antes de empezar cualquier tarea nueva, "aplanar git" significa dejar la feature al día con `<rama-principal>` y recién entonces crear la rama de la actividad. Lee `git-carpeta-sincronizada` (reglas de ramas feature, paso 0) y sigue:

1. Revisa el estado (`GIT_OPTIONAL_LOCKS=0 git status`). Si hay un merge a medias, dilo al usuario y pregunta si se termina o se aborta; no lo adivines.
2. `git fetch origin` y `git log --oneline origin/feature/<nombre>..origin/<rama-principal>`. Si no lista commits, la feature ya está al día.
3. Si lista commits: parado en `feature/<nombre>`, `git merge origin/<rama-principal>`. En los conflictos, la versión de `<rama-principal>` prevalece siempre, sean mecánicos o de diseño (decisión del usuario); después compila toda la solución y adapta el código de la feature que use una API que `<rama-principal>` reemplazó (pasó en TICKET-110 con `StaffItem.ForPositionChange`).
4. El commit del merge y el push de la feature se hacen solo con permiso explícito del usuario en ese momento.
5. Crea la rama de la actividad desde la feature recién subida: `git checkout -b <TICKET>-descripcion origin/feature/<nombre>`. Antes, confirma que `git log origin/feature/<nombre>..HEAD` esté vacío.
6. Si la actividad no pertenece a una feature, el equivalente es crearla desde `origin/<rama-principal>` recién traída.

## Python en este equipo

Los scripts de las skills se corren con `python` (o `py`), **no** `python3`: en este equipo `python3` es el acceso directo de la Microsoft Store y falla con "no se encontró Python", aunque Python esté instalado. No concluyas que no hay Python sin probar `python` y `py`.

## Mantenimiento de este índice

Cuando se agregue una skill nueva a `.claude/skills/`, agrégala también a la tabla de arriba en la misma sesión — este archivo solo sirve si se mantiene actualizado. Si detectas una skill en la carpeta que ya no está en esta tabla, dilo en vez de ignorarlo.

## Regla transversal a todas las skills de este repo

Ninguna skill de este proyecto autoriza a hacer `git commit` o `git push` por iniciativa propia. Cada una lo repite en su propio contexto, pero la regla es una sola: se pide permiso explícito en el momento, no se asume por una instrucción genérica anterior en la conversación.
