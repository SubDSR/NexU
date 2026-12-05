import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useLocation, useSearchParams } from 'react-router-dom'
import { Send, MessageSquare, ShieldCheck, RefreshCw, ArrowLeft, AlertCircle } from 'lucide-react'
import { useAuth } from '@/core/auth/useAuth'
import { accountService } from '../services/account.service'
import { Spinner } from '@/shared/components/ui/Spinner'
import { EmptyState } from '@/shared/components/feedback/EmptyState'
import { Avatar } from '@/shared/components/ui/Avatar'
import { formatDateTime } from '@/shared/utils/formatters'
import { dispatchBadgesRefresh } from '@/shared/hooks/useUnreadNotifications'
import { cn } from '@/shared/utils/cn'
import type { Conversation } from '../types/account.types'

export const MessagesPage = () => {
  const { user } = useAuth()
  const location = useLocation()
  const [searchParams, setSearchParams] = useSearchParams()
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [selectedId, setSelectedId] = useState<number | null>(() => {
    const raw = searchParams.get('conversationId')
    const parsed = raw ? Number(raw) : NaN
    return Number.isFinite(parsed) && parsed > 0 ? parsed : null
  })
  const [newMessage, setNewMessage] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const messagesEndRef = useRef<HTMLDivElement | null>(null)

  const selected = conversations.find(c => c.id === selectedId) ?? null
  const requestedId = searchParams.get('conversationId')

  const markMessageNotificationsRead = useCallback(async (userId: number) => {
    try {
      const notifs = await accountService.getNotifications(userId)
      const unreadMsgs = notifs.filter(n => !n.read && n.type === 'new_message')
      if (unreadMsgs.length > 0) {
        await Promise.all(unreadMsgs.map(n => accountService.markNotificationRead(n.id)))
        dispatchBadgesRefresh()
      }
    } catch {
      // No bloquear la bandeja si falla el marcado de notificaciones.
    }
  }, [])

  const loadConversations = useCallback(async (silent = false) => {
    if (!user) return
    if (!silent) setRefreshing(true)
    try {
      const data = await accountService.getConversations(user.id)
      const sorted = [...data].sort((a, b) => b.lastMessageAt.localeCompare(a.lastMessageAt))
      setConversations(sorted)
      setError(null)
      void markMessageNotificationsRead(user.id)
    } catch (err) {
      if (!silent) {
        setError(err instanceof Error ? err.message : 'No se pudieron cargar las conversaciones')
      }
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }, [user, markMessageNotificationsRead])

  useEffect(() => {
    void loadConversations()
  }, [loadConversations])

  useEffect(() => {
    if (!requestedId) return
    const parsed = Number(requestedId)
    if (Number.isFinite(parsed) && parsed > 0) {
      setSelectedId(parsed)
    }
  }, [requestedId])

  useEffect(() => {
    if (!user) return
    const timer = window.setInterval(() => {
      void loadConversations(true)
    }, 8000)
    return () => window.clearInterval(timer)
  }, [user, loadConversations])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [selected?.id, selected?.messages.length])

  const getOtherParticipant = (conv: Conversation) => {
    return conv.participantsInfo.find(p => p.id !== user?.id) ?? null
  }

  const handleSelectConversation = (conv: Conversation) => {
    setSelectedId(conv.id)
    setError(null)
    if (searchParams.get('conversationId')) {
      setSearchParams({ conversationId: String(conv.id) }, { replace: true })
    }
  }

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!selected || !user || !newMessage.trim()) return
    const text = newMessage.trim()
    setSending(true)
    setError(null)
    try {
      const msg = await accountService.sendMessage(selected.id, user.id, text)
      setConversations(prev =>
        prev
          .map(c =>
            c.id === selected.id
              ? { ...c, messages: [...c.messages, msg], lastMessageAt: msg.createdAt }
              : c
          )
          .sort((a, b) => b.lastMessageAt.localeCompare(a.lastMessageAt))
      )
      setNewMessage('')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'No se pudo enviar el mensaje. Inténtalo de nuevo.')
    } finally {
      setSending(false)
    }
  }

  if (loading) return <div className="flex justify-center py-20"><Spinner /></div>

  const isHostPanel = location.pathname.startsWith('/host')

  return (
    <div>
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-xl font-bold text-gray-900 dark:text-white">Mensajes</h2>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            {isHostPanel
              ? 'Responde consultas de estudiantes y coordina reservas desde un solo lugar.'
              : 'Conversa directamente con propietarios y compañeros compatibles.'}
          </p>
        </div>
        <button
          type="button"
          onClick={() => void loadConversations()}
          disabled={refreshing}
          className="inline-flex items-center gap-1.5 rounded-xl border border-gray-200 px-3 py-1.5 text-xs font-medium text-gray-600 transition-colors hover:bg-gray-50 disabled:opacity-50 dark:border-gray-700 dark:text-gray-300 dark:hover:bg-gray-800"
        >
          <RefreshCw className={cn('h-3.5 w-3.5', refreshing && 'animate-spin')} />
          Actualizar
        </button>
      </div>

      {error && (
        <div
          role="alert"
          className="mb-4 flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-700 dark:border-red-900/50 dark:bg-red-950/50 dark:text-red-300"
        >
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {conversations.length === 0 ? (
        <EmptyState
          icon={<MessageSquare className="h-12 w-12" />}
          title="Sin mensajes"
          description={
            isHostPanel
              ? 'Cuando un estudiante consulte por tus espacios o envíe una reserva, podrás conversar aquí.'
              : 'Tus conversaciones con propietarios y estudiantes aparecerán aquí.'
          }
          action={
            !isHostPanel ? (
              <Link
                to="/search"
                className="rounded-xl bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-600"
              >
                Explorar espacios
              </Link>
            ) : undefined
          }
        />
      ) : (
        <div className="flex h-[540px] overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm dark:border-gray-800 dark:bg-gray-900">
          {/* Conversation list */}
          <div
            className={cn(
              'w-full shrink-0 overflow-y-auto border-gray-100 dark:border-gray-800 md:block md:w-72 md:border-r',
              selected ? 'hidden' : 'block'
            )}
          >
            {conversations.map(conv => {
              const other = getOtherParticipant(conv)
              const lastMsg = conv.messages[conv.messages.length - 1]
              return (
                <button
                  key={conv.id}
                  type="button"
                  onClick={() => handleSelectConversation(conv)}
                  className={cn(
                    'flex w-full items-start gap-3 border-b border-gray-100 px-3.5 py-3 text-left transition-colors hover:bg-gray-50 dark:border-gray-800 dark:hover:bg-gray-800',
                    selected?.id === conv.id && 'bg-primary-50 dark:bg-primary/15'
                  )}
                >
                  <Avatar src={other?.avatarUrl} alt={other?.firstName} size="sm" />
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center justify-between gap-2">
                      <p className="truncate text-sm font-medium text-gray-900 dark:text-white">
                        {other ? `${other.firstName} ${other.lastName}`.trim() : 'Usuario'}
                      </p>
                      <span className="shrink-0 text-[10px] text-gray-400 dark:text-gray-500">
                        {conv.messages.length}
                      </span>
                    </div>
                    {conv.propertyTitle && (
                      <p className="truncate text-xs text-primary dark:text-primary-300">{conv.propertyTitle}</p>
                    )}
                    {lastMsg && (
                      <p className="mt-0.5 truncate text-xs text-gray-500 dark:text-gray-400">{lastMsg.text}</p>
                    )}
                  </div>
                </button>
              )
            })}
          </div>

          {/* Messages pane */}
          {selected ? (
            <div className="flex min-w-0 flex-1 flex-col">
              <div className="flex items-center gap-3 border-b border-gray-100 px-4 py-3 dark:border-gray-800">
                <button
                  type="button"
                  onClick={() => setSelectedId(null)}
                  aria-label="Volver a conversaciones"
                  className="rounded-lg p-1.5 text-gray-500 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-800 md:hidden"
                >
                  <ArrowLeft className="h-4 w-4" />
                </button>
                <div className="min-w-0 flex-1">
                  <p className="truncate font-medium text-gray-900 dark:text-white">
                    {(() => {
                      const other = getOtherParticipant(selected)
                      return other ? `${other.firstName} ${other.lastName}`.trim() : 'Conversación'
                    })()}
                  </p>
                  {selected.propertyTitle && (
                    <Link
                      to={`/properties/${selected.propertyId}`}
                      className="block truncate text-xs text-primary hover:underline"
                    >
                      {selected.propertyTitle}
                    </Link>
                  )}
                </div>
              </div>

              {selected.contactProtected && (
                <p
                  role="note"
                  className="flex items-start gap-2 border-b border-amber-100 bg-amber-50 px-4 py-2 text-xs text-amber-800 dark:border-amber-900/50 dark:bg-amber-950/50 dark:text-amber-200"
                >
                  <ShieldCheck className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                  Por tu seguridad, los teléfonos, correos y enlaces se muestran ocultos hasta que el propietario confirme la reserva.
                </p>
              )}

              <div className="flex flex-1 flex-col gap-2 overflow-y-auto p-4">
                {selected.messages.length === 0 ? (
                  <p className="my-auto text-center text-sm text-gray-400 dark:text-gray-500">
                    Envía el primer mensaje para iniciar la conversación.
                  </p>
                ) : (
                  selected.messages.map(msg => (
                    <div
                      key={msg.id}
                      className={cn('flex', msg.senderId === user?.id ? 'justify-end' : 'justify-start')}
                    >
                      <div
                        className={cn(
                          'max-w-[78%] rounded-2xl px-4 py-2 text-sm',
                          msg.senderId === user?.id
                            ? 'bg-primary text-white'
                            : 'bg-gray-100 text-gray-900 dark:bg-gray-800 dark:text-gray-100'
                        )}
                      >
                        <p className="whitespace-pre-wrap break-words">{msg.text}</p>
                        <p
                          className={cn(
                            'mt-1 text-[11px]',
                            msg.senderId === user?.id ? 'text-primary-100' : 'text-gray-400 dark:text-gray-500'
                          )}
                        >
                          {formatDateTime(msg.createdAt)}
                        </p>
                      </div>
                    </div>
                  ))
                )}
                <div ref={messagesEndRef} />
              </div>

              <form onSubmit={handleSend} className="flex gap-2 border-t border-gray-100 p-3 dark:border-gray-800">
                <input
                  value={newMessage}
                  onChange={e => setNewMessage(e.target.value)}
                  placeholder="Escribe un mensaje..."
                  className="flex-1 rounded-xl border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 outline-none focus:border-primary dark:border-gray-700 dark:bg-gray-800 dark:text-white dark:placeholder:text-gray-400"
                />
                <button
                  type="submit"
                  disabled={sending || !newMessage.trim()}
                  aria-label="Enviar mensaje"
                  className="flex items-center gap-1 rounded-xl bg-primary px-3.5 py-2 text-sm font-medium text-white transition-colors hover:bg-primary-600 disabled:opacity-50"
                >
                  <Send className="h-4 w-4" />
                </button>
              </form>
            </div>
          ) : (
            <div className="hidden flex-1 items-center justify-center text-sm text-gray-400 dark:text-gray-500 md:flex">
              Selecciona una conversación
            </div>
          )}
        </div>
      )}
    </div>
  )
}
