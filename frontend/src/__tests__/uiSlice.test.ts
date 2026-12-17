import { describe, it, expect } from 'vitest'
import uiReducer, { addToast, removeToast } from '../store/uiSlice'

describe('uiSlice', () => {
  it('adds and removes toast messages', () => {
    const state1 = uiReducer(undefined, addToast({ type: 'success', message: 'Order placed' }))
    expect(state1.toasts).toHaveLength(1)
    expect(state1.toasts[0].message).toBe('Order placed')
    const id = state1.toasts[0].id
    const state2 = uiReducer(state1, removeToast(id))
    expect(state2.toasts).toHaveLength(0)
  })
})
