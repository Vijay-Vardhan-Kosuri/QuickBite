import React, { useEffect, useState } from 'react'
import { supportApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { useAppDispatch } from '../../hooks/useAuth'
import { addToast } from '../../store/uiSlice'
import type { SupportTicket } from '../../types'
import { Badge, statusTone } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

export const SupportPage: React.FC = () => {
  const [tickets, setTickets] = useState<SupportTicket[]>([])
  const [subject, setSubject] = useState('')
  const [description, setDescription] = useState('')
  const dispatch = useAppDispatch()

  const loadTickets = () => {
    supportApi.listTickets().then((res) => setTickets(res.data.results || []))
  }

  useEffect(() => {
    loadTickets()
  }, [])

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await supportApi.createTicket({ subject, description })
      setSubject('')
      setDescription('')
      loadTickets()
      dispatch(addToast({ type: 'success', message: 'Support ticket created' }))
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <Card className="p-5 h-fit">
        <h1 className="text-lg font-bold mb-3">Create Support Ticket</h1>
        <form onSubmit={handleCreate} className="space-y-3">
          <input
            type="text"
            required
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            placeholder="Subject"
            className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />
          <textarea
            required
            rows={4}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="How can we help?"
            className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />
          <Button type="submit" className="w-full">Submit Ticket</Button>
        </form>
      </Card>

      <div className="lg:col-span-2 space-y-3">
        <h2 className="text-lg font-bold">My Support Tickets</h2>
        {tickets.map((t) => (
          <Card key={t.id} className="p-4 space-y-2">
            <div className="flex items-center justify-between">
              <span className="font-semibold text-sm">{t.subject}</span>
              <Badge tone={statusTone(t.status)}>{t.status}</Badge>
            </div>
            <p className="text-xs text-[#6B625B]">#{t.ticket_number}</p>
            <p className="text-sm text-[#4A433D]">{t.description}</p>
            {t.resolution_summary && (
              <p className="text-xs bg-[#E6F4EA] text-[#1E6B3A] p-2.5 rounded-lg">
                Resolution: {t.resolution_summary}
              </p>
            )}
          </Card>
        ))}
      </div>
    </div>
  )
}
