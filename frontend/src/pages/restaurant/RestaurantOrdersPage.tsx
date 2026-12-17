import React, { useEffect, useState } from 'react'
import { orderApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { useAppDispatch } from '../../hooks/useAuth'
import { addToast } from '../../store/uiSlice'
import type { Order } from '../../types'
import { Badge, statusTone } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

export const RestaurantOrdersPage: React.FC = () => {
  const [orders, setOrders] = useState<Order[]>([])
  const dispatch = useAppDispatch()

  const loadOrders = () => {
    orderApi.list().then((res) => setOrders(res.data.results || []))
  }

  useEffect(() => {
    loadOrders()
  }, [])

  const handleAccept = async (id: string) => {
    try {
      await orderApi.accept(id)
      dispatch(addToast({ type: 'success', message: 'Order accepted & sent to kitchen' }))
      loadOrders()
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  const handleReject = async (id: string) => {
    try {
      await orderApi.reject(id, 'Unavailable right now')
      dispatch(addToast({ type: 'info', message: 'Order rejected' }))
      loadOrders()
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Restaurant Orders</h1>
        <Button variant="outline" size="sm" onClick={loadOrders}>Refresh</Button>
      </div>
      {orders.map((o) => (
        <Card key={o.id} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="font-bold text-sm">#{o.order_number}</span>
              <Badge tone={statusTone(o.status)}>{o.status.replace(/_/g, ' ')}</Badge>
            </div>
            <p className="text-xs text-[#6B625B] mt-1">
              {o.customer_name} · {o.items.map((i) => `${i.quantity}× ${i.food_item_name}`).join(', ')}
            </p>
            <p className="text-sm font-semibold mt-1">Total: ₹{o.grand_total}</p>
          </div>
          <div className="flex gap-2">
            {['PLACED', 'CONFIRMED'].includes(o.status) && (
              <>
                <Button size="sm" onClick={() => handleAccept(o.id)}>Accept Order</Button>
                <Button size="sm" variant="danger" onClick={() => handleReject(o.id)}>Reject</Button>
              </>
            )}
          </div>
        </Card>
      ))}
    </div>
  )
}
