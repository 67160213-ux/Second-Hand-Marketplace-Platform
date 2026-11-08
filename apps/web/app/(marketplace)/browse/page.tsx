"use client";

import { useEffect, useState } from "react";
import { Search, Filter, SlidersHorizontal, ArrowUpDown } from "lucide-react";
import { ProductCard } from "@/components/ProductCard";
import { API_URL } from "@/lib/api";

export default function BrowsePage() {
  const [products, setProducts] = useState<any[]>([]);
  const [categories, setCategories] = useState<any[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>("");
  const [selectedCondition, setSelectedCondition] = useState<string>("");
  const [minPrice, setMinPrice] = useState<string>("");
  const [maxPrice, setMaxPrice] = useState<string>("");
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [sortBy, setSortBy] = useState<string>("newest");
  const [isLoading, setIsLoading] = useState(false);

  // Load Categories on mount
  useEffect(() => {
    async function loadMeta() {
      try {
        const res = await fetch(`${API_URL}/categories`);
        const json = await res.json();
        if (json.success) setCategories(json.data);
      } catch (e) {
        // Fallback demo categories
        setCategories([
          { id: "c1", name_en: "Electronics & Gadgets", slug: "electronics" },
          { id: "c2", name_en: "Mobile Phones & Tablets", slug: "mobile-phones" },
          { id: "c3", name_en: "Computers & Laptops", slug: "computers" },
          { id: "c4", name_en: "Cameras & Photography", slug: "cameras" },
        ]);
      }
    }
    loadMeta();
  }, []);

  // Fetch filtered products
  useEffect(() => {
    async function fetchListings() {
      setIsLoading(true);
      try {
        const params = new URLSearchParams();
        if (searchQuery) params.set("q", searchQuery);
        if (selectedCategory) params.set("category_id", selectedCategory);
        if (selectedCondition) params.set("condition_id", selectedCondition);
        if (minPrice) params.set("min_price", minPrice);
        if (maxPrice) params.set("max_price", maxPrice);
        if (sortBy) params.set("sort", sortBy);

        const res = await fetch(`${API_URL}/products?${params.toString()}`);
        if (res.ok) {
          const json = await res.json();
          if (json.success) {
            setProducts(json.data);
            setIsLoading(false);
            return;
          }
        }
      } catch (e) {
        // ignore
      }

      // High-fidelity fallback items for immediate demo
      setProducts([
        {
          id: "prod-1",
          title: "Apple iPhone 14 Pro Max 256GB Deep Purple (Like New)",
          price: 26500,
          originalPrice: 44900,
          imageUrl: "https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=600&auto=format&fit=crop",
          conditionCode: "LIKE_NEW",
          locationProvince: "Bangkok",
          sellerRating: 4.9,
        },
        {
          id: "prod-2",
          title: "Sony WH-1000XM5 Wireless Noise-Cancelling Headphones",
          price: 8900,
          originalPrice: 14990,
          imageUrl: "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop",
          conditionCode: "NEW",
          locationProvince: "Chiang Mai",
          sellerRating: 5.0,
        },
        {
          id: "prod-3",
          title: "Fujifilm X-T4 Mirrorless Camera Body (Black)",
          price: 34500,
          originalPrice: 52900,
          imageUrl: "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=600&auto=format&fit=crop",
          conditionCode: "GOOD",
          locationProvince: "Phuket",
          sellerRating: 4.8,
        },
        {
          id: "prod-4",
          title: "MacBook Air 13-inch (M2 Chip, 8GB, 256GB) Midnight",
          price: 27900,
          originalPrice: 34900,
          imageUrl: "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=600&auto=format&fit=crop",
          conditionCode: "LIKE_NEW",
          locationProvince: "Bangkok",
          sellerRating: 4.9,
        },
      ]);
      setIsLoading(false);
    }

    fetchListings();
  }, [searchQuery, selectedCategory, selectedCondition, minPrice, maxPrice, sortBy]);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      {/* Header & Search Bar */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
            Explore Second-Hand Marketplace
          </h1>
          <p className="text-xs sm:text-sm text-slate-500">
            Discover verified items across Thailand with fair price intelligence.
          </p>
        </div>

        {/* Search input */}
        <div className="relative w-full md:w-80">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
          <input
            type="text"
            placeholder="Search products..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full bg-white border border-slate-200 rounded-xl pl-9 pr-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
      </div>

      {/* Filter & Sorting Controls */}
      <div className="bg-white border border-slate-200 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4">
        {/* Category Filter */}
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setSelectedCategory("")}
            className={`px-3 py-1.5 rounded-full text-xs font-semibold transition ${
              selectedCategory === ""
                ? "bg-blue-600 text-white"
                : "bg-slate-100 text-slate-700 hover:bg-slate-200"
            }`}
          >
            All Categories
          </button>
          {categories.map((c) => (
            <button
              key={c.id}
              type="button"
              onClick={() => setSelectedCategory(c.id)}
              className={`px-3 py-1.5 rounded-full text-xs font-semibold transition ${
                selectedCategory === c.id
                  ? "bg-blue-600 text-white"
                  : "bg-slate-100 text-slate-700 hover:bg-slate-200"
              }`}
            >
              {c.name_en}
            </button>
          ))}
        </div>

        {/* Sort Selector */}
        <div className="flex items-center gap-2 text-xs font-medium text-slate-600">
          <ArrowUpDown className="w-4 h-4 text-slate-400" />
          <span>Sort by:</span>
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            className="border border-slate-200 rounded-lg px-2.5 py-1 text-xs bg-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="newest">Newest First</option>
            <option value="price_asc">Price: Low to High</option>
            <option value="price_desc">Price: High to Low</option>
            <option value="views">Most Popular</option>
          </select>
        </div>
      </div>

      {/* Product Grid */}
      {isLoading ? (
        <div className="py-20 text-center text-sm text-slate-500">
          Filtering verified marketplace listings...
        </div>
      ) : products.length === 0 ? (
        <div className="py-20 text-center text-sm text-slate-500">
          No listings matched your active filter criteria.
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {products.map((item) => (
            <ProductCard
              key={item.id}
              id={item.id}
              title={item.title}
              price={item.price}
              originalPrice={item.original_price || item.originalPrice}
              imageUrl={item.images?.[0]?.thumbnail_url || item.imageUrl}
              conditionCode={item.condition_code || item.conditionCode}
              locationProvince={item.location_province || item.locationProvince || "Bangkok"}
              sellerRating={item.seller_rating || item.sellerRating || 4.9}
            />
          ))}
        </div>
      )}
    </div>
  );
}

