import React, { useEffect, useState } from 'react'
import { authApi, customerApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { useAppDispatch, useAuth } from '../../hooks/useAuth'
import { fetchMe } from '../../store/authSlice'
import { addToast } from '../../store/uiSlice'
import type { CustomerAddress } from '../../types'
import { Badge } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

export const ProfileAddressesPage: React.FC = () => {
  const { user } = useAuth()
  const dispatch = useAppDispatch()
  const [fullName, setFullName] = useState(user?.full_name || '')
  const [phone, setPhone] = useState(user?.phone || '')
  const [addresses, setAddresses] = useState<CustomerAddress[]>([])
  const [street, setStreet] = useState('')
  const [city, setCity] = useState('Bengaluru')
  const [stateVal, setStateVal] = useState('Karnataka')
  const [postal, setPostal] = useState('560038')

  const loadAddresses = () => {
    customerApi.getAddresses().then((res) => setAddresses(res.data.results || []))
  }

  useEffect(() => {
    if (user) {
      setFullName(user.full_name)
      setPhone(user.phone || '')
    }
    loadAddresses()
  }, [user])

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await authApi.updateProfile({ full_name: fullName, phone: phone || null })
      await dispatch(fetchMe())
      dispatch(addToast({ type: 'success', message: 'Profile updated' }))
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  const handleAddAddress = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await customerApi.createAddress({
        label: 'HOME',
        street_address: street,
        city,
        state: stateVal,
        postal_code: postal,
      })
      setStreet('')
      loadAddresses()
      dispatch(addToast({ type: 'success', message: 'Address added' }))
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
      <Card className="p-5 space-y-4">
        <h1 className="text-lg font-bold">Profile Settings</h1>
        <form onSubmit={handleSaveProfile} className="space-y-3">
          <div>
            <label className="block text-xs font-medium mb-1">Full Name</label>
            <input
              type="text"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Phone</label>
            <input
              type="text"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
            />
          </div>
          <Button type="submit">Save Profile</Button>
        </form>
      </Card>

      <Card className="p-5 space-y-4">
        <h2 className="text-lg font-bold">Saved Addresses</h2>
        <form onSubmit={handleAddAddress} className="grid grid-cols-2 gap-2">
          <input
            type="text"
            required
            value={street}
            onChange={(e) => setStreet(e.target.value)}
            placeholder="Street address"
            className="col-span-2 px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />
          <input
            type="text"
            required
            value={city}
            onChange={(e) => setCity(e.target.value)}
            placeholder="City"
            className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />
          <input
            type="text"
            required
            value={postal}
            onChange={(e) => setPostal(e.target.value)}
            placeholder="Postal code"
            className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />
          <Button type="submit" size="sm" className="col-span-2">
            Add Delivery Address
          </Button>
        </form>

        <div className="space-y-2 pt-2">
          {addresses.map((a) => (
            <div key={a.id} className="p-3 rounded-lg border border-[#E8E1D9] flex items-center justify-between">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-bold">{a.label}</span>
                  {a.is_default && <Badge tone="brand">Default</Badge>}
                </div>
                <p className="text-sm mt-0.5">{a.street_address}</p>
                <p className="text-xs text-[#6B625B]">{a.city}, {a.postal_code}</p>
              </div>
              {!a.is_default && (
                <Button
                  size="sm"
                  variant="outline"
                  onClick={async () => {
                    await customerApi.setDefaultAddress(a.id)
                    loadAddresses()
                  }}
                >
                  Set Default
                </Button>
              )}
            </div>
          ))}
        </div>
      </Card>
    </div>
  )
}
