import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { Button } from '../components/common/Button'

describe('Button component', () => {
  it('renders label and handles click', () => {
    const onClick = vi.fn()
    render(<Button onClick={onClick}>Place Order</Button>)
    const btn = screen.getByRole('button', { name: /place order/i })
    fireEvent.click(btn)
    expect(onClick).toHaveBeenCalledTimes(1)
  })

  it('disables interaction when loading', () => {
    render(<Button loading>Saving</Button>)
    expect(screen.getByRole('button')).toBeDisabled()
  })
})
