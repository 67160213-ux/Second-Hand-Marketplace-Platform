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
    <div ref={containerRef} className="max-w-xl mx-auto pt-2 space-y-3">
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

        {/* Live Autocomplete Dropdown */}
        {isOpen && query.trim().length >= 2 && (
          <div className="absolute top-full left-0 right-0 mt-2 bg-white rounded-2xl border border-slate-200 shadow-2xl overflow-hidden z-50 text-left animate-in fade-in slide-in-from-top-1 duration-150">
            <div className="p-2 border-b border-slate-100 bg-slate-50/70 flex items-center justify-between text-xs text-slate-500 font-medium px-4 py-2">
              <span className="flex items-center gap-1.5">
                <Sparkles className="w-3.5 h-3.5 text-blue-600" />
                <span>ผลการค้นหาแบบสด (Live Matching)</span>
              </span>
              {isLoading && <span className="text-[11px] text-blue-600 animate-pulse">กำลังค้นหา...</span>}
            </div>

            {suggestions.length > 0 ? (
              <div className="divide-y divide-slate-100">
                {suggestions.map((item) => (
                  <Link
                    key={item.id}
                    href={`/products/${item.id}`}
                    onClick={() => setIsOpen(false)}
                    className="p-3 hover:bg-slate-50 flex items-center gap-3 transition group"
                  >
                    <div className="w-12 h-12 rounded-xl bg-slate-100 overflow-hidden shrink-0 border border-slate-200">
                      {item.images?.[0]?.thumbnail_url ? (
                        <img
                          src={item.images[0].thumbnail_url}
                          alt={item.title}
                          className="w-full h-full object-cover group-hover:scale-105 transition"
                        />
                      ) : (
                        <div className="w-full h-full flex items-center justify-center text-[10px] text-slate-400">
                          รูป
                        </div>
                      )}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="text-xs font-bold text-slate-900 truncate group-hover:text-blue-600 transition">
                        {item.title}
                      </div>
                      <div className="flex items-center gap-2 mt-0.5 text-[11px]">
                        <span className="font-extrabold text-blue-600">
                          ฿{Number(item.price).toLocaleString()}
                        </span>
                        {item.condition_code && (
                          <span className="px-1.5 py-0.2 bg-slate-100 text-slate-600 rounded text-[9px] font-semibold uppercase">
                            {item.condition_code.replace("_", " ")}
                          </span>
                        )}
                        <span className="text-slate-400 text-[10px] flex items-center gap-0.5">
                          <ShieldCheck className="w-3 h-3 text-emerald-600" /> Escrow
                        </span>
                      </div>
                    </div>
                    <ArrowRight className="w-4 h-4 text-slate-300 group-hover:text-blue-600 transition shrink-0" />
                  </Link>
                ))}

                <button
                  type="button"
                  onClick={() => handleSearchSubmit()}
                  className="w-full text-center py-2.5 bg-blue-50/50 hover:bg-blue-100/70 text-blue-700 text-xs font-bold transition flex items-center justify-center gap-1.5"
                >
                  <span>ดูผลลัพธ์ทั้งหมดสำหรับ &ldquo;{query}&rdquo;</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
            ) : !isLoading ? (
              <div className="p-5 text-center space-y-2">
                <p className="text-xs text-slate-600 font-medium">
                  ไม่พบสินค้าตรงกับ &ldquo;<span className="font-bold text-slate-800">{query}</span>&rdquo; ในระบบด่วน
                </p>
                <button
                  type="button"
                  onClick={() => handleSearchSubmit()}
                  className="px-4 py-1.5 bg-blue-600 text-white rounded-full text-xs font-semibold hover:bg-blue-700 transition"
                >
                  ค้นหาในแคตตาล็อกทั้งหมด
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

