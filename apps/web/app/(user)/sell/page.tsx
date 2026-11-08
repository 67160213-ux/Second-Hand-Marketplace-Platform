"use client";

import { useState } from "react";
import { Sparkles, DollarSign, FileText, Check, ArrowRight, ShieldAlert } from "lucide-react";
import { API_URL } from "@/lib/api";

export default function SellPage() {
  const [brand, setBrand] = useState("");
  const [model, setModel] = useState("");
  const [originalPrice, setOriginalPrice] = useState("");
  const [condition, setCondition] = useState("LIKE_NEW");
  const [notes, setNotes] = useState("");

  const [isAiLoading, setIsAiLoading] = useState(false);
  const [priceEstimate, setPriceEstimate] = useState<any>(null);
  const [generatedTitle, setGeneratedTitle] = useState("");
  const [generatedDescription, setGeneratedDescription] = useState("");
  const [suggestedPrice, setSuggestedPrice] = useState<number | "">("");

  const handleAiValuation = async () => {
    setIsAiLoading(true);
    try {
      const orig = originalPrice ? parseFloat(originalPrice) : 10000;
      const res = await fetch(`${API_URL}/ai/estimate-price`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          category_id: "electronics",
          condition_id: condition,
          brand: brand || "Brand",
          model: model || "Device",
          original_price: orig,
        }),
      });
      const data = await res.json();
      if (data.success) {
        setPriceEstimate(data.data);
        setSuggestedPrice(data.data.suggested_price);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsAiLoading(false);
    }
  };

  const handleAiDescription = async () => {
    setIsAiLoading(true);
    try {
      const res = await fetch(`${API_URL}/ai/describe`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          brand: brand || "Apple",
          model: model || "iPhone",
          condition_code: condition,
          notes: notes,
        }),
      });
      const data = await res.json();
      if (data.success) {
        setGeneratedTitle(data.data.suggested_title);
        setGeneratedDescription(data.data.suggested_description);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsAiLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-10 space-y-8">
      <div>
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-blue-100 text-blue-800 text-xs font-semibold mb-2">
          <Sparkles className="w-3.5 h-3.5" />
          <span>AI-Augmented Seller Assistant</span>
        </div>
        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
          Create Product Listing
        </h1>
        <p className="text-sm text-slate-500 mt-1">
          Let our automated valuation and description models assist you in drafting a high-converting listing.
        </p>
      </div>

      <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-6">
        <h2 className="text-lg font-bold text-slate-900 border-b border-slate-100 pb-3">
          1. Basic Product Specifications
        </h2>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
              Brand
            </label>
            <input
              type="text"
              placeholder="e.g. Apple, Sony, Canon"
              value={brand}
              onChange={(e) => setBrand(e.target.value)}
              className="w-full border border-slate-200 rounded-xl px-3.5 py-2.5 text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
              Model / Variant
            </label>
            <input
              type="text"
              placeholder="e.g. iPhone 14 Pro Max 256GB"
              value={model}
              onChange={(e) => setModel(e.target.value)}
              className="w-full border border-slate-200 rounded-xl px-3.5 py-2.5 text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
              Original Retail Price (THB)
            </label>
            <input
              type="number"
              placeholder="e.g. 42900"
              value={originalPrice}
              onChange={(e) => setOriginalPrice(e.target.value)}
              className="w-full border border-slate-200 rounded-xl px-3.5 py-2.5 text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
              Condition Grade
            </label>
            <select
              value={condition}
              onChange={(e) => setCondition(e.target.value)}
              className="w-full border border-slate-200 rounded-xl px-3.5 py-2.5 text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none bg-white"
            >
              <option value="NEW">Brand New (Unopened)</option>
              <option value="LIKE_NEW">Like New (Mint Condition)</option>
              <option value="GOOD">Good (Light Normal Usage)</option>
              <option value="FAIR">Fair (Visible Scratches)</option>
              <option value="POOR">For Parts / Repair</option>
            </select>
          </div>
        </div>

        {/* AI Action Buttons */}
        <div className="pt-2 flex flex-wrap gap-3">
          <button
            type="button"
            onClick={handleAiValuation}
            disabled={isAiLoading}
            className="flex items-center gap-1.5 px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-sm font-semibold transition shadow-sm"
          >
            <DollarSign className="w-4 h-4" />
            <span>Estimate Fair Price</span>
          </button>

          <button
            type="button"
            onClick={handleAiDescription}
            disabled={isAiLoading}
            className="flex items-center gap-1.5 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-sm font-semibold transition shadow-sm"
          >
            <Sparkles className="w-4 h-4" />
            <span>Generate Description</span>
          </button>
        </div>

        {/* AI Price Estimate Display */}
        {priceEstimate && (
          <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-xl space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-emerald-800 uppercase tracking-wider">
                AI Suggested Price Range
              </span>
              <span className="text-xs text-emerald-600 font-semibold">
                Confidence: {Math.round(priceEstimate.confidence_score * 100)}%
              </span>
            </div>
            <div className="text-2xl font-extrabold text-emerald-700">
              ฿{priceEstimate.suggested_price.toLocaleString()}{" "}
              <span className="text-sm font-normal text-emerald-600">
                (Range: ฿{priceEstimate.min_suggested_price.toLocaleString()} – ฿
                {priceEstimate.max_suggested_price.toLocaleString()})
              </span>
            </div>
            <p className="text-xs text-emerald-600">{priceEstimate.note}</p>
          </div>
        )}

        {/* Listing Title & Description Editor */}
        <div className="space-y-4 pt-4 border-t border-slate-100">
          <h2 className="text-lg font-bold text-slate-900">
            2. Review & Refine Listing
          </h2>

          <div>
            <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
              Final Selling Price (THB)
            </label>
            <input
              type="number"
              value={suggestedPrice}
              onChange={(e) => setSuggestedPrice(e.target.value ? parseFloat(e.target.value) : "")}
              placeholder="e.g. 26500"
              className="w-full max-w-xs border border-slate-200 rounded-xl px-3.5 py-2.5 text-sm font-bold text-blue-600 focus:ring-2 focus:ring-blue-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
              Product Title
            </label>
            <input
              type="text"
              value={generatedTitle}
              onChange={(e) => setGeneratedTitle(e.target.value)}
              placeholder="Listing title..."
              className="w-full border border-slate-200 rounded-xl px-3.5 py-2.5 text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
              Description (Markdown Supported)
            </label>
            <textarea
              rows={8}
              value={generatedDescription}
              onChange={(e) => setGeneratedDescription(e.target.value)}
              placeholder="Product details, condition notes, accessories included..."
              className="w-full border border-slate-200 rounded-xl p-3 text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none font-mono text-xs leading-relaxed"
            />
          </div>

          <div className="pt-2 flex justify-end">
            <button
              type="button"
              className="flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-blue-600 to-indigo-600 text-white font-semibold text-sm rounded-xl shadow-md hover:from-blue-700 hover:to-indigo-700 transition"
            >
              <span>Publish Listing</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

