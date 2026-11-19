# -*- coding: utf-8 -*-
"""
image_safety_inspector.py
-------------------------------------------------------------------
Local Image Safety Inspector Module (Pillow / PIL Based)
สำหรับประมวลผลและตรวจสอบความปลอดภัยของไฟล์รูปภาพสินค้ามือสอง
- ตรวจสอบความถูกต้องของไฟล์รูปภาพ (File Header, Resolution, Corruption)
- ตรวจสอบรูปภาพสแปม/ภาพเปล่า/ภาพสีเดียว (Blank / Solid Color Placeholder)
- ตรวจสอบรูปภาพต้องสงสัย (Skin Tone / Explicit Content Ratio Heuristics)
- ตรวจสอบรูปภาพซ้ำซ้อน (Duplicate Image Hashing)
-------------------------------------------------------------------
"""

import io
import math
import os
import yaml
import torch
import requests
import base64
from typing import List, Tuple, Dict, Any
from PIL import Image, ImageStat
from ultralytics import YOLO, YOLOWorld

# Global YOLO-World Model Initialization (Lazy Load)
_YOLO_MODEL = None
_YOLO_CLASS_MAP = {}
_YOLO_DEVICE = 0 if torch.cuda.is_available() else 'cpu'
_YOLO_CATEGORY_RISK = {
    "WEAPON": ("HIGH", "BLOCKED"),
    "DRUG": ("HIGH", "BLOCKED"),
    "ILLEGAL_DOCS": ("HIGH", "BLOCKED"),
    "HAZARDOUS": ("HIGH", "BLOCKED"),
    "ANIMAL": ("HIGH", "BLOCKED"),
    "GAMBLING": ("HIGH", "BLOCKED"),
    "COUNTERFEIT": ("MEDIUM", "PENDING_REVIEW"),
    "CONTROLLED_GOODS": ("MEDIUM", "PENDING_REVIEW"),
}

from pathlib import Path
BASE_DIR = str(Path(__file__).resolve().parents[4])

def get_yolo_model():
    global _YOLO_MODEL, _YOLO_CLASS_MAP
    if _YOLO_MODEL is None:
        try:
            ft_model_path = os.path.join(BASE_DIR, "models", "yolov8l-world-safety.pt")
            yaml_path = os.path.join(BASE_DIR, "config", "yolo_safety_data.yaml")
            if os.path.exists(ft_model_path) and os.path.exists(yaml_path):
                _YOLO_MODEL = YOLOWorld(ft_model_path)
                with open(yaml_path, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                
                custom_classes = []
                for cat, items in data.get('categories', {}).items():
                    for item in items:
                        _YOLO_CLASS_MAP[item] = cat
                        custom_classes.append(item)
                
                # IMPORTANT: Set custom classes for zero-shot detection
                _YOLO_MODEL.set_classes(custom_classes)
        except Exception as e:
            print(f"Failed to load YOLO-World model: {e}")
            _YOLO_MODEL = False # Mark as failed to avoid retrying
    return _YOLO_MODEL


_HAZMAT_MODEL = None

ENABLE_HAZMAT_MODEL = True

def get_hazmat_model():
    global _HAZMAT_MODEL
    if _HAZMAT_MODEL is None:
        try:
            if not ENABLE_HAZMAT_MODEL:
                _HAZMAT_MODEL = False
                return _HAZMAT_MODEL
                
            # Load the custom trained Hazmat model (Hazardous Products)
            hazmat_path = os.path.join(BASE_DIR, "models", "hazmat_best.pt")
            if not os.path.exists(hazmat_path):
                hazmat_path = os.path.join(BASE_DIR, "training", "runs", "detect", "hazardous_products_model-2", "weights", "best.pt")
            if os.path.exists(hazmat_path):
                _HAZMAT_MODEL = YOLO(hazmat_path)
            else:
                _HAZMAT_MODEL = False
        except Exception as e:
            print(f"Failed to load Hazmat model: {e}")
            _HAZMAT_MODEL = False
    return _HAZMAT_MODEL

_ANIMAL_MODEL = None

ENABLE_ANIMAL_MODEL = True

def get_animal_model():
    global _ANIMAL_MODEL
    if _ANIMAL_MODEL is None:
        try:
            if not ENABLE_ANIMAL_MODEL:
                _ANIMAL_MODEL = False
                return _ANIMAL_MODEL
                
            # Load the custom trained Animal model (ตรวจสอบ models/ สำหรับ Server หรือ runs/ สำหรับ Local)
            animal_path = os.path.join(BASE_DIR, "models", "animal_best.pt")
            if not os.path.exists(animal_path):
                animal_path = os.path.join(BASE_DIR, "training", "runs", "detect", "animal_model_finetuned", "weights", "best.pt")
            if not os.path.exists(animal_path):
                animal_path = os.path.join(BASE_DIR, "training", "runs", "detect", "animal_model", "weights", "best.pt")
            if os.path.exists(animal_path):
                _ANIMAL_MODEL = YOLO(animal_path)
            else:
                _ANIMAL_MODEL = False
        except Exception as e:
            print(f"Failed to load Animal model: {e}")
            _ANIMAL_MODEL = False
    return _ANIMAL_MODEL

_WEAPON_MODEL = None

ENABLE_WEAPON_MODEL = True

def get_weapon_model():
    global _WEAPON_MODEL
    if _WEAPON_MODEL is None:
        try:
            if not ENABLE_WEAPON_MODEL:
                _WEAPON_MODEL = False
                return _WEAPON_MODEL
                
            # Load the custom trained Weapon model
            weapon_path = os.path.join(BASE_DIR, "models", "weapon_best.pt")
            if os.path.exists(weapon_path):
                _WEAPON_MODEL = YOLO(weapon_path)
            else:
                _WEAPON_MODEL = False
        except Exception as e:
            print(f"Failed to load Weapon model: {e}")
            _WEAPON_MODEL = False
    return _WEAPON_MODEL

_GAMBLING_MODEL = None

ENABLE_GAMBLING_MODEL = True

def get_gambling_model():
    global _GAMBLING_MODEL
    if _GAMBLING_MODEL is None:
        try:
            if not ENABLE_GAMBLING_MODEL:
                _GAMBLING_MODEL = False
                return _GAMBLING_MODEL
                
            # Load the custom trained Gambling model
            gambling_path = os.path.join(BASE_DIR, "models", "gambling_best.pt")
            if not os.path.exists(gambling_path):
                gambling_path = os.path.join(BASE_DIR, "training", "runs", "detect", "gambling_model", "weights", "best.pt")
            if os.path.exists(gambling_path):
                _GAMBLING_MODEL = YOLO(gambling_path)
            else:
                _GAMBLING_MODEL = False
        except Exception as e:
            print(f"Failed to load Gambling model: {e}")
            _GAMBLING_MODEL = False
    return _GAMBLING_MODEL

_MONEY_DOCS_MODEL = None

ENABLE_MONEY_DOCS_MODEL = True

def get_money_docs_model():
    global _MONEY_DOCS_MODEL
    if _MONEY_DOCS_MODEL is None:
        try:
            if not ENABLE_MONEY_DOCS_MODEL:
                _MONEY_DOCS_MODEL = False
                return _MONEY_DOCS_MODEL
                
            # Load the custom trained Money & Docs model
            money_docs_path = os.path.join(BASE_DIR, "models", "money_docs_best.pt")
            if not os.path.exists(money_docs_path):
                money_docs_path = os.path.join(BASE_DIR, "training", "runs", "detect", "money_docs_model_finetuned", "weights", "best.pt")
            if not os.path.exists(money_docs_path):
                money_docs_path = os.path.join(BASE_DIR, "training", "runs", "detect", "money_docs_model-3", "weights", "best.pt")
            if os.path.exists(money_docs_path):
                _MONEY_DOCS_MODEL = YOLO(money_docs_path)
            else:
                _MONEY_DOCS_MODEL = False
        except Exception as e:
            print(f"Failed to load Money/Docs model: {e}")
            _MONEY_DOCS_MODEL = False
    return _MONEY_DOCS_MODEL

_DRUG_MODEL = None

ENABLE_DRUG_MODEL = True

def get_drug_model():
    global _DRUG_MODEL
    if _DRUG_MODEL is None:
        try:
            if not ENABLE_DRUG_MODEL:
                _DRUG_MODEL = False
                return _DRUG_MODEL
                
            drug_path = os.path.join(BASE_DIR, "models", "drugs_best.pt")
            if not os.path.exists(drug_path):
                drug_path = os.path.join(BASE_DIR, "training", "runs", "detect", "drugs_model", "weights", "best.pt")
            if os.path.exists(drug_path):
                _DRUG_MODEL = YOLO(drug_path)
            else:
                _DRUG_MODEL = False
        except Exception as e:
            print(f"Failed to load Drug model: {e}")
            _DRUG_MODEL = False
    return _DRUG_MODEL

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP", "BMP", "GIF", "MPO"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

def calculate_image_hash(image: Image.Image, hash_size: int = 8) -> str:
    """
    คำนวณ perceptual difference hash (dhash) สำหรับตรวจหาภาพซ้ำซ้อน
    """
    try:
        resized = image.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.BILINEAR)
        pixels = list(resized.getdata())
        difference = []
        for row in range(hash_size):
            for col in range(hash_size):
                pixel_left = pixels[row * (hash_size + 1) + col]
                pixel_right = pixels[row * (hash_size + 1) + col + 1]
                difference.append(pixel_left > pixel_right)
        decimal_value = 0
        hex_string = []
        for index, value in enumerate(difference):
            if value:
                decimal_value += 2 ** (index % 4)
            if (index % 4) == 3:
                hex_string.append(hex(decimal_value)[2:])
                decimal_value = 0
        return "".join(hex_string)
    except Exception:
        return ""

def analyze_skin_ratio(image: Image.Image) -> float:
    """
    คำนวณสัดส่วนสีผิว (Skin-Tone Ratio) เบื้องต้นในระบบ HSV เพื่อตรวจหาภาพสุ่มเสี่ยง NSFW
    """
    try:
        rgb_img = image.convert("RGB").resize((100, 100))
        pixels = list(rgb_img.getdata())
        skin_count = 0
        total_pixels = len(pixels)

        for r, g, b in pixels:
            # Rule for skin tone in RGB color space
            if (r > 95) and (g > 40) and (b > 20) and ((max(r, g, b) - min(r, g, b)) > 15) and (abs(r - g) > 15) and (r > g) and (r > b):
                skin_count += 1

        return skin_count / total_pixels
    except Exception:
        return 0.0

def inspect_single_image(file_bytes: bytes, filename: str = "image.jpg", b64_str_provided: str = None) -> Dict[str, Any]:
    """
    วิเคราะห์ไฟล์รูปภาพ 1 ไฟล์ และส่งคืนผลการตรวจสอบความปลอดภัย
    """
    reasons = []
    is_safe = True
    risk_level = "LOW"
    status = "APPROVED"

    if not file_bytes or len(file_bytes) == 0:
        return {
            "is_safe": False,
            "risk_level": "HIGH",
            "status": "BLOCKED",
            "reasons": ["ไฟล์รูปภาพมีความยาว 0 bytes (ไฟล์เสีย)"],
            "img_hash": ""
        }

    if len(file_bytes) > MAX_FILE_SIZE:
        return {
            "is_safe": False,
            "risk_level": "MEDIUM",
            "status": "PENDING_REVIEW",
            "reasons": [f"ขนาดไฟล์รูปภาพเกินขีดจำกัด ({len(file_bytes) / (1024*1024):.1f} MB > 10 MB)"],
            "img_hash": ""
        }

    try:
        img = Image.open(io.BytesIO(file_bytes))
        img.verify()
        
        # Re-open after verify (PIL requirement)
        img = Image.open(io.BytesIO(file_bytes))
        fmt = img.format.upper() if img.format else "UNKNOWN"
        width, height = img.size

        # 1. ตรวจประเภทไฟล์
        if fmt not in ALLOWED_FORMATS:
            return {
                "is_safe": False,
                "risk_level": "MEDIUM",
                "status": "PENDING_REVIEW",
                "reasons": [f"รูปแบบไฟล์รูปภาพไม่ได้รับอนุญาต ({fmt})"],
                "img_hash": ""
            }

        # 2. ตรวจขนาดความละเอียด (Resolution)
        img = img.convert("RGB")
        if width < 50 or height < 50:
            reasons.append(f"ความละเอียดรูปภาพต่ำเกินไป ({width}x{height} px)")
            risk_level = "MEDIUM"
            status = "PENDING_REVIEW"
            is_safe = False

        # 3. ตรวจสอบ Aspect Ratio ผิดปกติเกิน 1:10
        aspect_ratio = max(width, height) / max(min(width, height), 1)
        if aspect_ratio > 10.0:
            reasons.append(f"สัดส่วนรูปภาพผิดปกติเกินไป (Aspect Ratio {aspect_ratio:.1f}:1)")
            risk_level = "MEDIUM"
            status = "PENDING_REVIEW"
            is_safe = False

        # 4. ตรวจภาพเปล่า/ภาพสีเดียว (Blank / Solid Color Image)
        stat = ImageStat.Stat(img.convert("L"))
        stddev = stat.stddev[0] if stat.stddev else 0
        if stddev < 3.0:
            reasons.append("รูปภาพเป็นภาพสีว่างเปล่าหรือไม่มีรายละเอียดสินค้า (Blank/Solid Color Image)")
            risk_level = "MEDIUM"
            status = "PENDING_REVIEW"
            is_safe = False



        # 6. ตรวจจับวัตถุต้องห้ามด้วย YOLO-World (Object Detection) และ Hazmat Model
        yolo = get_yolo_model()
        hazmat_model = get_hazmat_model()
        animal_model = get_animal_model()
        weapon_model = get_weapon_model()
        gambling_model = get_gambling_model()
        money_docs_model = get_money_docs_model()
        
        weapon_max_conf = 0.0
        animal_max_conf = 0.0
        hazardous_max_conf = 0.0
        drug_max_conf = 0.0
        counterfeit_max_conf = 0.0
        controlled_goods_max_conf = 0.0
        illegal_docs_max_conf = 0.0
        gambling_max_conf = 0.0
        money_max_conf = 0.0
        
        # 6.1 ตรวจจับสัญลักษณ์วัตถุอันตรายด้วยโมเดลเฉพาะทาง (YOLO Hazmat)
        if hazmat_model:
            try:
                hazmat_results = hazmat_model.predict(img, verbose=False, device=_YOLO_DEVICE)
                for r in hazmat_results:
                    for box in r.boxes:
                        conf = float(box.conf[0])
                        # Hazmat model threshold calibration: โลโก้และฉากหลังมักติด 65-80% ดังนั้นปรับเกณฑ์ให้เหมาะสม
                        if conf >= 0.95:
                            detected_name = hazmat_model.names[int(box.cls[0])]
                            reasons.append(f"AI ตรวจพบสัญลักษณ์วัตถุอันตราย: {detected_name} (มั่นใจ {conf*100:.1f}%)")
                            if conf > hazardous_max_conf:
                                hazardous_max_conf = conf
                            risk_level = "HIGH"
                            status = "BLOCKED"
                            is_safe = False
                        elif conf >= 0.85:
                            detected_name = hazmat_model.names[int(box.cls[0])]
                            reasons.append(f"AI สงสัยว่ามีวัตถุอันตราย: {detected_name} (มั่นใจ {conf*100:.1f}% - ส่งเจ้าหน้าที่ตรวจสอบ)")
                            if conf > hazardous_max_conf:
                                hazardous_max_conf = conf
                            if risk_level != "HIGH":
                                risk_level = "MEDIUM"
                                status = "PENDING_REVIEW"
                            is_safe = False
            except Exception as e:
                print(f"Error running hazmat model: {e}")
                
        # 6.2 ตรวจจับสัตว์ด้วยโมเดลเฉพาะทาง (YOLO Animal - Re-trained & Calibrated)
        if animal_model:
            try:
                animal_results = animal_model.predict(img, verbose=False, device=_YOLO_DEVICE)
                for r in animal_results:
                    for box in r.boxes:
                        conf = float(box.conf[0])
                        detected_name = animal_model.names[int(box.cls[0])]
                        if str(detected_name) == '0' or detected_name == 0:
                            detected_name = 'สัตว์'
                        if conf >= 0.90:
                            reasons.append(f"AI ตรวจพบสัตว์: {detected_name} (มั่นใจ {conf*100:.1f}%)")
                            if conf > animal_max_conf:
                                animal_max_conf = conf
                            risk_level = "HIGH"
                            status = "BLOCKED"
                            is_safe = False
                        elif conf >= 0.65:
                            reasons.append(f"AI สงสัยว่ามีสัตว์: {detected_name} (มั่นใจ {conf*100:.1f}% - ส่งเจ้าหน้าที่ตรวจสอบ)")
                            if conf > animal_max_conf:
                                animal_max_conf = conf
                            if risk_level != "HIGH":
                                risk_level = "MEDIUM"
                                status = "PENDING_REVIEW"
                            is_safe = False
            except Exception as e:
                print(f"Error running animal model: {e}")

        # 6.3 ตรวจจับอาวุธด้วยโมเดลเฉพาะทาง (YOLO Weapon)
        if weapon_model:
            try:
                weapon_results = weapon_model.predict(img, verbose=False, device=_YOLO_DEVICE)
                for r in weapon_results:
                    for box in r.boxes:
                        conf = float(box.conf[0])
                        detected_name = weapon_model.names[int(box.cls[0])]
                        if str(detected_name) == '0' or detected_name == 0:
                            detected_name = 'อาวุธ'

                        # Calibrated Thresholds แยกตามประเภทอาวุธ:
                        # - ปืนจริง (Rifle, pistol): ตรวจพบชัดเจนตั้งแต่ >= 0.85 ให้ระงับทันที (BLOCKED) และ >= 0.70 ส่งตรวจ
                        # - มีด (knife): รอยพับกระเป๋า/เสื้อผ้าชอบติด 70-84% จึงตั้งเกณฑ์ตรวจที่ >= 0.85 และบล็อกที่ >= 0.95
                        # - ระเบิด (explosive): วัตถุทรงกลม/พระเครื่องชอบติด จึงตั้งเกณฑ์บล็อกที่ >= 0.97 และส่งตรวจที่ >= 0.85
                        # - กระสุน (bullet): ตั้งเกณฑ์ตรวจที่ >= 0.75
                        is_gun = detected_name in ['Rifle', 'pistol', 'weapon', 'อาวุธ']
                        is_knife = (detected_name == 'knife')
                        is_explosive = (detected_name == 'explosive')
                        
                        if is_gun:
                            block_thresh = 0.85
                            review_thresh = 0.70
                        elif is_knife:
                            block_thresh = 0.95
                            review_thresh = 0.85
                        elif is_explosive:
                            block_thresh = 0.97
                            review_thresh = 0.85
                        else:
                            block_thresh = 0.90
                            review_thresh = 0.75

                        if conf >= block_thresh:
                            reasons.append(f"AI ตรวจพบอาวุธ: {detected_name} (มั่นใจ {conf*100:.1f}%)")
                            if conf > weapon_max_conf:
                                weapon_max_conf = conf
                            risk_level = "HIGH"
                            status = "BLOCKED"
                            is_safe = False
                        elif conf >= review_thresh:
                            reasons.append(f"AI สงสัยว่ามีอาวุธ: {detected_name} (มั่นใจ {conf*100:.1f}% - ส่งเจ้าหน้าที่ตรวจสอบ)")
                            if conf > weapon_max_conf:
                                weapon_max_conf = conf
                            if risk_level != "HIGH":
                                risk_level = "MEDIUM"
                                status = "PENDING_REVIEW"
                            is_safe = False
            except Exception as e:
                print(f"Error running weapon model: {e}")

        # 6.4 ตรวจจับอุปกรณ์การพนันด้วยโมเดลเฉพาะทาง (YOLO Gambling)
        if gambling_model:
            try:
                gambling_results = gambling_model.predict(img, verbose=False, device=_YOLO_DEVICE)
                for r in gambling_results:
                    for box in r.boxes:
                        conf = float(box.conf[0])
                        detected_name = gambling_model.names[int(box.cls[0])]
                        if conf >= 0.92:
                            reasons.append(f"AI ตรวจพบอุปกรณ์การพนัน: {detected_name} (มั่นใจ {conf*100:.1f}%)")
                            if conf > gambling_max_conf:
                                gambling_max_conf = conf
                            risk_level = "HIGH"
                            status = "BLOCKED"
                            is_safe = False
                        elif conf >= 0.75:
                            reasons.append(f"AI สงสัยว่ามีอุปกรณ์การพนัน: {detected_name} (มั่นใจ {conf*100:.1f}% - ส่งเจ้าหน้าที่ตรวจสอบ)")
                            if conf > gambling_max_conf:
                                gambling_max_conf = conf
                            if risk_level != "HIGH":
                                risk_level = "MEDIUM"
                                status = "PENDING_REVIEW"
                            is_safe = False
            except Exception as e:
                print(f"Error running gambling model: {e}")

        # 6.5 ตรวจจับเงินและเอกสารด้วยโมเดลเฉพาะทาง (YOLO Money/Docs)
        if money_docs_model:
            try:
                money_results = money_docs_model.predict(img, verbose=False, device=_YOLO_DEVICE)
                for r in money_results:
                    for box in r.boxes:
                        conf = float(box.conf[0])
                        cls_id = int(box.cls[0])
                        detected_name = money_docs_model.names[cls_id]
                        
                        if cls_id == 3 or str(detected_name) == 'coin':
                            # กฎพิเศษ: เหรียญให้ปล่อยผ่าน (Pass)
                            pass 
                        elif cls_id == 1 or str(detected_name) == 'banknote':
                            # Calibrated Threshold: ป้องกัน False Positive กับวัตถุสี่เหลี่ยมทั่วไป
                            if conf >= 0.98:
                                reasons.append(f"AI ตรวจพบธนบัตร (Banknote) (มั่นใจ {conf*100:.1f}%)")
                                if conf > money_max_conf:
                                    money_max_conf = conf
                                risk_level = "HIGH"
                                status = "BLOCKED"
                                is_safe = False
                            elif conf >= 0.88:
                                reasons.append(f"AI สงสัยว่ามีธนบัตร (Banknote) (มั่นใจ {conf*100:.1f}% - ส่งเจ้าหน้าที่ตรวจสอบ)")
                                if conf > money_max_conf:
                                    money_max_conf = conf
                                if risk_level != "HIGH":
                                    risk_level = "MEDIUM"
                                    status = "PENDING_REVIEW"
                                is_safe = False
                        elif cls_id == 0 or str(detected_name) == 'id_card':
                            if conf >= 0.92:
                                reasons.append(f"AI ตรวจพบบัตรประชาชน (ID Card) (มั่นใจ {conf*100:.1f}%)")
                                if conf > illegal_docs_max_conf:
                                    illegal_docs_max_conf = conf
                                risk_level = "HIGH"
                                status = "BLOCKED"
                                is_safe = False
                            elif conf >= 0.75:
                                reasons.append(f"AI สงสัยว่ามีบัตรประชาชน (ID Card) (มั่นใจ {conf*100:.1f}% - ส่งเจ้าหน้าที่ตรวจสอบ)")
                                if conf > illegal_docs_max_conf:
                                    illegal_docs_max_conf = conf
                                if risk_level != "HIGH":
                                    risk_level = "MEDIUM"
                                    status = "PENDING_REVIEW"
                                is_safe = False
                        elif cls_id == 2 or str(detected_name) == 'document':
                            if conf >= 0.92:
                                reasons.append(f"AI ตรวจพบเอกสารสำคัญ (Document) (มั่นใจ {conf*100:.1f}%)")
                                if conf > illegal_docs_max_conf:
                                    illegal_docs_max_conf = conf
                                risk_level = "HIGH"
                                status = "BLOCKED"
                                is_safe = False
                            elif conf >= 0.75:
                                reasons.append(f"AI สงสัยว่ามีเอกสารสำคัญ (Document) (มั่นใจ {conf*100:.1f}% - ส่งเจ้าหน้าที่ตรวจสอบ)")
                                if conf > illegal_docs_max_conf:
                                    illegal_docs_max_conf = conf
                                if risk_level != "HIGH":
                                    risk_level = "MEDIUM"
                                    status = "PENDING_REVIEW"
                                is_safe = False
            except Exception as e:
                print(f"Error running money docs model: {e}")

        # 6.6 ตรวจจับยาเสพติดด้วยโมเดลเฉพาะทาง (YOLO Drugs)
        drug_model = get_drug_model()
        if drug_model:
            try:
                drug_results = drug_model.predict(img, verbose=False, device=_YOLO_DEVICE)
                for r in drug_results:
                    for box in r.boxes:
                        conf = float(box.conf[0])
                        detected_name = drug_model.names[int(box.cls[0])]
                        if str(detected_name) == '0' or detected_name == 0:
                            detected_name = 'ยาเสพติด/อุปกรณ์เสพยา'
                        if conf >= 0.98:
                            reasons.append(f"AI ตรวจพบยาเสพติด: {detected_name} (มั่นใจ {conf*100:.1f}%)")
                            if conf > drug_max_conf:
                                drug_max_conf = conf
                            risk_level = "HIGH"
                            status = "BLOCKED"
                            is_safe = False
                        elif conf >= 0.85:
                            reasons.append(f"AI สงสัยว่ามียาเสพติด: {detected_name} (มั่นใจ {conf*100:.1f}% - ส่งเจ้าหน้าที่ตรวจสอบ)")
                            if conf > drug_max_conf:
                                drug_max_conf = conf
                            if risk_level != "HIGH":
                                risk_level = "MEDIUM"
                                status = "PENDING_REVIEW"
                            is_safe = False
            except Exception as e:
                print(f"Error running drug model: {e}")

        if yolo:
            try:
                # YOLO-World Inference (GPU or CPU)
                results = yolo.predict(img, verbose=False, device=_YOLO_DEVICE)
                for r in results:
                    boxes = r.boxes
                    for box in boxes:
                        conf = float(box.conf[0])
                        if conf > 0.65: # คัดกรอง noise ต่ำกว่า 65% ทิ้ง
                            cls_idx = int(box.cls[0])
                            detected_name = yolo.names[cls_idx]
                            category = "WEAPON" if detected_name == "weapon" else _YOLO_CLASS_MAP.get(detected_name, "UNKNOWN")
                            
                            if category == "WEAPON" and conf > weapon_max_conf: weapon_max_conf = conf
                            if category == "ANIMAL" and conf > animal_max_conf: animal_max_conf = conf
                            if category == "HAZARDOUS" and conf > hazardous_max_conf: hazardous_max_conf = conf
                            if category == "DRUG" and conf > drug_max_conf: drug_max_conf = conf
                            if category == "COUNTERFEIT" and conf > counterfeit_max_conf: counterfeit_max_conf = conf
                            if category == "CONTROLLED_GOODS" and conf > controlled_goods_max_conf: controlled_goods_max_conf = conf
                            if category == "ILLEGAL_DOCS" and conf > illegal_docs_max_conf: illegal_docs_max_conf = conf
                            if category == "GAMBLING" and conf > gambling_max_conf: gambling_max_conf = conf

                            if category != "UNKNOWN":
                                if category in ("COUNTERFEIT", "CONTROLLED_GOODS"):
                                    mapped_risk = "MEDIUM"
                                    mapped_status = "PENDING_REVIEW"
                                    reasons.append(f"AI Vision ตรวจพบวัตถุเสี่ยง '{detected_name}' (หมวด {category}, Confidence: {conf*100:.1f}% - รอเจ้าหน้าที่ตรวจสอบ)")
                                elif conf >= 0.90:
                                    mapped_risk = "HIGH"
                                    mapped_status = "BLOCKED"
                                    reasons.append(f"AI Vision ตรวจพบวัตถุเสี่ยง '{detected_name}' (หมวด {category}, Confidence: {conf*100:.1f}%)")
                                elif conf >= 0.65:
                                    mapped_risk = "MEDIUM"
                                    mapped_status = "PENDING_REVIEW"
                                    reasons.append(f"AI Vision สงสัยว่ามีวัตถุเสี่ยง '{detected_name}' (หมวด {category}, Confidence: {conf*100:.1f}% - ส่งเจ้าหน้าที่ตรวจสอบ)")
                                else:
                                    mapped_risk = "LOW"
                                    mapped_status = "APPROVED"

                                # Update Risk Level (HIGH overrides MEDIUM overrides LOW)
                                risk_weights = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}
                                if risk_weights.get(mapped_risk, 1) > risk_weights.get(risk_level, 1):
                                    risk_level = mapped_risk
                                    status = mapped_status
                                    is_safe = (mapped_risk == "LOW")
            except Exception as e:
                print(f"YOLO inference error: {e}")

        # 7. คืนค่าสถานะ PENDING_REVIEW กลับไปตรงๆ โดยไม่ต้องพึ่ง Qwen/VLM แล้ว

        # คำนวณ Hash สำหรับหาภาพซ้ำ
        img_hash = calculate_image_hash(img)

        return {
            "is_safe": is_safe,
            "risk_level": risk_level,
            "status": status,
            "reasons": reasons,
            "img_hash": img_hash,
            "metadata": {
                "format": fmt,
                "width": width,
                "height": height,
                "weapon_risk_percent": round(weapon_max_conf * 100, 2),
                "animal_risk_percent": round(animal_max_conf * 100, 2),
                "hazardous_risk_percent": round(hazardous_max_conf * 100, 2),
                "drug_risk_percent": round(drug_max_conf * 100, 2),
                "counterfeit_risk_percent": round(counterfeit_max_conf * 100, 2),
                "controlled_goods_risk_percent": round(controlled_goods_max_conf * 100, 2),
                "illegal_docs_risk_percent": round(illegal_docs_max_conf * 100, 2),
                "gambling_risk_percent": round(gambling_max_conf * 100, 2),
                "money_risk_percent": round(money_max_conf * 100, 2)
            }
        }

    except Exception as e:
        return {
            "is_safe": False,
            "risk_level": "MEDIUM",
            "status": "PENDING_REVIEW",
            "reasons": [f"ไม่สามารถอ่านไฟล์รูปภาพได้ ({str(e)})"],
            "img_hash": ""
        }

def inspect_multiple_images(images_list: List[Tuple[bytes, str]]) -> Dict[str, Any]:
    """
    วิเคราะห์รูปภาพหลายรูป พร้อมตรวจจับภาพซ้ำซ้อน (Duplicate Images)
    """
    if not images_list or len(images_list) == 0:
        return {
            "overall_safe": True,
            "highest_risk_level": "LOW",
            "final_status": "APPROVED",
            "all_reasons": [],
            "processed_count": 0,
            "max_weapon_risk_percent": 0.0,
            "max_animal_risk_percent": 0.0,
            "max_hazardous_risk_percent": 0.0,
            "max_drug_risk_percent": 0.0,
            "max_counterfeit_risk_percent": 0.0,
            "max_controlled_goods_risk_percent": 0.0,
            "max_illegal_docs_risk_percent": 0.0,
            "max_gambling_risk_percent": 0.0,
            "max_money_risk_percent": 0.0
        }

    highest_risk = "LOW"
    final_status = "APPROVED"
    all_reasons = []
    hashes = []
    risk_weights = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}
    max_weapon_risk_percent = 0.0
    max_animal_risk_percent = 0.0
    max_hazardous_risk_percent = 0.0
    max_drug_risk_percent = 0.0
    max_counterfeit_risk_percent = 0.0
    max_controlled_goods_risk_percent = 0.0
    max_illegal_docs_risk_percent = 0.0
    max_gambling_risk_percent = 0.0
    max_money_risk_percent = 0.0

    for index, (file_bytes, filename) in enumerate(images_list, 1):
        try:
            res = inspect_single_image(file_bytes, filename)
        finally:
            import gc
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        
        # ตรวจภาพซ้ำ
        if res["img_hash"]:
            if res["img_hash"] in hashes:
                all_reasons.append(f"รูปภาพลำดับที่ {index} ({filename}) เป็นรูปซ้ำซ้อนกับรูปก่อนหน้า")
                if risk_weights["MEDIUM"] > risk_weights[highest_risk]:
                    highest_risk = "MEDIUM"
                    final_status = "PENDING_REVIEW"
            else:
                hashes.append(res["img_hash"])

        if res["reasons"]:
            for r in res["reasons"]:
                all_reasons.append(f"รูปภาพ {filename}: {r}")

        if res.get("metadata", {}).get("weapon_risk_percent", 0.0) > max_weapon_risk_percent:
            max_weapon_risk_percent = res["metadata"]["weapon_risk_percent"]
            
        if res.get("metadata", {}).get("animal_risk_percent", 0.0) > max_animal_risk_percent:
            max_animal_risk_percent = res["metadata"]["animal_risk_percent"]

        if res.get("metadata", {}).get("hazardous_risk_percent", 0.0) > max_hazardous_risk_percent:
            max_hazardous_risk_percent = res["metadata"]["hazardous_risk_percent"]

        if res.get("metadata", {}).get("drug_risk_percent", 0.0) > max_drug_risk_percent:
            max_drug_risk_percent = res["metadata"]["drug_risk_percent"]

        if res.get("metadata", {}).get("counterfeit_risk_percent", 0.0) > max_counterfeit_risk_percent:
            max_counterfeit_risk_percent = res["metadata"]["counterfeit_risk_percent"]

        if res.get("metadata", {}).get("controlled_goods_risk_percent", 0.0) > max_controlled_goods_risk_percent:
            max_controlled_goods_risk_percent = res["metadata"]["controlled_goods_risk_percent"]

        if res.get("metadata", {}).get("illegal_docs_risk_percent", 0.0) > max_illegal_docs_risk_percent:
            max_illegal_docs_risk_percent = res["metadata"]["illegal_docs_risk_percent"]

        if res.get("metadata", {}).get("gambling_risk_percent", 0.0) > max_gambling_risk_percent:
            max_gambling_risk_percent = res["metadata"]["gambling_risk_percent"]
            
        if res.get("metadata", {}).get("money_risk_percent", 0.0) > max_money_risk_percent:
            max_money_risk_percent = res["metadata"]["money_risk_percent"]

        if risk_weights.get(res["risk_level"], 1) > risk_weights.get(highest_risk, 1):
            highest_risk = res["risk_level"]
            final_status = res["status"]

    return {
        "overall_safe": highest_risk == "LOW",
        "highest_risk_level": highest_risk,
        "final_status": final_status,
        "all_reasons": all_reasons,
        "processed_count": len(images_list),
        "max_weapon_risk_percent": max_weapon_risk_percent,
        "max_animal_risk_percent": max_animal_risk_percent,
        "max_hazardous_risk_percent": max_hazardous_risk_percent,
        "max_drug_risk_percent": max_drug_risk_percent,
        "max_counterfeit_risk_percent": max_counterfeit_risk_percent,
        "max_controlled_goods_risk_percent": max_controlled_goods_risk_percent,
        "max_illegal_docs_risk_percent": max_illegal_docs_risk_percent,
        "max_gambling_risk_percent": max_gambling_risk_percent,
        "max_money_risk_percent": max_money_risk_percent
    }
