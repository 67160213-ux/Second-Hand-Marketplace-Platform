"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { User, ShieldCheck, MapPin, Mail, Sparkles, CheckCircle, Package, ArrowRight } from "lucide-react";

export default function ProfilePage() {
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

  return (
    <div className="max-w-4xl mx-auto px-4 py-10 space-y-8">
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

        <Link
          href="/profile/verification"
          className="px-4 py-2 border border-slate-200 hover:border-blue-400 text-slate-700 text-xs font-semibold rounded-xl transition"
        >
          KYC Documents
        </Link>
      </div>

      {/* Tabs / Quick Actions */}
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
    </div>
  );
}

