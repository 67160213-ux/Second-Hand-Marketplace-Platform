import asyncio
import uuid
from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from services.api.src.core.database import AsyncSessionLocal, Base, engine
from services.api.src.core.security import hash_password
from services.api.src.domains.ai.providers.local import LocalDeterministicAIProvider
from services.api.src.models.chat import Conversation, Message, Offer
from services.api.src.models.commerce import Cart, Wishlist
from services.api.src.models.product import (
    Category,
    Product,
    ProductAttribute,
    ProductCondition,
    ProductImage,
)
from services.api.src.models.user import User, UserProfile, UserRole


async def seed_database():
    """Populate database with rich mock data for local development."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        # Check if already seeded
        check_user = await session.execute(
            select(User).where(User.email == "admin@2handtoyou.org")
        )
        if check_user.scalar_one_or_none():
            print("Database already seeded. Skipping.")
            return

        print("Checking foundational taxonomy (Conditions & Categories)...")
        now = datetime.now(timezone.utc)

        # 1. Product Conditions
        existing_conds = (await session.execute(select(ProductCondition))).scalars().all()
        if not existing_conds:
            conditions = [
                ProductCondition(
                    code="NEW",
                    name_en="Brand New",
                    name_th="ของใหม่ มือหนึ่ง",
                    description_en="Unused, unopened item in original retail packaging with all accessories.",
                    description_th="สินค้าใหม่ ไม่ผ่านการใช้งาน บรรจุภัณฑ์เดิมครบถ้วน",
                ),
                ProductCondition(
                    code="LIKE_NEW",
                    name_en="Like New (Mint)",
                    name_th="สภาพเหมือนใหม่",
                    description_en="Barely used, zero scratches or cosmetic blemishes, perfect working order.",
                    description_th="ใช้งานน้อยมาก ไม่มีรอยขีดข่วน ทำงานสมบูรณ์ 100%",
                ),
                ProductCondition(
                    code="GOOD",
                    name_en="Good Condition",
                    name_th="สภาพดี",
                    description_en="Light cosmetic wear consistent with normal careful usage. Fully functional.",
                    description_th="มีร่องรอยการใช้งานตามปกติเล็กน้อย ทำงานได้ครบทุกฟังก์ชัน",
                ),
                ProductCondition(
                    code="FAIR",
                    name_en="Fair Condition",
                    name_th="สภาพพอใช้",
                    description_en="Noticeable wear, scratches or battery degradation, but functions as intended.",
                    description_th="มีรอยเห็นชัด หรือแบตเตอรี่เสื่อมตามกาลเวลา แต่ยังใช้งานได้",
                ),
                ProductCondition(
                    code="POOR",
                    name_en="For Parts / Repair",
                    name_th="ต้องซ่อม / สำหรับทำอะไหล่",
                    description_en="Significant defects or non-operational. Sold as-is for parts or refurbishment.",
                    description_th="เครื่องมีตำหนิหนัก หรือเปิดไม่ติด เหมาะสำหรับเป็นอะไหล่หรือช่างซ่อม",
                ),
            ]
            session.add_all(conditions)
            await session.flush()
        else:
            conditions = list(existing_conds)

        # 2. Categories
        existing_cats = (await session.execute(select(Category))).scalars().all()
        if not existing_cats:
            categories = [
                Category(
                    name_en="Electronics & Gadgets",
                    name_th="อิเล็กทรอนิกส์และอุปกรณ์ไอที",
                    slug="electronics",
                    icon_url="https://images.unsplash.com/photo-1519389950473-47ba0277781c",
                    display_order=1,
                ),
                Category(
                    name_en="Mobile Phones & Tablets",
                    name_th="โทรศัพท์มือถือและแท็บเล็ต",
                    slug="mobile-phones",
                    icon_url="https://images.unsplash.com/photo-1511707171634-5f897ff025a0",
                    display_order=2,
                ),
                Category(
                    name_en="Computers & Laptops",
                    name_th="คอมพิวเตอร์และโน้ตบุ๊ก",
                    slug="computers",
                    icon_url="https://images.unsplash.com/photo-1496181133206-80ce9b88a853",
                    display_order=3,
                ),
                Category(
                    name_en="Cameras & Photography",
                    name_th="กล้องและอุปกรณ์ถ่ายภาพ",
                    slug="cameras",
                    icon_url="https://images.unsplash.com/photo-1516035069371-29a1b244cc32",
                    display_order=4,
                ),
                Category(
                    name_en="Audio & Musical Instruments",
                    name_th="เครื่องเสียงและเครื่องดนตรี",
                    slug="audio-musical",
                    icon_url="https://images.unsplash.com/photo-1511671782779-c97d3d27a1d4",
                    display_order=5,
                ),
            ]
            session.add_all(categories)
            await session.flush()
        else:
            categories = list(existing_cats)

        cond_map = {c.code: c for c in conditions}
        cat_map = {c.slug: c for c in categories}

        print("Seeding role-based user accounts...")
        # 3. Users: Admin, Moderator, Seller, Buyer
        password_hash = hash_password("Password123!")

        # Admin
        admin = User(
            email="admin@2handtoyou.org",
            password_hash=password_hash,
            phone="+66810000001",
            status="ACTIVE",
            is_email_verified=True,
            pdpa_consent_at=now,
        )
        session.add(admin)
        await session.flush()
        session.add(UserRole(user_id=admin.id, role_name="ADMIN"))
        session.add(
            UserProfile(
                user_id=admin.id,
                display_name="System Administrator",
                province="Bangkok",
                district="Pathum Wan",
            )
        )

        # Moderator
        moderator = User(
            email="moderator@2handtoyou.org",
            password_hash=password_hash,
            phone="+66810000002",
            status="ACTIVE",
            is_email_verified=True,
            pdpa_consent_at=now,
        )
        session.add(moderator)
        await session.flush()
        session.add(UserRole(user_id=moderator.id, role_name="MODERATOR"))
        session.add(
            UserProfile(
                user_id=moderator.id,
                display_name="Safety Moderator",
                province="Bangkok",
                district="Bang Rak",
            )
        )

        # Verified Seller
        seller = User(
            email="seller.somchai@example.com",
            password_hash=password_hash,
            phone="+66819998877",
            status="ACTIVE",
            is_email_verified=True,
            pdpa_consent_at=now,
        )
        session.add(seller)
        await session.flush()
        session.add_all([
            UserRole(user_id=seller.id, role_name="SELLER"),
            UserRole(user_id=seller.id, role_name="BUYER"),
        ])
        session.add(
            UserProfile(
                user_id=seller.id,
                display_name="Somchai Tech Shop",
                province="Bangkok",
                district="Watthana",
                rating_average=4.95,
                rating_count=38,
            )
        )

        # Buyer
        buyer = User(
            email="buyer.alice@example.com",
            password_hash=password_hash,
            phone="+66823334455",
            status="ACTIVE",
            is_email_verified=True,
            pdpa_consent_at=now,
        )
        session.add(buyer)
        await session.flush()
        session.add_all([
            UserRole(user_id=buyer.id, role_name="BUYER"),
            UserRole(user_id=buyer.id, role_name="SELLER"),
        ])
        session.add(
            UserProfile(
                user_id=buyer.id,
                display_name="Alice Student",
                province="Chiang Mai",
                district="Mueang",
                rating_average=5.0,
                rating_count=6,
            )
        )
        session.add_all([
            Wishlist(user_id=buyer.id),
            Cart(user_id=buyer.id),
            Wishlist(user_id=seller.id),
            Cart(user_id=seller.id),
        ])

        print("Seeding sample product listings with perceptual image hashes...")
        # 4. Products
        cat_mobile = cat_map.get("mobile-phones", categories[1] if len(categories) > 1 else categories[0])
        cat_audio = cat_map.get("audio-musical", cat_map.get("electronics", categories[0]))
        cond_likenew = cond_map.get("LIKE_NEW", conditions[1] if len(conditions) > 1 else conditions[0])
        cond_new = cond_map.get("NEW", conditions[0])

        # Product 1: iPhone
        p1 = Product(
            seller_id=seller.id,
            category_id=cat_mobile.id,
            condition_id=cond_likenew.id,
            title="Apple iPhone 14 Pro Max 256GB Deep Purple (Like New)",
            description=(
                "Selling my pristine iPhone 14 Pro Max. Battery health is at 94%, never dropped, "
                "always kept in a Spigen case with tempered glass screen protector. Includes original box, "
                "USB-C to Lightning cable, and 2 extra unused screen protectors."
            ),
            price=26500.0,
            original_price=44900.0,
            status="ACTIVE",
            location_province="Bangkok",
            location_district="Watthana",
            is_negotiable=True,
            view_count=142,
        )
        session.add(p1)
        await session.flush()

        session.add(
            ProductImage(
                product_id=p1.id,
                image_url="https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=1000&auto=format&fit=crop",
                thumbnail_url="https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=300&auto=format&fit=crop",
                phash="a1b2c3d4e5f60718",
                is_primary=True,
            )
        )
        session.add_all([
            ProductAttribute(product_id=p1.id, attribute_key="Storage", attribute_value="256GB"),
            ProductAttribute(product_id=p1.id, attribute_key="Color", attribute_value="Deep Purple"),
            ProductAttribute(product_id=p1.id, attribute_key="Battery Health", attribute_value="94%"),
        ])

        # Product 2: Sony Headphones
        p2 = Product(
            seller_id=seller.id,
            category_id=cat_audio.id,
            condition_id=cond_new.id,
            title="Sony WH-1000XM5 Wireless Noise-Cancelling Headphones",
            description=(
                "Brand new sealed Sony WH-1000XM5 headphones in Silver. Received as a corporate gift, "
                "unopened and never used. Full manufacturer warranty valid until late 2027."
            ),
            price=8900.0,
            original_price=14990.0,
            status="ACTIVE",
            location_province="Bangkok",
            location_district="Watthana",
            is_negotiable=True,
            view_count=87,
        )
        session.add(p2)
        await session.flush()

        session.add(
            ProductImage(
                product_id=p2.id,
                image_url="https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=1000&auto=format&fit=crop",
                thumbnail_url="https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&auto=format&fit=crop",
                phash="f0e1d2c3b4a59687",
                is_primary=True,
            )
        )

        print("Seeding sample chat conversation & counter-offer...")
        conv = Conversation(
            product_id=p1.id,
            buyer_id=buyer.id,
            seller_id=seller.id,
            last_message_at=now,
        )
        session.add(conv)
        await session.flush()

        session.add_all([
            Message(
                conversation_id=conv.id,
                sender_id=buyer.id,
                content="Hello Khun Somchai! Is this iPhone still available? Can we meet at BTS Asok?",
                is_read=True,
            ),
            Message(
                conversation_id=conv.id,
                sender_id=seller.id,
                content="Hello Alice! Yes, it is still available. BTS Asok works great for me tomorrow afternoon.",
                is_read=True,
            ),
            Offer(
                conversation_id=conv.id,
                product_id=p1.id,
                buyer_id=buyer.id,
                offered_price=25000.0,
                status="PENDING",
                expires_at=now + timedelta(hours=24),
            ),
        ])

        await session.commit()
        print("✅ Database seeding successfully completed!")


if __name__ == "__main__":
    asyncio.run(seed_database())

