import { useEffect, useState } from 'react'
import { CheckCircle2, AlertCircle } from 'lucide-react'
import { Modal } from '@/shared/components/ui/Modal'
import { Button } from '@/shared/components/ui/Button'
import { propertyService } from '../services/property.service'

const REPORT_REASONS = [
  'Información falsa o engañosa',
  'Sospecha de estafa',
  'Propiedad ya no disponible',
  'Contenido inapropiado',
  'Otro',
] as const

interface ReportPropertyModalProps {
  open: boolean
  onClose: () => void
  propertyId: number
}

export const ReportPropertyModal = ({ open, onClose, propertyId }: ReportPropertyModalProps) => {
  const [reason, setReason] = useState<string>(REPORT_REASONS[0])
  const [details, setDetails] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [submitted, setSubmitted] = useState(false)

  useEffect(() => {
    if (!open) {
      setReason(REPORT_REASONS[0])
      setDetails('')
      setError(null)
      setSubmitted(false)
      setLoading(false)
    }
  }, [open])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)
    setLoading(true)
    try {
      const trimmed = details.trim()
      await propertyService.report(propertyId, {
        reason,
        ...(trimmed ? { details: trimmed } : {}),
      })
      setSubmitted(true)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'No se pudo enviar el reporte. Intenta nuevamente.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Modal open={open} onClose={onClose} title="Reportar anuncio" size="md">
      {submitted ? (
        <div className="flex flex-col items-center gap-3 py-4 text-center">
          <CheckCircle2 className="h-12 w-12 text-emerald-500" />
          <h3 className="text-base font-semibold text-gray-900 dark:text-white">
            Reporte enviado
          </h3>
          <p className="text-sm text-gray-600 dark:text-gray-300">
            Gracias por ayudarnos a mantener NexU seguro. Revisaremos este anuncio a la brevedad.
          </p>
          <Button onClick={onClose} className="mt-2 w-full">
            Cerrar
          </Button>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <p className="text-sm text-gray-600 dark:text-gray-300">
            Selecciona el motivo por el cual deseas reportar esta propiedad.
          </p>

          <div className="flex flex-col gap-2">
            {REPORT_REASONS.map((option) => (
              <label
                key={option}
                className="flex cursor-pointer items-center gap-3 rounded-xl border border-gray-200 px-3.5 py-2.5 text-sm text-gray-800 transition-colors hover:bg-gray-50 dark:border-gray-700 dark:text-gray-200 dark:hover:bg-gray-800"
              >
                <input
                  type="radio"
                  name="report-reason"
                  value={option}
                  checked={reason === option}
                  onChange={() => setReason(option)}
                  className="h-4 w-4 accent-primary"
                />
                <span>{option}</span>
              </label>
            ))}
          </div>

          <div className="flex flex-col gap-1.5">
            <label
              htmlFor="report-details"
              className="text-sm font-medium text-gray-700 dark:text-gray-300"
            >
              Detalles adicionales (opcional)
            </label>
            <textarea
              id="report-details"
              value={details}
              onChange={(e) => setDetails(e.target.value)}
              maxLength={500}
              rows={3}
              placeholder="Describe brevemente el problema..."
              className="w-full resize-none rounded-xl border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 placeholder:text-gray-400 focus:border-primary focus:outline-none dark:border-gray-700 dark:bg-gray-800 dark:text-white dark:placeholder:text-gray-500"
            />
            <span className="text-right text-xs text-gray-400 dark:text-gray-500">
              {details.length}/500
            </span>
          </div>

          {error && (
            <div className="flex items-start gap-2 rounded-xl bg-red-50 p-3 text-sm text-red-700 dark:bg-red-900/30 dark:text-red-300">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div className="flex justify-end gap-2 pt-1">
            <Button type="button" variant="ghost" onClick={onClose} disabled={loading}>
              Cancelar
            </Button>
            <Button type="submit" variant="danger" loading={loading}>
              Enviar reporte
            </Button>
          </div>
        </form>
      )}
    </Modal>
  )
}
