import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Utensils } from 'lucide-react'
import { useAppDispatch, useAuth } from '../../hooks/useAuth'
import { loginUser } from '../../store/authSlice'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

const DEMO_ACCOUNTS = [
  { label: 'Customer', email: 'customer@quickbite.local' },
  { label: 'Restaurant Owner', email: 'restaurant_owner@quickbite.local' },
  { label: 'Kitchen Staff', email: 'kitchen_staff@quickbite.local' },
  { label: 'Delivery Partner', email: 'delivery_partner@quickbite.local' },
  { label: 'Delivery Manager', email: 'delivery_manager@quickbite.local' },
  { label: 'Finance Manager', email: 'finance_manager@quickbite.local' },
  { label: 'Support Agent', email: 'customer_support_agent@quickbite.local' },
  { label: 'Super Admin', email: 'super_admin@quickbite.local' },
]

export const LoginPage: React.FC = () => {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const dispatch = useAppDispatch()
  const navigate = useNavigate()
  const { loading, error } = useAuth()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    const res = await dispatch(loginUser({ email, password }))
    if (loginUser.fulfilled.match(res)) {
      const roles = res.payload.roles || []
      const isCustomerOnly = roles.length === 1 && roles[0].slug === 'customer'
      navigate(isCustomerOnly ? '/' : '/dashboard')
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#FAF8F5] px-4 py-10">
      <div className="w-full max-w-md space-y-6">
        <div className="text-center">
          <div className="inline-flex w-12 h-12 rounded-xl bg-[#C84B31] text-white items-center justify-center mb-3">
            <Utensils className="w-6 h-6" />
          </div>
          <h1 className="text-2xl font-bold text-[#1E1B18]">Sign in to QuickBite</h1>
          <p className="text-sm text-[#6B625B] mt-1">Order fresh food or manage operations</p>
        </div>

        <Card className="p-6">
          <form onSubmit={handleSubmit} className="space-y-4">
            {error && (
              <div className="p-3 rounded-lg bg-[#FEE2E2] text-[#991B1B] text-sm">{error}</div>
            )}
            <div>
              <label className="block text-sm font-medium text-[#1E1B18] mb-1">Email</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] focus:outline-none focus:ring-2 focus:ring-[#C84B31]"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-[#1E1B18] mb-1">Password</label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] focus:outline-none focus:ring-2 focus:ring-[#C84B31]"
              />
            </div>
            <div className="flex items-center justify-between text-xs">
              <Link to="/reset-password" className="text-[#C84B31] hover:underline">
                Forgot password?
              </Link>
              <Link to="/register" className="text-[#6B625B] hover:text-[#1E1B18]">
                Create an account
              </Link>
            </div>
            <Button type="submit" loading={loading} className="w-full">
              Sign in
            </Button>
          </form>

          {import.meta.env.DEV && (
            <div className="mt-6 pt-4 border-t border-[#E8E1D9]">
              <p className="text-xs font-medium text-[#6B625B] mb-2">
                Dev Demo Accounts (Password: <code className="text-[#1E1B18]">QuickBite@123</code>)
              </p>
              <div className="grid grid-cols-2 gap-1.5">
                {DEMO_ACCOUNTS.map((acc) => (
                  <button
                    key={acc.email}
                    type="button"
                    onClick={() => {
                      setEmail(acc.email)
                      setPassword('QuickBite@123')
                    }}
                    className="text-left px-2.5 py-1.5 rounded border border-[#E8E1D9] text-xs hover:bg-[#F3EFEA] truncate"
                  >
                    {acc.label}
                  </button>
                ))}
              </div>
            </div>
          )}
        </Card>
      </div>
    </div>
  )
}
