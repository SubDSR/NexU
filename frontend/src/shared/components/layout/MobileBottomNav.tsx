import { NavLink } from 'react-router-dom'
import { Home, Search, Sparkles, Heart, User, MessageSquare } from 'lucide-react'
import { useAuth } from '@/core/auth/useAuth'
import { useUnreadNotifications } from '@/shared/hooks/useUnreadNotifications'
import { cn } from '@/shared/utils/cn'

const PUBLIC_LINKS = [
  { to: '/',                icon: Home,     label: 'Inicio' },
  { to: '/search',          icon: Search,   label: 'Explorar' },
  { to: '/recommendations', icon: Sparkles, label: 'Para ti' },
]

export const MobileBottomNav = () => {
  const { isAuthenticated } = useAuth()
  const { unreadCount, unreadMessageCount } = useUnreadNotifications()

  const links: { to: string; icon: typeof Home; label: string; badge?: number }[] = isAuthenticated
    ? [
        ...PUBLIC_LINKS,
        { to: '/account/messages',  icon: MessageSquare, label: 'Mensajes',  badge: unreadMessageCount },
        { to: '/account/favorites', icon: Heart,         label: 'Guardados' },
        { to: '/account/profile',   icon: User,          label: 'Cuenta',    badge: unreadCount },
      ]
    : [...PUBLIC_LINKS, { to: '/login', icon: User, label: 'Acceder' }]

  return (
    <nav
      className="fixed bottom-0 left-0 right-0 z-[900] border-t border-gray-100 bg-white md:hidden dark:border-gray-800 dark:bg-gray-900"
      style={{ paddingBottom: 'env(safe-area-inset-bottom, 0px)' }}
    >
      <div className="flex h-12 items-stretch">
        {links.map(({ to, icon: Icon, label, badge }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              cn(
                'flex min-w-0 flex-1 flex-col items-center justify-center gap-0.5 px-0.5 text-[10px] font-medium transition-colors',
                isActive ? 'text-primary' : 'text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200',
              )
            }
          >
            {({ isActive }) => (
              <>
                <span className="relative">
                  <Icon className={cn('h-5 w-5 transition-transform', isActive && 'scale-110')} />
                  {badge !== undefined && badge > 0 && (
                    <span className="absolute -right-1.5 -top-1 flex h-3.5 min-w-[0.875rem] items-center justify-center rounded-full bg-primary px-0.5 text-[9px] font-bold text-white">
                      {badge > 9 ? '9+' : badge}
                    </span>
                  )}
                </span>
                <span className="max-w-full truncate">{label}</span>
              </>
            )}
          </NavLink>
        ))}
      </div>
    </nav>
  )
}
