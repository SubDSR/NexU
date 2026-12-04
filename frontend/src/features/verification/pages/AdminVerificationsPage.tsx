import { useState } from 'react'
import { Button } from '@/shared/components/ui/Button'
import { Input } from '@/shared/components/ui/Input'
import { verificationService } from '../services/verification.service'
import type { AdminVerification } from '../types/verification.types'

const KEY = 'nexu_admin_key'

/** Panel interno del equipo: revisa solicitudes de verificación. La clave vive solo en esta pestaña. */
export const AdminVerificationsPage = () => {
  const [key, setKey] = useState(() => sessionStorage.getItem(KEY) ?? '')
  const [items, setItems] = useState<AdminVerification[] | null>(null)
  const [notes, setNotes] = useState<Record<number, string>>({})
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState<number | null>(null)

  const load = async (k: string) => {
    setError(null)
    try {
      setItems(await verificationService.adminList(k, 'pending'))
      sessionStorage.setItem(KEY, k)
    } catch (e) {
      setItems(null)
      setError(e instanceof Error ? e.message : 'No se pudo cargar')
    }
  }

  const decide = async (v: AdminVerification, decision: 'approved' | 'rejected') => {
    setBusy(v.id)
    setError(null)
    try {
      await verificationService.adminReview(key, v.id, decision, notes[v.id])
      await load(key)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo guardar la decisión')
    } finally {
      setBusy(null)
    }
  }

  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6 px-4 py-8">
      <div>
        <h1 className="text-xl font-bold text-gray-900 dark:text-white">Revisión de verificaciones</h1>
        <p className="text-sm text-gray-500">Panel interno. Contrasta el DNI y la propiedad antes de aprobar.</p>
      </div>

      <form onSubmit={e => { e.preventDefault(); load(key) }} className="flex items-end gap-3">
        <div className="flex-1">
          <Input id="admin-key" label="Clave de administración" type="password" value={key}
                 onChange={e => setKey(e.target.value)} autoComplete="off" />
        </div>
        <Button type="submit" disabled={!key}>Entrar</Button>
      </form>
      {error && <p role="alert" className="text-sm text-red-600">{error}</p>}

      {items && items.length === 0 && <p className="text-sm text-gray-500">No hay solicitudes pendientes.</p>}
      {items?.map(v => (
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
