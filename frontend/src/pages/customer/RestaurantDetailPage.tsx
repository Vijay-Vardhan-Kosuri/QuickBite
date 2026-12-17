import React, { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Star, Clock, Plus, Search, Heart } from 'lucide-react'
import { customerApi, menuApi, restaurantApi, supportApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { useAppDispatch, useAuth } from '../../hooks/useAuth'
import { addToCart } from '../../store/cartSlice'
import { addToast } from '../../store/uiSlice'
import type { FoodCategory, FoodItem, Restaurant } from '../../types'
import { Badge } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card, LoadingSpinner } from '../../components/common/Card'
import { Modal } from '../../components/common/Modal'

export const RestaurantDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const dispatch = useAppDispatch()
  const { isAuthenticated } = useAuth()

  const [restaurant, setRestaurant] = useState<Restaurant | null>(null)
  const [categories, setCategories] = useState<FoodCategory[]>([])
  const [items, setItems] = useState<FoodItem[]>([])
  const [reviews, setReviews] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [dietFilter, setDietFilter] = useState<string>('ALL')
  const [itemSearch, setItemSearch] = useState('')

  const [selectedItem, setSelectedItem] = useState<FoodItem | null>(null)
  const [selectedOptionIds, setSelectedOptionIds] = useState<string[]>([])
  const [quantity, setQuantity] = useState(1)
  const [instructions, setInstructions] = useState('')
  const [adding, setAdding] = useState(false)

  useEffect(() => {
    if (!id) return
    setLoading(true)
    Promise.all([
      restaurantApi.retrieve(id),
      menuApi.listCategories({ restaurant: id }),
      menuApi.listItems({ restaurant: id, page_size: 100 }),
      supportApi.listReviews({ restaurant: id }),
    ])
      .then(([rRes, cRes, iRes, revRes]) => {
        setRestaurant(rRes.data.data || rRes.data)
        setCategories(cRes.data.results || [])
        setItems(iRes.data.results || [])
        setReviews(revRes.data.results || [])
      })
      .finally(() => setLoading(false))
  }, [id])

  const openCustomization = (item: FoodItem) => {
    if (!isAuthenticated) {
      dispatch(addToast({ type: 'info', message: 'Please sign in to add items to your cart.' }))
      navigate('/login')
      return
    }
    setSelectedItem(item)
    setSelectedOptionIds([])
    setQuantity(1)
    setInstructions('')
  }

  const handleToggleOption = (groupType: 'SINGLE' | 'MULTIPLE', groupOptionIds: string[], optionId: string) => {
    if (groupType === 'SINGLE') {
      setSelectedOptionIds((prev) => [...prev.filter((id) => !groupOptionIds.includes(id)), optionId])
    } else {
      setSelectedOptionIds((prev) =>
        prev.includes(optionId) ? prev.filter((id) => id !== optionId) : [...prev, optionId]
      )
    }
  }

  const handleAddToCart = async () => {
    if (!selectedItem) return
    setAdding(true)
    try {
      const res = await dispatch(
        addToCart({
          food_item_id: selectedItem.id,
          quantity,
          selected_option_ids: selectedOptionIds,
          special_instructions: instructions,
          clear_if_different_restaurant: true,
        })
      )
      if (addToCart.fulfilled.match(res)) {
        dispatch(addToast({ type: 'success', message: `${selectedItem.name} added to cart` }))
        setSelectedItem(null)
      } else {
        dispatch(addToast({ type: 'error', message: (res.payload as string) || 'Could not add item' }))
      }
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    } finally {
      setAdding(false)
    }
  }

  if (loading) return <LoadingSpinner label="Loading menu..." />
  if (!restaurant) return <div className="py-12 text-center">Restaurant not found.</div>

  const filteredItems = items.filter((item) => {
    if (dietFilter !== 'ALL' && item.dietary_type !== dietFilter) return false
    if (itemSearch.trim() && !item.name.toLowerCase().includes(itemSearch.toLowerCase())) return false
    return true
  })

  return (
    <div className="space-y-6">
      <Card className="p-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2.5">
              <h1 className="text-2xl font-bold text-[#1E1B18]">{restaurant.name}</h1>
              <Badge tone="success">
                <Star className="w-3 h-3 mr-1 fill-current" /> {Number(restaurant.average_rating).toFixed(1)} ({restaurant.total_reviews})
              </Badge>
            </div>
            <p className="text-sm text-[#6B625B] mt-1">{restaurant.cuisine_type} · {restaurant.price_tier}</p>
            <p className="text-sm text-[#4A433D] mt-2">{restaurant.description}</p>
          </div>
          <div className="flex flex-wrap items-center gap-3 text-xs text-[#6B625B]">
            <span className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-[#F3EFEA]">
              <Clock className="w-4 h-4" /> {restaurant.avg_prep_time_minutes} min prep
            </span>
            <span className="px-3 py-1.5 rounded-lg bg-[#F3EFEA]">Delivery ₹{restaurant.delivery_fee}</span>
            <span className="px-3 py-1.5 rounded-lg bg-[#F3EFEA]">Min ₹{restaurant.min_order_amount}</span>
          </div>
        </div>
      </Card>

      <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center justify-between">
        <div className="relative flex-1 max-w-sm">
          <Search className="w-4 h-4 text-[#6B625B] absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={itemSearch}
            onChange={(e) => setItemSearch(e.target.value)}
            placeholder="Search menu items..."
            className="w-full pl-9 pr-3 py-2 rounded-lg border border-[#DDD5CC] bg-white text-sm"
          />
        </div>
        <div className="flex gap-2">
          {['ALL', 'VEG', 'NON_VEG', 'VEGAN'].map((d) => (
            <button
              key={d}
              type="button"
              onClick={() => setDietFilter(d)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium border ${
                dietFilter === d ? 'bg-[#1E1B18] text-white border-[#1E1B18]' : 'bg-white border-[#DDD5CC]'
              }`}
            >
              {d.replace('_', ' ')}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {filteredItems.map((item) => (
          <Card key={item.id} className="p-4 flex justify-between gap-4">
            <div className="flex-1">
              <div className="flex items-center gap-2">
                <Badge tone={item.dietary_type === 'NON_VEG' ? 'danger' : 'success'}>
                  {item.dietary_type.replace('_', ' ')}
                </Badge>
                {item.category_name && <span className="text-xs text-[#6B625B]">{item.category_name}</span>}
              </div>
              <h3 className="font-semibold text-base text-[#1E1B18] mt-1.5">{item.name}</h3>
              <p className="text-xs text-[#6B625B] mt-1 line-clamp-2">{item.description}</p>
              <div className="mt-3 flex items-center gap-3">
                <span className="font-semibold text-sm text-[#1E1B18]">₹{item.effective_price}</span>
                {item.discounted_price && (
                  <span className="text-xs line-through text-[#6B625B]">₹{item.price}</span>
                )}
                {isAuthenticated && (
                  <button
                    type="button"
                    onClick={async () => {
                      await customerApi.toggleFavoriteFoodItem(item.id)
                      dispatch(addToast({ type: 'success', message: 'Updated favorite dish' }))
                    }}
                    className="text-[#6B625B] hover:text-[#C84B31]"
                    aria-label={`Favorite ${item.name}`}
                  >
                    <Heart className="w-4 h-4" />
                  </button>
                )}
              </div>
            </div>
            <div className="flex flex-col items-end justify-between shrink-0">
              {item.image_url && (
                <img src={item.image_url} alt={item.name} className="w-24 h-20 rounded-lg object-cover bg-[#F3EFEA]" />
              )}
              <Button
                size="sm"
                disabled={!item.is_available || !restaurant.is_accepting_orders}
                onClick={() => openCustomization(item)}
              >
                <Plus className="w-3.5 h-3.5" /> {item.is_available ? 'Add' : 'Sold Out'}
              </Button>
            </div>
          </Card>
        ))}
      </div>

      {reviews.length > 0 && (
        <Card className="p-5">
          <h2 className="font-semibold text-base mb-3">Customer Reviews</h2>
          <div className="space-y-3 divide-y divide-[#F3EFEA]">
            {reviews.map((rev) => (
              <div key={rev.id} className="pt-3 first:pt-0">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium">{rev.customer_name}</span>
                  <Badge tone="success">{rev.rating} / 5</Badge>
                </div>
                {rev.title && <p className="text-sm font-medium mt-1">{rev.title}</p>}
                <p className="text-xs text-[#6B625B] mt-0.5">{rev.comment}</p>
                {rev.restaurant_reply && (
                  <p className="text-xs text-[#4A433D] mt-1.5 pl-3 border-l-2 border-[#C84B31]">
                    Restaurant reply: {rev.restaurant_reply}
                  </p>
                )}
              </div>
            ))}
          </div>
        </Card>
      )}

      <Modal open={Boolean(selectedItem)} title={selectedItem?.name || 'Customize Item'} onClose={() => setSelectedItem(null)}>
        {selectedItem && (
          <div className="space-y-4">
            <p className="text-sm text-[#6B625B]">{selectedItem.description}</p>
            {selectedItem.customization_groups.map((grp) => {
              const groupOptIds = grp.options.map((o) => o.id)
              return (
                <div key={grp.id} className="border-t border-[#E8E1D9] pt-3">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-semibold">{grp.name}</span>
                    <span className="text-xs text-[#6B625B]">{grp.is_required ? 'Required' : 'Optional'}</span>
                  </div>
                  <div className="space-y-2">
                    {grp.options.map((opt) => (
                      <label key={opt.id} className="flex items-center justify-between text-sm cursor-pointer">
                        <span className="flex items-center gap-2">
                          <input
                            type={grp.selection_type === 'SINGLE' ? 'radio' : 'checkbox'}
                            name={grp.id}
                            checked={selectedOptionIds.includes(opt.id)}
                            onChange={() => handleToggleOption(grp.selection_type, groupOptIds, opt.id)}
                          />
                          {opt.name}
                        </span>
                        <span className="text-[#6B625B]">+₹{opt.additional_price}</span>
                      </label>
                    ))}
                  </div>
                </div>
              )
            })}

            <div className="border-t border-[#E8E1D9] pt-3">
              <label className="block text-xs font-medium mb-1">Special Instructions</label>
              <input
                type="text"
                value={instructions}
                onChange={(e) => setInstructions(e.target.value)}
                placeholder="e.g., Less spicy, no onions"
                className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
              />
            </div>

            <div className="flex items-center justify-between pt-2">
              <div className="flex items-center gap-2">
                <Button size="sm" variant="outline" onClick={() => setQuantity((q) => Math.max(1, q - 1))}>
                  -
                </Button>
                <span className="text-sm font-semibold w-6 text-center">{quantity}</span>
                <Button size="sm" variant="outline" onClick={() => setQuantity((q) => q + 1)}>
                  +
                </Button>
              </div>
              <Button loading={adding} onClick={handleAddToCart}>
                Add to Cart
              </Button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  )
}
