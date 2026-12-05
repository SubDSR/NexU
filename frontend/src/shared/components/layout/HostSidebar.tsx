import { useCallback, useEffect, useState } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import { LayoutDashboard, Building2, Calendar, MessageSquare, Star, BarChart3, ShieldCheck, ArrowLeft } from 'lucide-react'
import { useAuth } from '@/core/auth/useAuth'
import { bookingService } from '@/features/bookings/services/booking.service'
import { useUnreadNotifications } from '@/shared/hooks/useUnreadNotifications'
import { cn } from '@/shared/utils/cn'

export const HostSidebar = () => {
  const { user } = useAuth()
  const location = useLocation()
  const { unreadMessageCount } = useUnreadNotifications()
  const [pendingCount, setPendingCount] = useState(0)

  const refreshPending = useCallback(async () => {
    if (!user) return
    try {
      const bookings = await bookingService.getByHostId(user.id)
      setPendingCount(bookings.filter(b => b.status === 'pending').length)
    } catch {
      // Silencioso en navegación
    }
  }, [user])

  useEffect(() => {
    void refreshPending()
  }, [refreshPending, location.pathname])

  useEffect(() => {
    const handler = () => { void refreshPending() }
    window.addEventListener('nexu:refresh-badges', handler)
    return () => window.removeEventListener('nexu:refresh-badges', handler)
  }, [refreshPending])

  const links = [
    { to: '/host',              icon: LayoutDashboard, label: 'Dashboard',          end: true },
    { to: '/host/properties',   icon: Building2,       label: 'Propiedades' },
    { to: '/host/reservations', icon: Calendar,        label: 'Reservas',           badge: pendingCount },
    { to: '/host/messages',     icon: MessageSquare,   label: 'Mensajes',           badge: unreadMessageCount },
    { to: '/host/reviews',      icon: Star,            label: 'Reseñas' },
    { to: '/host/verification', icon: ShieldCheck,     label: 'Verificación' },
    { to: '/host/metrics',      icon: BarChart3,       label: 'Métricas del piloto' },
  ]

  return (
    <aside className="w-full shrink-0 md:w-56">
      <nav className="flex gap-1 overflow-x-auto pb-1 md:flex-col md:overflow-x-visible md:pb-0">
        {links.map(({ to, icon: Icon, label, end, badge }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              cn(
                'flex shrink-0 items-center justify-between gap-2 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors',
                isActive
                  ? 'bg-primary-50 text-primary-600 dark:bg-primary/10 dark:text-primary'
                  : 'text-gray-600 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-800',
              )
            }
          >
            <span className="flex items-center gap-2.5">
              <Icon className="h-4 w-4 shrink-0" />
              <span className="whitespace-nowrap">{label}</span>
            </span>
            {badge !== undefined && badge > 0 && (
              <span className="ml-1 flex h-5 min-w-[1.25rem] items-center justify-center rounded-full bg-primary px-1.5 text-xs font-bold text-white">
                {badge}
              </span>
            )}
          </NavLink>
        ))}
        <hr className="my-2 hidden border-gray-100 dark:border-gray-800 md:block" />
        <NavLink
          to="/"
          className="hidden items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-gray-500 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-800 md:flex"
        >
          <ArrowLeft className="h-4 w-4" />
          Ver como estudiante
        </NavLink>
      </nav>
    </aside>
  )
}
