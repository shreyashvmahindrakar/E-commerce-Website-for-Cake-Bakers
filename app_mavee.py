"""
Flask application for Mavee Foods product listing and detail pages

Routes:
    /                    -> Redirect to /products
    /products            -> Product listing page (with optional category filter)
    /products/<sku>      -> Product detail page

Usage:
    python app_mavee.py
"""

from flask import Flask, render_template, request, redirect, url_for, flash, abort, jsonify, session
from functools import wraps
from typing import Dict
import os
from werkzeug.utils import secure_filename
from models import (
    get_all_products, 
    get_product_by_sku, 
    get_products_by_category,
    search_products,
    get_all_categories,
    get_hierarchical_categories,
    get_product_variations,
    get_product_variant_skus,
    get_variant_sku_by_combinations,
    get_variant_by_sku,
    validate_coupon_code,
    mark_coupon_as_used,
    create_user,
    verify_user_password,
    get_user_by_username,
    create_order,
    get_user_orders,
    get_order_by_number,
    create_refund_request,
    get_user_refund_requests,
    get_user_messages,
    create_message,
    create_product_review,
    get_user_reviews,
    get_similar_products,
    parse_category_breadcrumb,
    convert_google_drive_url,
    init_database,
    create_user_creation,
    get_user_creations,
    get_user_creations_by_user
)
from urllib.parse import unquote

app = Flask(__name__, 
            template_folder='templates_mavee',
            static_folder='static_mavee')
app.config['SECRET_KEY'] = 'mavee-foods-secret-key-change-in-production'

# Ensure new tables exist even when running via WSGI
try:
    init_database()
except Exception as exc:
    print(f"[init_database] warning: {exc}")

# Allowed file extensions for image uploads
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.context_processor
def inject_categories():
    """Inject categories and current filters into all templates for the search dropdown."""
    try:
        categories = get_all_categories()
        hierarchical_categories = get_hierarchical_categories()
    except:
        categories = []
        hierarchical_categories = {}
    
    # Get current search and category from request args
    search_query = request.args.get('search', '').strip() if hasattr(request, 'args') else ''
    category_filter = request.args.get('category', '').strip() if hasattr(request, 'args') else ''
    if category_filter:
        try:
            category_filter = unquote(category_filter)
        except:
            pass
    
    return dict(
        all_categories=categories,
        hierarchical_categories=hierarchical_categories,
        search_query=search_query,
        category_filter=category_filter
    )


@app.route('/')
def index():
    """Home page with hero section and featured products."""
    # Get featured products (you can mark some as featured in admin later)
    all_products = get_all_products()
    
    # Process featured products - convert image URLs
    featured_products = []
    if all_products:
        for product in all_products[:12]:
            main_image = convert_google_drive_url(product.get('main_image'))
            # Only include if main_image is not None and not empty string
            if not main_image or (isinstance(main_image, str) and main_image.strip() == ''):
                main_image = None
            
            featured_products.append({
                'sku': product['sku'],
                'title': product.get('title', 'Untitled Product'),
                'brand': product.get('brand', ''),
                'category': product.get('category', ''),
                'mrp': product.get('mrp'),
                'sp': product.get('sp'),
                'main_image': main_image,
            })
    
    # Group products by category for category sections
    categories_data = {}
    all_categories = get_all_categories()
    
    for category in all_categories[:6]:  # Show top 6 categories
        category_products = get_products_by_category(category)
        if category_products:
            processed_category_products = []
            for product in category_products[:6]:  # 6 products per category
                main_image = convert_google_drive_url(product.get('main_image'))
                # Only include if main_image is not None and not empty string
                if not main_image or (isinstance(main_image, str) and main_image.strip() == ''):
                    main_image = None
                
                processed_category_products.append({
                    'sku': product['sku'],
                    'title': product.get('title', 'Untitled Product'),
                    'brand': product.get('brand', ''),
                    'category': product.get('category', ''),
                    'mrp': product.get('mrp'),
                    'sp': product.get('sp'),
                    'main_image': main_image,
                })
            if processed_category_products:
                categories_data[category] = processed_category_products
    
    # Get products with images for hero carousel (first 4 products with valid images)
    hero_products = []
    if all_products:
        for product in all_products:
            main_image = convert_google_drive_url(product.get('main_image'))
            if main_image and isinstance(main_image, str) and main_image.strip():
                hero_products.append({
                    'sku': product['sku'],
                    'title': product.get('title', 'Untitled Product'),
                    'main_image': main_image,
                    'category': product.get('category', ''),
                })
                if len(hero_products) >= 4:
                    break
    
    community_creations = get_user_creations(status=None, limit=8)
    
    return render_template('home.html',
                         featured_products=featured_products,
                         categories_data=categories_data,
                         all_categories=all_categories,
                         hero_products=hero_products,
                         community_creations=community_creations)


@app.route('/debug/products')
def debug_products():
    """Debug endpoint to check products (remove in production)."""
    from models import get_all_products
    products = get_all_products()
    return {
        'total_products': len(products) if products else 0,
        'sample_products': [
            {
                'sku': p['sku'],
                'title': p.get('title', '')[:50],
                'category': p.get('category', '')
            }
            for p in (products[:5] if products else [])
        ]
    }


@app.route('/products')
def product_list():
    """
    Product listing page with optional category filter and search.
    
    Query parameters:
        category: Optional category path to filter products
        search: Optional search query to search products
    """
    # Get search query and category filter from query parameters
    search_query = request.args.get('search', '').strip()
    category_filter = request.args.get('category', '').strip()
    
    # Decode category filter if present
    if category_filter:
        category_filter = unquote(category_filter)
    
    # Get all categories for dropdown
    all_categories = get_all_categories()
    
    # Fetch products based on search and/or category filter
    if search_query:
        # Search products
        products = search_products(search_query, category_filter if category_filter else None)
        page_title = f"Search Results for '{search_query}'"
        if category_filter:
            page_title += f" in {category_filter.split(' > ')[-1]}"
    elif category_filter:
        # Filter by category only
        products = get_products_by_category(category_filter)
        page_title = f"Products - {category_filter.split(' > ')[-1]}"
    else:
        # Show all products
        products = get_all_products()
        page_title = "All Products"
    
    # Process products for display
    processed_products = []
    if products:
        for product in products:
            # Get last part of category for display
            category_display = ""
            if product.get('category'):
                category_parts = product['category'].split(' > ')
                category_display = category_parts[-1] if category_parts else ""
            
            # Convert main image URL
            main_image = convert_google_drive_url(product.get('main_image'))
            # Only include if main_image is not None and not empty string
            if not main_image or (isinstance(main_image, str) and main_image.strip() == ''):
                main_image = None
            
            processed_products.append({
                'sku': product['sku'],
                'title': product.get('title', 'Untitled Product'),
                'brand': product.get('brand', ''),
                'category': category_display,
                'category_full': product.get('category', ''),
                'mrp': product.get('mrp'),
                'sp': product.get('sp'),
                'main_image': main_image,
            })
    
    # Debug: Print product count (remove in production)
    print(f"DEBUG: Found {len(products) if products else 0} products, processed {len(processed_products)} products")
    if category_filter:
        print(f"DEBUG: Category filter: '{category_filter}'")
    
    return render_template('product_list.html', 
                         products=processed_products,
                         page_title=page_title,
                         category_filter=category_filter,
                         search_query=search_query,
                         all_categories=all_categories)


@app.route('/api/validate-coupon', methods=['POST'])
def validate_coupon():
    """API endpoint to validate coupon code."""
    data = request.get_json()
    code = data.get('code', '').strip().upper()
    product_sku = data.get('product_sku', '').strip()
    user_id = session.get('user_id') if 'user_id' in session else None
    
    if not code or not product_sku:
        return jsonify({'valid': False, 'message': 'Code and product SKU required'}), 400
    
    result = validate_coupon_code(code, product_sku, user_id)
    return jsonify(result)


@app.route('/api/mark-coupon-used', methods=['POST'])
def mark_coupon_used():
    """API endpoint to mark coupon as used."""
    data = request.get_json()
    code = data.get('code', '').strip().upper()
    
    if not code:
        return jsonify({'success': False, 'message': 'Code required'}), 400
    
    mark_coupon_as_used(code)
    return jsonify({'success': True, 'message': 'Coupon marked as used'})


@app.route('/products/<sku>')
def product_detail(sku):
    """
    Product detail page for a specific SKU.
    
    Args:
        sku: Product SKU (unique identifier)
    """
    product = get_product_by_sku(sku)
    
    if not product:
        abort(404, description=f"Product with SKU '{sku}' not found")
    
    # Parse breadcrumb from category
    breadcrumbs = parse_category_breadcrumb(product.get('category'))
    
    # Convert all image URLs
    images = []
    image_fields = ['main_image', 'image1', 'image2', 'image3', 'image4']
    for field in image_fields:
        img_url = convert_google_drive_url(product.get(field))
        # Only add if img_url is not None and not empty string
        if img_url and isinstance(img_url, str) and img_url.strip():
            images.append(img_url)
    
    # Get bullet points (only non-empty ones)
    bullet_points = []
    for i in range(1, 5):
        bp = product.get(f'bp{i}', '').strip()
        if bp:
            bullet_points.append(bp)
    
    # Get product variations (size, flavor, color)
    variations = get_product_variations(sku)
    
    # Get variant SKUs (for variant card grid)
    variant_skus = get_product_variant_skus(sku)
    
    # Convert variant images
    for variant in variant_skus:
        if variant.get('variant_image'):
            variant_img_url = convert_google_drive_url(variant.get('variant_image'))
            # Only update if img_url is not None and not empty string
            if variant_img_url and isinstance(variant_img_url, str) and variant_img_url.strip():
                variant['variant_image'] = variant_img_url
            else:
                variant['variant_image'] = None
    
    # Get similar products
    similar_products = get_similar_products(sku, product.get('category'), limit=4)
    # Process similar products - convert image URLs
    processed_similar = []
    for similar_product in similar_products:
        main_image = convert_google_drive_url(similar_product.get('main_image'))
        if not main_image or (isinstance(main_image, str) and main_image.strip() == ''):
            main_image = None
        
        processed_similar.append({
            'sku': similar_product['sku'],
            'title': similar_product.get('title', 'Untitled Product'),
            'brand': similar_product.get('brand', ''),
            'mrp': similar_product.get('mrp'),
            'sp': similar_product.get('sp'),
            'main_image': main_image,
        })
    
    # Prepare product data for template
    product_data = {
        'sku': product['sku'],
        'title': product.get('title', 'Untitled Product'),
        'brand': product.get('brand', ''),
        'category': product.get('category', ''),
        'description': product.get('description', ''),
        'product_type': product.get('product_type', ''),
        'variations': product.get('variations', ''),
        'mrp': product.get('mrp'),
        'sp': product.get('sp'),
        'gst_percent': product.get('gst_percent'),
        'hsn_code': product.get('hsn_code'),
        'shelf_life': product.get('shelf_life', ''),
        'pack_weight_kg': product.get('pack_weight_kg'),
        'product_l_cm': product.get('product_l_cm'),
        'product_b_cm': product.get('product_b_cm'),
        'product_h_cm': product.get('product_h_cm'),
        'package_l_cm': product.get('package_l_cm'),
        'package_b_cm': product.get('package_b_cm'),
        'package_h_cm': product.get('package_h_cm'),
        'ean_number': product.get('ean_number', ''),
        'bullet_points': bullet_points,
        'images': images,
        'variation_options': variations,  # Add variations
        'variant_skus': variant_skus,  # Add variant SKUs for card grid
    }
    
    # Build combo bundles (base product + related items)
    combo_bundles = []
    combo_candidates = processed_similar[:3] if processed_similar else []
    
    def resolve_price(item: Dict) -> float:
        price = item.get('sp') or item.get('mrp') or 0
        try:
            return float(price)
        except (TypeError, ValueError):
            return 0.0
    
    base_image = None
    if product_data.get('images'):
        base_image = product_data['images'][0]
    elif product.get('main_image'):
        base_image = convert_google_drive_url(product.get('main_image'))
    
    base_item = {
        'sku': product_data['sku'],
        'title': product_data.get('title'),
        'brand': product_data.get('brand'),
        'sp': product_data.get('sp'),
        'mrp': product_data.get('mrp'),
        'main_image': base_image
    }
    
    bundle_presets = [
        {
            'name': 'Quick Bake Duo',
            'tag': '10% Combo Savings',
            'extra_count': 1,
            'description': 'Pair your hero ingredient with the perfect helper for everyday batches.'
        },
        {
            'name': 'Chef’s Special Trio',
            'tag': 'Pro Kit',
            'extra_count': 2,
            'description': 'Stock up on complementary essentials and prep layered desserts faster.'
        }
    ]
    
    for preset in bundle_presets:
        extra_needed = preset['extra_count']
        if len(combo_candidates) >= extra_needed:
            selected = combo_candidates[:extra_needed]
            bundle_items = [base_item] + selected
            priced_items = []
            total_price = 0.0
            
            for entry in bundle_items:
                item_price = resolve_price(entry)
                if item_price <= 0:
                    continue
                priced_items.append({
                    'title': entry.get('title', 'Mavee Product'),
                    'sku': entry.get('sku'),
                    'image': entry.get('main_image') or base_image,
                    'price': round(item_price, 2)
                })
                total_price += item_price
            
            if len(priced_items) >= 2 and total_price > 0:
                combo_price = round(total_price * 0.9, 2)
                savings = round(total_price - combo_price, 2)
                combo_bundles.append({
                    'name': preset['name'],
                    'tag': preset['tag'],
                    'description': preset['description'],
                    'items_list': priced_items,
                    'original_total': round(total_price, 2),
                    'combo_price': combo_price,
                    'savings': savings,
                    'discount_percent': 10
                })
    
    # Remove duplicate bundles (in case of identical totals)
    seen = set()
    unique_combo_bundles = []
    for bundle in combo_bundles:
        key = (bundle['name'], bundle['original_total'])
        if key in seen:
            continue
        seen.add(key)
        unique_combo_bundles.append(bundle)
    combo_bundles = unique_combo_bundles
    
    return render_template('product_detail.html',
                         product=product_data,
                         breadcrumbs=breadcrumbs,
                         similar_products=processed_similar,
                         combo_bundles=combo_bundles)


# ===== USER AUTHENTICATION =====
def login_required(f):
    """Decorator to require user login."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            # Check if this is an API request (JSON)
            if request.is_json or request.path.startswith('/api/') or request.path.startswith('/add-to-cart'):
                return jsonify({'success': False, 'message': 'Please login to continue', 'login_required': True}), 401
            flash('Please login to continue', 'error')
            return redirect(url_for('user_login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/user/register', methods=['GET', 'POST'])
def user_register():
    """User registration page."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        full_name = request.form.get('full_name', '').strip()
        phone = request.form.get('phone', '').strip()
        
        if not username or not email or not password:
            flash('All fields are required', 'error')
            return redirect(url_for('user_register'))
        
        if create_user(username, email, password, full_name, phone):
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('user_login'))
        else:
            flash('Username or email already exists', 'error')
    
    return render_template('user/register.html')


@app.route('/user/login', methods=['GET', 'POST'])
def user_login():
    """User login page."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        user = verify_user_password(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['user_logged_in'] = True
            flash('Login successful!', 'success')
            return redirect(url_for('user_profile'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('user/login.html')


@app.route('/user/logout')
def user_logout():
    """User logout."""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('product_list'))


@app.route('/user/profile')
@login_required
def user_profile():
    """User profile page with orders, messages, cart."""
    from models import get_all_reviews
    
    user_id = session.get('user_id')
    orders = get_user_orders(user_id)
    messages = get_user_messages(user_id)
    refund_requests = get_user_refund_requests(user_id)
    reviews = get_user_reviews(user_id)
    all_reviews = get_all_reviews(status='approved')  # Get all approved reviews
    creations = get_user_creations_by_user(user_id)
    
    return render_template('user/profile.html', 
                         orders=orders,
                         messages=messages,
                         refund_requests=refund_requests,
                         reviews=reviews,
                         all_reviews=all_reviews,
                         creations=creations)


@app.route('/upload-creation', methods=['POST'])
@login_required
def upload_creation():
    """Handle community upload submissions from profile."""
    user_id = session.get('user_id')
    username = session.get('username', 'Baker')
    
    platform = request.form.get('platform', '').strip().lower()
    content_url = request.form.get('content_url', '').strip()
    caption = request.form.get('caption', '').strip()
    
    allowed_platforms = {'instagram', 'youtube'}
    
    profile_creations = url_for('user_profile') + '#creations'
    
    if platform not in allowed_platforms:
        flash('Please pick Instagram or YouTube.', 'error')
        return redirect(profile_creations)
    
    if not content_url:
        flash('Please share a public reel or short URL.', 'error')
        return redirect(profile_creations)
    
    if platform == 'instagram' and 'instagram.com' not in content_url:
        flash('Please submit a valid Instagram link.', 'error')
        return redirect(profile_creations)
    
    if platform == 'youtube' and 'youtube.com' not in content_url and 'youtu.be' not in content_url:
        flash('Please submit a valid YouTube link.', 'error')
        return redirect(profile_creations)
    
    try:
        create_user_creation(user_id, username, platform, content_url, caption)
        flash('Thanks! Your reel will be reviewed within 24 hours.', 'success')
    except Exception as exc:
        flash(f'Unable to save your upload: {exc}', 'error')
    
    return redirect(profile_creations)


@app.route('/user/orders')
@login_required
def user_orders():
    """User orders page."""
    user_id = session.get('user_id')
    orders = get_user_orders(user_id)
    return render_template('user/orders.html', orders=orders)


@app.route('/user/refund/<order_number>', methods=['GET', 'POST'])
@login_required
def user_refund_request(order_number):
    """Create refund request for an order."""
    user_id = session.get('user_id')
    order = get_order_by_number(order_number)
    
    if not order or order['user_id'] != user_id:
        flash('Order not found', 'error')
        return redirect(url_for('user_orders'))
    
    if request.method == 'POST':
        reason = request.form.get('reason', '').strip()
        
        if not reason:
            flash('Please provide a reason for refund', 'error')
            return redirect(url_for('user_refund_request', order_number=order_number))
        
        # Handle file upload
        if 'product_image' not in request.files:
            flash('Please upload a product image', 'error')
            return redirect(url_for('user_refund_request', order_number=order_number))
        
        file = request.files['product_image']
        
        if file.filename == '':
            flash('Please select an image file', 'error')
            return redirect(url_for('user_refund_request', order_number=order_number))
        
        if file and allowed_file(file.filename):
            # Save file
            filename = secure_filename(f"{order_number}_{user_id}_{file.filename}")
            upload_folder = os.path.join('static_mavee', 'uploads', 'refunds')
            os.makedirs(upload_folder, exist_ok=True)
            filepath = os.path.join(upload_folder, filename)
            file.save(filepath)
            
            # Create URL for the saved image
            # Use absolute path that works for both apps
            image_url = f'/static_mavee/uploads/refunds/{filename}'
            
            # Store user image in current_images field
            # delivery_images will be added by admin/delivery system
            create_refund_request(
                order['id'],
                user_id,
                order_number,
                order['product_sku'],
                order['product_title'],
                reason,
                None,  # delivery_images - to be added by admin
                image_url  # current_images - user uploaded image
            )
            
            flash('Refund request submitted successfully', 'success')
            return redirect(url_for('user_profile'))
        else:
            flash('Invalid file type. Please upload an image (JPG, PNG, etc.)', 'error')
            return redirect(url_for('user_refund_request', order_number=order_number))
    
    return render_template('user/refund_request.html', order=order)


@app.route('/policies')
def policies():
    """Policies page (prepayment and refund)."""
    return render_template('policies.html')


@app.route('/submit-review', methods=['POST'])
@login_required
def submit_review():
    """Submit a product review."""
    user_id = session.get('user_id')
    
    order_number = request.form.get('order_number', '').strip()
    product_sku = request.form.get('product_sku', '').strip()
    product_title = request.form.get('product_title', '').strip()
    rating = int(request.form.get('rating', 5))
    review_text = request.form.get('review_text', '').strip()
    
    if not order_number or not product_sku or not review_text:
        flash('Please fill in all required fields', 'error')
        return redirect(url_for('user_profile'))
    
    if rating < 1 or rating > 5:
        flash('Rating must be between 1 and 5', 'error')
        return redirect(url_for('user_profile'))
    
    try:
        create_product_review(user_id, product_sku, product_title, order_number, rating, review_text)
        flash('Review submitted successfully! It will be reviewed by admin.', 'success')
    except Exception as e:
        flash(f'Error submitting review: {str(e)}', 'error')
    
    return redirect(url_for('user_profile'))


@app.route('/add-to-cart', methods=['POST'])
@login_required
def add_to_cart():
    """Add product to cart and create order."""
    user_id = session.get('user_id')
    data = request.get_json()
    
    product_sku = data.get('sku')
    quantity = int(data.get('quantity', 1))
    variant_sku = data.get('variant_sku')
    coupon_code = data.get('coupon_code')
    if coupon_code:
        coupon_code = coupon_code.strip().upper()
    combo_discount_percent = data.get('combo_discount_percent')
    try:
        combo_discount_percent = float(combo_discount_percent)
    except (TypeError, ValueError):
        combo_discount_percent = None
    
    if combo_discount_percent is not None and (combo_discount_percent <= 0 or combo_discount_percent > 50):
        combo_discount_percent = None
    
    # Get product data - check if variant SKU is provided
    if variant_sku:
        # Get variant data
        variant = get_variant_by_sku(variant_sku)
        if not variant:
            return jsonify({'success': False, 'message': 'Variant not found'}), 404
        
        # Use variant pricing
        price = variant.get('sp') or variant.get('mrp') or 0
        product_title = variant.get('title', variant.get('base_title', 'Product'))
        
        # Build variant title with attributes
        variant_parts = []
        if variant.get('size'):
            variant_parts.append(f"Size: {variant['size']}")
        if variant.get('flavor'):
            variant_parts.append(f"Flavor: {variant['flavor']}")
        if variant.get('color'):
            variant_parts.append(f"Color: {variant['color']}")
        
        if variant_parts:
            product_title = f"{product_title} ({', '.join(variant_parts)})"
    else:
        # Get base product data
        product = get_product_by_sku(product_sku)
        if not product:
            return jsonify({'success': False, 'message': 'Product not found'}), 404
        
        price = product.get('sp') or product.get('mrp') or 0
        product_title = product.get('title', 'Product')
    
    discount = 0
    
    # Apply coupon if provided
    if coupon_code:
        result = validate_coupon_code(coupon_code, product_sku, user_id)
        if result['valid']:
            discount = (price * result['discount_percent']) / 100
            mark_coupon_as_used(coupon_code)
    elif combo_discount_percent:
        discount = (price * combo_discount_percent) / 100
    
    # Create order
    order_number = create_order(
        user_id,
        variant_sku if variant_sku else product_sku,
        product_title,
        quantity,
        price,
        discount,
        coupon_code
    )
    
    return jsonify({
        'success': True,
        'message': 'Order placed successfully',
        'order_number': order_number
    })


@app.route('/api/creamy-chat', methods=['POST'])
def creamy_chat():
    """Lightweight Q&A endpoint for Creamy the chatbot."""
    data = request.get_json(silent=True) or {}
    question = (data.get('message') or '').strip()
    
    if not question:
        return jsonify({'message': "Creamy here! Ask me anything about our baking products or recipes."}), 400
    
    question_lc = question.lower()
    all_products = get_all_products() or []
    
    def shortlist(filter_keywords, limit=4):
        matches = []
        for prod in all_products:
            source_text = f"{prod.get('title', '')} {prod.get('category', '')}".lower()
            if any(keyword in source_text for keyword in filter_keywords):
                matches.append(prod)
            if len(matches) >= limit:
                break
        return matches
    
    def format_products(prod_list):
        if not prod_list:
            return None
        lines = []
        for prod in prod_list:
            title = (prod.get('title') or 'Baking Essential').strip()
            lines.append(f"• {title}")
        return "\n\n".join(lines)
    
    response = None
    
    if 'ingredient' in question_lc or ('need' in question_lc and 'cake' in question_lc):
        essentials = shortlist(['premix', 'mix', 'icing', 'powder', 'flavor', 'chocolate', 'fondant'])
        if not essentials:
            essentials = all_products[:4]
        product_block = format_products(essentials)
        extra_lines = "• Whipping cream mix\n\n• Glaze or sprinkle topper"
        response = (
            "Creamy: Try these from our shelf:\n\n"
            f"{product_block}\n\n"
            f"{extra_lines}"
        )
    elif 'step' in question_lc or 'how' in question_lc and 'make' in question_lc:
        response = (
            "Creamy: Quick steps:\n\n"
            "1. Mix premix + water/butter.\n\n"
            "2. Bake ~170°C till toothpick clean.\n\n"
            "3. Cool, then spread whipping cream/mousse.\n\n"
            "4. Dust or glaze. Done!"
        )
    elif 'video' in question_lc or 'reel' in question_lc:
        response = (
            "Creamy: Scroll down to the Bakers' Spotlight section on the home page. "
            "You'll see community reels and shorts showing exactly how other creators use Mavee ingredients."
        )
    else:
        featured = shortlist(['premium', 'best', 'chef', 'signature'])
        product_block = format_products(featured)
        fallback = (
            "Creamy: Ask me for ingredient lists, quick steps, or decorating tips.\n\n"
            "Example: 'Ingredients for cheesecake'.\n\n"
            "Example: 'How to frost cupcakes'."
        )
        if product_block:
            response = f"{fallback}\n\nStaff picks right now:\n{product_block}"
        else:
            response = fallback
    
    return jsonify({'message': response})


@app.errorhandler(404)
def not_found(error):
    """Custom 404 error page."""
    return render_template('404.html', error=error), 404


if __name__ == '__main__':
    # Initialize database on startup (creates table if doesn't exist)
    init_database()
    
    print("="*50)
    print("Mavee Foods - Product Catalog")
    print("="*50)
    print("Starting Flask server...")
    print("Access the website at: http://localhost:5000")
    print("="*50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)

