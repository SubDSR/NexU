import type { Property } from '@/features/properties/types/property.types'

export interface ConvivenciaPrefs {
  sleepSched: 'early' | 'night' | ''
  studyHabits: 'light' | 'moderate' | 'intense' | ''
  noiseLevel: 'quiet' | 'moderate' | 'lively' | ''
  budget: number
}

export interface RankedRecommendation {
  property: Property
  score: number
  reasons: string[]
}

const AVAILABILITY_RANK: Record<Property['availabilityStatus'], number> = {
  available: 0,
  reserved: 1,
  unavailable: 2,
}

const SOCIAL_AMENITIES = ['TV', 'NETFLIX', 'SOUND_SYSTEM', 'GRILL', 'POOL']

/**
 * Puntúa y ordena propiedades según las respuestas de convivencia del wizard
 * (horario de sueño, hábitos de estudio, ambiente) más presupuesto y cercanía.
 */
export function rankRecommendations(
  properties: Property[],
  prefs: ConvivenciaPrefs,
): RankedRecommendation[] {
  const ranked = properties.map((property): RankedRecommendation => {
    const amenities = new Set(property.amenities)
    const rulesText = [...property.houseRules, property.description].join(' ').toLowerCase()

    const hasQuietHours = amenities.has('QUIET_HOURS')
    const hasWorkspace = amenities.has('WORKSPACE')
    const hasPrinter = amenities.has('PRINTER')
    const hasSocial = SOCIAL_AMENITIES.some((a) => amenities.has(a))
    const hasEarlyCurfew =
      /silencio|curfew|10:00 pm|10 pm|10:30 pm|11:00 pm|11 pm|no visitas nocturnas|no fiestas/.test(rulesText)
    const hasFlexibleSchedule =
      /flexible|sin toque de queda|24h|visitas permitidas|visitas de amigos|social|dinámico|juvenil|fines de semana/.test(rulesText)

    const reasons: string[] = []

    // 1. Horario de sueño (25 pts)
    let sleepPts = 18
    if (prefs.sleepSched === 'early') {
      sleepPts = (hasQuietHours ? 15 : 4) + (hasEarlyCurfew ? 10 : 2)
      if (hasFlexibleSchedule && !hasQuietHours) sleepPts = 6
      if (sleepPts >= 18) reasons.push('Ideal para dormir temprano')
    } else if (prefs.sleepSched === 'night') {
      sleepPts = (hasFlexibleSchedule ? 15 : 5) + (!hasQuietHours ? 10 : 3)
      if (hasEarlyCurfew && !hasFlexibleSchedule) sleepPts = 5
      if (sleepPts >= 18) reasons.push('Horario nocturno flexible')
    }

    // 2. Hábitos de estudio (25 pts)
    let studyPts = 18
    if (prefs.studyHabits === 'intense') {
      studyPts = (hasWorkspace ? 16 : 3) + (hasQuietHours || hasPrinter ? 9 : 3)
      if (hasWorkspace) reasons.push('Espacio ideal para estudio intenso')
    } else if (prefs.studyHabits === 'moderate') {
      studyPts = (hasWorkspace ? 15 : 8) + (amenities.has('WIFI') ? 8 : 3)
      if (hasWorkspace) reasons.push('Equipado para estudiar')
    } else if (prefs.studyHabits === 'light') {
      studyPts = (hasSocial ? 15 : 7) + (amenities.has('KITCHEN') ? 10 : 4)
      if (studyPts >= 20) reasons.push('Cómodo para descansar y compartir')
    }

    // 3. Ambiente preferido (30 pts)
    let noisePts = 22
    if (prefs.noiseLevel === 'quiet') {
      noisePts = (hasQuietHours ? 20 : 5) + (hasEarlyCurfew ? 10 : 3) - (amenities.has('SOUND_SYSTEM') ? 10 : 0)
      if (noisePts >= 22) reasons.push('Ambiente silencioso')
    } else if (prefs.noiseLevel === 'moderate') {
      const noExtremes = !amenities.has('SOUND_SYSTEM')
      noisePts = (noExtremes ? 14 : 6) + (hasWorkspace || hasSocial ? 14 : 8)
      if (noisePts >= 22) reasons.push('Ambiente equilibrado')
    } else if (prefs.noiseLevel === 'lively') {
      noisePts = (!hasQuietHours ? 16 : 3) + (hasSocial ? 10 : 2) + (hasFlexibleSchedule ? 4 : 0)
      if (noisePts >= 20) reasons.push('Ambiente social y dinámico')
    }

    // 4. Presupuesto y cercanía al campus (20 pts)
    let budgetPts = 6
    if (prefs.budget > 0 && property.pricePerMonth <= prefs.budget) {
      const margin = (prefs.budget - property.pricePerMonth) / prefs.budget
      budgetPts = Math.round(12 * Math.min(1, 0.55 + margin))
    }
    const distPts =
      property.distanceToUniversityMinutes <= 6
        ? 8
        : property.distanceToUniversityMinutes <= 10
          ? 6
          : 3
    if (property.distanceToUniversityMinutes <= 7) {
      reasons.push(`A ${property.distanceToUniversityMinutes} min del campus`)
    }

    const total = Math.max(0, Math.min(100, Math.round(sleepPts + studyPts + noisePts + budgetPts + distPts)))

    return {
      property,
      score: total,
      reasons: reasons.slice(0, 3),
    }
  })

  ranked.sort((a, b) => {
    const availDiff =
      AVAILABILITY_RANK[a.property.availabilityStatus] - AVAILABILITY_RANK[b.property.availabilityStatus]
    if (availDiff !== 0) return availDiff
    if (b.score !== a.score) return b.score - a.score
    return a.property.distanceToUniversityMinutes - b.property.distanceToUniversityMinutes
  })

  return ranked
}
