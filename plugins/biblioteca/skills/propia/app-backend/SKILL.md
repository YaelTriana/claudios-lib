---
name: backend
description: >
  APIs y servicios backend seguros y escalables. Activa esta skill al crear
  endpoints REST o GraphQL, middleware de autenticación/autorización, servicios
  de negocio, manejo de archivos, integraciones con terceros, jobs asíncronos,
  o cualquier lógica del lado del servidor. Incluye patrones para Node.js,
  Python y arquitectura de microservicios.
---

# Backend Skill

## Principios fundamentales
1. **Valida en el borde** — Validar input en el primer punto de entrada
2. **Errores explícitos, mensajes genéricos** — Log detallado internamente, respuesta genérica al cliente
3. **Stateless cuando sea posible** — Facilita escalabilidad horizontal
4. **Idempotencia** — Operaciones que se pueden repetir sin efectos secundarios

---

## Arquitectura de API

### Estructura de proyecto (Node.js/Express)
```
src/
├── api/
│   ├── routes/             # Definición de rutas
│   ├── controllers/        # Manejo de request/response
│   ├── middleware/         # Auth, validation, rate limit, error handling
│   └── validators/         # Schemas de validación (Zod)
├── services/               # Lógica de negocio
├── repositories/           # Acceso a datos (abstrae la DB)
├── domain/                 # Entidades y tipos de dominio
├── infrastructure/         # DB clients, cache, queues, external APIs
├── config/                 # Variables de entorno, configuración
└── utils/                  # Funciones utilitarias
```

### Controlador seguro — patrón completo

```typescript
// api/controllers/users.controller.ts
import { Request, Response, NextFunction } from 'express';
import { createUserSchema } from '../validators/users.validator';
import { UserService } from '../../services/user.service';

export async function createUser(req: Request, res: Response, next: NextFunction) {
  try {
    // 1. Validar input
    const validatedData = createUserSchema.parse(req.body);

    // 2. Verificar permisos (si aplica)
    if (!req.user?.can('users:create')) {
      return res.status(403).json({ error: 'Forbidden' });
    }

    // 3. Ejecutar lógica de negocio
    const user = await UserService.create(validatedData);

    // 4. Respuesta sin datos sensibles
    res.status(201).json({ id: user.id, email: user.email, createdAt: user.createdAt });
  } catch (error) {
    next(error); // pasa al error handler global
  }
}
```

---

## Autenticación y Autorización

### JWT seguro
```typescript
// infrastructure/auth/jwt.ts
import jwt from 'jsonwebtoken';

const ACCESS_TOKEN_EXPIRY = '15m';
const REFRESH_TOKEN_EXPIRY = '7d';

export function signAccessToken(payload: { userId: string; role: string }) {
  return jwt.sign(payload, process.env.JWT_SECRET!, {
    expiresIn: ACCESS_TOKEN_EXPIRY,
    algorithm: 'HS256',
    issuer: 'tu-app',
    audience: 'tu-app-users',
  });
}

export function verifyToken(token: string) {
  return jwt.verify(token, process.env.JWT_SECRET!, {
    algorithms: ['HS256'],
    issuer: 'tu-app',
    audience: 'tu-app-users',
  });
}
```

### Middleware de autenticación
```typescript
// api/middleware/authenticate.ts
export async function authenticate(req: Request, res: Response, next: NextFunction) {
  const token = req.cookies['access_token']; // preferir cookie httpOnly

  if (!token) {
    return res.status(401).json({ error: 'Unauthorized' });
  }

  try {
    const payload = verifyToken(token);
    req.user = await UserRepository.findById(payload.userId);
    if (!req.user) return res.status(401).json({ error: 'Unauthorized' });
    next();
  } catch {
    // No revelar si fue expirado o inválido
    res.status(401).json({ error: 'Unauthorized' });
  }
}
```

### RBAC — Control de acceso por roles
```typescript
// api/middleware/authorize.ts
export function authorize(permission: string) {
  return (req: Request, res: Response, next: NextFunction) => {
    if (!req.user?.permissions.includes(permission)) {
      return res.status(403).json({ error: 'Forbidden' });
    }
    next();
  };
}

// Uso en rutas
router.delete('/users/:id',
  authenticate,
  authorize('users:delete'),
  deleteUser
);
```

---

## Validación de Input

```typescript
// api/validators/users.validator.ts
import { z } from 'zod';

export const createUserSchema = z.object({
  email: z.string().email().max(255).toLowerCase().trim(),
  password: z
    .string()
    .min(8)
    .max(128)
    .regex(/[A-Z]/, 'Debe tener al menos una mayúscula')
    .regex(/[0-9]/, 'Debe tener al menos un número'),
  name: z.string().min(1).max(100).trim(),
  role: z.enum(['user', 'admin']).default('user'),
});

export type CreateUserInput = z.infer<typeof createUserSchema>;
```

---

## Rate Limiting

```typescript
// api/middleware/rateLimit.ts
import rateLimit from 'express-rate-limit';
import RedisStore from 'rate-limit-redis';

// Rate limit estricto para auth
export const authRateLimit = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutos
  max: 10, // 10 intentos por ventana
  standardHeaders: true,
  legacyHeaders: false,
  store: new RedisStore({ client: redisClient }),
  handler: (req, res) => res.status(429).json({
    error: 'Demasiados intentos. Espera 15 minutos.'
  }),
});

// Rate limit general para API
export const apiRateLimit = rateLimit({
  windowMs: 60 * 1000,
  max: 100, // 100 req/min por IP
  store: new RedisStore({ client: redisClient }),
});
```

---

## Manejo Global de Errores

```typescript
// api/middleware/errorHandler.ts
import { ZodError } from 'zod';

export function errorHandler(err: Error, req: Request, res: Response, next: NextFunction) {
  // Log detallado internamente
  logger.error({
    error: err.message,
    stack: err.stack,
    path: req.path,
    method: req.method,
    userId: req.user?.id,
  });

  // Respuesta genérica al cliente
  if (err instanceof ZodError) {
    return res.status(400).json({
      error: 'Datos inválidos',
      details: err.errors.map(e => ({ field: e.path.join('.'), message: e.message })),
    });
  }

  if (err instanceof AppError) {
    return res.status(err.statusCode).json({ error: err.publicMessage });
  }

  // Error inesperado — nunca revelar detalles en producción
  res.status(500).json({ error: 'Internal server error' });
}
```

---

## Subida y Manejo de Archivos

```typescript
// ✅ Validar tipo, tamaño y contenido
import multer from 'multer';
import { fileTypeFromBuffer } from 'file-type';

const upload = multer({
  limits: { fileSize: 5 * 1024 * 1024 }, // 5MB máximo
  fileFilter: (req, file, cb) => {
    const allowed = ['image/jpeg', 'image/png', 'image/webp', 'application/pdf'];
    if (!allowed.includes(file.mimetype)) {
      return cb(new Error('Tipo de archivo no permitido'));
    }
    cb(null, true);
  },
  storage: multer.memoryStorage(), // procesar en memoria, no disco
});

// Verificar el contenido real (no solo el MIME declarado)
async function validateFileContent(buffer: Buffer, declaredMime: string) {
  const detected = await fileTypeFromBuffer(buffer);
  if (!detected || detected.mime !== declaredMime) {
    throw new Error('El contenido del archivo no coincide con su tipo declarado');
  }
}
```

---

## CORS — Configuración segura

```typescript
import cors from 'cors';

const allowedOrigins = process.env.ALLOWED_ORIGINS!.split(',');

app.use(cors({
  origin: (origin, callback) => {
    if (!origin || allowedOrigins.includes(origin)) {
      callback(null, true);
    } else {
      callback(new Error('Not allowed by CORS'));
    }
  },
  credentials: true,
  methods: ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'],
  allowedHeaders: ['Content-Type', 'Authorization', 'X-CSRF-Token'],
}));
```

---

## Checklist por endpoint

- [ ] ¿Valido el body/params/query con Zod?
- [ ] ¿Verifico autenticación y autorización?
- [ ] ¿El endpoint tiene rate limiting?
- [ ] ¿Los errores no revelan información sensible?
- [ ] ¿Las queries a DB usan parameterized queries?
- [ ] ¿Loggeo eventos de seguridad relevantes?
- [ ] ¿La respuesta excluye campos sensibles (password, tokens)?
- [ ] ¿Manejo el caso de recurso no encontrado vs. no autorizado?
