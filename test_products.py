"""
Quick test script to verify products are accessible
"""

from models import get_all_products, get_products_by_category

print("="*50)
print("Testing Product Access")
print("="*50)

# Test 1: Get all products
all_products = get_all_products()
print(f"\n1. Total products in database: {len(all_products)}")

if all_products:
    print(f"   First product: {all_products[0].get('title', 'N/A')[:60]}...")
    print(f"   SKU: {all_products[0].get('sku', 'N/A')}")
    print(f"   Category: {all_products[0].get('category', 'N/A')}")

# Test 2: Get products by category
if all_products:
    sample_category = all_products[0].get('category', '')
    if sample_category:
        filtered = get_products_by_category(sample_category)
        print(f"\n2. Products in category '{sample_category}': {len(filtered)}")

# Test 3: List all unique categories
if all_products:
    categories = set()
    for p in all_products:
        cat = p.get('category', '')
        if cat:
            categories.add(cat)
    print(f"\n3. Unique categories: {len(categories)}")
    for cat in sorted(categories)[:5]:
        print(f"   - {cat}")

print("\n" + "="*50)
print("Test completed!")
print("="*50)


