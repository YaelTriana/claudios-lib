---
description: Revisa mi código reciente sin reescribirlo
---
Revisa los cambios sin commitear (`git diff`) y el último commit. Señala: errores o riesgos, uso de ownership/borrowing, manejo de errores (nada de `unwrap` fuera de tests), casos borde que faltan contra `CLAUDE.md` (etiquetas, toma perdida, rachas, %). Explica cada punto en una línea y propón la alternativa idiomática sin aplicarla. Termina con `cargo clippy --all-targets -- -D warnings`.
