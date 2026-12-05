import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { X, Calendar, Users, MessageSquare, MessageCircle } from 'lucide-react'
import { BookingStatusBadge } from '@/features/bookings/components/BookingStatusBadge'
import { bookingService } from '@/features/bookings/services/booking.service'
import { Button } from '@/shared/components/ui/Button'
import { formatCurrency, formatMonths, formatYearMonth } from '@/shared/utils/formatters'
import type { Booking } from '@/features/bookings/types/booking.types'

interface ReservationDetailPanelProps {
  booking: Booking | null
  onClose: () => void
  onUpdateStatus: (id: number, status: Booking['status']) => void
}

export const ReservationDetailPanel = ({ booking, onClose, onUpdateStatus }: ReservationDetailPanelProps) => {
  const navigate = useNavigate()
  const [openingChat, setOpeningChat] = useState(false)
  const [chatError, setChatError] = useState<string | null>(null)

  if (!booking) return null

  const tenantName = booking.tenantFirstName
    ? `${booking.tenantFirstName} ${booking.tenantLastName ?? ''}`.trim()
    : null

  const handleOpenChat = async () => {
    setOpeningChat(true)
    setChatError(null)
    try {
      const convo = await bookingService.openConversation(booking.id)
      navigate(`/host/messages?conversationId=${convo.id}`)
    } catch (err) {
      setChatError(err instanceof Error ? err.message : 'No se pudo abrir la conversación')
    } finally {
      setOpeningChat(false)
    }
  }

  return (
    <div className="h-full overflow-y-auto">
      <div className="mb-4 flex items-center justify-between">
        <h3 className="font-semibold text-gray-900 dark:text-white">Detalle de reserva #{booking.id}</h3>
        <button onClick={onClose} className="rounded-lg p-1 hover:bg-gray-100 dark:hover:bg-gray-700">
          <X className="h-5 w-5 dark:text-gray-400" />
        </button>
      </div>

      {(booking.propertyTitle || booking.propertyImage) && (
        <div className="mb-4 flex gap-3">
          {booking.propertyImage && (
            <img src={booking.propertyImage} alt={booking.propertyTitle ?? ''} className="h-16 w-20 rounded-xl object-cover" />
          )}
          <div>
            <p className="text-sm font-medium text-gray-900 dark:text-white">{booking.propertyTitle}</p>
          </div>
        </div>
      )}

      <div className="mb-4 flex items-center gap-2">
        <span className="text-sm text-gray-500 dark:text-gray-400">Estado:</span>
        <BookingStatusBadge status={booking.status} />
      </div>

      <div className="mb-4 grid grid-cols-2 gap-3 rounded-xl bg-gray-50 p-3 text-sm dark:bg-gray-700/50">
        <div>
          <p className="text-xs text-gray-400 dark:text-gray-500">Inicio</p>
          <p className="flex items-center gap-1 font-medium text-gray-900 dark:text-white">
            <Calendar className="h-3 w-3" /> {formatYearMonth(booking.startMonth)}
          </p>
        </div>
        <div>
          <p className="text-xs text-gray-400 dark:text-gray-500">Duración</p>
          <p className="font-medium text-gray-900 dark:text-white">{formatMonths(booking.durationMonths)}</p>
        </div>
        <div>
          <p className="text-xs text-gray-400 dark:text-gray-500">Residentes</p>
          <p className="flex items-center gap-1 font-medium text-gray-900 dark:text-white">
            <Users className="h-3 w-3" /> {booking.residentCount}
          </p>
        </div>
        <div>
          <p className="text-xs text-gray-400 dark:text-gray-500">Precio mensual</p>
          <p className="font-medium text-gray-900 dark:text-white">{formatCurrency(booking.pricePerMonth)}</p>
        </div>
      </div>

      {tenantName && (
        <div className="mb-4">
          <p className="mb-1 text-xs font-semibold text-gray-500 dark:text-gray-400">Estudiante</p>
          <p className="text-sm font-medium text-gray-900 dark:text-white">{tenantName}</p>
          {booking.tenantEmail && (
            <p className="text-xs text-gray-500 dark:text-gray-400">{booking.tenantEmail}</p>
          )}
        </div>
      )}

      <div className="mb-4 flex flex-col gap-1 text-sm">
        <div className="flex justify-between text-gray-600 dark:text-gray-400">
          <span>{formatCurrency(booking.pricePerMonth)} × {formatMonths(booking.durationMonths)}</span>
          <span>{formatCurrency(booking.pricePerMonth * booking.durationMonths)}</span>
        </div>
        <div className="flex justify-between text-gray-600 dark:text-gray-400">
          <span>Comisión NexU (10%)</span>
          <span>− {formatCurrency(booking.serviceFee)}</span>
        </div>
        <div className="flex justify-between font-bold text-gray-900 dark:text-white">
          <span>Recibirás</span>
          <span>{formatCurrency(booking.totalAmount - booking.serviceFee)}</span>
        </div>
      </div>

      {booking.guestMessage && (
        <div className="mb-4 rounded-xl bg-gray-50 p-3 dark:bg-gray-700/50">
          <p className="mb-1 flex items-center gap-1 text-xs font-semibold text-gray-500 dark:text-gray-400">
            <MessageSquare className="h-3 w-3" /> Mensaje del estudiante
          </p>
          <p className="text-sm text-gray-700 dark:text-gray-300">{booking.guestMessage}</p>
        </div>
      )}

      {booking.status === 'pending' && (
        <div className="flex gap-2">
          <Button variant="primary" size="sm" className="flex-1" onClick={() => onUpdateStatus(booking.id, 'confirmed')}>
            Confirmar
          </Button>
          <Button variant="danger" size="sm" className="flex-1" onClick={() => onUpdateStatus(booking.id, 'cancelled')}>
            Rechazar
          </Button>
        </div>
      )}

      {booking.status === 'confirmed' && (
        <Button variant="secondary" size="sm" className="w-full" onClick={() => onUpdateStatus(booking.id, 'completed')}>
          Marcar como completada
        </Button>
      )}

      <div className="mt-3 border-t border-gray-100 pt-3 dark:border-gray-700">
        {chatError && (
          <p role="alert" className="mb-2 text-xs text-red-600 dark:text-red-400">
            {chatError}
          </p>
        )}
        <Button
          variant="outline"
          size="sm"
          className="w-full"
          loading={openingChat}
          onClick={handleOpenChat}
        >
          <MessageCircle className="h-4 w-4" />
          Enviar mensaje al estudiante
        </Button>
      </div>
    </div>
  )
}
