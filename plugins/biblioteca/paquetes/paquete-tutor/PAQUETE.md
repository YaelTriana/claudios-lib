# Paquete tutor

Claude explica el concepto, propone un paso pequeño y revisa tu código sin reescribirlo. Estilo Learning, comandos /paso, /revisar y /commit, agents tutor y revisor. Ejecución directa.

**Modo:** tutor

**Cuándo usarlo:** Para aprender un lenguaje, framework o tema de arquitectura construyendo un proyecto de práctica donde tú escribes el código.

**Workflow:** `—`

## Skills


## Agents


## Placeholders

- `<proyecto>`
- `<tema>`
- `<stack>`
- `<comando-test>`
- `<comando-lint>`

## Plantilla

- `.claude/agents/revisor.md`
- `.claude/agents/tutor.md`
- `.claude/commands/commit.md`
- `.claude/commands/paso.md`
- `.claude/commands/revisar.md`
- `.claude/settings.json`
- `CLAUDE.md`
- `docs/plan.md`

Arrancar: `python _herramientas/paquete.py arrancar paquete-tutor "<destino>" --valor clave=valor ...`
