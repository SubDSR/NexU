import { useEffect, useState } from 'react'
import { Send, MessageSquare, ShieldCheck } from 'lucide-react'
import { useAuth } from '@/core/auth/useAuth'
import { accountService } from '../services/account.service'
import { Spinner } from '@/shared/components/ui/Spinner'
import { EmptyState } from '@/shared/components/feedback/EmptyState'
import { Avatar } from '@/shared/components/ui/Avatar'
import { formatDateTime } from '@/shared/utils/formatters'
import { cn } from '@/shared/utils/cn'
import type { Conversation } from '../types/account.types'

export const MessagesPage = () => {
  const { user } = useAuth()
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [loading, setLoading] = useState(true)
  const [selected, setSelected] = useState<Conversation | null>(null)
  const [newMessage, setNewMessage] = useState('')
  const [sending, setSending] = useState(false)

  useEffect(() => {
    if (!user) return
    accountService.getConversations(user.id).then(data => {
      setConversations(data.sort((a, b) => b.lastMessageAt.localeCompare(a.lastMessageAt)))
      setLoading(false)
    })
  }, [user])

  const getOtherParticipant = (conv: Conversation) => {
    return conv.participantsInfo.find(p => p.id !== user?.id) ?? null
  }

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!selected || !user || !newMessage.trim()) return
    setSending(true)
    const msg = await accountService.sendMessage(selected.id, user.id, newMessage.trim())
    if (msg) {
      setConversations(prev =>
        prev.map(c => c.id === selected.id ? {
          ...c,
          messages: [...c.messages, msg],
          lastMessageAt: msg.createdAt,
        } : c)
      )
      setSelected(prev => prev ? { ...prev, messages: [...prev.messages, msg] } : null)
    }
    setNewMessage('')
    setSending(false)
  }

  if (loading) return <div className="flex justify-center py-20"><Spinner /></div>

  return (
    <div>
      <h2 className="mb-6 text-xl font-bold text-gray-900">Mensajes</h2>
      {conversations.length === 0 ? (
        <EmptyState
          icon={<MessageSquare className="h-12 w-12" />}
          title="Sin mensajes"
          description="Tus conversaciones con propietarios y estudiantes aparecerán aquí."
        />
      ) : (
        <div className="flex gap-4 overflow-hidden rounded-2xl border border-gray-100" style={{ height: '500px' }}>
          {/* Conversation list */}
          <div className="w-64 shrink-0 overflow-y-auto border-r border-gray-100">
            {conversations.map(conv => {
              const other = getOtherParticipant(conv)
              const lastMsg = conv.messages[conv.messages.length - 1]
              return (
                <button
                  key={conv.id}
                  onClick={() => setSelected(conv)}
                  className={cn(
                    'flex w-full items-start gap-3 border-b border-gray-100 px-3 py-3 text-left hover:bg-gray-50',
                    selected?.id === conv.id && 'bg-primary-50'
                  )}
                >
                  <Avatar src={other?.avatarUrl} alt={other?.firstName} size="sm" />
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-medium text-gray-900 truncate">{other?.firstName}</p>
                    <p className="text-xs text-gray-500 truncate">{conv.propertyTitle ?? ''}</p>
                    {lastMsg && <p className="mt-0.5 text-xs text-gray-400 truncate">{lastMsg.text}</p>}
                  </div>
                </button>
              )
            })}
          </div>

          {/* Messages pane */}
          {selected ? (
            <div className="flex min-w-0 flex-1 flex-col">
              <div className="border-b border-gray-100 px-4 py-3">
                <p className="font-medium text-gray-900">{getOtherParticipant(selected)?.firstName}</p>
                <p className="text-xs text-gray-500">{selected.propertyTitle}</p>
              </div>
              {selected.contactProtected && (
                <p role="note" className="flex items-start gap-2 border-b border-amber-100 bg-amber-50 px-4 py-2 text-xs text-amber-800">
                  <ShieldCheck className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                  Por tu seguridad, los teléfonos, correos y enlaces se muestran ocultos hasta que el propietario confirme la reserva.
                </p>
              )}
              <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-2">
                {selected.messages.map(msg => (
                  <div
                    key={msg.id}
                    className={cn('flex', msg.senderId === user?.id ? 'justify-end' : 'justify-start')}
                  >
                    <div className={cn('max-w-[70%] rounded-2xl px-4 py-2 text-sm', msg.senderId === user?.id ? 'bg-primary text-white' : 'bg-gray-100 text-gray-900')}>
                      <p>{msg.text}</p>
                      <p className={cn('mt-1 text-xs', msg.senderId === user?.id ? 'text-primary-100' : 'text-gray-400')}>
                        {formatDateTime(msg.createdAt)}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
              <form onSubmit={handleSend} className="flex gap-2 border-t border-gray-100 p-3">
                <input
                  value={newMessage}
                  onChange={e => setNewMessage(e.target.value)}
                  placeholder="Escribe un mensaje..."
                  className="flex-1 rounded-xl border border-gray-300 px-3 py-2 text-sm outline-none focus:border-primary"
                />
                <button
                  type="submit"
                  disabled={sending || !newMessage.trim()}
                  className="flex items-center gap-1 rounded-xl bg-primary px-3 py-2 text-sm text-white hover:bg-primary-600 disabled:opacity-50"
                >
                  <Send className="h-4 w-4" />
                </button>
              </form>
            </div>
          ) : (
            <div className="flex flex-1 items-center justify-center text-sm text-gray-400">
              Selecciona una conversación
            </div>
          )}
        </div>
      )}
    </div>
  )
}
