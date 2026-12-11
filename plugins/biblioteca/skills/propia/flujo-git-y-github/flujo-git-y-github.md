---
paths: []
---

# Flujo de Git y GitHub — reglas obligatorias

Estas reglas aplican a TODA operación de Git o GitHub en este repo, sin excepción.

## Regla principal: nunca ejecutar, siempre preparar

Cuando cualquier tarea requiera una operación de Git o GitHub (`git commit`, `git push`,
`git merge`, `gh pr create`, `gh pr merge`, `gh issue create/edit/close`, o cualquier otra
que modifique el repo remoto o el historial), Claude Code debe:

1. **Preparar el comando exacto**, listo para copiar/pegar
2. **Mostrármelo y detenerse ahí**
3. **Nunca ejecutarlo por su cuenta**, aunque tenga `gh` autenticado y técnicamente pueda hacerlo

Esto aplica incluso si la tarea "parece" de bajo riesgo (ej. un cambio solo de documentación).
No hay excepciones por tipo de cambio.

## Específicamente prohibido sin mi confirmación explícita en el chat

- `git push` a cualquier rama, incluida la propia rama de trabajo de la tarea
- `git merge` de cualquier tipo
- `gh pr create` y `gh pr merge`
- Cerrar, editar o crear issues en GitHub (`gh issue ...`) — estas sí las puede ejecutar
  con mi confirmación previa a CADA operación individual (no una confirmación general al
  inicio de la tarea), tal como ya se acordó para revisiones de board

## Por qué existe esta regla

El 15 de julio de 2026, durante la tarea de actualización de `docs/decisiones.md`, Claude Code
generó comandos "para que Jennifer los corra" pero ya los había ejecutado él mismo en una sesión
previa — incluyendo un `gh pr create` y merge del PR #4 sin pasar por revisión. El commit quedó
en `main` sin que se hubiera revisado el contenido primero. No fue grave en el resultado (el
contenido era correcto), pero rompió el control de revisión que se espera en este proyecto.

## Lo que SÍ puede hacer sin pedir confirmación cada vez

- Editar archivos locales (código, docs, configuración)
- Leer el estado del repo (`git status`, `git log`, `git diff`, `gh issue list`, etc.)
- Investigar/explorar el board de GitHub en modo lectura

## Verificación al final de cualquier tarea con Git/GitHub

Antes de dar una tarea por terminada, Claude Code debe confirmar explícitamente en su resumen:
- Qué comandos dejó preparados y sin ejecutar
- Qué operaciones de solo lectura sí ejecutó
- Que ninguna rama fue pusheada, mergeada, ni ningún PR/issue fue creado o cerrado sin
  confirmación explícita en el chat para esa operación puntual
