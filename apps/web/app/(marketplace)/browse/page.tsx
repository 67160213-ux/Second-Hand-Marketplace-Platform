"use client";

export const dynamic = "force-dynamic";

import { Suspense, useEffect, useState } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { Search, Filter, SlidersHorizontal, ArrowUpDown, X, Tag } from "lucide-react";
import { ProductCard } from "@/components/ProductCard";
import { API_URL } from "@/lib/api";

function BrowseContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const initialQuery = searchParams?.get("q") || "";
  const initialCategory = searchParams?.get("category_id") || "";

  const [products, setProducts] = useState<any[]>([]);
  const [categories, setCategories] = useState<any[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>(initialCategory);
  const [selectedCondition, setSelectedCondition] = useState<string>("");
  const [minPrice, setMinPrice] = useState<string>("");
  const [maxPrice, setMaxPrice] = useState<string>("");
  const [searchQuery, setSearchQuery] = useState<string>(initialQuery);
  const [sortBy, setSortBy] = useState<string>("newest");
  const [isLoading, setIsLoading] = useState(false);

  // Sync if URL search param changes from outside (e.g. back/forward navigation)
  useEffect(() => {
    const q = searchParams?.get("q") || "";
    if (q !== searchQuery) {
      setSearchQuery(q);
    }
    const cat = searchParams?.get("category_id") || "";
    if (cat !== selectedCategory) {
      setSelectedCategory(cat);
    }
  }, [searchParams]);

  // Load Categories on mount
  useEffect(() => {
    async function loadMeta() {
      try {
        const res = await fetch(`${API_URL}/categories`);
        const json = await res.json();
        if (json.success && Array.isArray(json.data)) {
          setCategories(json.data);
          return;
        }
      } catch (e) {
        // Fallback demo categories
      }
      setCategories([
        { id: "c1", name_en: "Electronics & Gadgets", slug: "electronics" },
        { id: "c2", name_en: "Mobile Phones & Tablets", slug: "mobile-phones" },
        { id: "c3", name_en: "Computers & Laptops", slug: "computers" },
        { id: "c4", name_en: "Cameras & Photography", slug: "cameras" },
        { id: "c5", name_en: "Fashion & Apparel", slug: "fashion" },
      ]);
    }
    loadMeta();
  }, []);

  // Fetch filtered products
  useEffect(() => {
    async function fetchListings() {
      setIsLoading(true);
      try {
        const params = new URLSearchParams();
        if (searchQuery.trim()) params.set("q", searchQuery.trim());
        if (selectedCategory) params.set("category_id", selectedCategory);
        if (selectedCondition) params.set("condition_id", selectedCondition);
        if (minPrice) params.set("min_price", minPrice);
        if (maxPrice) params.set("max_price", maxPrice);
        if (sortBy) params.set("sort", sortBy);

        const res = await fetch(`${API_URL}/products?${params.toString()}`);
        if (res.ok) {
          const json = await res.json();
          if (json.success && Array.isArray(json.data)) {
            setProducts(json.data);
            setIsLoading(false);
            return;
          }
        }
      } catch (e) {
        // network fallback
      }

      // High-fidelity fallback items for immediate demo if API unreachable
      const allFallback = [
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
      ];

      // Filter fallback if search term provided
      const filtered = searchQuery.trim()
        ? allFallback.filter((item) =>
            item.title.toLowerCase().includes(searchQuery.trim().toLowerCase())
          )
        : allFallback;

      setProducts(filtered);
      setIsLoading(false);
    }

    fetchListings();
  }, [searchQuery, selectedCategory, selectedCondition, minPrice, maxPrice, sortBy]);

  // Synchronize search query with URL (without full page refresh)
  const handleQueryChange = (val: string) => {
    setSearchQuery(val);
    if (typeof window !== "undefined") {
      const params = new URLSearchParams(window.location.search);
      if (val.trim()) {
        params.set("q", val.trim());
      } else {
        params.delete("q");
      }
      const newUrl = `${window.location.pathname}${params.toString() ? `?${params.toString()}` : ""}`;
      window.history.replaceState(null, "", newUrl);
    }
  };

  const handleClearFilters = () => {
    handleQueryChange("");
    setSelectedCategory("");
    setSelectedCondition("");
    setMinPrice("");
    setMaxPrice("");
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      {/* Header & Search Bar */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
            Explore Second-Hand Marketplace
          </h1>
          <p className="text-xs sm:text-sm text-slate-500 mt-0.5">
            Discover verified items across Thailand with fair price intelligence.
          </p>
        </div>

        {/* Search input */}
        <div className="relative w-full md:w-96">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
          <input
            type="text"
            placeholder="Search products (e.g. Sony, iPhone, Rolex)..."
            value={searchQuery}
            onChange={(e) => handleQueryChange(e.target.value)}
            className="w-full bg-white border border-slate-200 rounded-xl pl-10 pr-9 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 shadow-sm"
          />
          {searchQuery && (
            <button
              type="button"
              onClick={() => handleQueryChange("")}
              className="absolute right-3 top-3 text-slate-400 hover:text-slate-600 transition"
              title="Clear search"
            >
              <X className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>

      {/* Active Search Badge */}
      {searchQuery.trim() && (
        <div className="flex items-center gap-2 text-xs text-slate-700 bg-blue-50 border border-blue-200 rounded-xl px-3.5 py-2 w-fit">
          <Search className="w-3.5 h-3.5 text-blue-600" />
          <span>
            ผลการค้นหาสำหรับ: <strong className="text-blue-700">&ldquo;{searchQuery}&rdquo;</strong>
          </span>
          <span className="text-slate-400">({products.length} รายการ)</span>
          <button
            type="button"
            onClick={() => handleQueryChange("")}
            className="ml-2 text-slate-400 hover:text-rose-600 font-bold transition flex items-center gap-0.5"
            title="ล้างคำค้นหา"
          >
            <X className="w-3.5 h-3.5" />
            <span className="text-[11px]">ล้างค้นหา</span>
          </button>
        </div>
      )}

      {/* Filter & Sorting Controls */}
      <div className="bg-white border border-slate-200 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4 shadow-sm">
        {/* Category Filter */}
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setSelectedCategory("")}
            className={`px-3 py-1.5 rounded-full text-xs font-semibold transition ${
              selectedCategory === ""
                ? "bg-blue-600 text-white shadow-sm"
                : "bg-slate-100 text-slate-700 hover:bg-slate-200"
            }`}
          >
            All Categories
          </button>
          {categories.map((c) => (
            <button
              key={c.id}
              type="button"
              onClick={() => setSelectedCategory(c.id === selectedCategory ? "" : c.id)}
              className={`px-3 py-1.5 rounded-full text-xs font-semibold transition ${
                selectedCategory === c.id
                  ? "bg-blue-600 text-white shadow-sm"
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
          <div className="w-8 h-8 border-2 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto mb-3" />
          <span>Filtering verified marketplace listings...</span>
        </div>
      ) : products.length === 0 ? (
        <div className="py-20 text-center space-y-4 max-w-md mx-auto">
          <div className="w-14 h-14 bg-slate-100 rounded-2xl flex items-center justify-center mx-auto text-slate-400">
            <Search className="w-7 h-7" />
          </div>
          <div className="space-y-1">
            <h3 className="text-base font-bold text-slate-800">
              ไม่พบสินค้าที่ตรงกับคำค้นหา &ldquo;{searchQuery}&rdquo;
            </h3>
            <p className="text-xs text-slate-500">
              ลองตรวจสอบตัวสะกด หรือใช้คำค้นหาที่กว้างขึ้น เช่น &ldquo;Sony&rdquo;, &ldquo;iPhone&rdquo;, &ldquo;Rolex&rdquo;, &ldquo;กล้อง&rdquo;
            </p>
          </div>
          <button
            type="button"
            onClick={handleClearFilters}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold rounded-xl shadow-sm transition"
          >
            ล้างตัวกรองและดูสินค้าทั้งหมด
          </button>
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
              imageUrl={item.images?.[0]?.thumbnail_url || item.images?.[0]?.image_url || item.imageUrl}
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

export default function BrowsePage() {
  return (
    <Suspense fallback={<div className="p-10 text-center text-slate-500 text-sm">Loading catalog...</div>}>
      <BrowseContent />
    </Suspense>
  );
}
