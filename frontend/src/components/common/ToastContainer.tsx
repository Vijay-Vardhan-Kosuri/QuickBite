import React from 'react'
import { CheckCircle2, AlertCircle, Info, X } from 'lucide-react'
import { useAppDispatch, useAppSelector } from '../../hooks/useAuth'
import { removeToast } from '../../store/uiSlice'

export const ToastContainer: React.FC = () => {
  const toasts = useAppSelector((s) => s.ui.toasts)
  const dispatch = useAppDispatch()

  if (!toasts.length) return null

  return (
    <div className="fixed bottom-4 right-4 z-50 flex flex-col gap-2 max-w-sm">
      {toasts.map((t) => (
        <div
          key={t.id}
          className={`flex items-start gap-2.5 px-4 py-3 rounded-lg shadow-lg border text-sm ${
            t.type === 'success'
              ? 'bg-[#E6F4EA] border-[#A7F3D0] text-[#1E6B3A]'
              : t.type === 'error'
              ? 'bg-[#FEE2E2] border-[#FECACA] text-[#991B1B]'
              : 'bg-white border-[#E8E1D9] text-[#1E1B18]'
          }`}
        >
          {t.type === 'success' ? (
            <CheckCircle2 className="w-4 h-4 mt-0.5 shrink-0" />
          ) : t.type === 'error' ? (
            <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
          ) : (
            <Info className="w-4 h-4 mt-0.5 shrink-0" />
          )}
          <span className="flex-1">{t.message}</span>
          <button type="button" onClick={() => dispatch(removeToast(t.id))} className="opacity-70 hover:opacity-100">
            <X className="w-4 h-4" />
          </button>
        </div>
      ))}
    </div>
  )
}
