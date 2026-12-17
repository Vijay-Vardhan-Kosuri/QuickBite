import { describe, it, expect } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { Provider } from 'react-redux'
import { configureStore } from '@reduxjs/toolkit'
import authReducer from '../store/authSlice'
import cartReducer from '../store/cartSlice'
import uiReducer from '../store/uiSlice'
import { ToastContainer } from '../components/common/ToastContainer'

describe('ToastContainer', () => {
  it('displays and dismisses toast notifications', () => {
    const testStore = configureStore({
      reducer: { auth: authReducer, cart: cartReducer, ui: uiReducer },
      preloadedState: {
        ui: { toasts: [{ id: 't1', type: 'success' as const, message: 'Coupon applied!' }] },
      },
    })
    render(
      <Provider store={testStore}>
        <ToastContainer />
      </Provider>
    )
    expect(screen.getByText('Coupon applied!')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button'))
    expect(screen.queryByText('Coupon applied!')).not.toBeInTheDocument()
  })
})
