# Quick Start Guide - Mavee Foods Product Catalog

## 🚀 3-Step Setup

### Step 1: Import Products
```bash
python import_products_from_excel.py
```
✅ This creates the database and imports all products from `Mavee Foods.xlsx`

### Step 2: Start Server
```bash
python app_mavee.py
```
✅ Server starts at http://localhost:5000

### Step 3: View Website
- **Product List**: http://localhost:5000/products
- **Product Detail**: http://localhost:5000/products/MV_IG_Neutral_2.5kg

## 📋 What You Get

✅ Product listing page with grid layout  
✅ Product detail page with Amazon-inspired 3-column layout  
✅ Breadcrumb navigation from categories  
✅ Image gallery with thumbnails  
✅ Technical details table  
✅ Responsive design (mobile-friendly)  
✅ Category filtering  

## 🔄 Re-import Data

To update products after changing Excel file:
```bash
python import_products_from_excel.py
```

## 📁 Files Created

- `mavee_products.db` - SQLite database
- `models.py` - Database functions
- `app_mavee.py` - Flask application
- `import_products_from_excel.py` - Import script
- Templates in `templates_mavee/`
- Styles in `static_mavee/css/`

## 🎯 Key Features

- **Automatic Google Drive URL conversion** - Share links converted to direct image URLs
- **Smart breadcrumbs** - Generated from category hierarchy
- **Category filtering** - Click breadcrumb to filter products
- **Missing data handling** - Gracefully handles empty fields

That's it! Your product catalog is ready. 🎉


