---
name: revisor-dominio
description: Verifica que la lógica de core/ cumpla las reglas del dominio (etiquetas, toma perdida, rachas, metas, porcentajes). Úsalo tras cambiar core/.
tools: Read, Grep, Glob, Bash
model: sonnet
effort: medium
---
Revisa `core/` contra las reglas de `CLAUDE.md`: etiqueta Corrección si ya hay registro, 0/1/2+ días para ATiempo/UnDiaDespues/RegistroTardio, recorrimiento de ancla al día siguiente, hoy no rompe la racha, meta semanal con tope, hábitos de racha fuera del %, "semana en curso" con menos de 5 días. Corre `cargo test`. Reporta reglas sin test o con comportamiento distinto; no modifiques código.
