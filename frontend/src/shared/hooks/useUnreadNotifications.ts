import { useCallback, useEffect, useState } from 'react'
import { useLocation } from 'react-router-dom'
import { useAuth } from '@/core/auth/useAuth'
import { accountService } from '@/features/account/services/account.service'

const REFRESH_EVENT = 'nexu:refresh-badges'

export const dispatchBadgesRefresh = () => {
  window.dispatchEvent(new Event(REFRESH_EVENT))
}

export const useUnreadNotifications = () => {
  const { isAuthenticated, user } = useAuth()
  const location = useLocation()
  const [unreadCount, setUnreadCount] = useState(0)
  const [unreadMessageCount, setUnreadMessageCount] = useState(0)

  const refresh = useCallback(async () => {
    if (!isAuthenticated || !user) {
      setUnreadCount(0)
      setUnreadMessageCount(0)
      return
    }
    try {
      const notifications = await accountService.getNotifications(user.id)
      const unread = notifications.filter(n => !n.read)
      setUnreadCount(unread.length)
      setUnreadMessageCount(unread.filter(n => n.type === 'new_message').length)
    } catch {
      // Silencioso para no interrumpir la navegación si falla el polling.
    }
  }, [isAuthenticated, user])

  useEffect(() => {
    void refresh()
  }, [refresh, location.pathname])

  useEffect(() => {
    if (!isAuthenticated || !user) return
    const handleRefresh = () => { void refresh() }
    window.addEventListener(REFRESH_EVENT, handleRefresh)
    const timer = window.setInterval(handleRefresh, 20000)
    return () => {
      window.removeEventListener(REFRESH_EVENT, handleRefresh)
      window.clearInterval(timer)
    }
  }, [isAuthenticated, user, refresh])

  return { unreadCount, unreadMessageCount, refresh }
}
