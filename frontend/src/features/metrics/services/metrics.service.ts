import { apiRequest } from '@/core/http/client'
import type { PilotMetrics } from '../types/metrics.types'

export const metricsService = {
  getPilot: async (): Promise<PilotMetrics> => apiRequest<PilotMetrics>('/metrics/pilot'),
}
