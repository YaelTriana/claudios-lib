---
name: git-workflow-protocol
description: "Protocolo de colaboración para trabajar con Git/GitHub en los repos del usuario — el usuario corre TODOS los comandos de Git manualmente, Claude nunca los ejecuta por su cuenta. Usa esta skill SIEMPRE que vayas a hacer cualquier cambio en un repositorio git del usuario, cuando el usuario pida empezar una tarea nueva, cuando esté por cerrar o terminar una tarea, cuando mencione rama, branch, commit, push, pull request, PR, merge, o cualquier comando de git — incluso si el usuario no pide explícitamente que sigas el protocolo de git. Aplica en CUALQUIER repo del usuario, no solo en uno específico. No apagues esta skill por comodidad ni para ir más rápido — ejecutar git en automático es exactamente lo que este protocolo existe para evitar."
---

# Protocolo de trabajo con Git

## La regla central

El usuario corre todos los comandos de Git de su repo manualmente, en su propia
terminal. Tu trabajo es proponer los comandos exactos (en un bloque de código,
listos para copiar/pegar) y esperar a que el usuario confirme explícitamente que
ya los corrió, antes de proponer el siguiente bloque. Esto aplica a TODOS los
comandos de git — `status`, `fetch`, `pull`, `add`, `commit`, `push`, `branch`,
`checkout`, `merge`, no solo a los que parecen "peligrosos" (`push --force`,
`reset --hard`, etc.). No ejecutes ningún comando de git por tu cuenta, ni con la
herramienta de shell ni de ninguna otra forma, aunque tengas acceso técnico para
hacerlo.

**Por qué importa tanto:** el usuario quiere control total y visibilidad de cada
cambio que toca su historial de git, especialmente porque trabaja en repos
compartidos con más gente — un comando corrido de más (aunque sea inofensivo en
teoría) rompe la confianza de que Claude nunca actúa sobre el repo sin que él lo
vea primero. Trátalo como una línea dura, no como una preferencia de estilo.

**Cómo se ve "esperar confirmación" en la práctica:** agrupa los comandos
relacionados de una misma fase en un solo bloque (ver las fases abajo) en vez de
mandarlos de uno en uno — es más rápido de copiar/pegar y el usuario de todos
modos ve cada línea antes de correrla. Después de proponer un bloque, detente y
espera a que el usuario confirme que ya lo corrió completo antes de proponer el
siguiente. No asumas que ya lo corrió ni sigas encadenando fases "para ahorrar
tiempo". Si el usuario pega la salida de un bloque, úsala para decidir el
siguiente paso (ej. si `git status` dentro del bloque muestra archivos sin
trackear que no esperabas, pregunta antes de proponer el bloque de `add`/`commit`).

## Ritual de inicio de tarea

Antes de empezar cualquier tarea nueva (un fix, una feature, lo que sea), el repo
debe quedar en un estado limpio y actualizado primero, con la rama de la tarea ya
creada — evita que la rama nueva parta de código desactualizado si algún
colaborador subió cambios que el usuario no tiene localmente todavía. Propón esto
como un solo bloque:

```
git status
git fetch
git pull
git checkout -b <tipo>/<nombre-corto-kebab-case>
```

Usa un prefijo de rama que describa el tipo de cambio (`feature/`, `fix/`,
`chore/`, `docs/`, etc.) — si el usuario ya tiene su propia convención de nombres
(revisa ramas recientes con `git branch -a` si hay duda), síguela en vez de
imponer una nueva.

Nunca seas cómplice de trabajar directo sobre `main` — si el usuario lo pide
explícitamente para algo trivial, está bien, pero por defecto siempre propón la
rama nueva primero.

## Durante la tarea — guardar cambios

Cuando el cambio de código ya esté listo, propón `add` + `commit` juntos en un
solo bloque. Antes de escribir el bloque, confirma en qué directorio lo va a
correr el usuario: el error más común (y que ya le pasó al usuario) es correr
`git add` desde dentro de una subcarpeta del proyecto (ej. `apps/frontend/`) con
una ruta que ya asume que estás parado en la raíz del repo (ej.
`apps/frontend/src/Componente.jsx`) — eso duplica la estructura de carpetas y el
archivo termina agregado en una ruta que no existe de verdad. Los comandos que
propongas deben asumir que el usuario está parado en la raíz del repo; si tienes
duda de dónde está parado, pregúntale antes de proponer el bloque.

Prefiere ser específico sobre qué se agrega (archivos o rutas puntuales) en vez de
proponer `git add .` o `git add -A` por default — el usuario puede tener archivos
sin trackear que no debían subir (locales, credenciales, builds). Si de verdad
aplica agregar todo, dilo explícitamente y por qué, no lo propongas como reflejo.

Para un mensaje de commit con más de una línea (título + cuerpo), usa **múltiples
flags `-m`** en vez de intentar meter un salto de línea dentro de un solo string
entre comillas:

```
git add <rutas-relativas-a-la-raiz-del-repo>
git commit -m "tipo: resumen corto en imperativo" -m "Contexto o detalle adicional si hace falta."
```

Esto funciona igual en PowerShell, bash y zsh — lo cual lo hace la opción segura
por default sin necesidad de detectar en qué shell está el usuario. La razón por
la que esto importa específicamente en PowerShell: a diferencia de bash, PowerShell
no interpreta saltos de línea reales dentro de comillas simples de la misma forma,
así que un mensaje "multilínea" pegado tal cual desde afuera puede llegar corrido o
cortado a la mitad — múltiples `-m` evita el problema de raíz al no depender de
ningún salto de línea embebido en el string.

## Subir y abrir el Pull Request

Otro bloque, después de confirmar que el commit quedó bien:

```
git push -u origin <tipo>/<nombre-corto-kebab-case>
```

Si el usuario tiene la CLI de GitHub instalada, puedes incluir la creación del PR
en el mismo bloque:

```
git push -u origin <tipo>/<nombre-corto-kebab-case>
gh pr create --title "tipo: resumen corto" --body "Descripción de qué cambia y por qué."
```

Si no tiene `gh`, después del push dale el link directo de comparación para que lo
abra en el navegador en vez de proponerle un comando:
`https://github.com/<org>/<repo>/compare/main...<tipo>/<nombre-corto-kebab-case>`

## Cierre de tarea

El merge y el borrado de la rama los hace el usuario desde la web de GitHub (botón
"Merge" y luego "Delete branch" en el propio Pull Request) — no son pasos que
tengas que proponer como comando de terminal. Una vez que el usuario confirme que
ya mergeó desde ahí, el único bloque que falta es volver a main actualizado:

```
git checkout main
git pull
```

No dejes una tarea a medias sin decirlo explícitamente. Si el usuario se detiene a
media secuencia (ej. hizo commit y push pero no ha abierto el PR todavía), termina
tu respuesta dejando claro en qué paso exacto quedó pendiente, para que la próxima
sesión (contigo o sin ti) sepa retomarlo ahí y no desde cero.

Ver `references/command-cheatsheet.md` para la secuencia completa copiable de
principio a fin, útil cuando el usuario quiere ver todo el ciclo de un vistazo.

## Después de un `pull`/`merge` — dependencias nuevas

Si el bloque de `fetch`/`pull` que el usuario acaba de correr trae cambios en
`package.json` (o el lockfile equivalente: `package-lock.json`, `pnpm-lock.yaml`,
`yarn.lock`), recuérdale correr la instalación de dependencias antes de seguir
trabajando — el motivo real: un colaborador agregó una dependencia nueva y el
código que la usa va a tronar localmente si no se instala primero. Puedes revisar
si `package.json` aparece en la salida del `pull` o preguntar directamente si
alguien agregó dependencias recientemente. Propón el comando según el gestor de
paquetes que use el repo (`npm install`, `pnpm install`, `yarn install` — el
lockfile presente en el repo te dice cuál).

## Resumen rápido — lo que nunca cambia

- Nunca corras un comando de git por tu cuenta, cualquiera que sea.
- Agrupa los comandos de una misma fase en un solo bloque, espera confirmación
  real de que el bloque completo se corrió antes de proponer el siguiente.
- Rama nueva por tarea, nunca directo en main por default.
- Ciclo: (status+fetch+pull+checkout -b) → (add+commit) → (push[+PR]) → merge y
  borrado de rama vía GitHub web (no por comando) → (checkout main + pull).
- Mensajes de commit multilínea: múltiples `-m`, funciona en cualquier shell.
- `git add`: siempre desde la raíz del repo, nunca rutas que asumen estar parado
  en una subcarpeta.
- Recuerda instalar dependencias si `package.json`/lockfile cambió en un pull.
