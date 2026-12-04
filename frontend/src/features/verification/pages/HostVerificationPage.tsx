import { useEffect, useState } from 'react'
import { BadgeCheck, Clock, XCircle } from 'lucide-react'
import { useAuth } from '@/core/auth/useAuth'
import { Button } from '@/shared/components/ui/Button'
import { Input } from '@/shared/components/ui/Input'
import { Spinner } from '@/shared/components/ui/Spinner'
import { propertyService } from '@/features/properties/services/property.service'
import type { Property } from '@/features/properties/types/property.types'
import { verificationService } from '../services/verification.service'
import type { Verification } from '../types/verification.types'

const STATUS = {
  pending:  { label: 'En revisión', icon: Clock,      cls: 'bg-amber-50 text-amber-700' },
  approved: { label: 'Verificado',  icon: BadgeCheck, cls: 'bg-green-50 text-green-700' },
  rejected: { label: 'Rechazada',   icon: XCircle,    cls: 'bg-red-50 text-red-700' },
} as const

export const HostVerificationPage = () => {
  const { user } = useAuth()
  const [items, setItems] = useState<Verification[] | null>(null)
  const [properties, setProperties] = useState<Property[]>([])
  const [dni, setDni] = useState('')
  const [propertyId, setPropertyId] = useState<number | ''>('')
  const [evidenceUrl, setEvidenceUrl] = useState('')
  const [notes, setNotes] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const load = () => verificationService.mine().then(setItems).catch(() => setItems([]))

  useEffect(() => {
    load()
    if (user) propertyService.getByHostId(user.id).then(setProperties).catch(() => setProperties([]))
  }, [user])

  const current = items?.[0]
  const approved = items?.some(v => v.status === 'approved') ?? false
  const pending = items?.some(v => v.status === 'pending') ?? false
  const dniValid = /^\d{8}$/.test(dni)

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!dniValid || propertyId === '') return
    setLoading(true)
    setError(null)
    try {
      await verificationService.request({
        dni, propertyId,
        evidenceUrl: evidenceUrl.trim() || undefined,
        notes: notes.trim() || undefined,
      })
      setDni(''); setEvidenceUrl(''); setNotes('')
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'No se pudo enviar la solicitud')
    } finally {
      setLoading(false)
    }
  }

  if (!items) return <div className="flex justify-center py-20"><Spinner /></div>

  return (
    <div className="flex max-w-2xl flex-col gap-6">
      <div>
        <h2 className="text-xl font-bold text-gray-900 dark:text-white">Verificación de propietario</h2>
        <p className="text-sm text-gray-500">
          El sello «Verificado» genera confianza y aparece en todas tus propiedades. Nuestro equipo revisa tu DNI y
          la propiedad manualmente.
        </p>
      </div>

      {current && (
        <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm dark:border-gray-700 dark:bg-gray-800">
          {(() => {
            const s = STATUS[current.status]
            return (
              <>
                <span className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-medium ${s.cls}`}>
                  <s.icon className="h-4 w-4" /> {s.label}
                </span>
                <p className="mt-3 text-sm text-gray-600 dark:text-gray-300">
                  DNI {current.dniMasked} · {current.propertyTitle ?? `Propiedad #${current.propertyId}`}
                </p>
                {current.status === 'rejected' && current.reviewNote && (
                  <p role="alert" className="mt-2 rounded-xl bg-red-50 p-3 text-sm text-red-700">
                    Motivo: {current.reviewNote}
                  </p>
                )}
                {current.status === 'pending' && (
                  <p className="mt-2 text-sm text-gray-500">Te avisaremos por notificación cuando terminemos la revisión.</p>
                )}
              </>
            )
          })()}
        </div>
      )}

      {!approved && !pending && (
        <form onSubmit={submit} className="flex flex-col gap-4 rounded-2xl border border-gray-100 bg-white p-5 shadow-sm dark:border-gray-700 dark:bg-gray-800">
          <h3 className="font-semibold text-gray-900 dark:text-white">
            {current?.status === 'rejected' ? 'Corrige y vuelve a solicitar' : 'Solicitar verificación'}
          </h3>
          <Input
            id="dni" label="DNI" inputMode="numeric" maxLength={8} value={dni} autoComplete="off"
            onChange={e => setDni(e.target.value.replace(/\D/g, ''))}
            placeholder="8 dígitos"
            error={dni && !dniValid ? 'El DNI tiene 8 dígitos' : undefined}
          />
          <div className="flex flex-col gap-1">
            <label htmlFor="verif-property" className="text-sm font-medium text-gray-700 dark:text-gray-300">Propiedad a verificar</label>
            <select
              id="verif-property" value={propertyId}
              onChange={e => setPropertyId(e.target.value ? Number(e.target.value) : '')}
              className="rounded-xl border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 dark:border-gray-600 dark:bg-gray-800 dark:text-white"
            >
              <option value="">Selecciona una propiedad</option>
              {properties.map(p => <option key={p.id} value={p.id}>{p.title}</option>)}
            </select>
            {properties.length === 0 && <span className="text-xs text-gray-500">Primero publica una propiedad.</span>}
          </div>
          <Input
            id="evidence" label="Enlace al documento de propiedad (opcional)" type="url" value={evidenceUrl}
            onChange={e => setEvidenceUrl(e.target.value)} placeholder="https://… (partida registral, contrato, recibo)"
          />
          <div className="flex flex-col gap-1">
            <label htmlFor="verif-notes" className="text-sm font-medium text-gray-700 dark:text-gray-300">Notas (opcional)</label>
            <textarea
              id="verif-notes" rows={2} maxLength={500} value={notes} onChange={e => setNotes(e.target.value)}
              className="rounded-xl border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 dark:border-gray-600 dark:bg-gray-800 dark:text-white"
            />
          </div>
          <p className="text-xs text-gray-500">Tu DNI solo lo ve el equipo de revisión; nunca se muestra a otros usuarios.</p>
          {error && <p role="alert" className="text-sm text-red-600">{error}</p>}
          <Button type="submit" loading={loading} disabled={!dniValid || propertyId === ''}>Enviar solicitud</Button>
        </form>
      )}
    </div>
  )
}
