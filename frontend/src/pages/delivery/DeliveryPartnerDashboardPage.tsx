import React, { useEffect, useState } from 'react'
import { Truck, Navigation, Power } from 'lucide-react'
import { deliveryApi, orderApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { useAppDispatch, useAuth } from '../../hooks/useAuth'
import { addToast } from '../../store/uiSlice'
import type { DeliveryAssignment, Order } from '../../types'
import { Badge, statusTone } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

export const DeliveryPartnerDashboardPage: React.FC = () => {
  const { hasPermission } = useAuth()
  const isManager = hasPermission('delivery.assign')
  const dispatch = useAppDispatch()

  const [profile, setProfile] = useState<any>(null)
  const [assignments, setAssignments] = useState<DeliveryAssignment[]>([])
  const [earnings, setEarnings] = useState<any[]>([])
  const [readyOrders, setReadyOrders] = useState<Order[]>([])
  const [partners, setPartners] = useState<any[]>([])
  const [selectedPartner, setSelectedPartner] = useState<Record<string, string>>({})

  const loadData = async () => {
    const [aRes] = await Promise.all([deliveryApi.listAssignments()])
    setAssignments(aRes.data.results || [])

    if (isManager) {
      const [oRes, pRes] = await Promise.all([
        orderApi.list({ status: 'READY_FOR_PICKUP' }),
        deliveryApi.listPartners(),
      ])
      setReadyOrders(oRes.data.results || [])
      setPartners(pRes.data.results || [])
    } else {
      const [meRes, earnRes] = await Promise.all([deliveryApi.myProfile(), deliveryApi.myEarnings()])
      setProfile(meRes.data.data)
      setEarnings(earnRes.data.data || [])
    }
  }

  useEffect(() => {
    loadData()
  }, [isManager])

  const handleAssign = async (orderId: string) => {
    const partnerId = selectedPartner[orderId] || partners[0]?.id
    if (!partnerId) return
    try {
      await deliveryApi.assignPartner(orderId, partnerId)
      dispatch(addToast({ type: 'success', message: 'Delivery partner assigned' }))
      loadData()
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  const handlePublishLocation = async (orderId: string, devMode = false) => {
    const sendCoords = async (lat: number, lng: number, isSim: boolean) => {
      try {
        await deliveryApi.updateLocation({
          order_id: orderId,
          latitude: lat.toFixed(6),
          longitude: lng.toFixed(6),
          eta_minutes: 10,
          is_simulated_dev_mode: isSim,
        })
        dispatch(addToast({ type: 'success', message: isSim ? 'Dev location published' : 'Live GPS location published' }))
      } catch (err) {
        dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
      }
    }

    if (!devMode && navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (pos) => sendCoords(pos.coords.latitude, pos.coords.longitude, false),
        () => sendCoords(12.9716, 77.5946, true)
      )
    } else {
      sendCoords(12.9716, 77.5946, true)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-2xl font-bold flex items-center gap-2">
          <Truck className="w-6 h-6 text-[#C84B31]" /> Delivery Hub
        </h1>
        {!isManager && profile && (
          <div className="flex items-center gap-3">
            <Badge tone={profile.is_online ? 'success' : 'neutral'}>
              {profile.is_online ? 'Online' : 'Offline'}
            </Badge>
            <Button
              size="sm"
              variant={profile.is_online ? 'outline' : 'primary'}
              onClick={async () => {
                await deliveryApi.toggleOnline()
                loadData()
              }}
            >
              <Power className="w-4 h-4" /> {profile.is_online ? 'Go Offline' : 'Go Online'}
            </Button>
          </div>
        )}
      </div>

      {isManager && (
        <Card className="p-5 space-y-3">
          <h2 className="font-semibold text-base">Orders Ready for Delivery Assignment</h2>
          {readyOrders.length === 0 ? (
            <p className="text-sm text-[#6B625B]">No orders waiting for partner assignment.</p>
          ) : (
            readyOrders.map((o) => (
              <div key={o.id} className="p-3 rounded-lg border border-[#E8E1D9] flex flex-wrap items-center justify-between gap-3">
                <div>
                  <p className="font-semibold text-sm">#{o.order_number} · {o.restaurant_name}</p>
                  <p className="text-xs text-[#6B625B]">{o.delivery_address_snapshot?.street_address}</p>
                </div>
                <div className="flex items-center gap-2">
                  <select
                    value={selectedPartner[o.id] || partners[0]?.id || ''}
                    onChange={(e) => setSelectedPartner((prev) => ({ ...prev, [o.id]: e.target.value }))}
                    className="px-3 py-1.5 rounded-lg border border-[#DDD5CC] bg-white text-sm"
                  >
                    {partners.map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.partner_name} ({p.vehicle_type})
                      </option>
                    ))}
                  </select>
                  <Button size="sm" onClick={() => handleAssign(o.id)}>Assign</Button>
                </div>
              </div>
            ))
          )}
        </Card>
      )}

      <div className="space-y-3">
        <h2 className="font-semibold text-base">Active & Recent Assignments</h2>
        {assignments.map((a) => (
          <Card key={a.id} className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2">
                <span className="font-bold text-sm">#{a.order_number}</span>
                <Badge tone={statusTone(a.status)}>{a.status.replace(/_/g, ' ')}</Badge>
              </div>
              <p className="text-xs text-[#6B625B] mt-1">
                From: {a.restaurant_name} → To: {a.delivery_address?.street_address || 'Customer Address'}
              </p>
              {a.delivery_instructions && (
                <p className="text-xs text-[#4A433D] mt-0.5">Note: {a.delivery_instructions}</p>
              )}
            </div>

            <div className="flex flex-wrap gap-2">
              {a.status === 'ASSIGNED' && (
                <>
                  <Button
                    size="sm"
                    onClick={async () => {
                      await deliveryApi.respondAssignment(a.id, true)
                      loadData()
                    }}
                  >
                    Accept
                  </Button>
                  <Button
                    size="sm"
                    variant="danger"
                    onClick={async () => {
                      await deliveryApi.respondAssignment(a.id, false, 'Busy')
                      loadData()
                    }}
                  >
                    Reject
                  </Button>
                </>
              )}
              {a.status === 'ACCEPTED' && (
                <Button
                  size="sm"
                  onClick={async () => {
                    await deliveryApi.confirmPickup(a.id)
                    loadData()
                  }}
                >
                  Confirm Pickup
                </Button>
              )}
              {a.status === 'PICKED_UP' && (
                <Button
                  size="sm"
                  onClick={async () => {
                    await deliveryApi.outForDelivery(a.id)
                    loadData()
                  }}
                >
                  Out for Delivery
                </Button>
              )}
              {['PICKED_UP', 'OUT_FOR_DELIVERY'].includes(a.status) && (
                <>
                  <Button size="sm" variant="outline" onClick={() => handlePublishLocation(a.order, true)}>
                    <Navigation className="w-3.5 h-3.5" /> Dev Location
                  </Button>
                  <Button
                    size="sm"
                    variant="secondary"
                    onClick={async () => {
                      await deliveryApi.completeDelivery(a.id)
                      loadData()
                    }}
                  >
                    Complete Delivery
                  </Button>
                </>
              )}
            </div>
          </Card>
        ))}
      </div>

      {!isManager && earnings.length > 0 && (
        <Card className="p-5">
          <h2 className="font-semibold text-base mb-3">
            Earnings History (Total: ₹{profile?.total_earnings || '0.00'})
          </h2>
          <div className="divide-y divide-[#F3EFEA] text-sm">
            {earnings.map((e) => (
              <div key={e.id} className="py-2 flex justify-between">
                <span>Order #{e.order_number}</span>
                <span className="font-semibold text-[#1E6B3A]">+₹{e.total_earning}</span>
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  )
}
