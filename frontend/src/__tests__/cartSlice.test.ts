import { describe, it, expect } from 'vitest'
import cartReducer, { resetCartState } from '../store/cartSlice'

describe('cartSlice', () => {
  it('resets cart summary state', () => {
    const state = cartReducer(
      {
        summary: {
          id: '1',
          restaurant: null,
          items: [],
          item_count: 2,
          subtotal: '100.00',
          discount_amount: '0.00',
          delivery_fee: '30.00',
          tax_amount: '5.00',
          grand_total: '135.00',
          coupon_code: null,
        },
        loading: false,
        error: null,
      },
      resetCartState()
    )
    expect(state.summary).toBeNull()
  })
})
