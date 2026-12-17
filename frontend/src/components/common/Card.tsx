import React from 'react'

export const Card: React.FC<{ children: React.ReactNode; className?: string }> = ({ children, className = '' }) => (
  <div className={`bg-white border border-[#E8E1D9] rounded-xl shadow-sm ${className}`}>{children}</div>
)

export const LoadingSpinner: React.FC<{ label?: string }> = ({ label = 'Loading...' }) => (
  <div className="flex flex-col items-center justify-center py-12 text-[#6B625B]">
    <div className="h-8 w-8 animate-spin rounded-full border-3 border-[#C84B31] border-t-transparent mb-3" />
    <p className="text-sm">{label}</p>
  </div>
)

export const EmptyState: React.FC<{ title: string; description?: string; action?: React.ReactNode }> = ({
  title,
  description,
  action,
}) => (
  <div className="text-center py-12 px-6 bg-white border border-dashed border-[#DDD5CC] rounded-xl">
    <h3 className="text-base font-semibold text-[#1E1B18]">{title}</h3>
    {description && <p className="text-sm text-[#6B625B] mt-1 max-w-md mx-auto">{description}</p>}
    {action && <div className="mt-4">{action}</div>}
  </div>
)
