"""
Flask Admin Panel for Mavee Foods
Admin web interface for managing products and variations

Routes:
    /admin/login          -> Admin login page
    /admin/dashboard      -> Admin dashboard
    /admin/products       -> Product management
    /admin/variations     -> Variations management
    /admin/logout         -> Logout

Usage:
    python app_admin.py
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, url_for as flask_url_for
from models import (
    get_all_products,
    get_product_by_sku,
    get_product_variations,
    add_product_variation,
    delete_product_variation,
    delete_all_product_variations,
    get_product_variant_skus,
    add_product_variant_sku,
    delete_product_variant_sku,
    create_coupon_code,
    get_all_coupon_codes,
    delete_coupon_code,
    get_all_refund_requests,
    update_refund_status,
    create_message,
    get_all_reviews,
    update_review_status,
    get_revenue_dashboard_data,
    get_user_creations,
    update_user_creation_status,
    delete_user_creation,
    get_db_connection,
    init_database
)
from admin_models import (
    init_admin_database,
    verify_admin_password,
    get_admin_by_username
)
import os
import re

app = Flask(__name__,
            template_folder='templates_admin',
            static_folder='static_admin')
app.config['SECRET_KEY'] = 'mavee-admin-secret-key-change-in-production'

# Also serve static files from static_mavee for uploaded images
from flask import send_from_directory

@app.route('/static_mavee/<path:filename>')
def serve_mavee_static(filename):
    """Serve static files from static_mavee folder."""
    return send_from_directory('static_mavee', filename)


def login_required(f):
    """Decorator to require admin login."""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged_in' not in session:
            flash('Please login to access admin panel', 'error')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def index():
    """Redirect root to admin login."""
    return redirect(url_for('admin_login'))


@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        admin = verify_admin_password(username, password)
        if admin:
            session['admin_logged_in'] = True
            session['admin_username'] = admin['username']
            session['admin_id'] = admin['id']
            flash('Login successful!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('admin/login.html')


@app.route('/admin/logout')
def admin_logout():
    """Admin logout."""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('admin_login'))


@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    """Admin dashboard."""
    products = get_all_products()
    
    stats = {
        'total_products': len(products) if products else 0,
        'products_with_variations': 0,
        'total_variations': 0
    }
    
    # Count products with variations and add variations_count to each product
    recent_products = []
    if products:
        # Process all products for stats
        for product in products:
            variations = get_product_variations(product['sku'])
            total_vars = len(variations['size']) + len(variations['flavor']) + len(variations['color'])
            
            if total_vars > 0:
                stats['products_with_variations'] += 1
                stats['total_variations'] += total_vars
        
        # Process recent 10 products for display
        for product in products[:10]:
            variations = get_product_variations(product['sku'])
            total_vars = len(variations['size']) + len(variations['flavor']) + len(variations['color'])
            
            # Add variations_count to product dict
            product_dict = dict(product)  # Convert Row to dict
            product_dict['variations_count'] = total_vars
            recent_products.append(product_dict)
    
    return render_template('admin/dashboard.html', 
                         stats=stats,
                         recent_products=recent_products)


@app.route('/admin/revenue')
@login_required
def admin_revenue():
    """Revenue overview page."""
    dashboard = get_revenue_dashboard_data()
    return render_template('admin/revenue.html', dashboard=dashboard)


@app.route('/admin/products')
@login_required
def admin_products():
    """Product management page."""
    products = get_all_products()
    
    # Get variations count for each product
    products_with_vars = []
    if products:
        for product in products:
            variations = get_product_variations(product['sku'])
            total_vars = len(variations['size']) + len(variations['flavor']) + len(variations['color'])
            
            # Convert Row to dict and add variations_count
            product_dict = dict(product)
            product_dict['variations_count'] = total_vars
            products_with_vars.append(product_dict)
    
    return render_template('admin/products.html', products=products_with_vars)


@app.route('/admin/variations/<sku>')
@login_required
def admin_variations(sku):
    """Manage variations for a specific product."""
    product = get_product_by_sku(sku)
    
    if not product:
        flash('Product not found', 'error')
        return redirect(url_for('admin_products'))
    
    variations = get_product_variations(sku)
    
    return render_template('admin/variations.html',
                         product=product,
                         variations=variations,
                         sku=sku)


@app.route('/admin/variations/<sku>/add', methods=['POST'])
@login_required
def admin_add_variation(sku):
    """Add variation to product."""
    variation_type = request.form.get('variation_type', '').strip().lower()
    variation_value = request.form.get('variation_value', '').strip()
    
    if not variation_type or not variation_value:
        flash('Please provide both type and value', 'error')
        return redirect(url_for('admin_variations', sku=sku))
    
    if variation_type not in ['size', 'flavor', 'color']:
        flash('Invalid variation type', 'error')
        return redirect(url_for('admin_variations', sku=sku))
    
    add_product_variation(sku, variation_type, variation_value)
    flash(f'Added {variation_type}: {variation_value}', 'success')
    
    return redirect(url_for('admin_variations', sku=sku))


@app.route('/admin/variations/<sku>/delete', methods=['POST'])
@login_required
def admin_delete_variation(sku):
    """Delete variation from product."""
    variation_type = request.form.get('variation_type', '').strip().lower()
    variation_value = request.form.get('variation_value', '').strip()
    
    if not variation_type or not variation_value:
        flash('Invalid request', 'error')
        return redirect(url_for('admin_variations', sku=sku))
    
    delete_product_variation(sku, variation_type, variation_value)
    flash(f'Deleted {variation_type}: {variation_value}', 'success')
    
    return redirect(url_for('admin_variations', sku=sku))


@app.route('/admin/variations/<sku>/clear', methods=['POST'])
@login_required
def admin_clear_variations(sku):
    """Clear all variations for a product."""
    variation_type = request.form.get('variation_type', '').strip().lower()
    
    if variation_type:
        delete_all_product_variations(sku, variation_type)
        flash(f'Cleared all {variation_type} variations', 'success')
    else:
        delete_all_product_variations(sku)
        flash('Cleared all variations', 'success')
    
    return redirect(url_for('admin_variations', sku=sku))


ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/admin/variations/<sku>/variants', methods=['GET', 'POST'])
@login_required
def admin_variant_skus(sku):
    """Manage variant SKUs for a product."""
    product = get_product_by_sku(sku)
    
    if not product:
        flash('Product not found', 'error')
        return redirect(url_for('admin_products'))
    
    variant_skus = get_product_variant_skus(sku)
    
    if request.method == 'POST':
        from werkzeug.utils import secure_filename
        import re
        
        # Get variant details
        size = request.form.get('size', '').strip() or None
        flavor = request.form.get('flavor', '').strip() or None
        color = request.form.get('color', '').strip() or None
        mrp = request.form.get('mrp', '').strip()
        sp = request.form.get('sp', '').strip()
        discount_percent = request.form.get('discount_percent', '').strip()
        stock = request.form.get('stock', '0').strip()
        
        # Validate that at least flavor, size, or color is provided
        if not flavor and not size and not color:
            flash('Please provide at least Flavor, Size, or Color for the variant', 'error')
            return redirect(url_for('admin_variant_skus', sku=sku))
        
        # Auto-generate variant SKU from base SKU + flavor/size/color
        variant_parts = []
        if flavor:
            # Clean flavor name for SKU (remove spaces, special chars)
            clean_flavor = re.sub(r'[^a-zA-Z0-9]', '', flavor.replace(' ', '_'))
            variant_parts.append(clean_flavor)
        if size:
            clean_size = re.sub(r'[^a-zA-Z0-9]', '', size.replace(' ', '_'))
            variant_parts.append(clean_size)
        if color:
            clean_color = re.sub(r'[^a-zA-Z0-9]', '', color.replace(' ', '_'))
            variant_parts.append(clean_color)
        
        # Generate variant SKU: base_sku + variant parts
        variant_sku = f"{sku}_{'_'.join(variant_parts)}"
        
        # Check if this variant SKU already exists
        existing_variants = get_product_variant_skus(sku)
        base_variant_sku = variant_sku
        counter = 1
        while any(v.get('variant_sku') == variant_sku for v in existing_variants):
            variant_sku = f"{base_variant_sku}_{counter}"
            counter += 1
        
        # Handle image upload (use the generated variant_sku)
        variant_image = None
        if 'variant_image' in request.files:
            file = request.files['variant_image']
            if file and file.filename != '' and allowed_file(file.filename):
                # Create upload directory
                upload_folder = os.path.join('static_mavee', 'uploads', 'variants')
                os.makedirs(upload_folder, exist_ok=True)
                
                # Save file using the auto-generated variant_sku
                filename = secure_filename(f"{variant_sku}_{file.filename}")
                filepath = os.path.join(upload_folder, filename)
                file.save(filepath)
                
                # Create URL for the saved image
                variant_image = f'/static_mavee/uploads/variants/{filename}'
        
        try:
            mrp_val = float(mrp) if mrp else None
            sp_val = float(sp) if sp else None
            discount_val = float(discount_percent) if discount_percent else None
            stock_val = int(stock) if stock else 0
            
            # Calculate discount if not provided
            if mrp_val and sp_val and not discount_val:
                discount_val = ((mrp_val - sp_val) / mrp_val) * 100
            
            # Check if variant SKU already exists (globally, not just for this product)
            existing_variants = get_product_variant_skus(sku)
            variant_exists = any(v.get('variant_sku') == variant_sku for v in existing_variants)
            
            if variant_exists:
                flash(f'Error: Variant SKU "{variant_sku}" already exists! Please use a different SKU to create a new variant card.', 'error')
                return redirect(url_for('admin_variant_skus', sku=sku))
            
            # Always INSERT new variant (never update)
            add_product_variant_sku(sku, variant_sku, size, flavor, color, 
                                  mrp_val, sp_val, discount_val, stock_val, variant_image=variant_image)
            flash(f'New variant card "{variant_sku}" added successfully!', 'success')
        except ValueError as e:
            flash(f'Error: {str(e)}', 'error')
        except Exception as e:
            flash(f'Error adding variant: {str(e)}', 'error')
        
        return redirect(url_for('admin_variant_skus', sku=sku))
    
    return render_template('admin/variant_skus.html',
                         product=product,
                         variant_skus=variant_skus,
                         sku=sku)


@app.route('/admin/variations/<sku>/variants/delete', methods=['POST'])
@login_required
def admin_delete_variant_sku(sku):
    """Delete a variant SKU."""
    variant_sku = request.form.get('variant_sku', '').strip()
    
    if not variant_sku:
        flash('Variant SKU is required', 'error')
        return redirect(url_for('admin_variant_skus', sku=sku))
    
    delete_product_variant_sku(variant_sku)
    flash(f'Variant SKU {variant_sku} deleted', 'success')
    
    return redirect(url_for('admin_variant_skus', sku=sku))


@app.route('/admin/coupons')
@login_required
def admin_coupons():
    """Coupon codes management page."""
    coupons = get_all_coupon_codes()
    return render_template('admin/coupons.html', coupons=coupons)


@app.route('/admin/coupons/create', methods=['GET', 'POST'])
@login_required
def admin_create_coupon():
    """Create a new coupon code."""
    if request.method == 'POST':
        discount_percent = request.form.get('discount_percent', '').strip()
        applies_to = request.form.get('applies_to', 'all').strip()
        product_skus = request.form.get('product_skus', '').strip()
        for_new_users_only = request.form.get('for_new_users_only') == '1'
        
        try:
            discount = float(discount_percent)
            if discount <= 0 or discount > 100:
                flash('Discount must be between 1 and 100', 'error')
                return redirect(url_for('admin_create_coupon'))
            
            if applies_to == 'specific' and not product_skus:
                flash('Please select at least one product', 'error')
                return redirect(url_for('admin_create_coupon'))
            
            code = create_coupon_code(discount, applies_to, product_skus if applies_to == 'specific' else None, for_new_users_only)
            
            coupon_type = "New Users Only" if for_new_users_only else "All Users"
            flash(f'Coupon code created: {code} ({coupon_type})', 'success')
            return redirect(url_for('admin_coupons'))
        except ValueError:
            flash('Invalid discount percentage', 'error')
            return redirect(url_for('admin_create_coupon'))
    
    products = get_all_products()
    return render_template('admin/create_coupon.html', products=products)


@app.route('/admin/coupons/delete', methods=['POST'])
@login_required
def admin_delete_coupon():
    """Delete a coupon code."""
    code = request.form.get('code', '').strip()
    
    if not code:
        flash('Coupon code is required', 'error')
        return redirect(url_for('admin_coupons'))
    
    delete_coupon_code(code)
    flash(f'Coupon code {code} deleted', 'success')
    return redirect(url_for('admin_coupons'))


@app.route('/admin/refunds')
@login_required
def admin_refunds():
    """Refund management page."""
    refunds = get_all_refund_requests()
    return render_template('admin/refunds.html', refunds=refunds)


@app.route('/admin/refunds/<int:request_id>/approve', methods=['POST'])
@login_required
def admin_approve_refund(request_id):
    """Approve refund and process payment."""
    refunds = get_all_refund_requests()
    refund = next((r for r in refunds if r['id'] == request_id), None)
    
    if not refund:
        flash('Refund request not found', 'error')
        return redirect(url_for('admin_refunds'))
    
    # Update status
    update_refund_status(request_id, 'approved', 'Refund approved and processed')
    
    # Create message for user
    create_message(
        refund['user_id'],
        'Refund Approved',
        f'Your refund request for order {refund["order_number"]} has been approved. Payment will be processed shortly.'
    )
    
    flash('Refund approved and payment gateway notified', 'success')
    return redirect(url_for('admin_refunds'))


@app.route('/admin/refunds/<int:request_id>/reject', methods=['POST'])
@login_required
def admin_reject_refund(request_id):
    """Reject refund request."""
    reason = request.form.get('rejection_reason', '').strip()
    
    if not reason:
        flash('Please provide a rejection reason', 'error')
        return redirect(url_for('admin_refunds'))
    
    refunds = get_all_refund_requests()
    refund = next((r for r in refunds if r['id'] == request_id), None)
    
    if not refund:
        flash('Refund request not found', 'error')
        return redirect(url_for('admin_refunds'))
    
    # Update status
    update_refund_status(request_id, 'rejected', reason)
    
    # Create message for user
    create_message(
        refund['user_id'],
        'Refund Rejected',
        f'Your refund request for order {refund["order_number"]} has been rejected. Reason: {reason}'
    )
    
    flash('Refund rejected and user notified', 'success')
    return redirect(url_for('admin_refunds'))


@app.route('/admin/refunds/<int:request_id>/add-delivery-images', methods=['POST'])
@login_required
def admin_add_delivery_images(request_id):
    """Add delivery images to refund request."""
    from werkzeug.utils import secure_filename
    import os
    
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    
    def allowed_file(filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
    
    # Handle file uploads
    uploaded_files = request.files.getlist('delivery_images')
    image_urls = []
    
    if not uploaded_files or all(f.filename == '' for f in uploaded_files):
        flash('Please select at least one image file', 'error')
        return redirect(url_for('admin_refunds'))
    
    for file in uploaded_files:
        if file and allowed_file(file.filename):
            filename = secure_filename(f"delivery_{request_id}_{file.filename}")
            upload_folder = os.path.join('static_mavee', 'uploads', 'refunds', 'delivery')
            os.makedirs(upload_folder, exist_ok=True)
            filepath = os.path.join(upload_folder, filename)
            file.save(filepath)
            
            # Create URL for the saved image - use absolute path
            image_url = f'/static_mavee/uploads/refunds/delivery/{filename}'
            image_urls.append(image_url)
    
    if not image_urls:
        flash('No valid images uploaded', 'error')
        return redirect(url_for('admin_refunds'))
    
    # Update refund request with delivery images (comma-separated URLs)
    delivery_images_str = ','.join(image_urls)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE refund_requests 
        SET delivery_images = ?
        WHERE id = ?
    ''', (delivery_images_str, request_id))
    
    conn.commit()
    conn.close()
    
    flash(f'Delivery images ({len(image_urls)}) added successfully', 'success')
    return redirect(url_for('admin_refunds'))


@app.route('/admin/creations')
@login_required
def admin_creations():
    """Manage user-submitted reels & shorts."""
    status_filter = request.args.get('status', 'pending')
    status_param = None if status_filter == 'all' else status_filter
    
    creations = get_user_creations(status=status_param, limit=None)
    
    for creation in creations:
        link = creation.get('url', '') or ''
        embed_url = None
        if creation.get('platform') == 'instagram':
            match = re.search(r'(?:reel|p)/([a-zA-Z0-9_-]+)', link)
            if match:
                shortcode = match.group(1)
                embed_url = f"https://www.instagram.com/p/{shortcode}/embed/"
        elif creation.get('platform') == 'youtube':
            video_id = None
            if 'watch?v=' in link:
                video_id = link.split('v=')[-1].split('&')[0]
            elif 'youtu.be/' in link:
                video_id = link.split('youtu.be/')[-1].split('?')[0]
            elif 'shorts/' in link:
                video_id = link.split('shorts/')[-1].split('?')[0]
            if video_id:
                embed_url = f"https://www.youtube.com/embed/{video_id}"
        creation['embed_url'] = embed_url
    
    return render_template('admin/creations.html',
                           creations=creations,
                           status_filter=status_filter)


@app.route('/admin/creations/<int:creation_id>/status', methods=['POST'])
@login_required
def admin_update_creation_status(creation_id: int):
    """Approve, reject, or reset a community upload."""
    status = request.form.get('status', '').strip().lower()
    
    if status not in {'pending', 'approved', 'rejected'}:
        flash('Invalid status selection.', 'error')
        return redirect(request.referrer or url_for('admin_creations'))
    
    update_user_creation_status(creation_id, status)
    flash(f'Creation status updated to {status.title()}.', 'success')
    return redirect(request.referrer or url_for('admin_creations'))


@app.route('/admin/creations/<int:creation_id>/delete', methods=['POST'])
@login_required
def admin_delete_creation(creation_id: int):
    """Delete a community upload."""
    delete_user_creation(creation_id)
    flash('Creation entry deleted.', 'success')
    return redirect(request.referrer or url_for('admin_creations'))


@app.route('/admin/reviews')
@login_required
def admin_reviews():
    """Reviews management page."""
    status_filter = request.args.get('status', 'all')
    
    if status_filter == 'all':
        reviews = get_all_reviews()
    else:
        reviews = get_all_reviews(status=status_filter)
    
    return render_template('admin/reviews.html', reviews=reviews, status_filter=status_filter)


@app.route('/admin/reviews/<int:review_id>/approve', methods=['POST'])
@login_required
def admin_approve_review(review_id):
    """Approve a review."""
    reviews = get_all_reviews()
    review = next((r for r in reviews if r['id'] == review_id), None)
    
    if not review:
        flash('Review not found', 'error')
        return redirect(url_for('admin_reviews'))
    
    # Update status
    update_review_status(review_id, 'approved', 'Review approved and published')
    
    flash('Review approved and published', 'success')
    return redirect(url_for('admin_reviews'))


@app.route('/admin/reviews/<int:review_id>/reject', methods=['POST'])
@login_required
def admin_reject_review(review_id):
    """Reject a review."""
    reason = request.form.get('rejection_reason', '').strip()
    
    if not reason:
        flash('Please provide a rejection reason', 'error')
        return redirect(url_for('admin_reviews'))
    
    reviews = get_all_reviews()
    review = next((r for r in reviews if r['id'] == review_id), None)
    
    if not review:
        flash('Review not found', 'error')
        return redirect(url_for('admin_reviews'))
    
    # Update status
    update_review_status(review_id, 'rejected', reason)
    
    # Create message for user
    create_message(
        review['user_id'],
        'Review Rejected',
        f'Your review for {review.get("product_title", "product")} has been rejected. Reason: {reason}'
    )
    
    flash('Review rejected and user notified', 'success')
    return redirect(url_for('admin_reviews'))


@app.route('/admin/reviews/<int:review_id>/reply', methods=['POST'])
@login_required
def admin_reply_review(review_id):
    """Reply to a review."""
    admin_response = request.form.get('admin_response', '').strip()
    
    if not admin_response:
        flash('Please enter a reply message', 'error')
        return redirect(url_for('admin_reviews'))
    
    reviews = get_all_reviews()
    review = next((r for r in reviews if r['id'] == review_id), None)
    
    if not review:
        flash('Review not found', 'error')
        return redirect(url_for('admin_reviews'))
    
    # Update review with admin response and mark as approved
    update_review_status(review_id, 'approved', admin_response)
    
    # Create message for user
    create_message(
        review['user_id'],
        'Response to Your Review',
        f'Admin has responded to your review for {review.get("product_title", "product")}: {admin_response}'
    )
    
    flash('Reply sent to user successfully', 'success')
    return redirect(url_for('admin_reviews'))


if __name__ == '__main__':
    # Initialize databases
    init_database()
    init_admin_database()
    
    print("="*60)
    print("Mavee Foods - Admin Panel")
    print("="*60)
    print("Starting admin server...")
    print("Access at: http://localhost:5001/admin/login")
    print("Default credentials: admin / admin123")
    print("="*60)
    
    app.run(debug=True, host='0.0.0.0', port=5001)

