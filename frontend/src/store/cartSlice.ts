import { createAsyncThunk, createSlice } from '@reduxjs/toolkit'
import { cartApi } from '../api/endpoints'
import { extractErrorMessage } from '../api/client'
import type { CartSummary } from '../types'

interface CartState {
  summary: CartSummary | null
  loading: boolean
  error: string | null
}

const initialState: CartState = {
  summary: null,
  loading: false,
  error: null,
}

export const fetchCart = createAsyncThunk('cart/fetch', async (_, { rejectWithValue }) => {
  try {
    const res = await cartApi.get()
    return res.data.data as CartSummary
  } catch (err) {
    return rejectWithValue(extractErrorMessage(err))
  }
})

export const addToCart = createAsyncThunk(
  'cart/addItem',
  async (payload: Record<string, unknown>, { rejectWithValue }) => {
    try {
      const res = await cartApi.addItem(payload)
      return res.data.data as CartSummary
    } catch (err) {
      return rejectWithValue(extractErrorMessage(err))
    }
  }
)

export const updateCartItemQty = createAsyncThunk(
  'cart/updateQty',
  async ({ itemId, quantity }: { itemId: string; quantity: number }, { rejectWithValue }) => {
    try {
      const res = await cartApi.updateItem(itemId, quantity)
      return res.data.data as CartSummary
    } catch (err) {
      return rejectWithValue(extractErrorMessage(err))
    }
  }
)

export const applyCartCoupon = createAsyncThunk('cart/applyCoupon', async (code: string, { rejectWithValue }) => {
  try {
    const res = await cartApi.applyCoupon(code)
    return res.data.data as CartSummary
  } catch (err) {
    return rejectWithValue(extractErrorMessage(err))
  }
})

export const removeCartCoupon = createAsyncThunk('cart/removeCoupon', async (_, { rejectWithValue }) => {
  try {
    const res = await cartApi.removeCoupon()
    return res.data.data as CartSummary
  } catch (err) {
    return rejectWithValue(extractErrorMessage(err))
  }
})

export const clearCart = createAsyncThunk('cart/clear', async (_, { rejectWithValue }) => {
  try {
    const res = await cartApi.clear()
    return res.data.data as CartSummary
  } catch (err) {
    return rejectWithValue(extractErrorMessage(err))
  }
})

const cartSlice = createSlice({
  name: 'cart',
  initialState,
  reducers: {
    resetCartState(state) {
      state.summary = null
    },
  },
  extraReducers: (builder) => {
    const fulfill = (state: CartState, action: { payload: CartSummary }) => {
      state.loading = false
      state.error = null
      state.summary = action.payload
    }
    const reject = (state: CartState, action: { payload: unknown }) => {
      state.loading = false
      state.error = action.payload as string
    }
    builder
      .addCase(fetchCart.fulfilled, fulfill)
      .addCase(addToCart.fulfilled, fulfill)
      .addCase(addToCart.rejected, reject)
      .addCase(updateCartItemQty.fulfilled, fulfill)
      .addCase(applyCartCoupon.fulfilled, fulfill)
      .addCase(applyCartCoupon.rejected, reject)
      .addCase(removeCartCoupon.fulfilled, fulfill)
      .addCase(clearCart.fulfilled, fulfill)
  },
})

export const { resetCartState } = cartSlice.actions
export default cartSlice.reducer
