---
description: Commit, push y PR del ticket
---
Cierre del ticket con `wf-git-tarea-rama-pr` y `git-carpeta-sincronizada` / `git-workflow-protocol`:
1. Comprueba que `/qa` terminó con veredicto aceptado; si no, detente.
2. `git status` y `git diff`; propone commits pequeños con mensaje `<TICKET>: ...`.
3. Push de la rama `<TICKET>-descripcion` y PR hacia `<rama-principal>`: <regla-push-libre> Nunca push directo a `<rama-principal>` ni `--force`.
4. Merge y borrado de rama los hace el usuario (`flujo-git-y-github`); después vuelve a `<rama-principal>` y `git pull`.
5. Si rechazan el PR: `pr-rechazado`.
