import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ChevronDown, User, LogOut, Heart, Calendar, Settings2, Sun, Moon, MessageSquare, Bell } from 'lucide-react'
import { useAuth } from '@/core/auth/useAuth'
import { useUIStore } from '@/core/store/ui.store'
import { useUnreadNotifications } from '@/shared/hooks/useUnreadNotifications'
import { Avatar } from '../ui/Avatar'

export const Navbar = () => {
  const { isAuthenticated, user, logout } = useAuth()
  const { darkMode, toggleDarkMode } = useUIStore()
  const { unreadCount, unreadMessageCount } = useUnreadNotifications()
  const navigate = useNavigate()
  const [dropdownOpen, setDropdownOpen] = useState(false)

  const handleLogout = () => {
    logout()
    setDropdownOpen(false)
    navigate('/')
  }

  return (
    <header className="sticky top-0 z-40 border-b border-gray-100 bg-white shadow-sm dark:border-gray-800 dark:bg-gray-900">
      <div className="mx-auto flex max-w-7xl items-center px-4 py-2">

        {/* Logo */}
        <div className="flex flex-1">
          <Link to="/" className="flex items-center">
            <img src="/Logo_NexU.png" alt="NexU" className="h-16 w-auto object-contain dark:brightness-110" />
          </Link>
        </div>

        {/* Desktop nav */}
        <nav className="hidden items-center gap-6 md:flex">
          <Link to="/" className="text-sm font-medium text-secondary transition-colors hover:text-primary dark:text-secondary-300 dark:hover:text-primary">
            Inicio
          </Link>
          <Link to="/search" className="text-sm font-medium text-secondary transition-colors hover:text-primary dark:text-secondary-300 dark:hover:text-primary">
            Explorar
          </Link>
          <Link to="/recommendations" className="text-sm font-medium text-secondary transition-colors hover:text-primary dark:text-secondary-300 dark:hover:text-primary">
            Recomendaciones
          </Link>
          {/* El matching (roommates/habitaciones por afinidad) es para inquilinos;
              un host puro no tiene perfil de convivencia con el que comparar. */}
          {isAuthenticated && user?.role !== 'host' && (
            <Link to="/matching" className="text-sm font-medium text-secondary transition-colors hover:text-primary dark:text-secondary-300 dark:hover:text-primary">
              Para ti
            </Link>
          )}
        </nav>

        {/* Right side */}
        <div className="flex flex-1 items-center justify-end gap-2">
          {/* Dark mode toggle */}
          <button
            onClick={toggleDarkMode}
            aria-label={darkMode ? 'Activar modo claro' : 'Activar modo oscuro'}
            className="rounded-xl p-2 text-gray-500 transition-colors hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-800"
          >
            {darkMode ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
          </button>

          {isAuthenticated && user ? (
            <>
              <Link
                to="/account/messages"
                aria-label="Mensajes"
                title="Mensajes"
                className="relative rounded-xl p-2 text-gray-500 transition-colors hover:bg-gray-100 hover:text-primary dark:text-gray-400 dark:hover:bg-gray-800"
              >
                <MessageSquare className="h-4 w-4" />
                {unreadMessageCount > 0 && (
                  <span className="absolute -right-0.5 -top-0.5 flex h-4 min-w-[1rem] items-center justify-center rounded-full bg-primary px-1 text-[10px] font-bold text-white">
                    {unreadMessageCount > 9 ? '9+' : unreadMessageCount}
                  </span>
                )}
              </Link>
              <Link
                to="/account/notifications"
                aria-label="Notificaciones"
                title="Notificaciones"
                className="relative rounded-xl p-2 text-gray-500 transition-colors hover:bg-gray-100 hover:text-primary dark:text-gray-400 dark:hover:bg-gray-800"
              >
                <Bell className="h-4 w-4" />
                {unreadCount > 0 && (
                  <span className="absolute -right-0.5 -top-0.5 flex h-4 min-w-[1rem] items-center justify-center rounded-full bg-primary px-1 text-[10px] font-bold text-white">
                    {unreadCount > 9 ? '9+' : unreadCount}
                  </span>
                )}
              </Link>
              <div className="relative">
                <button
                  onClick={() => setDropdownOpen(v => !v)}
                  className="flex items-center gap-2 rounded-xl border border-gray-200 px-2 py-1.5 text-secondary transition-colors hover:bg-gray-50 dark:border-gray-700 dark:text-secondary-300 dark:hover:bg-gray-800 md:px-3 md:py-2"
                >
                  <Avatar src={user.avatarUrl} alt={user.firstName} size="sm" />
                  <span className="hidden text-sm font-medium md:block">{user.firstName}</span>
                  <ChevronDown className="hidden h-4 w-4 text-secondary/50 dark:text-secondary-400 md:block" />
                </button>

                {dropdownOpen && (
                  <>
                    <div className="fixed inset-0 z-10" onClick={() => setDropdownOpen(false)} />
                    <div className="absolute right-0 top-12 z-20 w-52 rounded-xl border border-gray-100 bg-white py-1 shadow-xl dark:border-gray-700 dark:bg-gray-800">
                      <Link to="/account/profile" onClick={() => setDropdownOpen(false)}
                        className="flex items-center gap-2 px-4 py-2.5 text-sm text-gray-700 hover:bg-gray-50 dark:text-gray-300 dark:hover:bg-gray-700">
                        <User className="h-4 w-4 text-gray-400 dark:text-gray-500" /> Mi perfil
                      </Link>
                      <Link to="/account/messages" onClick={() => setDropdownOpen(false)}
                        className="flex items-center justify-between px-4 py-2.5 text-sm text-gray-700 hover:bg-gray-50 dark:text-gray-300 dark:hover:bg-gray-700">
                        <span className="flex items-center gap-2">
                          <MessageSquare className="h-4 w-4 text-gray-400 dark:text-gray-500" /> Mensajes
                        </span>
                        {unreadMessageCount > 0 && (
                          <span className="rounded-full bg-primary px-1.5 py-0.5 text-[10px] font-bold text-white">
                            {unreadMessageCount}
                          </span>
                        )}
                      </Link>
                      <Link to="/account/notifications" onClick={() => setDropdownOpen(false)}
                        className="flex items-center justify-between px-4 py-2.5 text-sm text-gray-700 hover:bg-gray-50 dark:text-gray-300 dark:hover:bg-gray-700">
                        <span className="flex items-center gap-2">
                          <Bell className="h-4 w-4 text-gray-400 dark:text-gray-500" /> Notificaciones
                        </span>
                        {unreadCount > 0 && (
                          <span className="rounded-full bg-primary px-1.5 py-0.5 text-[10px] font-bold text-white">
                            {unreadCount}
                          </span>
                        )}
                      </Link>
                      <Link to="/account/bookings" onClick={() => setDropdownOpen(false)}
                        className="flex items-center gap-2 px-4 py-2.5 text-sm text-gray-700 hover:bg-gray-50 dark:text-gray-300 dark:hover:bg-gray-700">
                        <Calendar className="h-4 w-4 text-gray-400 dark:text-gray-500" /> Mis reservas
                      </Link>
                      <Link to="/account/favorites" onClick={() => setDropdownOpen(false)}
                        className="flex items-center gap-2 px-4 py-2.5 text-sm text-gray-700 hover:bg-gray-50 dark:text-gray-300 dark:hover:bg-gray-700">
                        <Heart className="h-4 w-4 text-gray-400 dark:text-gray-500" /> Favoritos
                      </Link>
                      <Link to="/account/preferences" onClick={() => setDropdownOpen(false)}
                        className="flex items-center gap-2 px-4 py-2.5 text-sm text-gray-700 hover:bg-gray-50 dark:text-gray-300 dark:hover:bg-gray-700">
                        <Settings2 className="h-4 w-4 text-gray-400 dark:text-gray-500" /> Preferencias
                      </Link>
                      {user.role === 'admin' && (
                        <Link to="/admin/verifications" onClick={() => setDropdownOpen(false)}
                          className="flex items-center gap-2 px-4 py-2.5 text-sm font-medium text-primary hover:bg-primary-50 dark:hover:bg-primary/10">
                          Revisión de verificaciones
                        </Link>
                      )}
                      {(user.role === 'host' || user.role === 'both') && (
                        <Link to="/host" onClick={() => setDropdownOpen(false)}
                          className="flex items-center gap-2 px-4 py-2.5 text-sm font-medium text-primary hover:bg-primary-50 dark:hover:bg-primary/10">
                          Panel de propietario
                        </Link>
                      )}
                      <hr className="my-1 border-gray-100 dark:border-gray-700" />
                      <button onClick={handleLogout}
                        className="flex w-full items-center gap-2 px-4 py-2.5 text-sm text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20">
                        <LogOut className="h-4 w-4" /> Cerrar sesión
                      </button>
                    </div>
                  </>
                )}
              </div>
            </>
          ) : (
            <div className="hidden items-center gap-2 md:flex">
              <Link to="/login"
                className="rounded-xl px-4 py-2 text-sm font-medium text-secondary transition-colors hover:text-primary dark:text-secondary-300 dark:hover:text-primary">
                Iniciar sesión
              </Link>
              <Link to="/register"
                className="rounded-xl bg-primary px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-primary-600">
                Registrarse
              </Link>
            </div>
          )}

          {/* Mobile: botón de acceso cuando no está autenticado */}
          {!isAuthenticated && (
            <Link to="/login"
              className="rounded-xl bg-primary px-3 py-1.5 text-xs font-semibold text-white hover:bg-primary-600 md:hidden">
              Acceder
            </Link>
          )}
        </div>
      </div>
    </header>
  )
}
