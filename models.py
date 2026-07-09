"""
Database models and helper functions for Mavee Foods products
Uses SQLite database: mavee_products.db
"""

import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
from urllib.parse import quote
import os


def _subtract_months(base_date: datetime, months: int) -> datetime:
    """Return a new date shifted backwards by `months` months."""
    base_date = base_date.replace(day=1)
    year = base_date.year
    month = base_date.month - months
    while month <= 0:
        month += 12
        year -= 1
    return base_date.replace(year=year, month=month)

# Database file path (absolute to avoid differing working directories)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'mavee_products.db')


def get_db_connection():
    """
    Create and return a SQLite database connection.
    
    Returns:
        sqlite3.Connection: Database connection object
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn


def init_database():
    """
    Initialize the database and create the products table if it doesn't exist.
    This function is called automatically when importing products.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sku TEXT UNIQUE NOT NULL,
            title TEXT,
            description TEXT,
            product_type TEXT,
            variations TEXT,
            brand TEXT,
            category TEXT,
            mrp REAL,
            sp REAL,
            hsn_code INTEGER,
            gst_percent REAL,
            pack_weight_kg REAL,
            product_l_cm REAL,
            product_b_cm REAL,
            product_h_cm REAL,
            package_l_cm REAL,
            package_b_cm REAL,
            package_h_cm REAL,
            shelf_life TEXT,
            ean_number TEXT,
            bp1 TEXT,
            bp2 TEXT,
            bp3 TEXT,
            bp4 TEXT,
            main_image TEXT,
            image1 TEXT,
            image2 TEXT,
            image3 TEXT,
            image4 TEXT
        )
    ''')
    
    # Create product_variations table for size, flavor, color options
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS product_variations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_sku TEXT NOT NULL,
            variation_type TEXT NOT NULL,
            variation_value TEXT NOT NULL,
            display_order INTEGER DEFAULT 0,
            FOREIGN KEY (product_sku) REFERENCES products(sku) ON DELETE CASCADE,
            UNIQUE(product_sku, variation_type, variation_value)
        )
    ''')
    
    # Create product_variant_skus table for variant-specific SKUs and pricing
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS product_variant_skus (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            base_product_sku TEXT NOT NULL,
            variant_sku TEXT UNIQUE NOT NULL,
            size TEXT,
            flavor TEXT,
            color TEXT,
            mrp REAL,
            sp REAL,
            discount_percent REAL,
            is_available BOOLEAN DEFAULT 1,
            stock INTEGER DEFAULT 0,
            display_order INTEGER DEFAULT 0,
            variant_image TEXT,
            FOREIGN KEY (base_product_sku) REFERENCES products(sku) ON DELETE CASCADE
        )
    ''')
    
    # Add variant_image column if it doesn't exist (for existing databases)
    try:
        cursor.execute('ALTER TABLE product_variant_skus ADD COLUMN variant_image TEXT')
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    # Create coupon_codes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS coupon_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            discount_percent REAL NOT NULL,
            applies_to TEXT DEFAULT 'all',
            product_skus TEXT,
            is_active BOOLEAN DEFAULT 1,
            is_used BOOLEAN DEFAULT 0,
            for_new_users_only BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            used_at TIMESTAMP
        )
    ''')
    
    # Add for_new_users_only column if it doesn't exist (for existing databases)
    try:
        cursor.execute('ALTER TABLE coupon_codes ADD COLUMN for_new_users_only BOOLEAN DEFAULT 0')
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT,
            phone TEXT,
            address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            order_number TEXT UNIQUE NOT NULL,
            product_sku TEXT NOT NULL,
            product_title TEXT,
            quantity INTEGER DEFAULT 1,
            price REAL NOT NULL,
            discount REAL DEFAULT 0,
            final_price REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Create refund_requests table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS refund_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            order_number TEXT NOT NULL,
            product_sku TEXT NOT NULL,
            product_title TEXT,
            reason TEXT,
            delivery_images TEXT,
            current_images TEXT,
            status TEXT DEFAULT 'pending',
            admin_response TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP,
            FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Create messages table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            is_read BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Create product_reviews table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS product_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            product_sku TEXT NOT NULL,
            product_title TEXT,
            order_number TEXT,
            rating INTEGER DEFAULT 5,
            review_text TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            admin_response TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Create user_creations table for community uploads
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_creations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT,
            platform TEXT NOT NULL,
            url TEXT NOT NULL,
            caption TEXT,
            status TEXT DEFAULT 'pending',
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    conn.commit()
    conn.close()


def get_all_products(category_filter: Optional[str] = None) -> List[Dict]:
    """
    Fetch all products from the database.
    
    Args:
        category_filter: Optional category path to filter products (e.g., "Cake & Desserts > Gels & Glazes")
    
    Returns:
        List of product dictionaries
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if category_filter:
        # Filter by category (exact match or starts with)
        cursor.execute('''
            SELECT * FROM products 
            WHERE category = ? OR category LIKE ?
            ORDER BY title
        ''', (category_filter, f"{category_filter} > %"))
    else:
        cursor.execute('SELECT * FROM products ORDER BY title')
    
    rows = cursor.fetchall()
    conn.close()
    
    # Convert Row objects to dictionaries
    return [dict(row) for row in rows]


def get_product_by_sku(sku: str) -> Optional[Dict]:
    """
    Fetch a single product by SKU.
    
    Args:
        sku: Product SKU (unique identifier)
    
    Returns:
        Product dictionary or None if not found
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM products WHERE sku = ?', (sku,))
    row = cursor.fetchone()
    conn.close()
    
    return dict(row) if row else None


def get_products_by_category(category_path: str) -> List[Dict]:
    """
    Fetch products filtered by category path.
    
    Args:
        category_path: Full category path (e.g., "Cake & Desserts > Gels & Glazes")
    
    Returns:
        List of product dictionaries matching the category
    """
    return get_all_products(category_filter=category_path)


def search_products(search_query: str, category_filter: Optional[str] = None) -> List[Dict]:
    """
    Search products by title, brand, description, or SKU.
    
    Args:
        search_query: Search term (searches in title, brand, description, SKU)
        category_filter: Optional category path to filter results
    
    Returns:
        List of product dictionaries matching the search
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Build search query
    search_term = f"%{search_query}%"
    
    if category_filter:
        # Search with category filter
        cursor.execute('''
            SELECT * FROM products 
            WHERE (category = ? OR category LIKE ?)
            AND (title LIKE ? OR brand LIKE ? OR description LIKE ? OR sku LIKE ?)
            ORDER BY title
        ''', (category_filter, f"{category_filter} > %", search_term, search_term, search_term, search_term))
    else:
        # Search without category filter
        cursor.execute('''
            SELECT * FROM products 
            WHERE title LIKE ? OR brand LIKE ? OR description LIKE ? OR sku LIKE ?
            ORDER BY title
        ''', (search_term, search_term, search_term, search_term))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def get_all_categories() -> List[str]:
    """
    Get all unique categories from the database.
    
    Returns:
        List of unique category strings
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT DISTINCT category FROM products WHERE category IS NOT NULL AND category != "" ORDER BY category')
    rows = cursor.fetchall()
    conn.close()
    
    categories = [row[0] for row in rows if row[0]]
    return categories


def get_hierarchical_categories() -> Dict[str, Dict]:
    """
    Get categories organized in a hierarchical structure.
    
    Returns:
        Dictionary with main categories as keys and their subcategories as nested dictionaries.
        Example:
        {
            "Cake & Desserts": {
                "Color Spray": {},
                "Edible Ink": {},
                ...
            },
            "Premix": {
                "Cake Mixers": {
                    "Egg": {},
                    "Eggless": {}
                },
                ...
            }
        }
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT DISTINCT category FROM products WHERE category IS NOT NULL AND category != "" ORDER BY category')
    rows = cursor.fetchall()
    conn.close()
    
    categories = [row[0] for row in rows if row[0]]
    
    # Build hierarchical structure
    hierarchy = {}
    
    for category_path in categories:
        parts = [p.strip() for p in category_path.split(' > ')]
        
        if len(parts) == 0:
            continue
        
        # Main category (first level)
        main_cat = parts[0]
        if main_cat not in hierarchy:
            hierarchy[main_cat] = {}
        
        # Subcategories (second level)
        if len(parts) > 1:
            sub_cat = parts[1]
            if sub_cat not in hierarchy[main_cat]:
                hierarchy[main_cat][sub_cat] = {}
            
            # Third level subcategories
            if len(parts) > 2:
                sub_sub_cat = parts[2]
                if sub_sub_cat not in hierarchy[main_cat][sub_cat]:
                    hierarchy[main_cat][sub_cat][sub_sub_cat] = {}
    
    return hierarchy


def get_product_variations(product_sku: str) -> Dict[str, List[str]]:
    """
    Get all variations (size, flavor, color) for a product.
    
    Args:
        product_sku: Product SKU
    
    Returns:
        Dictionary with keys 'size', 'flavor', 'color' and lists of values
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT variation_type, variation_value 
        FROM product_variations 
        WHERE product_sku = ? 
        ORDER BY variation_type, display_order, variation_value
    ''', (product_sku,))
    
    rows = cursor.fetchall()
    conn.close()
    
    variations = {'size': [], 'flavor': [], 'color': []}
    for row in rows:
        var_type = row[0].lower()
        var_value = row[1]
        if var_type in variations:
            variations[var_type].append(var_value)
    
    return variations


def add_product_variation(product_sku: str, variation_type: str, variation_value: str, display_order: int = 0):
    """
    Add a variation option to a product.
    
    Args:
        product_sku: Product SKU
        variation_type: 'size', 'flavor', or 'color'
        variation_value: The option value (e.g., '1kg', 'Chocolate', 'Red')
        display_order: Order for display (optional)
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT OR REPLACE INTO product_variations 
        (product_sku, variation_type, variation_value, display_order)
        VALUES (?, ?, ?, ?)
    ''', (product_sku, variation_type.lower(), variation_value, display_order))
    
    conn.commit()
    conn.close()


def delete_product_variation(product_sku: str, variation_type: str, variation_value: str):
    """
    Delete a variation option from a product.
    
    Args:
        product_sku: Product SKU
        variation_type: 'size', 'flavor', or 'color'
        variation_value: The option value to delete
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        DELETE FROM product_variations 
        WHERE product_sku = ? AND variation_type = ? AND variation_value = ?
    ''', (product_sku, variation_type.lower(), variation_value))
    
    conn.commit()
    conn.close()


def delete_all_product_variations(product_sku: str, variation_type: str = None):
    """
    Delete all variations for a product, optionally filtered by type.
    
    Args:
        product_sku: Product SKU
        variation_type: Optional type filter ('size', 'flavor', 'color')
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if variation_type:
        cursor.execute('''
            DELETE FROM product_variations 
            WHERE product_sku = ? AND variation_type = ?
        ''', (product_sku, variation_type.lower()))
    else:
        cursor.execute('''
            DELETE FROM product_variations 
            WHERE product_sku = ?
        ''', (product_sku,))
    
    conn.commit()
    conn.close()


def get_product_variant_skus(base_product_sku: str) -> List[Dict]:
    """
    Get all variant SKUs for a base product.
    
    Args:
        base_product_sku: Base product SKU
    
    Returns:
        List of variant dictionaries with SKU, pricing, and variation details
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM product_variant_skus 
        WHERE base_product_sku = ? AND is_available = 1
        ORDER BY display_order, variant_sku
    ''', (base_product_sku,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def add_product_variant_sku(base_product_sku: str, variant_sku: str, size: str = None, 
                           flavor: str = None, color: str = None, mrp: float = None, 
                           sp: float = None, discount_percent: float = None, 
                           stock: int = 0, display_order: int = 0, variant_image: str = None):
    """
    Add a variant SKU with specific pricing and image.
    
    Args:
        base_product_sku: Base product SKU
        variant_sku: Unique variant SKU
        size: Size variation
        flavor: Flavor variation
        color: Color variation
        mrp: Maximum Retail Price
        sp: Selling Price
        discount_percent: Discount percentage
        stock: Stock quantity
        display_order: Display order
        variant_image: Image URL/path for this variant
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Always try to INSERT a new variant (never update)
    # If variant_sku already exists, the UNIQUE constraint will raise an error
    try:
        cursor.execute('''
            INSERT INTO product_variant_skus 
            (base_product_sku, variant_sku, size, flavor, color, mrp, sp, discount_percent, stock, display_order, variant_image)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (base_product_sku, variant_sku, size, flavor, color, mrp, sp, discount_percent, stock, display_order, variant_image))
        conn.commit()
        conn.close()
        return True  # Inserted successfully - new variant card created
    except Exception as e:
        conn.rollback()
        conn.close()
        # Check if it's a UNIQUE constraint error
        error_msg = str(e).lower()
        if 'unique' in error_msg or 'constraint' in error_msg:
            raise ValueError(f"Variant SKU '{variant_sku}' already exists! Each variant must have a unique SKU. Use a different SKU to create a new variant card.")
        else:
            raise ValueError(f"Failed to insert variant: {str(e)}")


def delete_product_variant_sku(variant_sku: str):
    """Delete a variant SKU."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM product_variant_skus WHERE variant_sku = ?', (variant_sku,))
    
    conn.commit()
    conn.close()


def get_variant_sku_by_combinations(base_product_sku: str, size: str = None, 
                                   flavor: str = None, color: str = None) -> Optional[Dict]:
    """
    Get variant SKU by combination of variations.
    
    Args:
        base_product_sku: Base product SKU
        size: Size variation
        flavor: Flavor variation
        color: Color variation
    
    Returns:
        Variant dictionary or None
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Build query based on provided variations
    conditions = ['base_product_sku = ?']
    params = [base_product_sku]
    
    if size:
        conditions.append('size = ?')
        params.append(size)
    if flavor:
        conditions.append('flavor = ?')
        params.append(flavor)
    if color:
        conditions.append('color = ?')
        params.append(color)
    
    query = f"SELECT * FROM product_variant_skus WHERE {' AND '.join(conditions)} AND is_available = 1 LIMIT 1"
    cursor.execute(query, params)
    
    row = cursor.fetchone()
    conn.close()
    
    return dict(row) if row else None


def get_variant_by_sku(variant_sku: str) -> Optional[Dict]:
    """
    Get variant data by variant SKU.
    
    Args:
        variant_sku: Variant SKU
    
    Returns:
        Variant dictionary with pricing and product info, or None if not found
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM product_variant_skus 
        WHERE variant_sku = ? AND is_available = 1
        LIMIT 1
    ''', (variant_sku,))
    
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return None
    
    variant = dict(row)
    
    # Get base product info
    base_product = get_product_by_sku(variant.get('base_product_sku'))
    if base_product:
        # Merge base product info with variant pricing
        variant['title'] = base_product.get('title', 'Product')
        variant['base_title'] = base_product.get('title', 'Product')
        # Use variant price if available, otherwise use base product price
        if variant.get('sp') is None:
            variant['sp'] = base_product.get('sp')
        if variant.get('mrp') is None:
            variant['mrp'] = base_product.get('mrp')
    
    return variant


def create_coupon_code(discount_percent: float, applies_to: str = 'all', product_skus: str = None, for_new_users_only: bool = False) -> str:
    """
    Create a new coupon code following the MAV + 5 digits format (e.g., MAV12345).
    """
    import random
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    prefix = 'MAV'
    
    while True:
        random_digits = ''.join(random.choices('0123456789', k=5))
        code = f"{prefix}{random_digits}"
        cursor.execute('SELECT id FROM coupon_codes WHERE code = ?', (code,))
        if not cursor.fetchone():
            break
    
    cursor.execute('''
        INSERT INTO coupon_codes (code, discount_percent, applies_to, product_skus, for_new_users_only)
        VALUES (?, ?, ?, ?, ?)
    ''', (code, discount_percent, applies_to, product_skus, 1 if for_new_users_only else 0))
    
    conn.commit()
    conn.close()
    
    return code


def get_coupon_code(code: str) -> Optional[Dict]:
    """Get coupon code details."""
    normalized_code = (code or '').strip().upper()
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM coupon_codes WHERE code = ?', (normalized_code,))
    row = cursor.fetchone()
    conn.close()
    
    return dict(row) if row else None


def validate_coupon_code(code: str, product_sku: str, user_id: int = None) -> Dict:
    """
    Validate coupon code for a product.
    
    Args:
        code: Coupon code
        product_sku: Product SKU
        user_id: Optional user ID to check if user is new (for new-user-only coupons)
    
    Returns:
        Dictionary with 'valid': bool, 'message': str, 'discount_percent': float
    """
    cleaned_code = (code or '').strip().upper()
    cleaned_product_sku = (product_sku or '').strip()
    
    if not cleaned_code or not cleaned_product_sku:
        return {'valid': False, 'message': 'Coupon code and product SKU are required', 'discount_percent': 0}
    
    coupon = get_coupon_code(cleaned_code)
    
    if not coupon:
        return {'valid': False, 'message': 'Invalid coupon code', 'discount_percent': 0}
    
    if not coupon.get('is_active'):
        return {'valid': False, 'message': 'Coupon code is inactive', 'discount_percent': 0}
    
    if coupon.get('is_used'):
        return {'valid': False, 'message': 'Coupon code has already been used', 'discount_percent': 0}
    
    # Check if coupon is for new users only
    if coupon.get('for_new_users_only'):
        if not user_id:
            return {'valid': False, 'message': 'Please login to use this new user coupon', 'discount_percent': 0}
        
        # Check if user registered after coupon was created
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT created_at FROM users WHERE id = ?', (user_id,))
        user_row = cursor.fetchone()
        conn.close()
        
        if user_row:
            user_created = user_row[0]
            coupon_created = coupon.get('created_at', '')
            
            # Compare timestamps - user must be registered after coupon
            if user_created and coupon_created:
                # Simple string comparison (SQLite timestamps are strings)
                if user_created < coupon_created:
                    return {'valid': False, 'message': 'This coupon is only for new users', 'discount_percent': 0}
        else:
            return {'valid': False, 'message': 'User not found', 'discount_percent': 0}
    
    if coupon.get('applies_to') == 'specific':
        product_sku_list = [
            sku.strip().upper()
            for sku in (coupon.get('product_skus') or '').split(',')
            if sku and sku.strip()
        ]
        
        if not product_sku_list:
            return {'valid': False, 'message': 'Coupon is not configured for any products', 'discount_percent': 0}
        
        normalized_product_sku = cleaned_product_sku.upper()
        
        # Allow coupon to apply to base product for variant SKUs
        variant = get_variant_by_sku(cleaned_product_sku)
        if variant:
            base_sku = (variant.get('base_product_sku') or '').strip().upper()
        else:
            base_sku = normalized_product_sku
        
        if normalized_product_sku not in product_sku_list and base_sku not in product_sku_list:
            return {
                'valid': False,
                'message': 'This coupon does not apply to this product',
                'discount_percent': 0
            }
    
    return {
        'valid': True,
        'message': 'Coupon applied successfully',
        'discount_percent': coupon.get('discount_percent', 0)
    }


def mark_coupon_as_used(code: str):
    """Mark coupon code as used."""
    normalized_code = (code or '').strip().upper()
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE coupon_codes 
        SET is_used = 1, used_at = CURRENT_TIMESTAMP
        WHERE code = ?
    ''', (normalized_code,))
    
    conn.commit()
    conn.close()


def get_all_coupon_codes() -> List[Dict]:
    """Get all coupon codes."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM coupon_codes ORDER BY created_at DESC')
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def delete_coupon_code(code: str):
    """Delete a coupon code."""
    normalized_code = (code or '').strip().upper()
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM coupon_codes WHERE code = ?', (normalized_code,))
    
    conn.commit()
    conn.close()


# ===== USER AUTHENTICATION =====
def create_user(username: str, email: str, password: str, full_name: str = None, phone: str = None) -> bool:
    """Create a new user account."""
    from werkzeug.security import generate_password_hash
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    password_hash = generate_password_hash(password)
    try:
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, full_name, phone)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, email, password_hash, full_name, phone))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False


def get_user_by_username(username: str) -> Optional[Dict]:
    """Get user by username."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    row = cursor.fetchone()
    conn.close()
    
    return dict(row) if row else None


def verify_user_password(username: str, password: str) -> Optional[Dict]:
    """Verify user password."""
    from werkzeug.security import check_password_hash
    
    user = get_user_by_username(username)
    if user and check_password_hash(user['password_hash'], password):
        return user
    return None


# ===== ORDERS =====
def create_order(user_id: int, product_sku: str, product_title: str, quantity: int, 
                price: float, discount: float = 0, coupon_code: str = None) -> str:
    """Create a new order and return order number."""
    import random
    import string
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Generate unique order number
    while True:
        order_number = 'ORD' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        cursor.execute('SELECT id FROM orders WHERE order_number = ?', (order_number,))
        if not cursor.fetchone():
            break
    
    final_price = (price - discount) * quantity
    
    cursor.execute('''
        INSERT INTO orders (user_id, order_number, product_sku, product_title, quantity, price, discount, final_price)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, order_number, product_sku, product_title, quantity, price, discount, final_price))
    
    conn.commit()
    conn.close()
    
    return order_number


def get_user_orders(user_id: int) -> List[Dict]:
    """Get all orders for a user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT o.*, 
               (SELECT COUNT(*) FROM refund_requests WHERE order_id = o.id) as refund_requested
        FROM orders o
        WHERE o.user_id = ?
        ORDER BY o.order_date DESC
    ''', (user_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def get_revenue_dashboard_data(months: int = 6, margin_percent: float = 0.25, product_limit: int = 10) -> Dict:
    """Aggregate revenue metrics for admin dashboard."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            COALESCE(SUM(final_price), 0) AS total_sales,
            COALESCE(SUM(quantity), 0) AS total_units,
            COUNT(*) AS total_orders,
            COALESCE(SUM(discount * quantity), 0) AS total_discounts
        FROM orders
    ''')
    totals_row = cursor.fetchone() or {}
    
    total_sales = float(totals_row['total_sales'] if totals_row and totals_row['total_sales'] is not None else 0)
    total_units = int(totals_row['total_units'] if totals_row and totals_row['total_units'] is not None else 0)
    total_orders = int(totals_row['total_orders'] if totals_row and totals_row['total_orders'] is not None else 0)
    total_discounts = float(totals_row['total_discounts'] if totals_row and totals_row['total_discounts'] is not None else 0)
    estimated_profit = round(total_sales * margin_percent, 2)
    
    cursor.execute('''
        SELECT strftime('%Y-%m', order_date) AS period,
               SUM(final_price) AS total_sales
        FROM orders
        GROUP BY period
        ORDER BY period DESC
        LIMIT ?
    ''', (months,))
    monthly_rows = cursor.fetchall()
    monthly_trend = [
        {
            'period': row['period'],
            'total_sales': float(row['total_sales'] or 0),
            'is_demo': False
        }
        for row in reversed(monthly_rows)
    ]

    # Seed demo data when actual months are missing (helps visual demo)
    if len(monthly_trend) < months:
        missing = months - len(monthly_trend)
        seed_period = monthly_trend[0]['period'] if monthly_trend else datetime.now().strftime('%Y-%m')
        seed_value = monthly_trend[0]['total_sales'] if monthly_trend else 125000.0
        seed_date = datetime.strptime(seed_period, '%Y-%m')
        demo_entries = []
        value_cursor = max(seed_value * 0.9, 40000)
        for step in range(missing, 0, -1):
            demo_date = _subtract_months(seed_date, step)
            demo_entries.append({
                'period': demo_date.strftime('%Y-%m'),
                'total_sales': round(value_cursor, 2),
                'is_demo': True
            })
            value_cursor = max(value_cursor * 0.92, 35000)
        monthly_trend = demo_entries + monthly_trend

    growth_percent = 0.0
    if len(monthly_trend) >= 2:
        current = float(monthly_trend[-1]['total_sales'] or 0)
        previous = float(monthly_trend[-2]['total_sales'] or 0)
        if previous > 0:
            growth_percent = round(((current - previous) / previous) * 100, 2)
    
    cursor.execute('''
        SELECT product_sku, product_title,
               SUM(quantity) AS quantity,
               SUM(final_price) AS revenue
        FROM orders
        GROUP BY product_sku, product_title
        HAVING SUM(quantity) > 0
        ORDER BY quantity DESC
        LIMIT 1
    ''')
    top_row = cursor.fetchone()
    top_product = dict(top_row) if top_row else None
    if top_product:
        top_product['quantity'] = int(top_product['quantity'])
        top_product['revenue'] = float(top_product['revenue'])
    
    cursor.execute('''
        SELECT product_sku, product_title,
               SUM(quantity) AS quantity,
               SUM(final_price) AS revenue
        FROM orders
        GROUP BY product_sku, product_title
        HAVING SUM(quantity) > 0
        ORDER BY quantity ASC
        LIMIT 1
    ''')
    low_row = cursor.fetchone()
    low_product = dict(low_row) if low_row else None
    if low_product:
        low_product['quantity'] = int(low_product['quantity'])
        low_product['revenue'] = float(low_product['revenue'])
    
    cursor.execute('''
        SELECT product_sku, product_title,
               SUM(quantity) AS quantity,
               SUM(final_price) AS revenue,
               COUNT(*) AS order_count
        FROM orders
        GROUP BY product_sku, product_title
        HAVING SUM(quantity) > 0
        ORDER BY revenue DESC
        LIMIT ?
    ''', (product_limit,))
    product_rows = cursor.fetchall()
    top_performers = [
        {
            'product_sku': row['product_sku'],
            'product_title': row['product_title'],
            'quantity': int(row['quantity']),
            'revenue': float(row['revenue']),
            'order_count': int(row['order_count']),
            'avg_order_value': round(float(row['revenue']) / row['order_count'], 2) if row['order_count'] else 0
        }
        for row in product_rows
    ]

    cursor.execute('''
        SELECT product_sku, product_title,
               SUM(quantity) AS quantity,
               SUM(final_price) AS revenue,
               COUNT(*) AS order_count
        FROM orders
        GROUP BY product_sku, product_title
        HAVING SUM(quantity) > 0
        ORDER BY revenue ASC
        LIMIT ?
    ''', (max(5, product_limit // 2),))
    low_rows = cursor.fetchall()
    lagging_performers = [
        {
            'product_sku': row['product_sku'],
            'product_title': row['product_title'],
            'quantity': int(row['quantity']),
            'revenue': float(row['revenue']),
            'order_count': int(row['order_count']),
            'avg_order_value': round(float(row['revenue']) / row['order_count'], 2) if row['order_count'] else 0
        }
        for row in low_rows
    ]
    
    conn.close()
    
    return {
        'totals': {
            'total_sales': round(total_sales, 2),
            'total_units': total_units,
            'total_orders': total_orders,
            'total_discounts': round(total_discounts, 2),
            'estimated_profit': estimated_profit,
            'growth_percent': growth_percent
        },
        'monthly_trend': monthly_trend,
        'top_product': top_product,
        'low_product': low_product,
        'top_performers': top_performers,
        'lagging_performers': lagging_performers
    }


def get_order_by_number(order_number: str) -> Optional[Dict]:
    """Get order by order number."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM orders WHERE order_number = ?', (order_number,))
    row = cursor.fetchone()
    conn.close()
    
    return dict(row) if row else None


# ===== REFUND REQUESTS =====
def create_refund_request(order_id: int, user_id: int, order_number: str, product_sku: str, 
                         product_title: str, reason: str, delivery_images: str = None, 
                         current_images: str = None) -> int:
    """Create a refund request."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO refund_requests 
        (order_id, user_id, order_number, product_sku, product_title, reason, delivery_images, current_images)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (order_id, user_id, order_number, product_sku, product_title, reason, delivery_images, current_images))
    
    request_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return request_id


def get_all_refund_requests() -> List[Dict]:
    """Get all refund requests for admin."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT r.*, u.username, u.email, u.full_name
        FROM refund_requests r
        JOIN users u ON r.user_id = u.id
        ORDER BY r.created_at DESC
    ''')
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def get_user_refund_requests(user_id: int) -> List[Dict]:
    """Get refund requests for a user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM refund_requests
        WHERE user_id = ?
        ORDER BY created_at DESC
    ''', (user_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def update_refund_status(request_id: int, status: str, admin_response: str = None):
    """Update refund request status."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE refund_requests 
        SET status = ?, admin_response = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    ''', (status, admin_response, request_id))
    
    conn.commit()
    conn.close()


def create_message(user_id: int, title: str, message: str):
    """Create a message for user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO messages (user_id, title, message)
        VALUES (?, ?, ?)
    ''', (user_id, title, message))
    
    conn.commit()
    conn.close()


def get_user_messages(user_id: int) -> List[Dict]:
    """Get messages for a user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM messages
        WHERE user_id = ?
        ORDER BY created_at DESC
    ''', (user_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def create_product_review(user_id: int, product_sku: str, product_title: str, 
                         order_number: str, rating: int, review_text: str) -> int:
    """Create a product review."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO product_reviews (user_id, product_sku, product_title, order_number, rating, review_text)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (user_id, product_sku, product_title, order_number, rating, review_text))
    
    conn.commit()
    review_id = cursor.lastrowid
    conn.close()
    
    return review_id


def get_user_reviews(user_id: int) -> List[Dict]:
    """Get all reviews submitted by a user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM product_reviews
        WHERE user_id = ?
        ORDER BY created_at DESC
    ''', (user_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def get_all_reviews(status: Optional[str] = None) -> List[Dict]:
    """Get all reviews (for admin)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if status:
        cursor.execute('''
            SELECT r.*, u.username, u.email
            FROM product_reviews r
            LEFT JOIN users u ON r.user_id = u.id
            WHERE r.status = ?
            ORDER BY r.created_at DESC
        ''', (status,))
    else:
        cursor.execute('''
            SELECT r.*, u.username, u.email
            FROM product_reviews r
            LEFT JOIN users u ON r.user_id = u.id
            ORDER BY r.created_at DESC
        ''')
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def update_review_status(review_id: int, status: str, admin_response: str = None):
    """Update review status (for admin)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE product_reviews 
        SET status = ?, admin_response = ?
        WHERE id = ?
    ''', (status, admin_response, review_id))
    
    conn.commit()
    conn.close()


# ===== COMMUNITY CREATIONS =====
def create_user_creation(user_id: int, username: str, platform: str, url: str, caption: Optional[str] = None) -> int:
    """Store a community upload entry."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO user_creations (user_id, username, platform, url, caption)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, username, platform, url, caption))
        conn.commit()
        creation_id = cursor.lastrowid
        conn.close()
        return creation_id
    except sqlite3.OperationalError as exc:
        conn.close()
        if 'no such table' in str(exc):
            init_database()
            conn_retry = get_db_connection()
            cursor_retry = conn_retry.cursor()
            cursor_retry.execute('''
                INSERT INTO user_creations (user_id, username, platform, url, caption)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, username, platform, url, caption))
            conn_retry.commit()
            creation_id = cursor_retry.lastrowid
            conn_retry.close()
            return creation_id
        raise


def get_user_creations(status: Optional[str] = 'approved', limit: Optional[int] = 6) -> List[Dict]:
    """Fetch community uploads, optionally filtered by status and limit."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = 'SELECT * FROM user_creations'
    params: List = []
    
    if status:
        query += ' WHERE status = ?'
        params.append(status)
    
    query += ' ORDER BY submitted_at DESC'
    
    if limit:
        query += ' LIMIT ?'
        params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def get_user_creations_by_user(user_id: int) -> List[Dict]:
    """Fetch all uploads submitted by a specific user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM user_creations
        WHERE user_id = ?
        ORDER BY submitted_at DESC
    ''', (user_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def update_user_creation_status(creation_id: int, status: str):
    """Update status of a user creation entry."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE user_creations
        SET status = ?
        WHERE id = ?
    ''', (status, creation_id))
    
    conn.commit()
    conn.close()


def delete_user_creation(creation_id: int):
    """Delete a user creation entry."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM user_creations WHERE id = ?', (creation_id,))
    
    conn.commit()
    conn.close()


def get_similar_products(product_sku: str, category: Optional[str] = None, limit: int = 4) -> List[Dict]:
    """Get similar products based on category."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if category:
        # Get products from the same category, excluding the current product
        cursor.execute('''
            SELECT * FROM products 
            WHERE category = ? AND sku != ?
            ORDER BY RANDOM()
            LIMIT ?
        ''', (category, product_sku, limit))
    else:
        # Get random products if no category
        cursor.execute('''
            SELECT * FROM products 
            WHERE sku != ?
            ORDER BY RANDOM()
            LIMIT ?
        ''', (product_sku, limit))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def parse_category_breadcrumb(category_string: Optional[str]) -> List[Dict[str, str]]:
    """
    Parse category string into breadcrumb items.
    
    Example:
        Input: "Cake & Desserts > Gels & Glazes"
        Output: [
            {"name": "Cake & Desserts", "url": "/products?category=Cake+%26+Desserts"},
            {"name": "Gels & Glazes", "url": "/products?category=Cake+%26+Desserts+%3E+Gels+%26+Glazes"}
        ]
    
    Args:
        category_string: Category string from database (e.g., "Parent > Child")
    
    Returns:
        List of breadcrumb items with name and URL
    """
    if not category_string:
        return []
    
    parts = category_string.split(' > ')
    breadcrumbs = []
    current_path = []
    
    for part in parts:
        current_path.append(part)
        full_path = ' > '.join(current_path)
        url = f"/products?category={quote(full_path)}"
        breadcrumbs.append({
            "name": part,
            "url": url
        })
    
    return breadcrumbs


def convert_google_drive_url(drive_url: Optional[str]) -> Optional[str]:
    """
    Convert Google Drive share link to direct image URL.
    
    Converts:
        https://drive.google.com/file/d/FILE_ID/view?usp=drive_link
    To:
        https://drive.google.com/uc?export=view&id=FILE_ID
    
    Also supports thumbnail format which is more reliable:
        https://drive.google.com/thumbnail?id=FILE_ID&sz=w1000
    
    Args:
        drive_url: Google Drive share URL
    
    Returns:
        Direct image URL or None if invalid
    """
    if not drive_url or not isinstance(drive_url, str):
        return None
    
    # Clean the URL (remove whitespace)
    drive_url = drive_url.strip()
    
    # Return None if empty string after stripping
    if not drive_url:
        return None
    
    # If already in thumbnail format, return as is
    if 'thumbnail?id=' in drive_url:
        return drive_url
    
    # Extract file ID from existing uc?export=view format and convert to thumbnail
    if 'uc?export=view' in drive_url and 'id=' in drive_url:
        file_id = drive_url.split('id=')[1].split('&')[0].split('#')[0]
        if file_id:
            # Convert to thumbnail format which is more reliable
            return f"https://drive.google.com/thumbnail?id={file_id}&sz=w1000"
    
    # If lh3.googleusercontent.com format, return as is (this is usually reliable)
    if 'lh3.googleusercontent.com' in drive_url:
        return drive_url
    
    # Extract file ID from Google Drive URL
    file_id = None
    
    # Try different URL patterns to extract file ID
    if '/file/d/' in drive_url:
        file_id = drive_url.split('/file/d/')[1].split('/')[0]
    elif 'id=' in drive_url:
        # Already has id parameter
        file_id = drive_url.split('id=')[1].split('&')[0].split('#')[0]
    elif '/d/' in drive_url:
        # Alternative format: /d/FILE_ID
        file_id = drive_url.split('/d/')[1].split('/')[0].split('?')[0]
    
    if file_id:
        # Use thumbnail format which is more reliable for public images
        # This format works better even if file sharing settings aren't perfect
        return f"https://drive.google.com/thumbnail?id={file_id}&sz=w1000"
    
    # If different format, return as is (might be a direct image URL)
    return drive_url

