import React, { useEffect, useState } from 'react'
import { adminApi, paymentApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { useAppDispatch } from '../../hooks/useAuth'
import { addToast } from '../../store/uiSlice'
import { Badge, statusTone } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

export const FinanceDashboardPage: React.FC = () => {
  const [analytics, setAnalytics] = useState<any>(null)
  const [refunds, setRefunds] = useState<any[]>([])
  const [settlements, setSettlements] = useState<any[]>([])
  const dispatch = useAppDispatch()

  const loadAll = async () => {
    const [aRes, rRes, sRes] = await Promise.all([
      adminApi.financeAnalytics().catch(() => ({ data: { data: null } })),
      paymentApi.listRefunds(),
      paymentApi.listSettlements(),
    ])
    setAnalytics(aRes.data.data)
    setRefunds(rRes.data.results || [])
    setSettlements(sRes.data.results || [])
  }

  useEffect(() => {
    loadAll()
  }, [])

  const handleProcessRefund = async (id: string, approve: boolean) => {
    try {
      await paymentApi.processRefund(id, approve, approve ? 'Approved by finance' : 'Declined by finance')
      dispatch(addToast({ type: 'success', message: approve ? 'Refund approved & processed' : 'Refund rejected' }))
      loadAll()
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Finance, Refunds & Settlements</h1>

      {analytics && (
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
          <Card className="p-4">
            <p className="text-xs text-[#6B625B]">Collected</p>
            <p className="text-xl font-bold mt-1">₹{analytics.payment_collection}</p>
          </Card>
          <Card className="p-4">
            <p className="text-xs text-[#6B625B]">Refunded</p>
            <p className="text-xl font-bold mt-1">₹{analytics.total_refunds}</p>
          </Card>
          <Card className="p-4">
            <p className="text-xs text-[#6B625B]">Commissions</p>
            <p className="text-xl font-bold mt-1">₹{analytics.platform_commissions}</p>
          </Card>
          <Card className="p-4">
            <p className="text-xs text-[#6B625B]">Paid Settlements</p>
            <p className="text-xl font-bold mt-1">₹{analytics.paid_settlements}</p>
          </Card>
          <Card className="p-4">
            <p className="text-xs text-[#6B625B]">Pending Settlements</p>
            <p className="text-xl font-bold mt-1">₹{analytics.pending_settlements}</p>
          </Card>
        </div>
      )}

      <Card className="p-5 space-y-3">
        <h2 className="font-semibold text-base">Refund Requests</h2>
        {refunds.length === 0 ? (
          <p className="text-sm text-[#6B625B]">No refund requests.</p>
        ) : (
          refunds.map((rf) => (
            <div key={rf.id} className="p-3 rounded-lg border border-[#E8E1D9] flex flex-wrap items-center justify-between gap-3">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-sm">Order #{rf.order_number}</span>
                  <Badge tone={statusTone(rf.status)}>{rf.status}</Badge>
                </div>
                <p className="text-xs text-[#6B625B] mt-0.5">
                  ₹{rf.amount} · {rf.requested_by_email} · {rf.reason}
                </p>
              </div>
              {rf.status === 'REQUESTED' && (
                <div className="flex gap-2">
                  <Button size="sm" onClick={() => handleProcessRefund(rf.id, true)}>Approve & Refund</Button>
                  <Button size="sm" variant="danger" onClick={() => handleProcessRefund(rf.id, false)}>Reject</Button>
                </div>
              )}
            </div>
          ))
        )}
      </Card>

      <Card className="p-5 space-y-3">
        <h2 className="font-semibold text-base">Restaurant Settlements</h2>
        {settlements.map((s) => (
          <div key={s.id} className="p-3 rounded-lg border border-[#E8E1D9] flex items-center justify-between">
            <div>
              <p className="font-semibold text-sm">{s.restaurant_name}</p>
              <p className="text-xs text-[#6B625B]">
                Net Payout: ₹{s.net_payout_amount} (Commission: ₹{s.commission_deducted})
              </p>
            </div>
            <div className="flex items-center gap-2">
              <Badge tone={statusTone(s.status)}>{s.status}</Badge>
              {s.status === 'PENDING' && (
                <Button
                  size="sm"
                  onClick={async () => {
                    await paymentApi.markSettlementPaid(s.id)
                    loadAll()
                  }}
                >
                  Mark Paid
                </Button>
              )}
            </div>
          </div>
        ))}
      </Card>
    </div>
  )
}
