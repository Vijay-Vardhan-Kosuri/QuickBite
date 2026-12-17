import React, { useEffect, useState } from 'react'
import { supportApi } from '../../api/endpoints'
import { useAppDispatch } from '../../hooks/useAuth'
import { addToast } from '../../store/uiSlice'
import type { SupportTicket } from '../../types'
import { Badge, statusTone } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

export const SupportDashboardPage: React.FC = () => {
  const [tickets, setTickets] = useState<SupportTicket[]>([])
  const [complaints, setComplaints] = useState<any[]>([])
  const dispatch = useAppDispatch()

  const loadAll = async () => {
    const [tRes, cRes] = await Promise.all([supportApi.listTickets(), supportApi.listComplaints()])
    setTickets(tRes.data.results || [])
    setComplaints(cRes.data.results || [])
  }

  useEffect(() => {
    loadAll()
  }, [])

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Customer Support & Complaints</h1>

      <Card className="p-5 space-y-3">
        <h2 className="font-semibold text-base">Support Tickets</h2>
        {tickets.map((t) => (
          <div key={t.id} className="p-4 rounded-lg border border-[#E8E1D9] space-y-2">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <span className="font-semibold text-sm">{t.subject}</span>
                <p className="text-xs text-[#6B625B]">#{t.ticket_number} · {t.customer_email}</p>
              </div>
              <div className="flex gap-2">
                <Badge tone={statusTone(t.priority)}>{t.priority}</Badge>
                <Badge tone={statusTone(t.status)}>{t.status}</Badge>
              </div>
            </div>
            <p className="text-sm text-[#4A433D]">{t.description}</p>
            <div className="flex flex-wrap gap-2 pt-1">
              {t.status === 'OPEN' && (
                <Button
                  size="sm"
                  variant="outline"
                  onClick={async () => {
                    await supportApi.assignTicket(t.id)
                    loadAll()
                  }}
                >
                  Assign to Me
                </Button>
              )}
              {['OPEN', 'IN_PROGRESS'].includes(t.status) && (
                <>
                  <Button
                    size="sm"
                    onClick={async () => {
                      await supportApi.resolveTicket(t.id, 'Issue investigated and resolved.')
                      dispatch(addToast({ type: 'success', message: 'Ticket resolved' }))
                      loadAll()
                    }}
                  >
                    Resolve
                  </Button>
                  <Button
                    size="sm"
                    variant="danger"
                    onClick={async () => {
                      await supportApi.escalateTicket(t.id)
                      loadAll()
                    }}
                  >
                    Escalate
                  </Button>
                </>
              )}
            </div>
          </div>
        ))}
      </Card>

      <Card className="p-5 space-y-3">
        <h2 className="font-semibold text-base">Order Complaints</h2>
        {complaints.map((c) => (
          <div key={c.id} className="p-3 rounded-lg border border-[#E8E1D9] flex items-center justify-between">
            <div>
              <p className="font-semibold text-sm">
                Order #{c.order_number} · {c.category.replace(/_/g, ' ')}
              </p>
              <p className="text-xs text-[#6B625B]">{c.customer_email} — {c.description}</p>
            </div>
            <div className="flex items-center gap-2">
              <Badge tone={statusTone(c.status)}>{c.status}</Badge>
              {c.status !== 'RESOLVED' && (
                <Button
                  size="sm"
                  onClick={async () => {
                    await supportApi.updateComplaintStatus(c.id, 'RESOLVED', 'Resolved with customer.')
                    loadAll()
                  }}
                >
                  Mark Resolved
                </Button>
              )}
            </div>
          </div>
        ))}
      </Card>
    </div>
  )
}
