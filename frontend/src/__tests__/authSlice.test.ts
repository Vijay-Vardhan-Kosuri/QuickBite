import { describe, it, expect } from 'vitest'
import authReducer, { clearAuthError } from '../store/authSlice'

describe('authSlice', () => {
  it('handles initial state and clears error', () => {
    const state = authReducer(
      { user: null, isAuthenticated: false, loading: false, error: 'Bad login' },
      clearAuthError()
    )
    expect(state.error).toBeNull()
    expect(state.isAuthenticated).toBe(false)
  })
})
