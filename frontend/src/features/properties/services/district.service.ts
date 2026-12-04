import { apiRequest } from '@/core/http/client'

export interface DistrictCrimeContext {
  district: string
  reportedRate: number
  reportedCount: number
  population: number
  populationYear: number
  periodFrom: string
  periodTo: string
  includedCrimes: string[]
  source: string
}

export const districtService = {
  /** Devuelve null si no hay dato para el distrito (o si el servicio falla): el bloque simplemente no se muestra. */
  getCrimeContext: async (district: string): Promise<DistrictCrimeContext | null> => {
    try {
      return await apiRequest<DistrictCrimeContext>(`/districts/${encodeURIComponent(district)}/crime-context`)
    } catch {
      return null
    }
  },
}
