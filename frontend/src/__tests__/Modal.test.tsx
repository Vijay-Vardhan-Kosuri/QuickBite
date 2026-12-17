import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { Modal } from '../components/common/Modal'

describe('Modal component', () => {
  it('renders when open and calls onClose', () => {
    const onClose = vi.fn()
    render(
      <Modal open={true} title="Customize Dish" onClose={onClose}>
        <p>Select portion</p>
      </Modal>
    )
    expect(screen.getByText('Customize Dish')).toBeInTheDocument()
    expect(screen.getByText('Select portion')).toBeInTheDocument()
    fireEvent.click(screen.getByLabelText('Close modal'))
    expect(onClose).toHaveBeenCalledTimes(1)
  })

  it('does not render when closed', () => {
    render(
      <Modal open={false} title="Hidden" onClose={() => {}}>
        <p>Hidden body</p>
      </Modal>
    )
    expect(screen.queryByText('Hidden')).not.toBeInTheDocument()
  })
})
