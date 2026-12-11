# Paquete scrum member

Enrutador, aplanar git, implementación por capas con un subagente implementador y un revisor por tarea, QA probador → revisor → director, PR con o sin permiso (lo eliges al arrancar) y manejo de PR rechazados. Comandos /historia, /qa y /pr.

**Modo:** scrum

**Cuándo usarlo:** En proyectos de trabajo con historias y tickets: cada tarea en su rama, QA por agentes antes de cerrar y PR solo con permiso explícito.

**Workflow:** `wf-ciclo-historia`

## Skills

- `main-enrutador`
- `git-carpeta-sincronizada`
- `git-workflow-protocol`
- `flujo-git-y-github`
- `nuevo-modulo-capas`
- `walkthrough-historia`
- `pr-rechazado`
- `cierre-sesion-actualizar-cerebro`

## Agents

- `explorador-cerebro`
- `guardian-capas`
- `probador-pruebas`
- `revisor-modulo`
- `director-tecnico`

## Placeholders

- `<proyecto>`
- `<stack>`
- `<ruta-repo>`
- `<rama-principal>`
- `<TICKET>`
- `<puerto>`

## Plantilla

- `.claude/commands/historia.md`
- `.claude/commands/pr.md`
- `.claude/commands/qa.md`
- `.claude/settings.json`
- `CLAUDE.md`

Arrancar: `python _herramientas/paquete.py arrancar paquete-scrum "<destino>" --valor clave=valor ...`
