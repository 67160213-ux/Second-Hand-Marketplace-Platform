"use client";

export const dynamic = "force-dynamic";

import { Suspense, useEffect, useRef, useState } from "react";
import { useSearchParams } from "next/navigation";
import {
  MessageSquare,
  Send,
  ShieldAlert,
  Sparkles,
  TrendingDown,
  Check,
  X,
  Repeat,
  AlertTriangle,
} from "lucide-react";
import { API_URL, WS_URL } from "@/lib/api";

function MessagesContent() {
  const searchParams = useSearchParams();
  const targetProductId = searchParams?.get("productId");
  const initialOffer = searchParams?.get("offer");

  const [conversations, setConversations] = useState<any[]>([]);
  const [activeConvId, setActiveConvId] = useState<string>("");
  const [messages, setMessages] = useState<any[]>([]);
  const [inputContent, setInputContent] = useState("");
  const [currentUserId, setCurrentUserId] = useState<string>("buyer-user");
  const [offerPriceInput, setOfferPriceInput] = useState(initialOffer || "");
  const [scamWarning, setScamWarning] = useState<string | null>(null);

  const [wsState, setWsState] = useState<"connected" | "connecting" | "offline">("connecting");

  const socketRef = useRef<WebSocket | null>(null);
  const messagesEndRef = useRef<HTMLDivElement | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const pingIntervalRef = useRef<NodeJS.Timeout | null>(null);
  const retryCountRef = useRef(0);

  useEffect(() => {
    const storedUserId =
      typeof window !== "undefined"
        ? localStorage.getItem("user_id") || "buyer.alice"
        : "buyer.alice";
    setCurrentUserId(storedUserId);

    // Initial mock conversations for immediate demo
    const defaultConvs = [
      {
        id: "conv-1",
        product_id: "demo-iphone",
        product_title: "Apple iPhone 14 Pro Max 256GB Deep Purple",
        product_price: 26500,
        product_image_url:
          "https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=200&auto=format&fit=crop",
        other_name: "Somchai Tech (Seller)",
        latest_message: "Yes, it is still available. BTS Asok works great for me.",
        last_message_at: "10:30 AM",
      },
      {
        id: "conv-2",
        product_id: "demo-sony",
        product_title: "Sony WH-1000XM5 Wireless Headphones",
        product_price: 8900,
        product_image_url:
          "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=200&auto=format&fit=crop",
        other_name: "Pro Audio BKK",
        latest_message: "Can send tracking number within 1 hour.",
        last_message_at: "Yesterday",
      },
    ];

    setConversations(defaultConvs);
    setActiveConvId("conv-1");

    const defaultMessages = [
      {
        id: "m-1",
        sender_id: "buyer-user",
        content: "Hello Khun Somchai! Is this iPhone still available?",
        created_at: "10:28 AM",
      },
      {
        id: "m-2",
        sender_id: "seller-user",
        content: "Hello! Yes, it is still available. Battery health is at 94%.",
        created_at: "10:29 AM",
      },
      {
        id: "m-3",
        sender_id: "buyer-user",
        content: initialOffer
          ? `🤝 Made a price offer: ${parseFloat(initialOffer).toLocaleString()} THB`
          : "🤝 Made a price offer: 24,000 THB (Valid for 24 hours)",
        is_offer: true,
        offered_price: initialOffer ? parseFloat(initialOffer) : 24000,
        offer_status: "PENDING",
        created_at: "10:30 AM",
      },
    ];
    setMessages(defaultMessages);

    // Resilient WebSocket connection with Exponential Backoff & Heartbeat
    function connectWs() {
      if (typeof window === "undefined") return;
      setWsState("connecting");

      try {
        const storedToken = localStorage.getItem("token") || "";
        const wsUrl = `${WS_URL}/${storedUserId}${storedToken ? `?token=${encodeURIComponent(storedToken)}` : ""}`;
        const ws = new WebSocket(wsUrl);
        socketRef.current = ws;

        ws.onopen = () => {
          setWsState("connected");
          retryCountRef.current = 0;

          // Start Heartbeat Ping every 25 seconds
          if (pingIntervalRef.current) clearInterval(pingIntervalRef.current);
          pingIntervalRef.current = setInterval(() => {
            if (ws.readyState === WebSocket.OPEN) {
              ws.send(JSON.stringify({ type: "PING" }));
            }
          }, 25000);
        };

        ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);
            if (data.type === "PONG") return; // Heartbeat response

            if (data.type === "NEW_MESSAGE") {
              setMessages((prev) => [
                ...prev,
                {
                  id: `m-${Date.now()}`,
                  sender_id: data.sender_id,
                  content: data.content,
                  is_flagged_scam: data.is_flagged_scam,
                  created_at: new Date().toLocaleTimeString([], {
                    hour: "2-digit",
                    minute: "2-digit",
                  }),
                },
              ]);
              if (data.is_flagged_scam) {
                setScamWarning(
                  "⚠️ Local AI Scam Alert: Suspicious phrase or bank detail detected. Never transfer funds outside 2HandToYou."
                );
              }
            }
          } catch (e) {
            // ignore
          }
        };

        ws.onclose = () => {
          setWsState("offline");
          if (pingIntervalRef.current) clearInterval(pingIntervalRef.current);

          // Exponential backoff reconnect
          const backoff = Math.min(1000 * Math.pow(2, retryCountRef.current), 10000);
          retryCountRef.current += 1;
          reconnectTimeoutRef.current = setTimeout(connectWs, backoff);
        };

        ws.onerror = () => {
          ws.close();
        };
      } catch (e) {
        setWsState("offline");
      }
    }

    connectWs();

    return () => {
      if (reconnectTimeoutRef.current) clearTimeout(reconnectTimeoutRef.current);
      if (pingIntervalRef.current) clearInterval(pingIntervalRef.current);
      socketRef.current?.close();
    };
  }, [initialOffer]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSendMessage = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputContent.trim()) return;

    // Local AI scam keyword detector
    const scamPhrases = ["โอนตรง", "แอดไลน์", "line id", "line:"];
    const detected = scamPhrases.some((p) => inputContent.toLowerCase().includes(p));

    const newMsg = {
      id: `m-${Date.now()}`,
      sender_id: currentUserId,
      content: inputContent,
      is_flagged_scam: detected,
      created_at: new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
      }),
    };

    setMessages((prev) => [...prev, newMsg]);
    setInputContent("");

    if (detected) {
      setScamWarning(
        "⚠️ Local AI Shield: Prohibited off-platform contact/payment attempt detected."
      );
    } else {
      setScamWarning(null);
    }

    // Broadcast over WebSocket if connected
    if (socketRef.current?.readyState === WebSocket.OPEN) {
      socketRef.current.send(
        JSON.stringify({
          type: "NEW_MESSAGE",
          conversation_id: activeConvId,
          content: newMsg.content,
          target_user_id: "seller-user",
        })
      );
    }
  };

  const handleAcceptOffer = (msgId: string) => {
    setMessages((prev) =>
      prev.map((m) =>
        m.id === msgId ? { ...m, offer_status: "ACCEPTED" } : m
      )
    );
    setMessages((prev) => [
      ...prev,
      {
        id: `m-${Date.now()}`,
        sender_id: "seller-user",
        content: "✅ Offer of 24,000 THB accepted! Listing reserved for checkout.",
        created_at: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      },
    ]);
  };

  const activeConv =
    conversations.find((c) => c.id === activeConvId) || conversations[0];

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 h-[calc(100vh-5rem)] flex flex-col">
      {/* Safety Warning Banner */}
      <div className="bg-amber-50 border border-amber-200 p-3 rounded-2xl flex items-center gap-2 text-xs text-amber-900 mb-4 shrink-0 shadow-sm">
        <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0" />
        <span>
          <strong>2HandToYou Safety Protocol:</strong> Never send direct bank transfers or add external Line IDs. All payments must proceed via Escrow to protect your funds.
        </span>
      </div>

      {scamWarning && (
        <div className="bg-rose-50 border border-rose-300 p-3 rounded-2xl flex items-center gap-2 text-xs text-rose-800 mb-4 shrink-0 animate-pulse">
          <ShieldAlert className="w-4 h-4 text-rose-600 shrink-0" />
          <span>{scamWarning}</span>
        </div>
      )}

      {/* Split Pane Chat Box */}
      <div className="flex-1 bg-white border border-slate-200 rounded-3xl overflow-hidden shadow-sm flex flex-col md:flex-row">
        {/* Left: Conversations Sidebar */}
        <div className="w-full md:w-80 border-r border-slate-100 flex flex-col bg-slate-50/50">
          <div className="p-4 border-b border-slate-100 flex items-center justify-between">
            <h2 className="font-extrabold text-base text-slate-900 flex items-center gap-2">
              <MessageSquare className="w-4 h-4 text-blue-600" />
              <span>Chats & Negotiations</span>
            </h2>
            <div className="flex items-center gap-1.5 text-[10px] font-bold">
              <span
                className={`w-2 h-2 rounded-full ${
                  wsState === "connected"
                    ? "bg-emerald-500 animate-pulse"
                    : wsState === "connecting"
                    ? "bg-amber-400 animate-ping"
                    : "bg-slate-400"
                }`}
              />
              <span className={wsState === "connected" ? "text-emerald-700" : "text-slate-500"}>
                {wsState === "connected" ? "Live Connected" : wsState === "connecting" ? "Connecting..." : "Offline Sync"}
              </span>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto divide-y divide-slate-100">
            {conversations.map((c) => (
              <button
                key={c.id}
                type="button"
                onClick={() => setActiveConvId(c.id)}
                className={`w-full p-4 text-left transition flex gap-3 items-center ${
                  activeConvId === c.id ? "bg-blue-50/70" : "hover:bg-slate-100/50"
                }`}
              >
                <img
                  src={c.product_image_url}
                  alt={c.product_title}
                  className="w-12 h-12 rounded-xl object-cover border border-slate-200 shrink-0"
                />
                <div className="flex-1 min-w-0">
                  <div className="flex justify-between items-baseline">
                    <span className="font-bold text-xs text-slate-900 truncate">
                      {c.other_name}
                    </span>
                    <span className="text-[10px] text-slate-400">
                      {c.last_message_at}
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 truncate mt-0.5">
                    {c.latest_message}
                  </p>
                  <span className="text-[11px] font-extrabold text-blue-600">
                    ฿{c.product_price.toLocaleString()}
                  </span>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Right: Active Chat Stream */}
        <div className="flex-1 flex flex-col bg-white">
          {/* Header */}
          {activeConv && (
            <div className="p-4 border-b border-slate-100 flex items-center justify-between bg-white shrink-0">
              <div className="flex items-center gap-3">
                <img
                  src={activeConv.product_image_url}
                  alt="Product"
                  className="w-10 h-10 rounded-lg object-cover border border-slate-200"
                />
                <div>
                  <h3 className="font-bold text-sm text-slate-900 line-clamp-1">
                    {activeConv.product_title}
                  </h3>
                  <div className="text-xs font-extrabold text-blue-600">
                    Asking Price: ฿{activeConv.product_price.toLocaleString()}
                  </div>
                </div>
              </div>

              <span className="px-3 py-1 bg-emerald-50 text-emerald-700 text-xs font-bold rounded-full border border-emerald-200">
                Escrow Protected
              </span>
            </div>
          )}

          {/* Messages Stream */}
          <div className="flex-1 p-4 overflow-y-auto space-y-3 bg-slate-50/30">
            {messages.map((msg) => {
              const isMe = msg.sender_id === currentUserId;

              if (msg.is_offer) {
                return (
                  <div key={msg.id} className="flex justify-center my-3">
                    <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-2xl max-w-sm w-full text-center space-y-2 shadow-sm">
                      <div className="flex items-center justify-center gap-1.5 text-xs font-bold text-emerald-800 uppercase tracking-wider">
                        <TrendingDown className="w-4 h-4 text-emerald-600" />
                        <span>Formal Price Offer</span>
                      </div>
                      <div className="text-2xl font-black text-emerald-700">
                        ฿{msg.offered_price.toLocaleString()}
                      </div>
                      <p className="text-[11px] text-emerald-600">
                        Valid for 24 hours. Accepting locks item reservation.
                      </p>

                      {msg.offer_status === "ACCEPTED" ? (
                        <div className="p-2 bg-emerald-600 text-white rounded-xl text-xs font-bold">
                          ✓ Offer Accepted
                        </div>
                      ) : (
                        <div className="flex gap-2 justify-center pt-1">
                          <button
                            type="button"
                            onClick={() => handleAcceptOffer(msg.id)}
                            className="px-4 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold rounded-lg transition"
                          >
                            Accept Offer
                          </button>
                          <button
                            type="button"
                            className="px-3 py-1.5 border border-slate-300 text-slate-600 text-xs font-semibold rounded-lg hover:bg-slate-100 transition"
                          >
                            Decline
                          </button>
                        </div>
                      )}
                    </div>
                  </div>
                );
              }

              return (
                <div
                  key={msg.id}
                  className={`flex flex-col ${isMe ? "items-end" : "items-start"}`}
                >
                  <div
                    className={`max-w-md px-4 py-2.5 rounded-2xl text-sm shadow-sm ${
                      isMe
                        ? "bg-blue-600 text-white rounded-br-sm"
                        : "bg-white border border-slate-200 text-slate-800 rounded-bl-sm"
                    } ${msg.is_flagged_scam ? "border-rose-400 bg-rose-50 text-rose-900" : ""}`}
                  >
                    {msg.content}
                  </div>
                  <span className="text-[10px] text-slate-400 px-1 mt-0.5">
                    {msg.created_at}
                  </span>
                </div>
              );
            })}
            <div ref={messagesEndRef} />
          </div>

          {/* Chat Input Bar */}
          <form
            onSubmit={handleSendMessage}
            className="p-3 border-t border-slate-100 bg-white flex items-center gap-2"
          >
            <input
              type="text"
              value={inputContent}
              onChange={(e) => setInputContent(e.target.value)}
              placeholder="Type message... (Real-time AI scam screening active)"
              className="flex-1 bg-slate-100 border border-slate-200 rounded-full px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white transition"
            />
            <button
              type="submit"
              className="p-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-full transition shadow-sm"
            >
              <Send className="w-4 h-4" />
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}

export default function MessagesPage() {
  return (
    <Suspense fallback={<div className="p-10 text-center text-slate-500">Loading messages...</div>}>
      <MessagesContent />
    </Suspense>
  );
}

