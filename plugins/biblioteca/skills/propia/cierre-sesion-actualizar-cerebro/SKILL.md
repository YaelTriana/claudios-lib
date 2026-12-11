---
name: "cierre-sesion-actualizar-cerebro"
description: "Se activa cuando el usuario cierra una sesión de trabajo sobre este repo con frases tipo 'eso es todo', 'eso sería todo', 'es todo por hoy', 'con eso terminamos' — SOLO cuando funcionan como despedida/cierre de la conversación, no cuando son parte de una instrucción (ej. 'eso es todo lo que necesito que hagas' al inicio de una tarea no cuenta). Al activarse: actualiza el cerebro de Obsidian (`cerebro-obsidian/`) con lo trabajado en la sesión y da una mini retroalimentación de la sesión."
---

# Cierre de sesión — actualizar cerebro y retroalimentar

## Cuándo se activa (y cuándo NO)

Se activa cuando el usuario da por terminada la conversación de trabajo sobre este repo, típicamente con una frase de cierre: "eso es todo", "eso sería todo", "es todo por hoy", "con eso terminamos", "listo, gracias" acompañado de cierre, etc.

**No se activa** si esas mismas palabras son parte de una instrucción o una lista, no una despedida. Ejemplos que NO cuentan: "eso es todo lo que necesito que arregles", "con eso ya sería todo el módulo, agrega también X". La señal real es que el usuario no está pidiendo nada más a continuación — es un cierre.

Si hay duda genuina de si es cierre o instrucción, pregunta antes de ponerte a editar el vault: es más barato preguntar que reescribir notas del cerebro con información a medias.

## Qué hacer al activarse

### 1. Reconstruir qué se trabajó en esta sesión
Revisa la conversación completa (no solo el último mensaje): qué se creó, editó o decidió. Para no depender solo de la memoria de la conversación, corre `python .claude/skills/cierre-sesion-actualizar-cerebro/scripts/cambios_desde_sync.py`: lee la sincronización de `00 Home.md` y lista los commits posteriores, los cambios sin commitear y qué nota del vault afecta cada archivo (`← NOTA NUEVA` si la entidad no tiene nota todavía). Es un punto de partida: confirma leyendo el diff lo que realmente cambió antes de escribir en el vault. Si la sesión fue solo de investigación/consulta sin cambios de código ni decisiones nuevas, dilo — no hay nada que actualizar en el vault y está bien decirlo así de simple.

### 2. Actualizar el cerebro de Obsidian con lo real, no con lo esperado
Ubica la nota correcta según lo que cambió — no crees estructura nueva si ya existe una nota para ese tema:
- Se tocó/creó una entidad de `Domain/` → actualiza su nota en `cerebro-obsidian/02 Entidades/` (o créala ahí si es una entidad nueva, siguiendo el formato de las notas vecinas).
- Se tocó/creó un módulo completo → actualiza su nota en `cerebro-obsidian/03 Modulos/`.
- Se descubrió una decisión de arquitectura, un patrón nuevo, una desviación del estándar, o algo que ya no es cierto de lo que decía una nota vieja (como pasó con la reversión de la expulsión de sesión, documentada en `nuevo-modulo-capas/references/cuentas-y-autenticacion.md`) → actualiza la nota correspondiente en `cerebro-obsidian/01 Arquitectura/`, y si contradice algo ya escrito, corrígelo explícitamente en vez de solo agregar al final.
- Actualiza `cerebro-obsidian/00 Home.md`: la línea de sincronización con el formato exacto ``Sincronizado hasta commit `<hash>` (AAAA-MM-DD)`` (el script la lee así; con solo fecha también funciona, pero es menos preciso) y la sección de "Notas y desviaciones detectadas" si aplica.

Reglas del contenido:
- Documenta solo lo que de verdad pasó y verificaste en esta sesión — no completes huecos con suposiciones ni redactes como si el vault ya cubriera algo que no se tocó.
- Si algo quedó a medias, pendiente, o es una decisión reversible/temporal, dilo como tal en la nota (igual que el propio vault ya marca cosas como "PAUSADA" o "revertido"). No lo redactes como si fuera definitivo.
- Sigue el tono y formato de las notas ya existentes en esa carpeta — no introduzcas un estilo distinto.

### 3. Mini retroalimentación de la sesión

Un resumen corto (unas pocas líneas, no un reporte largo) directamente en el chat, no en un archivo, con:
- Qué se logró concretamente.
- Qué quedó pendiente o es un riesgo abierto (si lo hay).
- Si algo de la sesión costó más de lo esperado o se resolvió distinto a como se planteó al inicio (ej. un bloqueo técnico, una vuelta atrás), menciónalo en una línea — sirve como registro honesto, no hace falta suavizarlo ni extenderse.

Tono directo y breve, sin autoelogio ni autocrítica excesiva — un cierre útil, no una ceremonia.

## Qué NO hacer

- No hagas `git add`/`git commit`/`git push` de los cambios al vault sin permiso explícito del usuario en ese momento (misma regla de `.claude/skills/git-carpeta-sincronizada/SKILL.md`) — el vault también es contenido de este repo.
- No inventes avances, entidades o decisiones que no ocurrieron en la sesión para "dejar la nota completa".
- No repitas esta actualización si ya se hizo una vez en la misma sesión y el usuario vuelve a despedirse sin haber pedido nada nuevo en medio.
