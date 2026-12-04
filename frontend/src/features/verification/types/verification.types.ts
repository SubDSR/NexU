export type VerificationStatus = 'pending' | 'approved' | 'rejected'

export interface Verification {
  id: number
  propertyId: number
  propertyTitle: string | null
  dniMasked: string
  evidenceUrl: string | null
  notes: string | null
  status: VerificationStatus
  reviewNote: string | null
  createdAt: string
  reviewedAt: string | null
}

export interface AdminVerification {
  id: number
  userId: number
  hostName: string
  hostEmail: string
  propertyId: number
  propertyTitle: string | null
  dni: string
  evidenceUrl: string | null
  notes: string | null
  status: VerificationStatus
  reviewNote: string | null
  createdAt: string
  reviewedAt: string | null
}

export interface CreateVerificationPayload {
  dni: string
  propertyId: number
  evidenceUrl?: string
  notes?: string
}
