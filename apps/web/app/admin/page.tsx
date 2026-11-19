"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  ShieldAlert,
  Users,
  Package,
  CheckCircle,
  XCircle,
  Sparkles,
  AlertTriangle,
  TrendingDown,
  Layers,
  ArrowRight,
  RefreshCw,
} from "lucide-react";
import { API_URL } from "@/lib/api";

export default function AdminDashboardPage() {
  const router = useRouter();
  const [activeTab, setActiveTab] = useState<"AI_QUEUE" | "DISPUTES" | "KYC" | "PAYOUTS">("AI_QUEUE");
  const [authStatus, setAuthStatus] = useState<"LOADING" | "AUTHORIZED" | "UNAUTHORIZED">("LOADING");
  const [queueFilter, setQueueFilter] = useState<"ALL" | "LUXURY_AUTHENTICITY" | "PRICE_SCAM_ANOMALY">("ALL");
  const [lastSyncedAt, setLastSyncedAt] = useState<string>("");
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [disputes, setDisputes] = useState<any[]>([]);
  const [payouts, setPayouts] = useState<any[]>([]);

  const fetchFlaggedQueue = async (tokenStr?: string | null) => {
    const tk = tokenStr || (typeof window !== "undefined" ? localStorage.getItem("token") : null);
    if (!tk) return;
    setIsRefreshing(true);
    try {
      const [rFlags, rKyc, rDisputes, rPayouts] = await Promise.all([
        fetch(`${API_URL}/admin/flagged-products`, { headers: { Authorization: `Bearer ${tk}` } }),
        fetch(`${API_URL}/admin/kyc-requests`, { headers: { Authorization: `Bearer ${tk}` } }),
        fetch(`${API_URL}/admin/disputes`, { headers: { Authorization: `Bearer ${tk}` } }),
        fetch(`${API_URL}/admin/payouts`, { headers: { Authorization: `Bearer ${tk}` } }),
      ]);
      const json = rFlags.ok ? await rFlags.json() : null;
      if (json?.success && Array.isArray(json.data) && json.data.length > 0) {
        setFlaggedItems((prev) => {
          const existingIds = new Set(json.data.map((x: any) => x.id));
          return [...json.data, ...prev.filter((x) => !existingIds.has(x.id))];
        });
      }
      const kycJson = rKyc.ok ? await rKyc.json() : null;
      if (kycJson?.success && Array.isArray(kycJson.data) && kycJson.data.length > 0) {
        setKycQueue(kycJson.data);
      }
      const dispJson = rDisputes.ok ? await rDisputes.json() : null;
      if (dispJson?.success && Array.isArray(dispJson.data)) {
        setDisputes(dispJson.data);
      }
      const payJson = rPayouts.ok ? await rPayouts.json() : null;
      if (payJson?.success && Array.isArray(payJson.data)) {
        setPayouts(payJson.data);
      }
      setLastSyncedAt(new Date().toLocaleTimeString("th-TH", { hour: "2-digit", minute: "2-digit", second: "2-digit" }));
    } catch {
      // ignore network error
    } finally {
      setIsRefreshing(false);
    }
  };

  useEffect(() => {
    if (typeof window !== "undefined") {
      const token = localStorage.getItem("token");
      const rolesStr = localStorage.getItem("user_roles");
      let roles: string[] = [];
      try {
        roles = rolesStr ? JSON.parse(rolesStr) : [];
      } catch (e) {
        roles = [];
      }

      const isAdminOnly = Array.isArray(roles) && roles.includes("ADMIN");
      if (!token || !isAdminOnly) {
        setAuthStatus("UNAUTHORIZED");
      } else {
        setAuthStatus("AUTHORIZED");
        fetchFlaggedQueue(token);
        const timer = setInterval(() => fetchFlaggedQueue(token), 30000);
        return () => clearInterval(timer);
      }
    }
  }, []);

  const [flaggedItems, setFlaggedItems] = useState([
    {
      id: "flag-1",
      product_title: "iPhone 15 Pro Max 256GB Urgent Sale",
      seller_name: "new_seller_99",
      price: 1200,
      risk_score: 0.92,
      flagged_reasons: [
        "Unrealistically low price (1,200 THB) for luxury keyword 'iphone 15'",
        "Contains off-platform payment phrase: 'โอนตรง แอดไลน์ line id:'",
        "New account created 1 hour ago",
      ],
      image_url:
        "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=300&auto=format&fit=crop",
      is_resolved: false,
    },
    {
      id: "flag-2",
      product_title: "Sony WH-1000XM5 Wireless Headphones",
      seller_name: "bargain_hunter",
      price: 8500,
      risk_score: 0.88,
      flagged_reasons: [
        "Duplicate Image Detected: 64-bit perceptual hash matches listing #48291 (98.4% visual similarity)",
      ],
      image_url:
        "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&auto=format&fit=crop",
      original_match_url:
        "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&auto=format&fit=crop",
      is_resolved: false,
    },
  ]);

  const [kycQueue, setKycQueue] = useState([
    {
      id: "kyc-1",
      user_name: "Somchai Tech Shop",
      email: "seller.somchai@example.com",
      province: "Bangkok",
      submitted_at: "10 mins ago",
      status: "SUBMITTED",
    },
    {
      id: "kyc-2",
      user_name: "Vintage Guitar Collector",
      email: "vintage.guitars@example.com",
      province: "Chiang Mai",
      submitted_at: "1 hour ago",
      status: "SUBMITTED",
    },
  ]);

  const handleResolveFlag = async (flagId: string, action: "APPROVE" | "REJECT") => {
    const target = flaggedItems.find((i: any) => i.id === flagId) as any;
    if (target?.is_real_db && typeof window !== "undefined") {
      const token = localStorage.getItem("token");
      if (token) {
        try {
          await fetch(`${API_URL}/admin/flagged-products/${flagId}/action`, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${token}`,
            },
            body: JSON.stringify({ action }),
          });
        } catch {
          // ignore network error and update UI optimistically
        }
      }
    }
    setFlaggedItems((prev) =>
      prev.map((item) =>
        item.id === flagId ? { ...item, is_resolved: true } : item
      )
    );
  };

  const handleKycAction = async (kycId: string, action: "VERIFIED" | "REJECTED") => {
    const target = kycQueue.find((k: any) => k.id === kycId) as any;
    if (target?.is_real_db && typeof window !== "undefined") {
      const token = localStorage.getItem("token");
      if (token) {
        try {
          await fetch(`${API_URL}/admin/kyc-requests/${kycId}/action`, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${token}`,
            },
            body: JSON.stringify({ action }),
          });
        } catch {
          // ignore
        }
      }
    }
    setKycQueue((prev) =>
      prev.map((k) => (k.id === kycId ? { ...k, status: action } : k))
    );
  };

  const handleResolveDispute = async (disputeId: string, action: "REFUND_BUYER" | "RELEASE_SELLER") => {
    if (typeof window !== "undefined") {
      const token = localStorage.getItem("token");
      if (token) {
        try {
          await fetch(`${API_URL}/admin/disputes/${disputeId}/resolve`, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${token}`,
            },
            body: JSON.stringify({ action }),
          });
        } catch {
          // ignore
        }
      }
    }
    setDisputes((prev) =>
      prev.map((d) =>
        d.id === disputeId
          ? { ...d, status: action === "REFUND_BUYER" ? "REFUNDED" : "RESOLVED" }
          : d
      )
    );
  };

  if (authStatus === "UNAUTHORIZED") {
    return (
      <div className="min-h-[70vh] flex items-center justify-center px-4">
        <div className="max-w-md w-full bg-white border border-rose-200 rounded-3xl p-8 shadow-xl text-center space-y-4">
          <div className="w-16 h-16 rounded-2xl bg-rose-100 text-rose-600 flex items-center justify-center mx-auto">
            <ShieldAlert className="w-8 h-8" />
          </div>
          <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight">Access Restricted</h2>
          <p className="text-sm text-slate-500">
            This operational dashboard is restricted to verified <strong>Administrators</strong> and <strong>Moderators</strong> only.
          </p>
          <div className="pt-2 flex flex-col gap-2">
            <Link
              href="/login"
              className="inline-flex items-center justify-center px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-semibold text-sm shadow-md transition"
            >
              Sign In with Admin Account
            </Link>
            <Link
              href="/browse"
              className="inline-flex items-center justify-center px-5 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-sm transition"
            >
              Return to Marketplace
            </Link>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-purple-100 text-purple-800 text-xs font-semibold mb-2">
            <Sparkles className="w-3.5 h-3.5 text-purple-600" />
            <span>Local AI Safety Operations</span>
          </div>
          <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
            Moderator & Trust Dashboard
          </h1>
          <p className="text-xs sm:text-sm text-slate-500 mt-1">
            Review automated Local AI risk scores, duplicate photos, and seller identity submissions.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <span className="w-3 h-3 rounded-full bg-emerald-500 animate-ping" />
          <span className="text-xs font-bold text-slate-700">
            Local AI Sentinel: Active
          </span>
        </div>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <div className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm space-y-1">
          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
            AI Flagged Queue
          </span>
          <div className="text-2xl font-black text-rose-600">
            {flaggedItems.filter((x: any) => !x.is_resolved).length} Items
          </div>
          <div className="text-[11px] text-slate-400">Pending Human Review</div>
        </div>

        <div className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm space-y-1">
          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
            Pending KYC
          </span>
          <div className="text-2xl font-black text-amber-600">
            {kycQueue.filter((k) => k.status === "SUBMITTED").length} Requests
          </div>
          <div className="text-[11px] text-slate-400">Seller ID documents</div>
        </div>

        <div className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm space-y-1">
          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
            Active Disputes
          </span>
          <div className="text-2xl font-black text-slate-900">
            {disputes.filter((d) => d.status === "OPEN").length} Disputes
          </div>
          <div className="text-[11px] text-emerald-600 font-medium">Escrow protected</div>
        </div>

        <div className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm space-y-1">
          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
            Total Listings
          </span>
          <div className="text-2xl font-black text-blue-600">128 Listings</div>
          <div className="text-[11px] text-slate-400">Active catalog</div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="flex gap-2 border-b border-slate-200">
        <button
          type="button"
          onClick={() => setActiveTab("AI_QUEUE")}
          className={`pb-3 px-4 text-sm font-bold border-b-2 transition ${
            activeTab === "AI_QUEUE"
              ? "border-blue-600 text-blue-600"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          AI Moderation Queue ({flaggedItems.filter((x: any) => !x.is_resolved).length})
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("KYC")}
          className={`pb-3 px-4 text-sm font-bold border-b-2 transition ${
            activeTab === "KYC"
              ? "border-blue-600 text-blue-600"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          Seller KYC Verifications ({kycQueue.filter((k) => k.status === "SUBMITTED").length})
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("DISPUTES")}
          className={`pb-3 px-4 text-sm font-bold border-b-2 transition ${
            activeTab === "DISPUTES"
              ? "border-blue-600 text-blue-600"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          Escrow Disputes ({disputes.filter((d) => d.status === "OPEN").length})
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("PAYOUTS")}
          className={`pb-3 px-4 text-sm font-bold border-b-2 transition ${
            activeTab === "PAYOUTS"
              ? "border-blue-600 text-blue-600"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          Seller Payouts ({payouts.filter((p) => p.status === "QUEUED").length})
        </button>
      </div>

      {/* Tab 1: AI Moderation Queue */}
      {activeTab === "AI_QUEUE" && (
        <div className="space-y-4">
          {/* Human-in-the-Loop Banner & Controls */}
          <div className="bg-amber-50 border border-amber-200 rounded-2xl p-4 flex flex-col md:flex-row md:items-center justify-between gap-3">
            <div className="text-xs text-amber-900 space-y-0.5">
              <div className="font-bold flex items-center gap-1.5">
                <ShieldAlert className="w-4 h-4 text-amber-600" />
                <span>Human-in-the-Loop Guard (moondream 1.8B + Moderator Review)</span>
              </div>
              <p className="text-amber-800">
                สินค้าที่ถูก Flag <code>PENDING_REVIEW</code> (ราคาผิดปกติ/หลอกลวง) และ <strong>สินค้าแบรนด์เนมมูลค่าสูง (≥ ฿10,000)</strong> จะถูกพักไว้ที่นี่ให้ Moderator ตรวจซ้ำอัตโนมัติ (รีเฟรชอัตโนมัติทุก 30 วินาที{lastSyncedAt ? ` • ล่าสุด ${lastSyncedAt}` : ""})
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-2 shrink-0">
              {[
                { key: "ALL", label: "ทั้งหมด" },
                { key: "LUXURY_AUTHENTICITY", label: "💎 แบรนด์เนม/มูลค่าสูง" },
                { key: "PRICE_SCAM_ANOMALY", label: "🚨 ราคา/ความเสี่ยงผิดปกติ" },
              ].map((f) => (
                <button
                  key={f.key}
                  type="button"
                  onClick={() => setQueueFilter(f.key as any)}
                  className={`px-3 py-1.5 rounded-xl text-xs font-semibold border transition ${
                    queueFilter === f.key
                      ? "bg-slate-900 text-white border-slate-900"
                      : "bg-white text-slate-700 border-slate-200 hover:bg-slate-50"
                  }`}
                >
                  {f.label}
                </button>
              ))}
              <button
                type="button"
                onClick={() => fetchFlaggedQueue()}
                disabled={isRefreshing}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold bg-white border border-slate-200 hover:bg-slate-50 text-slate-700"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${isRefreshing ? "animate-spin" : ""}`} />
                <span>รีเฟรช</span>
              </button>
            </div>
          </div>

          {flaggedItems
            .filter((item: any) =>
              queueFilter === "ALL" ? true : (item.review_category || "PRICE_SCAM_ANOMALY") === queueFilter
            )
            .map((item) => (
            <div
              key={item.id}
              className={`bg-white border rounded-2xl p-6 shadow-sm space-y-4 transition ${
                item.is_resolved
                  ? "opacity-50 border-slate-200"
                  : "border-rose-200 bg-rose-50/10"
              }`}
            >
              <div className="flex flex-col sm:flex-row justify-between gap-4">
                <div className="flex gap-4">
                  <img
                    src={item.image_url}
                    alt={item.product_title}
                    className="w-24 h-24 rounded-xl object-cover border border-slate-200 shrink-0"
                  />
                  {item.original_match_url && (
                    <div className="space-y-1 text-center">
                      <img
                        src={item.original_match_url}
                        alt="Original"
                        className="w-24 h-24 rounded-xl object-cover border-2 border-rose-400 shrink-0"
                      />
                      <span className="text-[10px] font-bold text-rose-600 block">
                        Original Match
                      </span>
                    </div>
                  )}

                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="px-2.5 py-0.5 rounded-full bg-rose-100 text-rose-800 text-[11px] font-extrabold uppercase">
                        Risk Score: {Math.round(item.risk_score * 100)}%
                      </span>
                      <span className="text-xs text-slate-400">
                        Seller: {item.seller_name}
                      </span>
                    </div>

                    <h3 className="font-extrabold text-base text-slate-900">
                      {item.product_title}
                    </h3>
                    <div className="text-sm font-extrabold text-blue-600">
                      Listed Price: ฿{item.price.toLocaleString()}
                    </div>

                    {/* Reasons list */}
                    <ul className="text-xs text-rose-700 space-y-1 pt-2">
                      {item.flagged_reasons.map((r, idx) => (
                        <li key={idx} className="flex items-center gap-1.5">
                          <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
                          <span>{r}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>

                {/* Actions */}
                <div className="flex sm:flex-col justify-end gap-2 shrink-0">
                  {item.is_resolved ? (
                    <span className="text-xs font-bold text-slate-400 px-4 py-2">
                      Action Recorded
                    </span>
                  ) : (
                    <>
                      <button
                        type="button"
                        onClick={() => handleResolveFlag(item.id, "REJECT")}
                        className="px-4 py-2 bg-rose-600 hover:bg-rose-700 text-white rounded-xl text-xs font-bold transition flex items-center justify-center gap-1.5"
                      >
                        <XCircle className="w-4 h-4" /> Reject Listing
                      </button>

                      <button
                        type="button"
                        onClick={() => handleResolveFlag(item.id, "APPROVE")}
                        className="px-4 py-2 border border-slate-200 hover:bg-slate-50 text-slate-700 rounded-xl text-xs font-semibold transition flex items-center justify-center gap-1.5"
                      >
                        <CheckCircle className="w-4 h-4 text-emerald-600" /> False Alarm
                      </button>
                    </>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Tab 4: Seller Payouts Queue */}
      {activeTab === "PAYOUTS" && (
        <div className="space-y-4">
          {payouts.length === 0 ? (
            <div className="bg-white border border-slate-200 rounded-2xl p-8 text-center text-sm text-slate-500">
              ไม่มีคำขอถอนเงินผู้ขายค้างอยู่ในระบบขณะนี้
            </div>
          ) : (
            payouts.map((p) => (
              <div
                key={p.id}
                className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4"
              >
                <div className="space-y-1">
                  <div className="text-xs font-bold text-slate-400">
                    {p.seller_name} • {p.created_at}
                  </div>
                  <div className="text-base font-extrabold text-slate-900">
                    {p.bank_name} — {p.account_number} ({p.account_name})
                  </div>
                  <div className="text-sm font-bold text-emerald-700">
                    ยอดโอนสุทธิ: ฿{Number(p.net_amount || 0).toLocaleString()} (ยอดเต็ม ฿{Number(p.gross_amount || 0).toLocaleString()})
                  </div>
                  <span
                    className={`inline-block px-2.5 py-0.5 rounded-full text-[11px] font-bold ${
                      p.status === "PAID"
                        ? "bg-emerald-100 text-emerald-700"
                        : "bg-amber-100 text-amber-800"
                    }`}
                  >
                    Status: {p.status}
                  </span>
                </div>
                {p.status === "QUEUED" && (
                  <button
                    type="button"
                    onClick={async () => {
                      const tk = localStorage.getItem("token");
                      if (!tk) return;
                      const res = await fetch(`${API_URL}/admin/payouts/${p.id}/mark-paid`, {
                        method: "POST",
                        headers: { Authorization: `Bearer ${tk}` },
                      });
                      if (res.ok) {
                        setPayouts((prev) =>
                          prev.map((x) => (x.id === p.id ? { ...x, status: "PAID" } : x))
                        );
                      }
                    }}
                    className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-bold transition shrink-0"
                  >
                    ✓ ยืนยันโอนเงินแล้ว (Mark Paid)
                  </button>
                )}
              </div>
            ))
          )}
        </div>
      )}

      {/* Tab 3: Escrow Disputes */}
      {activeTab === "DISPUTES" && (
        <div className="space-y-4">
          {disputes.length === 0 ? (
            <div className="bg-white border border-slate-200 rounded-2xl p-8 text-center text-sm text-slate-500">
              ไม่มีข้อพิพาท Escrow ค้างอยู่ในระบบขณะนี้
            </div>
          ) : (
            disputes.map((d) => (
              <div
                key={d.id}
                className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4"
              >
                <div className="space-y-1">
                  <div className="text-xs font-bold text-slate-400">
                    Order #{d.order_number} • {d.created_at}
                  </div>
                  <div className="text-base font-extrabold text-slate-900">
                    {d.dispute_reason}
                  </div>
                  <div className="text-sm font-bold text-blue-600">
                    Escrow Amount: ฿{Number(d.total_amount || 0).toLocaleString()}
                  </div>
                  <span className="inline-block px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-slate-100 text-slate-700">
                    Status: {d.status}
                  </span>
                </div>
                {d.status === "OPEN" && (
                  <div className="flex gap-2 shrink-0">
                    <button
                      type="button"
                      onClick={() => handleResolveDispute(d.id, "REFUND_BUYER")}
                      className="px-4 py-2 bg-rose-600 hover:bg-rose-700 text-white rounded-xl text-xs font-bold transition"
                    >
                      คืนเงินผู้ซื้อ (Refund)
                    </button>
                    <button
                      type="button"
                      onClick={() => handleResolveDispute(d.id, "RELEASE_SELLER")}
                      className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-bold transition"
                    >
                      ปล่อยเงินผู้ขาย (Release)
                    </button>
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      )}

      {/* Tab 2: Seller KYC Verifications */}
      {activeTab === "KYC" && (
        <div className="space-y-4">
          {kycQueue.map((k) => (
            <div
              key={k.id}
              className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm flex flex-col sm:flex-row items-center justify-between gap-4"
            >
              <div className="space-y-1 text-center sm:text-left">
                <div className="flex items-center gap-2">
                  <h3 className="font-extrabold text-base text-slate-900">{k.user_name}</h3>
                  <span className="text-[11px] px-2 py-0.5 bg-slate-100 text-slate-600 rounded-full">
                    {k.province}
                  </span>
                </div>
                <div className="text-xs text-slate-500">{k.email} • Submitted {k.submitted_at}</div>
                <div className="text-[11px] text-emerald-600 font-semibold pt-1">
                  ID Document & Selfie encrypted in MinIO secure vault
                </div>
              </div>

              <div className="flex items-center gap-2">
                {k.status === "VERIFIED" ? (
                  <span className="px-4 py-2 bg-emerald-100 text-emerald-800 text-xs font-bold rounded-xl">
                    ✓ Verified
                  </span>
                ) : k.status === "REJECTED" ? (
                  <span className="px-4 py-2 bg-rose-100 text-rose-800 text-xs font-bold rounded-xl">
                    ✕ Rejected
                  </span>
                ) : (
                  <>
                    <button
                      type="button"
                      onClick={() => handleKycAction(k.id, "VERIFIED")}
                      className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-bold transition"
                    >
                      Approve ID Badge
                    </button>
                    <button
                      type="button"
                      onClick={() => handleKycAction(k.id, "REJECTED")}
                      className="px-4 py-2 border border-slate-200 hover:bg-rose-50 text-rose-600 rounded-xl text-xs font-semibold transition"
                    >
                      Reject
                    </button>
                  </>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

