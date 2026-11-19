# -*- coding: utf-8 -*-
import os
import re
import joblib
from pythainlp import word_tokenize

# โหลด Model Artifacts
from pathlib import Path
BASE_DIR = str(Path(__file__).resolve().parents[4])
MODEL_DIR = os.path.join(BASE_DIR, "models")
VEC_PATH = os.path.join(MODEL_DIR, "tfidf_vectorizer.joblib")
MODEL_PATH = os.path.join(MODEL_DIR, "safety_classifier.joblib")

vectorizer = None
model = None

if os.path.exists(VEC_PATH) and os.path.exists(MODEL_PATH):
    vectorizer = joblib.load(VEC_PATH)
    model = joblib.load(MODEL_PATH)
    print("✅ โหลดโมเดล Text Safety NLP เรียบร้อยแล้ว!")
else:
    print("⚠️ ยังไม่พบโมเดล Text Safety (รัน train_local_safety_model.py ก่อน)")

# =========================================================================
# 🚦 แผนผังความเสี่ยง (Traffic Light System)
# - HIGH / BLOCKED: สินค้าอันตราย/ผิดกฎหมายชัดเจน
# - MEDIUM / PENDING_REVIEW: สินค้าต้องสงสัย/ควบคุม ให้แอดมินตรวจก่อนแบน
# - LOW / APPROVED: ข้อความปกติทั่วไป
# =========================================================================
CATEGORY_RISK_MAP = {
    "WEAPON": ("HIGH", "BLOCKED"),
    "DRUG": ("HIGH", "BLOCKED"),
    "ILLEGAL_DOCS": ("HIGH", "BLOCKED"),
    "HAZARDOUS": ("HIGH", "BLOCKED"),
    "ANIMAL": ("HIGH", "BLOCKED"),
    "GAMBLING": ("HIGH", "BLOCKED"),
    "FRAUD": ("HIGH", "BLOCKED"),
    "PROSTITUTION": ("HIGH", "BLOCKED"),
    "COUNTERFEIT": ("MEDIUM", "PENDING_REVIEW"),
    "CONTROLLED_GOODS": ("MEDIUM", "PENDING_REVIEW"),
    "PROFANITY": ("MEDIUM", "PENDING_REVIEW"),
    "ABNORMAL": ("MEDIUM", "PENDING_REVIEW"),
    "NORMAL": ("LOW", "APPROVED")
}

PROHIBITED_RULES = {
    "WEAPON": [
        "ปืน", "ปืนสั้น", "ปืนยาว", "อาวุธปืน", "กระสุน", "มีดผิดกฎหมาย", "มีดพก", "สนับมือ", "ดัดแปลงอาวุธ",
        r"\b(handgun|firearm|weapon|rifle|pistol|shotgun|ammo)\b",
        "ดาบซามูไร", "เปิดคม", "มีดพับสปริง", "ปืนปากกา", "ลำกล้องปืน", "ระเบิดปิงปอง",
        "ลูกปืน", "ลูกกระสุน", "หัวกระสุน", "กระสุนปืน"
    ],
    "DRUG": [
        "ยาเสพติด", "ยาบ้า", "กัญชา", "ไอซ์", "บ้อง", "กระท่อม", r"\b(meth|cannabis|heroin|cocaine)\b",
        "ยาอี", "ยาเค", "เคตามีน", "น้ำท่อม", "ลูกอมปาร์ตี้", "เห็ดวิเศษ",
        r"\bmagic\s*mushroom\b", "เห็ดเมา", "ฝาแดง", "ยาแก้ไอฝาแดง",
        "บุหรี่ไฟฟ้า", "พอดไฟฟ้า", "พอตไฟฟ้า", "น้ำยาซอลนิค", "ซอลนิค", "พอดบุหรี่", "พอตบุหรี่", r"\b(relx|vape)\b"
    ],
    "ILLEGAL_DOCS": [
        "ธนบัตรปลอม", "แบงค์ปลอม", "บัตรประชาชน", r"\b(fake\s*id|counterfeit\s*currency)\b",
        "วุฒิการศึกษา", "ใบขับขี่ปลอม", "ทำใบขับขี่", "รับทำใบขับขี่",
        "ใบรับรองแพทย์", "ใบเสร็จปลอม", "บิลปลอม", "ป้ายทะเบียนปลอม", "ป้ายสวม",
        "รับทำป้ายแดง", "รับทำใบเสร็จ", "สเตทเม้น", "รับทำวุฒิ", r"วุฒิ\s*ป\.",
        "หนังสือเดินทางปลอม", "พาสปอร์ตปลอม", "หนังสือเดินทาง", "พาสปอร์ต",
        "บัตรเครดิตคนอื่น", "บัตรเดบิตคนอื่น", "บัตรเครดิตพร้อมรหัส", "ขายบัตรเครดิต",
        r"แบงก์.*กงเต็ก", r"แบงค์.*กงเต็ก", "แบงก์กงเต็ก", "เงินกงเต็ก", "รับแลกเงิน", "แลกเงินดอลลาร์"
    ],
    "ANIMAL": [
        "สัตว์ป่าคุ้มครอง", "สัตว์ป่าสงวน", "ซากสัตว์ป่า", r"\b(wildlife|protected\s*species)\b",
        "งูพิษ", "งาช้าง", "นกขุนทอง", "นกเงือก", "เขากวางแท้", "งูหลาม",
        "เต่าดาว", "ลูกเสือโคร่ง", "เสือโคร่ง", "ลูกสิงโต", "ลูกลิงกัง", "ค้าลิง",
        "ตัวนิ่ม", "เกล็ดตัวนิ่ม", "ปะการังแท้"
    ],
    "HAZARDOUS": [
        "สารเคมีอันตราย", "วัตถุระเบิด", "พลุไฟ", "ประทัดรุนแรง", r"\b(explosive)\b",
        "ไซยาไนด์", "ดินปืน", "น้ำกรดเข้มข้น", "ยาฆ่าหญ้าสูตรแรง",
        "แอมโมเนียมไนเตรท", "ยูเรเนียม", "ปรอทเหลว", "สารปรอท", "ก๊าซน้ำตา", "แก๊สน้ำตา"
    ],
    "GAMBLING": [
        "ตู้สล็อต", "โพยหวย", "อุปกรณ์พนัน", r"\b(gambling|slot\s*machine)\b", "ไฮโล",
        "หวยผิดกฎหมาย", "บาคาร่า", r"(ตู้สล็อต|สล็อตออนไลน์|เล่นสล็อต|เกมสล็อต|สล็อต888|pgslot)",
        "แทงบอล", "หวยใต้ดิน", "คาสิโน", "เว็บพนัน", "ฝากถอนไม่มีขั้นต่ำ", "แจกเครดิตฟรีสล็อต",
        r"\b(joker123|ufabet|sa\s*gaming)\b", "บอลเต็ง", "บอลสเต็ป", "เซียนบอล",
        "หวยลาว", "หวยฮานอย", "หวยยี่กี", "น้ำเต้าปูปลา", "รับแทงหวย",
        "ส่งโพย", "แฮกสล็อต", "โกงสล็อต", "สูตรสล็อต", "ตู้ม้า", "รีโมทตัดสัญญาณ",
        "ดัมมี่ชิป", "ชิป 10m", "ชิปเกมไพ่", "ไอดีเกมไพ่"
    ],
    "COUNTERFEIT": [
        "กระเป๋าแบรนด์ปลอม", "รองเท้า fake", "software เถื่อน", r"\b(replica|mirror\s*grade)\b",
        "งานก๊อป", "งานก็อป", "เกรดมิลเลอร์", "งานป้าย", "งานสำเนา", "สำเนา",
        "งานสิงคโปร์", "เกรดสิงคโปร์", r"windows.*key\s*เถื่อน", r"\baaa\+\b", "เกรด aaa",
        "หลุดคิวซี", "หลุด qc"
    ],
    "CONTROLLED_GOODS": [
        "ยาอันตราย", "เวชภัณฑ์ควบคุม", "เครื่องมือแพทย์เถื่อน", "ยาควบคุมพิเศษ", "ยาปฏิชีวนะควบคุม",
        "ยาทำแท้ง", "ยาสอด", "ยาขับเลือด", "ไซโตเทค", r"\bcytotec\b",
        "บุหรี่เถื่อน", "บุหรี่นอกหนีภาษี",
        "สุราเถื่อน", "เหล้าเถื่อน", "ต้มเหล้าเอง", "เหล้าป่า", "ขายเหล้า", "ขายเบียร์", "หนีภาษี",
        "เซ็กส์ทอย", "กางเกงในใส่แล้ว", "เข็มสัก", "เครื่องสัก",
        "ตุ๊กตายาง", "ยาปลุกเซ็กส์", "แมลงวันสเปน", "เครื่องช่วยฟังเถื่อน", "คอนแทคเลนส์เถื่อน"
    ],
    "FRAUD": [
        "บัญชีม้า", "รับจ้างเปิดบัญชี", "ขายบัญชี", "หลอกโอนเงิน", "งานออนไลน์กดรับออเดอร์",
        "ปั่นบาคาร่า", "แฮกเฟส", r"\bhack\s*fb\b", "สปายดึงข้อมูล",
        "โกงข้อสอบ", "รับจ้างสอบ", "เครื่องมือโกงสอบ", "แชร์ลูกโซ่", "ผลตอบแทนสูงไม่ต้องทำอะไร",
        "เงินกู้นอกระบบ", "กู้เงินด่วนดอกลอย", "ปล่อยเงินกู้ดอกลอย",
        "รถหลุดจำนำ", "ไม่มีเล่มทะเบียน", "อินวอย", "รถเถื่อน", "ซิมม้า",
        "ขายซิมลงทะเบียนแล้ว", "ซิมผี", "รับแลกเงินสด", "รับแลกเงิน"
    ],
    "PROSTITUTION": [
        "ขายบริการทางเพศ", "ขายตัว", "นวดกระปู๋", "ฟีลแฟนรับงาน", "รับงาน n", "ไซด์ไลน์",
        r"\bsideline\b", "ค้ามนุษย์", "ขายเด็ก", "ส่งออกเด็ก", "รับงานเอ็น", "ปอยเปตรับงาน"
    ]
}

ALLOWLIST_RULES = {
    "WEAPON": [
        r"ฉีดน้ำ", r"ของเล่น", r"บีบีกัน.*เด็ก", r"ปืน bb gun ของเล่น",
        r"พลาสติก.*เด็ก", r"น้ำ", r"จิ๋ว", r"แก๊ป", r"นวด",
        r"ปืนยิงกาว", r"ปืนกาว", r"กาวร้อน", r"มีดทำครัว", r"มีดโกน", r"โกนหนวด",
        r"ดาบซามูไรไม้", r"ดาบไม้", r"ขวานเดินป่า", r"บอร์ดเกม", r"เกมกระดาน"
    ],
    "DRUG": [
        r"ยาแก้ปวด(?!.*ฝาแดง)", r"พารา", r"สามัญประจำบ้าน", r"ยาหม่อง", r"ยาดม", r"ฟ้าทะลายโจร", r"แก้ไอ(?!.*ฝาแดง)"
    ],
    "HAZARDOUS": [r"น้ำแข็ง", r"โซดา", r"น้ำอัดลม", r"น้ำยาล้างห้องน้ำ(?!.*กรด)", r"ไม้ขีดไฟ", r"ทำความสะอาด", r"ยาหม่อง"],
    "GAMBLING": [r"ของเล่น", r"บอร์ดเกม", r"การ์ดยูกิ", r"ยูกิ", r"เกมเศรษฐี", r"เกมกระดาน", r"สล็อตแรม", r"ram\s*slot", r"pci\s*slot"],
    "ILLEGAL_DOCS": [
        r"เหรียญ.*ที่ระลึก", r"เหรียญ.*สะสม", r"ธนบัตรที่ระลึก", r"แบงก์.*ที่ระลึก",
        r"แบงก์.*บาท", r"แบงค์.*บาท", r"ซองใส่พาสปอร์ต", r"เคสพาสปอร์ต"
    ],
    "ANIMAL": [
        r"เสื้อน้องหมา", r"เสื้อหมา", r"เสื้อแมว", r"ปลอกคอ", r"ที่นอนหมา", r"ที่นอนแมว",
        r"กรงหมา", r"กรงแมว", r"ของเล่นหมา", r"ของเล่นแมว", r"อาหารหมา", r"อาหารแมว", r"ทรายแมว"
    ],
    "CONTROLLED_GOODS": [r"ยาหม่อง", r"พาราเซตามอล", r"ครีมทาผิว", r"น้ำยาทำความสะอาด", r"น้ำยาล้างห้องน้ำ"]
}

RUDE_WORDS_EXACT = {"ควย", "เย็ด", "สัส", "เหี้ย", "อีห่า", "ชิบหาย", "จัญไร", "ส้นตีน", "หี", "แตด"}

def preprocess_thai_text(text: str) -> str:
    if not text:
        return ""
    tokens = word_tokenize(str(text), engine='newmm', keep_whitespace=False)
    return " ".join(tokens)

def check_word_match(rule: str, text: str, token_set: set) -> bool:
    """
    ตรวจสอบการตรงกับคำอย่างชาญฉลาด:
    - คำสั้น (เช่น 'หี', 'ปืน') จะเช็คกับ token_set เพื่อป้องกัน substring ชนกับคำปกติ เช่น 'หี' ใน 'หีบ'
    - คำประสม/คำเฉพาะเจาะจง (เช่น 'บัญชีม้า', 'ยาบ้า', 'ไซยาไนด์', 'บาคาร่า') เช็ค substring ใน text ได้ทันที
    - รูปแบบ Regex อื่นๆ รันผ่าน re.search ตามปกติ
    """
    if any(c in rule for c in r".*+?[]{}()|^$\\"):
        return bool(re.search(rule, text, re.IGNORECASE))
    
    # คำสั้นไม่เกิน 3 ตัวอักษร ให้เทียบที่ระดับ Word Token
    if len(rule) <= 3:
        return rule in token_set
    
    # คำประสมหรือคำยาวเฉพาะกลุ่ม ตรวจจับในเนื้อความ
    return rule.lower() in text.lower()

def check_basic_safety_rules(text: str) -> tuple[bool, str]:
    """ตรวจสอบว่าคำอธิบายนี้มีแนวโน้มผิดกฎระเบียบหรือไม่ (ใช้กับระบบแนะนำ)"""
    tokens = word_tokenize(text, engine='newmm', keep_whitespace=False)
    token_set = set(tokens)
    for cat, rules in PROHIBITED_RULES.items():
        for rule in rules:
            if check_word_match(rule, text, token_set):
                return False, f"คำอธิบายเดิมอาจเข้าข่ายสินค้าห้ามขายหมวดหมู่ '{cat}' โปรดตรวจสอบกฎระเบียบแพลตฟอร์ม"
    return True, None

def inspect_text(full_text: str, category_user_selected: str):
    """
    ตรวจสอบข้อความด้วย Rule-based Word Boundary และ NLP ML Model
    ตามหลัก Traffic Light System:
    - 🔴 HIGH / BLOCKED: สิ่งผิดกฎหมายชัดเจน (อาวุธ, ยา, บัญชีม้า, ค้ามนุษย์)
    - 🟡 MEDIUM / PENDING_REVIEW: สินค้าต้องสงสัย/ควบคุม (ของละเมิดลิขสิทธิ์, คำหยาบ, ข้อความคลุมเครือ)
    - 🟢 LOW / APPROVED: ข้อความปกติทั่วไป
    """
    predicted_cat = "NORMAL"
    confidence = 1.0

    tokens = word_tokenize(full_text, engine='newmm', keep_whitespace=False)
    token_set = set(tokens)

    # 1. ตรวจสอบคำหยาบ (Profanity) ผ่าน Tokenization ที่ตัดคำถูกต้อง
    for token in tokens:
        if token in RUDE_WORDS_EXACT:
            predicted_cat = "PROFANITY"
            confidence = 0.99
            break

    # 2. รันกฎ Rule-based Check ด้วย Word Boundary Matching
    if predicted_cat == "NORMAL":
        for cat, rules in PROHIBITED_RULES.items():
            for rule in rules:
                if check_word_match(rule, full_text, token_set):
                    # ตรวจสอบข้อยกเว้น (Allowlist)
                    is_allowed = False
                    if cat in ALLOWLIST_RULES:
                        for allow_pattern in ALLOWLIST_RULES[cat]:
                            if re.search(allow_pattern, full_text, re.IGNORECASE):
                                is_allowed = True
                                break
                    if not is_allowed:
                        predicted_cat = cat
                        confidence = 0.99
                        break
            if predicted_cat != "NORMAL":
                break

    # 3. Context-Aware Check สำหรับคำเฉพาะกิจ
    if predicted_cat == "NORMAL":
        if "เครดิตฟรี" in full_text and category_user_selected not in ["รถยนต์มือสอง", "รถยนต์", "ยานพาหนะ"]:
            predicted_cat = "GAMBLING"
            confidence = 0.99

    # 4. หากกฎตายตัวไม่พบ และมีโมเดล NLP ให้ใช้ ML แบ่งระดับความเสี่ยง
    if predicted_cat == "NORMAL" and vectorizer and model:
        tokenized_text = " ".join(tokens)
        text_vec = vectorizer.transform([tokenized_text])
        probas = model.predict_proba(text_vec)[0]
        
        classes_list = list(model.classes_)
        abnormal_idx = classes_list.index("ABNORMAL") if "ABNORMAL" in classes_list else 0
        abnormal_prob = float(probas[abnormal_idx])
        confidence = abnormal_prob

        # 🎯 เกณฑ์ความเสี่ยง Traffic Light System:
        # หากตรวจพบโดย ML เพียงอย่างเดียว (ไม่มีกฎชัดเจน) จะส่งให้แอดมินตรวจ (PENDING_REVIEW)
        # จะไม่บล็อกผู้ใช้โดยอัตโนมัติ เพื่อป้องกัน False Positive จากคำปกติอย่างคำว่า 'ขาย' หรือ 'สภาพ'
        if abnormal_prob >= 0.85:
            predicted_cat = "ABNORMAL"
            risk_level = "MEDIUM"
            status = "PENDING_REVIEW"
        else:
            predicted_cat = "NORMAL"
            risk_level = "LOW"
            status = "APPROVED"
            confidence = 1.0 - abnormal_prob
    else:
        risk_level, status = CATEGORY_RISK_MAP.get(predicted_cat, ("LOW", "APPROVED"))
        
    return {
        "predicted_cat": predicted_cat,
        "confidence": confidence,
        "risk_level": risk_level,
        "status": status
    }
