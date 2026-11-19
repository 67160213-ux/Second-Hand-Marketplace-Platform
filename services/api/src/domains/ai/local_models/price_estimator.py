# -*- coding: utf-8 -*-
"""
price_estimator.py
-------------------------------------------------------------------
โมดูลประเมินราคาตลาดกลางและคำนวณส่วนเบี่ยงเบนราคา (Price Deviation)
สำหรับตรวจจับความผิดปกติของราคาสินค้ามือสอง
-------------------------------------------------------------------
"""

import os
import joblib
import numpy as np
from typing import Dict, Any, Optional
import re

from pathlib import Path
BASE_DIR = str(Path(__file__).resolve().parents[4])
MODEL_DIR = os.path.join(BASE_DIR, "models")
VEC_PATH = os.path.join(MODEL_DIR, "kaidee_price_vectorizer.joblib")
REG_PATH = os.path.join(MODEL_DIR, "kaidee_price_regressor.joblib")

_PRICE_VEC = None
_PRICE_REG = None

def _load_price_models():
    global _PRICE_VEC, _PRICE_REG
    if _PRICE_VEC is None or _PRICE_REG is None:
        if os.path.exists(VEC_PATH) and os.path.exists(REG_PATH):
            _PRICE_VEC = joblib.load(VEC_PATH)
            _PRICE_REG = joblib.load(REG_PATH)
        else:
            return False
    return True

def extract_and_inject_features(text: str) -> str:
    """ดักจับคำสำคัญในชื่อสินค้า แล้วแปลงเป็นรหัส Token เพื่อให้ AI ให้น้ำหนักมากขึ้น"""
    if not isinstance(text, str):
        return ""
    
    text_lower = text.lower()
    injections = []
    
    if re.search(r'\b(apple|iphone|ipad|macbook|mac)\b', text_lower) or "ไอโฟน" in text_lower or "ไอแพด" in text_lower:
        injections.append("BRAND_APPLE")
    elif re.search(r'\b(samsung|galaxy)\b', text_lower) or "ซัมซุง" in text_lower:
        injections.append("BRAND_SAMSUNG")
    elif "sony" in text_lower or "playstation" in text_lower or "ps4" in text_lower or "ps5" in text_lower:
        injections.append("BRAND_SONY")
    elif "honda" in text_lower or "ฮอนด้า" in text_lower:
        injections.append("BRAND_HONDA")
    elif "toyota" in text_lower or "โตโยต้า" in text_lower:
        injections.append("BRAND_TOYOTA")
        
    storage_match = re.search(r'\b(64|128|256|512)\s*(gb)\b', text_lower)
    if storage_match:
        injections.append(f"CAPACITY_{storage_match.group(1)}GB")
    elif "1tb" in text_lower:
        injections.append("CAPACITY_1TB")
        
    if re.search(r'(นางฟ้า|ไร้รอย|99%|สวยกริ๊บ|มือหนึ่ง|ของใหม่|แกะกล่อง|ใหม่เอี่ยม)', text_lower):
        injections.append("COND_EXCELLENT")
    elif re.search(r'(ซาก|อะไหล่|พัง|เปิดไม่ติด|ตำหนิ|แตก)', text_lower):
        injections.append("COND_BROKEN")
        
    year_match = re.search(r'(ปี\s*20\d{2}|ปี\s*1\d|ปี\s*2\d)', text_lower)
    if year_match:
        injections.append(f"YEAR_{year_match.group(1).replace(' ', '')}")

    if injections:
        return text + " " + " ".join(injections)
    return text

# =========================================================================
# 📊 Catalog Baseline & IQR System สำหรับสินค้ายอดนิยมและหมวดหมู่ทั่วไป
# =========================================================================

# ตารางราคาสินค้ายอดนิยม (Median และช่วงราคาปกติ Min Safe - Max Safe)
PRICE_CATALOG = [
    # --- Smartphones: Apple iPhone ---
    {"patterns": [r"iphone\s*15\s*pro\s*max", r"ไอโฟน\s*15\s*pro\s*max"], "median": 38000.0, "min_safe": 26000.0, "max_safe": 52000.0},
    {"patterns": [r"iphone\s*15\s*pro\b", r"ไอโฟน\s*15\s*pro\b"], "median": 32000.0, "min_safe": 22000.0, "max_safe": 45000.0},
    {"patterns": [r"iphone\s*15\b", r"ไอโฟน\s*15\b"], "median": 24000.0, "min_safe": 16000.0, "max_safe": 34000.0},
    {"patterns": [r"iphone\s*14\s*pro\s*max", r"ไอโฟน\s*14\s*pro\s*max"], "median": 27000.0, "min_safe": 18000.0, "max_safe": 38000.0},
    {"patterns": [r"iphone\s*14\b", r"ไอโฟน\s*14\b"], "median": 18000.0, "min_safe": 12000.0, "max_safe": 26000.0},
    {"patterns": [r"iphone\s*13\s*pro\s*max", r"ไอโฟน\s*13\s*pro\s*max"], "median": 20000.0, "min_safe": 14000.0, "max_safe": 29000.0},
    {"patterns": [r"iphone\s*13\b", r"ไอโฟน\s*13\b"], "median": 14000.0, "min_safe": 9500.0, "max_safe": 21000.0},
    {"patterns": [r"iphone\s*12\b", r"ไอโฟน\s*12\b"], "median": 10000.0, "min_safe": 6500.0, "max_safe": 16000.0},
    {"patterns": [r"iphone\s*11\b", r"ไอโฟน\s*11\b"], "median": 7500.0, "min_safe": 4500.0, "max_safe": 12000.0},

    # --- Tablets & Laptops: Apple iPad / MacBook ---
    {"patterns": [r"ipad\s*pro", r"ไอแพด\s*โปร"], "median": 25000.0, "min_safe": 15000.0, "max_safe": 45000.0},
    {"patterns": [r"ipad\s*air", r"ไอแพด\s*แอร์"], "median": 15000.0, "min_safe": 9000.0, "max_safe": 24000.0},
    {"patterns": [r"ipad\b", r"ไอแพด\b"], "median": 8000.0, "min_safe": 4500.0, "max_safe": 16000.0},
    {"patterns": [r"macbook\s*pro", r"แมคบุ๊ค\s*โปร"], "median": 35000.0, "min_safe": 18000.0, "max_safe": 75000.0},
    {"patterns": [r"macbook\s*air", r"แมคบุ๊ค\s*แอร์"], "median": 22000.0, "min_safe": 12000.0, "max_safe": 38000.0},

    # --- Smartphones: Samsung ---
    {"patterns": [r"s24\s*ultra", r"galaxy\s*s24\s*ultra"], "median": 35000.0, "min_safe": 24000.0, "max_safe": 48000.0},
    {"patterns": [r"s23\s*ultra", r"galaxy\s*s23\s*ultra"], "median": 26000.0, "min_safe": 17000.0, "max_safe": 36000.0},
    {"patterns": [r"galaxy\s*s\d+", r"samsung\s*galaxy\s*s"], "median": 14000.0, "min_safe": 6000.0, "max_safe": 28000.0},
    {"patterns": [r"z\s*fold", r"galaxy\s*z\s*fold"], "median": 28000.0, "min_safe": 16000.0, "max_safe": 50000.0},
    {"patterns": [r"z\s*flip", r"galaxy\s*z\s*flip"], "median": 16000.0, "min_safe": 9000.0, "max_safe": 28000.0},

    # --- Gaming Consoles ---
    {"patterns": [r"playstation\s*5", r"\bps5\b", r"เพลย์\s*5"], "median": 13500.0, "min_safe": 9500.0, "max_safe": 19000.0},
    {"patterns": [r"playstation\s*4", r"\bps4\b", r"เพลย์\s*4"], "median": 5500.0, "min_safe": 3500.0, "max_safe": 8500.0},
    {"patterns": [r"nintendo\s*switch", r"นินเทนโด\s*สวิตช์"], "median": 6500.0, "min_safe": 4000.0, "max_safe": 10000.0},

    # --- Vehicles: Cars & Motorcycles ---
    {"patterns": [r"honda\s*civic", r"ฮอนด้า\s*ซีวิค"], "median": 600000.0, "min_safe": 250000.0, "max_safe": 1200000.0},
    {"patterns": [r"honda\s*city", r"ฮอนด้า\s*ซิตี้"], "median": 350000.0, "min_safe": 180000.0, "max_safe": 650000.0},
    {"patterns": [r"toyota\s*revo", r"โตโยต้า\s*รีโว่", r"revo\b"], "median": 450000.0, "min_safe": 250000.0, "max_safe": 850000.0},
    {"patterns": [r"toyota\s*vios", r"โตโยต้า\s*วีออส"], "median": 240000.0, "min_safe": 120000.0, "max_safe": 450000.0},
    {"patterns": [r"toyota\s*fortuner", r"โตโยต้า\s*ฟอร์จูนเนอร์"], "median": 750000.0, "min_safe": 400000.0, "max_safe": 1400000.0},
    {"patterns": [r"vespa", r"เวสป้า"], "median": 65000.0, "min_safe": 35000.0, "max_safe": 140000.0},
    {"patterns": [r"yamaha\s*(xmax|nmax)", r"honda\s*(forza|pcx)"], "median": 85000.0, "min_safe": 45000.0, "max_safe": 160000.0},

    # --- Luxury Goods & Commodities ---
    {"patterns": [r"rolex", r"โรเล็กซ์"], "median": 350000.0, "min_safe": 150000.0, "max_safe": 950000.0},
    {"patterns": [r"chanel", r"ชาแนล", r"ชาเนล"], "median": 180000.0, "min_safe": 60000.0, "max_safe": 450000.0},
    {"patterns": [r"hermes", r"แอร์เมส"], "median": 250000.0, "min_safe": 80000.0, "max_safe": 700000.0},
    {"patterns": [r"ทองคำแท่ง", r"ทองคำแท้", r"ทองแท้", r"ทองคำ"], "median": 42000.0, "min_safe": 30000.0, "max_safe": 65000.0},

    # --- Home Appliances & Daily Essentials ---
    {"patterns": [r"แอร์\b", r"เครื่องปรับอากาศ", r"inverter.*btu"], "median": 8500.0, "min_safe": 3500.0, "max_safe": 26000.0},
    {"patterns": [r"smart\s*tv", r"ทีวี.*นิ้ว"], "median": 6500.0, "min_safe": 2500.0, "max_safe": 25000.0},
    {"patterns": [r"หมวกกันน็อค", r"helmet"], "median": 850.0, "min_safe": 250.0, "max_safe": 3500.0},
    {"patterns": [r"จานเซรามิก", r"จานชาม", r"เซรามิกญี่ปุ่น"], "median": 150.0, "min_safe": 40.0, "max_safe": 800.0},
    {"patterns": [r"โต๊ะพับ", r"โต๊ะญี่ปุ่น"], "median": 350.0, "min_safe": 120.0, "max_safe": 1500.0},
    {"patterns": [r"มีดทำครัว", r"มีดหั่นผัก", r"มีดทำอาหาร"], "median": 350.0, "min_safe": 80.0, "max_safe": 1500.0},
    {"patterns": [r"มีดโกนหนวด", r"มีดโกน"], "median": 450.0, "min_safe": 100.0, "max_safe": 2000.0},
    {"patterns": [r"ขวานเดินป่า", r"ขวาน"], "median": 450.0, "min_safe": 150.0, "max_safe": 1500.0},
    {"patterns": [r"นิยาย", r"หนังสือมือสอง", r"การ์ตูน"], "median": 100.0, "min_safe": 30.0, "max_safe": 600.0},
    {"patterns": [r"ครีมทาผิว", r"โลชั่น"], "median": 250.0, "min_safe": 60.0, "max_safe": 1200.0},
    {"patterns": [r"น้ำยาล้างห้องน้ำ"], "median": 70.0, "min_safe": 25.0, "max_safe": 250.0},
    {"patterns": [r"ที่ดิน", r"บ้านเดี่ยว", r"คอนโด", r"ตึกแถว", r"ไร่\b"], "median": 2000000.0, "min_safe": 100000.0, "max_safe": 50000000.0},
    {"patterns": [r"พาราเซตามอล", r"พารา\b", r"ยาแก้ปวด"], "median": 30.0, "min_safe": 10.0, "max_safe": 150.0},
    {"patterns": [r"ไม้ขีดไฟ"], "median": 25.0, "min_safe": 10.0, "max_safe": 100.0},
    {"patterns": [r"รถบังคับ", r"รถของเล่น"], "median": 350.0, "min_safe": 80.0, "max_safe": 2500.0},
]

# ตารางราคา Median และ IQR พื้นฐานแยกตามหมวดหมู่ (เมื่อไม่พบใน Catalog)
CATEGORY_MEDIANS = {
    "โทรศัพท์มือถือ": {"median": 7500.0, "iqr_low": 2500.0, "iqr_high": 25000.0},
    "มือถือ": {"median": 7500.0, "iqr_low": 2500.0, "iqr_high": 25000.0},
    "คอมพิวเตอร์": {"median": 12000.0, "iqr_low": 4000.0, "iqr_high": 40000.0},
    "โน๊ตบุ๊ค": {"median": 14000.0, "iqr_low": 5000.0, "iqr_high": 45000.0},
    "รถยนต์": {"median": 350000.0, "iqr_low": 150000.0, "iqr_high": 850000.0},
    "รถยนต์มือสอง": {"median": 350000.0, "iqr_low": 150000.0, "iqr_high": 850000.0},
    "อสังหาริมทรัพย์": {"median": 1500000.0, "iqr_low": 300000.0, "iqr_high": 10000000.0},
    "สุขภาพ": {"median": 150.0, "iqr_low": 20.0, "iqr_high": 1200.0},
    "มอเตอร์ไซค์": {"median": 32000.0, "iqr_low": 15000.0, "iqr_high": 75000.0},
    "เครื่องประดับ": {"median": 4500.0, "iqr_low": 800.0, "iqr_high": 25000.0},
    "เสื้อผ้า": {"median": 200.0, "iqr_low": 60.0, "iqr_high": 850.0},
    "เสื้อผ้าแฟชั่น": {"median": 200.0, "iqr_low": 60.0, "iqr_high": 850.0},
    "รองเท้า": {"median": 600.0, "iqr_low": 200.0, "iqr_high": 2500.0},
    "กระเป๋า": {"median": 500.0, "iqr_low": 150.0, "iqr_high": 3000.0},
    "เฟอร์นิเจอร์": {"median": 1200.0, "iqr_low": 350.0, "iqr_high": 6000.0},
    "ของใช้ในบ้าน": {"median": 300.0, "iqr_low": 80.0, "iqr_high": 1500.0},
    "ของเล่น": {"median": 250.0, "iqr_low": 80.0, "iqr_high": 1200.0},
    "หนังสือ": {"median": 100.0, "iqr_low": 40.0, "iqr_high": 350.0},
    "เครื่องเขียน": {"median": 80.0, "iqr_low": 20.0, "iqr_high": 300.0},
    "กีฬา": {"median": 500.0, "iqr_low": 150.0, "iqr_high": 2200.0},
    "ของสะสม": {"median": 800.0, "iqr_low": 150.0, "iqr_high": 5000.0},
    "ทั่วไป": {"median": 400.0, "iqr_low": 100.0, "iqr_high": 2000.0},
}

def find_catalog_match(title: str) -> Optional[Dict[str, Any]]:
    """ค้นหาข้อมูลราคาจาก Catalog Baseline"""
    if not title:
        return None
    t_lower = title.lower()
    for item in PRICE_CATALOG:
        for pat in item["patterns"]:
            if re.search(pat, t_lower):
                return item
    return None

def estimate_market_price(title: str, category: Optional[str] = None) -> float:
    """
    ประเมินราคาตลาดกลางจาก Catalog Baseline + ML Regressor + Category IQR Fallback
    """
    if not title:
        return 0.0

    # 1. ลองจับจาก Catalog Baseline สำหรับสินค้าเฉพาะรุ่น/แบรนด์ดัง
    cat_match = find_catalog_match(title)
    if cat_match:
        return cat_match["median"]

    # 2. ทำนายด้วยโมเดล ML (Ridge Regression)
    ml_pred = 0.0
    if _load_price_models():
        query = f"{category or ''} {title}".strip()
        injected_query = extract_and_inject_features(query)
        try:
            vec = _PRICE_VEC.transform([injected_query])
            log_pred = _PRICE_REG.predict(vec)[0]
            ml_pred = float(np.expm1(log_pred))
        except Exception as e:
            ml_pred = 0.0

    # 3. ใช้ Category Medians เป็นตัวปรับเทียบ (Sanity Bound Calibration)
    cat_info = None
    if category:
        for c_key, c_val in CATEGORY_MEDIANS.items():
            if c_key in category:
                cat_info = c_val
                break

    if ml_pred > 10.0:
        if cat_info:
            # จำกัดค่า ML ไม่ให้เพี้ยนหลุดจาก IQR ของหมวดหมู่เกิน 3 เท่า
            lower_bound = max(10.0, cat_info["iqr_low"] * 0.3)
            upper_bound = cat_info["iqr_high"] * 3.5
            calibrated_price = min(max(ml_pred, lower_bound), upper_bound)
            return round(calibrated_price, 2)
        return round(ml_pred, 2)

    # 4. Fallback สุดท้ายถ้าไม่มีทั้ง Catalog และ ML
    if cat_info:
        return cat_info["median"]

    return 500.0

def evaluate_price_deviation(
    user_price: float,
    title: str,
    category: Optional[str] = None
) -> Dict[str, Any]:
    """
    คำนวณ % ความแตกต่างระหว่างราคาที่ผู้ขายตั้ง vs ราคาตลาดกลาง
    ตามหลัก Business Logic 3-Tier:
    - ปกติ: NORMAL_PRICE (🟢 LOW -> APPROVED)
    - ผิดปกติ: ABNORMALLY_LOW / ABNORMALLY_HIGH (🟡 MEDIUM -> PENDING_REVIEW ส่งให้เจ้าหน้าที่ตรวจสอบ ไม่แบนทันที)
    """
    if user_price is None or user_price < 0:
        return {
            "has_price": False,
            "user_price": user_price,
            "estimated_market_price": None,
            "price_deviation_pct": 0.0,
            "price_status": "NO_PRICE",
            "price_risk": "LOW",
            "message": "ไม่มีการระบุราคาที่ถูกต้อง"
        }

    # กรณีตั้งราคา 0 หรือ 1-10 บาทเพื่อหลบเลี่ยง
    if user_price <= 0.0:
        return {
            "has_price": True,
            "user_price": 0.0,
            "estimated_market_price": estimate_market_price(title, category),
            "price_deviation_pct": -100.0,
            "price_status": "SIGNIFICANTLY_LOW",
            "price_risk": "MEDIUM",
            "message": "ราคาตั้งขายเป็น 0 บาท (อาจเป็นการหลอกลวงหรือซ่อนราคาจริงเพื่อทักแชท)"
        }

    market_price = estimate_market_price(title, category)
    cat_match = find_catalog_match(title)
    
    # คำนวณ % เบี่ยงเบน
    deviation_pct = round(((user_price - market_price) / max(market_price, 1.0)) * 100, 2)

    # กฎประเมินความเสี่ยงตามหลัก Catalog หรือช่วงปกติ
    price_risk = "LOW"
    price_status = "NORMAL_PRICE"
    message = ""

    # ตรวจสอบว่าสินค้ามีช่วง Min-Max ที่กำหนดไว้ชัดเจนหรือไม่
    if cat_match:
        min_safe = cat_match["min_safe"]
        max_safe = cat_match["max_safe"]
        if user_price < min_safe:
            # ราคาต่ำกว่าช่วงปลอดภัย
            pct_below = round(((min_safe - user_price) / min_safe) * 100, 1)
            price_risk = "MEDIUM"
            price_status = "ABNORMALLY_LOW"
            message = f"ราคาตั้งขาย (฿{user_price:,.2f}) ต่ำกว่าราคาตลาดกลางขั้นต่ำ (฿{min_safe:,.2f}) ถึง {pct_below}% (ควรตรวจสอบสภาพสินค้าหรือของปลอม)"
        elif user_price > max_safe:
            # ราคาสูงกว่าช่วงปลอดภัย
            pct_above = round(((user_price - max_safe) / max_safe) * 100, 1)
            price_risk = "MEDIUM"
            price_status = "ABNORMALLY_HIGH"
            message = f"ราคาตั้งขาย (฿{user_price:,.2f}) สูงกว่าราคาตลาดกลางสูงสุด (฿{max_safe:,.2f}) ถึง {pct_above}% (ราคาสูงผิดปกติ)"
        else:
            price_risk = "LOW"
            price_status = "NORMAL_PRICE"
            message = f"ราคาตั้งขาย (฿{user_price:,.2f}) อยู่ในช่วงราคาปกติของตลาด (฿{min_safe:,.2f} - ฿{max_safe:,.2f})"
    else:
        # ตรวจสอบเคสตั้งราคาเพื่อทักแชท (เช่น 1 - 20 บาท สำหรับของที่ไม่ใช่ของใช้ชิ้นเล็ก)
        if user_price <= 10.0 and market_price >= 150.0:
            price_risk = "MEDIUM"
            price_status = "SIGNIFICANTLY_LOW"
            message = f"ราคาตั้งขาย (฿{user_price:,.2f}) ต่ำผิดปกติ อาจเป็นการตั้งราคาหลอกเพื่อให้ทักแชท"
        elif deviation_pct <= -85.0 and market_price >= 3500.0:
            price_risk = "MEDIUM"
            price_status = "ABNORMALLY_LOW"
            message = f"ราคาตั้งขาย (฿{user_price:,.2f}) ต่ำกว่าราคาตลาดกลาง (฿{market_price:,.2f}) ถึง {abs(deviation_pct):.1f}% (ควรตรวจสอบสภาพสินค้า)"
        elif deviation_pct <= -95.0 and market_price >= 1000.0 and user_price < 50.0:
            price_risk = "MEDIUM"
            price_status = "ABNORMALLY_LOW"
            message = f"ราคาตั้งขาย (฿{user_price:,.2f}) ต่ำกว่าราคาตลาดกลาง (฿{market_price:,.2f}) ถึง {abs(deviation_pct):.1f}% (ควรตรวจสอบสภาพสินค้า)"
        elif deviation_pct >= 400.0:
            price_risk = "MEDIUM"
            price_status = "ABNORMALLY_HIGH"
            message = f"ราคาตั้งขาย (฿{user_price:,.2f}) สูงกว่าราคาตลาดกลาง (฿{market_price:,.2f}) ถึง {deviation_pct:.1f}% (ราคาสูงผิดปกติ)"
        elif deviation_pct >= 150.0:
            price_risk = "LOW"
            price_status = "HIGHER_THAN_MARKET"
            message = f"ราคาตั้งขาย (฿{user_price:,.2f}) สูงกว่าราคาตลาดกลาง (฿{market_price:,.2f}) อยู่ {deviation_pct:.1f}% (อยู่ในเกณฑ์รับได้)"
        else:
            price_risk = "LOW"
            price_status = "NORMAL_PRICE"
            if deviation_pct < 0:
                message = f"ราคาตั้งขาย (฿{user_price:,.2f}) ต่ำกว่าราคาตลาดกลาง (฿{market_price:,.2f}) อยู่ {abs(deviation_pct):.1f}% (อยู่ในเกณฑ์ปกติของสินค้ามือสอง)"
            else:
                message = f"ราคาตั้งขาย (฿{user_price:,.2f}) สูงกว่าราคาตลาดกลาง (฿{market_price:,.2f}) อยู่ {deviation_pct:.1f}% (อยู่ในเกณฑ์ปกติ)"

    return {
        "has_price": True,
        "user_price": round(user_price, 2),
        "estimated_market_price": round(market_price, 2),
        "price_deviation_pct": deviation_pct,
        "price_status": price_status,
        "price_risk": price_risk,
        "message": message
    }
