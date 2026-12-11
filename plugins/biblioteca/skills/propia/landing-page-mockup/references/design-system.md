# Sistema de diseño — landing-page-mockup

Este documento explica el *porqué* de cada patrón fijo en `assets/base-template.html`,
para que puedas adaptar el mockup con criterio en vez de solo copiar clases sin
entender qué se rompe si las tocas. Viene de un sistema de diseño real en producción
(Tailwind v4 CSS-first, sin `tailwind.config.js` — los tokens viven en un bloque
`@theme`/`:root`), probado en varios proyectos.

## La idea central: separar "qué cambia" de "qué no"

Lo único que debería cambiar entre un mockup y otro es el bloque de tokens al inicio
del `<style>` (`:root { --color-*, --font-*, --radius-* }`) y el copy/contenido. La
estructura, los componentes y las animaciones son el "cerebro" reutilizable — cambiar
el front (la paleta) sin tocar el cerebro es exactamente el punto de esta skill.

## Tokens de color — qué representa cada uno

| Token | Uso | Cómo elegirlo a partir de una paleta dada |
|---|---|---|
| `--color-bg` | Fondo general | El tono más claro/neutro de la paleta. Casi nunca blanco puro — un blanco roto o crema se siente más diseñado. |
| `--color-bg-alt` | Fondo de secciones/tarjetas alternas | Un paso más oscuro que `--color-bg`, mismo tinte de familia (no un gris frío si `--color-bg` es cálido). |
| `--color-ink` | Texto principal | Casi negro, pero tintado con la temperatura de la marca (un negro con un toque del tono de marca, no `#000000` plano). |
| `--color-ink-soft` | Texto secundario/subtítulos | Versión más clara de `--color-ink`, manteniendo legibilidad (contraste AA mínimo sobre `--color-bg`). |
| `--color-accent` | CTAs, links, detalles | El color de marca más saturado/reconocible. Es el que más se repite — debe verse bien tanto en botones grandes como en detalles chicos. |
| `--color-accent-deep` | Hover de accent, texto sobre fondo claro con ese tono | Versión ~20-30% más oscura de `--color-accent`. Nunca un color distinto — es la MISMA familia, más profunda. |
| `--color-secondary` / `--color-secondary-soft` | Segundo acento opcional | Solo si la marca tiene un color secundario real. Si no, iguálalos a `--color-accent`/`--color-accent-deep` o elimina sus usos (badges de categoría, por ejemplo) — no inventes un segundo color porque sí. |
| `--color-line` / `--color-line-strong` | Bordes, separadores | Grises/neutros muy sutiles, casi imperceptibles — nunca deben competir visualmente con el contenido. |

**Regla práctica:** si el usuario solo da 2-3 colores de marca (ej. "azul marino y
dorado"), tú derivas el resto: `bg`/`bg-alt` como neutros muy claros con un tinte
sutil de uno de los colores dados, `ink`/`ink-soft` como neutros muy oscuros, y los
colores dados van a `accent`/`accent-deep` (y `secondary` si aplica). No uses colores
saturados para `bg` — un fondo saturado cansa la vista en una página larga.

## Componentes fijos y su razón de ser

- **`.wrap` / `.wrap-full`** — dos anchos de contenedor: `wrap` (1180px) para
  secciones de lectura (texto, tarjetas), `wrap-full` (1760px, padding fluido con
  `clamp()`) para secciones que deben sentirse más inmersivas/anchas. Úsalo con
  criterio: no todo necesita ser `wrap-full`.

- **`.fold`** — el efecto de "pliegue" (esquina superior redondeada + sombra sutil
  hacia arriba + `margin-top` negativo) es lo que le da a la página la sensación de
  capas apiladas en vez de secciones cortadas a lo bruto. Se alterna con `.fold.alt`
  (fondo `--color-bg-alt`) para crear ritmo visual entre secciones sin necesitar
  líneas divisorias. Aplica esto a TODAS las secciones después del Hero, alternando
  fondo normal/alt.

- **`.card`** — una sola definición de tarjeta compartida por todos los grids
  (servicios, portafolio, blog). Mantener una sola definición es lo que hace que el
  sitio se sienta como un sistema y no como piezas sueltas — no crees variantes de
  tarjeta por sección salvo que el contenido realmente lo exija.

- **Nav "pill flotante"** — flota sobre el contenido (no reserva espacio en el
  documento), centrado arriba. Funciona mejor con 3-5 links + un CTA — si el sitio
  necesita más navegación, considera un patrón de nav distinto en vez de forzar
  todo en la píldora.

- **FAB flotante global** — oculto al cargar, aparece solo después de pasar el Hero
  (vía `IntersectionObserver` sobre `#hero`). La razón de esperar a que pase el Hero:
  el Hero ya tiene su propio CTA visible: mostrar el FAB desde el inicio duplica el
  mismo llamado a la acción sin necesidad.

- **Animaciones — SOLO `opacity`/`transform`** — el template nunca anima `filter`
  (blur, etc.). Un `filter` animado obliga al navegador a repintar la región
  afectada en cada frame; `opacity`/`transform` se resuelven en el compositor/GPU sin
  repintar, así que cuestan casi cero sin importar cuántos elementos haya en pantalla.
  Esto importa especialmente en el `.reveal` (aparece en 10+ tarjetas a la vez al
  hacer scroll) — con `filter` se sentiría con traqueteo, con `opacity`/`transform`
  no. Si necesitas una animación de entrada más llamativa, hazla combinando escala +
  opacity + translate, nunca agregando blur.

- **Una sola curva de easing (`--ease`)** — todo el movimiento del sitio usa el mismo
  `cubic-bezier`. Mezclar curvas de easing entre secciones se siente inconsistente
  aunque el usuario no sepa articular por qué.

- **Marquee de logos** — el array de logos se pinta DOS veces seguidas en el DOM y
  se anima a `translateX(-50%)` (no `-100%`) — así el punto donde el loop "reinicia"
  cae exactamente donde el segundo set ya está en la misma posición que el primero
  arrancó, invisible para el ojo. Si cambias el número de logos, mantén el duplicado
  exacto o el loop se notará.

## Reglas táctiles (si el mockup se pensará también para mobile/PWA)

- Botones de acción: mínimo 48×48px de área táctil.
- `touch-action: manipulation` en botones interactivos — elimina el delay de 300ms
  de doble-tap en navegadores móviles.
- Elementos táctiles adyacentes: usar `gap`, no bordes pegados — más margen de error
  al tocar.

## Cuándo NO usar este esqueleto tal cual

- Producto con una sola oferta (SaaS de un solo plan, app, etc.): la sección de
  Portafolio/Categorías probablemente sobra — elimínala en vez de forzar contenido.
- Sitio sin blog/contenido propio: elimina esa sección en vez de dejarla con
  placeholders permanentes.
- Marca con tono muy distinto al "editorial cálido" del template base (ej. una
  fintech muy técnica): los radios grandes (`--radius-lg: 32px`) y la fuente display
  serif/humanista pueden no encajar — está bien bajar los radios (ver tabla de
  `references/design-system.md` → sección de radios) y elegir una fuente display más
  geométrica/mono, mientras mantengas el resto del sistema (fold, card, wrap,
  animaciones) intacto.
