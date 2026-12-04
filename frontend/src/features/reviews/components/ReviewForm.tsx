import { useState } from 'react'
import { Star } from 'lucide-react'
import { cn } from '@/shared/utils/cn'
import { Button } from '@/shared/components/ui/Button'
import { reviewService } from '../services/review.service'

interface ReviewFormProps {
  propertyId: number
  bookingId: number
}

/** Reseña de una reserva completada: calificación 1–5 y comentario. Una sola por reserva. */
export const ReviewForm = ({ propertyId, bookingId }: ReviewFormProps) => {
  const [rating, setRating] = useState(0)
  const [hover, setHover] = useState(0)
  const [comment, setComment] = useState('')
  const [loading, setLoading] = useState(false)
  const [done, setDone] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!rating || !comment.trim()) return
    setLoading(true)
    setError(null)
    try {
      await reviewService.create(propertyId, bookingId, rating, comment.trim())
      setDone(true)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'No se pudo enviar tu reseña')
    } finally {
      setLoading(false)
    }
  }

  if (done) {
    return (
      <p role="status" className="rounded-xl bg-green-50 p-3 text-sm text-green-700 dark:bg-green-900/20 dark:text-green-400">
        ¡Gracias! Tu reseña ya es visible en la propiedad.
      </p>
    )
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-2 rounded-xl border border-gray-100 p-3 dark:border-gray-700">
      <p className="text-sm font-semibold text-gray-900 dark:text-white">¿Cómo fue tu experiencia?</p>
      <div className="flex items-center gap-1" role="radiogroup" aria-label="Calificación">
        {[1, 2, 3, 4, 5].map(n => (
          <button
            key={n}
            type="button"
            role="radio"
            aria-checked={rating === n}
            aria-label={`${n} ${n === 1 ? 'estrella' : 'estrellas'}`}
            onClick={() => setRating(n)}
            onMouseEnter={() => setHover(n)}
            onMouseLeave={() => setHover(0)}
          >
            <Star className={cn('h-6 w-6', n <= (hover || rating) ? 'fill-amber-400 text-amber-400' : 'fill-gray-200 text-gray-200')} />
          </button>
        ))}
      </div>
      <textarea
        value={comment}
        onChange={e => setComment(e.target.value)}
        rows={3}
        maxLength={1000}
        placeholder="Cuéntales a otros estudiantes cómo fue vivir aquí…"
        aria-label="Comentario de la reseña"
        className="w-full rounded-xl border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 outline-none focus:border-primary focus:ring-2 focus:ring-primary/20 dark:border-gray-600 dark:bg-gray-700 dark:text-white"
      />
      {error && <p role="alert" className="text-sm text-red-600">{error}</p>}
      <Button type="submit" size="sm" loading={loading} disabled={!rating || !comment.trim()}>Publicar reseña</Button>
    </form>
  )
}
