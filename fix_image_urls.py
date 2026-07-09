"""
Fix image URLs in database by converting them to thumbnail format
This script updates all image URLs to use the more reliable thumbnail format
"""
import sqlite3
import re

DB_PATH = 'mavee_products.db'

def extract_file_id(url):
    """Extract file ID from various Google Drive URL formats"""
    if not url:
        return None
    
    # Pattern 1: uc?export=view&id=FILE_ID
    match = re.search(r'[?&]id=([^&?#]+)', url)
    if match:
        return match.group(1)
    
    # Pattern 2: /file/d/FILE_ID/
    match = re.search(r'/file/d/([^/?#]+)', url)
    if match:
        return match.group(1)
    
    # Pattern 3: /d/FILE_ID
    match = re.search(r'/d/([^/?#]+)', url)
    if match:
        return match.group(1)
    
    return None

def convert_to_thumbnail_url(url):
    """Convert any Google Drive URL to thumbnail format"""
    if not url:
        return None
    
    # If already thumbnail format, return as is
    if 'thumbnail?id=' in url:
        return url
    
    file_id = extract_file_id(url)
    if file_id:
        return f"https://drive.google.com/thumbnail?id={file_id}&sz=w1000"
    
    # If we can't extract file ID, return original
    return url

# Connect to database
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Get all products with images
cursor.execute('SELECT sku, main_image, image1, image2, image3, image4 FROM products')
products = cursor.fetchall()

updated_count = 0

print("="*60)
print("Converting Image URLs to Thumbnail Format")
print("="*60)

for product in products:
    sku = product[0]
    images = list(product[1:])
    
    updated_images = []
    has_changes = False
    
    for img_url in images:
        if img_url:
            new_url = convert_to_thumbnail_url(img_url)
            if new_url != img_url:
                has_changes = True
            updated_images.append(new_url)
        else:
            updated_images.append(None)
    
    if has_changes:
        cursor.execute('''
            UPDATE products 
            SET main_image = ?, image1 = ?, image2 = ?, image3 = ?, image4 = ?
            WHERE sku = ?
        ''', (*updated_images, sku))
        updated_count += 1
        print(f"[OK] Updated: {sku}")

conn.commit()
conn.close()

print("\n" + "="*60)
print(f"Updated {updated_count} products with new image URLs")
print("="*60)
print("\nNote: The thumbnail format (thumbnail?id=...) is more reliable")
print("for displaying Google Drive images in web browsers.")
print("="*60)


