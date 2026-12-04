import { useEffect, useState } from 'react'
import { Button } from '@/shared/components/ui/Button'
import { Spinner } from '@/shared/components/ui/Spinner'
import { verificationService } from '../services/verification.service'
import type { AdminVerification } from '../types/verification.types'

/** Panel interno del equipo: revisa solicitudes de verificación (solo cuentas admin). */
export const AdminVerificationsPage = () => {
  const [items, setItems] = useState<AdminVerification[] | null>(null)
  const [notes, setNotes] = useState<Record<number, string>>({})
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState<number | null>(null)

  const load = async () => {
    try {
      setItems(await verificationService.adminList('pending'))
    } catch (e) {
      setItems([])
      setError(e instanceof Error ? e.message : 'No se pudo cargar')
    }
  }

  useEffect(() => { load() }, [])

  const decide = async (v: AdminVerification, decision: 'approved' | 'rejected') => {
    setBusy(v.id)
    setError(null)
    try {
      await verificationService.adminReview(v.id, decision, notes[v.id])
      await load()
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo guardar la decisión')
    } finally {
      setBusy(null)
    }
  }

  if (!items) return <div className="flex justify-center py-20"><Spinner /></div>

  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6 px-4 py-8">
      <div>
        <h1 className="text-xl font-bold text-gray-900 dark:text-white">Revisión de verificaciones</h1>
        <p className="text-sm text-gray-500">Panel interno. Contrasta el DNI y la propiedad antes de aprobar.</p>
      </div>

      {error && <p role="alert" className="text-sm text-red-600">{error}</p>}

      {items.length === 0 && !error && <p className="text-sm text-gray-500">No hay solicitudes pendientes.</p>}
      {items.map(v => (
        <div key={v.id} className="flex flex-col gap-3 rounded-2xl border border-gray-100 bg-white p-5 shadow-sm dark:border-gray-700 dark:bg-gray-800">
          <div className="flex flex-wrap justify-between gap-2">
            <div>
              <p className="font-semibold text-gray-900 dark:text-white">{v.hostName}</p>
              <p className="text-sm text-gray-500">{v.hostEmail}</p>
            </div>
            <p className="font-mono text-lg font-semibold text-gray-900 dark:text-white">DNI {v.dni}</p>
          </div>
          <p className="text-sm text-gray-600 dark:text-gray-300">
            Propiedad: {v.propertyTitle ?? `#${v.propertyId}`}
            {v.evidenceUrl && <> · <a href={v.evidenceUrl} target="_blank" rel="noopener noreferrer" className="text-primary underline">Ver documento</a></>}
          </p>
          {v.notes && <p className="rounded-xl bg-gray-50 p-3 text-sm text-gray-700 dark:bg-gray-700/50 dark:text-gray-300">{v.notes}</p>}
          <textarea
            aria-label="Motivo (obligatorio al rechazar)" rows={2} maxLength={500} placeholder="Motivo (obligatorio al rechazar)"
            value={notes[v.id] ?? ''} onChange={e => setNotes(n => ({ ...n, [v.id]: e.target.value }))}
            className="rounded-xl border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 dark:border-gray-600 dark:bg-gray-800 dark:text-white"
          />
          <div className="flex gap-2">
            <Button size="sm" loading={busy === v.id} onClick={() => decide(v, 'approved')}>Aprobar</Button>
            <Button size="sm" variant="danger" disabled={busy === v.id || !notes[v.id]?.trim()} onClick={() => decide(v, 'rejected')}>Rechazar</Button>
          </div>
        </div>
      ))}
    </div>
  )
}
