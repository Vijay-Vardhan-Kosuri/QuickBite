import React, { useEffect, useState } from 'react'
import { inventoryApi, restaurantApi } from '../../api/endpoints'
import { extractErrorMessage } from '../../api/client'
import { useAppDispatch } from '../../hooks/useAuth'
import { addToast } from '../../store/uiSlice'
import { Badge } from '../../components/common/Badge'
import { Button } from '../../components/common/Button'
import { Card } from '../../components/common/Card'

export const InventoryManagementPage: React.FC = () => {
  const [items, setItems] = useState<any[]>([])
  const [restaurantId, setRestaurantId] = useState('')
  const [name, setName] = useState('')
  const [sku, setSku] = useState('')
  const [stock, setStock] = useState('20')
  const dispatch = useAppDispatch()

  const loadData = async () => {
    const [rRes, iRes] = await Promise.all([restaurantApi.list(), inventoryApi.list()])
    if (rRes.data.results?.[0]) setRestaurantId(rRes.data.results[0].id)
    setItems(iRes.data.results || [])
  }

  useEffect(() => {
    loadData()
  }, [])

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await inventoryApi.create({
        restaurant: restaurantId,
        ingredient_name: name,
        sku,
        current_stock: stock,
        unit: 'kg',
      })
      setName('')
      setSku('')
      loadData()
      dispatch(addToast({ type: 'success', message: 'Inventory item added' }))
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  const handleAdjust = async (id: string, delta: string, type: 'RESTOCK' | 'WASTE') => {
    try {
      await inventoryApi.adjust(id, { transaction_type: type, quantity_delta: delta, notes: `${type} via dashboard` })
      loadData()
      dispatch(addToast({ type: 'success', message: 'Stock updated' }))
    } catch (err) {
      dispatch(addToast({ type: 'error', message: extractErrorMessage(err) }))
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Inventory & Stock Alerts</h1>
      <Card className="p-5">
        <form onSubmit={handleCreate} className="grid grid-cols-1 sm:grid-cols-4 gap-3">
          <input
            type="text"
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Ingredient name"
            className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />
          <input
            type="text"
            required
            value={sku}
            onChange={(e) => setSku(e.target.value)}
            placeholder="SKU"
            className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />
          <input
            type="number"
            required
            value={stock}
            onChange={(e) => setStock(e.target.value)}
            placeholder="Initial stock"
            className="px-3 py-2 rounded-lg border border-[#DDD5CC] text-sm"
          />
          <Button type="submit">Add Ingredient</Button>
        </form>
      </Card>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {items.map((item) => (
          <Card key={item.id} className="p-4 flex items-center justify-between">
            <div>
              <div className="flex items-center gap-2">
                <span className="font-semibold text-sm">{item.ingredient_name}</span>
                {item.is_low_stock && <Badge tone="danger">Low Stock</Badge>}
              </div>
              <p className="text-xs text-[#6B625B] mt-0.5">
                SKU: {item.sku} · Stock: <strong>{item.current_stock} {item.unit}</strong> (Min: {item.low_stock_threshold})
              </p>
            </div>
            <div className="flex gap-2">
              <Button size="sm" variant="outline" onClick={() => handleAdjust(item.id, '5', 'RESTOCK')}>
                +5 Restock
              </Button>
              <Button size="sm" variant="ghost" onClick={() => handleAdjust(item.id, '-1', 'WASTE')}>
                -1 Waste
              </Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  )
}
