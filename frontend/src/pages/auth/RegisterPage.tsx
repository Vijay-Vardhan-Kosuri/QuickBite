import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAppDispatch, useAuth } from '../../hooks/useAuth'
import { registerUser } from '../../store/authSlice'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

export const RegisterPage: React.FC = () => {
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [phone, setPhone] = useState('')
  const [password, setPassword] = useState('')
  const [roleSlug, setRoleSlug] = useState<'customer' | 'restaurant_owner' | 'delivery_partner'>('customer')
  const dispatch = useAppDispatch()
  const navigate = useNavigate()
  const { loading, error } = useAuth()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    const res = await dispatch(
      registerUser({ full_name: fullName, email, phone: phone || undefined, password, role_slug: roleSlug })
    )
    if (registerUser.fulfilled.match(res)) {
      navigate(roleSlug === 'customer' ? '/' : '/dashboard')
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#FAF8F5] px-4 py-10">
      <div className="w-full max-w-md">
        <Card className="p-6">
          <h1 className="text-xl font-bold text-[#1E1B18] mb-1">Create your QuickBite account</h1>
          <p className="text-sm text-[#6B625B] mb-5">Join as a customer, restaurant owner, or delivery partner</p>
          <form onSubmit={handleSubmit} className="space-y-4">
            {error && <div className="p-3 rounded-lg bg-[#FEE2E2] text-[#991B1B] text-sm">{error}</div>}
            <div>
              <label className="block text-sm font-medium mb-1">Full Name</label>
              <input
                type="text"
                required
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC]"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Email</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC]"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Phone (optional)</label>
              <input
                type="text"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                placeholder="+919876543210"
                className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC]"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Account Type</label>
              <select
                value={roleSlug}
                onChange={(e) => setRoleSlug(e.target.value as any)}
                className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] bg-white"
              >
                <option value="customer">Customer</option>
                <option value="restaurant_owner">Restaurant Owner</option>
                <option value="delivery_partner">Delivery Partner</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Password</label>
              <input
                type="password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC]"
              />
            </div>
            <Button type="submit" loading={loading} className="w-full">
              Create Account
            </Button>
          </form>
          <p className="text-xs text-center text-[#6B625B] mt-4">
            Already have an account?{' '}
            <Link to="/login" className="text-[#C84B31] hover:underline">
              Sign in
            </Link>
          </p>
        </Card>
      </div>
    </div>
  )
}
