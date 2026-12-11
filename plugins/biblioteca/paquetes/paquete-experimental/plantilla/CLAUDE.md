# <proyecto> — guía para Claude Code

## Modo: EXPERIMENTAL
Proyecto nuevo y propio. Stack: <stack>. Este modo no cambia: no apliques reglas de scrum (tickets, PR obligatorio) ni de tutor.

## Fases (en orden)
1. **Idea**: aterrizar qué es, para quién y por qué. Skill: `brainstorming`.
2. **Entrevista**: refinamiento entre ambos, una pregunta a la vez, hasta un diseño aprobado. Skill: `brainstorming`.
3. **Plan**: plan de desarrollo por tareas. Skill: `writing-plans`.
4. **Mockup**: maqueta visual antes de construir. Skills: `frontend-design`, `landing-page-mockup`, `spa-ui`.
5. **Construcción**: pruebas primero. Skill: `test-driven-development`.

## Reglas
- Empieza cada respuesta con `Fase: <fase> · Siguiente: <paso>`.
- Lee `docs/estado.md` al iniciar la sesión y actualízalo al cambiar de fase o tomar una decisión.
- No saltes fases sin que el usuario lo pida.
- **Git:** nunca hagas commit ni push por tu cuenta. Solo cuando el usuario lo pida (los permisos te preguntarán igual).
- **Ejecución:** directa. Implementa tú en la sesión (superpowers:executing-plans), sin subagentes por tarea; un revisor al final solo si el usuario lo pide (despáchalo con `model: sonnet`).
- Respuestas breves y precisas, en español.
