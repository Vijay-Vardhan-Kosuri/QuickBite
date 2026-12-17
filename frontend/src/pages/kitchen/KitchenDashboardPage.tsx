import React, { useEffect, useState } from 'react'
import { ChefHat, CheckCircle, Play } from 'lucide-react'
import { kitchenApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { useAppDispatch } from '../../hooks/useAuth'
import { useWebSocket } from '../../hooks/useWebSocket'
import { addToast } from '../../store/uiSlice'
import type { KitchenTicket } from '../../types'
import { Badge, statusTone } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card, EmptyState, LoadingSpinner } from '../../components/common/Card'

export const KitchenDashboardPage: React.FC = () => {
  const [tickets, setTickets] = useState<KitchenTicket[]>([])
  const [loading, setLoading] = useState(true)
  const dispatch = useAppDispatch()

  const loadTickets = async () => {
    try {
      const res = await kitchenApi.listTickets()
      setTickets(res.data.results || [])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadTickets()
  }, [])

  const firstRestaurantId = tickets[0]?.restaurant || null
  useWebSocket(firstRestaurantId ? `/kitchen/${firstRestaurantId}/` : null, () => {
    loadTickets()
  })

  const handleStart = async (id: string) => {
    try {
      await kitchenApi.startPrep(id)
      dispatch(addToast({ type: 'success', message: 'Preparation started' }))
      loadTickets()
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  const handleReady = async (id: string) => {
    try {
      await kitchenApi.markReady(id)
      dispatch(addToast({ type: 'success', message: 'Order marked ready for pickup' }))
      loadTickets()
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  const handleCompleteTask = async (taskId: string) => {
    try {
      await kitchenApi.completeTask(taskId)
      loadTickets()
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  if (loading) return <LoadingSpinner label="Loading kitchen queue..." />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <ChefHat className="w-6 h-6 text-[#C84B31]" /> Kitchen Order Queue
          </h1>
          <p className="text-sm text-[#6B625B]">Manage incoming kitchen tickets and dish preparation tasks</p>
        </div>
        <Button variant="outline" size="sm" onClick={loadTickets}>Refresh Queue</Button>
      </div>

      {tickets.length === 0 ? (
        <EmptyState title="No kitchen tickets" description="Accepted orders will appear here automatically." />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {tickets.map((t) => (
            <Card key={t.id} className="p-4 flex flex-col justify-between space-y-4">
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-sm">{t.ticket_number}</span>
                  <div className="flex items-center gap-1.5">
                    <Badge tone={t.priority === 'URGENT' ? 'danger' : 'neutral'}>{t.priority}</Badge>
                    <Badge tone={statusTone(t.status)}>{t.status}</Badge>
                  </div>
                </div>

                <div className="space-y-1.5 border-t border-[#F3EFEA] pt-2">
                  {t.tasks.map((task) => (
                    <div key={task.id} className="flex items-center justify-between text-xs">
                      <span className={task.status === 'DONE' ? 'line-through text-[#6B625B]' : 'font-medium'}>
                        {task.quantity}× {task.food_item_name}
                      </span>
                      {task.status !== 'DONE' && (
                        <button
                          type="button"
                          onClick={() => handleCompleteTask(task.id)}
                          className="text-[#1E6B3A] hover:underline"
                        >
                          Done
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              <div className="flex gap-2 pt-2 border-t border-[#F3EFEA]">
                {t.status === 'NEW' && (
                  <Button size="sm" className="flex-1" onClick={() => handleStart(t.id)}>
                    <Play className="w-3.5 h-3.5" /> Start Prep
                  </Button>
                )}
                {t.status === 'PREPARING' && (
                  <Button size="sm" variant="secondary" className="flex-1" onClick={() => handleReady(t.id)}>
                    <CheckCircle className="w-3.5 h-3.5" /> Mark Ready
                  </Button>
                )}
                {t.status === 'NEW' && (
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={async () => {
                      await kitchenApi.updatePriority(t.id, 'URGENT')
                      loadTickets()
                    }}
                  >
                    Urgent
                  </Button>
                )}
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
