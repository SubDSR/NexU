import { useState } from 'react'
import { Link } from 'react-router-dom'
import { ChevronDown, Clock, HelpCircle, Mail, MessageCircle } from 'lucide-react'
import { CONTACT_EMAIL, SUPPORT_WHATSAPP } from '../legal.config'

interface FaqItem {
  id: string
  question: string
  answer: string
}

const FAQ_ITEMS: FaqItem[] = [
  {
    id: 'busqueda-filtros',
    question: '¿Cómo funciona la búsqueda y los filtros de propiedades?',
    answer:
      'Puedes buscar por universidad, distrito, rango de precio, tipo de alojamiento (habitación, estudio o departamento) y servicios incluidos. Además, puedes guardar propiedades en favoritos y usar el recomendador inteligente para encontrar opciones acordes a tu presupuesto y cercanía.',
  },
  {
    id: 'verificacion-dni',
    question: '¿Cómo se verifican los propietarios por DNI?',
    answer:
      'Los propietarios pueden completar la verificación de identidad enviando su DNI desde su panel de anfitrión. Nuestro equipo revisa la documentación para validar que coincide con el titular de la cuenta antes de mostrar la insignia de propietario verificado en sus anuncios.',
  },
  {
    id: 'comision-piloto',
    question: '¿Cuál es la comisión y cómo se realizan los pagos en la fase piloto?',
    answer:
      'Durante la fase piloto no hay pagos en línea dentro de la plataforma: el acuerdo y el pago del alquiler se realizan directamente entre estudiante y propietario. NexU aplica una comisión única del 10% únicamente al propietario cuando se concreta una reserva, sin cargos adicionales para el estudiante.',
  },
  {
    id: 'chat-protegido',
    question: '¿Cómo funciona el chat protegido anti-desintermediación?',
    answer:
      'El chat interno te permite comunicarte con el propietario de forma segura antes de concretar la reserva. Para proteger a ambas partes y evitar fraudes, el sistema restringe el intercambio de datos de contacto externos (como teléfonos o enlaces) hasta que la reserva sea confirmada.',
  },
  {
    id: 'resenas-reportes',
    question: '¿Cómo funcionan las reseñas y el reporte de anuncios?',
    answer:
      'Después de completar una estadía, los estudiantes pueden dejar una reseña verificada sobre la propiedad y el trato del propietario. Si detectas un anuncio con información falsa, precios engañosos o conducta inapropiada, puedes reportarlo directamente desde la ficha de la propiedad para que nuestro equipo lo revise.',
  },
]

export const HelpCenterPage = () => {
  const [openId, setOpenId] = useState<string | null>(FAQ_ITEMS[0].id)

  const toggleItem = (id: string) => {
    setOpenId((prev) => (prev === id ? null : id))
  }

  const whatsappDigits = SUPPORT_WHATSAPP ? SUPPORT_WHATSAPP.replace(/\D/g, '') : ''
  const whatsappUrl = whatsappDigits ? `https://wa.me/${whatsappDigits}` : undefined

  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:py-12">
      <div className="mb-8">
        <div className="mb-3 inline-flex items-center gap-2 rounded-full bg-primary/10 px-3 py-1 text-xs font-medium text-primary dark:bg-primary/20">
          <HelpCircle className="h-3.5 w-3.5" />
          Centro de Ayuda
        </div>
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
          Preguntas frecuentes y soporte
        </h1>
        <p className="mt-2 text-sm text-gray-600 dark:text-gray-400">
          Encuentra respuestas rápidas sobre cómo usar NexU o comunícate con nuestro equipo de atención.
        </p>
      </div>

      <section aria-label="Preguntas frecuentes" className="space-y-3">
        {FAQ_ITEMS.map((item) => {
          const isOpen = openId === item.id
          return (
            <div
              key={item.id}
              className="overflow-hidden rounded-2xl border border-gray-200 bg-white transition-colors dark:border-gray-800 dark:bg-gray-900"
            >
              <button
                type="button"
                onClick={() => toggleItem(item.id)}
                aria-expanded={isOpen}
                className="flex w-full items-center justify-between gap-4 px-5 py-4 text-left text-sm font-semibold text-gray-900 transition-colors hover:bg-gray-50 sm:text-base dark:text-white dark:hover:bg-gray-800/60"
              >
                <span>{item.question}</span>
                <ChevronDown
                  className={`h-5 w-5 shrink-0 text-gray-500 transition-transform duration-200 dark:text-gray-400 ${
                    isOpen ? 'rotate-180' : ''
                  }`}
                />
              </button>
              {isOpen && (
                <div className="border-t border-gray-100 px-5 py-4 text-sm leading-relaxed text-gray-600 dark:border-gray-800 dark:text-gray-300">
                  {item.answer}
                </div>
              )}
            </div>
          )
        })}
      </section>

      <section
        aria-label="Atención directa"
        className="mt-10 rounded-2xl border border-gray-200 bg-gray-50 p-6 dark:border-gray-800 dark:bg-gray-800/50"
      >
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
              ¿Necesitas ayuda personalizada?
            </h2>
            <p className="mt-1 flex items-center gap-1.5 text-sm text-gray-600 dark:text-gray-300">
              <Clock className="h-4 w-4 text-primary" />
              Atención directa con tiempo de respuesta menor a 24 h.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            {CONTACT_EMAIL && (
              <a
                href={`mailto:${CONTACT_EMAIL}`}
                className="inline-flex items-center gap-2 rounded-xl border border-gray-300 bg-white px-4 py-2.5 text-sm font-medium text-gray-800 transition-colors hover:bg-gray-100 dark:border-gray-700 dark:bg-gray-900 dark:text-gray-100 dark:hover:bg-gray-800"
              >
                <Mail className="h-4 w-4 text-primary" />
                {CONTACT_EMAIL}
              </a>
            )}

            {whatsappUrl ? (
              <a
                href={whatsappUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2.5 text-sm font-medium text-white transition-colors hover:bg-primary-600"
              >
                <MessageCircle className="h-4 w-4" />
                Escribir por WhatsApp
              </a>
            ) : (
              <>
                <Link
                  to="/recommendations"
                  className="inline-flex items-center gap-2 rounded-xl border border-gray-300 bg-white px-4 py-2.5 text-sm font-medium text-gray-800 transition-colors hover:bg-gray-100 dark:border-gray-700 dark:bg-gray-900 dark:text-gray-100 dark:hover:bg-gray-800"
                >
                  Recomendaciones
                </Link>
                <Link
                  to="/terms"
                  className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2.5 text-sm font-medium text-white transition-colors hover:bg-primary-600"
                >
                  Términos y condiciones
                </Link>
              </>
            )}
          </div>
        </div>
      </section>
    </div>
  )
}
