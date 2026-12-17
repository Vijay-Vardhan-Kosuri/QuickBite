import React, { useEffect, useState } from 'react'
import { adminApi } from '../../api/endpoints'
import { Badge } from '../../components/common/Badge'
import { Card } from '../../components/common/Card'

export const AuditLogsPage: React.FC = () => {
  const [logs, setLogs] = useState<any[]>([])

  useEffect(() => {
    adminApi.listAuditLogs().then((res) => setLogs(res.data.results || []))
  }, [])

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Audit Logs</h1>
      <Card className="divide-y divide-[#F3EFEA]">
        {logs.map((l) => (
          <div key={l.id} className="p-4 flex flex-wrap items-center justify-between gap-2 text-sm">
            <div>
              <div className="flex items-center gap-2">
                <Badge tone="brand">{l.action}</Badge>
                <span className="font-medium">{l.resource_type}</span>
                <span className="text-xs text-[#6B625B]">{l.resource_id}</span>
              </div>
              <p className="text-xs text-[#6B625B] mt-1">{l.description}</p>
            </div>
            <div className="text-right text-xs text-[#6B625B]">
              <p>{l.actor_email || 'System'}</p>
              <p>{new Date(l.created_at).toLocaleString()}</p>
            </div>
          </div>
        ))}
      </Card>
    </div>
  )
}
