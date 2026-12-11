# Secuencia completa — de tarea nueva a tarea cerrada

Referencia rápida para proponerle al usuario, por bloques. Sustituye `<rama>`,
`<rutas>`, `<org>/<repo>` por los valores reales de la tarea. Cada bloque es una
fase independiente — espera confirmación del usuario de que corrió el bloque
completo antes de pasar al siguiente, nunca peges dos fases distintas juntas
asumiendo que ya pasó la anterior.

## 1. Empezar la tarea (limpio + rama nueva)

```
git status
git fetch
git pull
git checkout -b <tipo>/<nombre-corto-kebab-case>
```

Tipos comunes: `feature/`, `fix/`, `chore/`, `docs/`, `refactor/`.

## 2. Guardar cambios

```
git status
git add <rutas-relativas-a-la-raiz-del-repo>
git commit -m "tipo: resumen corto en imperativo" -m "Contexto o detalle adicional si hace falta."
```

## 3. Subir y abrir el Pull Request

Con GitHub CLI instalada:

```
git push -u origin <tipo>/<nombre-corto-kebab-case>
gh pr create --title "tipo: resumen corto" --body "Descripción de qué cambia y por qué."
```

Sin GitHub CLI (después del push, dale el link para abrir en el navegador en vez
de un comando):

```
git push -u origin <tipo>/<nombre-corto-kebab-case>
```
`https://github.com/<org>/<repo>/compare/main...<tipo>/<nombre-corto-kebab-case>`

## 4. Merge y borrado de rama — vía GitHub, no por comando

El usuario mergea el Pull Request y borra la rama (local y remota) directamente
desde la web de GitHub — el propio PR mergeado trae el botón "Delete branch".
Este protocolo no propone comandos de terminal para esta parte.

## 5. Volver a main actualizado

Una vez confirmado el merge desde GitHub:

```
git checkout main
git pull
```

## Caso especial — dependencias nuevas

Si el pull del paso 1 (o de cualquier `git pull` posterior) trajo `package.json`
nuevo o modificado:

```
npm install
```
(o `pnpm install` / `yarn install` según el lockfile del repo)
