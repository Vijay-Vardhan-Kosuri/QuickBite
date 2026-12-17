import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { customerApi } from '../../api/endpoints'
import { Card, EmptyState, LoadingSpinner } from '../../components/common/Card'

export const FavoritesPage: React.FC = () => {
  const [restaurants, setRestaurants] = useState<any[]>([])
  const [items, setItems] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([customerApi.getFavoriteRestaurants(), customerApi.getFavoriteFoodItems()])
      .then(([rRes, iRes]) => {
        setRestaurants(rRes.data.data || [])
        setItems(iRes.data.data || [])
      })
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <LoadingSpinner label="Loading favorites..." />
  if (!restaurants.length && !items.length) {
    return <EmptyState title="No favorites yet" description="Tap the heart icon on restaurants or dishes to save them here." />
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold mb-3">Favorite Restaurants</h1>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {restaurants.map((r) => (
            <Link key={r.id} to={`/restaurants/${r.restaurant}`}>
              <Card className="p-4 hover:border-[#C84B31]">
                <p className="font-semibold">{r.restaurant_name}</p>
                <p className="text-xs text-[#6B625B]">{r.restaurant_cuisine} · ★ {r.restaurant_rating}</p>
              </Card>
            </Link>
          ))}
        </div>
      </div>

      <div>
        <h2 className="text-lg font-bold mb-3">Favorite Dishes</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {items.map((i) => (
            <Card key={i.id} className="p-4">
              <p className="font-semibold">{i.food_item_name}</p>
              <p className="text-xs text-[#6B625B]">₹{i.food_item_price}</p>
            </Card>
          ))}
        </div>
      </div>
    </div>
  )
}
