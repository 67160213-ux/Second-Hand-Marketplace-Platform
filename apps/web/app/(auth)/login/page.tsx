"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Lock, Mail, Sparkles, ArrowRight, AlertCircle, CheckCircle } from "lucide-react";
import { API_URL } from "@/lib/api";
import { setAuthSession } from "@/lib/auth";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [redirectTo, setRedirectTo] = useState<string>("/browse");

  useEffect(() => {
    if (typeof window !== "undefined") {
      const params = new URLSearchParams(window.location.search);
      const redir = params.get("redirect");
      if (redir && redir.startsWith("/")) {
        setRedirectTo(redir);
      }
    }
  }, []);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setErrorMsg("");

    try {
      const res = await fetch(`${API_URL}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });

      const json = await res.json();
      if (res.ok && json.success) {
        setAuthSession({
          accessToken: json.data.access_token,
          refreshToken: json.data.refresh_token,
          userId: json.data.user_id,
          roles: json.data.roles,
        });
        window.dispatchEvent(new Event("handtoyou-auth-updated"));
        const isAdmin = Array.isArray(json.data.roles) && json.data.roles.includes("ADMIN");
        router.push(isAdmin ? "/admin" : redirectTo);
      } else {
        setErrorMsg(json.error?.message || "Invalid email or password.");
      }
    } catch (err: any) {
      setErrorMsg("Failed to connect to backend server. Make sure API is running.");
    } finally {
      setIsLoading(false);
    }
  };

  const quickFill = (demoEmail: string) => {
    setEmail(demoEmail);
    setPassword("Password123!");
  };

  return (
    <div className="min-h-[85vh] flex items-center justify-center px-4 py-12">
      <div className="max-w-md w-full bg-white rounded-3xl border border-slate-200 p-8 shadow-xl space-y-6">
        <div className="text-center space-y-2">
          <div className="w-12 h-12 rounded-2xl bg-blue-600 flex items-center justify-center text-white font-extrabold text-2xl mx-auto shadow-md shadow-blue-500/20">
            2H
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            Welcome Back
          </h1>
          <p className="text-xs text-slate-500">
            Log in to manage your marketplace listings, chats, and orders.
          </p>
        </div>

        {redirectTo === "/sell" && (
          <div className="p-3.5 bg-blue-50 border border-blue-200 rounded-xl text-xs text-blue-800 flex items-center gap-2 font-medium">
            <Sparkles className="w-4 h-4 text-blue-600 shrink-0" />
            <span>กรุณาเข้าสู่ระบบก่อนลงประกาศขายสินค้าด้วย AI (Sign in required to Sell with AI)</span>
          </div>
        )}

        {errorMsg && (
          <div className="p-3.5 bg-rose-50 border border-rose-200 rounded-xl text-xs text-rose-700 flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{errorMsg}</span>
          </div>
        )}

        <form onSubmit={handleLogin} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 uppercase mb-1">
              Email Address
            </label>
            <div className="relative">
              <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                className="w-full pl-10 pr-4 py-2.5 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 uppercase mb-1">
              Password
            </label>
            <div className="relative">
              <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full pl-10 pr-4 py-2.5 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div className="text-right mt-1">
              <Link
                href="/forgot-password"
                className="text-xs font-semibold text-blue-600 hover:underline"
              >
                ลืมรหัสผ่าน? (Forgot Password)
              </Link>
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full py-3 bg-blue-600 hover:bg-blue-700 text-white font-semibold text-sm rounded-xl shadow-md transition flex items-center justify-center gap-2"
          >
            <span>{isLoading ? "Signing in..." : "Sign In"}</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </form>

        {/* Quick Fill Demo Accounts */}
        <div className="pt-4 border-t border-slate-100 space-y-2">
          <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block text-center">
            Quick-Fill Demo Credentials (Password: Password123!)
          </span>
          <div className="grid grid-cols-2 gap-2 text-xs">
            <button
              type="button"
              onClick={() => quickFill("seller.somchai@example.com")}
              className="p-2 border border-slate-200 hover:border-blue-400 hover:bg-blue-50/50 rounded-lg text-slate-700 text-left transition"
            >
              <div className="font-bold text-slate-900">Somchai (Seller)</div>
              <div className="text-[10px] text-slate-500 truncate">seller.somchai@...</div>
            </button>
            <button
              type="button"
              onClick={() => quickFill("buyer.alice@example.com")}
              className="p-2 border border-slate-200 hover:border-blue-400 hover:bg-blue-50/50 rounded-lg text-slate-700 text-left transition"
            >
              <div className="font-bold text-slate-900">Alice (Buyer)</div>
              <div className="text-[10px] text-slate-500 truncate">buyer.alice@...</div>
            </button>
            <button
              type="button"
              onClick={() => quickFill("moderator@2handtoyou.org")}
              className="p-2 border border-slate-200 hover:border-amber-400 hover:bg-amber-50/50 rounded-lg text-slate-700 text-left transition"
            >
              <div className="font-bold text-slate-900">Moderator</div>
              <div className="text-[10px] text-slate-500 truncate">moderator@...</div>
            </button>
            <button
              type="button"
              onClick={() => quickFill("admin@2handtoyou.org")}
              className="p-2 border border-slate-200 hover:border-purple-400 hover:bg-purple-50/50 rounded-lg text-slate-700 text-left transition"
            >
              <div className="font-bold text-slate-900">Administrator</div>
              <div className="text-[10px] text-slate-500 truncate">admin@...</div>
            </button>
          </div>
        </div>

        <div className="text-center text-xs text-slate-500">
          Don't have an account yet?{" "}
          <Link href="/register" className="font-bold text-blue-600 hover:underline">
            Register here
          </Link>
        </div>
      </div>
    </div>
  );
}

