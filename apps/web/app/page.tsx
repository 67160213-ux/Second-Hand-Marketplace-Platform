import Link from "next/link";
import { Sparkles, Shield, Search, ArrowRight, Zap, CheckCircle2 } from "lucide-react";
import { ProductCard } from "@/components/ProductCard";

export default function HomePage() {
  const mockFeatured = [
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

          {/* Search Bar */}
          <div className="max-w-xl mx-auto pt-2">
            <form className="relative flex items-center shadow-lg shadow-blue-500/10 rounded-full border border-slate-200 bg-white p-1.5">
              <Search className="w-5 h-5 text-slate-400 ml-3" />
              <input
                type="text"
                placeholder="What are you looking for today? (e.g. Sony A7, iPhone, Rolex)"
                className="w-full bg-transparent px-3 py-2 text-sm focus:outline-none text-slate-800 placeholder-slate-400"
              />
              <button
                type="submit"
                className="bg-blue-600 hover:bg-blue-700 text-white px-5 py-2 rounded-full text-sm font-semibold transition shrink-0"
              >
                Search
              </button>
            </form>
          </div>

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
          {mockFeatured.map((item) => (
            <ProductCard key={item.id} {...item} />
          ))}
        </div>
      </section>
    </div>
  );
}

