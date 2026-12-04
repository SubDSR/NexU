import { apiRequest } from '@/core/http/client'
import type {
  AdminVerification, CreateVerificationPayload, Verification, VerificationStatus,
} from '../types/verification.types'

export const verificationService = {
  request: (payload: CreateVerificationPayload) =>
    apiRequest<Verification>('/verifications', { method: 'POST', body: JSON.stringify(payload) }),

  mine: () => apiRequest<Verification[]>('/verifications/me'),

  // Panel interno del equipo: se autentica con la clave de administración, no con la sesión.
  adminList: (adminKey: string, status?: VerificationStatus) =>
    apiRequest<AdminVerification[]>(`/admin/verifications${status ? `?status=${status}` : ''}`, {
      headers: { 'X-Admin-Key': adminKey },
    }),

  adminReview: (adminKey: string, id: number, decision: 'approved' | 'rejected', note?: string) =>
    apiRequest<AdminVerification>(`/admin/verifications/${id}`, {
      method: 'PATCH',
      headers: { 'X-Admin-Key': adminKey },
      body: JSON.stringify({ decision, note }),
    }),
}
