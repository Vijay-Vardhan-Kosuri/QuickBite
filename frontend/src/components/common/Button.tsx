import React from 'react'

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'danger' | 'ghost'
  size?: 'sm' | 'md' | 'lg'
  loading?: boolean
}

export const Button: React.FC<ButtonProps> = ({
  variant = 'primary',
  size = 'md',
  loading = false,
  disabled,
  className = '',
  children,
  ...rest
}) => {
  const base =
    'inline-flex items-center justify-center gap-2 font-medium rounded-lg transition-colors focus:outline-none focus:ring-2 focus:ring-offset-1 disabled:opacity-50 disabled:cursor-not-allowed'

  const variants: Record<string, string> = {
    primary: 'bg-[#C84B31] text-white hover:bg-[#B03D25] focus:ring-[#C84B31]',
    secondary: 'bg-[#1E1B18] text-white hover:bg-[#332E2A] focus:ring-[#1E1B18]',
    outline: 'border border-[#DDD5CC] bg-white text-[#1E1B18] hover:bg-[#F3EFEA] focus:ring-[#C84B31]',
    danger: 'bg-[#B91C1C] text-white hover:bg-[#991B1B] focus:ring-[#B91C1C]',
    ghost: 'text-[#1E1B18] hover:bg-[#F3EFEA]',
  }

  const sizes: Record<string, string> = {
    sm: 'px-3 py-1.5 text-xs',
    md: 'px-4 py-2 text-sm',
    lg: 'px-5 py-2.5 text-base',
  }

  return (
    <button
      disabled={disabled || loading}
      className={`${base} ${variants[variant]} ${sizes[size]} ${className}`}
      {...rest}
    >
      {loading && (
        <span className="h-4 w-4 animate-spin rounded-full border-2 border-current border-t-transparent" />
      )}
      {children}
    </button>
  )
}
