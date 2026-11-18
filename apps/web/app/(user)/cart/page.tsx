"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ShoppingCart, Trash2, ArrowRight, ShieldCheck, ShoppingBag } from "lucide-react";
import { API_URL } from "@/lib/api";

export default function CartPage() {
  const router = useRouter();
  const [cartItems, setCartItems] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    async function loadCart() {
      const defaultDemo = [
        {
          id: "c-item-1",
          product_id: "3b71a508-967d-40d1-88ab-1c2afc2a3d3b",
          product_title: "Apple iPhone 14 Pro Max 256GB Deep Purple (Like New)",
          product_price: 26500,
          product_image_url:
            "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=300&auto=format&fit=crop",
          seller_id: "seller-somchai",
        },
      ];

      try {
        const localRaw = localStorage.getItem("handtoyou_cart");
        if (localRaw) {
          const parsed = JSON.parse(localRaw);
          if (Array.isArray(parsed)) {
            setCartItems(parsed);
            setIsLoading(false);
            return;
          }
        }
      } catch {
        // ignore
      }

      const token = typeof window !== "undefined" ? localStorage.getItem("token") : null;
      if (!token) {
        setCartItems(defaultDemo);
        setIsLoading(false);
        return;
      }

      try {
        const res = await fetch(`${API_URL}/cart`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        const json = await res.json();
        if (json.success && json.data?.items && json.data.items.length > 0) {
          setCartItems(json.data.items);
        } else {
          setCartItems(defaultDemo);
        }
      } catch (err) {
        setCartItems(defaultDemo);
      } finally {
        setIsLoading(false);
      }
    }

    loadCart();
  }, []);

  const removeItem = async (itemId: string) => {
    const updated = cartItems.filter((i) => i.id !== itemId);
    setCartItems(updated);
    try {
      localStorage.setItem("handtoyou_cart", JSON.stringify(updated));
      window.dispatchEvent(new Event("handtoyou-cart-updated"));
    } catch {
      // ignore
    }
    const token = typeof window !== "undefined" ? localStorage.getItem("token") : null;
    if (token) {
      try {
        await fetch(`${API_URL}/cart/items/${itemId}`, {
          method: "DELETE",
          headers: { Authorization: `Bearer ${token}` },
        });
      } catch (e) {
        // ignore
      }
    }
  };

  const subtotal = cartItems.reduce((acc, item) => acc + item.product_price, 0);
  const shippingFee = cartItems.length > 0 ? 50 : 0;
  const total = subtotal + shippingFee;

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      <div>
        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight flex items-center gap-2.5">
          <ShoppingCart className="w-8 h-8 text-blue-600" />
          <span>Shopping Cart</span>
        </h1>
        <p className="text-xs sm:text-sm text-slate-500 mt-1">
          Review your chosen second-hand items before proceeding to Escrow Checkout.
        </p>
      </div>

      {isLoading ? (
        <div className="py-20 text-center text-sm text-slate-500">
          Loading your cart items...
        </div>
      ) : cartItems.length === 0 ? (
        <div className="bg-white border border-slate-200 rounded-3xl p-12 text-center space-y-4">
          <ShoppingBag className="w-12 h-12 text-slate-300 mx-auto" />
          <h2 className="text-lg font-bold text-slate-800">Your cart is currently empty</h2>
          <p className="text-xs text-slate-500 max-w-sm mx-auto">
            Discover thousands of inspected second-hand gadgets, phones, and computers on our catalog.
          </p>
          <Link
            href="/browse"
            className="inline-flex items-center gap-1.5 px-6 py-2.5 bg-blue-600 text-white font-semibold text-sm rounded-xl hover:bg-blue-700 transition"
          >
            <span>Explore Catalog</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {/* Cart Item List (8 Cols) */}
          <div className="lg:col-span-8 space-y-4">
            {cartItems.map((item) => (
              <div
                key={item.id}
                className="bg-white border border-slate-200 rounded-2xl p-4 sm:p-5 flex gap-4 items-center justify-between shadow-sm"
              >
                <div className="flex gap-4 items-center">
                  <div className="w-20 h-20 bg-slate-100 rounded-xl overflow-hidden shrink-0 border border-slate-100">
                    {item.product_image_url ? (
                      <img
                        src={item.product_image_url}
                        alt={item.product_title}
                        onError={(e) => {
                          (e.target as HTMLImageElement).src =
                            "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=300&auto=format&fit=crop";
                        }}
                        className="w-full h-full object-cover"
                      />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center text-xs text-slate-400">
                        No Image
                      </div>
                    )}
                  </div>

                  <div className="space-y-1">
                    <Link
                      href={`/products/${item.product_id}`}
                      className="text-sm sm:text-base font-bold text-slate-900 hover:text-blue-600 line-clamp-1 transition"
                    >
                      {item.product_title}
                    </Link>
                    <div className="text-base font-extrabold text-blue-600">
                      ฿{Number(item.product_price).toLocaleString()}
                    </div>
                    <div className="text-[11px] text-slate-400">
                      Protected by 2HandToYou Escrow
                    </div>
                  </div>
                </div>

                <button
                  type="button"
                  onClick={() => removeItem(item.id)}
                  className="p-2 text-slate-400 hover:text-rose-600 hover:bg-rose-50 rounded-xl transition"
                  title="Remove item"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>

          {/* Order Summary (4 Cols) */}
          <div className="lg:col-span-4">
            <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-4 sticky top-24">
              <h2 className="text-base font-bold text-slate-900 border-b border-slate-100 pb-3">
                Order Summary
              </h2>

              <div className="space-y-2.5 text-xs text-slate-600">
                <div className="flex justify-between">
                  <span>Subtotal</span>
                  <span className="font-bold text-slate-900">
                    ฿{subtotal.toLocaleString()}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span>Domestic Express Delivery</span>
                  <span className="font-bold text-slate-900">
                    ฿{shippingFee.toLocaleString()}
                  </span>
                </div>
                <div className="pt-2 border-t border-slate-100 flex justify-between text-sm font-extrabold text-slate-900">
                  <span>Total Due</span>
                  <span className="text-blue-600 text-lg">
                    ฿{total.toLocaleString()}
                  </span>
                </div>
              </div>

              <button
                type="button"
                onClick={() =>
                  router.push(`/checkout?productId=${cartItems[0]?.product_id}`)
                }
                className="w-full py-3.5 bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm rounded-xl shadow-md transition flex items-center justify-center gap-2"
              >
                <span>Proceed to Checkout</span>
                <ArrowRight className="w-4 h-4" />
              </button>

              <div className="pt-2 flex items-center gap-2 text-[11px] text-slate-500">
                <ShieldCheck className="w-4 h-4 text-emerald-600 shrink-0" />
                <span>
                  Payments are held in escrow and released only after delivery is verified.
                </span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

