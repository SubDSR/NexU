import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { apiRequest, getAccessToken } from '@/core/http/client'

interface FavoritesState {
  ids: number[]
  toggle: (id: number) => void
  isFavorite: (id: number) => boolean
  /** Al iniciar sesión: trae los favoritos de la cuenta y sube los que se guardaron sin sesión. */
  sync: () => Promise<void>
  /** Al cerrar sesión: el siguiente usuario no hereda los favoritos del anterior. */
  clear: () => void
}

/**
 * Con sesión, los favoritos viven en la cuenta (API); sin sesión se guardan en el
 * navegador y se migran a la cuenta al iniciar sesión.
 */
export const useFavoritesStore = create<FavoritesState>()(
  persist(
    (set, get) => ({
      ids: [],
      toggle: (id) => {
        const had = get().ids.includes(id)
        set(state => ({ ids: had ? state.ids.filter(i => i !== id) : [...state.ids, id] }))
        if (!getAccessToken()) return
        apiRequest<void>(`/favorites/${id}`, { method: had ? 'DELETE' : 'PUT' }).catch(() => {
          // Si el servidor falla, se revierte el cambio visual.
          set(state => ({ ids: had ? [...state.ids, id] : state.ids.filter(i => i !== id) }))
        })
      },
      isFavorite: (id) => get().ids.includes(id),
      sync: async () => {
        const local = get().ids
        const server = await apiRequest<number[]>('/favorites')
        const pending = local.filter(id => !server.includes(id))
        const pushed = await Promise.all(
          pending.map(id => apiRequest<void>(`/favorites/${id}`, { method: 'PUT' }).then(() => id).catch(() => null)),
        )
        const merged = [...server, ...pushed.filter((id): id is number => id !== null)]
        // Conserva lo que el usuario marcó mientras se sincronizaba.
        set(state => ({ ids: Array.from(new Set([...merged, ...state.ids.filter(i => !local.includes(i))])) }))
      },
      clear: () => set({ ids: [] }),
    }),
    { name: 'nextu_favorites_v1', partialize: state => ({ ids: state.ids }) },
  ),
)
