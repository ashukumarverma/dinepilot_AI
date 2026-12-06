"""Idempotent seed script for DinePilot AI (Phase 0 demo dataset).

Run from `backend/`:
    python -m app.db.seed
"""

import asyncio
from datetime import time
from decimal import Decimal

from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import configure_logging, get_logger
from app.db.models import (
    Branch,
    BranchHours,
    BranchMenuItem,
    DietaryType,
    MenuCategory,
    MenuItem,
    Restaurant,
    SpiceLevel,
    Table,
    User,
    UserRole,
)
from app.db.session import AsyncSessionLocal

logger = get_logger(__name__)
password_hasher = PasswordHash.recommended()

SEED_BRANCHES = [
    {
        "name": "Connaught Place",
        "code": "CP-01",
        "phone": "+91-11-4000-1101",
        "address": "Block B, Inner Circle, Connaught Place",
        "city": "New Delhi",
    },
    {
        "name": "Bandra West",
        "code": "BW-02",
        "phone": "+91-22-4000-2202",
        "address": "16th Road, Pali Hill, Bandra West",
        "city": "Mumbai",
    },
]

# 15 tables per branch across indoor, patio, and private zones
SEED_TABLES_TEMPLATE = [
    ("T1", "indoor", 1, 2),
    ("T2", "indoor", 1, 2),
    ("T3", "indoor", 2, 4),
    ("T4", "indoor", 2, 4),
    ("T5", "indoor", 2, 4),
    ("T6", "indoor", 2, 4),
    ("T7", "indoor", 4, 6),
    ("T8", "indoor", 4, 6),
    ("T9", "patio", 1, 2),
    ("T10", "patio", 2, 4),
    ("T11", "patio", 2, 4),
    ("T12", "patio", 4, 6),
    ("VIP-1", "private", 4, 8),
    ("VIP-2", "private", 6, 10),
    ("BAR-1", "bar", 1, 2),
]

SEED_CATEGORIES = [
    ("Starters", "स्टार्टर्स", "Appetizers & tandoor grills", 1),
    ("Main Course", "मेन कोर्स", "Signature curries & dals", 2),
    ("Breads & Rice", "रोटी और चावल", "Naan, rotis & biryanis", 3),
    ("Beverages", "पेय पदार्थ", "Lassi, coolers & chai", 4),
    ("Desserts", "मिठाई", "Traditional Indian sweets", 5),
]

# 26 bilingual dishes with structured ingredients & allergens
SEED_MENU_ITEMS = [
    # Starters (6)
    (
        "Starters",
        "Paneer Tikka",
        "पनीर टिक्का",
        "Char-grilled cottage cheese marinated in spiced yogurt.",
        "320.00",
        18,
        DietaryType.VEG,
        True,
        SpiceLevel.MEDIUM,
        ["paneer", "yogurt", "bell_pepper", "onion", "spices"],
        ["dairy"],
    ),
    (
        "Starters",
        "Hara Bhara Kabab",
        "हरा भरा कबाब",
        "Spinach, green pea and potato patties with mint chutney.",
        "280.00",
        15,
        DietaryType.VEGAN,
        True,
        SpiceLevel.MILD,
        ["spinach", "green_peas", "potato", "ginger"],
        [],
    ),
    (
        "Starters",
        "Jain Crispy Corn",
        "जैन क्रिस्पी कॉर्न",
        "Wok-tossed sweet corn without onion or garlic.",
        "260.00",
        12,
        DietaryType.JAIN,
        False,
        SpiceLevel.MILD,
        ["sweet_corn", "corn_flour", "black_pepper", "coriander"],
        [],
    ),
    (
        "Starters",
        "Tandoori Chicken Half",
        "तंदूरी चिकन",
        "Classic bone-in chicken roasted in clay oven.",
        "420.00",
        22,
        DietaryType.NON_VEG,
        True,
        SpiceLevel.MEDIUM,
        ["chicken", "yogurt", "lemon", "kashmiri_chili"],
        ["dairy"],
    ),
    (
        "Starters",
        "Amritsari Fish Tikka",
        "अमृतसरी फिश टिक्का",
        "Ajwain-spiced river sole fillets grilled to perfection.",
        "460.00",
        20,
        DietaryType.NON_VEG,
        True,
        SpiceLevel.MEDIUM,
        ["fish", "carom_seeds", "gram_flour", "yogurt"],
        ["fish", "dairy"],
    ),
    (
        "Starters",
        "Peanut Masala Crunch",
        "पीनट मसाला",
        "Roasted peanuts tossed with tomato, coriander, and chaat spice.",
        "190.00",
        8,
        DietaryType.VEGAN,
        True,
        SpiceLevel.MEDIUM,
        ["peanuts", "tomato", "coriander", "lemon"],
        ["peanuts"],
    ),
    # Main Course (7)
    (
        "Main Course",
        "Dal Makhani",
        "दाल मखनी",
        "Slow-simmered black lentils finished with butter and cream.",
        "360.00",
        15,
        DietaryType.VEG,
        True,
        SpiceLevel.MILD,
        ["black_lentils", "butter", "cream", "tomato", "ginger"],
        ["dairy"],
    ),
    (
        "Main Course",
        "Shahi Paneer",
        "शाही पनीर",
        "Cottage cheese in a rich cashew and tomato gravy.",
        "390.00",
        18,
        DietaryType.VEG,
        True,
        SpiceLevel.MILD,
        ["paneer", "cashew", "tomato", "cream", "cardamom"],
        ["dairy", "tree_nuts"],
    ),
    (
        "Main Course",
        "Butter Chicken",
        "बटर चिकन",
        "Tandoori chicken simmered in velvety tomato-cashew butter sauce.",
        "450.00",
        20,
        DietaryType.NON_VEG,
        True,
        SpiceLevel.MILD,
        ["chicken", "tomato", "butter", "cream", "cashew"],
        ["dairy", "tree_nuts"],
    ),
    (
        "Main Course",
        "Palak Paneer",
        "पालक पनीर",
        "Fresh spinach puree cooked with soft paneer cubes.",
        "370.00",
        16,
        DietaryType.VEG,
        True,
        SpiceLevel.MILD,
        ["spinach", "paneer", "garlic", "cumin", "cream"],
        ["dairy"],
    ),
    (
        "Main Course",
        "Jain Dal Tadka",
        "जैन दाल तड़का",
        "Yellow lentils tempered with cumin and ghee (no onion/garlic).",
        "310.00",
        14,
        DietaryType.JAIN,
        True,
        SpiceLevel.MILD,
        ["toor_dal", "ghee", "cumin", "tomato"],
        ["dairy"],
    ),
    (
        "Main Course",
        "Chana Masala",
        "चना मसाला",
        "Tangy spiced chickpeas cooked homestyle without dairy.",
        "310.00",
        15,
        DietaryType.VEGAN,
        True,
        SpiceLevel.MEDIUM,
        ["chickpeas", "tomato", "onion", "coriander", "amchur"],
        [],
    ),
    (
        "Main Course",
        "Mutton Rogan Josh",
        "मटन रोगन जोश",
        "Kashmiri braised lamb curry with fennel and saffron.",
        "540.00",
        25,
        DietaryType.NON_VEG,
        True,
        SpiceLevel.HOT,
        ["lamb", "yogurt", "fennel", "kashmiri_chili", "ghee"],
        ["dairy"],
    ),
    # Breads & Rice (5)
    (
        "Breads & Rice",
        "Butter Naan",
        "बटर नान",
        "Soft tandoor flatbread brushed with melted butter.",
        "85.00",
        8,
        DietaryType.VEG,
        False,
        SpiceLevel.NONE,
        ["refined_wheat_flour", "yogurt", "butter"],
        ["gluten", "dairy"],
    ),
    (
        "Breads & Rice",
        "Garlic Naan",
        "गार्लिक नान",
        "Tandoor naan topped with roasted garlic and coriander.",
        "95.00",
        8,
        DietaryType.VEG,
        False,
        SpiceLevel.NONE,
        ["refined_wheat_flour", "garlic", "butter", "coriander"],
        ["gluten", "dairy"],
    ),
    (
        "Breads & Rice",
        "Tandoori Roti",
        "तंदूरी रोटी",
        "Whole wheat flatbread baked crisp in the clay oven.",
        "55.00",
        6,
        DietaryType.VEGAN,
        False,
        SpiceLevel.NONE,
        ["whole_wheat_flour", "water"],
        ["gluten"],
    ),
    (
        "Breads & Rice",
        "Jeera Rice",
        "जीरा राइस",
        "Fragrant aged basmati rice tempered with cumin.",
        "220.00",
        12,
        DietaryType.VEGAN,
        True,
        SpiceLevel.NONE,
        ["basmati_rice", "cumin", "oil"],
        [],
    ),
    (
        "Breads & Rice",
        "Hyderabadi Chicken Biryani",
        "चिकन बिरयानी",
        "Dum-cooked basmati rice layered with saffron chicken and raita.",
        "440.00",
        22,
        DietaryType.NON_VEG,
        True,
        SpiceLevel.MEDIUM,
        ["basmati_rice", "chicken", "yogurt", "mint", "cashew", "saffron"],
        ["dairy", "tree_nuts"],
    ),
    # Beverages (4)
    (
        "Beverages",
        "Sweet Mango Lassi",
        "मैंगो लस्सी",
        "Chilled Alphonso mango and yogurt smoothie.",
        "180.00",
        5,
        DietaryType.VEG,
        True,
        SpiceLevel.NONE,
        ["mango", "yogurt", "sugar", "cardamom"],
        ["dairy"],
    ),
    (
        "Beverages",
        "Fresh Lime Soda",
        "फ्रेश लाइम सोडा",
        "Sparkling lime refresher (sweet, salted, or mix).",
        "120.00",
        5,
        DietaryType.VEGAN,
        True,
        SpiceLevel.NONE,
        ["lime", "soda_water", "black_salt"],
        [],
    ),
    (
        "Beverages",
        "Masala Chai",
        "मसाला चाय",
        "Assam tea brewed with ginger, cardamom, and milk.",
        "90.00",
        6,
        DietaryType.VEG,
        True,
        SpiceLevel.NONE,
        ["tea_leaves", "milk", "ginger", "cardamom"],
        ["dairy"],
    ),
    (
        "Beverages",
        "Mint Chaas",
        "पुदीना छाछ",
        "Spiced buttermilk with roasted cumin and mint.",
        "110.00",
        5,
        DietaryType.VEG,
        True,
        SpiceLevel.NONE,
        ["buttermilk", "mint", "cumin"],
        ["dairy"],
    ),
    # Desserts (4)
    (
        "Desserts",
        "Gulab Jamun",
        "गुलाब जामुन",
        "Warm khoya dumplings soaked in rose-cardamom syrup.",
        "160.00",
        8,
        DietaryType.VEG,
        False,
        SpiceLevel.NONE,
        ["milk_solids", "wheat_flour", "sugar", "cardamom", "pistachio"],
        ["dairy", "gluten", "tree_nuts"],
    ),
    (
        "Desserts",
        "Rasmalai",
        "रसमलाई",
        "Soft cottage cheese patties in chilled saffron milk.",
        "190.00",
        8,
        DietaryType.VEG,
        True,
        SpiceLevel.NONE,
        ["paneer", "milk", "saffron", "almond", "pistachio"],
        ["dairy", "tree_nuts"],
    ),
    (
        "Desserts",
        "Kesar Pista Kulfi",
        "केसर पिस्ता कुल्फी",
        "Traditional dense saffron and pistachio ice cream.",
        "170.00",
        5,
        DietaryType.VEG,
        True,
        SpiceLevel.NONE,
        ["milk", "saffron", "pistachio", "cardamom"],
        ["dairy", "tree_nuts"],
    ),
    (
        "Desserts",
        "Warm Walnut Brownie",
        "वॉलनट ब्राउनी",
        "Fudgy dark chocolate brownie topped with roasted walnuts.",
        "230.00",
        10,
        DietaryType.EGG,
        False,
        SpiceLevel.NONE,
        ["chocolate", "egg", "butter", "wheat_flour", "walnuts"],
        ["egg", "dairy", "gluten", "tree_nuts"],
    ),
]


async def seed_database(session: AsyncSession) -> dict[str, int]:
    """Populate initial restaurant, branches, hours, tables, staff, and menu idempotently."""
    existing = await session.scalar(select(Restaurant).limit(1))
    if existing is not None:
        logger.info("seed_skipped", reason="Database already seeded")
        return {"seeded": 0}

    restaurant = Restaurant(
        name="SpiceCraft Kitchen",
        tagline="Modern Indian Dining — Powered by DinePilot AI",
        default_currency="INR",
        default_timezone="Asia/Kolkata",
        default_reservation_duration_min=90,
        max_ai_party_size=8,
        cancellation_cutoff_min=60,
        ai_supported_languages=["en", "hi"],
    )
    session.add(restaurant)
    await session.flush()

    branches: list[Branch] = []
    for b_data in SEED_BRANCHES:
        branch = Branch(restaurant_id=restaurant.id, **b_data)
        session.add(branch)
        await session.flush()
        branches.append(branch)

        # Weekly split-shift business hours (Lunch 12:00-15:30, Dinner 18:30-23:30)
        for dow in range(7):
            session.add(
                BranchHours(
                    branch_id=branch.id,
                    day_of_week=dow,
                    shift_name="lunch",
                    open_time=time(12, 0),
                    close_time=time(15, 30),
                )
            )
            session.add(
                BranchHours(
                    branch_id=branch.id,
                    day_of_week=dow,
                    shift_name="dinner",
                    open_time=time(18, 30),
                    close_time=time(23, 30),
                )
            )

        # 15 tables per branch
        for t_num, zone, min_cap, max_cap in SEED_TABLES_TEMPLATE:
            session.add(
                Table(
                    branch_id=branch.id,
                    table_number=t_num,
                    zone=zone,
                    min_capacity=min_cap,
                    max_capacity=max_cap,
                )
            )

    # 4 Staff Users (default dev password: "Password123!")
    dev_pw_hash = password_hasher.hash("Password123!")
    staff_users = [
        User(
            branch_id=None,
            full_name="Aarav Mehta (Owner)",
            email="owner@dinepilot.local",
            password_hash=dev_pw_hash,
            role=UserRole.OWNER,
        ),
        User(
            branch_id=branches[0].id,
            full_name="Priya Sharma (Manager)",
            email="manager@dinepilot.local",
            password_hash=dev_pw_hash,
            role=UserRole.MANAGER,
        ),
        User(
            branch_id=branches[0].id,
            full_name="Rohan Kapoor (Receptionist)",
            email="reception@dinepilot.local",
            password_hash=dev_pw_hash,
            role=UserRole.RECEPTIONIST,
        ),
        User(
            branch_id=branches[0].id,
            full_name="Chef Vikram Singh (Kitchen)",
            email="kitchen@dinepilot.local",
            password_hash=dev_pw_hash,
            role=UserRole.KITCHEN_STAFF,
        ),
    ]
    session.add_all(staff_users)

    # Menu categories + 26 bilingual items + per-branch availability
    category_map: dict[str, MenuCategory] = {}
    for name, name_hi, desc, sort_order in SEED_CATEGORIES:
        cat = MenuCategory(
            name=name, name_hi=name_hi, description=desc, sort_order=sort_order
        )
        session.add(cat)
        await session.flush()
        category_map[name] = cat

    for (
        cat_name,
        name,
        name_hi,
        desc,
        price,
        prep,
        dietary,
        gf,
        spice,
        ingredients,
        allergens,
    ) in SEED_MENU_ITEMS:
        item = MenuItem(
            category_id=category_map[cat_name].id,
            name=name,
            name_hi=name_hi,
            description=desc,
            base_price=Decimal(price),
            prep_time_min=prep,
            dietary_type=dietary,
            is_gluten_free=gf,
            spice_level=spice,
            ingredients=ingredients,
            allergens=allergens,
        )
        session.add(item)
        await session.flush()

        for branch in branches:
            session.add(
                BranchMenuItem(
                    branch_id=branch.id,
                    menu_item_id=item.id,
                    is_available=True,
                )
            )

    await session.commit()
    logger.info(
        "seed_completed",
        branches=len(branches),
        tables=len(branches) * len(SEED_TABLES_TEMPLATE),
        menu_items=len(SEED_MENU_ITEMS),
        staff_users=len(staff_users),
    )
    return {
        "seeded": 1,
        "branches": len(branches),
        "tables": len(branches) * len(SEED_TABLES_TEMPLATE),
        "menu_items": len(SEED_MENU_ITEMS),
        "staff_users": len(staff_users),
    }


async def main() -> None:
    configure_logging()
    async with AsyncSessionLocal() as session:
        await seed_database(session)


if __name__ == "__main__":
    asyncio.run(main())
