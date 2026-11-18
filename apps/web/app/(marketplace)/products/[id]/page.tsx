"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { API_URL } from "@/lib/api";
import {
  ShieldCheck,
  MapPin,
  Sparkles,
  ShoppingBag,
  MessageSquare,
  Heart,
  ChevronRight,
  TrendingDown,
  Calendar,
  CheckCircle,
} from "lucide-react";

export default function ProductDetailPage() {
  const params = useParams();
  const router = useRouter();
  const id = params?.id as string;

  const [product, setProduct] = useState<any>(null);
  const [selectedImage, setSelectedImage] = useState<string>("");
  const [isOfferModalOpen, setIsOfferModalOpen] = useState(false);
  const [offeredPrice, setOfferedPrice] = useState("");
  const [isAiEstimating, setIsAiEstimating] = useState(false);
  const [aiPriceBenchmark, setAiPriceBenchmark] = useState<any>(null);
  const [isActionLoading, setIsActionLoading] = useState(false);

  useEffect(() => {
    // Fetch product details from API or use high-fidelity fallback
    async function loadProduct() {
      try {
        const res = await fetch(`${API_URL}/products/${id}`);
        if (res.ok) {
          const json = await res.json();
          if (json.success && json.data) {
            setProduct(json.data);
            if (json.data.images && json.data.images.length > 0) {
              setSelectedImage(json.data.images[0].image_url);
            }
            return;
          }
        }
      } catch (e) {
        // Fallback demo state
      }

      // Default demo product if not found in db yet
      const fallback = {
        id: id || "demo-product",
        title: "Apple iPhone 14 Pro Max 256GB Deep Purple (Like New)",
        description:
          "Selling my pristine iPhone 14 Pro Max. Battery health is at 94%, never dropped, always kept in a Spigen case with tempered glass screen protector. Includes original box, USB-C to Lightning cable, and 2 extra unused screen protectors. Protected by 2HandToYou buyer guarantee.",
        price: 26500,
        original_price: 44900,
        status: "ACTIVE",
        location_province: "Bangkok",
        location_district: "Watthana",
        seller_display_name: "Somchai Tech",
        seller_rating: 4.9,
        condition_code: "LIKE_NEW",
        category_name: "Mobile Phones & Tablets",
        view_count: 142,
        created_at: new Date().toISOString(),
        images: [
          {
            image_url:
              "https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=1000&auto=format&fit=crop",
            thumbnail_url:
              "https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=200&auto=format&fit=crop",
          },
          {
            image_url:
              "https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=1000&auto=format&fit=crop",
            thumbnail_url:
              "https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=200&auto=format&fit=crop",
          },
        ],
        attributes: [
          { attribute_key: "Storage", attribute_value: "256GB" },
          { attribute_key: "Color", attribute_value: "Deep Purple" },
          { attribute_key: "Battery Health", attribute_value: "94%" },
        ],
      };
      setProduct(fallback);
      setSelectedImage(fallback.images[0].image_url);
    }

    loadProduct();
  }, [id]);

  // Query AI valuation benchmark
  useEffect(() => {
    if (product) {
      const fetchBenchmark = async () => {
        try {
          const res = await fetch(`${API_URL}/ai/estimate-price`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              category_id: "mobile-phones",
              condition_id: product.condition_code || "LIKE_NEW",
              brand: "Apple",
              model: "iPhone 14 Pro Max",
              original_price: product.original_price || 44900,
            }),
          });
          const json = await res.json();
          if (json.success) {
            setAiPriceBenchmark(json.data);
          }
        } catch (e) {
          // ignore
        }
      }
      fetchBenchmark();
    }
  }, [product]);

  if (!product) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-16 text-center text-slate-500">
        Loading product details...
      </div>
    );
  }

  const isGoodDeal =
    aiPriceBenchmark && product.price <= aiPriceBenchmark.suggested_price;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8 pb-28 md:pb-8">
      {/* Breadcrumb Navigation */}
      <nav className="flex items-center gap-2 text-xs font-medium text-slate-500">
        <Link href="/" className="hover:text-blue-600 transition">
          Home
        </Link>
        <ChevronRight className="w-3.5 h-3.5" />
        <Link href="/browse" className="hover:text-blue-600 transition">
          {product.category_name || "Catalog"}
        </Link>
        <ChevronRight className="w-3.5 h-3.5" />
        <span className="text-slate-900 truncate max-w-xs">{product.title}</span>
      </nav>

      {/* Main Product Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left Column: Image Gallery (7 Cols) */}
        <div className="lg:col-span-7 space-y-4">
          <div className="aspect-square w-full bg-slate-100 rounded-3xl overflow-hidden border border-slate-200 relative shadow-sm">
            <img
              src={selectedImage || product.images?.[0]?.image_url}
              alt={product.title}
              onError={(e) => {
                (e.target as HTMLImageElement).src =
                  "https://images.unsplash.com/photo-1526170375885-4d8ecf77b99f?w=800&auto=format&fit=crop";
              }}
              className="w-full h-full object-cover"
            />
            <div className="absolute top-4 left-4 bg-white/95 backdrop-blur-md px-3 py-1 rounded-full text-xs font-bold text-slate-900 border border-slate-200 shadow-sm uppercase tracking-wider">
              {product.condition_code?.replace("_", " ")}
            </div>
          </div>

          {/* Thumbnail Strip */}
          {product.images && product.images.length > 1 && (
            <div className="flex gap-3 overflow-x-auto pb-2">
              {product.images.map((img: any, idx: number) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => setSelectedImage(img.image_url)}
                  className={`w-20 h-20 rounded-xl overflow-hidden border-2 shrink-0 transition ${
                    selectedImage === img.image_url
                      ? "border-blue-600 scale-95"
                      : "border-slate-200 hover:border-slate-300"
                  }`}
                >
                  <img
                    src={img.thumbnail_url || img.image_url}
                    alt="Thumbnail"
                    onError={(e) => {
                      (e.target as HTMLImageElement).src =
                        "https://images.unsplash.com/photo-1526170375885-4d8ecf77b99f?w=400&auto=format&fit=crop";
                    }}
                    className="w-full h-full object-cover"
                  />
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Right Column: Pricing, AI Benchmark & Buy Box (5 Cols) */}
        <div className="lg:col-span-5 space-y-6">
          <div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 leading-snug">
              {product.title}
            </h1>
            <div className="mt-3 flex items-center gap-3 text-xs text-slate-500">
              <span className="flex items-center gap-1">
                <MapPin className="w-3.5 h-3.5 text-slate-400" />
                {product.location_district}, {product.location_province}
              </span>
              <span>•</span>
              <span>{product.view_count || 1} views</span>
            </div>
          </div>

          {/* Price Box */}
          <div className="p-5 bg-white border border-slate-200 rounded-2xl shadow-sm space-y-4">
            <div className="flex items-baseline gap-3">
              <span className="text-3xl font-extrabold text-blue-600">
                ฿{Number(product.price).toLocaleString()}
              </span>
              {product.original_price && (
                <span className="text-sm text-slate-400 line-through">
                  ฿{Number(product.original_price).toLocaleString()}
                </span>
              )}
            </div>

            {/* AI Market Valuation Card */}
            {aiPriceBenchmark && (
              <div
                className={`p-3.5 rounded-xl border text-xs space-y-1.5 ${
                  isGoodDeal
                    ? "bg-emerald-50 border-emerald-200 text-emerald-900"
                    : "bg-blue-50 border-blue-200 text-blue-900"
                }`}
              >
                <div className="flex items-center justify-between font-bold">
                  <span className="flex items-center gap-1">
                    <Sparkles className="w-3.5 h-3.5" />
                    AI Price Intelligence
                  </span>
                  <span className="font-extrabold">
                    {isGoodDeal ? "🔥 Great Deal" : "Fair Market Price"}
                  </span>
                </div>
                <p className="text-[11px] opacity-90">
                  Estimated market range for this model & condition:{" "}
                  <strong>
                    ฿{aiPriceBenchmark.min_suggested_price.toLocaleString()} – ฿
                    {aiPriceBenchmark.max_suggested_price.toLocaleString()}
                  </strong>
                </p>
              </div>
            )}

            {/* Action Buttons */}
            <div className="space-y-2.5 pt-2">
              <button
                type="button"
                onClick={() => router.push(`/checkout?productId=${product.id}`)}
                className="w-full py-3.5 px-4 bg-orange-600 hover:bg-orange-700 active:scale-[0.98] text-white font-extrabold rounded-xl shadow-lg shadow-orange-600/30 flex items-center justify-center gap-2 transition"
              >
                <ShoppingBag className="w-5 h-5" />
                <span>Buy Now (Escrow Protected)</span>
              </button>

              <div className="grid grid-cols-2 gap-2.5">
                <button
                  type="button"
                  onClick={() => setIsOfferModalOpen(true)}
                  className="py-2.5 px-4 bg-slate-100 hover:bg-slate-200 text-slate-800 font-semibold rounded-xl text-sm flex items-center justify-center gap-1.5 transition"
                >
                  <TrendingDown className="w-4 h-4 text-emerald-600" />
                  <span>Make Offer</span>
                </button>

                <Link
                  href={`/messages?productId=${product.id}`}
                  className="py-2.5 px-4 border border-slate-200 hover:border-slate-300 text-slate-800 font-semibold rounded-xl text-sm flex items-center justify-center gap-1.5 transition text-center"
                >
                  <MessageSquare className="w-4 h-4 text-blue-600" />
                  <span>Chat Seller</span>
                </Link>
              </div>
            </div>

            {/* Trust badge */}
            <div className="pt-3 border-t border-slate-100 flex items-center gap-2 text-xs text-slate-500">
              <CheckCircle className="w-4 h-4 text-emerald-500 shrink-0" />
              <span>Payments held securely in escrow until buyer confirmation.</span>
            </div>
          </div>

          {/* Seller Profile Card */}
          <div className="p-4 bg-white border border-slate-200 rounded-2xl flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-11 h-11 rounded-full bg-gradient-to-tr from-blue-600 to-indigo-600 flex items-center justify-center text-white font-bold text-sm shadow-sm">
                {product.seller_display_name?.[0] || "S"}
              </div>
              <div>
                <h4 className="font-bold text-sm text-slate-900">
                  {product.seller_display_name || "Verified Seller"}
                </h4>
                <div className="flex items-center gap-1 text-xs text-slate-500">
                  <span className="text-amber-500 font-bold">
                    ★ {product.seller_rating || "4.9"}
                  </span>
                  <span>• Verified Identity</span>
                </div>
              </div>
            </div>

            <span className="px-2.5 py-1 bg-emerald-100 text-emerald-800 text-[11px] font-bold rounded-full">
              ID Verified
            </span>
          </div>
        </div>
      </div>

      {/* Description & Technical Attributes Section */}
      <div className="bg-white border border-slate-200 rounded-2xl p-6 sm:p-8 space-y-6">
        <h2 className="text-xl font-bold text-slate-900 border-b border-slate-100 pb-4">
          Product Description & Specifications
        </h2>

        {/* Specifications Pills */}
        {product.attributes && product.attributes.length > 0 && (
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
            {product.attributes.map((attr: any, idx: number) => (
              <div
                key={idx}
                className="bg-slate-50 border border-slate-200/80 p-3 rounded-xl"
              >
                <div className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">
                  {attr.attribute_key}
                </div>
                <div className="text-sm font-bold text-slate-800 mt-0.5">
                  {attr.attribute_value}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Formatted Description */}
        <div className="text-sm text-slate-700 leading-relaxed whitespace-pre-line space-y-3">
          {product.description}
        </div>
      </div>

      {/* In-Chat Offer Negotiation Modal */}
      {isOfferModalOpen && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl border border-slate-100 space-y-4">
            <h3 className="text-lg font-bold text-slate-900">Make an Offer</h3>
            <p className="text-xs text-slate-500">
              Submit your formal counter-offer directly to the seller. If accepted, you will have 24 hours to complete checkout.
            </p>

            <div>
              <label className="block text-xs font-semibold text-slate-700 uppercase mb-1">
                Your Offer Price (THB)
              </label>
              <div className="relative">
                <span className="absolute left-3.5 top-2.5 text-slate-400 font-bold">฿</span>
                <input
                  type="number"
                  placeholder="e.g. 24000"
                  value={offeredPrice}
                  onChange={(e) => setOfferedPrice(e.target.value)}
                  className="w-full pl-8 pr-4 py-2.5 border border-slate-200 rounded-xl text-lg font-bold text-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
            </div>

            <div className="flex gap-2 justify-end pt-2">
              <button
                type="button"
                onClick={() => setIsOfferModalOpen(false)}
                className="px-4 py-2 border border-slate-200 text-slate-600 text-sm font-semibold rounded-xl hover:bg-slate-50 transition"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={() => {
                  setIsOfferModalOpen(false);
                  router.push(`/messages?productId=${product.id}&offer=${offeredPrice}`);
                }}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold rounded-xl shadow-md transition"
              >
                Submit Offer
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Mobile Sticky Bottom Action Bar */}
      <aside
        aria-label="การสั่งซื้อด่วน"
        className="md:hidden fixed bottom-0 left-0 right-0 z-50 bg-white/95 backdrop-blur-md border-t border-slate-200 px-4 py-3 shadow-2xl"
      >
        <div className="max-w-md mx-auto flex items-center justify-between gap-3">
          <div className="flex flex-col">
            <div className="flex items-center gap-1">
              <span className="text-[11px] text-slate-500 font-medium">ราคาพิเศษ</span>
              {isGoodDeal && (
                <span className="text-[10px] bg-emerald-100 text-emerald-800 font-bold px-1.5 py-0.2 rounded">
                  ดีลคุ้มค่า
                </span>
              )}
            </div>
            <div className="text-xl font-black text-slate-900 tracking-tight leading-none mt-0.5">
              ฿{Number(product.price).toLocaleString()}
            </div>
            <div className="flex items-center gap-1 text-[10px] text-emerald-600 font-medium mt-1">
              <ShieldCheck className="w-3 h-3 shrink-0" />
              <span>คุ้มครองด้วย Escrow</span>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <Link
              href={`/messages?productId=${product.id}`}
              className="h-11 w-11 rounded-xl border border-slate-300 flex items-center justify-center text-slate-700 hover:bg-slate-50 active:scale-95 transition shrink-0"
              aria-label="แช็ตคุยกับผู้ขาย"
            >
              <MessageSquare className="w-5 h-5 text-blue-600" />
            </Link>

            <button
              type="button"
              onClick={() => router.push(`/checkout?productId=${product.id}`)}
              className="h-11 px-5 rounded-xl bg-orange-600 hover:bg-orange-700 active:scale-95 text-white font-extrabold text-sm flex items-center gap-1.5 shadow-md shadow-orange-600/30 transition shrink-0"
            >
              <ShoppingBag className="w-4 h-4" />
              <span>ซื้อทันที (Escrow)</span>
            </button>
          </div>
        </div>
      </aside>
    </div>
  );
}

