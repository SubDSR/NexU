import { TrendingUp, DollarSign, Star, Bookmark } from 'lucide-react'
import { formatCurrency } from '@/shared/utils/formatters'
import type { DashboardStats as Stats } from '../types/host.types'

interface DashboardStatsProps {
  stats: Stats
}

export const DashboardStats = ({ stats }: DashboardStatsProps) => {
  const cards = [
    {
      label: 'Total reservas',
      value: stats.totalBookings.toString(),
      icon: Bookmark,
      color: 'bg-primary-50 text-primary-600 dark:bg-primary/15 dark:text-primary',
    },
    {
      label: 'Ingresos netos',
      value: formatCurrency(stats.netRevenue),
      icon: DollarSign,
      color: 'bg-green-50 text-green-600 dark:bg-green-950/50 dark:text-green-400',
    },
    {
      label: 'Calificación promedio',
      value: stats.averageRating > 0 ? `${stats.averageRating} / 5` : '—',
      icon: Star,
      color: 'bg-amber-50 text-amber-600 dark:bg-amber-950/50 dark:text-amber-400',
    },
    {
      label: 'Ticket promedio',
      value: stats.averageTicket > 0 ? formatCurrency(stats.averageTicket) : '—',
      icon: TrendingUp,
      color: 'bg-purple-50 text-purple-600 dark:bg-purple-950/50 dark:text-purple-400',
    },
  ]

  return (
    <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
      {cards.map(card => (
        <div key={card.label} className="rounded-2xl border border-gray-100 bg-white p-4 shadow-sm dark:border-gray-800 dark:bg-gray-800">
          <div className={`mb-3 inline-flex rounded-xl p-2 ${card.color}`}>
            <card.icon className="h-5 w-5" />
          </div>
          <p className="text-sm text-gray-500 dark:text-gray-400">{card.label}</p>
          <p className="text-xl font-bold text-gray-900 dark:text-white">{card.value}</p>
        </div>
      ))}
    </div>
  )
}
