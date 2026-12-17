import React, { useEffect, useState } from 'react'
import { marketingApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { useAppDispatch } from '../../hooks/useAuth'
import { addToast } from '../../store/uiSlice'
import type { Coupon } from '../../types'
import { Badge } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

export const MarketingDashboardPage: React.FC = () => {
  const [coupons, setCoupons] = useState<Coupon[]>([])
  const [code, setCode] = useState('')
  const [discountType, setDiscountType] = useState<'PERCENTAGE' | 'FIXED'>('PERCENTAGE')
  const [discountValue, setDiscountValue] = useState('20')
  const [minOrder, setMinOrder] = useState('199')
  const dispatch = useAppDispatch()

  const loadCoupons = () => {
    marketingApi.listCoupons().then((res) => setCoupons(res.data.results || []))
  }

  useEffect(() => {
    loadCoupons()
  }, [])

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    const now = new Date()
    const nextMonth = new Date(now.getTime() + 30 * 86400 * 1000)
    try {
      await marketingApi.createCoupon({
        code,
        discount_type: discountType,
        discount_value: discountValue,
        min_order_value: minOrder,
        valid_from: now.toISOString(),
        valid_until: nextMonth.toISOString(),
      })
      setCode('')
      loadCoupons()
      dispatch(addToast({ type: 'success', message: 'Coupon created' }))
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Coupons & Promotional Campaigns</h1>
      <Card className="p-5">
        <form onSubmit={handleCreate} className="grid grid-cols-1 sm:grid-cols-5 gap-3">
          <input
            type="text"
            required
            value={code}
            onChange={(e) => setCode(e.target.value.toUpperCase())}
            placeholder="Code (e.g. SAVE25)"
            className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />
          <select
            value={discountType}
            onChange={(e) => setDiscountType(e.target.value as any)}
            className="px-3 py-2 rounded-lg border border-[#DDD5CC] bg-white text-sm"
          >
            <option value="PERCENTAGE">Percentage (%)</option>
            <option value="FIXED">Fixed Amount (₹)</option>
          </select>
          <input
            type="number"
            required
            value={discountValue}
            onChange={(e) => setDiscountValue(e.target.value)}
            placeholder="Value"
            className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />
          <input
            type="number"
            required
            value={minOrder}
            onChange={(e) => setMinOrder(e.target.value)}
            placeholder="Min order ₹"
            className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />
          <Button type="submit">Create Coupon</Button>
        </form>
      </Card>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {coupons.map((c) => (
          <Card key={c.id} className="p-4 space-y-2">
            <div className="flex items-center justify-between">
              <span className="font-bold text-base text-[#C84B31]">{c.code}</span>
              <Badge tone={c.is_active ? 'success' : 'neutral'}>{c.is_active ? 'Active' : 'Inactive'}</Badge>
            </div>
            <p className="text-xs text-[#6B625B]">{c.description || `${c.discount_value} ${c.discount_type}`}</p>
            <p className="text-xs text-[#4A433D]">
              Min order ₹{c.min_order_value} · Used {c.used_count}/{c.usage_limit}
            </p>
          </Card>
        ))}
      </div>
    </div>
  )
}
