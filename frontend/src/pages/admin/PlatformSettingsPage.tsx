import React, { useEffect, useState } from 'react'
import { adminApi } from '../../api/endpoints'
import { useAppDispatch } from '../../hooks/useAuth'
import { addToast } from '../../store/uiSlice'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

export const PlatformSettingsPage: React.FC = () => {
  const [settings, setSettings] = useState<any[]>([])
  const [edits, setEdits] = useState<Record<string, string>>({})
  const dispatch = useAppDispatch()

  useEffect(() => {
    adminApi.listSettings().then((res) => {
      const list = res.data.results || []
      setSettings(list)
      const map: Record<string, string> = {}
      list.forEach((s: any) => {
        map[s.key] = s.value
      })
      setEdits(map)
    })
  }, [])

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Platform Settings</h1>
      <div className="space-y-3">
        {settings.map((s) => (
          <Card key={s.id} className="p-4 flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="font-semibold text-sm">{s.key}</p>
              <p className="text-xs text-[#6B625B]">{s.description}</p>
            </div>
            <div className="flex items-center gap-2">
              <input
                type="text"
                value={edits[s.key] ?? s.value}
                onChange={(e) => setEdits((prev) => ({ ...prev, [s.key]: e.target.value }))}
                className="px-3 py-1.5 rounded-lg border border-[#DDD5CC] text-sm"
              />
              <Button
                size="sm"
                onClick={async () => {
                  await adminApi.updateSetting(s.key, edits[s.key])
                  dispatch(addToast({ type: 'success', message: `Updated ${s.key}` }))
                }}
              >
                Save
              </Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  )
}
