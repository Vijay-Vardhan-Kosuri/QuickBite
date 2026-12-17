import React, { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { MapPin, Clock, Radio, CheckCircle2 } from 'lucide-react'
import { deliveryApi, orderApi } from '../../api/endpoints'
import { useWebSocket } from '../../hooks/useWebSocket'
import type { Order } from '../../types'
import { Badge, statusTone } from '../../components/common/Badge'
import { Card, LoadingSpinner } from '../../components/common/Card'

const TIMELINE_STEPS = [
  'PLACED',
  'ACCEPTED',
  'PREPARING',
  'READY_FOR_PICKUP',
  'DELIVERY_ASSIGNED',
  'PICKED_UP',
  'OUT_FOR_DELIVERY',
  'DELIVERED',
]

export const OrderTrackingPage: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const [order, setOrder] = useState<Order | null>(null)
  const [tracking, setTracking] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  const loadData = async () => {
    if (!id) return
    try {
      const [oRes, tRes] = await Promise.all([orderApi.retrieve(id), deliveryApi.getOrderTracking(id)])
      setOrder(oRes.data.data || oRes.data)
      setTracking(tRes.data.data)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [id])

  const { connected } = useWebSocket<any>(id ? `/tracking/${id}/` : null, (msg) => {
    setTracking((prev: any) => ({
      ...prev,
      latest_location: {
        latitude: msg.latitude,
        longitude: msg.longitude,
        eta_minutes: msg.eta_minutes,
        is_simulated_dev_mode: msg.is_simulated_dev_mode,
      },
    }))
  })

  if (loading) return <LoadingSpinner label="Loading live tracking..." />
  if (!order) return <div className="py-12 text-center">Order not found.</div>

  const currentStepIdx = TIMELINE_STEPS.indexOf(order.status)
  const latest = tracking?.latest_location

  return (
    <div className="max-w-3xl mx-auto space-y-5">
      <Card className="p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <p className="text-xs text-[#6B625B]">Order #{order.order_number}</p>
            <h1 className="text-xl font-bold mt-0.5">{order.restaurant_name}</h1>
          </div>
          <div className="flex items-center gap-2">
            <Badge tone={connected ? 'success' : 'neutral'}>
              <Radio className="w-3 h-3 mr-1" /> {connected ? 'Live Socket' : 'Synced'}
            </Badge>
            <Badge tone={statusTone(order.status)}>{order.status.replace(/_/g, ' ')}</Badge>
          </div>
        </div>

        <div className="mt-6 grid grid-cols-2 sm:grid-cols-4 gap-3">
          {TIMELINE_STEPS.map((step, idx) => {
            const done = currentStepIdx >= idx
            return (
              <div
                key={step}
                className={`p-2.5 rounded-lg border text-xs ${
                  done ? 'bg-[#E6F4EA] border-[#A7F3D0] text-[#1E6B3A]' : 'bg-[#FAF8F5] border-[#E8E1D9] text-[#6B625B]'
                }`}
              >
                <div className="flex items-center gap-1.5 font-medium">
                  <CheckCircle2 className="w-3.5 h-3.5 shrink-0" />
                  <span className="truncate">{step.replace(/_/g, ' ')}</span>
                </div>
              </div>
            )
          })}
        </div>
      </Card>

      <Card className="p-6 space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="font-semibold text-base flex items-center gap-2">
            <MapPin className="w-4 h-4 text-[#C84B31]" /> Delivery Location & ETA
          </h2>
          <span className="inline-flex items-center gap-1 text-sm font-medium text-[#1E1B18]">
            <Clock className="w-4 h-4 text-[#C84B31]" />
            ETA: {latest?.eta_minutes ?? order.estimated_delivery_minutes} mins
          </span>
        </div>

        {latest ? (
          <div className="p-4 rounded-xl bg-[#FAF8F5] border border-[#E8E1D9] space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span>
                Coordinates: <strong>{latest.latitude}, {latest.longitude}</strong>
              </span>
              {latest.is_simulated_dev_mode && (
                <Badge tone="warning">Development Location Mode</Badge>
              )}
            </div>
            <iframe
              title="Delivery Map"
              className="w-full h-56 rounded-lg border border-[#DDD5CC]"
              src={`https://www.openstreetmap.org/export/embed.html?bbox=${Number(latest.longitude) - 0.01},${
                Number(latest.latitude) - 0.01
              },${Number(latest.longitude) + 0.01},${Number(latest.latitude) + 0.01}&layer=mapnik&marker=${
                latest.latitude
              },${latest.longitude}`}
            />
          </div>
        ) : (
          <p className="text-sm text-[#6B625B]">
            Live partner GPS coordinates will appear here once a delivery partner picks up your order.
          </p>
        )}
      </Card>
    </div>
  )
}
