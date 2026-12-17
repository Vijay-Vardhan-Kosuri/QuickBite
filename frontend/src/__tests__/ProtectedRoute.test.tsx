import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { Provider } from 'react-redux'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { configureStore } from '@reduxjs/toolkit'
import authReducer from '../store/authSlice'
import cartReducer from '../store/cartSlice'
import uiReducer from '../store/uiSlice'
import { ProtectedRoute } from '../components/common/ProtectedRoute'

describe('ProtectedRoute', () => {
  it('redirects unauthenticated users to /login', () => {
    const testStore = configureStore({
      reducer: { auth: authReducer, cart: cartReducer, ui: uiReducer },
      preloadedState: {
        auth: { user: null, isAuthenticated: false, loading: false, error: null },
      },
    })
    render(
      <Provider store={testStore}>
        <MemoryRouter initialEntries={['/orders']}>
          <Routes>
            <Route path="/login" element={<div>Login Screen</div>} />
            <Route
              path="/orders"
              element={
                <ProtectedRoute>
                  <div>Orders Screen</div>
                </ProtectedRoute>
              }
            />
          </Routes>
        </MemoryRouter>
      </Provider>
    )
    expect(screen.getByText('Login Screen')).toBeInTheDocument()
  })
})
