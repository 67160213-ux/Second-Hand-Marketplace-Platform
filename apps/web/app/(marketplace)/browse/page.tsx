"use client";

export const dynamic = "force-dynamic";

import { Suspense, useEffect, useState } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import {
  Search,
  Filter,
  SlidersHorizontal,
  ArrowUpDown,
  X,
  Tag,
  ChevronDown,
  ChevronUp,
  Grid,
  CheckCircle,
} from "lucide-react";
import { ProductCard } from "@/components/ProductCard";
import { API_URL } from "@/lib/api";

const CATEGORY_ICONS: Record<string, string> = {
  electronics: "💻",
  "mobile-phones": "📱",
  computers: "🖥️",
  cameras: "📷",
  "audio-musical": "🎧",
  gaming: "🎮",
  fashion: "👕",
  "watches-luxury": "⌚",
  "jewelry-accessories": "💍",
  "home-living": "🛋️",
  "kitchen-appliances": "🍳",
  vehicles: "🚗",
  "sports-fitness": "🏸",
  "bicycles-outdoor": "🚲",
  "collectibles-art": "🎨",
  "toys-hobbies": "🧸",
  "books-stationery": "📚",
  "beauty-health": "💄",
  "baby-kids": "🍼",
  "pet-supplies": "🐾",
  "tools-diy": "🔧",
  "office-stationery": "📎",
  "amulets-spiritual": "🪬",
  "tickets-vouchers": "🎟️",
};

const ALL_24_CATEGORIES = [
  { id: "c-electronics", name_en: "Electronics & Gadgets", name_th: "อิเล็กทรอนิกส์และอุปกรณ์ไอที", slug: "electronics" },
  { id: "c-mobile", name_en: "Mobile Phones & Tablets", name_th: "โทรศัพท์มือถือและแท็บเล็ต", slug: "mobile-phones" },
  { id: "c-computers", name_en: "Computers & Laptops", name_th: "คอมพิวเตอร์และโน้ตบุ๊ก", slug: "computers" },
  { id: "c-cameras", name_en: "Cameras & Photography", name_th: "กล้องและอุปกรณ์ถ่ายภาพ", slug: "cameras" },
  { id: "c-audio", name_en: "Audio & Musical Instruments", name_th: "เครื่องเสียงและเครื่องดนตรี", slug: "audio-musical" },
  { id: "c-gaming", name_en: "Video Games & Consoles", name_th: "วิดีโอเกมและเครื่องเล่นเกม", slug: "gaming" },
  { id: "c-fashion", name_en: "Fashion & Apparel", name_th: "แฟชั่นและเสื้อผ้า", slug: "fashion" },
  { id: "c-watches", name_en: "Watches & Luxury Goods", name_th: "นาฬิกาและสินค้าแบรนด์เนม", slug: "watches-luxury" },
  { id: "c-jewelry", name_en: "Jewelry & Accessories", name_th: "เครื่องประดับและจิวเวลรี่", slug: "jewelry-accessories" },
  { id: "c-home", name_en: "Home & Living Furniture", name_th: "เฟอร์นิเจอร์และของแต่งบ้าน", slug: "home-living" },
  { id: "c-kitchen", name_en: "Home & Kitchen Appliances", name_th: "เครื่องใช้ไฟฟ้าในบ้าน", slug: "kitchen-appliances" },
  { id: "c-vehicles", name_en: "Vehicles & Auto Parts", name_th: "ยานยนต์และอะไหล่", slug: "vehicles" },
  { id: "c-sports", name_en: "Sports & Fitness Equipment", name_th: "อุปกรณ์กีฬาและฟิตเนส", slug: "sports-fitness" },
  { id: "c-bicycles", name_en: "Bicycles & Camping Gear", name_th: "จักรยานและแคมปิ้ง", slug: "bicycles-outdoor" },
  { id: "c-collectibles", name_en: "Collectibles & Art", name_th: "ของสะสมและงานศิลปะ", slug: "collectibles-art" },
  { id: "c-toys", name_en: "Toys, Figures & Hobbies", name_th: "ของเล่นและโมเดลฟิกเกอร์", slug: "toys-hobbies" },
  { id: "c-books", name_en: "Books & Comics", name_th: "หนังสือและนิยายการ์ตูน", slug: "books-stationery" },
  { id: "c-beauty", name_en: "Beauty & Personal Care", name_th: "สุขภาพและความงาม", slug: "beauty-health" },
  { id: "c-baby", name_en: "Baby & Kids Products", name_th: "สินค้าแม่และเด็ก", slug: "baby-kids" },
  { id: "c-pets", name_en: "Pet Supplies & Accessories", name_th: "อุปกรณ์สัตว์เลี้ยง", slug: "pet-supplies" },
  { id: "c-tools", name_en: "Tools & Hardware", name_th: "เครื่องมือช่างและ DIY", slug: "tools-diy" },
  { id: "c-office", name_en: "Office Supplies & Equipment", name_th: "อุปกรณ์สำนักงาน", slug: "office-stationery" },
  { id: "c-amulets", name_en: "Thai Amulets & Talismans", name_th: "พระเครื่องและวัตถุมงคล", slug: "amulets-spiritual" },
  { id: "c-tickets", name_en: "Tickets & Gift Vouchers", name_th: "บัตรกำนัลและคูปอง", slug: "tickets-vouchers" },
];

function BrowseContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const initialQuery = searchParams?.get("q") || "";
  const initialCategory = searchParams?.get("category_id") || "";

  const [products, setProducts] = useState<any[]>([]);
  const [categories, setCategories] = useState<any[]>(ALL_24_CATEGORIES);
  const [selectedCategory, setSelectedCategory] = useState<string>(initialCategory);
  const [selectedCondition, setSelectedCondition] = useState<string>("");
  const [selectedProvince, setSelectedProvince] = useState<string>("");
  const [minPrice, setMinPrice] = useState<string>("");
  const [maxPrice, setMaxPrice] = useState<string>("");
  const [searchQuery, setSearchQuery] = useState<string>(initialQuery);
  const [sortBy, setSortBy] = useState<string>("newest");
  const [isLoading, setIsLoading] = useState(false);
  const [isCategoryExpanded, setIsCategoryExpanded] = useState(true);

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
        if (json.success && Array.isArray(json.data) && json.data.length > 0) {
          setCategories(json.data);
          return;
        }
      } catch (e) {
        // Fallback demo categories
      }
      setCategories(ALL_24_CATEGORIES);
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
        params.set("limit", "150"); // Fetch all 100+ marketplace products

        const res = await fetch(`${API_URL}/products?${params.toString()}`);
        if (res.ok) {
          const json = await res.json();
          if (json.success && Array.isArray(json.data)) {
            const list = selectedProvince
              ? json.data.filter(
                  (item: any) =>
                    String(item.location_province || "")
                      .toLowerCase()
                      .includes(selectedProvince.toLowerCase())
                )
              : json.data;
            setProducts(list);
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
          imageUrl: "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=600&auto=format&fit=crop",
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
  }, [searchQuery, selectedCategory, selectedCondition, selectedProvince, minPrice, maxPrice, sortBy]);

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
    setSelectedProvince("");
    setMinPrice("");
    setMaxPrice("");
  };

  const activeCategoryObj = categories.find((c) => c.id === selectedCategory);

  // Categories visible: if expanded show all 24, else show first 8
  const displayedCategories = isCategoryExpanded ? categories : categories.slice(0, 8);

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

      {/* 24 Categories & 120+ Products Assurance Banner */}
      <div className="bg-gradient-to-r from-blue-600 via-indigo-600 to-blue-700 text-white rounded-2xl p-4 sm:p-5 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex items-center gap-2">
            <span className="bg-white/20 px-2.5 py-0.5 rounded-full text-xs font-bold uppercase tracking-wider">
              Rich Marketplace Catalog
            </span>
            <span className="text-xs text-blue-100">
              ⚡ 24 หมวดหมู่ • 120+ รายการพร้อมส่ง
            </span>
          </div>
          <h2 className="text-lg sm:text-xl font-bold">
            สินค้ามือสองของแท้ ตรวจสอบด้วยระบบ AI ครบทั้ง 24 หมวดหมู่
          </h2>
          <p className="text-xs text-blue-100">
            ระบบคำนวณราคาประเมินกลาง AI Fair Price และรับประกันเงินไม่สูญหายด้วยระบบ Escrow Protection
          </p>
        </div>
        <div className="flex items-center gap-3 shrink-0">
          <div className="bg-white/10 backdrop-blur-md px-3.5 py-2 rounded-xl text-center border border-white/20">
            <div className="text-xl font-black">{categories.length}</div>
            <div className="text-[10px] text-blue-100 uppercase font-semibold">หมวดหมู่</div>
          </div>
          <div className="bg-white/10 backdrop-blur-md px-3.5 py-2 rounded-xl text-center border border-white/20">
            <div className="text-xl font-black">{products.length}</div>
            <div className="text-[10px] text-blue-100 uppercase font-semibold">สินค้าพร้อมขาย</div>
          </div>
        </div>
      </div>

      {/* Main 2-Column Catalog Layout: Left Sidebar Filter + Right Product Showcase */}
      <div className="flex flex-col lg:flex-row gap-6 items-start">
        {/* LEFT COLUMN: Sidebar Filters */}
        <aside className="w-full lg:w-72 xl:w-80 shrink-0 space-y-4">
          <div className="bg-white border border-slate-200 rounded-2xl p-4 shadow-sm space-y-4">
            {/* Header & Clear Filter */}
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <Tag className="w-4 h-4 text-blue-600" />
                <h2 className="font-extrabold text-sm text-slate-900">
                  หมวดหมู่สินค้า ({categories.length} หมวด)
                </h2>
              </div>
              {(selectedCategory || selectedCondition || minPrice || maxPrice) && (
                <button
                  type="button"
                  onClick={handleClearFilters}
                  className="text-xs text-rose-600 hover:underline font-semibold"
                >
                  ล้างตัวกรอง
                </button>
              )}
            </div>

            {/* Category Vertical List */}
            <div className="space-y-1 max-h-[580px] overflow-y-auto pr-1">
              <button
                type="button"
                onClick={() => setSelectedCategory("")}
                className={`w-full text-left px-3 py-2 rounded-xl text-xs font-semibold transition flex items-center justify-between ${
                  selectedCategory === ""
                    ? "bg-blue-600 text-white shadow-sm"
                    : "text-slate-700 hover:bg-slate-100"
                }`}
              >
                <div className="flex items-center gap-2">
                  <span>🏪</span>
                  <span>All Categories</span>
                </div>
                <span className={`text-[10px] px-2 py-0.5 rounded-full ${
                  selectedCategory === "" ? "bg-white/20 text-white" : "bg-slate-100 text-slate-500"
                }`}>
                  {selectedCategory === "" ? products.length : "ทั้งหมด"}
                </span>
              </button>

              {categories.map((c) => {
                const isSelected = selectedCategory === c.id;
                const icon = CATEGORY_ICONS[c.slug] || "📦";
                return (
                  <button
                    key={c.id}
                    type="button"
                    onClick={() => setSelectedCategory(isSelected ? "" : c.id)}
                    className={`w-full text-left px-3 py-2 rounded-xl text-xs font-medium transition flex items-center justify-between group ${
                      isSelected
                        ? "bg-blue-50 text-blue-700 font-bold border border-blue-200 shadow-xs"
                        : "text-slate-700 hover:bg-slate-50 border border-transparent"
                    }`}
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <span className="text-sm shrink-0">{icon}</span>
                      <div className="truncate">
                        <span className="block truncate font-semibold">{c.name_en}</span>
                        {c.name_th && (
                          <span className={`text-[10px] block truncate ${isSelected ? "text-blue-500" : "text-slate-400"}`}>
                            ({c.name_th})
                          </span>
                        )}
                      </div>
                    </div>
                    {isSelected && (
                      <CheckCircle className="w-3.5 h-3.5 text-blue-600 shrink-0 ml-1" />
                    )}
                  </button>
                );
              })}
            </div>

            {/* Condition Filter */}
            <div className="pt-3 border-t border-slate-100 space-y-2">
              <span className="text-xs font-bold text-slate-700 block">สภาพสินค้า (Condition)</span>
              <div className="grid grid-cols-2 gap-1.5">
                {[
                  { code: "", label: "ทั้งหมด" },
                  { code: "NEW", label: "ของใหม่" },
                  { code: "LIKE_NEW", label: "เหมือนใหม่" },
                  { code: "GOOD", label: "สภาพดี" },
                  { code: "FAIR", label: "สภาพพอใช้" },
                ].map((cond) => (
                  <button
                    key={cond.code}
                    type="button"
                    onClick={() => setSelectedCondition(cond.code)}
                    className={`px-2.5 py-1.5 rounded-lg text-xs font-medium text-center transition ${
                      selectedCondition === cond.code
                        ? "bg-slate-900 text-white font-bold"
                        : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                    }`}
                  >
                    {cond.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Province / Meetup Location Filter */}
            <div className="pt-3 border-t border-slate-100 space-y-2">
              <span className="text-xs font-bold text-slate-700 block">
                📍 พิกัดจังหวัดนัดรับ (Province)
              </span>
              <div className="grid grid-cols-2 gap-1.5">
                {[
                  { code: "", label: "ทุกจังหวัด" },
                  { code: "Bangkok", label: "กรุงเทพฯ" },
                  { code: "Chiang Mai", label: "เชียงใหม่" },
                  { code: "Phuket", label: "ภูเก็ต" },
                  { code: "Chon Buri", label: "ชลบุรี" },
                  { code: "Khon Kaen", label: "ขอนแก่น" },
                ].map((prov) => (
                  <button
                    key={prov.code}
                    type="button"
                    onClick={() => setSelectedProvince(prov.code)}
                    className={`px-2.5 py-1.5 rounded-lg text-xs font-medium text-center transition ${
                      selectedProvince === prov.code
                        ? "bg-blue-600 text-white font-bold"
                        : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                    }`}
                  >
                    {prov.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Price Filter */}
            <div className="pt-3 border-t border-slate-100 space-y-2">
              <span className="text-xs font-bold text-slate-700 block">ช่วงราคา (฿)</span>
              <div className="flex items-center gap-2">
                <input
                  type="number"
                  placeholder="ต่ำสุด"
                  value={minPrice}
                  onChange={(e) => setMinPrice(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-1.5 text-xs focus:outline-none focus:ring-1 focus:ring-blue-500"
                />
                <span className="text-slate-400 text-xs">-</span>
                <input
                  type="number"
                  placeholder="สูงสุด"
                  value={maxPrice}
                  onChange={(e) => setMaxPrice(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-1.5 text-xs focus:outline-none focus:ring-1 focus:ring-blue-500"
                />
              </div>
            </div>
          </div>
        </aside>

        {/* RIGHT CONTENT AREA: Sorting & Product Grid */}
        <div className="flex-1 w-full min-w-0 space-y-4">
          {/* Top Sort & Filter Bar */}
          <div className="bg-white border border-slate-200 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-3 shadow-xs">
            <div className="flex items-center gap-2 text-xs text-slate-600">
              <span className="font-medium">
                พบสินค้า <strong className="text-slate-900 font-extrabold">{products.length}</strong> รายการ
              </span>
              {activeCategoryObj && (
                <span className="inline-flex items-center gap-1 bg-blue-50 text-blue-700 px-2.5 py-1 rounded-full text-xs font-bold border border-blue-200">
                  <span>{activeCategoryObj.name_en}</span>
                  <button
                    type="button"
                    onClick={() => setSelectedCategory("")}
                    className="hover:text-rose-600 ml-0.5"
                    title="ล้างหมวดหมู่นี้"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </span>
              )}
              {selectedCondition && (
                <span className="inline-flex items-center gap-1 bg-slate-100 text-slate-700 px-2.5 py-1 rounded-full text-xs font-medium">
                  <span>{selectedCondition}</span>
                  <button
                    type="button"
                    onClick={() => setSelectedCondition("")}
                    className="hover:text-rose-600"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </span>
              )}
              {selectedProvince && (
                <span className="inline-flex items-center gap-1 bg-emerald-50 text-emerald-700 px-2.5 py-1 rounded-full text-xs font-bold border border-emerald-200">
                  <span>📍 {selectedProvince}</span>
                  <button
                    type="button"
                    onClick={() => setSelectedProvince("")}
                    className="hover:text-rose-600"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </span>
              )}
            </div>

            <div className="flex items-center gap-2 text-xs font-medium text-slate-600">
              <ArrowUpDown className="w-4 h-4 text-slate-400" />
              <span>Sort by:</span>
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                className="border border-slate-200 rounded-lg px-2.5 py-1.5 text-xs bg-white focus:outline-none focus:ring-2 focus:ring-blue-500 font-medium text-slate-800"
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
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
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
      </div>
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
