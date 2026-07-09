"""
Import products from Mavee Foods.xlsx into SQLite database

This script:
1. Reads 'Mavee Foods.xlsx' from the project root
2. Creates mavee_products.db and products table if not existing
3. Inserts or updates rows based on SKU (unique identifier)

Usage:
    python import_products_from_excel.py
"""

import openpyxl
from models import get_db_connection, init_database, convert_google_drive_url
import os

EXCEL_FILE = 'Mavee Foods.xlsx'
DB_PATH = 'mavee_products.db'


def safe_value(value, default=''):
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
        return value
    return str(value).strip() if value else default


def import_products():
    """
    Main function to import products from Excel to database.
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
    
    # Map Excel column names to database column names
    column_mapping = {
        'SKU': 'sku',
        'Title': 'title',
        'Description': 'description',
        'Product': 'product_type',
        'Variations': 'variations',
        'Brand': 'brand',
        'Category': 'category',
        'MRP': 'mrp',
        'SP': 'sp',
        'HSN Code': 'hsn_code',
        'GST %': 'gst_percent',
        'Pack Weight (kg)': 'pack_weight_kg',
        'Product Weight L (cm)': 'product_l_cm',
        'Product Weight B (cm)': 'product_b_cm',
        'Product Weight H (cm)': 'product_h_cm',
        'Package Weight L (cm)': 'package_l_cm',
        'Package Weight B (cm)': 'package_b_cm',
        'Package Weight H (cm)': 'package_h_cm',
        'Shelf life': 'shelf_life',
        'EAN Number': 'ean_number',
        'BP 1': 'bp1',
        'BP 2': 'bp2',
        'BP 3': 'bp3',
        'BP 4': 'bp4',
        'Main Image': 'main_image',
        'Image 1': 'image1',
        'Image 2': 'image2',
        'Image 3': 'image3',
        'Image 4': 'image4',
    }
    
    # Create index mapping (Excel column index -> database column name)
    column_index_map = {}
    for idx, header in enumerate(headers):
        if header in column_mapping:
            column_index_map[idx] = column_mapping[header]
    
    # Get database connection
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Process each data row (skip header row)
    imported_count = 0
    updated_count = 0
    error_count = 0
    
    for row_num in range(2, ws.max_row + 1):
        try:
            row = ws[row_num]
            
            # Extract SKU (required field)
            sku = safe_value(row[headers.index('SKU')].value)
            if not sku:
                print(f"Row {row_num}: Skipping - no SKU")
                error_count += 1
                continue
            
            # Build data dictionary
            product_data = {}
            for excel_idx, db_col in column_index_map.items():
                value = safe_value(row[excel_idx].value)
                
                # Convert numeric fields
                if db_col in ['mrp', 'sp', 'gst_percent', 'pack_weight_kg',
                             'product_l_cm', 'product_b_cm', 'product_h_cm',
                             'package_l_cm', 'package_b_cm', 'package_h_cm']:
                    try:
                        product_data[db_col] = float(value) if value else None
                    except (ValueError, TypeError):
                        product_data[db_col] = None
                elif db_col == 'hsn_code':
                    try:
                        product_data[db_col] = int(float(value)) if value else None
                    except (ValueError, TypeError):
                        product_data[db_col] = None
                elif db_col in ['main_image', 'image1', 'image2', 'image3', 'image4']:
                    # Convert Google Drive URLs to direct image URLs
                    product_data[db_col] = convert_google_drive_url(value) if value else None
                else:
                    product_data[db_col] = value if value else None
            
            # Check if product exists (by SKU)
            cursor.execute('SELECT id FROM products WHERE sku = ?', (sku,))
            existing = cursor.fetchone()
            
            if existing:
                # Update existing product
                set_clause = ', '.join([f"{k} = ?" for k in product_data.keys()])
                values = list(product_data.values()) + [sku]
                cursor.execute(f'''
                    UPDATE products 
                    SET {set_clause}
                    WHERE sku = ?
                ''', values)
                updated_count += 1
                print(f"Updated: {sku} - {product_data.get('title', 'N/A')[:50]}")
            else:
                # Insert new product
                columns = ', '.join(product_data.keys())
                placeholders = ', '.join(['?' for _ in product_data])
                values = list(product_data.values())
                
                cursor.execute(f'''
                    INSERT INTO products ({columns})
                    VALUES ({placeholders})
                ''', values)
                imported_count += 1
                print(f"Imported: {sku} - {product_data.get('title', 'N/A')[:50]}")
        
        except Exception as e:
            print(f"Error processing row {row_num}: {e}")
            error_count += 1
            continue
    
    # Commit changes
    conn.commit()
    conn.close()
    
    print("\n" + "="*50)
    print("Import Summary:")
    print(f"  Imported: {imported_count} products")
    print(f"  Updated: {updated_count} products")
    print(f"  Errors: {error_count} rows")
    print(f"  Total processed: {imported_count + updated_count + error_count} rows")
    print("="*50)


if __name__ == '__main__':
    print("="*50)
    print("Mavee Foods - Product Import Script")
    print("="*50)
    print()
    import_products()
    print("\nImport completed!")


