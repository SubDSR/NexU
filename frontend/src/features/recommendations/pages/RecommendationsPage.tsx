import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ArrowRight, ArrowLeft, Sparkles } from 'lucide-react'
import { UniversityCombobox } from '@/shared/components/ui/UniversityCombobox'
import { PropertyCard } from '@/features/properties/components/PropertyCard'
import { propertyService } from '@/features/properties/services/property.service'
import { Button } from '@/shared/components/ui/Button'
import { cn } from '@/shared/utils/cn'
import { rankRecommendations, type RankedRecommendation } from '../utils/convivenciaMatch'
import type { RoomType } from '@/features/properties/types/property.types'

// ─── Step definitions ────────────────────────────────────────────────────────

const STEPS = ['Universidad', 'Presupuesto', 'Tipo de espacio', 'Convivencia'] as const
type Step = 0 | 1 | 2 | 3

const ROOM_TYPES: { value: RoomType; label: string; desc: string }[] = [
  { value: 'room',      label: '🛏 Habitación privada', desc: 'Solo para ti, en una casa o depa compartido' },
  { value: 'shared',    label: '🤝 Cuarto compartido',  desc: 'Con roommates, muy económico' },
  { value: 'studio',    label: '🏠 Estudio',            desc: 'Espacio independiente completo' },
  { value: 'apartment', label: '🏢 Departamento',       desc: 'Depa completo, ideal para 2' },
]

const SLEEP_LABELS: Record<'early' | 'night', string> = {
  early: '🌅 Antes de las 11pm',
  night: '🌙 Después de medianoche',
}

const STUDY_LABELS: Record<'light' | 'moderate' | 'intense', string> = {
  light: '📖 Estudio ligero',
  moderate: '📚 Estudio regular',
  intense: '🎓 Estudio intenso',
}

const NOISE_LABELS: Record<'quiet' | 'moderate' | 'lively', string> = {
  quiet: '🤫 Silencio',
  moderate: '🎵 Moderado',
  lively: '🎉 Animado',
}

// ─── Component ────────────────────────────────────────────────────────────────

export const RecommendationsPage = () => {
  const navigate = useNavigate()
  const [step,        setStep]        = useState<Step>(0)
  const [loading,     setLoading]     = useState(false)
  const [results,     setResults]     = useState<RankedRecommendation[]>([])
  const [isFallback,  setIsFallback]  = useState(false)
  const [showResults, setShowResults] = useState(false)

  const [university,  setUniversity]  = useState('')
  const [budget,      setBudget]      = useState(1000)
  const [roomType,    setRoomType]    = useState<RoomType | ''>('')
  const [sleepSched,  setSleepSched]  = useState<'early' | 'night' | ''>('')
  const [studyHabits, setStudyHabits] = useState<'light' | 'moderate' | 'intense' | ''>('')
  const [noiseLevel,  setNoiseLevel]  = useState<'quiet' | 'moderate' | 'lively' | ''>('')

  const canNext = [
    !!university,
    budget > 0,
    !!roomType,
    true,
  ][step]

  const handleNext = () => {
    if (step < 3) { setStep(s => (s + 1) as Step); return }
    handleSearch()
  }

  const handleSearch = async () => {
    setLoading(true)

    let found = await propertyService.search({
      nearestUniversity: university || undefined,
      roomType:          roomType || undefined,
      maxPricePerMonth:  budget,
    })

    let fallbackUsed = false
    if (found.length === 0 && university) {
      // Fallback 1: misma universidad y presupuesto, cualquier tipo de espacio
      found = await propertyService.search({
        nearestUniversity: university,
        maxPricePerMonth:  budget,
      })
      // Fallback 2: misma universidad, sin límite de presupuesto
      if (found.length === 0) {
        found = await propertyService.search({ nearestUniversity: university })
      }
      fallbackUsed = found.length > 0
    }

    const ranked = rankRecommendations(found, {
      sleepSched,
      studyHabits,
      noiseLevel,
      budget,
    })

    setResults(ranked)
    setIsFallback(fallbackUsed)
    setLoading(false)
    setShowResults(true)
  }

  if (showResults) {
    const selectedTypeLabel = ROOM_TYPES.find(r => r.value === roomType)?.label
    const criteriaTags = [
      university,
      `Hasta S/ ${budget.toLocaleString()}`,
      selectedTypeLabel,
      sleepSched ? SLEEP_LABELS[sleepSched] : null,
      studyHabits ? STUDY_LABELS[studyHabits] : null,
      noiseLevel ? NOISE_LABELS[noiseLevel] : null,
    ].filter((t): t is string => Boolean(t))

    return (
      <div className="mx-auto max-w-7xl px-4 py-10">
        <div className="mb-4 flex items-center gap-3">
          <button
            onClick={() => setShowResults(false)}
            className="rounded-xl border border-gray-200 p-2 text-gray-700 hover:bg-gray-50 dark:border-gray-700 dark:text-gray-300 dark:hover:bg-gray-800"
          >
            <ArrowLeft className="h-4 w-4" />
          </button>
          <div>
            <h1 className="text-xl font-bold text-gray-900 dark:text-white">Tus espacios recomendados</h1>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              {results.length} {results.length === 1 ? 'espacio ordenado' : 'espacios ordenados'} por compatibilidad con tu convivencia
            </p>
          </div>
        </div>

        <div className="mb-6 flex flex-wrap gap-2">
          {criteriaTags.map((tag) => (
            <span
              key={tag}
              className="rounded-full border border-gray-200 bg-white px-3 py-1 text-xs font-medium text-gray-700 dark:border-gray-700 dark:bg-gray-800 dark:text-gray-300"
            >
              {tag}
            </span>
          ))}
        </div>

        {isFallback && (
          <div className="mb-6 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800 dark:border-amber-700/40 dark:bg-amber-900/20 dark:text-amber-200">
            No encontramos coincidencia exacta con ese tipo y presupuesto, así que te mostramos las opciones más cercanas cerca de <strong>{university}</strong> ordenadas según tu convivencia.
          </div>
        )}

        {results.length === 0 ? (
          <div className="rounded-2xl border border-gray-100 bg-white py-16 text-center dark:border-gray-700 dark:bg-gray-800">
            <p className="text-gray-500 dark:text-gray-400">No encontramos espacios con esos criterios.</p>
            <Button variant="outline" className="mt-4" onClick={() => setShowResults(false)}>Ajustar búsqueda</Button>
          </div>
        ) : (
          <>
            <div className="mb-6 rounded-xl border border-primary-100 bg-primary-50/50 px-4 py-3 text-sm text-primary-700 dark:border-primary/20 dark:bg-primary/5 dark:text-primary">
              💡 ¿Quieres tu porcentaje de compatibilidad y roommates ideales?{' '}
              <button onClick={() => navigate('/matching')} className="font-semibold underline hover:no-underline">
                Ve a “Para ti”
              </button>
            </div>
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
              {results.map(({ property, score, reasons }) => (
                <div key={property.id} className="flex flex-col gap-2">
                  <div className="flex items-center justify-between gap-2 px-1">
                    <span
                      className={cn(
                        'rounded-full px-2.5 py-0.5 text-xs font-semibold',
                        score >= 75
                          ? 'bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300'
                          : score >= 55
                            ? 'bg-primary-50 text-primary-700 dark:bg-primary/15 dark:text-primary'
                            : 'bg-gray-100 text-gray-600 dark:bg-gray-700 dark:text-gray-300',
                      )}
                    >
                      {score}% afinidad
                    </span>
                    {reasons[0] && (
                      <span className="truncate text-xs text-gray-500 dark:text-gray-400">
                        {reasons[0]}
                      </span>
                    )}
                  </div>
                  <PropertyCard property={property} />
                  {reasons.length > 1 && (
                    <div className="flex flex-wrap gap-1 px-1">
                      {reasons.slice(1).map((r) => (
                        <span
                          key={r}
                          className="rounded-full bg-gray-100 px-2 py-0.5 text-[11px] text-gray-600 dark:bg-gray-800 dark:text-gray-300"
                        >
                          {r}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-lg px-4 py-12">
      {/* Header */}
      <div className="mb-8 text-center">
        <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-primary shadow-lg">
          <Sparkles className="h-6 w-6 text-white" />
        </div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Encuentra tu espacio ideal</h1>
        <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">Responde {STEPS.length} preguntas rápidas y te mostramos las mejores opciones</p>
      </div>

      {/* Progress */}
      <div className="mb-8 flex gap-1.5">
        {STEPS.map((_, i) => (
          <div key={i} className={cn('h-1.5 flex-1 rounded-full transition-colors', i <= step ? 'bg-primary' : 'bg-gray-200 dark:bg-gray-700')} />
        ))}
      </div>

      {/* Steps */}
      <div className="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm dark:border-gray-700 dark:bg-gray-800">
        <p className="mb-1 text-xs font-semibold uppercase tracking-wider text-gray-400 dark:text-gray-500">Paso {step + 1} de {STEPS.length}</p>
        <h2 className="mb-6 text-lg font-bold text-gray-900 dark:text-white">{STEPS[step]}</h2>

        {/* Step 0: Universidad */}
        {step === 0 && (
          <div>
            <p className="mb-3 text-sm text-gray-600 dark:text-gray-400">¿Cerca de qué universidad buscas alojamiento?</p>
            <UniversityCombobox value={university} onChange={setUniversity} placeholder="Escribe o selecciona tu universidad..." />
          </div>
        )}

        {/* Step 1: Presupuesto */}
        {step === 1 && (
          <div>
            <p className="mb-4 text-sm text-gray-600 dark:text-gray-400">¿Cuánto puedes pagar al mes?</p>
            <div className="mb-2 flex items-center justify-between">
              <span className="text-sm text-gray-500 dark:text-gray-400">Presupuesto máximo</span>
              <span className="text-lg font-bold text-primary">S/ {budget.toLocaleString()}</span>
            </div>
            <input type="range" min={200} max={3000} step={50} value={budget}
              onChange={e => setBudget(Number(e.target.value))}
              className="h-2 w-full cursor-pointer accent-orange-500" />
            <div className="mt-1 flex justify-between text-xs text-gray-400 dark:text-gray-500">
              <span>S/ 200</span><span>S/ 3,000</span>
            </div>
          </div>
        )}

        {/* Step 2: Tipo */}
        {step === 2 && (
          <div className="flex flex-col gap-3">
            {ROOM_TYPES.map(rt => (
              <button key={rt.value} type="button" onClick={() => setRoomType(rt.value)}
                className={cn(
                  'flex items-center gap-4 rounded-2xl border-2 p-4 text-left transition-all',
                  roomType === rt.value
                    ? 'border-primary bg-primary-50 dark:bg-primary/10'
                    : 'border-gray-200 hover:border-gray-300 dark:border-gray-600 dark:hover:border-gray-500',
                )}>
                <span className="text-2xl">{rt.label.split(' ')[0]}</span>
                <div>
                  <p className={cn('font-semibold', roomType === rt.value ? 'text-primary-700 dark:text-primary' : 'text-gray-900 dark:text-white')}>
                    {rt.label.split(' ').slice(1).join(' ')}
                  </p>
                  <p className="text-xs text-gray-500 dark:text-gray-400">{rt.desc}</p>
                </div>
              </button>
            ))}
          </div>
        )}

        {/* Step 3: Convivencia */}
        {step === 3 && (
          <div className="flex flex-col gap-5">
            <div>
              <p className="mb-2 text-sm font-medium text-gray-700 dark:text-gray-300">¿Cuándo te acuestas?</p>
              <div className="flex gap-2">
                {[{ label: '🌅 Antes de las 11pm', value: 'early' as const }, { label: '🌙 Después de medianoche', value: 'night' as const }].map(opt => (
                  <button key={opt.value} type="button" onClick={() => setSleepSched(v => v === opt.value ? '' : opt.value)}
                    className={cn('flex-1 rounded-xl border px-3 py-2 text-sm font-medium transition-colors',
                      sleepSched === opt.value
                        ? 'border-primary bg-primary text-white'
                        : 'border-gray-200 text-gray-600 hover:border-primary-300 dark:border-gray-600 dark:text-gray-300 dark:hover:border-primary/50')}>
                    {opt.label}
                  </button>
                ))}
              </div>
            </div>
            <div>
              <p className="mb-2 text-sm font-medium text-gray-700 dark:text-gray-300">¿Cómo estudias en casa?</p>
              <div className="flex gap-2">
                {[{ label: '📖 Poco', value: 'light' as const }, { label: '📚 Regular', value: 'moderate' as const }, { label: '🎓 Intenso', value: 'intense' as const }].map(opt => (
                  <button key={opt.value} type="button" onClick={() => setStudyHabits(v => v === opt.value ? '' : opt.value)}
                    className={cn('flex-1 rounded-xl border px-3 py-2 text-sm font-medium transition-colors',
                      studyHabits === opt.value
                        ? 'border-primary bg-primary text-white'
                        : 'border-gray-200 text-gray-600 hover:border-primary-300 dark:border-gray-600 dark:text-gray-300 dark:hover:border-primary/50')}>
                    {opt.label}
                  </button>
                ))}
              </div>
            </div>
            <div>
              <p className="mb-2 text-sm font-medium text-gray-700 dark:text-gray-300">Ambiente que prefieres</p>
              <div className="flex gap-2">
                {[{ label: '🤫 Silencio', value: 'quiet' as const }, { label: '🎵 Moderado', value: 'moderate' as const }, { label: '🎉 Animado', value: 'lively' as const }].map(opt => (
                  <button key={opt.value} type="button" onClick={() => setNoiseLevel(v => v === opt.value ? '' : opt.value)}
                    className={cn('flex-1 rounded-xl border px-3 py-2 text-sm font-medium transition-colors',
                      noiseLevel === opt.value
                        ? 'border-primary bg-primary text-white'
                        : 'border-gray-200 text-gray-600 hover:border-primary-300 dark:border-gray-600 dark:text-gray-300 dark:hover:border-primary/50')}>
                    {opt.label}
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Navigation */}
      <div className="mt-6 flex items-center justify-between">
        <button
          onClick={() => step > 0 && setStep(s => (s - 1) as Step)}
          disabled={step === 0}
          className="flex items-center gap-1.5 rounded-xl px-4 py-2.5 text-sm font-medium text-gray-700 hover:text-gray-900 disabled:opacity-30 dark:text-gray-200 dark:hover:text-white"
        >
          <ArrowLeft className="h-4 w-4" /> Atrás
        </button>
        <Button onClick={handleNext} disabled={!canNext || loading} loading={loading} size="lg" className="px-8">
          {step < 3 ? 'Siguiente' : 'Ver resultados'}
          {step < 3 && <ArrowRight className="ml-1 h-4 w-4" />}
        </Button>
      </div>

      <button onClick={() => navigate('/search')}
        className="mt-4 hidden w-full text-center text-sm text-gray-400 hover:text-gray-600 hover:underline dark:text-gray-500 dark:hover:text-gray-300 md:block">
        Prefiero buscar por mi cuenta →
      </button>
    </div>
  )
}
