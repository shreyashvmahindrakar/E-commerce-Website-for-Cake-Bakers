# Bakery Store - Flask E-commerce Website

A modern, full-featured bakery e-commerce website built with Flask, featuring a beautiful UI and comprehensive admin dashboard.

## Features

### Customer Features
- 🏠 **Home Page** - Beautiful hero section with featured products
- 🛍️ **Product Catalog** - Browse products by category with search functionality
- 🔍 **Product Search** - Search products by name
- 🛒 **Shopping Cart** - Add, update, and remove items from cart
- 💳 **Checkout** - Simple checkout process
- 📱 **Responsive Design** - Works on all devices

### Admin Features
- 📊 **Dashboard** - Overview of products, orders, and statistics
- 📦 **Product Management** - Add, edit, delete products with image uploads
- 🏷️ **Category Management** - Organize products into categories
- 📋 **Order Management** - View and update order status
- 🔐 **Secure Authentication** - Admin login system

## Installation

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**
   ```bash
   python app.py
   ```

3. **Access the Website**
   - Customer Site: http://localhost:5000
   - Admin Dashboard: http://localhost:5000/admin/login
   - Default Admin Credentials:
     - Username: `admin`
     - Password: `admin123`

## Database Setup

The database will be automatically created when you first run the application. The default admin user will also be created automatically.

### Seed Sample Data (Optional)

To populate the database with sample products and categories:

```bash
python seed_database.py
```

## Project Structure

```
sample bakers/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── bakery.db                   # SQLite database (created automatically)
├── Bakery_Products_Reference.xlsx  # Reference data structure
├── templates/                  # HTML templates
│   ├── base.html              # Base template
│   ├── index.html             # Home page
│   ├── products.html          # Product listing
│   ├── product_detail.html    # Product details
│   ├── cart.html              # Shopping cart
│   ├── checkout.html          # Checkout page
│   ├── order_success.html    # Order confirmation
│   └── admin/                 # Admin templates
│       ├── base.html
│       ├── login.html
│       ├── dashboard.html
│       ├── products.html
│       ├── categories.html
│       └── orders.html
├── static/                    # Static files
│   ├── css/
│   │   ├── style.css         # Frontend styles
│   │   └── admin.css         # Admin styles
│   ├── js/
│   │   ├── main.js           # Frontend JavaScript
│   │   └── admin.js          # Admin JavaScript
│   └── uploads/              # Uploaded images
└── README.md                  # This file
```

## Database Models

### User
- Admin users for managing the store

### Category
- Product categories (Cakes, Desserts, Cookies, etc.)

### Product
- Product information with images, prices, stock, ratings

### Cart
- Shopping cart items (session-based)

### Order
- Customer orders with delivery information

### OrderItem
- Individual items in each order

## API Endpoints

### Customer Routes
- `/` - Home page
- `/products` - Product listing
- `/product/<slug>` - Product details
- `/cart` - Shopping cart
- `/checkout` - Checkout page
- `/add-to-cart` - Add product to cart (POST)
- `/update-cart` - Update cart quantity (POST)
- `/remove-from-cart` - Remove from cart (POST)

### Admin Routes
- `/admin/login` - Admin login
- `/admin/logout` - Admin logout
- `/admin/dashboard` - Admin dashboard
- `/admin/products` - Product management
- `/admin/product/add` - Add product
- `/admin/product/edit/<id>` - Edit product
- `/admin/product/delete/<id>` - Delete product
- `/admin/categories` - Category management
- `/admin/category/add` - Add category
- `/admin/category/edit/<id>` - Edit category
- `/admin/orders` - Order management
- `/admin/order/<id>` - Order details
- `/admin/order/update-status` - Update order status (POST)

## Reference Data

The `Bakery_Products_Reference.xlsx` file contains:
- Sample product data structure
- Category structure
- Example data based on Bakingo website

This file can be used as a reference for:
- Understanding the database structure
- Importing products
- Data migration

## Customization

### Change Admin Password
1. Login to admin panel
2. Or modify the default password in `app.py` (line ~470)

### Add More Categories
1. Login to admin panel
2. Go to Categories
3. Click "Add New Category"

### Upload Product Images
1. Go to Admin > Products > Add Product
2. Select an image file
3. Images are stored in `static/uploads/`

## Security Notes

⚠️ **Important**: Before deploying to production:
1. Change the `SECRET_KEY` in `app.py`
2. Change the default admin password
3. Use a production database (PostgreSQL, MySQL)
4. Set up proper file upload restrictions
5. Enable HTTPS
6. Add rate limiting
7. Implement CSRF protection (already included with Flask-WTF)

## Technologies Used

- **Backend**: Flask, SQLAlchemy
- **Frontend**: HTML5, CSS3, JavaScript
- **Database**: SQLite (development)
- **Styling**: Custom CSS with modern design
- **Icons**: Font Awesome
- **Fonts**: Google Fonts (Poppins)

## License

This project is open source and available for personal and commercial use.

## Support

For issues or questions, please check the code comments or create an issue in the repository.

---

**Enjoy your bakery store! 🎂🍰🧁**


