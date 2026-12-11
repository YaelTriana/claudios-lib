---
name: bibliotecario
description: Recomienda skills, agents y workflows de esta biblioteca según el proyecto, stack o tarea, y arranca o revisa al cierre un proyecto con un paquete por modo (experimental, scrum, tutor). Úsala al empezar o terminar un proyecto y antes de crear una skill nueva.
---

# Bibliotecario

Consulta el catálogo `${CLAUDE_PLUGIN_ROOT}/index.json` y recomienda qué skills, agents, reglas o workflows reutilizar.

Las rutas `ruta_copia` del índice son relativas a `${CLAUDE_PLUGIN_ROOT}`. Los workflows (secuencias de skills y agents ya probadas) están en `workflows/<id>/WORKFLOW.md`.

## Cuándo usarla
- Al iniciar un proyecto o tarea: "¿qué skills hay para X?".
- Antes de escribir una skill nueva, para no duplicar.
- Cuando otro agente necesita saber dónde está una skill y si es reutilizable.

## Catálogo
`index.json` tiene `fichas[]` con:
| Campo | Valores |
|---|---|
| id, nombre | kebab-case / nombre visible |
| tipo | `skill` \| `agent` \| `regla` \| `workflow` \| `paquete` |
| categoria, dominio | texto |
| stack | lista de tecnologías |
| origen.clase, origen.ruta_copia | `propia` \| `terceros`; ruta relativa al plugin |
| dependencias | lista |
| reutilizable | `alta` \| `media` \| `baja` |
| cuando_usarla, descripcion | texto |
| solo_referencia, fuente_externa, fuente_url | solo terceros: no vienen incluidas, se instalan desde su fuente |
| pasos | solo workflows: `[{orden, paso, usa:[ids]}]` |
| modo, workflow, skills, agents, placeholders | solo paquetes |

## Procedimiento
1. Lee `index.json` completo.
2. Extrae de la petición: stack, dominio, tipo de tarea.
3. Si la petición describe un proceso (ciclo de historia, git, QA, orquestación), busca primero en la categoría `Workflows`.
4. Puntúa cada ficha: stack y dominio > `cuando_usarla` > categoría. Prioriza `reutilizable: alta` y clase `propia`.
5. Devuelve 1 a 5 recomendaciones: nombre, por qué encaja (1 línea) y dependencias. Si es de terceros, da su `fuente_url`.
6. Si nada encaja, dilo y sugiere crear una skill nueva en la categoría más cercana.

## Arrancar proyecto (paquetes)
| Paquete | Para | Ejecución |
|---|---|---|
| `paquete-experimental` | Proyecto nuevo y propio: idea, entrevista, plan, mockup, construcción. Git solo cuando el usuario lo pide | Directa |
| `paquete-scrum` | Trabajo con historias y tickets: rama por ticket, QA, PR con permiso | Subagentes (implementador + revisor por tarea) |
| `paquete-tutor` | Aprender un lenguaje, framework o arquitectura; el usuario escribe el código | Directa |

1. Pregunta el modo (muestra la tabla), la carpeta destino y el stack.
2. Pide los valores de los `placeholders` del paquete (sin `<>`).
3. Elige 1 a 5 skills extra del índice según el stack (`--extra`), sin repetir las del paquete.
4. Corre:
   `python "${CLAUDE_PLUGIN_ROOT}/_herramientas/paquete.py" arrancar <paquete> "<destino>" --valor clave=valor ... --extra <id> ...`
5. Código 2 = conflictos (ya existe `CLAUDE.md`, `.claude/...`): no se escribió nada; muestra la lista y pregunta. Código 1 = faltan valores o no existe el paquete.
6. Responde con una tabla breve: pendientes arriba (conflictos, omitidos), luego lo copiado.

## Cerrar proyecto
1. `python "${CLAUDE_PLUGIN_ROOT}/_herramientas/paquete.py" cerrar "<proyecto>"` → `nuevas`, `modificadas`, `iguales`.
2. Muestra `nuevas` y `modificadas` (pendientes arriba). Las `modificadas` nunca se sobrescriben.
3. Para guardar las nuevas en tu propia biblioteca, clona el repo y usa `--raiz <tu clon>/plugins/biblioteca ... --guardar <id>`. Nunca guardes dentro de `${CLAUDE_PLUGIN_ROOT}`: se reemplaza al actualizar el plugin.

## Reglas
- Fichas de terceros (`solo_referencia: true`): no vienen en el plugin; recomienda su fuente y su licencia.
- No inventar skills que no estén en el índice.
- Respuesta breve, en lista.
