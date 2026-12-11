---
name: devops
description: >
  CI/CD, contenedores, infraestructura y operaciones seguras. Activa esta skill
  al configurar pipelines de CI/CD, Dockerizar aplicaciones, manejar secrets en
  producción, configurar servidores, escribir Infrastructure as Code, o preparar
  un deploy. Incluye checklist de hardening para producción, gestión de secretos
  y monitoreo.
---

# DevOps Skill

## Principios
1. **Infrastructure as Code** — Todo versionado, nada a mano
2. **Secrets nunca en código** — Variables de entorno o secret manager
3. **Immutable infrastructure** — Containers, no SSH a producción
4. **Pipeline como primera línea de defensa** — Seguridad automatizada en CI

---

## Docker — Configuración segura

### Dockerfile optimizado y seguro
```dockerfile
# ✅ Multi-stage build: imagen final mínima
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build

FROM node:20-alpine AS runner
WORKDIR /app

# ✅ Usuario no root
RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 appuser

# Solo lo necesario
COPY --from=builder --chown=appuser:nodejs /app/dist ./dist
COPY --from=builder --chown=appuser:nodejs /app/node_modules ./node_modules

USER appuser

# ✅ No exponer puertos en imagen (hacerlo en docker-compose)
EXPOSE 3000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget -qO- http://localhost:3000/health || exit 1

CMD ["node", "dist/server.js"]
```

### docker-compose para desarrollo
```yaml
# docker-compose.yml
version: '3.8'

services:
  app:
    build: .
    ports: ["3000:3000"]
    environment:
      - NODE_ENV=development
    env_file: .env                    # ✅ secrets desde archivo
    depends_on:
      db:
        condition: service_healthy
    restart: unless-stopped

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: ${DB_NAME}
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    command: redis-server --requirepass ${REDIS_PASSWORD}
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

---

## CI/CD Pipeline — GitHub Actions

```yaml
# .github/workflows/ci.yml
name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  security-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      # ✅ Escaneo de secretos en el código
      - name: Scan for secrets
        uses: trufflesecurity/trufflehog@main
        with:
          path: ./
          base: ${{ github.event.repository.default_branch }}

      # ✅ Auditoría de dependencias
      - name: Dependency audit
        run: npm audit --audit-level=high

      # ✅ SAST — análisis estático de seguridad
      - name: CodeQL Analysis
        uses: github/codeql-action/init@v3
        with:
          languages: javascript, typescript

  test:
    runs-on: ubuntu-latest
    needs: security-scan
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'

      - run: npm ci
      - run: npm run lint
      - run: npm run type-check
      - run: npm test -- --coverage

      - name: Upload coverage
        uses: codecov/codecov-action@v4

  build-and-push:
    runs-on: ubuntu-latest
    needs: test
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v4

      - name: Build and push Docker image
        uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: |
            ghcr.io/${{ github.repository }}:latest
            ghcr.io/${{ github.repository }}:${{ github.sha }}
          # ✅ Secrets en GitHub Secrets, no en el código
        env:
          DOCKER_USERNAME: ${{ secrets.DOCKER_USERNAME }}
          DOCKER_PASSWORD: ${{ secrets.DOCKER_PASSWORD }}

  deploy:
    runs-on: ubuntu-latest
    needs: build-and-push
    environment: production         # requiere aprobación manual
    steps:
      - name: Deploy to production
        run: |
          # Tu script de deploy aquí
          echo "Deploying ${{ github.sha }}"
```

---

## Gestión de Secretos

### Estructura de `.env.example` (en el repo)
```bash
# .env.example — valores vacíos, solo sirve de referencia
NODE_ENV=
PORT=3000

# Database
DATABASE_URL=
DB_NAME=
DB_USER=
DB_PASSWORD=

# Auth
JWT_SECRET=
ENCRYPTION_KEY=

# External services
EMAIL_SERVICE_URL=
EMAIL_API_KEY=

# Redis
REDIS_URL=
REDIS_PASSWORD=
```

### Generación de secretos fuertes
```bash
# ✅ Generar JWT_SECRET (256 bits)
node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"

# ✅ Generar ENCRYPTION_KEY (256 bits para AES-256)
openssl rand -hex 32

# ✅ Verificar que .env está en .gitignore
echo ".env" >> .gitignore
echo ".env.local" >> .gitignore
echo ".env.production" >> .gitignore
```

### En producción: usar Secret Manager
```typescript
// Para AWS Secrets Manager
import { SecretsManagerClient, GetSecretValueCommand } from "@aws-sdk/client-secrets-manager";

async function getSecret(secretName: string): Promise<string> {
  const client = new SecretsManagerClient({ region: process.env.AWS_REGION });
  const response = await client.send(new GetSecretValueCommand({ SecretId: secretName }));
  return response.SecretString!;
}
```

---

## Nginx — Configuración segura (producción)

```nginx
# /etc/nginx/sites-available/myapp
server {
    listen 80;
    server_name tudominio.com;
    # Redirigir HTTP → HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name tudominio.com;

    ssl_certificate /etc/letsencrypt/live/tudominio.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/tudominio.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Headers de seguridad
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req zone=api burst=20 nodelay;

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## Monitoreo y Alertas

```typescript
// Healthcheck endpoint
app.get('/health', (req, res) => {
  res.json({
    status: 'ok',
    timestamp: new Date().toISOString(),
    version: process.env.APP_VERSION,
    // No exponer información sensible de infra
  });
});

// Métricas básicas a monitorear
const metricsToTrack = [
  'response_time_p95',       // alertar si > 2s
  'error_rate',              // alertar si > 1%
  'auth_failures_per_minute',// alertar si > 50 (posible ataque)
  'db_connection_pool',      // alertar si > 80% utilizado
  'memory_usage',            // alertar si > 85%
];
```

---

## Checklist pre-deploy a producción

- [ ] `npm audit` sin vulnerabilidades críticas/altas
- [ ] Todos los tests pasando (unit + integration)
- [ ] Variables de entorno configuradas en el servidor
- [ ] `.env` y archivos de secretos en `.gitignore`
- [ ] Docker image escaneada (Trivy o equivalente)
- [ ] HTTPS con certificado válido
- [ ] Nginx/proxy con headers de seguridad
- [ ] Rate limiting activo
- [ ] Healthcheck endpoint funcionando
- [ ] Backups de DB configurados y probados
- [ ] Logging centralizado funcionando
- [ ] Alertas de monitoreo configuradas
- [ ] Rollback plan definido
