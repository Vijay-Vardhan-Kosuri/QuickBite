import React from 'react'

interface BadgeProps {
  children: React.ReactNode
  tone?: 'neutral' | 'success' | 'warning' | 'danger' | 'info' | 'brand'
  className?: string
}

const tones: Record<string, string> = {
  neutral: 'bg-[#F3EFEA] text-[#4A433D]',
  success: 'bg-[#E6F4EA] text-[#1E6B3A]',
  warning: 'bg-[#FEF3C7] text-[#92400E]',
  danger: 'bg-[#FEE2E2] text-[#991B1B]',
  info: 'bg-[#E0F2FE] text-[#075985]',
  brand: 'bg-[#FDF3F0] text-[#C84B31]',
}

export const Badge: React.FC<BadgeProps> = ({ children, tone = 'neutral', className = '' }) => (
  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${tones[tone]} ${className}`}>
    {children}
  </span>
)

export function statusTone(status: string): BadgeProps['tone'] {
  if (['DELIVERED', 'VERIFIED', 'SUCCESS', 'COMPLETED', 'PAID', 'RESOLVED', 'ACTIVE', 'READY'].includes(status)) {
    return 'success'
  }
  if (['CANCELLED', 'REJECTED', 'FAILED', 'SUSPENDED', 'LOCKED', 'ESCALATED'].includes(status)) {
    return 'danger'
  }
  if (['PREPARING', 'OUT_FOR_DELIVERY', 'PICKED_UP', 'IN_PROGRESS', 'PROCESSING'].includes(status)) {
    return 'info'
  }
  if (['PENDING', 'PENDING_PAYMENT', 'PLACED', 'NEW', 'REQUESTED', 'OPEN', 'SUBMITTED'].includes(status)) {
    return 'warning'
  }
  return 'neutral'
}
