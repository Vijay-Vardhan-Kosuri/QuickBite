import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Search, Star, Clock, Heart, Leaf, Sparkles } from 'lucide-react'
import { customerApi, marketingApi, restaurantApi } from '../../api/endpoints'
import { useAppDispatch, useAuth } from '../../hooks/useAuth'
import { addToast } from '../../store/uiSlice'
import type { Restaurant } from '../../types'
import { Badge } from '../../components/common/Badge'
import { Card, EmptyState, LoadingSpinner } from '../../components/common/Card'

const CUISINES = ['All', 'North Indian', 'Healthy & Salads', 'Italian', 'Pan-Asian']

export const HomeDiscoveryPage: React.FC = () => {
  const [restaurants, setRestaurants] = useState<Restaurant[]>([])
  const [promotions, setPromotions] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [cuisine, setCuisine] = useState('All')
  const [priceTier, setPriceTier] = useState('')
  const [vegOnly, setVegOnly] = useState(false)
  const { isAuthenticated } = useAuth()
  const dispatch = useAppDispatch()

  const loadRestaurants = async () => {
    setLoading(true)
    try {
      const params: Record<string, unknown> = {}
      if (search.trim()) params.search = search.trim()
      if (cuisine !== 'All') params.cuisine_type = cuisine
      if (priceTier) params.price_tier = priceTier
      if (vegOnly) params.is_veg_only = true
      const [restRes, promoRes] = await Promise.all([
        restaurantApi.list(params),
        marketingApi.listPromotions().catch(() => ({ data: { results: [] } })),
      ])
      setRestaurants(restRes.data.results || [])
      setPromotions(promoRes.data.results || [])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadRestaurants()
  }, [cuisine, priceTier, vegOnly])

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    loadRestaurants()
  }

  const handleFavorite = async (e: React.MouseEvent, restaurantId: string) => {
    e.preventDefault()
    if (!isAuthenticated) {
      dispatch(addToast({ type: 'info', message: 'Sign in to save favorite restaurants.' }))
      return
    }
    const res = await customerApi.toggleFavoriteRestaurant(restaurantId)
    dispatch(
      addToast({
        type: 'success',
        message: res.data.data.favorited ? 'Added to favorites' : 'Removed from favorites',
      })
    )
  }

  return (
    <div className="space-y-6">
      <section className="bg-white border border-[#E8E1D9] rounded-2xl p-6 sm:p-8">
        <div className="max-w-2xl">
          <h1 className="text-2xl sm:text-3xl font-bold text-[#1E1B18] tracking-tight">
            Freshly prepared meals from neighborhood kitchens
          </h1>
          <p className="text-sm sm:text-base text-[#6B625B] mt-1.5">
            Discover verified restaurants, customize your dishes, and track delivery in real time.
          </p>
        </div>

        <form onSubmit={handleSearch} className="mt-5 flex flex-col sm:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-[#6B625B] absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search restaurants or cuisines..."
              className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-[#DDD5CC] bg-[#FAF8F5] focus:bg-white focus:outline-none focus:ring-2 focus:ring-[#C84B31]"
            />
          </div>
          <button
            type="submit"
            className="px-5 py-2.5 rounded-xl bg-[#C84B31] text-white text-sm font-medium hover:bg-[#B03D25]"
          >
            Search
          </button>
        </form>

        <div className="mt-4 flex flex-wrap items-center gap-2">
          {CUISINES.map((c) => (
            <button
              key={c}
              type="button"
              onClick={() => setCuisine(c)}
              className={`px-3 py-1.5 rounded-full text-xs font-medium border transition-colors ${
                cuisine === c
                  ? 'bg-[#1E1B18] text-white border-[#1E1B18]'
                  : 'bg-white text-[#4A433D] border-[#DDD5CC] hover:bg-[#F3EFEA]'
              }`}
            >
              {c}
            </button>
          ))}

          <select
            value={priceTier}
            onChange={(e) => setPriceTier(e.target.value)}
            aria-label="Filter by price tier"
            className="px-3 py-1.5 rounded-full text-xs font-medium border border-[#DDD5CC] bg-white"
          >
            <option value="">All Prices</option>
            <option value="$">$ Budget</option>
            <option value="$$">$$ Moderate</option>
            <option value="$$$">$$$ Upscale</option>
            <option value="$$$$">$$$$ Fine Dining</option>
          </select>

          <button
            type="button"
            onClick={() => setVegOnly((v) => !v)}
            className={`inline-flex items-center gap-1 px-3 py-1.5 rounded-full text-xs font-medium border ${
              vegOnly ? 'bg-[#E6F4EA] text-[#1E6B3A] border-[#1E6B3A]' : 'bg-white text-[#4A433D] border-[#DDD5CC]'
            }`}
          >
            <Leaf className="w-3.5 h-3.5" /> Pure Veg
          </button>
        </div>
      </section>

      {promotions.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {promotions.slice(0, 2).map((p) => (
            <div
              key={p.id}
              className="flex items-center justify-between p-4 rounded-xl bg-[#FDF3F0] border border-[#F5D0C5]"
            >
              <div>
                <div className="flex items-center gap-1.5 text-xs font-semibold text-[#C84B31]">
                  <Sparkles className="w-3.5 h-3.5" /> {p.discount_text || 'OFFER'}
                </div>
                <p className="font-semibold text-sm text-[#1E1B18] mt-0.5">{p.title}</p>
                <p className="text-xs text-[#6B625B]">{p.description}</p>
              </div>
              <Badge tone="brand">Use WELCOME50</Badge>
            </div>
          ))}
        </div>
      )}

      {loading ? (
        <LoadingSpinner label="Finding restaurants near you..." />
      ) : restaurants.length === 0 ? (
        <EmptyState title="No restaurants found" description="Try clearing some filters or searching another cuisine." />
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {restaurants.map((r) => (
            <Link key={r.id} to={`/restaurants/${r.id}`} className="group block">
              <Card className="overflow-hidden hover:border-[#C84B31] transition-colors h-full flex flex-col">
                <div className="relative h-44 bg-[#F3EFEA] overflow-hidden">
                  {r.cover_image_url ? (
                    <img
                      src={r.cover_image_url}
                      alt={r.name}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                    />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center text-sm text-[#6B625B]">
                      {r.name}
                    </div>
                  )}
                  <button
                    type="button"
                    onClick={(e) => handleFavorite(e, r.id)}
                    aria-label={`Favorite ${r.name}`}
                    className="absolute top-3 right-3 w-8 h-8 rounded-full bg-white/90 flex items-center justify-center text-[#4A433D] hover:text-[#C84B31]"
                  >
                    <Heart className="w-4 h-4" />
                  </button>
                  {!r.is_accepting_orders && (
                    <div className="absolute inset-0 bg-black/50 flex items-center justify-center">
                      <Badge tone="danger">Currently Closed</Badge>
                    </div>
                  )}
                </div>

                <div className="p-4 flex-1 flex flex-col justify-between">
                  <div>
                    <div className="flex items-start justify-between gap-2">
                      <h2 className="font-semibold text-base text-[#1E1B18] group-hover:text-[#C84B31]">
                        {r.name}
                      </h2>
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-[#E6F4EA] text-[#1E6B3A] text-xs font-semibold">
                        <Star className="w-3 h-3 fill-current" /> {Number(r.average_rating).toFixed(1)}
                      </span>
                    </div>
                    <p className="text-xs text-[#6B625B] mt-0.5">
                      {r.cuisine_type} · {r.price_tier} {r.is_veg_only ? '· Pure Veg' : ''}
                    </p>
                    <p className="text-xs text-[#6B625B] mt-2 line-clamp-2">{r.description}</p>
                  </div>

                  <div className="mt-4 pt-3 border-t border-[#F3EFEA] flex items-center justify-between text-xs text-[#6B625B]">
                    <span className="inline-flex items-center gap-1">
                      <Clock className="w-3.5 h-3.5" /> {r.avg_prep_time_minutes} mins
                    </span>
                    <span>Delivery ₹{r.delivery_fee} · Min ₹{r.min_order_amount}</span>
                  </div>
                </div>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
