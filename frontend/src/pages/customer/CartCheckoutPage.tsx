import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Trash2, Tag, MapPin, CreditCard } from 'lucide-react'
import { customerApi, orderApi, paymentApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { useAppDispatch, useAppSelector } from '../../hooks/useAuth'
import { applyCartCoupon, clearCart, fetchCart, removeCartCoupon, updateCartItemQty } from '../../store/cartSlice'
import { addToast } from '../../store/uiSlice'
import type { CustomerAddress } from '../../types'
import { Button } from '../../components/common/Button'
import { Card, EmptyState } from '../../components/common/Card'

export const CartCheckoutPage: React.FC = () => {
  const dispatch = useAppDispatch()
  const navigate = useNavigate()
  const summary = useAppSelector((s) => s.cart.summary)

  const [addresses, setAddresses] = useState<CustomerAddress[]>([])
  const [selectedAddressId, setSelectedAddressId] = useState('')
  const [couponCode, setCouponCode] = useState('')
  const [paymentMethod, setPaymentMethod] = useState<'UPI' | 'CREDIT_CARD' | 'DEBIT_CARD' | 'NET_BANKING' | 'COD' | 'WALLET'>('UPI')
  const [instructions, setInstructions] = useState('')
  const [placing, setPlacing] = useState(false)

  const [showNewAddress, setShowNewAddress] = useState(false)
  const [newStreet, setNewStreet] = useState('')
  const [newCity, setNewCity] = useState('Bengaluru')
  const [newState, setNewState] = useState('Karnataka')
  const [newPostal, setNewPostal] = useState('560038')

  useEffect(() => {
    dispatch(fetchCart())
    customerApi.getAddresses().then((res) => {
      const list = (res.data.results || []) as CustomerAddress[]
      setAddresses(list)
      const def = list.find((a) => a.is_default) || list[0]
      if (def) setSelectedAddressId(def.id)
    })
  }, [dispatch])

  const handleApplyCoupon = async () => {
    if (!couponCode.trim()) return
    const res = await dispatch(applyCartCoupon(couponCode.trim()))
    if (applyCartCoupon.fulfilled.match(res)) {
      dispatch(addToast({ type: 'success', message: 'Coupon applied!' }))
    } else {
      dispatch(addToast({ type: 'error', message: (res.payload as string) || 'Invalid coupon' }))
    }
  }

  const handleAddAddress = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      const res = await customerApi.createAddress({
        label: 'HOME',
        street_address: newStreet,
        city: newCity,
        state: newState,
        postal_code: newPostal,
        is_default: true,
      })
      const created = res.data.data as CustomerAddress
      setAddresses((prev) => [created, ...prev])
      setSelectedAddressId(created.id)
      setShowNewAddress(false)
      setNewStreet('')
      dispatch(addToast({ type: 'success', message: 'Delivery address saved' }))
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  const handleCheckout = async () => {
    if (!selectedAddressId) {
      dispatch(addToast({ type: 'error', message: 'Please select or add a delivery address.' }))
      return
    }
    setPlacing(true)
    try {
      const orderRes = await orderApi.checkout({
        address_id: selectedAddressId,
        payment_method: paymentMethod,
        delivery_instructions: instructions,
      })
      const order = orderRes.data.data
      if (paymentMethod !== 'COD') {
        const payRes = await paymentApi.initiate({
          order_id: order.id,
          payment_method: paymentMethod,
          idempotency_key: `chk-${order.id}-${Date.now()}`,
        })
        await paymentApi.verify(payRes.data.data.id, false)
      }
      dispatch(fetchCart())
      dispatch(addToast({ type: 'success', message: `Order ${order.order_number} placed!` }))
      navigate(`/orders/${order.id}/track`)
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    } finally {
      setPlacing(false)
    }
  }

  if (!summary || summary.items.length === 0) {
    return (
      <EmptyState
        title="Your cart is empty"
        description="Browse restaurants and add delicious dishes to get started."
        action={<Button onClick={() => navigate('/')}>Browse Restaurants</Button>}
      />
    )
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <div className="lg:col-span-2 space-y-4">
        <Card className="p-5">
          <div className="flex items-center justify-between pb-3 border-b border-[#E8E1D9]">
            <div>
              <h1 className="text-lg font-bold">{summary.restaurant?.name}</h1>
              <p className="text-xs text-[#6B625B]">{summary.item_count} item(s) in cart</p>
            </div>
            <Button variant="ghost" size="sm" onClick={() => dispatch(clearCart())}>
              <Trash2 className="w-4 h-4" /> Clear
            </Button>
          </div>

          <div className="divide-y divide-[#F3EFEA]">
            {summary.items.map((item) => (
              <div key={item.id} className="py-3.5 flex items-center justify-between gap-4">
                <div>
                  <p className="font-medium text-sm">{item.food_item_name}</p>
                  {item.selected_options.length > 0 && (
                    <p className="text-xs text-[#6B625B]">
                      {item.selected_options.map((o) => o.name).join(', ')}
                    </p>
                  )}
                  <p className="text-xs text-[#6B625B] mt-0.5">₹{item.unit_price} each</p>
                </div>
                <div className="flex items-center gap-3">
                  <div className="flex items-center border border-[#DDD5CC] rounded-lg">
                    <button
                      type="button"
                      onClick={() => dispatch(updateCartItemQty({ itemId: item.id, quantity: item.quantity - 1 }))}
                      className="px-2.5 py-1 text-sm hover:bg-[#F3EFEA]"
                    >
                      -
                    </button>
                    <span className="px-2.5 text-sm font-medium">{item.quantity}</span>
                    <button
                      type="button"
                      onClick={() => dispatch(updateCartItemQty({ itemId: item.id, quantity: item.quantity + 1 }))}
                      className="px-2.5 py-1 text-sm hover:bg-[#F3EFEA]"
                    >
                      +
                    </button>
                  </div>
                  <span className="font-semibold text-sm w-16 text-right">₹{item.line_total}</span>
                </div>
              </div>
            ))}
          </div>
        </Card>

        <Card className="p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="font-semibold text-base flex items-center gap-2">
              <MapPin className="w-4 h-4 text-[#C84B31]" /> Delivery Address
            </h2>
            <Button size="sm" variant="outline" onClick={() => setShowNewAddress((v) => !v)}>
              {showNewAddress ? 'Cancel' : '+ Add Address'}
            </Button>
          </div>

          {showNewAddress && (
            <form onSubmit={handleAddAddress} className="grid grid-cols-1 sm:grid-cols-2 gap-3 p-3 bg-[#FAF8F5] rounded-lg">
              <input
                type="text"
                required
                value={newStreet}
                onChange={(e) => setNewStreet(e.target.value)}
                placeholder="Street address"
                className="sm:col-span-2 px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm bg-white"
              />
              <input
                type="text"
                required
                value={newCity}
                onChange={(e) => setNewCity(e.target.value)}
                placeholder="City"
                className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm bg-white"
              />
              <input
                type="text"
                required
                value={newPostal}
                onChange={(e) => setNewPostal(e.target.value)}
                placeholder="Postal code"
                className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm bg-white"
              />
              <Button type="submit" size="sm" className="sm:col-span-2">
                Save Address
              </Button>
            </form>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {addresses.map((addr) => (
              <button
                key={addr.id}
                type="button"
                onClick={() => setSelectedAddressId(addr.id)}
                className={`text-left p-3 rounded-xl border transition-colors ${
                  selectedAddressId === addr.id
                    ? 'border-[#C84B31] bg-[#FDF3F0]'
                    : 'border-[#E8E1D9] hover:bg-[#FAF8F5]'
                }`}
              >
                <p className="text-xs font-bold text-[#C84B31]">{addr.label}</p>
                <p className="text-sm font-medium mt-0.5">{addr.street_address}</p>
                <p className="text-xs text-[#6B625B]">
                  {addr.city}, {addr.state} {addr.postal_code}
                </p>
              </button>
            ))}
          </div>
        </Card>
      </div>

      <div className="space-y-4">
        <Card className="p-5 space-y-4">
          <h2 className="font-semibold text-base">Bill Summary</h2>

          <div className="flex gap-2">
            <div className="relative flex-1">
              <Tag className="w-4 h-4 text-[#6B625B] absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={couponCode}
                onChange={(e) => setCouponCode(e.target.value)}
                placeholder="Coupon code (WELCOME50)"
                className="w-full pl-9 pr-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
              />
            </div>
            <Button size="sm" variant="outline" onClick={handleApplyCoupon}>
              Apply
            </Button>
          </div>

          {summary.coupon_code && (
            <div className="flex items-center justify-between text-xs bg-[#E6F4EA] text-[#1E6B3A] px-3 py-2 rounded-lg">
              <span>Coupon {summary.coupon_code} applied</span>
              <button type="button" onClick={() => dispatch(removeCartCoupon())} className="underline">
                Remove
              </button>
            </div>
          )}

          <div className="space-y-2 text-sm border-t border-[#E8E1D9] pt-3">
            <div className="flex justify-between">
              <span className="text-[#6B625B]">Item Subtotal</span>
              <span>₹{summary.subtotal}</span>
            </div>
            {Number(summary.discount_amount) > 0 && (
              <div className="flex justify-between text-[#1E6B3A]">
                <span>Coupon Discount</span>
                <span>-₹{summary.discount_amount}</span>
              </div>
            )}
            <div className="flex justify-between">
              <span className="text-[#6B625B]">Delivery Fee</span>
              <span>₹{summary.delivery_fee}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-[#6B625B]">Taxes (5% GST)</span>
              <span>₹{summary.tax_amount}</span>
            </div>
            <div className="flex justify-between font-bold text-base border-t border-[#E8E1D9] pt-2">
              <span>Grand Total</span>
              <span>₹{summary.grand_total}</span>
            </div>
          </div>

          <div className="space-y-2 pt-2">
            <label className="block text-xs font-semibold text-[#6B625B] flex items-center gap-1">
              <CreditCard className="w-3.5 h-3.5" /> Payment Method
            </label>
            <select
              value={paymentMethod}
              onChange={(e) => setPaymentMethod(e.target.value as any)}
              className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] bg-white text-sm"
            >
              <option value="UPI">UPI (Sandbox Instant)</option>
              <option value="CREDIT_CARD">Credit Card (Sandbox)</option>
              <option value="DEBIT_CARD">Debit Card (Sandbox)</option>
              <option value="NET_BANKING">Net Banking (Sandbox)</option>
              <option value="WALLET">QuickBite Wallet</option>
              <option value="COD">Cash on Delivery</option>
            </select>
          </div>

          <input
            type="text"
            value={instructions}
            onChange={(e) => setInstructions(e.target.value)}
            placeholder="Delivery instructions (optional)"
            className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />

          <Button loading={placing} onClick={handleCheckout} className="w-full" size="lg">
            Place Order · ₹{summary.grand_total}
          </Button>
        </Card>
      </div>
    </div>
  )
}
