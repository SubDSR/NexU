import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Bell, CheckCheck } from 'lucide-react'
import { useAuth } from '@/core/auth/useAuth'
import { accountService } from '../services/account.service'
import { Spinner } from '@/shared/components/ui/Spinner'
import { EmptyState } from '@/shared/components/feedback/EmptyState'
import { Button } from '@/shared/components/ui/Button'
import { formatDateTime } from '@/shared/utils/formatters'
import { dispatchBadgesRefresh } from '@/shared/hooks/useUnreadNotifications'
import { cn } from '@/shared/utils/cn'
import type { Notification } from '../types/account.types'

export const NotificationsPage = () => {
  const { user } = useAuth()
  const [notifications, setNotifications] = useState<Notification[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!user) return
    accountService.getNotifications(user.id).then(data => {
      setNotifications(data.sort((a, b) => b.createdAt.localeCompare(a.createdAt)))
      setLoading(false)
    })
  }, [user])

  const markRead = async (id: number) => {
    await accountService.markNotificationRead(id)
    setNotifications(prev => prev.map(n => n.id === id ? { ...n, read: true } : n))
    dispatchBadgesRefresh()
  }

  const markAllRead = async () => {
    const unread = notifications.filter(n => !n.read)
    await Promise.all(unread.map(n => accountService.markNotificationRead(n.id)))
    setNotifications(prev => prev.map(n => ({ ...n, read: true })))
    dispatchBadgesRefresh()
  }

  if (loading) return <div className="flex justify-center py-20"><Spinner /></div>

  const unreadCount = notifications.filter(n => !n.read).length
  const messagesRoute = user?.role === 'host' ? '/host/messages' : '/account/messages'

  return (
    <div>
      <div className="mb-6 flex items-center justify-between gap-3">
        <h2 className="text-xl font-bold text-gray-900 dark:text-white">
          Notificaciones{' '}
          {unreadCount > 0 && (
            <span className="ml-2 rounded-full bg-primary-100 px-2 py-0.5 text-sm text-primary-600 dark:bg-primary/20 dark:text-primary">
              {unreadCount}
            </span>
          )}
        </h2>
        {unreadCount > 0 && (
          <Button variant="ghost" size="sm" onClick={markAllRead}>
            <CheckCheck className="h-4 w-4" /> Marcar todas como leídas
          </Button>
        )}
      </div>

      {notifications.length === 0 ? (
        <EmptyState
          icon={<Bell className="h-12 w-12" />}
          title="Sin notificaciones"
          description="Tus notificaciones aparecerán aquí."
        />
      ) : (
        <div className="flex flex-col gap-2">
          {notifications.map(n => (
            <div
              key={n.id}
              onClick={() => !n.read && markRead(n.id)}
              className={cn(
                'cursor-pointer rounded-2xl border p-4 transition-colors',
                n.read
                  ? 'border-gray-100 bg-white dark:border-gray-800 dark:bg-gray-900'
                  : 'border-primary-100 bg-primary-50 dark:border-primary/30 dark:bg-primary/10'
              )}
            >
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className={cn('font-medium', n.read ? 'text-gray-700 dark:text-gray-300' : 'text-secondary dark:text-white')}>
                    {n.title}
                  </p>
                  <p className="mt-0.5 text-sm text-gray-500 dark:text-gray-400">{n.message}</p>
                  <div className="mt-1.5 flex items-center gap-3">
                    <p className="text-xs text-gray-400 dark:text-gray-500">{formatDateTime(n.createdAt)}</p>
                    {n.type === 'new_message' && (
                      <Link
                        to={messagesRoute}
                        onClick={e => {
                          e.stopPropagation()
                          if (!n.read) void markRead(n.id)
                        }}
                        className="text-xs font-medium text-primary hover:underline"
                      >
                        Abrir mensajes
                      </Link>
                    )}
                    {n.type === 'new_booking' && (user?.role === 'host' || user?.role === 'both') && (
                      <Link
                        to="/host/reservations"
                        onClick={e => {
                          e.stopPropagation()
                          if (!n.read) void markRead(n.id)
                        }}
                        className="text-xs font-medium text-primary hover:underline"
                      >
                        Ver reservas
                      </Link>
                    )}
                  </div>
                </div>
                {!n.read && (
                  <div className="mt-1 h-2.5 w-2.5 shrink-0 rounded-full bg-primary" />
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
