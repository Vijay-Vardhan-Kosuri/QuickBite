import React, { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import { Download } from 'lucide-react'
import { adminApi, restaurantApi } from '../../api/endpoints'
import { useAuth } from '../../hooks/useAuth'
import type { Restaurant } from '../../types'
import { Badge, statusTone } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

export const AdminDashboardPage: React.FC = () => {
  const { user, hasPermission } = useAuth()
  const [platformStats, setPlatformStats] = useState<any>(null)
  const [restaurants, setRestaurants] = useState<Restaurant[]>([])

  const loadAll = async () => {
    if (hasPermission('report.read')) {
      adminApi.platformAnalytics().then((res) => setPlatformStats(res.data.data)).catch(() => {})
    }
    restaurantApi.list().then((res) => setRestaurants(res.data.results || [])).catch(() => {})
  }

  useEffect(() => {
    loadAll()
  }, [])

  const handleExportCsv = () => {
    const token = localStorage.getItem('qb_access_token')
    const base = import.meta.env.VITE_API_BASE_URL || '/api/v1'
    fetch(`${base}/reports/orders/export/`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    })
      .then((res) => res.blob())
      .then((blob) => {
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = 'quickbite_orders_report.csv'
        a.click()
      })
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Welcome, {user?.full_name}</h1>
          <p className="text-sm text-[#6B625B]">
            Role: {user?.roles?.map((r) => r.name).join(', ') || 'Platform User'}
          </p>
        </div>
        {hasPermission('report.read') && (
          <Button variant="outline" size="sm" onClick={handleExportCsv}>
            <Download className="w-4 h-4" /> Export Orders CSV
          </Button>
        )}
      </div>

      {platformStats && (
        <>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <Card className="p-4">
              <p className="text-xs text-[#6B625B]">Gross Order Value</p>
              <p className="text-2xl font-bold mt-1">₹{platformStats.gross_order_value}</p>
            </Card>
            <Card className="p-4">
              <p className="text-xs text-[#6B625B]">Platform Commission</p>
              <p className="text-2xl font-bold mt-1">₹{platformStats.platform_commission}</p>
            </Card>
            <Card className="p-4">
              <p className="text-xs text-[#6B625B]">Total / Completed Orders</p>
              <p className="text-2xl font-bold mt-1">
                {platformStats.total_orders} / {platformStats.completed_orders}
              </p>
            </Card>
            <Card className="p-4">
              <p className="text-xs text-[#6B625B]">Active Restaurants</p>
              <p className="text-2xl font-bold mt-1">{platformStats.active_restaurants}</p>
            </Card>
          </div>

          {platformStats.daily_trend?.length > 0 && (
            <Card className="p-5">
              <h2 className="font-semibold text-base mb-4">Order Volume Trend</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={platformStats.daily_trend}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E8E1D9" />
                    <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip />
                    <Bar dataKey="orders" fill="#C84B31" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </Card>
          )}
        </>
      )}

      {hasPermission('restaurant.verify') && (
        <Card className="p-5 space-y-3">
          <h2 className="font-semibold text-base">Restaurant Onboarding & Verification</h2>
          {restaurants.map((r) => (
            <div key={r.id} className="p-3 rounded-lg border border-[#E8E1D9] flex items-center justify-between">
              <div>
                <p className="font-semibold text-sm">{r.name}</p>
                <p className="text-xs text-[#6B625B]">{r.cuisine_type} · Owner: {r.owner_email}</p>
              </div>
              <div className="flex items-center gap-2">
                <Badge tone={statusTone(r.verification_status)}>{r.verification_status}</Badge>
                {r.verification_status !== 'VERIFIED' && (
                  <Button
                    size="sm"
                    onClick={async () => {
                      await restaurantApi.verify(r.id, 'VERIFIED', 'Verified by admin')
                      loadAll()
                    }}
                  >
                    Verify
                  </Button>
                )}
              </div>
            </div>
          ))}
        </Card>
      )}
    </div>
  )
}
