# Tarea en rama hasta PR y limpieza

Ritual de inicio (status, fetch, pull, rama tipo/nombre), commits durante la tarea, PR, merge desde GitHub, borrar rama, volver a main con pull e instalar dependencias nuevas si cambió package.json.

**Cuándo usarlo:** En cualquier repo de equipo: empezar cada tarea en limpio y cerrarla completa sin dejar ramas sueltas.

**Origen:** propia

## Pasos

1. Inicio limpio: git status, fetch, pull en main y crear rama tipo/nombre-corto — `git-workflow-protocol`, `flujo-git-y-github`
2. Guardar cambios con commits pequeños (en PowerShell, varios -m) — `git-workflow-protocol`
3. Push y abrir el Pull Request — `git-workflow-protocol`
4. Merge y borrar la rama desde GitHub (lo hace el usuario) — `flujo-git-y-github`
5. Volver a main, pull y npm install si hay dependencias nuevas — `git-workflow-protocol`, `flujo-git-y-github`

Las skills de cada paso están en `skills/<clase>/<id>/` (ver index.json).

## Fuentes copiadas

- `fuentes/proyecto-CLAUDE.md`
