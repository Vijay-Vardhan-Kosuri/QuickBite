import React, { useState } from 'react'
import { Link } from 'react-router-dom'
import { authApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

export const PasswordResetPage: React.FC = () => {
  const [step, setStep] = useState<'request' | 'confirm'>('request')
  const [email, setEmail] = useState('')
  const [code, setCode] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  const handleRequest = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      await authApi.requestPasswordReset(email)
      setMessage('If an account exists, a reset code was issued.')
      setStep('confirm')
    } catch (err) {
      setError(extractErrorMessage(err))
    }
  }

  const handleConfirm = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      await authApi.confirmPasswordReset(code, newPassword)
      setMessage('Password reset successful! You can now sign in.')
    } catch (err) {
      setError(extractErrorMessage(err))
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#FAF8F5] px-4">
      <Card className="p-6 w-full max-w-md space-y-4">
        <h1 className="text-xl font-bold">Reset Password</h1>
        {message && <div className="p-3 rounded-lg bg-[#E6F4EA] text-[#1E6B3A] text-sm">{message}</div>}
        {error && <div className="p-3 rounded-lg bg-[#FEE2E2] text-[#991B1B] text-sm">{error}</div>}
        {step === 'request' ? (
          <form onSubmit={handleRequest} className="space-y-4">
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Enter your account email"
              className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC]"
            />
            <Button type="submit" className="w-full">Send Reset Code</Button>
          </form>
        ) : (
          <form onSubmit={handleConfirm} className="space-y-4">
            <input
              type="text"
              required
              value={code}
              onChange={(e) => setCode(e.target.value)}
              placeholder="Reset code"
              className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC]"
            />
            <input
              type="password"
              required
              minLength={8}
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              placeholder="New password (min 8 chars)"
              className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC]"
            />
            <Button type="submit" className="w-full">Confirm Password Reset</Button>
          </form>
        )}
        <Link to="/login" className="block text-center text-xs text-[#C84B31] hover:underline">
          Back to Sign in
        </Link>
      </Card>
    </div>
  )
}
