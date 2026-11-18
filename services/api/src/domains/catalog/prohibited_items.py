from typing import Dict, List, Optional

PROHIBITED_CATEGORIES: List[Dict] = [
    {
        "code": "WEAPONS",
        "name_th": "อาวุธ",
        "name_en": "Weapons & Ammunition",
        "examples": "ปืน, กระสุน, มีดผิดกฎหมาย, อุปกรณ์ดัดแปลงอาวุธ",
        "keywords": [
            "ปืน", "อาวุธปืน", "ปืนเถื่อน", "แบลงค์กัน", "บีบีกันดัดแปลง",
            "กระสุน", "ลูกกระสุน", "ลูกปืน", "แม็กกาซีนปืน", "ลำกล้องปืน",
            "มีดผิดกฎหมาย", "มีดพกต้องห้าม", "สนับมือ", "ช็อตไฟฟ้า",
            "สเปรย์พริกไทย", "ดัดแปลงอาวุธ", "ไซเลนเซอร์", "เก็บเสียงปืน",
            "firearm", "pistol", "rifle", "shotgun", "ammunition", "ammo",
            "bullet", "silencer", "brass knuckle", "stun gun", "illegal weapon",
        ],
        "allow_exceptions": ["ปืนกาว", "ปืนยิงกาว", "ปืนฉีดน้ำ", "ปืนนวด"],
    },
    {
        "code": "DRUGS",
        "name_th": "ยาเสพติด",
        "name_en": "Drugs & Narcotics",
        "examples": "สารเสพติด, อุปกรณ์เกี่ยวข้อง",
        "keywords": [
            "ยาเสพติด", "สารเสพติด", "ยาบ้า", "ยาไอซ์", "กัญชา", "ช่อดอกกัญชา",
            "กระท่อม", "น้ำท่อม", "ยาเค", "เคตามีน", "เฮโรอีน", "โคเคน", "ยาอี",
            "บ้องกัญชา", "อุปกรณ์เสพยา", "บุหรี่ไฟฟ้า", "น้ำยาบุหรี่ไฟฟ้า",
            "narcotic", "methamphetamine", "cocaine", "heroin", "cannabis",
            "marijuana", "ketamine", "ecstasy", "drug paraphernalia",
        ],
        "allow_exceptions": [],
    },
    {
        "code": "COUNTERFEIT",
        "name_th": "สินค้าละเมิดลิขสิทธิ์",
        "name_en": "Counterfeit & Pirated Goods",
        "examples": "กระเป๋าแบรนด์ปลอม, รองเท้า Fake, Software เถื่อน",
        "keywords": [
            "ของปลอม", "แบรนด์ปลอม", "กระเป๋าปลอม", "กระเป๋าแบรนด์ปลอม",
            "รองเท้าปลอม", "นาฬิกาปลอม", "เกรดเอ", "เกรดมิลเลอร์",
            "ก็อปเกรด", "ก๊อปปี้", "งานป้ายปลอม", "ซอฟต์แวร์เถื่อน",
            "โปรแกรมเถื่อน", "software เถื่อน", "คีย์เถื่อน", "ละเมิดลิขสิทธิ์",
            "counterfeit", "replica", "knockoff", "pirated", "cracked software",
            "warez", "keygen", "bootleg", "รองเท้า fake", "งาน fake",
        ],
        "allow_exceptions": [],
    },
    {
        "code": "CONTROLLED_GOODS",
        "name_th": "สินค้าควบคุม",
        "name_en": "Controlled Medical & Pharmaceutical Goods",
        "examples": "ยา, เวชภัณฑ์บางประเภท",
        "keywords": [
            "ยาอันตราย", "ยาควบคุม", "ยาปฏิชีวนะ", "ยาแก้อักเสบ", "ยานอนหลับ",
            "ยาลดความอ้วน", "ยาสอด", "ยาทำแท้ง", "เวชภัณฑ์", "เข็มฉีดยา",
            "ฟิลเลอร์", "โบท็อกซ์", "กลูต้าฉีด", "ยาไม่มี อย", "ขายยา",
            "ยาแก้ปวด", "ยาเม็ด", "prescription drug", "controlled medicine",
            "antibiotic", "sleeping pill", "steroid", "botox", "syringe",
        ],
        "allow_exceptions": [],
    },
    {
        "code": "WILDLIFE",
        "name_th": "สัตว์/สิ่งมีชีวิต",
        "name_en": "Protected Wildlife & Live Animals",
        "examples": "สัตว์ป่าคุ้มครอง, สัตว์ผิดกฎหมาย",
        "keywords": [
            "สัตว์ป่า", "สัตว์ป่าคุ้มครอง", "สัตว์สงวน", "สัตว์ผิดกฎหมาย",
            "งาช้าง", "นอแรด", "เขาสัตว์", "หนังเสือ", "ซากสัตว์ป่า",
            "นกกรงหัวจุก", "เต่าดาว", "protected wildlife", "endangered species",
            "ivory", "rhino horn", "illegal animal", "wildlife trafficking",
        ],
        "allow_exceptions": [],
    },
    {
        "code": "CURRENCY_DOCUMENTS",
        "name_th": "เงิน/เอกสาร",
        "name_en": "Counterfeit Currency & Official Documents",
        "examples": "ธนบัตรปลอม, บัตรประชาชน, เอกสารราชการ",
        "keywords": [
            "ธนบัตรปลอม", "แบงค์ปลอม", "เงินปลอม", "บัตรประชาชน",
            "พาสปอร์ตปลอม", "หนังสือเดินทางปลอม", "ใบขับขี่ปลอม",
            "วุฒิการศึกษาปลอม", "เอกสารราชการ", "โฉนดปลอม",
            "ทะเบียนรถปลอม", "บัญชีม้า", "counterfeit money", "fake banknote",
            "fake id", "national id", "forged document", "government document",
        ],
        "allow_exceptions": [],
    },
    {
        "code": "GAMBLING",
        "name_th": "การพนัน",
        "name_en": "Gambling Equipment & Illegal Lotteries",
        "examples": "อุปกรณ์พนัน, หวยผิดกฎหมาย",
        "keywords": [
            "อุปกรณ์พนัน", "อุปกรณ์การพนัน", "ไพ่พนัน", "ไฮโล",
            "ลูกเต๋าโกง", "โต๊ะพนัน", "ตู้สล็อต", "หวยเถื่อน",
            "หวยใต้ดิน", "หวยผิดกฎหมาย", "เว็บพนัน", "ชิปพนัน",
            "gambling", "slot machine", "rigged dice", "illegal lottery",
            "casino chip", "betting equipment",
        ],
        "allow_exceptions": [],
    },
    {
        "code": "HAZARDOUS",
        "name_th": "สินค้าอันตราย",
        "name_en": "Hazardous Materials & Explosives",
        "examples": "สารเคมี, วัตถุระเบิด",
        "keywords": [
            "วัตถุระเบิด", "ลูกระเบิด", "ดินปืน", "ดอกไม้ไฟ",
            "สารเคมีอันตราย", "สารพิษ", "กรดเข้มข้น", "ไซยาไนด์",
            "กัมมันตรังสี", "วัตถุไวไฟ", "explosive", "gunpowder",
            "fireworks", "hazardous chemical", "cyanide", "toxic chemical",
            "radioactive",
        ],
        "allow_exceptions": [],
    },
]


def check_prohibited_listing(
    title: str,
    description: str = "",
    brand: str = "",
    model: str = "",
) -> Optional[Dict[str, str]]:
    """
    Screen product text against the 8 prohibited marketplace item categories.
    Returns violation details dict if blocked, or None if allowed.
    """
    combined = f"{title} {description} {brand} {model}".lower()
    if not combined.strip():
        return None

    for cat in PROHIBITED_CATEGORIES:
        cleaned = combined
        for exc in cat.get("allow_exceptions", []):
            cleaned = cleaned.replace(exc.lower(), "")

        for kw in cat["keywords"]:
            if kw.lower() in cleaned:
                return {
                    "category_code": cat["code"],
                    "category_th": cat["name_th"],
                    "category_en": cat["name_en"],
                    "matched_keyword": kw,
                    "examples": cat["examples"],
                    "message": (
                        f"ไม่อนุญาตให้ลงขายสินค้าต้องห้าม หมวด '{cat['name_th']}' ({cat['name_en']}) "
                        f"— ตรวจพบคำต้องห้าม: '{kw}' (ตัวอย่างที่ห้ามขาย: {cat['examples']})"
                    ),
                }

    return None
