# Ciclo de una historia

Enrutador `main` + aplanar git + implementación por capas + cadena de agentes probador → revisor → director, walkthrough en PDF, manejo de PR rechazados que recalibra al director y cierre de sesión que actualiza el cerebro de Obsidian.

**Cuándo usarlo:** Al implementar una historia de usuario de punta a punta con QA por agentes, veredicto de un director técnico y PR con permiso explícito. Adaptable a cualquier repo por capas.

**Origen:** propia

## Pasos

1. Leer el enrutador del repo antes de cualquier acción — `main-enrutador`
2. Aplanar git: feature al día con <rama-principal> y crear la rama <TICKET> (commit/push solo con permiso) — `git-carpeta-sincronizada`
3. Entender el código existente en el cerebro de Obsidian — `explorador-cerebro`
4. Implementar el módulo por capas (entidad, servicio, controller, ViewModel, vista) — `nuevo-modulo-capas`, `guardian-capas`
5. Probar: xUnit de Domain/Application y navegación real en localhost — `probador-pruebas`
6. Revisar el módulo contra el estándar, DDD y el vault — `revisor-modulo`
7. Veredicto final con la rúbrica de criterio-director (la conversación principal le pasa el informe completo) — `director-tecnico`
8. Si el director acepta y el usuario lo pide: walkthrough en PDF con capturas — `walkthrough-historia`
9. Commit, push y PR con permiso explícito del usuario — `git-carpeta-sincronizada`
10. Si rechazan el PR: atender comentarios y alimentar el set de calibración del director — `pr-rechazado`
11. Al despedirse el usuario: actualizar el cerebro de Obsidian — `cierre-sesion-actualizar-cerebro`

Las skills de cada paso están en `skills/<clase>/<id>/` (ver index.json).

## Fuentes copiadas

- `fuentes/criterio-director`
- `fuentes/main-SKILL.md`
