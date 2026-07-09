"""Test if image URLs are accessible"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models import get_db_connection, get_all_products

# Get products
products = get_all_products()

print("="*60)
print("Testing Image URLs")
print("="*60)

if not products:
    print("No products found in database")
    sys.exit(1)

# Test first 3 products
for i, product in enumerate(products[:3], 1):
    print(f"\n{i}. {product.get('title', 'N/A')[:50]}...")
    print(f"   SKU: {product.get('sku', 'N/A')}")
    
    main_image = product.get('main_image')
    if main_image:
        print(f"   Image URL: {main_image[:80]}...")
        
        # Check URL format
        if 'uc?export=view' in main_image:
            print("   [OK] URL format is correct (converted)")
        elif '/file/d/' in main_image:
            print("   [INFO] URL needs conversion")
        else:
            print("   [WARN] Unknown URL format")
    else:
        print("   [ERROR] No main_image found")

print("\n" + "="*60)
print("Note: If images show 'not available', the Google Drive files")
print("might not be publicly accessible. Check sharing permissions.")
print("="*60)


