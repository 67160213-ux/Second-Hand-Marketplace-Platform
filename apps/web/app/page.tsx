"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Sparkles, ArrowRight, CheckCircle2, Bell } from "lucide-react";
import { ProductCard } from "@/components/ProductCard";
import { HomeSearchBar } from "@/components/HomeSearchBar";
import { API_URL } from "@/lib/api";

const INITIAL_FEATURED = [
  {
    id: "3b71a508-967d-40d1-88ab-1c2afc2a3d3b",
    title: "Apple iPhone 14 Pro Max 256GB Deep Purple (Like New)",
    price: 26500,
    originalPrice: 44900,
    imageUrl: "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=600&auto=format&fit=crop",
    conditionCode: "LIKE_NEW",
    locationProvince: "Bangkok",
    sellerRating: 4.9,
  },
  {
    id: "442b0523-2f44-462f-9b9e-ce74f226c074",
    title: "Apple iPhone 15 Pro 128GB Natural Titanium เครื่องศูนย์ไทย สภาพ 99%",
    price: 31900,
    originalPrice: 41900,
    imageUrl: "https://images.unsplash.com/photo-1511707171634-5f897ff025a0?w=600&auto=format&fit=crop",
    conditionCode: "LIKE_NEW",
    locationProvince: "Bangkok",
    sellerRating: 5.0,
  },
  {
    id: "prod-sony-xm5",
    title: "Sony WH-1000XM5 Wireless Noise-Cancelling Headphones",
    price: 8900,
    originalPrice: 14990,
    imageUrl: "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop",
    conditionCode: "NEW",
    locationProvince: "Chiang Mai",
    sellerRating: 5.0,
  },
  {
    id: "prod-macbook-m2",
    title: "MacBook Air 13-inch (M2 Chip, 8GB, 256GB) Midnight",
    price: 27900,
    originalPrice: 34900,
    imageUrl: "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=600&auto=format&fit=crop",
    conditionCode: "LIKE_NEW",
    locationProvince: "Bangkok",
    sellerRating: 4.9,
  },
];

export default function HomePage() {
  const [featuredProducts, setFeaturedProducts] = useState<any[]>(INITIAL_FEATURED);
  const [recommendedProducts, setRecommendedProducts] = useState<any[]>([]);
  const [recAlert, setRecAlert] = useState<string | null>(null);
  const [recSignals, setRecSignals] = useState<string[]>([]);

  useEffect(() => {
    async function loadRealFeatured() {
      try {
        const res = await fetch(`${API_URL}/products?limit=8`);
        if (res.ok) {
          const json = await res.json();
          if (json.success && Array.isArray(json.data) && json.data.length > 0) {
            const mapped = json.data.slice(0, 8).map((item: any) => ({
              id: item.id,
              title: item.title,
              price: Number(item.price),
              originalPrice: item.original_price ? Number(item.original_price) : undefined,
              imageUrl:
                item.images?.[0]?.thumbnail_url ||
                item.images?.[0]?.image_url ||
                "https://images.unsplash.com/photo-1526170375885-4d8ecf77b99f?w=600&auto=format&fit=crop",
              conditionCode: item.condition_code || "LIKE_NEW",
              locationProvince: item.location_province || "Bangkok",
              sellerRating: item.seller_rating || 4.9,
            }));
            setFeaturedProducts(mapped);
          }
        }
      } catch {
        // Keep initial featured items if API is unreachable
      }
    }
    async function loadPersonalizedRecommendations() {
      try {
        const viewed = typeof window !== "undefined" ? localStorage.getItem("2hand_viewed_ids") || "" : "";
        const keywords = typeof window !== "undefined" ? localStorage.getItem("2hand_search_keywords") || "" : "";
        const cats = typeof window !== "undefined" ? localStorage.getItem("2hand_pref_categories") || "" : "";
        const params = new URLSearchParams({ limit: "4" });
        if (viewed) params.set("viewed_ids", viewed);
        if (keywords) params.set("keywords", keywords);
        if (cats) params.set("categories", cats);

        const res = await fetch(`${API_URL}/ai/recommendations?${params.toString()}`);
        if (res.ok) {
          const json = await res.json();
          const data = json.data;
          if (data?.items?.length) {
            setRecommendedProducts(
              data.items.map((p: any) => ({
                id: p.id,
                title: p.title,
                price: p.price,
                originalPrice: p.original_price,
                imageUrl: p.thumbnail_url || INITIAL_FEATURED[0].imageUrl,
                conditionCode: p.condition_code || "GOOD",
                locationProvince: p.location_province || "Bangkok",
                sellerRating: 4.9,
                matchReason: p.match_reason,
                similarityScore: p.similarity_score,
                isNewArrival: p.is_new_arrival,
              }))
            );
            setRecAlert(data.new_arrivals_alert || null);
            setRecSignals(data.signals_used || []);
          }
        }
      } catch {
        // Ignore if AI recommendation service is warming up
      }
    }
    loadRealFeatured();
    loadPersonalizedRecommendations();
  }, []);

  return (
    <div className="space-y-12 pb-16">
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-b from-blue-50/80 via-white to-transparent pt-12 pb-16 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto text-center space-y-6">
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-blue-100 text-blue-800 text-xs font-semibold shadow-sm">
            <Sparkles className="w-3.5 h-3.5 text-blue-600" />
            <span>AI Valuation & Fraud Shield Engine Active</span>
          </div>

          <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight text-slate-900 leading-[1.15]">
            Buy & Sell Second-Hand with <br className="hidden sm:inline" />
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-indigo-600">
              Artificial Intelligence
            </span>
          </h1>

          <p className="text-base sm:text-lg text-slate-600 max-w-2xl mx-auto leading-relaxed">
            The open-source marketplace that inspects duplicate photos, recommends fair prices, and generates high-converting listings in seconds.
          </p>

          {/* Interactive Search Bar with Live Matching */}
          <HomeSearchBar />

          {/* Trust badges */}
          <div className="pt-4 flex flex-wrap items-center justify-center gap-6 text-xs text-slate-500 font-medium">
            <span className="flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-500" /> Duplicate Photo Protection
            </span>
            <span className="flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-500" /> Fair Price Range Estimation
            </span>
            <span className="flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-500" /> Escrow Protected Checkout
            </span>
          </div>
        </div>
      </section>

      {/* 24 Categories Showcase Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
              <span>หมวดหมู่สินค้ายอดนิยม</span>
              <span className="text-xs bg-blue-100 text-blue-700 font-extrabold px-2.5 py-0.5 rounded-full">
                24 หมวดหมู่ (120+ รายการ)
              </span>
            </h2>
            <p className="text-xs sm:text-sm text-slate-500">
              เลือกดูสินค้ามือสองคุณภาพดีจากผู้ขายที่ได้รับการยืนยันตัวตนทั่วประเทศไทย
            </p>
          </div>
          <Link
            href="/browse"
            className="text-xs sm:text-sm font-semibold text-blue-600 hover:text-blue-700 flex items-center gap-1 shrink-0"
          >
            ดูครบทั้ง 24 หมวดหมู่ <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-6 gap-3">
          {[
            { name: "Electronics", nameTh: "อุปกรณ์ไอที", href: "/browse?category_id=a08837f0-97b2-40fe-b36a-01e4731e58d6", icon: "💻" },
            { name: "Mobile & Tablets", nameTh: "มือถือ/แท็บเล็ต", href: "/browse?category_id=516bec0e-a891-4705-afe9-d1f4d34a2865", icon: "📱" },
            { name: "Computers", nameTh: "โน้ตบุ๊ก/คอมฯ", href: "/browse?category_id=1946f1d7-74ad-4bed-96d5-cd48caa166c9", icon: "🖥️" },
            { name: "Cameras", nameTh: "กล้องถ่ายภาพ", href: "/browse?category_id=933c99d1-5c79-4abc-af2c-400cf2c4b2dd", icon: "📷" },
            { name: "Audio & Music", nameTh: "เครื่องเสียง/ดนตรี", href: "/browse?category_id=d0500e50-3e06-4a75-9db3-258238fcdb1c", icon: "🎧" },
            { name: "Gaming", nameTh: "เครื่องเล่นเกม", href: "/browse?category_id=4882a12c-4d3d-4f10-b68d-47e3e819d316", icon: "🎮" },
            { name: "Fashion", nameTh: "เสื้อผ้าแฟชั่น", href: "/browse?category_id=ec9f0809-9230-458d-b385-194cb340b677", icon: "👕" },
            { name: "Watches & Luxury", nameTh: "นาฬิกาแบรนด์เนม", href: "/browse?category_id=c79868e8-9373-442e-8ac8-671582db01dc", icon: "⌚" },
            { name: "Home & Furniture", nameTh: "เฟอร์นิเจอร์", href: "/browse?category_id=e48e4cf4-45aa-4b27-a01d-bb26d00d3624", icon: "🛋️" },
            { name: "Vehicles & Parts", nameTh: "ยานยนต์/อะไหล่", href: "/browse?category_id=6c5fe4d2-9b78-47f8-af4b-9771a838899d", icon: "🚗" },
            { name: "Sports & Fitness", nameTh: "อุปกรณ์กีฬา", href: "/browse?category_id=18d6ccfa-62f3-4158-8263-7843556300e3", icon: "🏸" },
            { name: "Toys & Hobbies", nameTh: "ของเล่น/ฟิกเกอร์", href: "/browse?category_id=39bdd308-e6ee-461b-8048-a4af906fa51c", icon: "🧸" },
          ].map((cat, idx) => (
            <Link
              key={idx}
              href={cat.href}
              className="bg-white border border-slate-200 hover:border-blue-500 hover:shadow-md transition-all duration-200 p-3 rounded-2xl flex items-center gap-2.5 group"
            >
              <span className="text-2xl group-hover:scale-110 transition">{cat.icon}</span>
              <div className="min-w-0">
                <div className="text-xs font-bold text-slate-800 group-hover:text-blue-600 truncate transition">
                  {cat.name}
                </div>
                <div className="text-[10px] text-slate-400 truncate">
                  {cat.nameTh}
                </div>
              </div>
            </Link>
          ))}
        </div>
      </section>

      {/* Personalized AI Recommendations */}
      {recommendedProducts.length > 0 && (
        <section
          className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-5"
          data-testid="personalized-recommendations"
        >
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-2xl font-bold text-slate-900 tracking-tight">
                  🎯 AI แนะนำสำหรับคุณ (Personalized For You)
                </h2>
                <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-indigo-100 text-indigo-700">
                  ML Similarity
                </span>
              </div>
              <p className="text-sm text-slate-500">
                วิเคราะห์จาก: {recSignals.join(" • ")}
              </p>
            </div>
            {recAlert && (
              <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-amber-50 border border-amber-200 text-amber-800 text-xs font-semibold">
                <Bell className="w-3.5 h-3.5 text-amber-600" />
                <span>{recAlert}</span>
              </div>
            )}
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {recommendedProducts.map((item) => (
              <div key={`rec-${item.id}`} className="space-y-1.5">
                <ProductCard {...item} />
                <div className="px-2 py-1 rounded-lg bg-indigo-50/70 border border-indigo-100 flex items-center justify-between gap-2 text-[11px] text-indigo-800">
                  <span className="truncate font-medium">{item.matchReason}</span>
                  <span className="font-bold shrink-0">
                    {Math.round((item.similarityScore || 0.8) * 100)}% Match
                  </span>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Featured Catalog Discovery */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-slate-900 tracking-tight">
              Recently Listed & Verified
            </h2>
            <p className="text-sm text-slate-500">
              Fresh second-hand listings verified by automated perceptual image hashing.
            </p>
          </div>
          <Link
            href="/browse"
            className="text-sm font-semibold text-blue-600 hover:text-blue-700 flex items-center gap-1"
          >
            Explore all <ArrowRight className="w-4 h-4" />
          </Link>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {featuredProducts.map((item) => (
            <ProductCard key={item.id} {...item} />
          ))}
        </div>
      </section>
    </div>
  );
}

