import { createAsyncThunk, createSlice } from '@reduxjs/toolkit'
import { authApi } from '../api/endpoints'
import { extractErrorMessage } from '../api/client'
import type { User } from '../types'

interface AuthState {
  user: User | null
  isAuthenticated: boolean
  loading: boolean
  error: string | null
}

const initialState: AuthState = {
  user: null,
  isAuthenticated: Boolean(localStorage.getItem('qb_access_token')),
  loading: false,
  error: null,
}

export const fetchMe = createAsyncThunk('auth/fetchMe', async (_, { rejectWithValue }) => {
  try {
    const res = await authApi.me()
    return res.data.data as User
  } catch (err) {
    return rejectWithValue(extractErrorMessage(err, 'Failed to load user session'))
  }
})

export const loginUser = createAsyncThunk(
  'auth/login',
  async ({ email, password }: { email: string; password: string }, { rejectWithValue }) => {
    try {
      const res = await authApi.login(email, password)
      const { user, tokens } = res.data.data
      localStorage.setItem('qb_access_token', tokens.access)
      localStorage.setItem('qb_refresh_token', tokens.refresh)
      return user as User
    } catch (err) {
      return rejectWithValue(extractErrorMessage(err, 'Invalid credentials'))
    }
  }
)

export const registerUser = createAsyncThunk(
  'auth/register',
  async (
    payload: { email: string; full_name: string; password: string; phone?: string; role_slug?: string },
    { rejectWithValue }
  ) => {
    try {
      const res = await authApi.register(payload)
      const { user, tokens } = res.data.data
      localStorage.setItem('qb_access_token', tokens.access)
      localStorage.setItem('qb_refresh_token', tokens.refresh)
      return user as User
    } catch (err) {
      return rejectWithValue(extractErrorMessage(err, 'Registration failed'))
    }
  }
)

export const logoutUser = createAsyncThunk('auth/logout', async () => {
  const refresh = localStorage.getItem('qb_refresh_token')
  if (refresh) {
    try {
      await authApi.logout(refresh)
    } catch {
      // Ignore blacklist errors on client logout
    }
  }
  localStorage.removeItem('qb_access_token')
  localStorage.removeItem('qb_refresh_token')
})

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    clearAuthError(state) {
      state.error = null
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchMe.pending, (state) => {
        state.loading = true
      })
      .addCase(fetchMe.fulfilled, (state, action) => {
        state.loading = false
        state.user = action.payload
        state.isAuthenticated = true
      })
      .addCase(fetchMe.rejected, (state) => {
        state.loading = false
        state.user = null
        state.isAuthenticated = false
      })
      .addCase(loginUser.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(loginUser.fulfilled, (state, action) => {
        state.loading = false
        state.user = action.payload
        state.isAuthenticated = true
      })
      .addCase(loginUser.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload as string
      })
      .addCase(registerUser.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(registerUser.fulfilled, (state, action) => {
        state.loading = false
        state.user = action.payload
        state.isAuthenticated = true
      })
      .addCase(registerUser.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload as string
      })
      .addCase(logoutUser.fulfilled, (state) => {
        state.user = null
        state.isAuthenticated = false
      })
  },
})

export const { clearAuthError } = authSlice.actions
export default authSlice.reducer
