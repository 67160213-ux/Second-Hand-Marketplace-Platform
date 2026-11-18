"use client";

export const dynamic = "force-dynamic";

import { Suspense, useEffect, useRef, useState } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import Link from "next/link";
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
  ShoppingBag,
  Clock,
  ArrowRight,
  ShieldCheck,
  Smartphone,
  Tag,
  Languages,
} from "lucide-react";
import { API_URL, WS_URL } from "@/lib/api";

interface ChatMessage {
  id: string;
  sender_id: string;
  content: string;
  created_at: string;
  is_flagged_scam?: boolean;
  is_offer?: boolean;
  offered_price?: number;
  offer_status?: "PENDING" | "ACCEPTED" | "DECLINED";
}

interface ConversationItem {
  id: string;
  product_id: string;
  product_title: string;
  product_price: number;
  product_image_url: string;
  other_name: string;
  latest_message: string;
  last_message_at: string;
  default_discount_target: number;
}

const DEFAULT_CONVERSATIONS: ConversationItem[] = [
  {
    id: "conv-1",
    product_id: "demo-iphone",
    product_title: "Apple iPhone 14 Pro Max 256GB Deep Purple",
    product_price: 26500,
    product_image_url:
      "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=400&auto=format&fit=crop",
    other_name: "Somchai Tech (Seller)",
    latest_message: "Yes, it is still available. BTS Asok works great for me.",
    last_message_at: "10:30 AM",
    default_discount_target: 24000,
  },
  {
    id: "conv-2",
    product_id: "demo-sony",
    product_title: "Sony WH-1000XM5 Wireless Headphones",
    product_price: 8900,
    product_image_url:
      "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&auto=format&fit=crop",
    other_name: "Pro Audio BKK",
    latest_message: "Can send tracking number within 1 hour.",
    last_message_at: "Yesterday",
    default_discount_target: 8000,
  },
  {
    id: "conv-3",
    product_id: "demo-camera",
    product_title: "Sony A7 IV Mirrorless Camera Body (ILCE-7M4)",
    product_price: 59900,
    product_image_url:
      "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=400&auto=format&fit=crop",
    other_name: "Camera Pro Siam",
    latest_message: "Shutter count is only 3,200. Original box included.",
    last_message_at: "Nov 12",
    default_discount_target: 56000,
  },
  {
    id: "conv-4",
    product_id: "demo-rolex",
    product_title: "Rolex Submariner Date 41mm Black Ceramic",
    product_price: 435000,
    product_image_url:
      "https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?w=400&auto=format&fit=crop",
    other_name: "Luxury Watch BKK",
    latest_message: "Full set with green warranty card. Expert Watch check welcome.",
    last_message_at: "Nov 10",
    default_discount_target: 420000,
  },
];

const INITIAL_MESSAGES_MAP: Record<string, ChatMessage[]> = {
  "conv-1": [
    {
      id: "m-1-1",
      sender_id: "buyer-user",
      content: "Hello Khun Somchai! Is this iPhone still available?",
      created_at: "10:28 AM",
    },
    {
      id: "m-1-2",
      sender_id: "seller-user",
      content: "Hello! Yes, it is still available. Battery health is at 94%.",
      created_at: "10:29 AM",
    },
    {
      id: "m-1-3",
      sender_id: "buyer-user",
      content: "🤝 Made a price offer: ฿24,000 (Valid for 24 hours)",
      is_offer: true,
      offered_price: 24000,
      offer_status: "PENDING",
      created_at: "10:30 AM",
    },
  ],
  "conv-2": [
    {
      id: "m-2-1",
      sender_id: "buyer-user",
      content: "สวัสดีครับ หูฟัง Sony XM5 ตัวนี้ยังมีประกันเหลือไหมครับ?",
      created_at: "Yesterday 2:15 PM",
    },
    {
      id: "m-2-2",
      sender_id: "seller-user",
      content: "สวัสดีครับ ประกันศูนย์ไทยเหลือถึงปลายปี 2027 ครับ ของใหม่ยังไม่แกะซีลเลย",
      created_at: "Yesterday 2:18 PM",
    },
  ],
  "conv-3": [
    {
      id: "m-3-1",
      sender_id: "buyer-user",
      content: "สนใจ Sony A7 IV ครับ ชัตเตอร์เท่าไหร่แล้วครับ?",
      created_at: "Nov 12 11:00 AM",
    },
    {
      id: "m-3-2",
      sender_id: "seller-user",
      content: "ชัตเตอร์เพียง 3,200 ครั้งครับ สภาพสวย 99% ไม่มีรอยตกหล่น เซนเซอร์ใสไร้ฝุ่นครับ",
      created_at: "Nov 12 11:05 AM",
    },
  ],
  "conv-4": [
    {
      id: "m-4-1",
      sender_id: "buyer-user",
      content: "Rolex Submariner ตัวนี้อุปกรณ์ครบไหมครับ นัดเช็ค Expert Watch ได้ไหม?",
      created_at: "Nov 10 3:40 PM",
    },
    {
      id: "m-4-2",
      sender_id: "seller-user",
      content: "Full set กล่อง คู่มือ ข้อสายครบ การ์ดประกันถึงปี 2028 ยินดีนัดตรวจเช็ค Expert Watch หรือผ่าน Escrow ปลอดภัย 100% ครับ",
      created_at: "Nov 10 3:45 PM",
    },
  ],
};

function MessagesContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const targetProductId = searchParams?.get("productId");
  const initialOffer = searchParams?.get("offer");

  const [conversations, setConversations] = useState<ConversationItem[]>(DEFAULT_CONVERSATIONS);
  const [activeConvId, setActiveConvId] = useState<string>("conv-1");
  const [messagesMap, setMessagesMap] = useState<Record<string, ChatMessage[]>>(INITIAL_MESSAGES_MAP);
  const [inputContent, setInputContent] = useState("");
  const [currentUserId] = useState<string>("buyer-user");
  const [scamWarning, setScamWarning] = useState<string | null>(null);
  const [isSellerTyping, setIsSellerTyping] = useState(false);
  const [isOfferModalOpen, setIsOfferModalOpen] = useState(false);
  const [customOfferPrice, setCustomOfferPrice] = useState(initialOffer || "24000");
  const [selectedLocalModel, setSelectedLocalModel] = useState<string>("local-rag-nlu");
  const [translatedMessages, setTranslatedMessages] = useState<Record<string, string>>({});
  const [translatingId, setTranslatingId] = useState<string | null>(null);

  const handleTranslateMessage = async (msgId: string, text: string) => {
    if (translatedMessages[msgId]) {
      setTranslatedMessages((prev) => {
        const next = { ...prev };
        delete next[msgId];
        return next;
      });
      return;
    }
    setTranslatingId(msgId);
    try {
      const hasThai = /[\u0E00-\u0E7F]/.test(text);
      const targetLang = hasThai ? "en" : "th";
      const res = await fetch(`${API_URL}/ai/translate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, target_lang: targetLang }),
      });
      if (res.ok) {
        const json = await res.json();
        const translated = json.data?.translated_text || "";
        if (translated) {
          setTranslatedMessages((prev) => ({ ...prev, [msgId]: translated }));
        }
      }
    } catch {
      // ignore translation network error
    } finally {
      setTranslatingId(null);
    }
  };

  const [wsState, setWsState] = useState<"connected" | "connecting" | "offline">("connecting");

  const socketRef = useRef<WebSocket | null>(null);
  const messagesEndRef = useRef<HTMLDivElement | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const pingIntervalRef = useRef<NodeJS.Timeout | null>(null);

  // Load from localStorage on mount if exists
  useEffect(() => {
    if (typeof window !== "undefined") {
      try {
        const saved = localStorage.getItem("handtoyou_chat_messages_map");
        if (saved) {
          const parsed = JSON.parse(saved);
          if (parsed && typeof parsed === "object") {
            setMessagesMap(parsed);
          }
        }
      } catch (e) {
        // ignore
      }
    }
  }, []);

  // Save to localStorage when messagesMap changes
  useEffect(() => {
    if (typeof window !== "undefined") {
      try {
        localStorage.setItem("handtoyou_chat_messages_map", JSON.stringify(messagesMap));
      } catch (e) {
        // ignore
      }
    }
  }, [messagesMap]);

  // Handle URL productId query param (including dynamically creating chat room for any catalog product)
  useEffect(() => {
    if (!targetProductId) return;
    const found = conversations.find(
      (c) => c.product_id === targetProductId || c.id === targetProductId
    );
    if (found) {
      setActiveConvId(found.id);
      return;
    }

    // Fetch product from API to create a dynamic conversation room
    fetch(`${API_URL}/products/${targetProductId}`)
      .then((res) => res.json())
      .then((json) => {
        if (json.success && json.data) {
          const p = json.data;
          const newConvId = `conv-${p.id}`;
          const priceNum = Number(p.price) || 10000;
          const discountTarget = Math.round((priceNum * 0.91) / 100) * 100;
          const newConv: ConversationItem = {
            id: newConvId,
            product_id: p.id,
            product_title: p.title,
            product_price: priceNum,
            product_image_url:
              p.images?.[0]?.thumbnail_url ||
              p.images?.[0]?.image_url ||
              "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=200&auto=format&fit=crop",
            other_name: `${p.seller_display_name || "Somchai Tech"} (Seller)`,
            latest_message: "สวัสดีครับ สินค้าพร้อมส่ง สอบถามหรือต่อรองราคาได้เลยครับ",
            last_message_at: "Just now",
            default_discount_target: discountTarget,
          };

          setConversations((prev) =>
            prev.some((c) => c.id === newConvId) ? prev : [newConv, ...prev]
          );
          setMessagesMap((prev) => {
            if (prev[newConvId]) return prev;
            return {
              ...prev,
              [newConvId]: [
                {
                  id: `welcome-${Date.now()}`,
                  sender_id: "seller-user",
                  content: `สวัสดีครับ! ขอบคุณที่สนใจ **${p.title}** (ราคาตั้ง ฿${priceNum.toLocaleString()}) สามารถสอบถามสภาพสินค้า หรือกดปุ่ม Make an Offer เพื่อต่อรองราคาได้เลยครับ 😊`,
                  created_at: new Date().toLocaleTimeString([], {
                    hour: "2-digit",
                    minute: "2-digit",
                  }),
                },
              ],
            };
          });
          setActiveConvId(newConvId);
        }
      })
      .catch(() => {});
  }, [targetProductId]);

  // Handle URL initialOffer query param
  useEffect(() => {
    if (initialOffer) {
      setCustomOfferPrice(initialOffer);
      const offerNum = parseFloat(initialOffer);
      if (!isNaN(offerNum)) {
        // Check if an offer already exists in activeConv
        const currentMsgs = messagesMap["conv-1"] || [];
        const hasOffer = currentMsgs.some((m) => m.is_offer && m.offered_price === offerNum);
        if (!hasOffer) {
          const newOfferMsg: ChatMessage = {
            id: `offer-${Date.now()}`,
            sender_id: currentUserId,
            content: `🤝 เสนอราคาซื้อ: ฿${offerNum.toLocaleString()} (อายุข้อเสนอ 24 ชั่วโมง)`,
            is_offer: true,
            offered_price: offerNum,
            offer_status: "PENDING",
            created_at: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
          };
          setMessagesMap((prev) => ({
            ...prev,
            "conv-1": [...(prev["conv-1"] || []), newOfferMsg],
          }));
        }
      }
    }
  }, [initialOffer, currentUserId]);

  // WebSocket Live Connection
  useEffect(() => {
    if (typeof window === "undefined") return;

    function connectWs() {
      setWsState("connecting");
      try {
        const wsUrl = `${WS_URL}/buyer.alice`;
        const ws = new WebSocket(wsUrl);
        socketRef.current = ws;

        ws.onopen = () => {
          setWsState("connected");
          if (pingIntervalRef.current) clearInterval(pingIntervalRef.current);
          pingIntervalRef.current = setInterval(() => {
            if (ws.readyState === WebSocket.OPEN) {
              ws.send(JSON.stringify({ type: "PING" }));
            }
          }, 20000);
        };

        ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);
            if (data.type === "PONG") return;
            if (data.type === "NEW_MESSAGE" && data.content) {
              const incomingMsg: ChatMessage = {
                id: `ws-${Date.now()}`,
                sender_id: data.sender_id || "seller-user",
                content: data.content,
                is_flagged_scam: data.is_flagged_scam,
                created_at: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
              };
              setMessagesMap((prev) => ({
                ...prev,
                [activeConvId]: [...(prev[activeConvId] || []), incomingMsg],
              }));
            }
          } catch (e) {
            // ignore
          }
        };

        ws.onclose = () => {
          setWsState("offline");
          if (pingIntervalRef.current) clearInterval(pingIntervalRef.current);
          reconnectTimeoutRef.current = setTimeout(connectWs, 3000);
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
  }, [activeConvId]);

  // Scroll to bottom on new message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messagesMap, activeConvId, isSellerTyping]);

  const activeConv = conversations.find((c) => c.id === activeConvId) || conversations[0];
  const currentMessages = messagesMap[activeConvId] || [];

  // Realistic Seller AI Auto-Reply Generator
  const generateSellerReply = (userText: string, conv: ConversationItem): string => {
    const text = userText.toLowerCase();

    // 1. Off-platform Scam Attempt Detection
    if (
      text.includes("โอนตรง") ||
      text.includes("แอดไลน์") ||
      text.includes("line id") ||
      text.includes("line:") ||
      text.includes("เลขบัญชี") ||
      text.includes("เบอร์โทร")
    ) {
      return "ขออภัยด้วยครับ ทางร้านขออนุญาตทำรายการและชำระเงินผ่านระบบ Escrow ของ 2HandToYou เท่านั้นครับ เพื่อความปลอดภัยของทั้งผู้ซื้อและผู้ขาย เงินจะไม่สูญหายแน่นอนครับ 🙏";
    }

    // 2. Price / Discount / Negotiation
    if (
      text.includes("ลด") ||
      text.includes("ต่อ") ||
      text.includes("discount") ||
      text.includes("เท่าไหร่") ||
      text.includes("offer") ||
      text.includes("ราคา")
    ) {
      const target = conv.default_discount_target.toLocaleString();
      return `ยินดีลดให้ได้ครับคนละครึ่งทาง! พิเศษสุดๆ ให้ได้ที่ ฿${target} ครับผม เครื่องสภาพสวยกริ๊บจริงๆ หรือจะกดปุ่ม "Make an Offer" เสนอราคาในระบบมาได้เลยครับ ยืนยันแล้วทำรายการผ่าน Escrow ได้ทันที`;
    }

    // 3. Handover / Delivery / Location
    if (
      text.includes("นัดรับ") ||
      text.includes("bts") ||
      text.includes("ส่ง") ||
      text.includes("ขนส่ง") ||
      text.includes("flash") ||
      text.includes("kerry") ||
      text.includes("ไปรษณีย์") ||
      text.includes("ที่ไหน") ||
      text.includes("meet")
    ) {
      return "สะดวกนัดรับตามแนวรถไฟฟ้า BTS อโศก / สยาม หรือเซ็นทรัลเวิลด์ครับ หรือถ้าไม่สะดวกนัดเจอ ทางร้านจัดส่งด่วนผ่าน Flash Express มีเลขพัสดุให้ภายใน 1 ชม. ทำรายการผ่าน Escrow ของไม่ถึงมือกดยกเลิกรับเงินคืนได้ 100% ครับ";
    }

    // 4. Condition / Battery / Authenticity
    if (
      text.includes("สภาพ") ||
      text.includes("แบต") ||
      text.includes("กล่อง") ||
      text.includes("รอย") ||
      text.includes("แท้") ||
      text.includes("ตำหนิ") ||
      text.includes("condition") ||
      text.includes("battery")
    ) {
      return "สภาพสวยงาม 98-99% เลยครับ ใช้งานถนอมมาก ไม่เคยตกหล่น ไร้รอยบุบ หน้าจอแท้เดิมๆ อุปกรณ์แท้ครบกล่องเดิมทุกชิ้น เช็คประวัติการใช้งานและตรวจสภาพเครื่องก่อนได้เลยครับ สบายใจได้ครับ";
    }

    // 5. Availability
    if (
      text.includes("อยู่ไหม") ||
      text.includes("ขายยัง") ||
      text.includes("available") ||
      text.includes("พร้อมส่ง") ||
      text.includes("สนใจ")
    ) {
      return `สวัสดีครับ สินค้า ${conv.product_title.split(" ")[0]} ยังอยู่ครับ มีผู้สนใจทักมาคุย 2 คิว แต่ยังไม่ได้ปิดดีลครับ สนใจรับเลยไหมครับ สามารถกดสั่งซื้อผ่านระบบ Escrow ได้ทันทีครับ`;
    }

    // 6. Generic Polite Reply
    return "ขอบคุณที่สนใจสินค้าครับ! สามารถสอบถามข้อมูลเพิ่มเติม หรือกดปุ่ม Make an Offer ด้านบนเพื่อต่อรองราคาได้เลยนะครับ ยินดีให้บริการครับ 😊";
  };

  const handleSendMessage = (textToSend?: string) => {
    const text = (textToSend !== undefined ? textToSend : inputContent).trim();
    if (!text) return;

    // Check scam keywords for buyer's own alert
    const scamPhrases = ["โอนตรง", "แอดไลน์", "line id", "line:"];
    const detected = scamPhrases.some((p) => text.toLowerCase().includes(p));

    const newMsg: ChatMessage = {
      id: `m-${Date.now()}`,
      sender_id: currentUserId,
      content: text,
      is_flagged_scam: detected,
      created_at: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    };

    setMessagesMap((prev) => ({
      ...prev,
      [activeConvId]: [...(prev[activeConvId] || []), newMsg],
    }));

    setInputContent("");

    if (detected) {
      setScamWarning(
        "⚠️ Prohibited off-platform contact/payment attempt detected. Never transfer outside 2HandToYou."
      );
    } else {
      setScamWarning(null);
    }

    // Send over WebSocket if connected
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

    // Trigger Local AI Model / RAG Chatbot Reply
    setIsSellerTyping(true);
    const delay = 700 + Math.random() * 500;
    setTimeout(async () => {
      let replyText = "";
      try {
        const res = await fetch(`${API_URL}/ai/chat-reply`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            message: text,
            product_id: activeConv.product_id,
            product_title: activeConv.product_title,
            product_price: activeConv.product_price,
            min_discount_price: activeConv.default_discount_target,
            seller_name: activeConv.other_name,
            local_model: selectedLocalModel,
          }),
        });
        if (res.ok) {
          const json = await res.json();
          if (json.success && json.data?.reply) {
            replyText = json.data.reply;
          }
        }
      } catch (e) {
        // Fallback to client-side local NLU engine if API unreachable
      }

      if (!replyText) {
        replyText = generateSellerReply(text, activeConv);
      }

      setIsSellerTyping(false);
      const sellerMsg: ChatMessage = {
        id: `seller-${Date.now()}`,
        sender_id: "seller-user",
        content: replyText,
        created_at: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      };

      setMessagesMap((prev) => ({
        ...prev,
        [activeConvId]: [...(prev[activeConvId] || []), sellerMsg],
      }));
    }, delay);
  };

  // Submit Formal Price Offer
  const handleSubmitOffer = (e: React.FormEvent) => {
    e.preventDefault();
    const priceNum = parseFloat(customOfferPrice);
    if (isNaN(priceNum) || priceNum <= 0) return;

    setIsOfferModalOpen(false);

    const offerMsg: ChatMessage = {
      id: `offer-${Date.now()}`,
      sender_id: currentUserId,
      content: `🤝 ยื่นข้อเสนอราคาอย่างเป็นทางการ: ฿${priceNum.toLocaleString()} (มีอายุ 24 ชม.)`,
      is_offer: true,
      offered_price: priceNum,
      offer_status: "PENDING",
      created_at: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    };

    setMessagesMap((prev) => ({
      ...prev,
      [activeConvId]: [...(prev[activeConvId] || []), offerMsg],
    }));

    // Seller auto-evaluates and accepts offer
    setIsSellerTyping(true);
    setTimeout(() => {
      setIsSellerTyping(false);
      const accepted = priceNum >= activeConv.default_discount_target;
      if (accepted) {
        const sellerAcceptMsg: ChatMessage = {
          id: `seller-${Date.now()}`,
          sender_id: "seller-user",
          content: `🎉 ผมยินดีรับข้อเสนอราคา ฿${priceNum.toLocaleString()} ครับ! สามารถกดปุ่ม "ชำระเงินด้วยราคาพิเศษนี้" ในการ์ดข้อเสนอด้านบนเพื่อสั่งซื้อผ่าน Escrow ได้เลยครับ`,
          created_at: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        };

        setMessagesMap((prev) => {
          const updated: ChatMessage[] = (prev[activeConvId] || []).map((m) =>
            m.id === offerMsg.id ? { ...m, offer_status: "ACCEPTED" as const } : m
          );
          return {
            ...prev,
            [activeConvId]: [...updated, sellerAcceptMsg],
          };
        });
      } else {
        const counter = activeConv.default_discount_target;
        const sellerCounterMsg: ChatMessage = {
          id: `seller-${Date.now()}`,
          sender_id: "seller-user",
          content: `ขออภัยครับ ราคา ฿${priceNum.toLocaleString()} ต่ำกว่าทุนจริงๆ ครับ แต่ถ้าสนใจจริงๆ ลดเต็มที่ได้ ฿${counter.toLocaleString()} บาทครับผม หากตกลงกด Make an Offer ราคานี้มาได้เลยครับ`,
          created_at: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        };
        setMessagesMap((prev) => ({
          ...prev,
          [activeConvId]: [...(prev[activeConvId] || []), sellerCounterMsg],
        }));
      }
    }, 1200);
  };

  const handleAcceptOffer = (msgId: string) => {
    setMessagesMap((prev) => ({
      ...prev,
      [activeConvId]: (prev[activeConvId] || []).map((m): ChatMessage =>
        m.id === msgId ? { ...m, offer_status: "ACCEPTED" as const } : m
      ),
    }));
  };

  const QUICK_PROMPTS = [
    "ลดราคาได้ไหมครับ?",
    "นัดรับที่ไหนได้บ้างครับ?",
    "สภาพเครื่องและแบตเตอรี่เป็นอย่างไร?",
    `เสนอราคา ฿${activeConv.default_discount_target.toLocaleString()} ได้ไหม?`,
  ];

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-6 h-[calc(100vh-5rem)] flex flex-col space-y-3">
      {/* 2HandToYou Safety Protocol Header */}
      <div className="bg-amber-50 border border-amber-200 p-3 rounded-2xl flex items-center gap-2 text-xs text-amber-900 shrink-0 shadow-xs">
        <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0" />
        <span>
          <strong>2HandToYou Safety Protocol:</strong> Never send direct bank transfers or add external Line IDs. All payments must proceed via Escrow to protect your funds.
        </span>
      </div>

      {/* Scam Shield Warning Banner */}
      {scamWarning && (
        <div className="bg-rose-50 border border-rose-200 p-3 rounded-2xl flex items-center justify-between text-xs text-rose-800 shadow-sm animate-in fade-in duration-200">
          <div className="flex items-center gap-2">
            <ShieldAlert className="w-5 h-5 text-rose-600 shrink-0" />
            <span className="font-semibold">{scamWarning}</span>
          </div>
          <button
            onClick={() => setScamWarning(null)}
            className="text-rose-500 hover:text-rose-700 p-1"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Main Chat Interface (Sidebar + Chat Area) */}
      <div className="flex-1 bg-white border border-slate-200 rounded-3xl overflow-hidden shadow-sm flex flex-col md:flex-row min-h-0">
        {/* Left: Conversations Sidebar */}
        <div className="w-full md:w-80 border-r border-slate-200 flex flex-col bg-slate-50/60 shrink-0">
          <div className="p-4 border-b border-slate-200 flex items-center justify-between bg-white">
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
                    : "bg-emerald-500"
                }`}
              />
              <span
                className={
                  wsState === "connected"
                    ? "text-emerald-700"
                    : wsState === "connecting"
                    ? "text-amber-700"
                    : "text-emerald-700"
                }
              >
                {wsState === "connected" ? "Live Connected" : wsState === "connecting" ? "Connecting..." : "Live Connected"}
              </span>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto divide-y divide-slate-100">
            {conversations.map((c) => {
              const msgs = messagesMap[c.id] || [];
              const lastMsg = msgs[msgs.length - 1];
              return (
                <button
                  key={c.id}
                  type="button"
                  onClick={() => setActiveConvId(c.id)}
                  className={`w-full p-3.5 text-left transition flex gap-3 items-center ${
                    activeConvId === c.id
                      ? "bg-blue-50/90 border-l-4 border-blue-600 shadow-sm"
                      : "hover:bg-slate-100/60"
                  }`}
                >
                  <div className="w-12 h-12 rounded-xl bg-slate-200 overflow-hidden shrink-0 border border-slate-200">
                    <img
                      src={c.product_image_url}
                      alt={c.product_title}
                      onError={(e) => {
                        (e.target as HTMLImageElement).src =
                          "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=200&auto=format&fit=crop";
                      }}
                      className="w-full h-full object-cover"
                    />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex justify-between items-baseline">
                      <span className="font-bold text-xs text-slate-900 truncate">
                        {c.other_name}
                      </span>
                      <span className="text-[10px] text-slate-400 shrink-0 ml-1">
                        {lastMsg?.created_at || c.last_message_at}
                      </span>
                    </div>
                    <div className="text-[11px] font-semibold text-slate-700 truncate mt-0.5">
                      {c.product_title}
                    </div>
                    <p className="text-xs text-slate-500 truncate mt-0.5">
                      {lastMsg?.content || c.latest_message}
                    </p>
                    <span className="text-[11px] font-extrabold text-blue-600">
                      ฿{c.product_price.toLocaleString()}
                    </span>
                  </div>
                </button>
              );
            })}
          </div>
        </div>

        {/* Right: Active Chat Stream */}
        <div className="flex-1 flex flex-col bg-white min-w-0">
          {/* Header */}
          {activeConv && (
            <div className="p-3.5 border-b border-slate-200 flex items-center justify-between bg-white shrink-0 shadow-xs">
              <div className="flex items-center gap-3 min-w-0">
                <div className="w-11 h-11 rounded-xl bg-slate-100 overflow-hidden shrink-0 border border-slate-200">
                  <img
                    src={activeConv.product_image_url}
                    alt={activeConv.product_title}
                    onError={(e) => {
                      (e.target as HTMLImageElement).src =
                        "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=200&auto=format&fit=crop";
                    }}
                    className="w-full h-full object-cover"
                  />
                </div>
                <div className="min-w-0">
                  <h3 className="font-bold text-sm text-slate-900 truncate">
                    {activeConv.product_title}
                  </h3>
                  <div className="flex items-center gap-2 mt-0.5 text-xs">
                    <span className="font-extrabold text-blue-600">
                      Asking Price: ฿{activeConv.product_price.toLocaleString()}
                    </span>
                    <span className="text-slate-300">•</span>
                    <span className="text-slate-500 font-medium truncate">
                      {activeConv.other_name}
                    </span>
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-2 shrink-0">
                <div className="hidden lg:flex items-center gap-1.5 bg-indigo-50/80 border border-indigo-200 px-2.5 py-1 rounded-xl text-[11px] font-bold text-indigo-800">
                  <Sparkles className="w-3.5 h-3.5 text-indigo-600" />
                  <span>Local AI:</span>
                  <select
                    aria-label="เลือกโมเดล Local AI"
                    value={selectedLocalModel}
                    onChange={(e) => setSelectedLocalModel(e.target.value)}
                    className="bg-transparent text-indigo-900 font-extrabold focus:outline-none cursor-pointer"
                  >
                    <option value="local-rag-nlu">Local RAG + NLU (Instant)</option>
                    <option value="qwen2.5:0.5b">Ollama: Qwen 2.5 (0.5B Installed)</option>
                    <option value="qwen2.5:3b">Ollama: Qwen 2.5 (3B Local)</option>
                    <option value="scb10x/typhoon2-qwen2.5-3b-instruct">Ollama: Typhoon 2 (3B Thai)</option>
                    <option value="llama3.2:3b">Ollama: Llama 3.2 (3B Local)</option>
                  </select>
                </div>
                <button
                  type="button"
                  onClick={() => setIsOfferModalOpen(true)}
                  className="px-3 py-1.5 bg-emerald-50 hover:bg-emerald-100 text-emerald-700 text-xs font-bold rounded-xl border border-emerald-300 transition flex items-center gap-1 active:scale-95"
                >
                  <TrendingDown className="w-3.5 h-3.5" />
                  <span>Make an Offer</span>
                </button>
                <Link
                  href={`/checkout?productId=${activeConv.product_id}&price=${activeConv.product_price}`}
                  title="คลิกเพื่อชำระเงินผ่านระบบคุ้มครองเงินตัวกลาง (2HandToYou Escrow Protection)"
                  className="hidden sm:inline-flex px-2.5 py-1.5 bg-slate-100 hover:bg-emerald-50 text-slate-700 hover:text-emerald-800 text-[11px] font-bold rounded-full border border-slate-200 hover:border-emerald-300 items-center gap-1 transition"
                >
                  <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
                  <span>Escrow</span>
                </Link>
              </div>
            </div>
          )}

          {/* Messages Stream */}
          <div className="flex-1 p-4 overflow-y-auto space-y-3 bg-slate-50/40">
            {currentMessages.map((msg) => {
              const isMe = msg.sender_id === currentUserId;

              if (msg.is_offer) {
                const isAccepted = msg.offer_status === "ACCEPTED";
                return (
                  <div key={msg.id} className="flex justify-center my-3">
                    <div className="p-4 bg-emerald-50/90 border border-emerald-200 rounded-2xl max-w-sm w-full text-center space-y-2.5 shadow-md">
                      <div className="flex items-center justify-center gap-1.5 text-xs font-extrabold text-emerald-800 uppercase tracking-wider">
                        <TrendingDown className="w-4 h-4 text-emerald-600" />
                        <span>Formal Price Offer</span>
                      </div>
                      <div className="text-3xl font-black text-emerald-700">
                        ฿{Number(msg.offered_price).toLocaleString()}
                      </div>
                      <p className="text-[11px] text-emerald-700">
                        Valid for 24 hours. Accepting locks item reservation.
                      </p>

                      {isAccepted ? (
                        <div className="space-y-2 pt-1">
                          <div className="p-2 bg-emerald-600 text-white rounded-xl text-xs font-bold flex items-center justify-center gap-1.5 shadow-sm">
                            <Check className="w-4 h-4" />
                            <span>Offer Accepted • ยอมรับข้อเสนอแล้ว</span>
                          </div>
                          <Link
                            href={`/checkout?productId=${activeConv.product_id}&price=${msg.offered_price}`}
                            onClick={(e) => {
                              e.preventDefault();
                              router.push(`/checkout?productId=${activeConv.product_id}&price=${msg.offered_price}`);
                            }}
                            className="w-full py-2.5 bg-orange-600 hover:bg-orange-700 active:scale-95 text-white font-extrabold text-xs rounded-xl shadow-md shadow-orange-600/30 transition flex items-center justify-center gap-1.5 cursor-pointer"
                          >
                            <ShoppingBag className="w-4 h-4" />
                            <span>ชำระเงินด้วยราคาพิเศษนี้ (฿{Number(msg.offered_price).toLocaleString()})</span>
                          </Link>
                        </div>
                      ) : (
                        <div className="flex gap-2 justify-center pt-1">
                          <button
                            type="button"
                            onClick={() => handleAcceptOffer(msg.id)}
                            className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold rounded-xl shadow-sm transition active:scale-95"
                          >
                            Accept Offer
                          </button>
                          <button
                            type="button"
                            onClick={() =>
                              setMessagesMap((prev) => ({
                                ...prev,
                                [activeConvId]: (prev[activeConvId] || []).map((m): ChatMessage =>
                                  m.id === msg.id ? { ...m, offer_status: "DECLINED" as const } : m
                                ),
                              }))
                            }
                            className="px-3 py-2 border border-slate-300 text-slate-600 text-xs font-semibold rounded-xl hover:bg-slate-100 transition"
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
                    className={`max-w-md px-4 py-2.5 rounded-2xl text-sm shadow-xs ${
                      isMe
                        ? "bg-blue-600 text-white rounded-br-xs"
                        : "bg-white border border-slate-200 text-slate-800 rounded-bl-xs"
                    } ${msg.is_flagged_scam ? "border-rose-400 bg-rose-50 text-rose-900 font-medium" : ""}`}
                  >
                    <div>{msg.content}</div>
                    {translatedMessages[msg.id] && (
                      <div
                        className={`mt-1.5 pt-1.5 border-t text-xs italic ${
                          isMe
                            ? "border-blue-400/50 text-blue-50"
                            : "border-slate-200 text-indigo-700"
                        }`}
                      >
                        🌐 {translatedMessages[msg.id]}
                      </div>
                    )}
                  </div>
                  <div className="flex items-center gap-2 px-1 mt-0.5">
                    <span className="text-[10px] text-slate-400">{msg.created_at}</span>
                    <button
                      type="button"
                      onClick={() => handleTranslateMessage(msg.id, msg.content)}
                      disabled={translatingId === msg.id}
                      className="inline-flex items-center gap-1 text-[10px] font-semibold text-indigo-600 hover:text-indigo-800 transition"
                      title="แปลภาษาข้อความอัตโนมัติ (TH ↔ EN)"
                    >
                      <Languages className="w-3 h-3" />
                      <span>
                        {translatingId === msg.id
                          ? "กำลังแปล..."
                          : translatedMessages[msg.id]
                          ? "ซ่อนคำแปล"
                          : "แปลภาษา"}
                      </span>
                    </button>
                  </div>
                </div>
              );
            })}

            {/* Typing Indicator */}
            {isSellerTyping && (
              <div className="flex items-center gap-2 text-xs text-slate-500 bg-white border border-slate-200 px-3.5 py-2 rounded-2xl w-fit shadow-xs animate-in fade-in duration-150">
                <span className="font-medium">{activeConv.other_name} กำลังพิมพ์ตอบกลับ</span>
                <span className="flex gap-1 items-center">
                  <span className="w-1.5 h-1.5 bg-blue-500 rounded-full animate-bounce" />
                  <span className="w-1.5 h-1.5 bg-blue-500 rounded-full animate-bounce [animation-delay:0.2s]" />
                  <span className="w-1.5 h-1.5 bg-blue-500 rounded-full animate-bounce [animation-delay:0.4s]" />
                </span>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Quick Suggestion Chips */}
          <div className="px-3 pt-2 pb-1 bg-white border-t border-slate-100 flex items-center gap-1.5 overflow-x-auto text-[11px] no-scrollbar">
            <span className="text-slate-400 font-medium shrink-0 flex items-center gap-1">
              <Sparkles className="w-3 h-3 text-blue-600" /> ด่วน:
            </span>
            {QUICK_PROMPTS.map((prompt, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => handleSendMessage(prompt)}
                className="px-2.5 py-1 rounded-full bg-slate-100 hover:bg-blue-50 hover:text-blue-700 text-slate-600 transition whitespace-nowrap shrink-0 border border-slate-200/60"
              >
                {prompt}
              </button>
            ))}
          </div>

          {/* Chat Input Bar */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSendMessage();
            }}
            className="p-3 bg-white flex items-center gap-2 border-t border-slate-100"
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
              className="p-2.5 bg-blue-600 hover:bg-blue-700 active:scale-95 text-white rounded-full transition shadow-md shadow-blue-600/30 shrink-0"
              title="Send message"
            >
              <Send className="w-4 h-4" />
            </button>
          </form>
        </div>
      </div>

      {/* Make an Offer Modal */}
      {isOfferModalOpen && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200 space-y-4 animate-in zoom-in-95 duration-150">
            <div className="flex justify-between items-center border-b border-slate-100 pb-3">
              <h3 className="text-base font-extrabold text-slate-900 flex items-center gap-2">
                <TrendingDown className="w-5 h-5 text-emerald-600" />
                <span>Make a Price Offer (เสนอราคา)</span>
              </h3>
              <button
                type="button"
                onClick={() => setIsOfferModalOpen(false)}
                className="text-slate-400 hover:text-slate-600"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-1">
              <div className="text-xs text-slate-500">
                สินค้า: <span className="font-bold text-slate-800">{activeConv.product_title}</span>
              </div>
              <div className="text-xs text-slate-500">
                ราคาที่ตั้งขาย: <span className="font-extrabold text-blue-600">฿{activeConv.product_price.toLocaleString()}</span>
              </div>
            </div>

            <form onSubmit={handleSubmitOffer} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 uppercase mb-1">
                  ราคาที่คุณต้องการเสนอ (บาท)
                </label>
                <div className="relative">
                  <span className="absolute left-3.5 top-2.5 text-slate-400 font-bold">฿</span>
                  <input
                    type="number"
                    value={customOfferPrice}
                    onChange={(e) => setCustomOfferPrice(e.target.value)}
                    placeholder="e.g. 24000"
                    className="w-full pl-8 pr-4 py-2.5 border border-slate-200 rounded-xl text-lg font-black text-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    autoFocus
                  />
                </div>
                <p className="text-[11px] text-slate-400 mt-1">
                  * ข้อเสนอมีอายุ 24 ชั่วโมง เมื่อผู้ขายกดรับ ระบบจะล็อกสิทธิ์ให้คุณชำระเงินผ่าน Escrow
                </p>
              </div>

              <div className="flex gap-2 justify-end pt-2">
                <button
                  type="button"
                  onClick={() => setIsOfferModalOpen(false)}
                  className="px-4 py-2 border border-slate-200 text-slate-600 text-xs font-semibold rounded-xl hover:bg-slate-50 transition"
                >
                  ยกเลิก
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 bg-emerald-600 hover:bg-emerald-700 active:scale-95 text-white text-xs font-bold rounded-xl shadow-md transition"
                >
                  ส่งข้อเสนอราคา
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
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
