---
type: skill
nombre: Offline-First Sync
dominio: backend
version: 1.0
origen: [[proyectos/app/<app>]]
tags: [#skill/backend, #patron/offline-first, #stack/supabase, #stack/zustand]
dependencias: [[[skills-library/security/pin-auth-webcrypto]]]
reutilizable: true
---

# 📡 Offline-First Sync

## ¿Qué resuelve?

Permite que la app funcione completamente sin conexión. Los cambios se encolan localmente y se sincronizan con Supabase cuando hay conexión disponible. El merge de datos remotos usa last-write-wins con ID estable para evitar duplicados.

**Cuándo usarlo:** app móvil/tablet con conectividad intermitente, donde la UX no puede bloquearse esperando respuesta del servidor.

---

## Arquitectura

```
[UI] ──→ [Zustand (memoria)] ──→ [encryptedStorage (disco)]
              ↓
         [SyncQueue]
              ↓ (cuando online && tiene CryptoKey)
         [Supabase]
              ↓ (Realtime WebSocket)
         [Otros dispositivos]
```

**Regla de oro:** El estado local es la fuente de verdad para la UI. Supabase es el canal de distribución entre dispositivos, no el estado autoritativo.

---

## `SyncQueue` — clase de cola

```typescript
type SyncOperation =
  | { type: 'UPSERT_PRODUCT';  payload: Product }
  | { type: 'UPSERT_MOVEMENT'; payload: Movement }
  | { type: 'DELETE_PRODUCT';  payload: { id: string } }

class SyncQueue {
  private queue: SyncOperation[] = []
  private cryptoKey: CryptoKey | null = null
  private processing = false

  setCryptoKey(key: CryptoKey | null) {
    this.cryptoKey = key
    if (key && this.queue.length > 0) this.flush()  // procesar pendientes al autenticar
  }

  enqueue(op: SyncOperation) {
    this.queue.push(op)
    if (navigator.onLine && this.cryptoKey) this.flush()
  }

  async flush() {
    if (this.processing || !this.cryptoKey || !navigator.onLine) return
    this.processing = true
    try {
      while (this.queue.length > 0) {
        await this.processOperation(this.queue[0])
        this.queue.shift()  // solo sacar si exitoso
      }
    } finally {
      this.processing = false
    }
  }
}
export const syncQueue = new SyncQueue()
```

---

## Merge strategy (last-write-wins)

```typescript
// Para entidades con createdAt o updatedAt:
mergeRemoteProducts: (remoteProducts) => {
  set(state => {
    const merged = [...state.products]
    for (const remote of remoteProducts) {
      const localIdx = merged.findIndex(p => p.id === remote.id)
      if (localIdx === -1) {
        merged.push(remote)         // nuevo registro
      } else {
        const local = merged[localIdx]
        if (new Date(remote.createdAt) > new Date(local.createdAt)) {
          merged[localIdx] = remote // remoto más reciente gana
        }
        // local más reciente: no hacer nada (ya está en cola para subir)
      }
    }
    return { products: merged }
  })
}

// Para append-only (movimientos, logs):
mergeRemoteMovements: (remoteMovements) => {
  set(state => {
    const ids = new Set(state.movements.map(m => m.id))
    const newMovements = remoteMovements.filter(m => !ids.has(m.id))
    return { movements: [...state.movements, ...newMovements] }
  })
}
```

---

## Indicador de estado en UI

```
isOnline  isSyncing  →  Estado visual
false     -          →  🔴 "Sin conexión"  (punto rojo parpadeante)
true      true       →  ⏳ "Sincronizando..."  (spinner)
true      false      →  🟢 "Sincronizado"  (desaparece a los 3s)
```

---

## Adaptar a nuevo proyecto

**El patrón completo es genérico.** Para adaptarlo:

1. **Cambiar los tipos de `SyncOperation`** según tus entidades (Producto, Pedido, Cliente, etc.)
2. **Cambiar `processOperation`** según tu API (Supabase, REST, GraphQL)
3. **Quitar cifrado** si los datos no son sensibles (eliminar `encryptData` del processOperation)
4. **Cambiar el storage** del Zustand persist (localforage → AsyncStorage en React Native, MMKV, etc.)

### Checklist de integración
- [ ] Copiar `SyncQueue` y ajustar tipos de operación
- [ ] Implementar `mergeRemote*` en el store por cada entidad
- [ ] Agregar listeners `window.addEventListener('online', syncQueue.flush)`
- [ ] Exponer `isOnline` e `isSyncing` en el store para el indicador UI
- [ ] Llamar `syncQueue.setCryptoKey(null)` al hacer logout/lock

### Variante sin cifrado
Si los datos no son sensibles, el `processOperation` simplifica a:
```typescript
// Sin encryptData — payload directo
await supabase.from('products').upsert(op.payload)
```
