import asyncio
import uuid
from sqlalchemy import select
from services.api.src.core.database import AsyncSessionLocal
from services.api.src.models.user import User
from services.api.src.models.product import Category, ProductCondition, Product, ProductImage, ProductAttribute

async def seed_popular_search_products():
    async with AsyncSessionLocal() as session:
        # Get seller
        res = await session.execute(select(User).where(User.email == "seller.somchai@example.com"))
        seller = res.scalars().first()
        if not seller:
            print("Seller not found")
            return

        # Fetch categories and conditions
        cat_res = await session.execute(select(Category))
        categories = {c.slug: c for c in cat_res.scalars().all()}

        cond_res = await session.execute(select(ProductCondition))
        conditions = {c.code: c for c in cond_res.scalars().all()}

        target_products = [
            {
                "title": "Sony A7 IV Mirrorless Camera Body (ILCE-7M4) สภาพสวยเหมือนใหม่",
                "category_slug": "cameras",
                "condition_code": "LIKE_NEW",
                "price": 59900.0,
                "original_price": 82990.0,
                "description": (
                    "ขายกล้องฟูลเฟรม Sony A7 IV (Sony A7M4 / Sony A7) ชัตเตอร์น้อยเพียง 3,200 ครั้ง "
                    "สภาพสวย 99% ไม่มีรอยตกหล่น เซนเซอร์ใสไร้ฝุ่น อุปกรณ์ครบกล่อง สายสะพายแท้ ที่ชาร์จ "
                    "แบตเตอรี่แท้ 2 ก้อน ประกันศูนย์ไทยเหลือถึงปี 2027 พร้อมส่งด่วน Escrow ปลอดภัย 100%"
                ),
                "image_url": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=1000&auto=format&fit=crop",
                "location_province": "Bangkok",
                "location_district": "Pathum Wan",
                "attributes": [
                    ("Resolution", "33 MP Full-Frame"),
                    ("Shutter Count", "3,200"),
                    ("Warranty", "Thai Center until 2027"),
                ]
            },
            {
                "title": "Rolex Submariner Date 41mm Black Ceramic (Ref. 126610LN) Full Set",
                "category_slug": "fashion",
                "condition_code": "LIKE_NEW",
                "price": 435000.0,
                "original_price": 480000.0,
                "description": (
                    "นาฬิกา Rolex Submariner Date ขอบเซรามิกสีดำ (Black Cerachrom) ขนาด 41mm "
                    "สภาพสวยนางฟ้า 98% ขนแมวน้อยมาก กระจกแซฟไฟร์ไร้รอย อุปกรณ์ครบ Full Set กล่องใน กล่องนอก "
                    "คู่มือ ข้อสายครบ การ์ดเขียวประกันศูนย์ถึงปี 2028 นัดตรวจเช็ค Expert Watch ได้ หรือทำรายการผ่าน Escrow มั่นใจเงินไม่สูญหาย"
                ),
                "image_url": "https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?w=1000&auto=format&fit=crop",
                "location_province": "Bangkok",
                "location_district": "Watthana",
                "attributes": [
                    ("Brand", "Rolex"),
                    ("Model", "Submariner Date 126610LN"),
                    ("Case Size", "41 mm"),
                ]
            },
            {
                "title": "MacBook Air 13-inch (M2 Chip, 8GB, 256GB) Midnight สีมิดไนท์",
                "category_slug": "computers",
                "condition_code": "LIKE_NEW",
                "price": 27900.0,
                "original_price": 34900.0,
                "description": (
                    "แมคบุ๊กแอร์ MacBook Air ชิป M2 เครื่องศูนย์ไทยแท้ คีย์บอร์ดไทย-อังกฤษ สภาพ 99% "
                    "ไร้รอยตกหล่น แบตเตอรี่รอบชาร์จ 18 ครั้ง สุขภาพแบต 100% เต็ม หัวชาร์จ MagSafe สายถักครบ "
                    "กล่องเดิมครบ ซื้อไปใช้งานต่อได้ทันที"
                ),
                "image_url": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=1000&auto=format&fit=crop",
                "location_province": "Chiang Mai",
                "location_district": "Mueang",
                "attributes": [
                    ("Chip", "Apple M2 (8-core CPU / 8-core GPU)"),
                    ("Memory", "8GB Unified Memory"),
                    ("Storage", "256GB SSD"),
                ]
            },
            {
                "title": "Fujifilm X-T4 Mirrorless Camera Body (Black) กล้องฟูจิสภาพดี",
                "category_slug": "cameras",
                "condition_code": "GOOD",
                "price": 34500.0,
                "original_price": 52900.0,
                "description": (
                    "กล้องมิลเลอร์เลส Fujifilm X-T4 บอดี้สีดำ การทำงาน 100% เต็ม มีรอยใช้งานทั่วไปเล็กน้อยตามขอบ "
                    "ระบบกันสั่น IBIS 6.5 stops ฟิล์มซิมูเลชันครบทุกโปรไฟล์ อุปกรณ์ครบ แบตเตอรี่ NP-W235 2 ก้อน "
                    "แท่นชาร์จคู่ และสายคล้องคอ"
                ),
                "image_url": "https://images.unsplash.com/photo-1502920917128-1aa500764cbd?w=1000&auto=format&fit=crop",
                "location_province": "Phuket",
                "location_district": "Mueang",
                "attributes": [
                    ("Sensor", "26.1MP X-Trans CMOS 4"),
                    ("Video", "4K 60p 10-bit"),
                ]
            },
            {
                "title": "Apple iPad Pro 11-inch (M2, 128GB Wi-Fi) Space Gray สภาพสวยไร้รอย",
                "category_slug": "mobile-phones",
                "condition_code": "LIKE_NEW",
                "price": 21900.0,
                "original_price": 32900.0,
                "description": (
                    "ไอแพดโปร iPad Pro 11 นิ้ว ชิป M2 (128GB Wi-Fi) สี Space Gray สภาพสวยเหมือนแกะกล่อง "
                    "จอ ProMotion 120Hz ไหลลื่น ลำโพง 4 ตัวเสียงกระหึ่ม แบตเตอรี่ 98% ใช้งานน้อยมาก ติดฟิล์มกระจก Focus แล้ว "
                    "แถมเคสแม่เหล็กอย่างดี กล่องและอะแดปเตอร์แท้ครบ"
                ),
                "image_url": "https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=1000&auto=format&fit=crop",
                "location_province": "Bangkok",
                "location_district": "Bang Na",
                "attributes": [
                    ("Chip", "Apple M2"),
                    ("Capacity", "128GB"),
                    ("Display", "11-inch Liquid Retina ProMotion"),
                ]
            }
        ]

        for p_data in target_products:
            # Check if title already exists
            existing_p = await session.execute(select(Product).where(Product.title.like(f"%{p_data['title'][:25]}%")))
            prod = existing_p.scalars().first()
            if prod:
                prod.status = "ACTIVE"
                prod.title = p_data["title"]
                prod.description = p_data["description"]
                prod.price = p_data["price"]
                prod.original_price = p_data["original_price"]
                print(f"Updated existing product: {prod.title}")
            else:
                cat = categories.get(p_data["category_slug"])
                cond = conditions.get(p_data["condition_code"])
                new_prod = Product(
                    seller_id=seller.id,
                    category_id=cat.id if cat else list(categories.values())[0].id,
                    condition_id=cond.id if cond else list(conditions.values())[0].id,
                    title=p_data["title"],
                    description=p_data["description"],
                    price=p_data["price"],
                    original_price=p_data["original_price"],
                    status="ACTIVE",
                    location_province=p_data["location_province"],
                    location_district=p_data["location_district"],
                    is_negotiable=True,
                    view_count=85,
                )
                session.add(new_prod)
                await session.flush()

                session.add(
                    ProductImage(
                        product_id=new_prod.id,
                        image_url=p_data["image_url"],
                        thumbnail_url=p_data["image_url"].replace("w=1000", "w=300"),
                        phash="1010101010101010",
                        is_primary=True,
                    )
                )

                for k, v in p_data["attributes"]:
                    session.add(
                        ProductAttribute(
                            product_id=new_prod.id,
                            attribute_key=k,
                            attribute_value=v,
                        )
                    )
                print(f"Created new product: {new_prod.title}")

        await session.commit()
        print("✅ Finished seeding search target products!")

if __name__ == "__main__":
    asyncio.run(seed_popular_search_products())

