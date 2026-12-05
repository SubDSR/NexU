import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { MessageCircle } from 'lucide-react'
import { useAuth } from '@/core/auth/useAuth'
import { Button } from '@/shared/components/ui/Button'
import { accountService } from '@/features/account/services/account.service'
import { Avatar } from '@/shared/components/ui/Avatar'
import { formatDate } from '@/shared/utils/formatters'
import type { PublicUser } from '@/features/account/types/account.types'

interface PropertyHostInfoProps {
  hostId: number
  propertyId: number
}

export const PropertyHostInfo = ({ hostId, propertyId }: PropertyHostInfoProps) => {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [host, setHost] = useState<PublicUser | null>(null)
  const [composing, setComposing] = useState(false)
  const [text, setText] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!text.trim()) return
    setSending(true)
    setError(null)
    try {
      const convo = await accountService.contactHost(propertyId, text.trim())
      navigate(`/account/messages?conversationId=${convo.id}`)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'No se pudo enviar el mensaje')
    } finally {
      setSending(false)
    }
  }

  useEffect(() => {
    accountService.getPublicProfile(hostId).then(setHost).catch(() => setHost(null))
  }, [hostId])

  if (!host) return null

  return (
    <div className="rounded-2xl border border-gray-100 bg-gray-50 p-4 dark:border-gray-700 dark:bg-gray-800">
      <h3 className="mb-3 font-semibold text-gray-900 dark:text-white">Sobre el propietario</h3>
      <div className="flex items-start gap-4">
        <Avatar src={host.avatarUrl} alt={host.firstName} size="lg" />
        <div>
          <p className="font-semibold text-gray-900 dark:text-white">{host.firstName} {host.lastName}</p>
          <p className="text-xs text-gray-500 dark:text-gray-400">Propietario desde {formatDate(host.createdAt)}</p>
          {host.bio && <p className="mt-2 text-sm text-gray-600 dark:text-gray-400">{host.bio}</p>}
        </div>
      </div>

      {user?.id !== hostId && (
        <div className="mt-4 border-t border-gray-200 pt-4 dark:border-gray-700">
          {!user ? (
            <Link to="/login" className="text-sm font-medium text-primary hover:underline">
              Inicia sesión para escribirle al propietario
            </Link>
          ) : !composing ? (
            <Button variant="secondary" size="sm" onClick={() => setComposing(true)}>
              <MessageCircle className="mr-1.5 h-4 w-4" /> Contactar al propietario
            </Button>
          ) : (
            <form onSubmit={handleSend} className="flex flex-col gap-2">
              <label htmlFor="contact-host-message" className="text-sm font-medium text-gray-700 dark:text-gray-300">
                Tu mensaje
              </label>
              <textarea
                id="contact-host-message"
                value={text}
                onChange={e => setText(e.target.value)}
                rows={3}
                maxLength={1000}
                placeholder="Hola, ¿sigue disponible? Me gustaría coordinar una visita…"
                className="w-full rounded-xl border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 outline-none focus:border-primary focus:ring-2 focus:ring-primary/20 dark:border-gray-600 dark:bg-gray-700 dark:text-white"
              />
              {error && <p role="alert" className="text-sm text-red-600">{error}</p>}
              <div className="flex gap-2">
                <Button type="submit" size="sm" loading={sending} disabled={!text.trim()}>Enviar mensaje</Button>
                <Button type="button" variant="ghost" size="sm" onClick={() => setComposing(false)}>Cancelar</Button>
              </div>
            </form>
          )}
        </div>
      )}
    </div>
  )
}
