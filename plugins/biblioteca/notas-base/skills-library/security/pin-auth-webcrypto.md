---
type: skill
nombre: PIN Auth con Web Crypto API
dominio: security
version: 1.0
origen: [[proyectos/app/<app>]]
tags: [#skill/security, #patron/pin-auth, #stack/web-crypto]
dependencias: []
reutilizable: true
---

# 🔐 PIN Auth con Web Crypto API

## ¿Qué resuelve?

Autenticación local sin servidor, protegida con PIN de N dígitos. Deriva una `CryptoKey` AES-GCM a partir del PIN via PBKDF2, que vive **solo en memoria** durante la sesión. Incluye lockout progresivo contra fuerza bruta.

**Cuándo usarlo:** app de uso privado/físico (tablet de negocio, app personal, kiosk) donde no quieres Supabase Auth / OAuth pero sí quieres proteger los datos en reposo.

---

## Flujo de datos

```
SETUP (primer uso):
  generateSalt() ──→ guardar salt (no secreto)
  hashPin(pin)   ──→ guardar pinHash
  deriveKey(pin, salt) ──→ CryptoKey en memoria ──→ 'unlocked'

UNLOCK:
  cargar salt + pinHash
  hashPin(inputPin) === pinHash ?
    SÍ → deriveKey → CryptoKey en memoria → 'unlocked'
    NO → incrementar intentos → lockout progresivo

IDLE / LOGOUT:
  CryptoKey = null  (limpiar referencia)
  → 'locked'
```

---

## Módulo `crypto.ts` — pegar y usar

```typescript
// Sin librerías externas. Solo Web Crypto API nativa.

export async function hashPin(pin: string): Promise<string> {
  const encoded = new TextEncoder().encode(pin)
  const buffer  = await crypto.subtle.digest('SHA-256', encoded)
  return Array.from(new Uint8Array(buffer))
    .map(b => b.toString(16).padStart(2, '0')).join('')
}

export async function deriveKey(pin: string, saltB64: string): Promise<CryptoKey> {
  const salt   = base64ToUint8Array(saltB64)
  const keyMat = await crypto.subtle.importKey(
    'raw', new TextEncoder().encode(pin), 'PBKDF2', false, ['deriveKey']
  )
  return crypto.subtle.deriveKey(
    { name: 'PBKDF2', salt, iterations: 100_000, hash: 'SHA-256' },
    keyMat,
    { name: 'AES-GCM', length: 256 },
    false, ['encrypt', 'decrypt']
  )
}

export async function encryptData(plaintext: string, key: CryptoKey): Promise<string> {
  const iv        = crypto.getRandomValues(new Uint8Array(12))
  const encoded   = new TextEncoder().encode(plaintext)
  const encrypted = await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, key, encoded)
  return JSON.stringify({ iv: uint8ArrayToBase64(iv), data: uint8ArrayToBase64(new Uint8Array(encrypted)) })
}

export async function decryptData(ciphertext: string, key: CryptoKey): Promise<string> {
  try {
    const { iv, data } = JSON.parse(ciphertext)
    const decrypted = await crypto.subtle.decrypt(
      { name: 'AES-GCM', iv: base64ToUint8Array(iv) }, key, base64ToUint8Array(data)
    )
    return new TextDecoder().decode(decrypted)
  } catch { throw new Error('DECRYPT_FAILED') }
}

export function generateSalt(): string {
  return uint8ArrayToBase64(crypto.getRandomValues(new Uint8Array(16)))
}

function uint8ArrayToBase64(arr: Uint8Array): string { return btoa(String.fromCharCode(...arr)) }
function base64ToUint8Array(b64: string): Uint8Array { return Uint8Array.from(atob(b64), c => c.charCodeAt(0)) }
```

---

## Estados del SecurityGate

```
'loading' → 'setup' | 'locked' | 'offline_setup'
'setup'   → 'unlocked'
'locked'  → 'unlocked' | 'locked_out'
'unlocked' → 'locked'  (idle 30min)
```

## Lockout progresivo

```typescript
const LOCKOUT_MS = [0, 0, 0, 0, 0, 30_000, 60_000, 120_000]
// Primeros 5 intentos: sin delay
// Intento 6: 30s  |  7: 60s  |  8+: 120s
// Nivel en localStorage (persiste entre sesiones)
// Contador en sessionStorage (reset al cerrar tab)
```

---

## Decisiones de seguridad

| Decisión | Razón |
|----------|-------|
| PBKDF2 100k iter | PIN 4 dígitos = 10k combos × 100ms = ~17min fuerza bruta |
| AES-GCM (autenticado) | Detecta tampering del ciphertext |
| IV nuevo por escritura | Evita nonce reuse en AES-GCM |
| CryptoKey no serializable | No puede salir de memoria (propiedad de la API) |
| Salt no es secreto | Permite sync multi-dispositivo con el mismo PIN |

---

## Adaptar a nuevo proyecto

**Cambiar:** Dónde se guarda el salt/pinHash (localforage, Supabase, AsyncStorage)
**No cambiar:** `crypto.ts` completo — es agnóstico al storage
**Extender:** Aumentar dígitos del PIN (6→más seguro), cambiar iteraciones PBKDF2
**Quitar:** Lockout si es app personal sin riesgo de acceso físico no autorizado

### Checklist de integración
- [ ] Copiar `crypto.ts` sin modificaciones
- [ ] Decidir storage para salt + pinHash (localforage / Supabase / MMKV)
- [ ] Implementar `SecurityGate` con los 5 estados
- [ ] Conectar `CryptoKey` al store de datos para cifrar/descifrar
- [ ] Agregar `useIdleTimer` si hay riesgo de dispositivo desatendido
