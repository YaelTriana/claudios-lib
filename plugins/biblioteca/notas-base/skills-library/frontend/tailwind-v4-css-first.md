---
type: skill
nombre: Tailwind v4 CSS-first Design System
dominio: frontend
version: 1.0
origen: [[proyectos/app/<app>]]
tags: [#skill/frontend, #stack/tailwind, #patron/design-system]
dependencias: []
reutilizable: true
---

# 🎨 Tailwind v4 CSS-first Design System

## ¿Qué resuelve?

Sistema de diseño con Tailwind v4 sin `tailwind.config.js`. Los tokens (colores, fuentes, radios, sombras) se definen directamente en CSS con `@theme {}`. El resultado es un sistema visual consistente, adaptable a cualquier marca.

**Cuándo usarlo:** cualquier proyecto con Tailwind v4 donde quieras un design system propio sin el overhead de configuración JS.

---

## Estructura de `index.css`

```css
@import "tailwindcss";

@theme {
  /* ── Tipografía ── */
  --font-sans:  'Tu Font Sans', sans-serif;
  --font-serif: 'Tu Font Serif', serif;  /* opcional */

  /* ── Paleta (definir según marca del proyecto) ── */
  --color-bg-primary:    #FFFFFF;
  --color-bg-secondary:  #F5F5F5;
  --color-surface:       #EEEEEE;
  --color-text-primary:  #111111;
  --color-text-muted:    #666666;
  --color-accent:        #0066FF;
  --color-accent-hover:  #0044CC;
  --color-danger:        #CC2200;
  --color-success:       #226600;

  /* ── Spacing / radios si los necesitas globales ── */
  --radius-card:  16px;
  --radius-btn:   8px;
}

body {
  font-family: theme('fontFamily.sans');
  background-color: var(--color-bg-primary);
  color: var(--color-text-primary);
  -webkit-tap-highlight-color: transparent;  /* eliminar highlight táctil en móvil */
}

h1, h2, h3 { font-family: theme('fontFamily.serif'); }
```

---

## Design tokens — ejemplo proyecto <app>

Ver [[proyectos/app/docs/design-tokens]] para la paleta completa con colores, tipografía, radios y sombras exactos del proyecto <app>.

**Paleta de la app (referencia):**
- Fondo: `#FDFBF7` (crema)
- Superficie: `#EBE1D5` (madera clara)
- Primario: `#5C3D2E` (café oscuro)
- Peligro: `#D9534F`
- Éxito: `#6B8E23`

---

## Navegación mobile-first sin react-router

Para apps de 2–4 vistas, el router de estado es más simple:

```typescript
// En el store de Zustand:
type Tab = 'home' | 'lista' | 'reportes'
activeTab: Tab

// En MainLayout:
{activeTab === 'home'     && <HomeView />}
{activeTab === 'lista'    && <ListView />}
{activeTab === 'reportes' && <ReportsView />}
```

## Bottom Navigation

```
position: fixed, bottom: 0, width: 100%
background: rgba(255,255,255,0.95) + backdrop-filter: blur(10px)
border-top: 1px solid var(--color-surface)
padding-bottom: calc(12px + env(safe-area-inset-bottom))  ← iPhone notch
z-index: 100

Área táctil mínima por tab: 80px ancho × 56px alto
Iconos: lucide-react (24px)
Labels: 0.7rem, font-weight 600
```

---

## Reglas táctiles (mobile-first)

- Botones de acción: mínimo **48×48px** (recomendación Apple/Google)
- Botones en numpad PIN: mínimo **64×64px**
- Usar `gap` entre elementos interactivos (no border entre botones tocables)
- `touch-action: manipulation` en botones para eliminar delay 300ms

---

## Adaptar a nuevo proyecto

1. **Definir paleta** en `@theme {}` según la identidad del proyecto
2. **Elegir fuentes** (Google Fonts → agregar en `index.html`)
3. **Ajustar radios** según si es UI redondeada (apps) o angular (enterprise)
4. **Mantener la estructura de clases** — los componentes usan `var(--color-*)` directamente cuando Tailwind no alcanza

### Checklist de integración
- [ ] `npm i -D @tailwindcss/vite` (Tailwind v4)
- [ ] Añadir `tailwindcss()` como PRIMER plugin en `vite.config.ts`
- [ ] Definir tokens de marca en `@theme {}`
- [ ] Importar fuentes en `index.html`
- [ ] Verificar que NO existe `tailwind.config.js` (rompe Tailwind v4)
