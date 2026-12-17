import { describe, it, expect } from 'vitest'
import { extractErrorMessage } from '../api/client'

describe('extractErrorMessage', () => {
  it('extracts structured QuickBite API error message', () => {
    const err = { response: { data: { error: { message: 'Invalid coupon code' } } } }
    expect(extractErrorMessage(err)).toBe('Invalid coupon code')
  })

  it('falls back to default message', () => {
    expect(extractErrorMessage({}, 'Custom fallback')).toBe('Custom fallback')
  })
})
