import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { Card, EmptyState, LoadingSpinner } from '../components/common/Card'

describe('Card, EmptyState, LoadingSpinner', () => {
  it('renders card content, empty state, and loading spinner', () => {
    render(
      <div>
        <Card>Card Body</Card>
        <EmptyState title="No items" description="Add dishes" />
        <LoadingSpinner label="Fetching menu" />
      </div>
    )
    expect(screen.getByText('Card Body')).toBeInTheDocument()
    expect(screen.getByText('No items')).toBeInTheDocument()
    expect(screen.getByText('Fetching menu')).toBeInTheDocument()
  })
})
