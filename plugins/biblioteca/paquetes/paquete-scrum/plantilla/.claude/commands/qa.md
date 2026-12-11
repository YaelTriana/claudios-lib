---
description: Cadena de QA antes de cerrar el ticket
---
QA del ticket actual (pasos 5–8 de `wf-ciclo-historia`):
1. `probador-pruebas`: pruebas unitarias y navegación real en localhost:<puerto>; guarda su reporte.
2. `revisor-modulo`: revisa contra el estándar con el reporte del probador.
3. `director-tecnico`: pásale el informe completo del revisor y obtén el veredicto.
4. Si acepta y el usuario lo pide: `walkthrough-historia`.
Resume el veredicto en 3 líneas. Si rechaza, lista lo que falta y vuelve a implementar.
