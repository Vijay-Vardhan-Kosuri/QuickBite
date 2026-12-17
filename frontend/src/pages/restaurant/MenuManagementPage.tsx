import React, { useEffect, useState } from 'react'
import { menuApi, restaurantApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { useAppDispatch } from '../../hooks/useAuth'
import { addToast } from '../../store/uiSlice'
import type { FoodCategory, FoodItem, Restaurant } from '../../types'
import { Badge } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

export const MenuManagementPage: React.FC = () => {
  const [restaurant, setRestaurant] = useState<Restaurant | null>(null)
  const [categories, setCategories] = useState<FoodCategory[]>([])
  const [items, setItems] = useState<FoodItem[]>([])
  const [catName, setCatName] = useState('')
  const [itemName, setItemName] = useState('')
  const [itemPrice, setItemPrice] = useState('')
  const [itemCat, setItemCat] = useState('')
  const [dietary, setDietary] = useState('VEG')
  const dispatch = useAppDispatch()

  const loadAll = async () => {
    const rRes = await restaurantApi.list()
    const rest = (rRes.data.results || [])[0] as Restaurant
    if (!rest) return
    setRestaurant(rest)
    const [cRes, iRes] = await Promise.all([
      menuApi.listCategories({ restaurant: rest.id }),
      menuApi.listItems({ restaurant: rest.id, page_size: 100 }),
    ])
    setCategories(cRes.data.results || [])
    setItems(iRes.data.results || [])
  }

  useEffect(() => {
    loadAll()
  }, [])

  const handleAddCategory = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!restaurant) return
    try {
      await menuApi.createCategory({ restaurant: restaurant.id, name: catName })
      setCatName('')
      loadAll()
      dispatch(addToast({ type: 'success', message: 'Category created' }))
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  const handleAddItem = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!restaurant) return
    try {
      await menuApi.createItem({
        restaurant: restaurant.id,
        category: itemCat || null,
        name: itemName,
        price: itemPrice,
        dietary_type: dietary,
      })
      setItemName('')
      setItemPrice('')
      loadAll()
      dispatch(addToast({ type: 'success', message: 'Dish added to menu' }))
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Menu & Food Items</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="p-5 space-y-4 h-fit">
          <h2 className="font-semibold">Add Category</h2>
          <form onSubmit={handleAddCategory} className="flex gap-2">
            <input
              type="text"
              required
              value={catName}
              onChange={(e) => setCatName(e.target.value)}
              placeholder="e.g. Starters"
              className="flex-1 px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
            />
            <Button type="submit" size="sm">Add</Button>
          </form>

          <h2 className="font-semibold pt-2 border-t border-[#E8E1D9]">Add Food Item</h2>
          <form onSubmit={handleAddItem} className="space-y-3">
            <input
              type="text"
              required
              value={itemName}
              onChange={(e) => setItemName(e.target.value)}
              placeholder="Dish name"
              className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
            />
            <input
              type="number"
              required
              step="0.01"
              value={itemPrice}
              onChange={(e) => setItemPrice(e.target.value)}
              placeholder="Price (₹)"
              className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
            />
            <select
              value={itemCat}
              onChange={(e) => setItemCat(e.target.value)}
              className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] bg-white text-sm"
            >
              <option value="">Select Category</option>
              {categories.map((c) => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))}
            </select>
            <select
              value={dietary}
              onChange={(e) => setDietary(e.target.value)}
              className="w-full px-3 py-2 rounded-lg border border-[#DDD5CC] bg-white text-sm"
            >
              <option value="VEG">Vegetarian</option>
              <option value="NON_VEG">Non-Vegetarian</option>
              <option value="VEGAN">Vegan</option>
              <option value="EGG">Contains Egg</option>
            </select>
            <Button type="submit" className="w-full">Add Food Item</Button>
          </form>
        </Card>

        <div className="lg:col-span-2 space-y-3">
          {items.map((item) => (
            <Card key={item.id} className="p-4 flex items-center justify-between gap-4">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-sm">{item.name}</span>
                  <Badge tone={item.is_available ? 'success' : 'danger'}>
                    {item.is_available ? 'Available' : 'Out of Stock'}
                  </Badge>
                </div>
                <p className="text-xs text-[#6B625B] mt-0.5">
                  ₹{item.effective_price} · {item.dietary_type} · {item.category_name || 'Uncategorized'}
                </p>
              </div>
              <Button
                size="sm"
                variant="outline"
                onClick={async () => {
                  await menuApi.toggleItemAvailability(item.id)
                  loadAll()
                }}
              >
                {item.is_available ? 'Mark Unavailable' : 'Mark Available'}
              </Button>
            </Card>
          ))}
        </div>
      </div>
    </div>
  )
}
