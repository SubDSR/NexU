import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Plus, MessageCircle, ShieldCheck, Check, X, ArrowRight, Clock, AlertCircle } from 'lucide-react'
import { useAuth } from '@/core/auth/useAuth'
import { hostService } from '../services/host.service'
import { bookingService } from '@/features/bookings/services/booking.service'
import { accountService } from '@/features/account/services/account.service'
import { verificationService } from '@/features/verification/services/verification.service'
import { DashboardStats } from '../components/DashboardStats'
import { ActivityFeed } from '../components/ActivityFeed'
import { Spinner } from '@/shared/components/ui/Spinner'
import { Button } from '@/shared/components/ui/Button'
import { Avatar } from '@/shared/components/ui/Avatar'
import { formatCurrency, formatMonths, formatYearMonth } from '@/shared/utils/formatters'
import { dispatchBadgesRefresh } from '@/shared/hooks/useUnreadNotifications'
import type { DashboardStats as Stats } from '../types/host.types'
import type { Booking } from '@/features/bookings/types/booking.types'
import type { Conversation } from '@/features/account/types/account.types'
import type { Verification } from '@/features/verification/types/verification.types'

export const HostDashboardPage = () => {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [stats, setStats] = useState<Stats | null>(null)
  const [activity, setActivity] = useState<Booking[]>([])
  const [pendingBookings, setPendingBookings] = useState<Booking[]>([])
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [verifications, setVerifications] = useState<Verification[]>([])
  const [loading, setLoading] = useState(true)
  const [actionBusyId, setActionBusyId] = useState<number | null>(null)
  const [error, setError] = useState<string | null>(null)

  const loadDashboard = useCallback(async () => {
    if (!user) return
    try {
      const [s, a, allBookings, convos, verifs] = await Promise.all([
        hostService.getDashboardStats(user.id),
        hostService.getRecentActivity(user.id),
        bookingService.getByHostId(user.id),
        accountService.getConversations(user.id),
        verificationService.mine().catch(() => [] as Verification[]),
      ])
      setStats(s)
      setActivity(a)
      setPendingBookings(
        allBookings
          .filter(b => b.status === 'pending')
          .sort((a, b) => b.createdAt.localeCompare(a.createdAt))
      )
      setConversations([...convos].sort((a, b) => b.lastMessageAt.localeCompare(a.lastMessageAt)))
      setVerifications(verifs)
      setError(null)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'No se pudo cargar el panel de control')
    } finally {
      setLoading(false)
    }
  }, [user])

  useEffect(() => {
    void loadDashboard()
  }, [loadDashboard])

  const handleBookingDecision = async (bookingId: number, status: 'confirmed' | 'cancelled') => {
    setActionBusyId(bookingId)
    setError(null)
    try {
      await bookingService.updateStatus(bookingId, status)
      dispatchBadgesRefresh()
      await loadDashboard()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'No se pudo actualizar la reserva')
    } finally {
      setActionBusyId(null)
    }
  }

  const handleOpenBookingChat = async (bookingId: number) => {
    setActionBusyId(bookingId)
    setError(null)
    try {
      const convo = await bookingService.openConversation(bookingId)
      navigate(`/host/messages?conversationId=${convo.id}`)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'No se pudo abrir la conversación')
    } finally {
      setActionBusyId(null)
    }
  }

  if (loading) {
    return (
      <div className="flex justify-center py-20">
        <Spinner />
      </div>
    )
  }

  const approvedVerifications = verifications.filter(v => v.status === 'approved').length
  const pendingVerifications = verifications.filter(v => v.status === 'pending').length

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-gray-900 dark:text-white">Dashboard</h2>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            Bienvenido, {user?.firstName}. Aquí tienes el resumen de tu actividad y pendientes.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Link to="/host/messages">
            <Button variant="outline" size="sm">
              <MessageCircle className="h-4 w-4" /> Mensajes ({conversations.length})
            </Button>
          </Link>
          <Link to="/host/new-property">
            <Button size="sm">
              <Plus className="h-4 w-4" /> Publicar espacio
            </Button>
          </Link>
        </div>
      </div>

      {error && (
        <div
          role="alert"
          className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-700 dark:border-red-900/50 dark:bg-red-950/50 dark:text-red-300"
        >
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Bloque prioritario: Pendientes de atención */}
      <div className="grid gap-4 lg:grid-cols-3">
        <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm dark:border-gray-800 dark:bg-gray-800 lg:col-span-2">
          <div className="mb-4 flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Clock className="h-4 w-4 text-primary" />
              <h3 className="font-semibold text-gray-900 dark:text-white">
                Solicitudes pendientes ({pendingBookings.length})
              </h3>
            </div>
            <Link to="/host/reservations" className="inline-flex items-center gap-1 text-xs font-medium text-primary hover:underline">
              Ver todas <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>

          {pendingBookings.length === 0 ? (
            <p className="rounded-xl bg-gray-50 p-4 text-sm text-gray-500 dark:bg-gray-900/50 dark:text-gray-400">
              No tienes reservas pendientes por responder.
            </p>
          ) : (
            <div className="flex flex-col gap-3">
              {pendingBookings.slice(0, 3).map(b => {
                const studentName = b.tenantFirstName
                  ? `${b.tenantFirstName} ${b.tenantLastName ?? ''}`.trim()
                  : `Estudiante #${b.tenantId}`
                const busy = actionBusyId === b.id
                return (
                  <div
                    key={b.id}
                    className="flex flex-col gap-3 rounded-xl border border-amber-100 bg-amber-50/40 p-3.5 dark:border-amber-900/40 dark:bg-amber-950/20 sm:flex-row sm:items-center sm:justify-between"
                  >
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold text-gray-900 dark:text-white">
                        {studentName} · {b.propertyTitle ?? `Propiedad #${b.propertyId}`}
                      </p>
                      <p className="text-xs text-gray-500 dark:text-gray-400">
                        {formatYearMonth(b.startMonth)} · {formatMonths(b.durationMonths)} · {formatCurrency(b.totalAmount - b.serviceFee)} neto
                      </p>
                      {b.guestMessage && (
                        <p className="mt-1 line-clamp-1 text-xs italic text-gray-600 dark:text-gray-300">
                          “{b.guestMessage}”
                        </p>
                      )}
                    </div>
                    <div className="flex shrink-0 flex-wrap gap-1.5">
                      <Button
                        size="sm"
                        variant="outline"
                        disabled={busy}
                        onClick={() => handleOpenBookingChat(b.id)}
                      >
                        <MessageCircle className="h-3.5 w-3.5" /> Chat
                      </Button>
                      <Button
                        size="sm"
                        variant="primary"
                        loading={busy}
                        onClick={() => handleBookingDecision(b.id, 'confirmed')}
                      >
                        <Check className="h-3.5 w-3.5" /> Confirmar
                      </Button>
                      <Button
                        size="sm"
                        variant="danger"
                        disabled={busy}
                        onClick={() => handleBookingDecision(b.id, 'cancelled')}
                      >
                        <X className="h-3.5 w-3.5" /> Rechazar
                      </Button>
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </div>

        {/* Columna derecha: Mensajes recientes + Estado de verificación */}
        <div className="flex flex-col gap-4">
          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm dark:border-gray-800 dark:bg-gray-800">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="font-semibold text-gray-900 dark:text-white">Últimos mensajes</h3>
              <Link to="/host/messages" className="text-xs font-medium text-primary hover:underline">
                Abrir bandeja
              </Link>
            </div>
            {conversations.length === 0 ? (
              <p className="text-xs text-gray-500 dark:text-gray-400">Aún no tienes mensajes con estudiantes.</p>
            ) : (
              <div className="flex flex-col gap-2.5">
                {conversations.slice(0, 3).map(c => {
                  const other = c.participantsInfo.find(p => p.id !== user?.id)
                  const last = c.messages[c.messages.length - 1]
                  return (
                    <Link
                      key={c.id}
                      to={`/host/messages?conversationId=${c.id}`}
                      className="flex items-center gap-2.5 rounded-xl p-2 transition-colors hover:bg-gray-50 dark:hover:bg-gray-700/60"
                    >
                      <Avatar src={other?.avatarUrl} alt={other?.firstName} size="sm" />
                      <div className="min-w-0 flex-1">
                        <p className="truncate text-xs font-semibold text-gray-900 dark:text-white">
                          {other ? `${other.firstName} ${other.lastName}`.trim() : 'Estudiante'}
                        </p>
                        <p className="truncate text-xs text-gray-500 dark:text-gray-400">
                          {last?.text ?? c.propertyTitle ?? 'Conversación'}
                        </p>
                      </div>
                    </Link>
                  )
                })}
              </div>
            )}
          </div>

          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm dark:border-gray-800 dark:bg-gray-800">
            <div className="mb-2 flex items-center gap-2">
              <ShieldCheck className="h-4 w-4 text-primary" />
              <h3 className="font-semibold text-gray-900 dark:text-white">Verificación DNI</h3>
            </div>
            <p className="mb-3 text-xs text-gray-500 dark:text-gray-400">
              {approvedVerifications > 0
                ? `${approvedVerifications} espacio(s) verificado(s).${pendingVerifications > 0 ? ` ${pendingVerifications} en revisión.` : ''}`
                : pendingVerifications > 0
                  ? `Tienes ${pendingVerifications} solicitud(es) de verificación en revisión.`
                  : 'Verifica tu DNI y espacio para generar más confianza en estudiantes.'}
            </p>
            <Link to="/host/verification" className="text-xs font-medium text-primary hover:underline">
              Gestionar verificación →
            </Link>
          </div>
        </div>
      </div>

      {stats && <DashboardStats stats={stats} />}

      <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm dark:border-gray-800 dark:bg-gray-800">
        <ActivityFeed bookings={activity} />
      </div>
    </div>
  )
}
