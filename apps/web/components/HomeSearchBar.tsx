"use client";

import { useState, useEffect, useRef } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { Search, X, Sparkles, ArrowRight, ShieldCheck, Tag } from "lucide-react";
import { API_URL } from "@/lib/api";

const POPULAR_SEARCHES = [
  "Sony A7",
  "iPhone",
  "Rolex",
  "MacBook",
  "Fujifilm",
  "iPad",
  "หูฟัง Sony",
];

export function HomeSearchBar() {
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [suggestions, setSuggestions] = useState<any[]>([]);
  const [isOpen, setIsOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  // Live autocomplete search (debounced 250ms)
  useEffect(() => {
    const trimmed = query.trim();
    if (trimmed.length < 2) {
      setSuggestions([]);
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    const timer = setTimeout(async () => {
      try {
        const res = await fetch(`${API_URL}/products?q=${encodeURIComponent(trimmed)}&limit=4`);
        if (res.ok) {
          const json = await res.json();
          if (json.success && Array.isArray(json.data)) {
            setSuggestions(json.data.slice(0, 4));
          }
        }
      } catch (err) {
        // ignore fetch error
      } finally {
        setIsLoading(false);
      }
    }, 250);

    return () => clearTimeout(timer);
  }, [query]);

  // Close dropdown when clicking outside
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleSearchSubmit = (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    const trimmed = query.trim();
    if (trimmed) {
      setIsOpen(false);
      router.push(`/browse?q=${encodeURIComponent(trimmed)}`);
    } else {
      router.push("/browse");
    }
  };

  const handlePillClick = (term: string) => {
    setQuery(term);
    setIsOpen(false);
    router.push(`/browse?q=${encodeURIComponent(term)}`);
  };

  return (
    <div ref={containerRef} className="max-w-2xl mx-auto pt-2 space-y-3">
      {/* Search Input Container */}
      <div className="relative">
        <form
          onSubmit={handleSearchSubmit}
          action="/browse"
          method="GET"
          className="relative flex items-center shadow-lg shadow-blue-500/10 rounded-full border border-slate-200 bg-white p-1.5 focus-within:border-blue-500 focus-within:ring-2 focus-within:ring-blue-100 transition"
        >
          <Search className="w-5 h-5 text-slate-400 ml-3 shrink-0" />
          <input
            name="q"
            type="text"
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setIsOpen(true);
            }}
            onFocus={() => setIsOpen(true)}
            placeholder="What are you looking for today? (e.g. Sony A7, iPhone, Rolex)"
            autoComplete="off"
            className="w-full bg-transparent px-3 py-2 text-sm focus:outline-none text-slate-800 placeholder-slate-400"
          />

          {query && (
            <button
              type="button"
              onClick={() => {
                setQuery("");
                setSuggestions([]);
              }}
              className="p-1 mr-1 text-slate-400 hover:text-slate-600 rounded-full hover:bg-slate-100 transition"
              title="Clear input"
            >
              <X className="w-4 h-4" />
            </button>
          )}

          <button
            type="submit"
            className="bg-blue-600 hover:bg-blue-700 active:scale-95 text-white px-5 py-2 rounded-full text-sm font-semibold transition shrink-0 shadow-sm shadow-blue-600/30"
          >
            Search
          </button>
        </form>

        {/* Live Matching Showcase (In-flow layout - does not overlap or cover background content) */}
        {isOpen && query.trim().length >= 2 && (
          <div className="relative mt-3.5 bg-white rounded-3xl border border-blue-100 shadow-xl overflow-hidden text-left animate-in fade-in slide-in-from-top-2 duration-200">
            {/* Header */}
            <div className="p-3.5 bg-gradient-to-r from-blue-50/90 via-indigo-50/70 to-blue-50/90 border-b border-blue-100 flex items-center justify-between text-xs text-slate-700 font-semibold px-4">
              <span className="flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-blue-600 animate-pulse" />
                <span>
                  ผลการค้นหาแบบสด (Live Matching): <strong className="text-blue-700">&ldquo;{query}&rdquo;</strong>
                </span>
                {suggestions.length > 0 && (
                  <span className="bg-blue-600 text-white text-[10px] px-2 py-0.5 rounded-full font-bold">
                    พบ {suggestions.length} รายการ
                  </span>
                )}
              </span>
              {isLoading ? (
                <span className="text-[11px] text-blue-600 font-bold animate-pulse">กำลังค้นหา...</span>
              ) : (
                <button
                  type="button"
                  onClick={() => setIsOpen(false)}
                  className="text-slate-400 hover:text-slate-600 p-0.5 transition"
                  title="ปิดกล่องแนะนำ"
                >
                  <X className="w-4 h-4" />
                </button>
              )}
            </div>

            {/* Prominent Product Grid Showcase */}
            {suggestions.length > 0 ? (
              <div>
                <div className="p-3 grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                  {suggestions.map((item) => (
                    <Link
                      key={item.id}
                      href={`/products/${item.id}`}
                      onClick={() => setIsOpen(false)}
                      className="p-3 rounded-2xl bg-slate-50/80 hover:bg-blue-50/60 border border-slate-200/90 hover:border-blue-400 flex items-center gap-3 transition-all duration-200 group shadow-2xs hover:shadow-md"
                    >
                      <div className="w-16 h-16 rounded-xl bg-slate-200 overflow-hidden shrink-0 border border-slate-200 relative">
                        <img
                          src={
                            item.images?.[0]?.thumbnail_url ||
                            item.images?.[0]?.image_url ||
                            "https://images.unsplash.com/photo-1526170375885-4d8ecf77b99f?w=400&auto=format&fit=crop"
                          }
                          alt={item.title}
                          onError={(e) => {
                            (e.target as HTMLImageElement).src =
                              "https://images.unsplash.com/photo-1526170375885-4d8ecf77b99f?w=400&auto=format&fit=crop";
                          }}
                          className="w-full h-full object-cover group-hover:scale-105 transition duration-300"
                        />
                        {item.condition_code && (
                          <span className="absolute bottom-1 left-1 bg-black/75 backdrop-blur-xs text-white text-[8px] font-bold px-1 rounded uppercase">
                            {item.condition_code.replace("_", " ")}
                          </span>
                        )}
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="text-xs font-bold text-slate-900 line-clamp-2 group-hover:text-blue-600 transition">
                          {item.title}
                        </div>
                        <div className="flex items-baseline gap-1.5 mt-1">
                          <span className="text-sm font-extrabold text-blue-600">
                            ฿{Number(item.price).toLocaleString()}
                          </span>
                          {item.original_price && item.original_price > item.price && (
                            <span className="text-[10px] text-slate-400 line-through">
                              ฿{Number(item.original_price).toLocaleString()}
                            </span>
                          )}
                        </div>
                        <div className="flex items-center gap-1 text-[10px] text-emerald-600 font-semibold mt-0.5">
                          <ShieldCheck className="w-3 h-3 text-emerald-600" />
                          <span>Escrow Protected</span>
                        </div>
                      </div>
                      <ArrowRight className="w-4 h-4 text-slate-300 group-hover:text-blue-600 group-hover:translate-x-0.5 transition shrink-0" />
                    </Link>
                  ))}
                </div>

                {/* Footer CTA */}
                <div className="p-3 bg-slate-50 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2 px-4">
                  <span className="text-[11px] text-slate-500">
                    กด <kbd className="px-1.5 py-0.5 bg-white border border-slate-200 rounded text-[10px] font-bold text-slate-700 shadow-2xs">Enter</kbd> หรือคลิกเพื่อค้นหาทั้งหมด
                  </span>
                  <button
                    type="button"
                    onClick={() => handleSearchSubmit()}
                    className="text-blue-600 hover:text-blue-700 text-xs font-bold transition flex items-center gap-1 group"
                  >
                    <span>ดูผลลัพธ์ทั้งหมดสำหรับ &ldquo;{query}&rdquo;</span>
                    <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition" />
                  </button>
                </div>
              </div>
            ) : !isLoading ? (
              <div className="p-6 text-center space-y-2.5">
                <p className="text-xs text-slate-600 font-medium">
                  ยังไม่พบสินค้าที่ตรงกับคำว่า &ldquo;<span className="font-bold text-slate-900">{query}</span>&rdquo; ในผลด่วน
                </p>
                <button
                  type="button"
                  onClick={() => handleSearchSubmit()}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-full text-xs font-semibold shadow-sm transition inline-flex items-center gap-1.5"
                >
                  <span>ค้นหาแบบละเอียดในแคตตาล็อกทั้งหมด</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
            ) : null}
          </div>
        )}
      </div>

      {/* Popular Search Pills */}
      <div className="flex flex-wrap items-center justify-center gap-2 text-xs">
        <span className="text-slate-400 text-[11px] font-medium flex items-center gap-1">
          <Tag className="w-3 h-3" /> ค้นหายอดนิยม:
        </span>
        {POPULAR_SEARCHES.map((term) => (
          <button
            key={term}
            type="button"
            onClick={() => handlePillClick(term)}
            className="px-2.5 py-1 rounded-full bg-slate-100 hover:bg-blue-50 hover:text-blue-600 text-slate-600 text-[11px] font-medium transition active:scale-95 border border-slate-200/60"
          >
            {term}
          </button>
        ))}
      </div>
    </div>
  );
}

