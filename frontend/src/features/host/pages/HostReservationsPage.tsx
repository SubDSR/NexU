import { useEffect, useState } from 'react'
import { useAuth } from '@/core/auth/useAuth'
import { bookingService } from '@/features/bookings/services/booking.service'
import { BookingCard } from '@/features/bookings/components/BookingCard'
import { ReservationDetailPanel } from '../components/ReservationDetailPanel'
import { Spinner } from '@/shared/components/ui/Spinner'
import { EmptyState } from '@/shared/components/feedback/EmptyState'
import { dispatchBadgesRefresh } from '@/shared/hooks/useUnreadNotifications'
import { Calendar, AlertCircle } from 'lucide-react'
import type { Booking, BookingStatus } from '@/features/bookings/types/booking.types'

const FILTERS: { key: BookingStatus | 'all'; label: string }[] = [
  { key: 'all', label: 'Todas' },
  { key: 'pending', label: 'Pendientes' },
  { key: 'confirmed', label: 'Confirmadas' },
  { key: 'completed', label: 'Completadas' },
  { key: 'cancelled', label: 'Canceladas' },
]

export const HostReservationsPage = () => {
  const { user } = useAuth()
  const [bookings, setBookings] = useState<Booking[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [activeFilter, setActiveFilter] = useState<BookingStatus | 'all'>('all')
  const [selected, setSelected] = useState<Booking | null>(null)

  useEffect(() => {
    if (!user) return
    bookingService.getByHostId(user.id)
      .then(data => {
        setBookings(data.sort((a, b) => b.createdAt.localeCompare(a.createdAt)))
        setError(null)
      })
      .catch(err => {
        setError(err instanceof Error ? err.message : 'No se pudieron cargar las reservas')
      })
      .finally(() => setLoading(false))
  }, [user])

  const handleUpdateStatus = async (id: number, status: Booking['status']) => {
    setError(null)
    try {
      await bookingService.updateStatus(id, status)
      setBookings(prev => prev.map(b => b.id === id ? { ...b, status } : b))
      if (selected?.id === id) setSelected(prev => prev ? { ...prev, status } : null)
      dispatchBadgesRefresh()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'No se pudo actualizar el estado de la reserva')
    }
  }

  const countByStatus = (key: BookingStatus | 'all') =>
    key === 'all' ? bookings.length : bookings.filter(b => b.status === key).length

  const filtered = activeFilter === 'all' ? bookings : bookings.filter(b => b.status === activeFilter)

  if (loading) return <div className="flex justify-center py-20"><Spinner /></div>

  return (
    <div className="flex flex-col gap-6 lg:flex-row lg:items-start">
      <div className="min-w-0 flex-1">
        <h2 className="mb-4 text-xl font-bold text-gray-900 dark:text-white">Reservas</h2>

        {error && (
          <div
            role="alert"
            className="mb-4 flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-700 dark:border-red-900/50 dark:bg-red-950/50 dark:text-red-300"
          >
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <div className="mb-4 flex gap-2 overflow-x-auto pb-1">
          {FILTERS.map(f => {
            const count = countByStatus(f.key)
            return (
              <button
                key={f.key}
                type="button"
                onClick={() => setActiveFilter(f.key)}
                className={`shrink-0 rounded-xl px-3 py-1.5 text-sm font-medium transition-colors ${
                  activeFilter === f.key
                    ? 'bg-primary text-white'
                    : 'border border-gray-200 text-gray-600 hover:bg-gray-50 dark:border-gray-700 dark:text-gray-400 dark:hover:bg-gray-800'
                }`}
              >
                {f.label} ({count})
              </button>
            )
          })}
        </div>

        {filtered.length === 0 ? (
          <EmptyState
            icon={<Calendar className="h-12 w-12" />}
            title="Sin reservas"
            description="Las reservas de tus propiedades aparecerán aquí."
          />
        ) : (
          <div className="flex flex-col gap-3">
            {filtered.map(booking => (
              <BookingCard
                key={booking.id}
                booking={booking}
                onSelect={b => setSelected(b)}
              />
            ))}
          </div>
        )}
      </div>

      {selected && (
        <div className="w-full shrink-0 rounded-2xl border border-gray-100 bg-white p-5 shadow-sm dark:border-gray-700 dark:bg-gray-800 lg:sticky lg:top-24 lg:w-80">
          <ReservationDetailPanel
            booking={selected}
            onClose={() => setSelected(null)}
            onUpdateStatus={handleUpdateStatus}
          />
        </div>
      )}
    </div>
  )
}
