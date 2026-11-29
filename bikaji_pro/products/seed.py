from datetime import date
from decimal import Decimal
from products.models import Product, ProductBatch, ProductCategory


CATEGORIES_DATA = [
    {
        "name": "Bhujia",
        "description": "Traditional Bikaneri moth and gram flour bhujia in eligible Box and Packet packs.",
        "is_active": True,
    },
    {
        "name": "Namkeen Mixes",
        "description": "Savory blends, navratan mixtures, and khatta-meetha namkeen packs above ₹150.",
        "is_active": True,
    },
    {
        "name": "Dry Fruits & Roasted Nuts",
        "description": "Roasted cashews, almonds, and salted/masala dry fruit packs above ₹150.",
        "is_active": True,
    },
    {
        "name": "Party & Family Packs",
        "description": "Large family and gifting namkeen packs eligible for reward points.",
        "is_active": True,
    },
]

# Every item below uses BOX or PACKET packing and MRP strictly > ₹150.00
PRODUCTS_DATA = [
    {
        "category": "Bhujia",
        "name": "Bikaji Bikaneri Bhujia (1 kg)",
        "sku": "BKJ-BHUJIA-1KG",
        "packing": Product.PackingType.PACKET,
        "mrp": Decimal("350.00"),
        "reward_points": 50,
        "description": "Classic Bikaneri bhujia 1 kg family pack with MRP above ₹150.",
        "is_active": True,
    },
    {
        "category": "Bhujia",
        "name": "Bikaji Handmade Bikaneri Bhujia (500 g)",
        "sku": "BKJ-HMBHUJIA-500",
        "packing": Product.PackingType.BOX,
        "mrp": Decimal("200.00"),
        "reward_points": 30,
        "description": "Traditional handmade Bikaneri bhujia in a 500 g pack.",
        "is_active": True,
    },
    {
        "category": "Namkeen Mixes",
        "name": "Bikaji Sub Kuch Navratan Mix (1 kg)",
        "sku": "BKJ-NAVRATAN-1KG",
        "packing": Product.PackingType.PACKET,
        "mrp": Decimal("280.00"),
        "reward_points": 40,
        "description": "Navratan mixture of gram flour noodles, pulses, cornflakes, nuts, and raisins.",
        "is_active": True,
    },
    {
        "category": "Namkeen Mixes",
        "name": "Bikaji Tana Bana Khatta Meetha (1 kg)",
        "sku": "BKJ-TANABANA-1KG",
        "packing": Product.PackingType.PACKET,
        "mrp": Decimal("270.00"),
        "reward_points": 35,
        "description": "Sweet, tangy, and spicy khatta-meetha namkeen mixture in a 1 kg pack.",
        "is_active": True,
    },
    {
        "category": "Namkeen Mixes",
        "name": "Bikaji Kuch Kuch All-In-One (1 kg)",
        "sku": "BKJ-KUCHKUCH-1KG",
        "packing": Product.PackingType.PACKET,
        "mrp": Decimal("350.00"),
        "reward_points": 50,
        "description": "All-in-one namkeen blend of sev, pulses, cornflakes, and dry fruits.",
        "is_active": True,
    },
    {
        "category": "Dry Fruits & Roasted Nuts",
        "name": "Bikaji Roasted Cashews",
        "sku": "BKJ-RST-CASHEW",
        "packing": Product.PackingType.BOX,
        "mrp": Decimal("160.00"),
        "reward_points": 25,
        "description": "Crunchy roasted cashews in an eligible box pack.",
        "is_active": True,
    },
    {
        "category": "Dry Fruits & Roasted Nuts",
        "name": "Bikaji Roasted Almonds",
        "sku": "BKJ-RST-ALMOND",
        "packing": Product.PackingType.BOX,
        "mrp": Decimal("160.00"),
        "reward_points": 25,
        "description": "Roasted whole almonds in an eligible box pack.",
        "is_active": True,
    },
    {
        "category": "Dry Fruits & Roasted Nuts",
        "name": "Bikaji Salted Kaju (Pack of 4)",
        "sku": "BKJ-SALT-KAJU4",
        "packing": Product.PackingType.BOX,
        "mrp": Decimal("200.00"),
        "reward_points": 30,
        "description": "Salted cashew pack of 4 eligible for loyalty points.",
        "is_active": True,
    },
    {
        "category": "Dry Fruits & Roasted Nuts",
        "name": "Bikaji Masala Kaju (Pack of 4)",
        "sku": "BKJ-MAS-KAJU4",
        "packing": Product.PackingType.BOX,
        "mrp": Decimal("200.00"),
        "reward_points": 30,
        "description": "Masala-seasoned cashew pack of 4 with black salt and amchur.",
        "is_active": True,
    },
    {
        "category": "Party & Family Packs",
        "name": "Bikaji Rishtey Picnic Gift Pack (630 g)",
        "sku": "BKJ-PICNIC-630",
        "packing": Product.PackingType.BOX,
        "mrp": Decimal("215.00"),
        "reward_points": 35,
        "description": "Assorted family snack box suitable for outings and gatherings.",
        "is_active": True,
    },
]


def run_seed(create_sample_batches=False, units_per_batch=100):
    categories_by_name = {}
    created_categories = 0

    for cat_data in CATEGORIES_DATA:
        category, created = ProductCategory.objects.get_or_create(
            name=cat_data["name"],
            defaults={
                "description": cat_data["description"],
                "is_active": cat_data["is_active"],
            },
        )
        categories_by_name[category.name] = category
        if created:
            created_categories += 1

    created_products = 0
    created_batches = 0

    for prod_data in PRODUCTS_DATA:
        category = categories_by_name.get(prod_data["category"])
        product, created = Product.objects.get_or_create(
            sku=prod_data["sku"],
            defaults={
                "category": category,
                "name": prod_data["name"],
                "packing": prod_data["packing"],
                "mrp": prod_data["mrp"],
                "reward_points": prod_data["reward_points"],
                "description": prod_data["description"],
                "is_active": prod_data["is_active"],
            },
        )
        if created:
            created_products += 1

        if create_sample_batches and not ProductBatch.objects.filter(product=product).exists():
            ProductBatch.create_with_units(
                product=product,
                batch_number=None,
                unit_count=units_per_batch,
                manufactured_date=date.today(),
            )
            created_batches += 1

    print(
        f"Seed complete -> Categories added: {created_categories}, "
        f"Products added: {created_products}, "
        f"Batches generated: {created_batches}"
    )


if __name__ == "__main__":
    run_seed()