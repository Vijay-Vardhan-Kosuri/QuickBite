import React, { useEffect, useState } from 'react'
import { adminApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { useAppDispatch } from '../../hooks/useAuth'
import { addToast } from '../../store/uiSlice'
import type { PermissionItem, RoleItem, User } from '../../types'
import { Badge, statusTone } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

export const RbacManagementPage: React.FC = () => {
  const [roles, setRoles] = useState<RoleItem[]>([])
  const [permissions, setPermissions] = useState<PermissionItem[]>([])
  const [users, setUsers] = useState<User[]>([])

  const [roleName, setRoleName] = useState('')
  const [roleSlug, setRoleSlug] = useState('')
  const [hierarchy, setHierarchy] = useState(50)

  const [assignUserId, setAssignUserId] = useState('')
  const [assignRoleId, setAssignRoleId] = useState('')
  const dispatch = useAppDispatch()

  const loadAll = async () => {
    const [rRes, pRes, uRes] = await Promise.all([
      adminApi.listRoles(),
      adminApi.listPermissions(),
      adminApi.listUsers(),
    ])
    const rList = rRes.data.results || []
    const uList = uRes.data.results || []
    setRoles(rList)
    setPermissions(pRes.data.results || [])
    setUsers(uList)
    if (rList[0] && !assignRoleId) setAssignRoleId(rList[0].id)
    if (uList[0] && !assignUserId) setAssignUserId(uList[0].id)
  }

  useEffect(() => {
    loadAll()
  }, [])

  const handleCreateRole = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await adminApi.createRole({
        name: roleName,
        slug: roleSlug,
        hierarchy_level: hierarchy,
        permissions: ['report.read'],
      })
      setRoleName('')
      setRoleSlug('')
      loadAll()
      dispatch(addToast({ type: 'success', message: 'Custom role created' }))
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  const handleAssignUserRole = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await adminApi.assignUserRole({ user_id: assignUserId, role_id: assignRoleId, reason: 'Assigned via RBAC console' })
      loadAll()
      dispatch(addToast({ type: 'success', message: 'Role assigned to user' }))
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">RBAC Roles, Permissions & Accounts</h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="p-5 space-y-3">
          <h2 className="font-semibold text-base">Create Custom Role</h2>
          <form onSubmit={handleCreateRole} className="grid grid-cols-1 sm:grid-cols-3 gap-2">
            <input
              type="text"
              required
              value={roleName}
              onChange={(e) => setRoleName(e.target.value)}
              placeholder="Role name"
              className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
            />
            <input
              type="text"
              required
              value={roleSlug}
              onChange={(e) => setRoleSlug(e.target.value)}
              placeholder="role_slug"
              className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
            />
            <input
              type="number"
              min={1}
              max={100}
              value={hierarchy}
              onChange={(e) => setHierarchy(Number(e.target.value))}
              className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
            />
            <Button type="submit" className="sm:col-span-3">Create Role</Button>
          </form>
        </Card>

        <Card className="p-5 space-y-3">
          <h2 className="font-semibold text-base">Assign Role to User</h2>
          <form onSubmit={handleAssignUserRole} className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            <select
              value={assignUserId}
              onChange={(e) => setAssignUserId(e.target.value)}
              className="px-3 py-2 rounded-lg border border-[#DDD5CC] bg-white text-sm"
            >
              {users.map((u) => (
                <option key={u.id} value={u.id}>{u.email}</option>
              ))}
            </select>
            <select
              value={assignRoleId}
              onChange={(e) => setAssignRoleId(e.target.value)}
              className="px-3 py-2 rounded-lg border border-[#DDD5CC] bg-white text-sm"
            >
              {roles.map((r) => (
                <option key={r.id} value={r.id}>{r.name} (Lvl {r.hierarchy_level})</option>
              ))}
            </select>
            <Button type="submit" className="sm:col-span-2">Assign Role</Button>
          </form>
        </Card>
      </div>

      <Card className="p-5 space-y-3">
        <h2 className="font-semibold text-base">Platform Roles ({roles.length}) · Permissions ({permissions.length})</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {roles.map((r) => (
            <div key={r.id} className="p-3 rounded-lg border border-[#E8E1D9]">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-sm">{r.name}</span>
                <Badge>Lvl {r.hierarchy_level}</Badge>
              </div>
              <p className="text-xs text-[#6B625B] mt-1">{r.permissions.length} permissions</p>
            </div>
          ))}
        </div>
      </Card>

      <Card className="p-5 space-y-3">
        <h2 className="font-semibold text-base">User Accounts</h2>
        <div className="divide-y divide-[#F3EFEA]">
          {users.map((u) => (
            <div key={u.id} className="py-2.5 flex flex-wrap items-center justify-between gap-2 text-sm">
              <div>
                <p className="font-medium">{u.full_name} ({u.email})</p>
                <p className="text-xs text-[#6B625B]">{u.roles.map((r) => r.name).join(', ') || 'No roles'}</p>
              </div>
              <div className="flex items-center gap-2">
                <Badge tone={statusTone(u.status)}>{u.status}</Badge>
                {!u.is_superuser && (
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={async () => {
                      const next = u.status === 'ACTIVE' ? 'SUSPENDED' : 'ACTIVE'
                      await adminApi.updateUserStatus(u.id, next, 'Admin toggle')
                      loadAll()
                    }}
                  >
                    {u.status === 'ACTIVE' ? 'Suspend' : 'Activate'}
                  </Button>
                )}
              </div>
            </div>
          ))}
        </div>
      </Card>
    </div>
  )
}
