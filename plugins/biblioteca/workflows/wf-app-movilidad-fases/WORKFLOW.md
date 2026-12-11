# Implementación por fases (app de movilidad)

CLAUDE.md define un orden exacto de fases; cada fase apunta a una skill con el código completo de la feature.

**Cuándo usarlo:** Proyectos de hackathon o MVP donde cada feature desbloquea la siguiente y cada una tiene su skill de referencia.

**Origen:** propia

## Pasos

1. Fase 0: setup de Firebase, APIs de Google Cloud, BigQuery y Docker — —
2. Seed data y verificación en campo — `movilidad-seed-data`
3. Motor de ruteo accesible — `movilidad-routing-engine`
4. Puente Ciudadano (reportes + Gemini Vision) — `movilidad-puente-ciudadano`
5. Ruta Viva (predicción temporal) — `movilidad-ruta-viva`
6. Navegador sin pantalla (voz) — `movilidad-navegador-voz`
7. Modo Crisis — `movilidad-modo-crisis`

Las skills de cada paso están en `skills/<clase>/<id>/` (ver index.json).

## Fuentes copiadas

- `fuentes/proyecto-CLAUDE.md`
