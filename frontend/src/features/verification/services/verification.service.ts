import { apiRequest } from '@/core/http/client'
import type {
  AdminVerification, CreateVerificationPayload, Verification, VerificationStatus,
} from '../types/verification.types'

export const verificationService = {
  request: (payload: CreateVerificationPayload) =>
    apiRequest<Verification>('/verifications', { method: 'POST', body: JSON.stringify(payload) }),

  mine: () => apiRequest<Verification[]>('/verifications/me'),

  // Panel interno: requiere una sesión con rol 'admin'.
  adminList: (status?: VerificationStatus) =>
    apiRequest<AdminVerification[]>(`/admin/verifications${status ? `?status=${status}` : ''}`),

  adminReview: (id: number, decision: 'approved' | 'rejected', note?: string) =>
    apiRequest<AdminVerification>(`/admin/verifications/${id}`, {
      method: 'PATCH',
      body: JSON.stringify({ decision, note }),
    }),
}
