"""Check image URLs in database"""
import sqlite3
import sys

conn = sqlite3.connect('mavee_products.db')
cursor = conn.cursor()
cursor.execute('SELECT sku, title, main_image FROM products LIMIT 5')
rows = cursor.fetchall()

print("="*60)
print("Image URLs in Database")
print("="*60)

for row in rows:
    sku, title, img_url = row
    print(f"\nSKU: {sku}")
    print(f"Title: {title[:50]}...")
    print(f"Image URL: {img_url}")
    if img_url:
        if 'uc?export=view' in img_url:
            print("  [OK] URL format: Already converted")
        elif '/file/d/' in img_url:
            print("  [INFO] URL format: Needs conversion")
        else:
            print("  [WARN] URL format: Unknown")
    else:
        print("  [ERROR] No image URL")

conn.close()


