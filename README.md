# Claudios lib

**English** · [Español](#español)

A library of Claude Code skills, agents, tested workflows and **mode packs** to start projects, plus a **librarian** skill that recommends what to use.

> **Note:** the skills and their content are written in **Spanish**. Claude understands them and answers in your language.

Open [`docs/estantes.html`](docs/estantes.html) to browse the catalog as bookshelves.

## Install

In Claude Code:

```
/plugin marketplace add YaelTriana/claudios-lib
/plugin install biblioteca@claudios-lib
```

Then ask Claude: *"bibliotecario, which skills do I have for a FastAPI API?"* or *"start a project in tutor mode"*.

## What's inside

| Part | What it is |
|---|---|
| `bibliotecario` (librarian) | Reads `index.json`, recommends 1 to 5 entries and starts or closes projects with a mode pack |
| Mode packs | `experimental` (idea → plan → mockup → build), `scrum` (story → branch → QA → PR) and `tutor` (you write the code; Claude explains and reviews) |
| Own skills and agents | Architecture, backend, frontend, security, git, QA, PWA, Flutter, .NET and more |
| Workflows | Sequences of skills and agents tested in real projects |
| `TERCEROS.md` | Recommended third-party skills, linked to their source only |

## Start a project without Claude

```
python plugins/biblioteca/_herramientas/paquete.py arrancar tutor "./my-project" --valor proyecto=Habits --valor tema=Rust \
  --valor stack=Rust --valor comando-test="cargo test" --valor comando-lint="cargo clippy"
```

It never overwrites: if files already exist, it exits with code 2 and lists the conflicts.

---

## Español

Biblioteca de skills de Claude Code en español: skills, agents, workflows probados y **paquetes por modo** para arrancar proyectos, con un **bibliotecario** que te recomienda qué usar.

Abre [`docs/estantes.html`](docs/estantes.html) para ver el catálogo como estantes.

### Instalar

```
/plugin marketplace add YaelTriana/claudios-lib
/plugin install biblioteca@claudios-lib
```

Después pídele a Claude: *"bibliotecario, ¿qué skills tengo para una API en FastAPI?"* o *"arranca un proyecto en modo tutor"*.

### Qué trae

| Parte | Qué es |
|---|---|
| `bibliotecario` | Lee `index.json`, recomienda 1 a 5 fichas y arranca o cierra proyectos con un paquete |
| Paquetes por modo | `experimental` (idea → plan → mockup → construir), `scrum` (historia → rama → QA → PR) y `tutor` (tú escribes el código; Claude explica y revisa) |
| Skills y agents propios | Arquitectura, backend, frontend, seguridad, git, QA, PWA, Flutter, .NET y más |
| Workflows | Secuencias de skills y agents ya probadas en proyectos reales |
| `TERCEROS.md` | Skills de terceros recomendadas, solo con enlace a su fuente |

### Arrancar un proyecto sin Claude

```
python plugins/biblioteca/_herramientas/paquete.py arrancar tutor "./mi-proyecto" --valor proyecto=Habitos --valor tema=Rust \
  --valor stack=Rust --valor comando-test="cargo test" --valor comando-lint="cargo clippy"
```

Nunca sobrescribe: si ya existen archivos, sale con código 2 y la lista de conflictos.

---

## Structure / Estructura

```
.claude-plugin/marketplace.json     marketplace catalog / catálogo del marketplace
plugins/biblioteca/
  .claude-plugin/plugin.json         plugin manifest / manifiesto
  skills/bibliotecario/              librarian skill / skill principal
  skills/propia/<id>/                skills, agents, rules / skills, agents y reglas
  paquetes/paquete-<modo>/           mode packs / plantillas por modo
  workflows/<id>/WORKFLOW.md         tested workflows / secuencias probadas
  index.json                         catalog / catálogo de fichas
  _herramientas/paquete.py           start / close projects
docs/estantes.html                   visual catalog / catálogo visual
```

## Third-party / Terceros

Third-party skills are not included; see [`TERCEROS.md`](TERCEROS.md) for source and license. / Las skills de terceros no vienen en este repo; ver [`TERCEROS.md`](TERCEROS.md).

## License / Licencia

[MIT](LICENSE)
