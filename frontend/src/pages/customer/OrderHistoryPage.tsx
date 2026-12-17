import React, { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { RefreshCw, XCircle, Star, MessageSquareWarning, RotateCcw, MapPin } from 'lucide-react'
import { orderApi, paymentApi, supportApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { useAppDispatch } from '../../hooks/useAuth'
import { fetchCart } from '../../store/cartSlice'
import { addToast } from '../../store/uiSlice'
import type { Order } from '../../types'
import { Badge, statusTone } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card, EmptyState, LoadingSpinner } from '../../components/common/Card'
import { Modal } from '../../components/common/Modal'

export const OrderHistoryPage: React.FC = () => {
  const [orders, setOrders] = useState<Order[]>([])
  const [loading, setLoading] = useState(true)
  const [refundOrder, setRefundOrder] = useState<Order | null>(null)
  const [refundReason, setRefundReason] = useState('')
  const [reviewOrder, setReviewOrder] = useState<Order | null>(null)
  const [rating, setRating] = useState(5)
  const [reviewComment, setReviewComment] = useState('')
  const [complaintOrder, setComplaintOrder] = useState<Order | null>(null)
  const [complaintCat, setComplaintCat] = useState('MISSING_ITEM')
  const [complaintDesc, setComplaintDesc] = useState('')

  const dispatch = useAppDispatch()
  const navigate = useNavigate()

  const loadOrders = async () => {
    setLoading(true)
    try {
      const res = await orderApi.list()
      setOrders(res.data.results || [])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadOrders()
  }, [])

  const handleCancel = async (order: Order) => {
    try {
      await orderApi.cancel(order.id, 'Cancelled by customer')
      dispatch(addToast({ type: 'success', message: `Order ${order.order_number} cancelled` }))
      loadOrders()
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  const handleReorder = async (order: Order) => {
    try {
      await orderApi.reorder(order.id)
      await dispatch(fetchCart())
      dispatch(addToast({ type: 'success', message: 'Items added to cart' }))
      navigate('/cart')
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  const handleSubmitRefund = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!refundOrder) return
    try {
      await paymentApi.requestRefund(refundOrder.id, refundReason)
      dispatch(addToast({ type: 'success', message: 'Refund request submitted' }))
      setRefundOrder(null)
      setRefundReason('')
      loadOrders()
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  const handleSubmitReview = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!reviewOrder) return
    try {
      await supportApi.createReview({ order: reviewOrder.id, rating, comment: reviewComment })
      dispatch(addToast({ type: 'success', message: 'Thank you for your review!' }))
      setReviewOrder(null)
      setReviewComment('')
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  const handleSubmitComplaint = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!complaintOrder) return
    try {
      await supportApi.createComplaint({
        order: complaintOrder.id,
        category: complaintCat,
        description: complaintDesc,
      })
      dispatch(addToast({ type: 'success', message: 'Complaint submitted to support team' }))
      setComplaintOrder(null)
      setComplaintDesc('')
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  if (loading) return <LoadingSpinner label="Loading your orders..." />
  if (orders.length === 0) {
    return (
      <EmptyState
        title="No orders yet"
        description="Once you place an order, you can track and manage it here."
        action={<Button onClick={() => navigate('/')}>Explore Restaurants</Button>}
      />
    )
  }

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-bold">My Orders</h1>
      {orders.map((o) => (
        <Card key={o.id} className="p-5 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#F3EFEA] pb-3">
            <div>
              <p className="font-semibold text-base">{o.restaurant_name}</p>
              <p className="text-xs text-[#6B625B]">
                Order #{o.order_number} · {new Date(o.created_at).toLocaleString()}
              </p>
            </div>
            <div className="flex items-center gap-2">
              <Badge tone={statusTone(o.status)}>{o.status.replace(/_/g, ' ')}</Badge>
              <span className="font-bold text-sm">₹{o.grand_total}</span>
            </div>
          </div>

          <div className="text-xs text-[#4A433D] space-y-1">
            {o.items.map((item) => (
              <div key={item.id} className="flex justify-between">
                <span>
                  {item.quantity} × {item.food_item_name}
                </span>
                <span>₹{item.line_total}</span>
              </div>
            ))}
          </div>

          <div className="flex flex-wrap gap-2 pt-2">
            <Link to={`/orders/${o.id}/track`}>
              <Button size="sm" variant="outline">
                <MapPin className="w-3.5 h-3.5" /> Track
              </Button>
            </Link>
            <Button size="sm" variant="outline" onClick={() => handleReorder(o)}>
              <RefreshCw className="w-3.5 h-3.5" /> Reorder
            </Button>
            {['PENDING_PAYMENT', 'PLACED', 'CONFIRMED', 'ACCEPTED'].includes(o.status) && (
              <Button size="sm" variant="danger" onClick={() => handleCancel(o)}>
                <XCircle className="w-3.5 h-3.5" /> Cancel
              </Button>
            )}
            {['DELIVERED', 'CANCELLED', 'REJECTED'].includes(o.status) && (
              <Button size="sm" variant="outline" onClick={() => setRefundOrder(o)}>
                <RotateCcw className="w-3.5 h-3.5" /> Request Refund
              </Button>
            )}
            {o.status === 'DELIVERED' && (
              <Button size="sm" variant="outline" onClick={() => setReviewOrder(o)}>
                <Star className="w-3.5 h-3.5" /> Rate & Review
              </Button>
            )}
            <Button size="sm" variant="ghost" onClick={() => setComplaintOrder(o)}>
              <MessageSquareWarning className="w-3.5 h-3.5" /> Report Issue
            </Button>
          </div>
        </Card>
      ))}

      <Modal open={Boolean(refundOrder)} title="Request Refund" onClose={() => setRefundOrder(null)}>
        <form onSubmit={handleSubmitRefund} className="space-y-4">
          <textarea
            required
            rows={3}
            value={refundReason}
            onChange={(e) => setRefundReason(e.target.value)}
            placeholder="Describe why you are requesting a refund..."
            className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />
          <Button type="submit" className="w-full">Submit Refund Request</Button>
        </form>
      </Modal>

      <Modal open={Boolean(reviewOrder)} title="Rate Your Order" onClose={() => setReviewOrder(null)}>
        <form onSubmit={handleSubmitReview} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-1">Rating (1-5)</label>
            <select
              value={rating}
              onChange={(e) => setRating(Number(e.target.value))}
              className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] bg-white text-sm"
            >
              {[5, 4, 3, 2, 1].map((n) => (
                <option key={n} value={n}>{n} Stars</option>
              ))}
            </select>
          </div>
          <textarea
            rows={3}
            value={reviewComment}
            onChange={(e) => setReviewComment(e.target.value)}
            placeholder="Share your experience..."
            className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />
          <Button type="submit" className="w-full">Post Review</Button>
        </form>
      </Modal>

      <Modal open={Boolean(complaintOrder)} title="Report an Issue" onClose={() => setComplaintOrder(null)}>
        <form onSubmit={handleSubmitComplaint} className="space-y-4">
          <select
            value={complaintCat}
            onChange={(e) => setComplaintCat(e.target.value)}
            className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] bg-white text-sm"
          >
            <option value="MISSING_ITEM">Missing Food Item</option>
            <option value="INCORRECT_ORDER">Incorrect Order</option>
            <option value="LATE_DELIVERY">Late Delivery</option>
            <option value="PAYMENT_ISSUE">Payment Issue</option>
            <option value="QUALITY">Food Quality</option>
            <option value="OTHER">Other</option>
          </select>
          <textarea
            required
            rows={3}
            value={complaintDesc}
            onChange={(e) => setComplaintDesc(e.target.value)}
            placeholder="Describe the issue in detail..."
            className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />
          <Button type="submit" className="w-full">Submit Complaint</Button>
        </form>
      </Modal>
    </div>
  )
}
