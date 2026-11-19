"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  ShieldCheck,
  MapPin,
  Mail,
  Sparkles,
  Package,
  Heart,
  Trash2,
  PlusCircle,
  LogOut,
} from "lucide-react";
import { ProductCard } from "@/components/ProductCard";
import { API_URL } from "@/lib/api";
import { clearAuthSession, setAuthSession } from "@/lib/auth";

export default function ProfilePage() {
  const router = useRouter();
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [profile, setProfile] = useState<any>({
    display_name: "Somchai Tech Shop",
    email: "seller.somchai@example.com",
    province: "Bangkok",
    district: "Watthana",
    rating_average: 4.95,
    rating_count: 38,
    status: "ACTIVE",
    roles: ["BUYER", "SELLER"],
    is_verified: true,
  });

  const [myListings, setMyListings] = useState<any[]>([]);
  const [wishlistItems, setWishlistItems] = useState<any[]>([]);
  const [activeTab, setActiveTab] = useState<"LISTINGS" | "WISHLIST">("LISTINGS");
  const [editingListing, setEditingListing] = useState<any | null>(null);
  const [editTitle, setEditTitle] = useState("");
  const [editPrice, setEditPrice] = useState("");
  const [phoneInput, setPhoneInput] = useState("");
  const [otpInput, setOtpInput] = useState("");
  const [otpSent, setOtpSent] = useState(false);
  const [phoneStatusMsg, setPhoneStatusMsg] = useState<string | null>(null);

  const handleRequestPhoneOtp = async () => {
    const token = localStorage.getItem("token");
    if (!token || !phoneInput.trim()) return;
    setPhoneStatusMsg(null);
    try {
      const res = await fetch(`${API_URL}/auth/phone-otp/request`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ phone: phoneInput.trim() }),
      });
      const json = await res.json();
      if (res.ok && json.success) {
        setOtpSent(true);
        if (json.data?.dev_otp) setOtpInput(json.data.dev_otp);
        setPhoneStatusMsg(json.data.message);
      }
    } catch {
      // ignore
    }
  };

  const handleVerifyPhoneOtp = async () => {
    const token = localStorage.getItem("token");
    if (!token || !phoneInput.trim() || !otpInput.trim()) return;
    try {
      const res = await fetch(`${API_URL}/auth/phone-otp/verify`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ phone: phoneInput.trim(), otp: otpInput.trim() }),
      });
      const json = await res.json();
      if (res.ok && json.success) {
        setPhoneStatusMsg(`✅ ยืนยันเบอร์ ${json.data.phone} สำเร็จแล้ว`);
        setOtpSent(false);
      } else {
        setPhoneStatusMsg(json.error?.message || "รหัส OTP ไม่ถูกต้อง");
      }
    } catch {
      // ignore
    }
  };

  const handleSaveEdit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingListing) return;
    const token = localStorage.getItem("token");
    const newPrice = parseFloat(editPrice);
    if (!editTitle.trim() || isNaN(newPrice) || newPrice <= 0) return;

    try {
      const res = await fetch(`${API_URL}/products/${editingListing.id}`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({ title: editTitle.trim(), price: newPrice }),
      });
      if (res.ok) {
        setMyListings((prev) =>
          prev.map((x) =>
            x.id === editingListing.id ? { ...x, title: editTitle.trim(), price: newPrice } : x
          )
        );
      }
    } catch {
      // ignore
    } finally {
      setEditingListing(null);
    }
  };

  const handleMarkSold = async (id: string) => {
    const token = localStorage.getItem("token");
    try {
      await fetch(`${API_URL}/products/${id}`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({ status: "SOLD" }),
      });
      setMyListings((prev) =>
        prev.map((x) => (x.id === id ? { ...x, status: "SOLD" } : x))
      );
    } catch {
      // ignore
    }
  };

  const handleDeleteListing = async (id: string) => {
    const token = localStorage.getItem("token");
    try {
      await fetch(`${API_URL}/products/${id}`, {
        method: "DELETE",
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      setMyListings((prev) => prev.filter((x) => x.id !== id));
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    // Load profile from API if authenticated
    const token = localStorage.getItem("token");
    setIsLoggedIn(Boolean(token));
    if (token) {
      fetch(`${API_URL}/auth/me`, {
        headers: { Authorization: `Bearer ${token}` },
      })
        .then((res) => res.json())
        .then((json) => {
          if (json.success && json.data) {
            setProfile((prev: any) => ({
              ...prev,
              email: json.data.email || prev.email,
              display_name:
                json.data.display_name ||
                json.data.email?.split("@")[0] ||
                prev.display_name,
            }));
          }
        })
        .catch(() => {});
    }

    // Load Seller's Active Listings
    fetch(`${API_URL}/products?limit=4`)
      .then((res) => res.json())
      .then((json) => {
        if (json.success && Array.isArray(json.data)) {
          setMyListings(json.data.slice(0, 4));
        }
      })
      .catch(() => {});

    // Load Saved Wishlist from localStorage
    const syncWishlist = () => {
      try {
        const raw = localStorage.getItem("handtoyou_wishlist");
        if (raw) {
          const parsed = JSON.parse(raw);
          if (Array.isArray(parsed)) {
            setWishlistItems(parsed);
          }
        }
      } catch {
        // ignore
      }
    };
    syncWishlist();
    window.addEventListener("handtoyou-wishlist-updated", syncWishlist);
    return () =>
      window.removeEventListener("handtoyou-wishlist-updated", syncWishlist);
  }, []);

  const clearWishlist = () => {
    localStorage.setItem("handtoyou_wishlist", JSON.stringify([]));
    setWishlistItems([]);
    window.dispatchEvent(new Event("handtoyou-wishlist-updated"));
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-10 space-y-8">
      {/* Profile Header Card */}
      <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm flex flex-col sm:flex-row items-center sm:items-start gap-6">
        <div className="w-24 h-24 rounded-full bg-gradient-to-tr from-blue-600 to-indigo-600 text-white font-extrabold text-3xl flex items-center justify-center shadow-lg shadow-blue-500/20 shrink-0">
          {profile.display_name[0]}
        </div>

        <div className="flex-1 text-center sm:text-left space-y-2">
          <div className="flex flex-wrap items-center justify-center sm:justify-start gap-2">
            <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
              {profile.display_name}
            </h1>
            <span className="px-3 py-0.5 bg-emerald-100 text-emerald-800 text-xs font-bold rounded-full flex items-center gap-1">
              <ShieldCheck className="w-3.5 h-3.5" /> ID Verified
            </span>
          </div>

          <div className="flex flex-wrap items-center justify-center sm:justify-start gap-4 text-xs text-slate-500">
            <span className="flex items-center gap-1">
              <Mail className="w-3.5 h-3.5" /> {profile.email}
            </span>
            <span className="flex items-center gap-1">
              <MapPin className="w-3.5 h-3.5" /> {profile.district}, {profile.province}
            </span>
            <span className="text-amber-500 font-bold">
              ★ {profile.rating_average} ({profile.rating_count} verified reviews)
            </span>
          </div>

          <p className="text-xs text-slate-600 max-w-xl pt-1">
            Certified electronics seller with 100% genuine products, tested batteries, and fast dispatch.
          </p>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <Link
            href="/profile/verification"
            className="px-4 py-2 border border-slate-200 hover:border-blue-400 text-slate-700 text-xs font-semibold rounded-xl transition"
          >
            KYC Documents
          </Link>
          {isLoggedIn ? (
            <button
              type="button"
              onClick={() => {
                clearAuthSession();
                setIsLoggedIn(false);
                router.push("/");
              }}
              className="px-3.5 py-2 border border-rose-200 hover:bg-rose-50 text-rose-600 text-xs font-bold rounded-xl transition flex items-center gap-1"
            >
              <LogOut className="w-3.5 h-3.5" />
              <span>Sign Out</span>
            </button>
          ) : (
            <button
              type="button"
              onClick={() => {
                setAuthSession({
                  accessToken: "demo-seller-jwt-token",
                  userId: "09e08951-c7a6-4f33-a85d-272b6b407f56",
                  roles: ["BUYER", "SELLER"],
                });
                setIsLoggedIn(true);
              }}
              className="px-3.5 py-2 bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold rounded-xl transition shadow-sm"
            >
              เข้าสู่ระบบบัญชีนี้
            </button>
          )}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Link
          href="/sell"
          className="p-5 bg-white border border-slate-200 rounded-2xl hover:border-blue-400 shadow-sm transition space-y-2"
        >
          <div className="w-10 h-10 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center font-bold">
            <Sparkles className="w-5 h-5" />
          </div>
          <h3 className="font-bold text-sm text-slate-900">List New Product with AI</h3>
          <p className="text-xs text-slate-500">
            Auto-generate SEO description and fair market price valuation.
          </p>
        </Link>

        <Link
          href="/messages"
          className="p-5 bg-white border border-slate-200 rounded-2xl hover:border-blue-400 shadow-sm transition space-y-2"
        >
          <div className="w-10 h-10 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center font-bold">
            <Package className="w-5 h-5" />
          </div>
          <h3 className="font-bold text-sm text-slate-900">Manage Negotiations</h3>
          <p className="text-xs text-slate-500">
            Accept or counter active price offers from buyers.
          </p>
        </Link>

        <Link
          href="/profile/verification"
          className="p-5 bg-white border border-slate-200 rounded-2xl hover:border-blue-400 shadow-sm transition space-y-2"
        >
          <div className="w-10 h-10 rounded-xl bg-purple-50 text-purple-600 flex items-center justify-center font-bold">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <h3 className="font-bold text-sm text-slate-900">Trust & Safety KYC</h3>
          <p className="text-xs text-slate-500">
            Maintain your verified badge status and audit trail.
          </p>
        </Link>
      </div>

      {/* Phone SMS OTP Verification Card */}
      {isLoggedIn && (
        <div className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="space-y-1">
            <h3 className="text-sm font-bold text-slate-900">
              📱 ยืนยันเบอร์โทรศัพท์ด้วย SMS OTP
            </h3>
            <p className="text-xs text-slate-500">
              เพิ่มความน่าเชื่อถือให้บัญชีผู้ขายและรับการแจ้งเตือนความปลอดภัยผ่านเบอร์มือถือ
            </p>
            {phoneStatusMsg && (
              <p className="text-xs font-semibold text-emerald-700">{phoneStatusMsg}</p>
            )}
          </div>
          <div className="flex flex-wrap items-center gap-2 shrink-0">
            <input
              type="tel"
              placeholder="08X-XXX-XXXX"
              value={phoneInput}
              onChange={(e) => setPhoneInput(e.target.value)}
              className="border border-slate-200 rounded-xl px-3 py-2 text-xs w-36"
            />
            {!otpSent ? (
              <button
                type="button"
                onClick={handleRequestPhoneOtp}
                className="px-3.5 py-2 bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold rounded-xl transition"
              >
                ส่งรหัส OTP
              </button>
            ) : (
              <>
                <input
                  type="text"
                  placeholder="รหัส OTP 6 หลัก"
                  value={otpInput}
                  onChange={(e) => setOtpInput(e.target.value)}
                  className="border border-slate-200 rounded-xl px-3 py-2 text-xs font-mono w-28"
                />
                <button
                  type="button"
                  onClick={handleVerifyPhoneOtp}
                  className="px-3.5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold rounded-xl transition"
                >
                  ยืนยัน OTP
                </button>
              </>
            )}
          </div>
        </div>
      )}

      {/* My Active Listings & Saved Wishlist Tabs */}
      <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 pb-4">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setActiveTab("LISTINGS")}
              className={`px-4 py-2 rounded-xl text-xs font-extrabold transition flex items-center gap-1.5 ${
                activeTab === "LISTINGS"
                  ? "bg-blue-600 text-white shadow-sm"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200"
              }`}
            >
              <Package className="w-4 h-4" />
              <span>สินค้าที่ฉันลงขาย ({myListings.length})</span>
            </button>

            <button
              type="button"
              onClick={() => setActiveTab("WISHLIST")}
              className={`px-4 py-2 rounded-xl text-xs font-extrabold transition flex items-center gap-1.5 ${
                activeTab === "WISHLIST"
                  ? "bg-rose-500 text-white shadow-sm"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200"
              }`}
            >
              <Heart className="w-4 h-4" />
              <span>รายการโปรดที่บันทึกไว้ ({wishlistItems.length})</span>
            </button>
          </div>

          {activeTab === "LISTINGS" ? (
            <Link
              href="/sell"
              className="text-xs font-bold text-blue-600 hover:underline flex items-center gap-1"
            >
              <PlusCircle className="w-4 h-4" />
              <span>ลงขายสินค้าใหม่</span>
            </Link>
          ) : (
            wishlistItems.length > 0 && (
              <button
                type="button"
                onClick={clearWishlist}
                className="text-xs font-bold text-rose-600 hover:underline flex items-center gap-1"
              >
                <Trash2 className="w-3.5 h-3.5" />
                <span>ล้างรายการโปรดทั้งหมด</span>
              </button>
            )
          )}
        </div>

        {activeTab === "LISTINGS" ? (
          <div className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
              {myListings.map((item) => (
                <div key={item.id} className="space-y-2">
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
                      "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=600&auto=format&fit=crop"
                    }
                    conditionCode={item.condition_code || "LIKE_NEW"}
                    locationProvince={item.location_province || "Bangkok"}
                    sellerRating={item.seller_rating || 4.95}
                  />
                  {isLoggedIn && (
                    <div className="flex items-center gap-1.5 text-[11px] font-semibold">
                      <button
                        type="button"
                        onClick={() => {
                          setEditingListing(item);
                          setEditTitle(item.title);
                          setEditPrice(String(item.price));
                        }}
                        className="flex-1 py-1.5 px-2 rounded-lg border border-slate-200 hover:bg-slate-50 text-slate-700 transition"
                      >
                        ✏️ แก้ไข
                      </button>
                      <button
                        type="button"
                        onClick={() => handleMarkSold(item.id)}
                        disabled={item.status === "SOLD"}
                        className="flex-1 py-1.5 px-2 rounded-lg border border-emerald-200 bg-emerald-50 hover:bg-emerald-100 text-emerald-700 transition disabled:opacity-50"
                      >
                        {item.status === "SOLD" ? "ขายแล้ว" : "✓ ปิดการขาย"}
                      </button>
                      <button
                        type="button"
                        onClick={() => handleDeleteListing(item.id)}
                        className="py-1.5 px-2.5 rounded-lg border border-rose-200 bg-rose-50 hover:bg-rose-100 text-rose-700 transition"
                      >
                        ลบ
                      </button>
                    </div>
                  )}
                </div>
              ))}
            </div>

            {editingListing && (
              <div className="fixed inset-0 bg-slate-900/40 z-50 flex items-center justify-center p-4">
                <form
                  onSubmit={handleSaveEdit}
                  className="bg-white rounded-2xl border border-slate-200 p-6 max-w-md w-full space-y-4 shadow-xl"
                >
                  <h3 className="text-base font-extrabold text-slate-900">
                    แก้ไขประกาศสินค้า
                  </h3>
                  <div>
                    <label className="block text-xs font-semibold text-slate-600 mb-1">
                      ชื่อสินค้า
                    </label>
                    <input
                      type="text"
                      required
                      value={editTitle}
                      onChange={(e) => setEditTitle(e.target.value)}
                      className="w-full border border-slate-200 rounded-xl px-3 py-2 text-sm"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-600 mb-1">
                      ราคา (บาท)
                    </label>
                    <input
                      type="number"
                      required
                      value={editPrice}
                      onChange={(e) => setEditPrice(e.target.value)}
                      className="w-full border border-slate-200 rounded-xl px-3 py-2 text-sm"
                    />
                  </div>
                  <div className="flex justify-end gap-2">
                    <button
                      type="button"
                      onClick={() => setEditingListing(null)}
                      className="px-4 py-2 text-xs font-semibold border border-slate-200 rounded-xl"
                    >
                      ยกเลิก
                    </button>
                    <button
                      type="submit"
                      className="px-4 py-2 text-xs font-bold bg-blue-600 text-white rounded-xl hover:bg-blue-700"
                    >
                      บันทึกการแก้ไข
                    </button>
                  </div>
                </form>
              </div>
            )}
          </div>
        ) : wishlistItems.length === 0 ? (
          <div className="py-12 text-center space-y-3">
            <Heart className="w-10 h-10 text-slate-300 mx-auto" />
            <h4 className="text-sm font-bold text-slate-800">
              ยังไม่มีสินค้าในรายการโปรด
            </h4>
            <p className="text-xs text-slate-500">
              กดปุ่มรูปหัวใจ ❤️ บนการ์ดสินค้าหรือในหน้าสินค้าเพื่อบันทึกเก็บไว้เปรียบเทียบราคา
            </p>
            <Link
              href="/browse"
              className="inline-block px-4 py-2 bg-blue-600 text-white text-xs font-bold rounded-xl hover:bg-blue-700 transition"
            >
              เลือกชมสินค้าในแคตตาล็อก
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
            {wishlistItems.map((item) => (
              <ProductCard key={item.id} {...item} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

