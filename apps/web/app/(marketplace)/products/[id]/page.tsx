"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { API_URL } from "@/lib/api";
import { ProductCard } from "@/components/ProductCard";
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
  Tag,
  ArrowRight,
  Layers,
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
  const [similarProducts, setSimilarProducts] = useState<any[]>([]);
  const [recommendedProducts, setRecommendedProducts] = useState<any[]>([]);
  const [similarityFilter, setSimilarityFilter] = useState<"ALL" | "NAME" | "CATEGORY">("ALL");
  const [addedToCartToast, setAddedToCartToast] = useState(false);
  const [isWishlisted, setIsWishlisted] = useState(false);
  const [translatedDesc, setTranslatedDesc] = useState<string | null>(null);
  const [isTranslatingDesc, setIsTranslatingDesc] = useState(false);

  const handleTranslateDescription = async () => {
    if (translatedDesc) {
      setTranslatedDesc(null);
      return;
    }
    if (!product?.description) return;
    setIsTranslatingDesc(true);
    try {
      const hasThai = /[\u0E00-\u0E7F]/.test(product.description);
      const res = await fetch(`${API_URL}/ai/translate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: product.description,
          target_lang: hasThai ? "en" : "th",
        }),
      });
      if (res.ok) {
        const json = await res.json();
        if (json.data?.translated_text) {
          setTranslatedDesc(json.data.translated_text);
        }
      }
    } catch {
      // ignore
    } finally {
      setIsTranslatingDesc(false);
    }
  };

  const handleAddToCart = () => {
    if (!product) return;
    try {
      const raw = localStorage.getItem("handtoyou_cart");
      const current: any[] = raw ? JSON.parse(raw) : [];
      const exists = current.some((i) => i.product_id === product.id);
      if (!exists) {
        current.push({
          id: `cart-${Date.now()}`,
          product_id: product.id,
          product_title: product.title,
          product_price: Number(product.price),
          product_image_url:
            product.images?.[0]?.thumbnail_url ||
            product.images?.[0]?.image_url ||
            "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=400&auto=format&fit=crop",
          seller_id: product.seller_id || "seller-somchai",
        });
        localStorage.setItem("handtoyou_cart", JSON.stringify(current));
        window.dispatchEvent(new Event("handtoyou-cart-updated"));
      }
      setAddedToCartToast(true);
      setTimeout(() => setAddedToCartToast(false), 2500);
    } catch {
      // ignore
    }
  };

  const handleToggleWishlist = () => {
    if (!product) return;
    try {
      const raw = localStorage.getItem("handtoyou_wishlist");
      const current: any[] = raw ? JSON.parse(raw) : [];
      const exists = current.some((i) => i.id === product.id);
      const updated = exists
        ? current.filter((i) => i.id !== product.id)
        : [
            ...current,
            {
              id: product.id,
              title: product.title,
              price: Number(product.price),
              originalPrice: product.original_price
                ? Number(product.original_price)
                : undefined,
              imageUrl:
                product.images?.[0]?.thumbnail_url ||
                product.images?.[0]?.image_url ||
                "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=400&auto=format&fit=crop",
              conditionCode: product.condition_code || "LIKE_NEW",
              locationProvince: product.location_province || "Bangkok",
              sellerRating: product.seller_rating || 4.9,
            },
          ];
      localStorage.setItem("handtoyou_wishlist", JSON.stringify(updated));
      setIsWishlisted(!exists);
      window.dispatchEvent(new Event("handtoyou-wishlist-updated"));
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    // Fetch product details from API or use high-fidelity fallback
    async function loadProduct() {
      try {
        const res = await fetch(`${API_URL}/products/${id}`);
        if (res.ok) {
          const json = await res.json();
          if (json.success && json.data) {
            setProduct(json.data);
            if (typeof window !== "undefined") {
              try {
                const prevViewed = (localStorage.getItem("2hand_viewed_ids") || "")
                  .split(",")
                  .filter(Boolean);
                const nextViewed = Array.from(new Set([json.data.id, ...prevViewed])).slice(0, 12);
                localStorage.setItem("2hand_viewed_ids", nextViewed.join(","));
                if (json.data.category_id) {
                  const prevCats = (localStorage.getItem("2hand_pref_categories") || "")
                    .split(",")
                    .filter(Boolean);
                  const nextCats = Array.from(new Set([json.data.category_id, ...prevCats])).slice(0, 6);
                  localStorage.setItem("2hand_pref_categories", nextCats.join(","));
                }
              } catch {
                // ignore storage error
              }
            }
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
              "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=1000&auto=format&fit=crop",
            thumbnail_url:
              "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=200&auto=format&fit=crop",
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

  // Query AI valuation benchmark & Load Similar / Recommended Products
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
      };

      const fetchSimilarAndRecommended = async () => {
        const stopWords = new Set([
          "and",
          "the",
          "with",
          "for",
          "new",
          "like",
          "pro",
          "max",
          "mini",
          "plus",
          "black",
          "white",
          "gray",
          "silver",
          "สภาพ",
          "เครื่อง",
          "พร้อม",
          "ของแท้",
          "สวย",
        ]);
        const rawWords = String(product.title || "")
          .toLowerCase()
          .split(/[\s,()/-]+/)
          .filter((w) => w.length >= 3 && !stopWords.has(w));
        const primaryBrandOrKeyword = rawWords[0] || "";

        const collectedMap = new Map<string, any>();

        try {
          const requests: Promise<Response>[] = [
            fetch(`${API_URL}/products?sort=views&limit=36`),
          ];
          if (product.category_id) {
            requests.unshift(
              fetch(
                `${API_URL}/products?category_id=${encodeURIComponent(product.category_id)}&limit=24`
              )
            );
          }
          if (primaryBrandOrKeyword) {
            requests.unshift(
              fetch(
                `${API_URL}/products?q=${encodeURIComponent(primaryBrandOrKeyword)}&limit=20`
              )
            );
          }

          const responses = await Promise.allSettled(requests);
          for (const resItem of responses) {
            if (resItem.status === "fulfilled" && resItem.value.ok) {
              const json = await resItem.value.json();
              if (json.success && Array.isArray(json.data)) {
                for (const item of json.data) {
                  if (item.id && item.id !== product.id) {
                    collectedMap.set(item.id, item);
                  }
                }
              }
            }
          }
        } catch (e) {
          // fallback handled below
        }

        const candidates = Array.from(collectedMap.values());
        if (candidates.length > 0) {
          const scored = candidates.map((item) => {
            const titleLower = String(item.title || "").toLowerCase();
            let matchedCount = 0;
            for (const kw of rawWords) {
              if (titleLower.includes(kw)) {
                matchedCount += 1;
              }
            }
            const isNameMatch = matchedCount > 0;
            const isSameCategory =
              Boolean(
                product.category_id && item.category_id === product.category_id
              ) ||
              Boolean(
                product.category_name &&
                  item.category_name === product.category_name
              );

            const score =
              matchedCount * 45 +
              (isSameCategory ? 50 : 0) +
              (item.view_count ? Math.min(Number(item.view_count) / 100, 10) : 0);

            return {
              ...item,
              _isNameMatch: isNameMatch,
              _isSameCategory: isSameCategory,
              _score: score,
            };
          });

          const similar = scored
            .filter((x) => x._isNameMatch || x._isSameCategory)
            .sort((a, b) => b._score - a._score);

          const finalSimilar =
            similar.length >= 4
              ? similar.slice(0, 8)
              : [
                  ...similar,
                  ...scored
                    .filter((x) => !similar.some((s) => s.id === x.id))
                    .slice(0, 8 - similar.length),
                ];

          const similarIds = new Set(finalSimilar.map((x) => x.id));
          const recommended = scored
            .filter((x) => !similarIds.has(x.id))
            .sort((a, b) => (b.view_count || 0) - (a.view_count || 0))
            .slice(0, 4);

          setSimilarProducts(finalSimilar);
          setRecommendedProducts(
            recommended.length > 0 ? recommended : finalSimilar.slice(0, 4)
          );
          return;
        }

        // High-fidelity fallback if API is offline
        const fallbackList = [
          {
            id: "3b71a508-967d-40d1-88ab-1c2afc2a3d3b",
            title: "Apple iPhone 14 Pro Max 256GB Deep Purple (Like New)",
            price: 26500,
            original_price: 44900,
            condition_code: "LIKE_NEW",
            location_province: "Bangkok",
            seller_rating: 4.9,
            category_name: "Mobile Phones & Tablets",
            _isNameMatch: true,
            _isSameCategory: true,
            images: [
              {
                image_url:
                  "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=600&auto=format&fit=crop",
              },
            ],
          },
          {
            id: "prod-ipad-m2",
            title: "Apple iPad Pro 11-inch (M2, 128GB Wi-Fi) Space Gray สภาพสวยไร้รอย",
            price: 23900,
            original_price: 32900,
            condition_code: "LIKE_NEW",
            location_province: "Bangkok",
            seller_rating: 4.9,
            category_name: "Mobile Phones & Tablets",
            _isNameMatch: true,
            _isSameCategory: true,
            images: [
              {
                image_url:
                  "https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=600&auto=format&fit=crop",
              },
            ],
          },
          {
            id: "prod-s23-ultra",
            title: "Samsung Galaxy S23 Ultra 5G (512GB, 12GB RAM) Phantom Black",
            price: 24900,
            original_price: 43900,
            condition_code: "GOOD",
            location_province: "Chiang Mai",
            seller_rating: 4.8,
            category_name: "Mobile Phones & Tablets",
            _isNameMatch: false,
            _isSameCategory: true,
            images: [
              {
                image_url:
                  "https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=600&auto=format&fit=crop",
              },
            ],
          },
          {
            id: "prod-macbook-m2",
            title: "MacBook Air 13-inch (M2 Chip, 8GB, 256GB) Midnight",
            price: 27900,
            original_price: 34900,
            condition_code: "LIKE_NEW",
            location_province: "Bangkok",
            seller_rating: 4.9,
            category_name: "Computers & Laptops",
            _isNameMatch: true,
            _isSameCategory: false,
            images: [
              {
                image_url:
                  "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=600&auto=format&fit=crop",
              },
            ],
          },
        ].filter((item) => item.id !== product.id);

        setSimilarProducts(fallbackList);
        setRecommendedProducts(fallbackList);
      };

      fetchBenchmark();
      fetchSimilarAndRecommended();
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
        <Link
          href={
            product.category_id
              ? `/browse?category_id=${product.category_id}`
              : "/browse"
          }
          className="hover:text-blue-600 transition"
        >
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
                  onClick={handleAddToCart}
                  className="py-2.5 px-4 bg-blue-50 hover:bg-blue-100 text-blue-700 border border-blue-200 font-bold rounded-xl text-sm flex items-center justify-center gap-1.5 transition"
                >
                  <ShoppingBag className="w-4 h-4 text-blue-600" />
                  <span>{addedToCartToast ? "✓ เพิ่มลงตะกร้าแล้ว" : "Add to Cart"}</span>
                </button>

                <button
                  type="button"
                  onClick={handleToggleWishlist}
                  className={`py-2.5 px-4 border font-bold rounded-xl text-sm flex items-center justify-center gap-1.5 transition ${
                    isWishlisted
                      ? "bg-rose-50 border-rose-200 text-rose-600"
                      : "bg-white border-slate-200 hover:border-rose-300 text-slate-700"
                  }`}
                >
                  <Heart className={`w-4 h-4 ${isWishlisted ? "fill-current text-rose-500" : "text-rose-500"}`} />
                  <span>{isWishlisted ? "Saved in Wishlist" : "Save Wishlist"}</span>
                </button>
              </div>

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
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
          <h2 className="text-xl font-bold text-slate-900">
            Product Description & Specifications
          </h2>
          <button
            type="button"
            onClick={handleTranslateDescription}
            disabled={isTranslatingDesc}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-indigo-50 hover:bg-indigo-100 text-indigo-700 text-xs font-semibold transition border border-indigo-200"
          >
            <span>🌐</span>
            <span>
              {isTranslatingDesc
                ? "กำลังแปลภาษา..."
                : translatedDesc
                ? "แสดงภาษาต้นฉบับ"
                : "แปลรายละเอียด (TH ↔ EN)"}
            </span>
          </button>
        </div>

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
          {translatedDesc || product.description}
        </div>
      </div>

      {/* Similar & Same-Category Products Section */}
      <section
        aria-label="สินค้าที่คล้ายกันและอยู่ในหมวดเดียวกัน"
        className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 space-y-6 shadow-xs"
      >
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-4">
          <div className="space-y-1">
            <div className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-blue-50 text-blue-700 text-[11px] font-bold">
              <Sparkles className="w-3.5 h-3.5 text-blue-600" />
              <span>AI Smart Recommendation</span>
            </div>
            <h2 className="text-xl sm:text-2xl font-extrabold text-slate-900 tracking-tight">
              สินค้าที่คล้ายกันและในหมวดหมู่เดียวกัน
            </h2>
            <p className="text-xs sm:text-sm text-slate-500">
              คัดสรรจากชื่อรุ่นที่ใกล้เคียงกันและสินค้าในหมวด{" "}
              <strong className="text-slate-700">
                {product.category_name || "เดียวกัน"}
              </strong>{" "}
              พร้อมการคุ้มครองด้วย Escrow
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2 shrink-0">
            {[
              { key: "ALL", label: "ทั้งหมด" },
              { key: "NAME", label: "ชื่อ/รุ่นใกล้เคียงกัน" },
              { key: "CATEGORY", label: "ในหมวดเดียวกัน" },
            ].map((tab) => (
              <button
                key={tab.key}
                type="button"
                onClick={() =>
                  setSimilarityFilter(tab.key as "ALL" | "NAME" | "CATEGORY")
                }
                className={`px-3 py-1.5 rounded-full text-xs font-bold transition ${
                  similarityFilter === tab.key
                    ? "bg-blue-600 text-white shadow-sm"
                    : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                }`}
              >
                {tab.label}
              </button>
            ))}

            <Link
              href={
                product.category_id
                  ? `/browse?category_id=${product.category_id}`
                  : "/browse"
              }
              className="ml-2 text-xs font-bold text-blue-600 hover:text-blue-700 flex items-center gap-1"
            >
              <span>ดูทั้งหมดในหมวดนี้</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>

        {(() => {
          const filteredSimilar = similarProducts.filter((item) => {
            if (similarityFilter === "NAME") return item._isNameMatch;
            if (similarityFilter === "CATEGORY") return item._isSameCategory;
            return true;
          });
          const displayList =
            filteredSimilar.length > 0 ? filteredSimilar : similarProducts;

          return displayList.length > 0 ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
              {displayList.slice(0, 8).map((item) => (
                <div key={item.id} className="flex flex-col space-y-1.5">
                  <div className="flex items-center gap-1.5 px-1">
                    {item._isNameMatch ? (
                      <span className="inline-flex items-center gap-1 text-[10px] font-bold text-indigo-700 bg-indigo-50 border border-indigo-200/80 px-2 py-0.5 rounded-full">
                        <Sparkles className="w-2.5 h-2.5 text-indigo-600" />
                        <span>ชื่อ/รุ่นใกล้เคียงกัน</span>
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 text-[10px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200/80 px-2 py-0.5 rounded-full">
                        <Tag className="w-2.5 h-2.5 text-emerald-600" />
                        <span>หมวดหมู่เดียวกัน</span>
                      </span>
                    )}
                  </div>
                  <ProductCard
                    id={item.id}
                    title={item.title}
                    price={Number(item.price)}
                    originalPrice={
                      item.original_price ? Number(item.original_price) : undefined
                    }
                    imageUrl={
                      item.images?.[0]?.thumbnail_url ||
                      item.images?.[0]?.image_url ||
                      item.imageUrl
                    }
                    conditionCode={item.condition_code || item.conditionCode}
                    locationProvince={
                      item.location_province || item.locationProvince || "Bangkok"
                    }
                    sellerRating={item.seller_rating || item.sellerRating || 4.9}
                  />
                </div>
              ))}
            </div>
          ) : (
            <div className="py-10 text-center text-xs text-slate-400">
              กำลังโหลดรายการสินค้าใกล้เคียง...
            </div>
          );
        })()}
      </section>

      {/* Recommended Popular Products Section */}
      {recommendedProducts.length > 0 && (
        <section
          aria-label="สินค้าแนะนำยอดนิยม"
          className="space-y-5 pt-2"
        >
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-extrabold text-slate-900 tracking-tight flex items-center gap-2">
                <Layers className="w-5 h-5 text-blue-600" />
                <span>สินค้าแนะนำที่คุณอาจสนใจ (Recommended For You)</span>
              </h2>
              <p className="text-xs sm:text-sm text-slate-500 mt-0.5">
                รายการสินค้ามือสองสภาพดีที่ได้รับความนิยมสูงสุดและผ่านการประเมินราคา AI Fair Price
              </p>
            </div>
            <Link
              href="/browse"
              className="text-xs sm:text-sm font-bold text-blue-600 hover:text-blue-700 flex items-center gap-1 shrink-0"
            >
              <span>ดูแคตตาล็อกทั้งหมด</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
            {recommendedProducts.slice(0, 4).map((item) => (
              <ProductCard
                key={item.id}
                id={item.id}
                title={item.title}
                price={Number(item.price)}
                originalPrice={
                  item.original_price ? Number(item.original_price) : undefined
                }
                imageUrl={
                  item.images?.[0]?.thumbnail_url ||
                  item.images?.[0]?.image_url ||
                  item.imageUrl
                }
                conditionCode={item.condition_code || item.conditionCode}
                locationProvince={
                  item.location_province || item.locationProvince || "Bangkok"
                }
                sellerRating={item.seller_rating || item.sellerRating || 4.9}
              />
            ))}
          </div>
        </section>
      )}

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

