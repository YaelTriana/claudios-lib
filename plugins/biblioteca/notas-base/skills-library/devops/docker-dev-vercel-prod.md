---
type: skill
nombre: Docker Dev + Vercel Prod
dominio: devops
version: 1.0
origen: [[proyectos/app/<app>]]
tags: [#skill/devops, #stack/docker, #stack/vercel, #stack/vite]
dependencias: []
reutilizable: true
---

# 🐳 Docker Dev + Vercel Prod

## ¿Qué resuelve?

Entorno de desarrollo con HMR dentro de Docker (paridad con Linux en Mac/Windows), y producción en Vercel con deploy automático. Docker nunca va a producción en v4 — solo sirve para levantar el entorno local de forma reproducible.

**Cuándo usarlo:** proyecto React/Vite donde quieres que el entorno dev sea idéntico entre todos los devs (Mac, Windows, Linux) sin instalar Node/npm globalmente.

---

## Comandos del día a día

```bash
# Levantar dev con hot-reload (http://localhost:5173)
docker compose up dev

# Primera vez o tras cambiar package.json
docker compose up dev --build

# Detener
docker compose down

# Limpiar todo (imágenes + volúmenes)
docker compose down --volumes --rmi local
```

---

## `Dockerfile.dev`

```dockerfile
FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
EXPOSE 5173
CMD ["npm", "run", "dev"]
```

## `docker-compose.yml`

```yaml
services:
  dev:
    build:
      context: .
      dockerfile: Dockerfile.dev
    volumes:
      - .:/app
      - /app/node_modules    # ← preservar node_modules del contenedor
    ports:
      - "5173:5173"
    env_file:
      - .env.local
    environment:
      - CHOKIDAR_USEPOLLING=true    # ← HMR en Docker Desktop / WSL2
      - CHOKIDAR_INTERVAL=300
```

---

## Por qué estas configuraciones

| Config | Razón |
|--------|-------|
| `CHOKIDAR_USEPOLLING=true` | Docker Desktop (Mac/Win) y WSL2 no propagan eventos `inotify`. Sin polling, Vite no detecta cambios y el HMR no funciona |
| `/app/node_modules` volumen anónimo | `node_modules` del host tiene binarios nativos para Mac/Win. Son incompatibles con Linux del contenedor. El volumen anónimo preserva el `npm ci` del build |
| `host: '0.0.0.0'` en vite.config | Obligatorio para que el puerto 5173 sea accesible desde fuera del contenedor |
| `env_file: .env.local` | Las variables de Supabase/API se inyectan automáticamente — no hay que agregarlas al compose |

---

## `.env.local` (nunca al repo)

```bash
VITE_SUPABASE_URL=https://xxxx.supabase.co
VITE_SUPABASE_ANON_KEY=eyJ...
# Agregar otras variables VITE_* necesarias
```

Verificar en `.gitignore`:
```
.env.local
.env*.local
```

---

## Adaptar a nuevo proyecto

**Cambiar:** versión de Node en `FROM node:XX-alpine` según el proyecto
**Cambiar:** puerto si el proyecto usa uno distinto a 5173
**Agregar:** más servicios en `docker-compose.yml` si necesitas BD local, Redis, etc.
**Quitar:** `CHOKIDAR_USEPOLLING` si todos los devs están en Linux nativo (no Docker Desktop)

### Checklist de integración
- [ ] Crear `Dockerfile.dev` con la versión correcta de Node
- [ ] Crear `docker-compose.yml` con el volumen anónimo de `node_modules`
- [ ] Confirmar `host: '0.0.0.0'` en `vite.config.ts`
- [ ] Crear `.env.local` con las variables necesarias
- [ ] Añadir `.env.local` al `.gitignore`
- [ ] Añadir `Dockerfile.prod` y `nginx.conf` opcionales para deploy alternativo
