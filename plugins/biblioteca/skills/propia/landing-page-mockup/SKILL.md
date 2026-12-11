---
name: landing-page-mockup
description: Diseña un mockup completo de landing page en un solo archivo HTML autocontenido (sin build step, se abre directo en el navegador) a partir de una paleta de colores. Usa esta skill SIEMPRE que el usuario pida un mockup de landing page, una página de aterrizaje, un prototipo visual de sitio web, un "diseño rápido para ver cómo se vería", o mencione una paleta de colores/marca junto con la palabra landing, mockup, prototipo, wireframe de alta fidelidad o sitio web — incluso si no piden explícitamente "usa la skill de landing pages". También aplica cuando el usuario quiera ver la MISMA estructura de página con una paleta distinta (rebrand rápido, variantes de color, A/B de paleta), o pida iterar sobre un mockup ya generado con esta skill. No uses esta skill para construir el sitio real en código de producción (React/Vite/etc.) — es solo para mockups/prototipos visuales de exploración.
---

# Landing Page Mockup

## Qué resuelve

Un solo input variable — una paleta de colores (y opcionalmente marca/fuentes/copy) —
produce un mockup de landing page completo, con la MISMA arquitectura de secciones,
los MISMOS componentes y las MISMAS animaciones cada vez. La estructura ya está
probada (viene de un sistema de diseño real en producción); lo único que cambia por
proyecto es la paleta y el contenido. Esto es deliberado: variar todo en cada
mockup produce resultados inconsistentes y hace que cada iteración empiece de cero.

**No** rediseñes el layout, no inventes componentes nuevos, no cambies las
animaciones. Si la marca lo justifica, se puede ajustar el look (radios, tipografía)
dentro del sistema — ver "Cuándo desviarte del esqueleto" más abajo.

## Flujo

1. **Reúne los inputs.** Como mínimo necesitas una paleta de colores. Si el usuario
   solo da 2-3 colores de marca en vez de una paleta completa, tú derivas el resto
   siguiendo `references/design-system.md` — no le pidas que complete cada token uno
   por uno, eso es tu trabajo. Pregunta (en una sola tanda, no una por una) lo que
   falte y sea relevante:
   - Paleta de colores (o al menos 1-2 colores de marca)
   - Nombre de la marca y rubro/industria
   - Fuentes, si tienen preferencia (si no, usa el par por defecto del template)
   - Copy real (títulos, servicios, categorías) si ya lo tienen — si no, tú
     generas copy de marcador de posición realista y concreto para ese rubro
     (nunca genérico tipo "Lorem ipsum" ni "Bienvenido a nuestra empresa")
   - Si el negocio tiene catálogo/categorías (afecta si conservas la sección de
     Portafolio) y si publica contenido propio (afecta la sección de Blog)

   Si es evidente por contexto (el usuario ya mencionó el rubro, ya compartió una
   paleta completa), no preguntes lo que ya sabes — procede.

2. **Copia `assets/base-template.html`** a un archivo nuevo en el directorio de
   trabajo (ej. `mockup-[nombre-marca].html`). Trabaja siempre sobre la copia, nunca
   edites el template original — otras ejecuciones de esta skill lo necesitan intacto.

3. **Edita el bloque de tokens** (`:root { ... }` al inicio del `<style>`) con la
   paleta dada o derivada. Lee `references/design-system.md` antes de este paso —
   explica qué representa cada token y cómo derivar los que falten a partir de pocos
   colores de marca. Este es, en la mayoría de los casos, el ÚNICO cambio visual
   estructural que hace la skill.

4. **Reemplaza las fuentes** si el usuario dio preferencia: actualiza el link de
   Google Fonts en `<head>` y los valores `--font-display`/`--font-sans`. Si no dio
   preferencia, deja el par por defecto (Sora + Inter).

5. **Reemplaza TODO el copy entre corchetes** (`[Titular principal]`, `[Servicio 1]`,
   etc.) con contenido real o placeholder de calidad para ese rubro específico. Un
   placeholder de calidad es concreto y con voz — "Bodegas y naves industriales
   listas para operar en 30 días" en vez de "Los mejores productos del mercado". Si
   el usuario compartió copy real, úsalo tal cual, no lo "mejores" sin que te lo pidan.

6. **Ajusta qué secciones se quedan.** El esqueleto trae por defecto: Nav, Hero, Stat
   band, Propuesta de valor (3 columnas), Servicios, Portafolio/Categorías, Clientes
   (marquee), Blog, CTA final, Footer, FAB. Elimina una sección completa (no la dejes
   con placeholders permanentes) si claramente no aplica al negocio — ver
   `references/design-system.md` → "Cuándo NO usar este esqueleto tal cual". En caso
   de duda, consérvala: el esqueleto completo está pensado para cubrir la mayoría de
   negocios con presencia comercial (servicios, retail, inmobiliaria, catálogo de
   productos, consultoría).

7. **No toques** las clases de componentes (`.fold`, `.card`, `.wrap`, `.nav-pill`,
   `.fab`, `.marquee-track`, `.reveal`), los keyframes, ni el script de scroll/FAB al
   final del archivo — es el "cerebro" reutilizable. Si el usuario pide un cambio
   estructural real (otro orden de secciones, otro tipo de nav, otra animación de
   entrada), es una decisión de diseño legítima — hazla con criterio, pero explica
   qué cambiaste y por qué antes de asumir que rompe el sistema.

8. **Entrega el archivo HTML** al usuario. Es 100% autocontenido (todo el layout es
   CSS puro escrito a mano, sin ningún framework por CDN — la única llamada de red es
   el link de Google Fonts, y es puramente cosmética: si no hay internet al abrirlo,
   cae al fallback genérico de la fuente y el layout no se rompe) — se abre directo
   con doble clic o arrastrando al navegador, sin build step. Menciona en una línea
   que es un mockup de exploración, no el código de producción.

## Variantes de la misma paleta

Si el usuario pide comparar varias paletas sobre la misma estructura (ej. "enséñame
esto en dorado y también en azul"), genera un archivo HTML por variante (mismo
contenido y estructura, solo cambia el bloque de tokens) en vez de intentar hacer
un selector de tema dentro de un solo archivo — es más simple de comparar
abriendo dos pestañas y evita JS innecesario en lo que es, en el fondo, un mockup
estático.

## Cuándo desviarte del esqueleto

Ver `references/design-system.md` para el razonamiento completo detrás de cada
componente y para la tabla de qué representa cada token de color. Resumen rápido:
puedes ajustar radios y tipografía para que el "tono" encaje con la marca (ej. una
fintech técnica pide radios chicos y una fuente display geométrica en vez de los
radios grandes/fuente editorial por defecto), y puedes quitar secciones que no
apliquen al tipo de negocio — pero mantén intactos los componentes fijos (fold,
card, wrap, animaciones, curva de easing única) en cualquier variante.
