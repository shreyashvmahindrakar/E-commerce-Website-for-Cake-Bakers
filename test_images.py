"""
Test script to check image URLs
"""

from models import get_all_products, convert_google_drive_url

products = get_all_products()

print("="*60)
print("Image URL Test")
print("="*60)

for i, product in enumerate(products[:5], 1):
    print(f"\n{i}. {product.get('title', 'N/A')[:50]}...")
    print(f"   SKU: {product.get('sku', 'N/A')}")
    
    original_url = product.get('main_image', '')
    converted_url = convert_google_drive_url(original_url)
    
    print(f"   Original URL: {original_url[:60]}...")
    print(f"   Converted URL: {converted_url}")
    
    # Check if URL looks valid
    if converted_url and 'drive.google.com' in converted_url:
        print(f"   [OK] URL format looks correct")
    else:
        print(f"   [ERROR] URL might be invalid")

print("\n" + "="*60)
print("Note: Google Drive images need to be publicly accessible")
print("If images don't load, check file sharing permissions in Google Drive")
print("="*60)

