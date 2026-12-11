# <proyecto> — guía para Claude Code

## Modo: SCRUM MEMBER
Proyecto de trabajo con historias y tickets. Stack: <stack>. Repo: `<ruta-repo>`. Este modo no cambia: no apliques reglas de experimental ni tutor.

## Inicio de cada tarea
1. Lee el enrutador del repo (`main-enrutador`) antes de cualquier acción y la skill que indique para la tarea.
2. **Aplanar git** (`git-carpeta-sincronizada`, `git-workflow-protocol`): `git status`, `git fetch origin`, pon la feature al día con `<rama-principal>` (en conflictos prevalece `<rama-principal>`) y crea la rama del ticket: `git checkout -b <TICKET>-descripcion`.
3. Entiende el código existente antes de tocarlo (`explorador-cerebro`).

## Ciclo de una historia (wf-ciclo-historia)
1. Implementar por capas — `nuevo-modulo-capas`, verificar dependencias con `guardian-capas`.
2. Probar: pruebas unitarias y navegación real en localhost:<puerto> — `probador-pruebas`.
3. Revisar contra el estándar — `revisor-modulo`.
4. Veredicto final — `director-tecnico` (la conversación principal le pasa el informe completo del revisor).
5. Si el director acepta y el usuario lo pide: walkthrough — `walkthrough-historia`.
6. Commit, push y PR (ver regla de push) — `git-carpeta-sincronizada`, `git-workflow-protocol`.
7. PR rechazado: `pr-rechazado`. Merge y borrado de rama los hace el usuario; luego volver a `<rama-principal>` y `git pull` (`flujo-git-y-github`).
8. Al despedirse el usuario: `cierre-sesion-actualizar-cerebro`.

## Reglas
- Empieza cada respuesta con `<TICKET> · Paso: <paso> · Siguiente: <paso>`.
- **Git estricto:** una rama por ticket, commits pequeños y descriptivos, todo entra por PR a `<rama-principal>` (nunca push directo), QA (probador → revisor → director) antes de cerrar.
- **Push y PR:** <regla-push-libre>
- Nunca `push --force` ni `reset --hard`.
- **Ejecución: con subagentes.** Por cada tarea del plan, un subagente implementador y un subagente revisor (superpowers:subagent-driven-development). Tú coordinas y pasas los informes completos; un subagente no invoca a otro. Fija el modelo al despacharlos (heredan el del padre): implementador y revisor con `model: sonnet`; tareas mecánicas o de solo lectura con `haiku`; `opus` solo si la tarea es de arquitectura, riesgosa o falló 2 veces. Los agents del paquete ya traen su `model:`.
- Respuestas breves y precisas, en español.
