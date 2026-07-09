"""
Update product images from Mavee_Foods_converted_links.xlsx

This script:
1. Reads 'Mavee_Foods_converted_links.xlsx' from the project root
2. Updates product images in the database based on SKU match
3. Updates main_image, image1, image2, image3, image4 columns

Usage:
    python update_images_from_converted_links.py
"""

import openpyxl
from models import get_db_connection, init_database
import os

EXCEL_FILE = 'Mavee_Foods_converted_links.xlsx'
DB_PATH = 'mavee_products.db'


def safe_value(value, default=None):
    """
    Safely convert Excel cell value to string, handling None/NaN.
    
    Args:
        value: Cell value from Excel
        default: Default value if cell is empty/None
    
    Returns:
        String value or default
    """
    if value is None:
        return default
    if isinstance(value, (int, float)):
        # Check for NaN
        import math
        if isinstance(value, float) and math.isnan(value):
            return default
        return str(value).strip() if value else default
    return str(value).strip() if value else default


def update_product_images():
    """
    Main function to update product images from Excel to database.
    """
    # Check if Excel file exists
    if not os.path.exists(EXCEL_FILE):
        print(f"Error: {EXCEL_FILE} not found in the current directory.")
        print(f"Current directory: {os.getcwd()}")
        return
    
    print(f"Reading {EXCEL_FILE}...")
    
    # Load workbook
    try:
        wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)
        ws = wb.active
    except Exception as e:
        print(f"Error opening Excel file: {e}")
        return
    
    # Initialize database
    print("Initializing database...")
    init_database()
    
    # Get column headers (first row)
    headers = [cell.value for cell in ws[1]]
    print(f"Found columns: {len(headers)}")
    print(f"Columns: {headers}")
    
    # Find column indices
    sku_idx = headers.index('SKU') if 'SKU' in headers else None
    main_image_idx = headers.index('Main Image') if 'Main Image' in headers else None
    image1_idx = headers.index('Image 1') if 'Image 1' in headers else None
    image2_idx = headers.index('Image 2') if 'Image 2' in headers else None
    image3_idx = headers.index('Image 3') if 'Image 3' in headers else None
    image4_idx = headers.index('Image 4') if 'Image 4' in headers else None
    
    if sku_idx is None:
        print("Error: SKU column not found in Excel file")
        return
    
    # Get database connection
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Process each data row (skip header row)
    updated_count = 0
    not_found_count = 0
    error_count = 0
    
    for row_num in range(2, ws.max_row + 1):
        try:
            row = ws[row_num]
            
            # Extract SKU (required field)
            sku = safe_value(row[sku_idx].value)
            if not sku:
                print(f"Row {row_num}: Skipping - no SKU")
                error_count += 1
                continue
            
            # Extract image URLs
            main_image = safe_value(row[main_image_idx].value) if main_image_idx is not None else None
            image1 = safe_value(row[image1_idx].value) if image1_idx is not None else None
            image2 = safe_value(row[image2_idx].value) if image2_idx is not None else None
            image3 = safe_value(row[image3_idx].value) if image3_idx is not None else None
            image4 = safe_value(row[image4_idx].value) if image4_idx is not None else None
            
            # Check if product exists (by SKU)
            cursor.execute('SELECT id, title FROM products WHERE sku = ?', (sku,))
            existing = cursor.fetchone()
            
            if existing:
                # Build update query with only non-None values
                update_fields = []
                update_values = []
                
                if main_image:
                    update_fields.append('main_image = ?')
                    update_values.append(main_image)
                
                if image1:
                    update_fields.append('image1 = ?')
                    update_values.append(image1)
                
                if image2:
                    update_fields.append('image2 = ?')
                    update_values.append(image2)
                
                if image3:
                    update_fields.append('image3 = ?')
                    update_values.append(image3)
                
                if image4:
                    update_fields.append('image4 = ?')
                    update_values.append(image4)
                
                if update_fields:
                    update_values.append(sku)  # Add SKU for WHERE clause
                    set_clause = ', '.join(update_fields)
                    cursor.execute(f'''
                        UPDATE products 
                        SET {set_clause}
                        WHERE sku = ?
                    ''', update_values)
                    updated_count += 1
                    product_title = existing[1] if existing[1] else 'N/A'
                    print(f"[OK] Updated images for: {sku} - {product_title[:50]}")
                else:
                    print(f"[WARN] Row {row_num}: No images found for SKU {sku}")
            else:
                not_found_count += 1
                print(f"[NOT FOUND] Product not found: {sku}")
        
        except Exception as e:
            print(f"Error processing row {row_num}: {e}")
            error_count += 1
            continue
    
    # Commit changes
    conn.commit()
    conn.close()
    
    print("\n" + "="*50)
    print("Image Update Summary:")
    print(f"  Updated: {updated_count} products")
    print(f"  Not found: {not_found_count} products")
    print(f"  Errors: {error_count} rows")
    print(f"  Total processed: {updated_count + not_found_count + error_count} rows")
    print("="*50)


if __name__ == '__main__':
    print("="*50)
    print("Mavee Foods - Image Update Script")
    print("="*50)
    print()
    update_product_images()
    print("\nImage update completed!")

