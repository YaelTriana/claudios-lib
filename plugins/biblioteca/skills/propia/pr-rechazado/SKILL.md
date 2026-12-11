---
name: "pr-rechazado"
description: "Flujo para atender un PR rechazado o con comentarios de revisión en <proyecto>: recoger los comentarios del reviewer, analizar la causa, planear y aplicar la corrección en la misma rama, revisarla con revisor-modulo y director-tecnico, y registrar la lección en el criterio del Director para no repetirla. Úsala cuando el usuario diga 'me rechazaron el PR', 'el reviewer dejó comentarios', 'atiende los comentarios del PR #N', 'pidieron cambios en el PR' o pegue comentarios de una revisión. NO la uses para abrir un PR nuevo sin comentarios (usa git-carpeta-sincronizada)."
---

# PR rechazado — atender comentarios y aprender de ellos

Este flujo tiene dos objetivos: (1) corregir el PR sin crear uno nuevo y (2) que el mismo error no vuelva a pasar, porque cada rechazo alimenta el criterio de `director-tecnico` (`.claude/criterio-director/`).

## Paso 1 — Recoger los comentarios (literales)
- Pide el número de PR y los comentarios del reviewer. Si `gh` está disponible y autenticado, puedes leerlos con `gh pr view <N> --comments` (solo lectura); si no, pide al usuario que los pegue.
- Guarda cada comentario **literal**, con el archivo y la línea a los que apunta. No los parafrasees: la redacción del reviewer es parte de la lección.
- Identifica la rama del PR y la historia <TICKET>.

## Paso 2 — Analizar la causa raíz (solo lectura)
Para cada comentario:
- Ubica `archivo:línea` en el código actual de la rama.
- Explica la causa raíz, no solo el síntoma (ejemplo real: en PR #3 el síntoma era "no detecta duplicados" y la causa, comparar el valor crudo contra el normalizado por la entidad).
- Revisa si el error ya estaba en `.claude/criterio-director/lecciones.md` (reincidencia) y si la skill `nuevo-modulo-capas` o sus `references/` enseñan el patrón equivocado (pasó en TICKET-109: el molde de servicio tenía el mismo error).
- Si el comentario es ambiguo o contradice una decisión vigente, **no adivines**: anótalo como duda para el usuario.

## Paso 3 — Plan de ejecución y dudas (obligatorio antes de tocar código)
Regla del proyecto: antes de implementar, plan + preguntas. Escribe el plan en `documentation/Plan_<TICKET>_<descripcion>.md` (formato de los planes existentes, p. ej. `Plan_TICKET-109_...`): comentarios del reviewer, causa, decisiones, cambios por archivo, pruebas y qué archivos de criterio se actualizarán. Presenta las dudas y **espera aprobación** del usuario.

## Paso 4 — Aplicar la corrección
- Lee y sigue `.claude/skills/nuevo-modulo-capas/SKILL.md` (y sus references) para el cambio de código.
- Trabaja en la **misma rama** del PR. Antes de cualquier operación git (cambio de rama, fetch, merge), lee `.claude/skills/git-carpeta-sincronizada/SKILL.md`.
- Corrige solo lo que pidió el reviewer y lo que la causa raíz exige; nada de mejoras extra en el mismo PR (KISS).
- Compila (`dotnet build`) y prueba el flujo afectado. Corre `revisar_modulo.py <Modulo>`.

## Paso 5 — Revisión interna antes de subir
1. Invoca `revisor-modulo` sobre el módulo, indicándole los comentarios literales del reviewer para que verifique cada uno.
2. Pasa su informe completo a `director-tecnico` y pídele confirmar que **cada comentario quedó resuelto**.
3. Si el veredicto es RECHAZADO, vuelve al paso 4. No subas un PR que el Director rechaza sin decírselo al usuario.

## Paso 6 — Registrar la lección (siempre)
1. Agrega una entrada en `.claude/criterio-director/lecciones.md` con la plantilla del archivo (comentario literal, causa, commit, regla general).
2. Según el tipo de aprendizaje, actualiza además:
   | Si el comentario revela... | Actualiza |
   |---|---|
   | Una regla nueva o un error común | Fila nueva en `skills/nuevo-modulo-capas/references/checklist.md` ("Errores comunes a evitar", con el porqué y el PR de origen) y, si aplica, el molde en `patrones-codigo.md` |
   | Una decisión del equipo (algo que se acepta o se descarta a propósito) | `criterio-director/decisiones-vigentes.md` |
   | Un caso claro para calibrar severidad | `criterio-director/ejemplos-de-criterio.md` |
   | Que el Director o el revisor lo habrían aprobado (falso negativo) | `criterio-director/rubrica-veredicto.md`: sube la severidad o agrega el caso a la lista de Alta, y anótalo en la lección |
   | Que el Director marcó como falla algo que el reviewer aceptó (falso positivo) | `rubrica-veredicto.md` sección "Qué NO es un hallazgo" o `decisiones-vigentes.md` |
3. Agrega el PR como caso R nuevo en `.claude/criterio-director/set-calibracion.md`: rango del commit rechazado, lo que señaló el reviewer y el veredicto que dio (o habría dado) `director-tecnico` sobre ese commit **antes** de la corrección. Si el Director no lo habría rechazado, es un falso negativo: repórtalo en `errores-calibracion.md` con su plantilla y propone el ajuste de la rúbrica (sin aplicarlo hasta que el usuario lo apruebe).
4. Muestra al usuario el diff de los archivos de criterio antes de darlo por terminado.

## Paso 7 — Actualizar el PR (solo con permiso explícito en ese momento)
- No se crea un PR nuevo: un commit en la misma rama + `git push` actualiza el PR existente (ver `git-carpeta-sincronizada`).
- **Nunca** incluyas `.claude/` (incluido `criterio-director/`), `CLAUDE.md`, `cerebro-obsidian/` ni documentos de sesión en el commit del código (decisión D3).
- Pide permiso explícito para el commit y para el push, en ese momento.

## Paso 8 — Cierre
Al terminar la sesión, la skill `cierre-sesion-actualizar-cerebro` sincroniza el cerebro de Obsidian con lo trabajado (incluida la nota del módulo, si el PR cambió su comportamiento).
