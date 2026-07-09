# Quick Start Guide

## 🚀 Getting Started in 3 Steps

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
python app.py
```

Or use the provided scripts:
- **Windows**: Double-click `run.bat`
- **Linux/Mac**: Run `bash run.sh`

### Step 3: Access the Website

- **Customer Site**: http://localhost:5000
- **Admin Dashboard**: http://localhost:5000/admin/login
  - Username: `admin`
  - Password: `admin123`

## 📦 Optional: Seed Sample Data

To populate the database with sample products and categories:

```bash
python seed_database.py
```

## 🎯 What You Can Do

### As a Customer:
1. Browse products on the home page
2. Search and filter products
3. View product details
4. Add products to cart
5. Checkout and place orders

### As an Admin:
1. Login at `/admin/login`
2. View dashboard statistics
3. Manage products (add, edit, delete)
4. Manage categories
5. View and update orders

## 📁 Key Files

- `app.py` - Main Flask application
- `Bakery_Products_Reference.xlsx` - Reference data structure
- `seed_database.py` - Script to add sample data
- `templates/` - HTML templates
- `static/` - CSS, JavaScript, and uploads

## 🔧 Troubleshooting

**Issue**: Port 5000 already in use
- **Solution**: Change the port in `app.py` (line ~523): `app.run(debug=True, host='0.0.0.0', port=5001)`

**Issue**: Database errors
- **Solution**: Delete `bakery.db` and restart the app (it will recreate)

**Issue**: Images not showing
- **Solution**: Make sure `static/uploads/` folder exists and has proper permissions

## 📝 Next Steps

1. Change the admin password in `app.py`
2. Add your own products via admin panel
3. Customize the design in `static/css/`
4. Add product images via admin panel

Enjoy your bakery store! 🎂


