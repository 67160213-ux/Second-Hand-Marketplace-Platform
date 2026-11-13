"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { Sparkles, ShoppingCart, MessageSquare, Shield, User, Compass, Package, Search } from "lucide-react";

export function Navbar() {
  const router = useRouter();

  const handleNavSearch = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const form = e.currentTarget;
    const input = form.elements.namedItem("q") as HTMLInputElement;
    if (input && input.value.trim()) {
      router.push(`/browse?q=${encodeURIComponent(input.value.trim())}`);
    } else {
      router.push("/browse");
    }
  };

  return (
    <header className="sticky top-0 z-50 bg-white/95 backdrop-blur border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
        {/* Brand Logo */}
        <Link href="/" className="flex items-center gap-2 shrink-0">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-600 to-indigo-600 flex items-center justify-center text-white font-extrabold text-xl shadow-md shadow-blue-500/20">
            2H
          </div>
          <div>
            <span className="font-extrabold text-xl tracking-tight text-slate-900">
              2Hand<span className="text-blue-600">ToYou</span>
            </span>
            <span className="block text-[10px] text-slate-400 font-medium -mt-1 tracking-wider uppercase">
              Open-Source Local AI Marketplace
            </span>
          </div>
        </Link>

        {/* Quick Search on Navbar */}
        <form
          onSubmit={handleNavSearch}
          className="hidden lg:flex items-center relative flex-1 max-w-xs mx-4"
        >
          <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-2.5" />
          <input
            name="q"
            type="text"
            placeholder="Search items (Sony, iPhone, Rolex)..."
            className="w-full bg-slate-100 hover:bg-slate-200/70 focus:bg-white border border-transparent focus:border-blue-500 rounded-full pl-8 pr-3 py-1.5 text-xs text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-1 focus:ring-blue-500 transition"
          />
        </form>

        {/* Navigation Links */}
        <nav className="hidden md:flex items-center gap-6 text-xs font-bold text-slate-600">
          <Link href="/browse" className="hover:text-blue-600 flex items-center gap-1 transition">
            <Compass className="w-4 h-4" />
            <span>Explore Catalog</span>
          </Link>
          <Link href="/messages" className="hover:text-blue-600 flex items-center gap-1 transition">
            <MessageSquare className="w-4 h-4" />
            <span>Chat & Offers</span>
          </Link>
          <Link href="/orders" className="hover:text-blue-600 flex items-center gap-1 transition">
            <Package className="w-4 h-4" />
            <span>Orders & Escrow</span>
          </Link>
          <Link href="/admin" className="hover:text-purple-600 flex items-center gap-1 transition">
            <Shield className="w-4 h-4 text-purple-600" />
            <span>Moderator Dashboard</span>
          </Link>
        </nav>

        {/* Action Controls */}
        <div className="flex items-center gap-3">
          <Link
            href="/sell"
            className="flex items-center gap-1.5 px-4 py-2 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white text-xs font-bold rounded-full shadow-sm shadow-blue-600/30 transition transform active:scale-95"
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
            href="/profile"
            className="p-2 text-slate-600 hover:text-blue-600 hover:bg-slate-100 rounded-full transition"
            title="Profile"
          >
            <User className="w-5 h-5" />
          </Link>

          <Link
            href="/login"
            className="hidden sm:inline-block text-xs font-bold text-slate-700 hover:text-blue-600 px-3 py-1.5 border border-slate-200 rounded-lg transition"
          >
            Sign In
          </Link>
        </div>
      </div>
    </header>
  );
}
