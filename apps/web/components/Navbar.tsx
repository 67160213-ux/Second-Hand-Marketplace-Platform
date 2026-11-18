"use client";

import { useEffect, useState, useRef } from "react";
import Link from "next/link";
import { useRouter, usePathname } from "next/navigation";
import { clearAuthSession } from "@/lib/auth";
import { API_URL } from "@/lib/api";
import {
  Sparkles,
  ShoppingCart,
  MessageSquare,
  Shield,
  User,
  Compass,
  Package,
  Search,
  Bell,
  Heart,
  LogOut,
  CheckCircle2,
} from "lucide-react";

interface NotificationItem {
  id: string;
  title: string;
  body: string;
  href: string;
  time: string;
  unread: boolean;
}

const DEFAULT_NOTIFICATIONS: NotificationItem[] = [
  {
    id: "n-1",
    title: "💬 ข้อความใหม่จาก Somchai Tech",
    body: "ลดพิเศษให้เหลือ ฿24,000 ครับ กด Make an Offer ในแช็ตได้เลย",
    href: "/messages",
    time: "2 นาทีที่แล้ว",
    unread: true,
  },
  {
    id: "n-2",
    title: "🚚 อัปเดตสถานะจัดส่งพัสดุ ORD-94A1F2B0",
    body: "ผู้ขายแจ้งเลขพัสดุ THP994827104TH แล้ว เงินยังอยู่ในระบบ Escrow",
    href: "/orders",
    time: "1 ชั่วโมงที่แล้ว",
    unread: true,
  },
  {
    id: "n-3",
    title: "✨ AI Price Intelligence อัปเดต",
    body: "มีสินค้าใหม่ครบ 24 หมวดหมู่ 121 รายการพร้อมส่ง",
    href: "/browse",
    time: "วันนี้",
    unread: false,
  },
];

export function Navbar() {
  const router = useRouter();
  const pathname = usePathname();
  const [cartCount, setCartCount] = useState(1);
  const [wishlistCount, setWishlistCount] = useState(0);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [isAdmin, setIsAdmin] = useState(false);
  const [isNotifOpen, setIsNotifOpen] = useState(false);
  const [notifications, setNotifications] = useState<NotificationItem[]>(DEFAULT_NOTIFICATIONS);
  const notifRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const syncState = () => {
      try {
        const hasToken =
          Boolean(localStorage.getItem("token")) ||
          (typeof document !== "undefined" &&
            document.cookie.split(";").some((c) => c.trim().startsWith("token=")));
        setIsLoggedIn(hasToken);

        const rolesRaw = localStorage.getItem("user_roles");
        let roles: string[] = [];
        try {
          roles = rolesRaw ? JSON.parse(rolesRaw) : [];
        } catch {
          roles = [];
        }
        setIsAdmin(hasToken && Array.isArray(roles) && roles.includes("ADMIN"));

        const tk = localStorage.getItem("token");
        if (tk) {
          fetch(`${API_URL}/notifications/me`, {
            headers: { Authorization: `Bearer ${tk}` },
          })
            .then((r) => (r.ok ? r.json() : null))
            .then((json) => {
              if (json?.success && Array.isArray(json.data) && json.data.length > 0) {
                setNotifications(json.data);
              }
            })
            .catch(() => {});
        }

        const cartRaw = localStorage.getItem("handtoyou_cart");
        if (cartRaw) {
          const parsed = JSON.parse(cartRaw);
          if (Array.isArray(parsed)) {
            setCartCount(parsed.length);
          }
        } else {
          setCartCount(1);
        }

        const wishRaw = localStorage.getItem("handtoyou_wishlist");
        if (wishRaw) {
          const parsedW = JSON.parse(wishRaw);
          if (Array.isArray(parsedW)) {
            setWishlistCount(parsedW.length);
          }
        }
      } catch {
        // ignore
      }
    };

    syncState();
    window.addEventListener("handtoyou-cart-updated", syncState);
    window.addEventListener("handtoyou-wishlist-updated", syncState);
    window.addEventListener("handtoyou-auth-updated", syncState);
    window.addEventListener("storage", syncState);
    window.addEventListener("focus", syncState);

    const handleClickOutside = (e: MouseEvent) => {
      if (notifRef.current && !notifRef.current.contains(e.target as Node)) {
        setIsNotifOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);

    return () => {
      window.removeEventListener("handtoyou-cart-updated", syncState);
      window.removeEventListener("handtoyou-wishlist-updated", syncState);
      window.removeEventListener("handtoyou-auth-updated", syncState);
      window.removeEventListener("storage", syncState);
      window.removeEventListener("focus", syncState);
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [pathname]);

  const unreadCount = notifications.filter((n) => n.unread).length;

  const markAllRead = () => {
    setNotifications((prev) => prev.map((n) => ({ ...n, unread: false })));
  };

  const handleSignOut = () => {
    clearAuthSession();
    setIsLoggedIn(false);
    router.push("/");
  };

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
        <nav className="hidden md:flex items-center gap-5 text-xs font-bold text-slate-600">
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
          {isAdmin && (
            <Link href="/admin" className="hover:text-purple-600 flex items-center gap-1 transition">
              <Shield className="w-4 h-4 text-purple-600" />
              <span>Moderator Dashboard</span>
            </Link>
          )}
        </nav>

        {/* Action Controls */}
        <div className="flex items-center gap-2">
          <Link
            href="/sell"
            className="flex items-center gap-1.5 px-3.5 py-2 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white text-xs font-bold rounded-full shadow-sm shadow-blue-600/30 transition transform active:scale-95"
          >
            <Sparkles className="w-4 h-4" />
            <span className="hidden sm:inline">Sell with AI</span>
          </Link>

          {/* Notification Bell Dropdown */}
          <div ref={notifRef} className="relative">
            <button
              type="button"
              onClick={() => setIsNotifOpen(!isNotifOpen)}
              className="p-2 text-slate-600 hover:text-blue-600 hover:bg-slate-100 rounded-full transition relative"
              title="Notifications"
              aria-label="ศูนย์การแจ้งเตือน"
            >
              <Bell className="w-5 h-5" />
              {unreadCount > 0 && (
                <span className="absolute -top-0.5 -right-0.5 w-4 h-4 bg-rose-500 text-white text-[10px] font-extrabold rounded-full flex items-center justify-center">
                  {unreadCount}
                </span>
              )}
            </button>

            {isNotifOpen && (
              <div className="absolute right-0 mt-2 w-80 bg-white border border-slate-200 rounded-2xl shadow-2xl overflow-hidden z-50">
                <div className="p-3 bg-slate-50 border-b border-slate-100 flex items-center justify-between">
                  <span className="text-xs font-extrabold text-slate-800 flex items-center gap-1.5">
                    <Bell className="w-3.5 h-3.5 text-blue-600" />
                    <span>การแจ้งเตือน ({unreadCount} ใหม่)</span>
                  </span>
                  {unreadCount > 0 && (
                    <button
                      type="button"
                      onClick={markAllRead}
                      className="text-[11px] font-bold text-blue-600 hover:underline flex items-center gap-1"
                    >
                      <CheckCircle2 className="w-3 h-3" />
                      <span>อ่านทั้งหมด</span>
                    </button>
                  )}
                </div>
                <div className="divide-y divide-slate-100 max-h-72 overflow-y-auto">
                  {notifications.map((n) => (
                    <Link
                      key={n.id}
                      href={n.href}
                      onClick={() => {
                        setIsNotifOpen(false);
                        setNotifications((prev) =>
                          prev.map((item) =>
                            item.id === n.id ? { ...item, unread: false } : item
                          )
                        );
                      }}
                      className={`block p-3 hover:bg-slate-50 transition ${
                        n.unread ? "bg-blue-50/40" : ""
                      }`}
                    >
                      <div className="flex justify-between items-start gap-2">
                        <span className="text-xs font-bold text-slate-900">
                          {n.title}
                        </span>
                        <span className="text-[10px] text-slate-400 shrink-0">
                          {n.time}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-600 mt-0.5 line-clamp-2">
                        {n.body}
                      </p>
                    </Link>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Wishlist Shortcut */}
          <Link
            href="/profile"
            className="hidden sm:flex p-2 text-slate-600 hover:text-rose-500 hover:bg-slate-100 rounded-full transition relative"
            title="Saved Wishlist"
          >
            <Heart className="w-5 h-5" />
            {wishlistCount > 0 && (
              <span className="absolute -top-0.5 -right-0.5 w-4 h-4 bg-rose-500 text-white text-[10px] font-extrabold rounded-full flex items-center justify-center">
                {wishlistCount}
              </span>
            )}
          </Link>

          {/* Cart Shortcut with Count Badge */}
          <Link
            href="/cart"
            className="p-2 text-slate-600 hover:text-blue-600 hover:bg-slate-100 rounded-full transition relative"
            title="Cart"
          >
            <ShoppingCart className="w-5 h-5" />
            {cartCount > 0 && (
              <span className="absolute -top-0.5 -right-0.5 w-4 h-4 bg-blue-600 text-white text-[10px] font-extrabold rounded-full flex items-center justify-center">
                {cartCount}
              </span>
            )}
          </Link>

          <Link
            href="/profile"
            className="p-2 text-slate-600 hover:text-blue-600 hover:bg-slate-100 rounded-full transition relative"
            title={isLoggedIn ? "โปรไฟล์ของฉัน (เข้าสู่ระบบแล้ว)" : "Profile"}
          >
            <User className="w-5 h-5" />
            {isLoggedIn && (
              <span className="absolute bottom-1 right-1 w-2.5 h-2.5 bg-emerald-500 border-2 border-white rounded-full" />
            )}
          </Link>

          {!isLoggedIn && (
            <Link
              href="/login"
              className="hidden sm:inline-block text-xs font-bold text-slate-700 hover:text-blue-600 px-3 py-1.5 border border-slate-200 rounded-lg transition"
            >
              Sign In
            </Link>
          )}
        </div>
      </div>
    </header>
  );
}
