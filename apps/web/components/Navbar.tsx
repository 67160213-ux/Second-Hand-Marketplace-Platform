"use client";

import Link from "next/link";
import { Sparkles, ShoppingCart, Heart, MessageSquare, PlusCircle } from "lucide-react";

export function Navbar() {
  return (
    <header className="sticky top-0 z-50 bg-white/95 backdrop-blur border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Brand Logo */}
        <Link href="/" className="flex items-center gap-2">
          <div className="w-10 h-10 rounded-xl bg-blue-600 flex items-center justify-center text-white font-bold text-xl shadow-md shadow-blue-500/20">
            2H
          </div>
          <div>
            <span className="font-extrabold text-xl tracking-tight text-slate-900">
              2Hand<span className="text-blue-600">ToYou</span>
            </span>
            <span className="block text-[10px] text-slate-400 font-medium -mt-1 tracking-wider uppercase">
              AI-Powered Marketplace
            </span>
          </div>
        </Link>

        {/* Search bar placeholder in header */}
        <div className="hidden md:flex flex-1 max-w-md mx-8">
          <div className="relative w-full">
            <input
              type="text"
              placeholder="Search cameras, laptops, iPhones..."
              className="w-full bg-slate-100 border border-slate-200 rounded-full py-2 pl-4 pr-10 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white transition"
            />
          </div>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-3">
          <Link
            href="/sell"
            className="flex items-center gap-1.5 px-4 py-2 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white text-sm font-semibold rounded-full shadow-sm shadow-blue-600/30 transition transform active:scale-95"
          >
            <Sparkles className="w-4 h-4" />
            <span>Sell with AI</span>
          </Link>

          <Link
            href="/cart"
            className="p-2 text-slate-600 hover:text-blue-600 hover:bg-slate-100 rounded-full transition relative"
            title="Cart"
          >
            <ShoppingCart className="w-5 h-5" />
          </Link>

          <Link
            href="/messages"
            className="p-2 text-slate-600 hover:text-blue-600 hover:bg-slate-100 rounded-full transition relative"
            title="Messages"
          >
            <MessageSquare className="w-5 h-5" />
          </Link>
        </div>
      </div>
    </header>
  );
}

