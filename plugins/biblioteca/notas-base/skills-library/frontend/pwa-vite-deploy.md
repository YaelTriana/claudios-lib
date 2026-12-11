---
type: skill
nombre: PWA con Vite + Vercel + CSP
dominio: frontend
version: 1.0
origen: [[proyectos/app/<app>]]
tags: [#skill/frontend, #patron/pwa, #stack/vite, #stack/vercel]
dependencias: []
reutilizable: true
---

# 🚀 PWA con Vite + Vercel + CSP Headers

## ¿Qué resuelve?

Configuración completa para convertir una app React/Vite en PWA instalable, con Service Worker, cache de assets, Content-Security-Policy estricta, y deploy automático en Vercel. Sin configuración manual de webpack.

**Cuándo usarlo:** cualquier app web que necesite ser instalable en móvil/desktop, funcionar parcialmente offline, y estar en producción en Vercel.

---

## `vite.config.ts` — configuración completa

```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'   // si usas Tailwind v4
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig({
  plugins: [
    tailwindcss(),  // PRIMERO si usas Tailwind v4
    react(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['favicon.ico', 'apple-touch-icon.png'],
      manifest: {
        name: 'Nombre Completo de la App',
        short_name: 'AppName',
        description: 'Descripción breve',
        theme_color: '#XXXXXX',     // ← adaptar
        background_color: '#FFFFFF', // ← adaptar
        display: 'standalone',
        orientation: 'portrait',
        icons: [
          { src: '/icons/icon-192x192.png', sizes: '192x192', type: 'image/png' },
          { src: '/icons/icon-512x512.png', sizes: '512x512', type: 'image/png', purpose: 'any maskable' }
        ]
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,ico,png,svg,woff2}'],
        navigateFallbackDenylist: [/^\/api/],  // no interceptar rutas API
        runtimeCaching: [
          {
            urlPattern: /^https:\/\/fonts\.googleapis\.com\/.*/i,
            handler: 'CacheFirst',
            options: {
              cacheName: 'google-fonts-cache',
              expiration: { maxEntries: 10, maxAgeSeconds: 31_536_000 },
              cacheableResponse: { statuses: [0, 200] }
            }
          }
        ]
      },
      devOptions: { enabled: false }  // NO activar SW en dev (rompe HMR)
    })
  ],
  server: {
    host: '0.0.0.0',  // obligatorio para Docker HMR
    port: 5173,
    headers: { /* CSP de desarrollo — ver abajo */ }
  }
})
```

---

## Content-Security-Policy

La misma CSP va en dos lugares: `vite.config.ts` (dev) y `vercel.json` (prod).

```
default-src 'self';
script-src 'self';
style-src 'self' 'unsafe-inline' https://fonts.googleapis.com;
font-src 'self' https://fonts.gstatic.com;
img-src 'self' data: blob:;
connect-src 'self' https://*.supabase.co wss://*.supabase.co;  ← adaptar
worker-src 'self' blob:;
```

> Ajustar `connect-src` según los dominios externos que use la app.

---

## `vercel.json`

```json
{
  "rewrites": [{ "source": "/(.*)", "destination": "/index.html" }],
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        { "key": "Content-Security-Policy", "value": "... (CSP de arriba en una línea)" },
        { "key": "X-Content-Type-Options", "value": "nosniff" },
        { "key": "X-Frame-Options",        "value": "DENY" },
        { "key": "Referrer-Policy",        "value": "no-referrer" },
        { "key": "Permissions-Policy",     "value": "geolocation=(), camera=(), microphone=()" }
      ]
    },
    { "source": "/sw.js",           "headers": [{ "key": "Cache-Control", "value": "no-store, no-cache, must-revalidate" }] },
    { "source": "/workbox-(.*)",    "headers": [{ "key": "Cache-Control", "value": "no-store, no-cache, must-revalidate" }] },
    { "source": "/(.*)\\.webmanifest", "headers": [
      { "key": "Cache-Control", "value": "public, max-age=86400" },
      { "key": "Content-Type", "value": "application/manifest+json" }
    ]}
  ]
}
```

> **Crítico:** El SW y workbox con `no-store` para que Vercel no cachee versiones viejas del service worker.

---

## Setup en Vercel

```
1. Importar repo en vercel.com
2. Framework: Vite (auto-detectado)
3. Environment Variables → agregar VITE_* necesarias
4. Deploy → cada push a main redespliega automáticamente
```

---

## Adaptar a nuevo proyecto

**Cambiar:** `name`, `short_name`, `theme_color`, `background_color` en el manifest
**Cambiar:** `connect-src` en CSP según los dominios externos (Firebase, APIs, etc.)
**Quitar:** `tailwindcss()` si no usas Tailwind v4
**Quitar:** entradas de `runtimeCaching` de Google Fonts si no las usas
**Añadir:** más entradas en `runtimeCaching` para APIs que quieras cachear offline

### Checklist de integración
- [ ] `npm i -D vite-plugin-pwa`
- [ ] Generar iconos 192×192 y 512×512 (usar https://maskable.app)
- [ ] Ajustar manifest con nombre y colores del proyecto
- [ ] Ajustar CSP con los dominios externos reales
- [ ] Verificar que `navigateFallbackDenylist` cubre tus rutas API
- [ ] Confirmar que `.env.local` está en `.gitignore`
