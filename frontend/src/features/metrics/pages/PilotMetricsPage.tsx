import { useEffect, useState } from 'react'
import { BadgeCheck, MessageSquare, Handshake, Coins } from 'lucide-react'
import { Spinner } from '@/shared/components/ui/Spinner'
import { formatCurrency } from '@/shared/utils/formatters'
import { metricsService } from '../services/metrics.service'
import type { PilotMetrics } from '../types/metrics.types'

const pct = (n: number) => `${Math.round(n * 100)}%`

export const PilotMetricsPage = () => {
  const [m, setM] = useState<PilotMetrics | null>(null)
  const [error, setError] = useState(false)

  useEffect(() => {
    metricsService.getPilot().then(setM).catch(() => setError(true))
  }, [])

  if (error) return <p role="alert" className="py-20 text-center text-sm text-red-600">No pudimos cargar las métricas. Inténtalo de nuevo.</p>
  if (!m) return <div className="flex justify-center py-20"><Spinner /></div>

  const cards = [
    {
      label: 'Cuartos verificados',
      value: pct(m.verifiedRate),
      detail: `${m.verifiedRooms} de ${m.activeRooms} cuartos activos`,
      icon: BadgeCheck,
      color: 'bg-green-50 text-green-600',
    },
    {
      label: 'Conversión de chats a reservas',
      value: pct(m.conversionRate),
      detail: `${m.chatsConverted} de ${m.chatsStarted} chats iniciados`,
      icon: MessageSquare,
      color: 'bg-primary-50 text-primary-600',
    },
    {
      label: 'Reservas cerradas',
      value: m.closedBookings.toString(),
      detail: 'Confirmadas o completadas',
      icon: Handshake,
      color: 'bg-amber-50 text-amber-600',
    },
    {
      label: 'Comisión ganada',
      value: formatCurrency(m.commissionEarned),
      detail: '10% de reservas completadas',
      icon: Coins,
      color: 'bg-purple-50 text-purple-600',
    },
  ]

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h2 className="text-xl font-bold text-gray-900 dark:text-white">Métricas del piloto</h2>
        <p className="text-sm text-gray-500">Datos agregados de toda la plataforma, sin información personal.</p>
      </div>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        {cards.map(card => (
          <div key={card.label} className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm dark:border-gray-700 dark:bg-gray-800">
            <div className={`mb-3 inline-flex rounded-xl p-2 ${card.color}`}>
              <card.icon className="h-5 w-5" />
            </div>
            <p className="text-sm text-gray-500">{card.label}</p>
            <p className="text-3xl font-bold text-gray-900 dark:text-white">{card.value}</p>
            <p className="mt-1 text-xs text-gray-400">{card.detail}</p>
          </div>
        ))}
      </div>
    </div>
  )
}
