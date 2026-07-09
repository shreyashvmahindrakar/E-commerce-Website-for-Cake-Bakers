# Mavee Foods - Product Catalog

A Flask-based e-commerce product listing and detail interface, inspired by Amazon's layout, with data imported from Excel.

## 📁 Project Structure

```
.
├── app_mavee.py                      # Main Flask application
├── models.py                         # Database models and helper functions
├── import_products_from_excel.py    # Script to import data from Excel
├── Mavee Foods.xlsx                  # Source Excel file (company database)
├── mavee_products.db                # SQLite database (created automatically)
├── templates_mavee/                  # Jinja2 templates
│   ├── base.html
│   ├── product_list.html
│   ├── product_detail.html
│   └── 404.html
└── static_mavee/                     # Static files
    └── css/
        └── styles.css
```

## 🚀 Quick Start

### Step 1: Install Dependencies

```bash
pip install flask openpyxl
```

### Step 2: Import Products from Excel

Run the import script to populate the database:

```bash
python import_products_from_excel.py
```

This will:
- Read `Mavee Foods.xlsx` from the project root
- Create `mavee_products.db` SQLite database
- Create `products` table with all required columns
- Import/update all products from Excel

**Expected Output:**
```
==================================================
Mavee Foods - Product Import Script
==================================================

Reading Mavee Foods.xlsx...
Initializing database...
Found columns: 29

Imported: MV_IG_Neutral_2.5kg - Ice Glaze - Neutral | Premium Gels...
...

==================================================
Import Summary:
  Imported: 20 products
  Updated: 0 products
  Errors: 0 rows
  Total processed: 20 rows
==================================================

Import completed!
```

### Step 3: Run the Flask Application

```bash
python app_mavee.py
```

The server will start at: **http://localhost:5000**

### Step 4: Access the Website

- **Product Listing**: http://localhost:5000/products
- **Product Detail**: http://localhost:5000/products/<SKU>
  - Example: http://localhost:5000/products/MV_IG_Neutral_2.5kg

## 📊 Database Schema

The `products` table includes the following columns (mapped from Excel):

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key (auto-increment) |
| sku | TEXT | Unique product identifier |
| title | TEXT | Full product title |
| description | TEXT | Long product description |
| product_type | TEXT | Product type (from "Product" column) |
| variations | TEXT | Product variations |
| brand | TEXT | Brand name |
| category | TEXT | Full category path (e.g., "Parent > Child") |
| mrp | REAL | Maximum Retail Price |
| sp | REAL | Selling Price |
| hsn_code | INTEGER | HSN Code |
| gst_percent | REAL | GST percentage (as decimal, e.g., 0.05 for 5%) |
| pack_weight_kg | REAL | Pack weight in kilograms |
| product_l_cm | REAL | Product length (cm) |
| product_b_cm | REAL | Product breadth (cm) |
| product_h_cm | REAL | Product height (cm) |
| package_l_cm | REAL | Package length (cm) |
| package_b_cm | REAL | Package breadth (cm) |
| package_h_cm | REAL | Package height (cm) |
| shelf_life | TEXT | Shelf life information |
| ean_number | TEXT | EAN barcode number |
| bp1, bp2, bp3, bp4 | TEXT | Bullet points 1-4 |
| main_image | TEXT | Main product image URL |
| image1, image2, image3, image4 | TEXT | Additional product image URLs |

## 🔄 Re-importing Data

To update the database with new/changed data from Excel:

```bash
python import_products_from_excel.py
```

The script will:
- **Insert** new products (not in database)
- **Update** existing products (matched by SKU)
- Handle missing/empty values safely

## 🎨 Features

### Product Listing Page (`/products`)

- Grid layout of product cards
- Shows: Image, Title, Brand, Category, MRP, Selling Price
- Hover effects on product cards
- Category filtering via query parameter: `/products?category=Cake+%26+Desserts`

### Product Detail Page (`/products/<sku>`)

**Layout (3-column on desktop):**

1. **Left Column**: 
   - Main product image
   - Thumbnail gallery (if multiple images)

2. **Middle Column**:
   - Product title
   - Brand, SKU, EAN, Category
   - Bullet points (BP 1-4)
   - Full description

3. **Right Column (Buy Box)**:
   - MRP and Selling Price (highlighted)
   - GST information
   - Quantity selector (1-5)
   - "Add to Cart" button
   - Additional product info

4. **Below Main Section**:
   - Technical details table
   - HSN Code, Shelf Life, Dimensions, etc.

**Breadcrumb Navigation:**
- Automatically generated from category path
- Example: `Home > Cake & Desserts > Gels & Glazes > [Product Title]`
- Each level links to filtered product listing

## 🖼️ Image Handling

### Google Drive URLs

The import script automatically converts Google Drive share links to direct image URLs:

**Input:**
```
https://drive.google.com/file/d/FILE_ID/view?usp=drive_link
```

**Output:**
```
https://drive.google.com/uc?export=view&id=FILE_ID
```

### Missing Images

- If no image URL is provided, a placeholder is shown
- Images that fail to load show a "No Image" placeholder

## 🔧 Customization

### Change Database Path

Edit `models.py`:
```python
DB_PATH = 'your_custom_path.db'
```

### Modify Templates

Templates are in `templates_mavee/`:
- `base.html` - Base layout with header/footer
- `product_list.html` - Product grid listing
- `product_detail.html` - Product detail page
- `404.html` - Error page

### Adjust Styling

Edit `static_mavee/css/styles.css` to customize:
- Colors (CSS variables in `:root`)
- Layout spacing
- Responsive breakpoints

### Add More Fields

1. Add column to Excel file
2. Update `column_mapping` in `import_products_from_excel.py`
3. Add field to database schema in `models.py` (`init_database()`)
4. Display in templates (`product_detail.html`)

## 📝 Notes

### Breadcrumb Generation

Breadcrumbs are automatically generated from the `Category` column:
- Split by `' > '` separator
- Each level becomes a clickable link
- Links filter products by category path

Example category: `"Cake & Desserts > Gels & Glazes"`
- Breadcrumb: `Home > Cake & Desserts > Gels & Glazes > [Product]`

### Category Filtering

Products can be filtered by category:
- URL: `/products?category=Cake+%26+Desserts+%3E+Gels+%26+Glazes`
- Uses URL encoding for special characters
- Filter matches exact category or subcategories

## 🐛 Troubleshooting

### Import Errors

**Issue**: "Mavee Foods.xlsx not found"
- **Solution**: Ensure Excel file is in the project root directory

**Issue**: "Column not found"
- **Solution**: Check Excel column names match expected format (case-sensitive)

### Database Errors

**Issue**: "Database is locked"
- **Solution**: Close any other applications accessing the database file

**Issue**: "Table doesn't exist"
- **Solution**: Run `import_products_from_excel.py` to create the table

### Image Issues

**Issue**: Images not loading
- **Solution**: Check Google Drive URLs are accessible (may need to make files public)
- Check browser console for CORS errors

## 🔐 Security Notes

⚠️ **Before deploying to production:**
1. Change `SECRET_KEY` in `app_mavee.py`
2. Use a production database (PostgreSQL, MySQL)
3. Add authentication/authorization
4. Implement rate limiting
5. Validate and sanitize all inputs
6. Use HTTPS

## 📄 License

This project is for internal use by Mavee Foods.

---

**Built with Flask, SQLite, and Jinja2** 🚀


