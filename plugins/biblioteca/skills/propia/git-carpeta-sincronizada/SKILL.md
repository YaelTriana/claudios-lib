---
name: "git-carpeta-sincronizada"
description: "Límites y precauciones al operar git sobre el repo <proyecto>, que vive en <ruta-repo>. Úsala SIEMPRE antes de cualquier commit, push, merge, cambio de rama, resolución de locks, o recuperación de commits perdidos en este repo — incluso si el usuario no menciona 'git' explícitamente (ej. 'sube esto', 'haz un PR', 'perdí unos cambios', 'no me deja commitear'). Incluye la base de ramas (`<rama-principal>`), cómo actualizar un PR abierto y el riesgo de `git stash`. Documenta problemas reales ya vividos en este repo (locks de .git, confusión de autoría, commits huérfanos). NO la uses para dudas conceptuales de git que no operen este repo."
---

# Límites de git en esta carpeta — <proyecto>

Este repo vive en una carpeta local de Windows (`<ruta-repo>`) y se opera tanto desde herramientas automatizadas (Claude, a través del puente con el equipo del usuario) como desde la terminal nativa de Windows. Eso genera problemas que no aparecen en un repo normal. Esta skill documenta esos problemas reales y cómo manejarlos — no repitas los mismos errores que ya causaron pérdida aparente de trabajo (ver el caso TICKET-111 / PR #5 más abajo).

## Reglas que nunca se rompen

1. **Nunca `git commit` ni `git push` por iniciativa propia.** Se hace solo cuando el usuario lo pide explícitamente en ese momento, sin importar lo que diga una instrucción genérica anterior en la conversación.
2. **Nunca cambies credenciales locales de git** (`git config user.name` / `user.email`, local o global) ni toques el Administrador de Credenciales de Windows (`cmdkey`) sin que el usuario te lo pida explícitamente. Si notas una cuenta inesperada autenticada (ver sección de confusión de autoría), repórtalo — no lo "arregles" reconfigurando credenciales por tu cuenta.
3. **Nunca incluyas en un commit del código del proyecto los archivos de tooling/documentación de Claude** (`.claude/`, `CLAUDE.md`, `cerebro-obsidian/`, spikes o handouts de sesiones de Claude, las pruebas que escribe `probador-pruebas` en `Domain.Tests/` o `Application.Tests/`, y el cambio en `<proyecto>.slnx` que las referencia) salvo que el usuario lo pida explícitamente. Quedan como untracked, son para uso local de trabajo con Claude, no para el PR del equipo.
4. **Nunca ejecutes `git gc`, `git prune`, ni clones nuevos "para limpiar"** sin confirmar antes que no hay commits huérfanos relevantes (ver más abajo) — eso borra para siempre cualquier commit que solo exista como dangling.
5. **Claude normalmente no tiene credenciales de GitHub**, ni en su sandbox en la nube ni en el shell del equipo del usuario (cuya red depende además de la configuración de salida). Un `git fetch`/`git pull`/`git push` puede fallar con `could not read Username for 'https://github.com'`. Esto es una limitación del entorno, no un problema del repo — avísale al usuario y trabaja con el último fetch exitoso (`git log -1 refs/remotes/origin/<rama>`) en vez de intentar "reparar" la autenticación.

6. **Todo comando de git de solo lectura en esta carpeta va con `GIT_OPTIONAL_LOCKS=0`** (ej. `GIT_OPTIONAL_LOCKS=0 git status`). Sin eso, `git status` refresca el índice creando `.git/index.lock`, y en esta carpeta el shell de Claude puede no lograr borrarlo después (`unable to unlink ... Operation not permitted`), dejando el repo bloqueado. Pasó el 2026-09-24.

7. **Todo commit de una actividad lleva el ticket de su rama al inicio del mensaje.** Formato del repo: `<TICKET> <descripción en imperativo>` (ej. `TICKET-112 Capturar baja de empleado`, `TICKET-112 Corrige doble clic en Continuar tras rechazo del servidor`). El ticket sale del nombre de la rama: `GIT_OPTIONAL_LOCKS=0 git branch --show-current` → `TICKET-112-capturar-baja-de-empleado` → `TICKET-112`. Aplica a todos los commits de la actividad, incluidos los que atienden comentarios de un PR rechazado. Si la rama no tiene ticket (ej. `feature/<nombre>`, `<rama-principal>`), pregunta al usuario qué ticket usar en vez de inventarlo. Un merge generado por git (`Merge branch ...`) conserva su mensaje automático.

## Diagnóstico rápido (empieza aquí)

Antes de investigar a mano un problema de git, o antes de un commit, corre:
```bash
python .claude/skills/git-carpeta-sincronizada/scripts/diagnostico_git.py            # locks, rama, estado, tooling de Claude en staging, identidad, stashes, reflog
python .claude/skills/git-carpeta-sincronizada/scripts/diagnostico_git.py --huerfanos  # + commits inalcanzables, si algo parece perdido (~10 s)
```
Es de solo lectura y termina con una sección de alertas. Usa las secciones de abajo para interpretar lo que reporte; ahí están los comandos detallados.

## Problema 1: locks de `.git/` que no se dejan borrar

Un IDE o cliente Git abierto sobre la carpeta, o un comando de git que quedó a medias, puede dejar `.git/index.lock` u `.git/ORIG_HEAD.lock`. Además, el shell de Claude en el equipo del usuario no puede borrar archivos de la carpeta conectada hasta que el usuario apruebe el borrado (herramienta `device_request_delete_permission`). Como git borra sus propios locks y archivos temporales, un `commit`, `pull`, `checkout` o `stash` ejecutado desde ese shell puede dejar un lock detrás. Síntomas típicos:
- `fatal: Unable to create '.../.git/index.lock': File exists.`
- Al intentar borrarlo desde la herramienta de shell de Claude: `Operation not permitted`. La causa más probable es la falta de permiso de borrado del puente, no un proceso ajeno.
- El lock puede **regenerarse con timestamp nuevo** después de que el usuario confirme haberlo borrado — señal de que algo lo sigue tocando activamente (un IDE o una terminal con git abierto).

**Qué hacer:**
1. Pide al usuario que cierre TODO IDE/editor/cliente Git (VS Code, Visual Studio, GitHub Desktop, SourceTree, terminales con git abierto) sobre esa carpeta.
2. Borra solo un lock que haya dejado un comando anterior de Claude, nunca uno que pueda estar tomado por un git en ejecución (incluido el del usuario). Si el borrado falla con `Operation not permitted`, pide el permiso de borrado con `device_request_delete_permission` y vuelve a intentarlo. Si el usuario no lo aprueba, renombra el lock directamente bajo `.git` (por ejemplo `mv .git/index.lock .git/stale-index-lock`, nunca dentro de `.git/refs`) y dile qué moviste.
3. Alternativa: que el usuario lo borre desde su PowerShell:
   ```powershell
   Remove-Item -Force "<ruta-repo>\.git\index.lock" -ErrorAction SilentlyContinue
   Remove-Item -Force "<ruta-repo>\.git\ORIG_HEAD.lock" -ErrorAction SilentlyContinue
   ```
4. Si después de 2-3 intentos el lock se sigue regenerando, deja de reintentar en automático — pregúntale al usuario, o entrégale el trabajo como un archivo `.diff` para que él mismo aplique/commitee desde su máquina (ver Problema 3).
5. Aun con el lock activo, operaciones que no requieren escribir el índice (`git log`, `git diff`, `git show`, `git status` de solo lectura, `git fsck`) suelen funcionar. Úsalas para investigar mientras el lock sigue ahí — no te quedes bloqueado por completo.

## Problema 2: un commit puede parecer "perdido" sin estarlo — commits huérfanos (dangling)

Un `git reset`, un checkout mal hecho, o un force-push interrumpido pueden dejar una rama apuntando a un commit distinto del que el usuario cree, mientras el commit real sigue existiendo en la base de objetos local, solo que sin ninguna rama que lo señale ("dangling"/huérfano). **Antes de decirle al usuario que su trabajo se perdió, descarta esto:**

```bash
git fsck --unreachable --no-reflog          # lista objetos huérfanos (commits, trees, blobs)
git show --stat <hash-del-commit-sospechoso> # confirma que el contenido es el esperado
git merge-base --is-ancestor <hash> <rama-principal> && echo "SI esta en <rama-principal>" || echo "NO esta en <rama-principal>"
git for-each-ref --contains <hash>           # si no imprime nada, ninguna rama lo contiene
git reflog show <rama>                       # historial real de a dónde apuntó esa rama
```

**Caso real de este repo (TICKET-111 / PR #5):** el commit final de la rama (`0000003`, después de un `git commit --amend --author=... && git push --force` descrito en `handout-situacion-git-TICKET-111.md`) nunca llegó a `origin/<rama-principal>`. La rama local `TICKET-111-...` quedó apuntando al mismo commit que `<rama-principal>`, y el commit real quedó huérfano. Se recuperó así:
1. `git diff <<rama-principal>-actual> <commit-huerfano> > patch.diff` — si el diff no reporta conflictos de contexto, aplica limpio.
2. `git apply --check patch.diff` para confirmar antes de tocar nada.
3. `git apply --index patch.diff` sobre una rama limpia parada en el <rama-principal> actual (no resetear la rama al commit huérfano completo: eso arrastraría merges viejos de `origin/<rama-principal>` que ya están integrados en <rama-principal> por otro camino, ensuciando el historial del PR nuevo).
4. **Verificar el resultado, no solo el exit code:** `git diff --cached <hash-del-commit-huerfano> -- <rutas>` debe quedar vacío si el contenido quedó idéntico.
5. Recién ahí, `git commit` (con permiso del usuario) y avisarle que el push lo hace él desde su máquina si el sandbox no tiene credenciales.

## Problema 3: `git apply`/`git checkout` puede "funcionar" con warnings engañosos

Cuando Claude opera git desde el shell del equipo, `git apply --index` sobre archivos ya trackeados puede imprimir `warning: unable to unlink '<archivo>': Operation not permitted` por cada archivo modificado (el shell no puede borrar archivos de la carpeta conectada hasta que el usuario apruebe el borrado) y aun así terminar con éxito (sobrescribe el contenido en vez de unlink+recrear). **No asumas que un warning así significa que falló** — pero tampoco asumas que significa que funcionó. Siempre verifica después:
```bash
git diff --cached <commit-objetivo> -- <rutas-tocadas>   # debe salir vacío
git status --short                                        # confirma qué quedó en staging
```

## Problema 4: confusión de autoría / cuentas de GitHub

Si después de un push un commit aparece con un avatar/autor distinto al esperado, no asumas que es una cuenta ajena al repo antes de confirmarlo: revisa si Windows tiene guardada en el Administrador de Credenciales otra sesión de GitHub (`cmdkey /list` en PowerShell del usuario, nunca lo ejecutes tú) y si esa cuenta es colaboradora legítima del repo. Si el usuario decide unificar la autoría, el comando es `git commit --amend --author="Nombre <correo>" --no-edit` seguido de `git push --force` — pero **ambos pasos requieren permiso explícito del usuario en ese momento**, un `--force` reescribe historia compartida.

## Ramas y Pull Requests en este repo

Flujo: rama desde `<rama-principal>` → commit → Pull Request → esperar revisión. **La base es `<rama-principal>`, no `<rama-integración>`**: el documento de arquitectura original dice "rama desde `<rama-integración>`", pero ese branch no existe en este repo. Ya causó confusión real en TICKET-101, donde se recomendó por error mergear `<rama-integración>` en la rama de la feature.

**Excepción: ramas feature de integración (`feature/<nombre>`).** Cuando una funcionalidad grande se reparte en varias actividades (ej. `feature/<nombre-feature>`), el flujo es:

```
<rama-principal>
  └── feature/<nombre>                 ← integra todas las actividades
        ├── <TICKET>-actividad-1   → PR con base feature/<nombre>
        ├── <TICKET-113>-actividad-2   → PR con base feature/<nombre>
        └── ...
  (todas completas) feature/<nombre> → PR con base <rama-principal>
```

- La rama de cada actividad sale **de la feature**, no de `<rama-principal>`: parado en la feature, `git checkout -b <TICKET>-descripcion` (confirmar antes con `git branch --show-current`).
- Al abrir el PR de la actividad, cambiar la base a `feature/<nombre>`; GitHub propone `<rama-principal>` por defecto, y dejarlo así mostraría todo lo de la feature y la metería a `<rama-principal>` antes de tiempo.
- Cuando otra actividad se mergea a la feature, actualizar la rama propia con `git merge feature/<nombre>` para evitar conflictos grandes al final.
- Solo cuando todas las actividades están completas, la feature se integra a `<rama-principal>` con su propio PR.
- Un PR de actividad con base `feature/<nombre>` es correcto; no lo trates como violación de "la base es `<rama-principal>`".

**Reglas para ramas feature de integración** (nacieron de TICKET-102 / PR #2, donde el PR salió con 16 commits ajenos porque la rama de la actividad partió de una feature local con un merge de `<rama-principal>` sin publicar):

0. **Primer paso de CUALQUIER tarea nueva (el equipo lleva la feature): traer `<rama-principal>` a la feature antes de crear la rama de la actividad.** Revisar `git fetch origin && git log --oneline origin/feature/<nombre>..origin/<rama-principal>`; si lista commits, hacer el paso 1 (merge de `origin/<rama-principal>` en la feature, resolver conflictos, subir la feature con permiso del usuario) y solo entonces `git checkout -b <TICKET>-descripcion origin/feature/<nombre>`. Si la tarea ya empezó y la feature quedó atrás, avisar al usuario antes del PR: no se abre con la feature desactualizada. (Pasó en TICKET-114: a la feature le faltaban 19 commits de `<rama-principal>`.)
1. **`<rama-principal>` entra a la feature en la propia feature, no dentro de una rama de actividad.** Es una tarea aparte, de una sola persona, que se hace seguido (p. ej. al empezar el día o cuando `<rama-principal>` recibe PRs). Se hace parado en `feature/<nombre>` actualizada: `git fetch && git checkout feature/<nombre> && git merge origin/feature/<nombre> && git merge origin/<rama-principal>`, se resuelven los conflictos una sola vez y se sube la feature (push a rama compartida: pedir permiso). Si el conflicto ya se resolvió antes en otra copia, reutilizar esa solución (en TICKET-102: `StaffDetailsPage.cshtml` se deja con la versión de `<rama-principal>` y se re-agrega el botón "Dar de baja" de TICKET-112).
2. **La rama de una actividad sale de `origin/feature/<nombre>` recién traída, nunca de la feature local.** `git fetch origin && git checkout -b <TICKET>-descripcion origin/feature/<nombre>`. Una feature local puede tener merges que no están en GitHub; la rama que salga de ahí arrastra esos commits al PR.
3. **Si la actividad depende de otra (p. ej. usa algo que crea otra actividad), se espera a que esa se mergee en la feature** y se vuelve a traer con `git fetch`. Antes de empezar, comprobar que lo que necesitas ya está en `origin/feature/<nombre>` (`git log origin/feature/<nombre> --oneline | grep <TICKET>`).
4. **Antes de abrir o actualizar el PR de la actividad**, comprobar que solo muestra trabajo propio: `git log --oneline origin/feature/<nombre>..HEAD` debe listar solo commits de la actividad. Si aparecen commits ajenos o un merge de `<rama-principal>`, no subir: rehacer la rama desde `origin/feature/<nombre>` con `cherry-pick` de los commits propios (dejando antes una copia de respaldo con `git branch backup-...`).
5. **Para actualizar la rama de la actividad** con cambios de la feature, `git merge origin/feature/<nombre>` (remota), no la local.

Cuando el usuario ya tiene un PR abierto y quiere atender comentarios de revisión, no se crea un PR nuevo: los commits nuevos se suben a la misma rama (`git add` de los archivos corregidos, `git commit`, `git push` sin `-u` porque el upstream ya quedó configurado en el primer push) y el PR existente se actualiza solo, porque GitHub liga el PR a la rama, no a un commit específico.

**Riesgo de `git stash` al cambiar de rama con cambios sin commitear.** Si hay cambios sin commitear y hace falta moverlos a una rama existente, **no** hagas `git stash` → `git checkout <rama>` → `git stash pop` a ciegas: si el pop tiene conflicto, o si la rama destino está desactualizada respecto a `<rama-principal>`, el pop puede perder líneas en silencio (sin marcarlas como conflicto) si el archivo destino nunca tuvo esa línea — y un `git reset --hard` posterior sin haber confirmado antes que el stash seguía en `git stash list` puede perder el trabajo por completo. Orden correcto: primero actualizar la rama destino (`git fetch && git checkout <rama> && git merge origin/<rama-principal>`), y **después** aplicar el stash — nunca al revés.

## Checklist antes de tocar git en este repo

- [ ] ¿El usuario pidió explícitamente el commit/push, o lo estoy asumiendo?
- [ ] ¿El mensaje del commit empieza con el ticket de la rama (`<TICKET> ...`)? Si la rama no tiene ticket, ¿le pregunté al usuario cuál usar?
- [ ] ¿Estoy a punto de incluir `.claude/`, `CLAUDE.md`, `cerebro-obsidian/`, o algún doc de sesión (spike, handout, bug-report) en el commit del código? Si sí, sácalo salvo que te lo pidan.
- [ ] Si algo "no aplica" o "se perdió": ¿ya revisé `git fsck --unreachable` y el reflog antes de darlo por perdido?
- [ ] Si hubo un `git apply`/`checkout` con warnings de `unlink`: ¿ya verifiqué el diff contra el commit objetivo para confirmar que el contenido quedó bien?
- [ ] ¿La rama sale de `<rama-principal>` (no `<rama-integración>`), o de la `feature/<nombre>` de integración si la actividad pertenece a una? Si hay cambios sin commitear que mover a otra rama, ¿actualicé la rama destino antes de aplicar el stash?
- [ ] Si la actividad pertenece a una `feature/<nombre>`: ¿antes de empezar, la feature ya tenía los cambios de `<rama-principal>` (`git log origin/feature/<nombre>..origin/<rama-principal>` vacío)? Si no, primero se actualiza la feature (paso 0 de las reglas de ramas feature).
- [ ] Si la actividad pertenece a una `feature/<nombre>`: ¿la rama salió de `origin/feature/<nombre>` recién traída (no de la local)?, ¿lo que necesita de otras actividades ya está en la remota?, y ¿`git log origin/feature/<nombre>..HEAD` muestra solo commits propios antes de subir?
- [ ] ¿Estoy a punto de tocar credenciales (`git config user.*`, `cmdkey`) sin que me lo pidieran? Si sí, detente.
- [ ] Si el lock de `.git/` sigue regenerándose después de 2-3 intentos: ¿ya dejé de insistir y ofrecí el `.diff` como alternativa?
