import { useEffect, useRef } from 'react'
import { useAuth } from '@/core/auth/useAuth'
import { useFavoritesStore } from './favorites.store'

/** Sincroniza los favoritos con la cuenta al iniciar sesión y los limpia al cerrarla. */
export const FavoritesSync = () => {
  const { user } = useAuth()
  const wasLoggedIn = useRef(false)

  useEffect(() => {
    const { sync, clear } = useFavoritesStore.getState()
    if (user) {
      wasLoggedIn.current = true
      sync().catch(() => undefined)
    } else if (wasLoggedIn.current) {
      wasLoggedIn.current = false
      clear()
    }
  }, [user?.id]) // eslint-disable-line react-hooks/exhaustive-deps

  return null
}
