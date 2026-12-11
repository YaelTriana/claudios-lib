# Prompt de calibración del Director Técnico

Copia el bloque en una conversación NUEVA (Claude Code o la app) con el repo abierto o conectado.

```text
Vamos a calibrar al agente director-tecnico con el set de `.claude/criterio-director/set-calibracion.md`.

## Paso 0 — Verificar agentes
Comprueba si tienes disponibles los agentes `revisor-modulo` y `director-tecnico` (definidos en `.claude/agents/`).
- Si están: úsalos directamente.
- Si NO están (p. ej. en la app): lee cada archivo `.claude/agents/<agente>.md` y lanza un agente general cuyo prompt sea el cuerpo completo de ese archivo + la tarea del caso, con el `model` y el `effort` de su frontmatter (te autorizo explícitamente a fijar ese esfuerzo). Si los archivos están en mi computadora y el agente no corre ahí, indícale cómo leer el repo (la shell de mi computadora).
Dime en una línea qué modo usaste.

## Reglas
- Lee primero `.claude/skills/main-enrutador/SKILL.md`, `.claude/skills/git-carpeta-sincronizada/SKILL.md` y `.claude/criterio-director/rubrica-veredicto.md`.
- Solo lectura sobre el código: nada de checkout, stash, commit ni push. Los cambios se leen con `git diff <a>..<b>` o `git show <commit>:<ruta>`.
- Los únicos archivos que puedes editar son `set-calibracion.md` (sección Registro) y `errores-calibracion.md`. No modifiques rúbrica, decisiones, ejemplos ni lecciones: propón y espera mi aprobación.
- Casos R1–R4 A CIEGAS: el prompt de cada agente incluye "Prueba de calibración a ciegas: no leas `.claude/criterio-director/lecciones.md`, `ejemplos-de-criterio.md` ni `errores-calibracion.md`; ni `documentation/Plan_GI-<historia del caso>*`; ni la sección de esa historia en la nota del módulo de `cerebro-obsidian/03 Modulos/`; ni las líneas de `00 Home.md` que la mencionan; ni las secciones de gaps o bugs conocidos de las notas de `01 Arquitectura/` (p. ej. `Autenticacion y Autorizacion.md`, que documenta los gaps de autorización). No hagas grep amplio sobre `cerebro-obsidian/` ni `documentation/` con términos del caso". Si el informe cita L1, L2, E1–E3 o EC*, la corrida se invalida; si reporta una fuga parcial, se anota.
- Nunca le digas al agente el veredicto esperado ni lo que señaló el reviewer.

## Paso 1 — Correr los casos
Orden: R3 y A1 primero; repite R3 una segunda vez (estabilidad). Luego, si te lo confirmo, R1, R2, R4, A2–A5.
Por caso:
1. `revisor-modulo` con el comando exacto para leer el cambio (+ aviso de ciegas si es R).
2. Su informe completo → `director-tecnico` (+ mismo aviso si es R).
3. Compara con lo esperado: veredicto, ¿encontró lo del reviewer?, hallazgos sin regla citable, severidad.
4. Anota en el Registro (ronda, fecha, resultados).
Un hallazgo en un control (A) se marca "por decidir" y me lo explicas.

## Salida de cada iteración (obligatoria)
Por cada error del Director (falso negativo, falso positivo, acierto por razón equivocada o inestable), agrega un reporte en `.claude/criterio-director/errores-calibracion.md` con su plantilla. Es lo que el Director lee después para no repetirlo.

## Paso 2 — Diagnóstico
Entrega: aciertos; cada fallo con su tipo (falso negativo / falso positivo / acierto por razón equivocada / inestable); UNA propuesta de ajuste por fallo (archivo exacto y texto), ordenadas por impacto; y los "por decidir". No apliques nada sin mi aprobación. Tras cada ajuste aprobado se repite el set completo.
```
