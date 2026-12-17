import React, { useEffect, useState } from 'react'
import { adminApi, restaurantApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { useAppDispatch } from '../../hooks/useAuth'
import { addToast } from '../../store/uiSlice'
import type { Restaurant, RestaurantBranch } from '../../types'
import { Badge, statusTone } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card, LoadingSpinner } from '../../components/common/Card'

export const RestaurantDashboardPage: React.FC = () => {
  const [restaurants, setRestaurants] = useState<Restaurant[]>([])
  const [branches, setBranches] = useState<RestaurantBranch[]>([])
  const [employees, setEmployees] = useState<any[]>([])
  const [analytics, setAnalytics] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  const [empEmail, setEmpEmail] = useState('')
  const [empName, setEmpName] = useState('')
  const [empRole, setEmpRole] = useState('kitchen_staff')
  const [branchName, setBranchName] = useState('')
  const [branchCode, setBranchCode] = useState('')
  const [branchStreet, setBranchStreet] = useState('')
  const dispatch = useAppDispatch()

  const loadData = async () => {
    setLoading(true)
    try {
      const rRes = await restaurantApi.list()
      const list = (rRes.data.results || []) as Restaurant[]
      setRestaurants(list)
      if (list[0]) {
        const [bRes, eRes, aRes] = await Promise.all([
          restaurantApi.listBranches({ restaurant: list[0].id }),
          restaurantApi.getEmployees(list[0].id).catch(() => ({ data: { data: [] } })),
          adminApi.restaurantAnalytics(list[0].id).catch(() => ({ data: { data: null } })),
        ])
        setBranches(bRes.data.results || [])
        setEmployees(eRes.data.data || [])
        setAnalytics(aRes.data.data)
      }
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  if (loading) return <LoadingSpinner label="Loading restaurant workspace..." />

  const primary = restaurants[0]
  if (!primary) return <Card className="p-6">No restaurant found for your account.</Card>

  const handleAddEmployee = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await restaurantApi.addEmployee(primary.id, { email: empEmail, full_name: empName, role_slug: empRole })
      setEmpEmail('')
      setEmpName('')
      loadData()
      dispatch(addToast({ type: 'success', message: 'Staff member added' }))
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  const handleAddBranch = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await restaurantApi.createBranch({
        restaurant: primary.id,
        name: branchName,
        code: branchCode,
        phone: primary.phone,
        street_address: branchStreet,
        city: 'Bengaluru',
        state: 'Karnataka',
        postal_code: '560038',
      })
      setBranchName('')
      setBranchCode('')
      setBranchStreet('')
      loadData()
      dispatch(addToast({ type: 'success', message: 'Branch created' }))
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">{primary.name}</h1>
          <p className="text-sm text-[#6B625B]">{primary.cuisine_type} · Commission {primary.commission_rate}%</p>
        </div>
        <div className="flex items-center gap-3">
          <Badge tone={statusTone(primary.verification_status)}>{primary.verification_status}</Badge>
          <Button
            variant={primary.is_accepting_orders ? 'outline' : 'primary'}
            onClick={async () => {
              await restaurantApi.toggleOrders(primary.id)
              loadData()
            }}
          >
            {primary.is_accepting_orders ? 'Pause Orders' : 'Resume Orders'}
          </Button>
        </div>
      </div>

      {analytics && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <Card className="p-4">
            <p className="text-xs text-[#6B625B]">Total Orders</p>
            <p className="text-2xl font-bold mt-1">{analytics.total_orders}</p>
          </Card>
          <Card className="p-4">
            <p className="text-xs text-[#6B625B]">Revenue</p>
            <p className="text-2xl font-bold mt-1">₹{analytics.revenue}</p>
          </Card>
          <Card className="p-4">
            <p className="text-xs text-[#6B625B]">Avg Order Value</p>
            <p className="text-2xl font-bold mt-1">₹{analytics.average_order_value}</p>
          </Card>
          <Card className="p-4">
            <p className="text-xs text-[#6B625B]">Avg Prep Time</p>
            <p className="text-2xl font-bold mt-1">{analytics.avg_prep_time_minutes} min</p>
          </Card>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="p-5 space-y-4">
          <h2 className="font-semibold text-base">Branches</h2>
          <form onSubmit={handleAddBranch} className="grid grid-cols-2 gap-2">
            <input
              type="text"
              required
              value={branchName}
              onChange={(e) => setBranchName(e.target.value)}
              placeholder="Branch name"
              className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
            />
            <input
              type="text"
              required
              value={branchCode}
              onChange={(e) => setBranchCode(e.target.value)}
              placeholder="Code (e.g. BLR-2)"
              className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
            />
            <input
              type="text"
              required
              value={branchStreet}
              onChange={(e) => setBranchStreet(e.target.value)}
              placeholder="Street address"
              className="col-span-2 px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
            />
            <Button type="submit" size="sm" className="col-span-2">Add Branch</Button>
          </form>

          <div className="space-y-2">
            {branches.map((b) => (
              <div key={b.id} className="p-3 rounded-lg border border-[#E8E1D9] flex items-center justify-between">
                <div>
                  <p className="font-medium text-sm">{b.name} ({b.code})</p>
                  <p className="text-xs text-[#6B625B]">{b.street_address}, {b.city}</p>
                </div>
                <Button
                  size="sm"
                  variant="outline"
                  onClick={async () => {
                    await restaurantApi.toggleBranchClosure(b.id, 'Temporary maintenance')
                    loadData()
                  }}
                >
                  {b.is_temporarily_closed ? 'Reopen' : 'Temp Close'}
                </Button>
              </div>
            ))}
          </div>
        </Card>

        <Card className="p-5 space-y-4">
          <h2 className="font-semibold text-base">Restaurant & Kitchen Staff</h2>
          <form onSubmit={handleAddEmployee} className="grid grid-cols-1 sm:grid-cols-3 gap-2">
            <input
              type="text"
              required
              value={empName}
              onChange={(e) => setEmpName(e.target.value)}
              placeholder="Full name"
              className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
            />
            <input
              type="email"
              required
              value={empEmail}
              onChange={(e) => setEmpEmail(e.target.value)}
              placeholder="Staff email"
              className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
            />
            <select
              value={empRole}
              onChange={(e) => setEmpRole(e.target.value)}
              className="px-3 py-2 rounded-lg border border-[#DDD5CC] bg-white text-sm"
            >
              <option value="restaurant_manager">Restaurant Manager</option>
              <option value="restaurant_staff">Restaurant Staff</option>
              <option value="kitchen_manager">Kitchen Manager</option>
              <option value="kitchen_staff">Kitchen Staff</option>
              <option value="inventory_manager">Inventory Manager</option>
            </select>
            <Button type="submit" size="sm" className="sm:col-span-3">Add Staff Member</Button>
          </form>

          <div className="divide-y divide-[#F3EFEA]">
            {employees.map((emp) => (
              <div key={emp.id} className="py-2.5 flex items-center justify-between text-sm">
                <div>
                  <p className="font-medium">{emp.user_name}</p>
                  <p className="text-xs text-[#6B625B]">{emp.user_email}</p>
                </div>
                <Badge>{emp.role_slug.replace(/_/g, ' ')}</Badge>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  )
}
