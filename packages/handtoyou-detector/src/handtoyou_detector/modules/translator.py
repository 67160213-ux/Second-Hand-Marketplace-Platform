"""Feature 6: Multi-Language Commerce Translation Module.

Implements IPO Specification #6:
- Input: Buyer-seller chat messages, localized product descriptions
- Process: Domain-adapted offline lexical translation (Thai <-> English) tailored for commerce
- Output: Translated text preserving transaction clarity and safety terms
"""

import re
from typing import Dict
from handtoyou_detector.core.models import TranslationInput, TranslationResult


class MarketplaceTranslator:
    """Offline domain-adapted translator for second-hand commerce."""

    DICTIONARY_TH_EN: Dict[str, str] = {
        "สภาพเหมือนใหม่": "Like New Condition",
        "ของใหม่ มือหนึ่ง": "Brand New (Unopened)",
        "ของใหม่": "Brand New",
        "มือสอง": "Second-hand / Pre-owned",
        "สภาพดี": "Good Condition",
        "สภาพพอใช้": "Fair Condition",
        "สำหรับทำอะไหล่": "For Parts / Repair",
        "ประกันศูนย์": "Official Center Warranty",
        "มีประกัน": "Under Warranty",
        "อุปกรณ์ครบกล่อง": "Complete with Original Box",
        "ใช้งานปกติ": "Fully Functional",
        "นัดรับได้": "Local Pickup Available",
        "พร้อมส่ง": "Ready to Ship Immediately",
        "ลดได้ไหม": "Is the price negotiable?",
        "ส่งฟรี": "Free Shipping",
        "โอนเงินผ่านระบบ": "Pay securely via in-app Escrow",
        "แบตเตอรี่": "Battery",
        "ความจุ": "Storage Capacity",
        "สี": "Color",
    }

    DICTIONARY_EN_TH: Dict[str, str] = {
        "like new": "สภาพเหมือนใหม่",
        "brand new": "ของใหม่ มือหนึ่ง",
        "good condition": "สภาพดี",
        "fair condition": "สภาพพอใช้",
        "for parts": "สำหรับทำอะไหล่",
        "warranty": "มีประกัน",
        "complete box": "อุปกรณ์ครบกล่อง",
        "fully functional": "ใช้งานได้ปกติ 100%",
        "ready to ship": "พร้อมส่งทันที",
        "local pickup": "นัดรับสินค้าได้",
        "free shipping": "ส่งฟรี",
        "storage": "ความจุ",
        "battery": "แบตเตอรี่",
        "negotiable": "ต่อรองราคาได้",
    }

    def translate(self, input_data: TranslationInput) -> TranslationResult:
        """Translate text bidirectionally between Thai and English."""
        text = input_data.text
        target = input_data.target_lang.lower()

        if target.startswith("en"):
            # Thai to English translation
            translated = text
            for th_phrase, en_phrase in self.DICTIONARY_TH_EN.items():
                translated = translated.replace(th_phrase, en_phrase)
            source = "th"
            target_out = "en"
        else:
            # English to Thai translation
            translated = text
            for en_phrase, th_phrase in self.DICTIONARY_EN_TH.items():
                pattern = re.compile(re.escape(en_phrase), re.IGNORECASE)
                translated = pattern.sub(th_phrase, translated)
            source = "en"
            target_out = "th"

        return TranslationResult(
            original_text=text,
            translated_text=translated,
            source_lang=source,
            target_lang=target_out,
            confidence=0.92,
        )

