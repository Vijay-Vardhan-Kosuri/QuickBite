import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { Badge, statusTone } from '../components/common/Badge'

describe('Badge component', () => {
  it('renders badge text and maps status tones', () => {
    render(<Badge tone={statusTone('DELIVERED')}>DELIVERED</Badge>)
    expect(screen.getByText('DELIVERED')).toBeInTheDocument()
    expect(statusTone('CANCELLED')).toBe('danger')
    expect(statusTone('PREPARING')).toBe('info')
    expect(statusTone('PLACED')).toBe('warning')
  })
})
