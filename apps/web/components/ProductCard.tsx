"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ShieldCheck, MapPin, Heart } from "lucide-react";

export interface ProductCardProps {
  id: string;
  title: string;
  price: number;
  originalPrice?: number;
  imageUrl?: string;
  conditionCode?: string;
  locationProvince: string;
  sellerRating?: number;
}

export function ProductCard({
  id,
  title,
  price,
  originalPrice,
  imageUrl,
  conditionCode = "GOOD",
  locationProvince,
  sellerRating = 4.8,
}: ProductCardProps) {
  const [isWishlisted, setIsWishlisted] = useState(false);

  useEffect(() => {
    const checkWishlist = () => {
      try {
        const raw = localStorage.getItem("handtoyou_wishlist");
        if (raw) {
          const list = JSON.parse(raw);
          if (Array.isArray(list)) {
            setIsWishlisted(list.some((item: any) => item.id === id));
          }
        }
      } catch {
        // ignore
      }
    };
    checkWishlist();
    window.addEventListener("handtoyou-wishlist-updated", checkWishlist);
    return () =>
      window.removeEventListener("handtoyou-wishlist-updated", checkWishlist);
  }, [id]);

  const toggleWishlist = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    try {
      const raw = localStorage.getItem("handtoyou_wishlist");
      const current: any[] = raw ? JSON.parse(raw) : [];
      const exists = current.some((item) => item.id === id);
      const updated = exists
        ? current.filter((item) => item.id !== id)
        : [
            ...current,
            {
              id,
              title,
              price,
              originalPrice,
              imageUrl:
                imageUrl ||
                "https://images.unsplash.com/photo-1526170375885-4d8ecf77b99f?w=600&auto=format&fit=crop",
              conditionCode,
              locationProvince,
              sellerRating,
            },
          ];
      localStorage.setItem("handtoyou_wishlist", JSON.stringify(updated));
      setIsWishlisted(!exists);
      window.dispatchEvent(new Event("handtoyou-wishlist-updated"));
    } catch {
      // ignore
    }
  };

  const discount =
    originalPrice && originalPrice > price
      ? Math.round(((originalPrice - price) / originalPrice) * 100)
      : null;

  return (
    <Link
      href={`/products/${id}`}
      className="group bg-white border border-slate-200 rounded-2xl overflow-hidden shadow-sm hover:shadow-xl transition-all duration-300 flex flex-col transform hover:-translate-y-1"
    >
      {/* Image Preview Container */}
      <div className="relative aspect-square w-full bg-slate-100 overflow-hidden">
        {imageUrl ? (
          <img
            src={imageUrl}
            alt={title}
            onError={(e) => {
              (e.target as HTMLImageElement).src =
                "https://images.unsplash.com/photo-1526170375885-4d8ecf77b99f?w=600&auto=format&fit=crop";
            }}
            className="w-full h-full object-cover group-hover:scale-105 transition duration-500"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-slate-300 text-sm font-medium">
            No Image
          </div>
        )}

        {/* Condition Tag */}
        <div className="absolute top-3 left-3 bg-white/90 backdrop-blur-md px-2.5 py-1 rounded-full text-[11px] font-bold text-slate-800 shadow-sm border border-slate-100 uppercase tracking-wider">
          {conditionCode.replace("_", " ")}
        </div>

        {discount && (
          <div className="absolute top-3 right-3 bg-rose-500 text-white px-2 py-0.5 rounded-full text-xs font-bold shadow-sm">
            -{discount}%
          </div>
        )}

        {/* Wishlist Heart Toggle Button */}
        <button
          type="button"
          onClick={toggleWishlist}
          aria-label={isWishlisted ? "ลบออกจากรายการโปรด" : "เพิ่มลงรายการโปรด"}
          className={`absolute bottom-3 right-3 w-8 h-8 rounded-full flex items-center justify-center shadow-md transition active:scale-90 ${
            isWishlisted
              ? "bg-rose-500 text-white"
              : "bg-white/90 backdrop-blur-md text-slate-600 hover:text-rose-500"
          }`}
        >
          <Heart className={`w-4 h-4 ${isWishlisted ? "fill-current" : ""}`} />
        </button>
      </div>

      {/* Card Details */}
      <div className="p-4 flex flex-col flex-1 justify-between">
        <div>
          <h3 className="font-semibold text-slate-900 line-clamp-2 text-sm group-hover:text-blue-600 transition">
            {title}
          </h3>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="text-lg font-extrabold text-blue-600">
              ฿{price.toLocaleString()}
            </span>
            {originalPrice && (
              <span className="text-xs text-slate-400 line-through">
                ฿{originalPrice.toLocaleString()}
              </span>
            )}
          </div>
        </div>

        <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
          <div className="flex items-center gap-1 truncate">
            <MapPin className="w-3.5 h-3.5 text-slate-400 shrink-0" />
            <span className="truncate">{locationProvince}</span>
          </div>
          <div className="flex items-center gap-1 text-emerald-600 font-medium">
            <ShieldCheck className="w-3.5 h-3.5" />
            <span>★ {sellerRating}</span>
          </div>
        </div>
      </div>
    </Link>
  );
}

