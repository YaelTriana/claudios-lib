---
name: frontend
description: >
  Desarrollo frontend seguro, accesible y escalable. Activa esta skill al crear
  componentes UI, formularios, manejo de estado, fetching de datos, routing del
  lado del cliente, o cualquier código que corra en el browser. Incluye patrones
  para React/Next.js, sanitización de HTML, Content Security Policy, prevención
  de XSS, y arquitectura de componentes escalable.
---

# Frontend Skill

## Principios fundamentales
1. **Nunca confíes en datos del servidor** — sanitiza antes de renderizar
2. **Inputs son territorio hostil** — valida en cliente Y servidor
3. **Estado mínimo necesario** — no almacenar datos sensibles en localStorage
4. **Componentes con responsabilidad única** — facilitan testing y mantenimiento

---

## Seguridad en el Browser

### Prevención de XSS
```tsx
// ✅ React escapa automáticamente en JSX
const SafeComponent = ({ userInput }: { userInput: string }) => (
  <p>{userInput}</p> // seguro: React escapa HTML entities
);

// ⚠️ dangerouslySetInnerHTML SOLO con contenido sanitizado
import DOMPurify from 'dompurify';
const SafeHTML = ({ html }: { html: string }) => (
  <div dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(html) }} />
);

// ❌ NUNCA sin sanitización
const UnsafeHTML = ({ html }: { html: string }) => (
  <div dangerouslySetInnerHTML={{ __html: html }} /> // XSS directo
);
```

### Content Security Policy (CSP)
```typescript
// next.config.js
const cspHeader = `
  default-src 'self';
  script-src 'self' 'nonce-${nonce}';
  style-src 'self' 'unsafe-inline';
  img-src 'self' data: https:;
  font-src 'self';
  connect-src 'self' https://api.tudominio.com;
  frame-ancestors 'none';
  base-uri 'self';
  form-action 'self';
`.replace(/\s{2,}/g, ' ').trim();
```

### Almacenamiento seguro en el cliente
```typescript
// ✅ Dónde guardar qué
// sessionStorage: datos de sesión temporal (no sensibles)
// localStorage: preferencias de UI (NUNCA tokens o datos sensibles)
// httpOnly cookie: tokens de auth (NO accesible desde JS)
// memory (useState/zustand): tokens efímeros en memoria

// ❌ NUNCA así
localStorage.setItem('authToken', token); // vulnerable a XSS
localStorage.setItem('userPassword', password); // crítico

// ✅ Los tokens de auth van en cookies httpOnly (configuración del backend)
// El frontend solo lee el estado de auth, no el token en sí
```

---

## Formularios seguros

```tsx
// ✅ Patrón completo: validación + sanitización + CSRF
import { useForm } from 'react-hook-form';
import { z } from 'zod';
import { zodResolver } from '@hookform/resolvers/zod';

const loginSchema = z.object({
  email: z.string().email('Email inválido').max(255).toLowerCase().trim(),
  password: z.string().min(8).max(128),
});

type LoginForm = z.infer<typeof loginSchema>;

export function LoginForm() {
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<LoginForm>({
    resolver: zodResolver(loginSchema),
  });

  const onSubmit = async (data: LoginForm) => {
    try {
      await login(data); // datos ya validados y sanitizados
    } catch (error) {
      // Mensaje genérico, no revelar si el email existe
      toast.error('Credenciales incorrectas');
    }
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} noValidate>
      <input
        type="email"
        autoComplete="email"
        aria-describedby={errors.email ? 'email-error' : undefined}
        {...register('email')}
      />
      {errors.email && (
        <span id="email-error" role="alert">{errors.email.message}</span>
      )}
      {/* ... */}
      <button type="submit" disabled={isSubmitting}>
        {isSubmitting ? 'Entrando...' : 'Entrar'}
      </button>
    </form>
  );
}
```

---

## Arquitectura de Componentes Escalable

### Estructura de carpetas
```
src/
├── app/                    # Rutas (Next.js App Router)
│   ├── (auth)/             # Route groups para layouts
│   ├── (dashboard)/
│   └── api/                # API routes
├── components/
│   ├── ui/                 # Componentes base (Button, Input, etc.)
│   ├── features/           # Componentes de dominio (LoginForm, UserCard)
│   └── layouts/            # Layouts reutilizables
├── hooks/                  # Custom hooks
├── lib/                    # Utilidades, configuración de clientes
├── stores/                 # Estado global (Zustand / Redux)
├── types/                  # TypeScript types compartidos
└── utils/                  # Funciones puras
```

### Patrones recomendados

```tsx
// ✅ Componente con separación de responsabilidades
// components/features/UserProfile/UserProfile.tsx
interface UserProfileProps {
  userId: string;
}

export function UserProfile({ userId }: UserProfileProps) {
  const { data, isLoading, error } = useUserProfile(userId); // hook maneja fetching

  if (isLoading) return <UserProfileSkeleton />;
  if (error) return <ErrorBoundary error={error} />;
  if (!data) return null;

  return <UserProfileView user={data} />; // componente puro de presentación
}

// hooks/useUserProfile.ts
export function useUserProfile(userId: string) {
  return useQuery({
    queryKey: ['user', userId],
    queryFn: () => api.users.getProfile(userId),
    staleTime: 5 * 60 * 1000, // 5 minutos
  });
}
```

---

## Fetching de datos seguro

```typescript
// lib/api-client.ts — Cliente centralizado con interceptors
import ky from 'ky';

export const apiClient = ky.create({
  prefixUrl: process.env.NEXT_PUBLIC_API_URL,
  credentials: 'include', // incluir cookies httpOnly
  hooks: {
    beforeRequest: [
      (request) => {
        // CSRF token si aplica
        const csrfToken = getCsrfToken();
        if (csrfToken) request.headers.set('X-CSRF-Token', csrfToken);
      }
    ],
    afterResponse: [
      async (request, options, response) => {
        if (response.status === 401) {
          // Intentar refresh token, si falla → logout
          await refreshTokenOrLogout();
        }
      }
    ]
  },
  retry: { limit: 2, statusCodes: [408, 429, 503] },
});
```

---

## Accesibilidad (A11y) — No negociable

```tsx
// ✅ Siempre incluir:
// - aria-label en iconos sin texto
// - role="alert" en mensajes de error dinámicos
// - Manejo de foco en modales
// - Contraste de color ≥ 4.5:1 (WCAG AA)
// - Navegación por teclado en componentes interactivos

// Modal accesible
export function Modal({ isOpen, onClose, title, children }) {
  const focusTrap = useFocusTrap(isOpen);

  return isOpen ? (
    <div role="dialog" aria-modal="true" aria-labelledby="modal-title" ref={focusTrap}>
      <h2 id="modal-title">{title}</h2>
      {children}
      <button onClick={onClose} aria-label="Cerrar modal">×</button>
    </div>
  ) : null;
}
```

---

## Performance y escalabilidad

```tsx
// ✅ Code splitting por ruta (automático en Next.js)
// ✅ Lazy loading de componentes pesados
const HeavyChart = lazy(() => import('./HeavyChart'));

// ✅ Memoización estratégica (no prematura)
const expensiveValue = useMemo(() => computeExpensive(data), [data]);
const stableCallback = useCallback(() => handler(id), [id]);

// ✅ Imágenes optimizadas
import Image from 'next/image';
<Image src="/hero.jpg" alt="Hero" width={1200} height={600} priority />
```

---

## Checklist por componente

- [ ] ¿Sanitizo HTML dinámico con DOMPurify?
- [ ] ¿Valido inputs con Zod/Yup antes de enviar?
- [ ] ¿Manejo estados de loading, error y vacío?
- [ ] ¿El componente es accesible (aria, foco, contraste)?
- [ ] ¿No almaceno datos sensibles en localStorage?
- [ ] ¿Uso TypeScript estrictamente (no `any`)?
- [ ] ¿El componente tiene responsabilidad única?
