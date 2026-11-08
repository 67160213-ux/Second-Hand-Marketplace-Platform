"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Home, Compass, Sparkles, MessageSquare, Package } from "lucide-react";

export function MobileBottomNav() {
  const pathname = usePathname();

  // Hide bottom nav on product detail pages (where Sticky Action Bar takes over) and checkout
  if (pathname?.startsWith("/products/") || pathname?.startsWith("/checkout")) {
    return null;
  }

  const navItems = [
    { label: "หน้าแรก", href: "/", icon: Home },
    { label: "แคตตาล็อก", href: "/browse", icon: Compass },
    { label: "ลงขาย AI", href: "/sell", icon: Sparkles, isHighlight: true },
    { label: "แช็ต/ดีล", href: "/messages", icon: MessageSquare },
    { label: "คำสั่งซื้อ", href: "/orders", icon: Package },
  ];

  return (
    <nav
      aria-label="เมนูหลักสำหรับมือถือ"
      className="md:hidden fixed bottom-0 left-0 right-0 z-40 bg-white/95 backdrop-blur-md border-t border-slate-200 shadow-lg px-2 py-1.5"
    >
      <div className="flex items-center justify-around max-w-md mx-auto">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = pathname === item.href;

          if (item.isHighlight) {
            return (
              <Link
                key={item.href}
                href={item.href}
                className="flex flex-col items-center justify-center -mt-5 min-w-[56px] min-h-[44px] group"
              >
                <div className="w-12 h-12 rounded-full bg-gradient-to-tr from-orange-500 to-amber-500 text-white flex items-center justify-center shadow-lg shadow-orange-500/30 group-active:scale-95 transition">
                  <Icon className="w-5 h-5" />
                </div>
                <span className="text-[10px] font-bold text-orange-600 mt-1">
                  {item.label}
                </span>
              </Link>
            );
          }

          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex flex-col items-center justify-center min-w-[48px] min-h-[44px] py-1 transition ${
                isActive ? "text-blue-600 font-bold" : "text-slate-500 hover:text-slate-900"
              }`}
            >
              <Icon className={`w-5 h-5 ${isActive ? "stroke-[2.5]" : "stroke-[1.8]"}`} />
              <span className="text-[10px] mt-0.5">{item.label}</span>
            </Link>
          );
        })}
      </div>
    </nav>
  );
}
