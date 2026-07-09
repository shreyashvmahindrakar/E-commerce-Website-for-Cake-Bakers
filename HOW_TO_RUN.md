# How to Run the Bakery Website

## Step-by-Step Instructions

### Step 1: Install Python Dependencies

Open your terminal/command prompt in the project folder and run:

```bash
pip install -r requirements.txt
```

This will install all required packages:
- Flask
- Flask-SQLAlchemy
- Flask-Login
- Flask-WTF
- Werkzeug
- openpyxl
- python-dotenv

### Step 2: Run the Flask Application

```bash
python app.py
```

You should see output like:
```
 * Running on http://127.0.0.1:5000
 * Running on http://0.0.0.0:5000
```

### Step 3: Access the Website

#### Customer/User Panel (Public Website)
Open your web browser and go to:
```
http://localhost:5000
```
or
```
http://127.0.0.1:5000
```

**What you can do:**
- Browse products
- Search for products
- View product details
- Add items to cart
- Place orders

#### Admin Panel (Management Dashboard)
Open your web browser and go to:
```
http://localhost:5000/admin/login
```

**Login Credentials:**
- **Username:** `admin`
- **Password:** `admin123`

**What you can do:**
- View dashboard statistics
- Add/Edit/Delete products
- Manage categories
- View and manage orders
- Update order status

### Step 4: (Optional) Add Sample Data

To populate the database with sample products and categories, run:

```bash
python seed_database.py
```

This will add:
- 5 categories (Cakes, Desserts, Cookies, Pastries, Cupcakes)
- 10 sample products

## Quick Access URLs

| Panel | URL | Credentials |
|-------|-----|-------------|
| **Customer Site** | http://localhost:5000 | No login required |
| **Admin Login** | http://localhost:5000/admin/login | admin / admin123 |
| **Admin Dashboard** | http://localhost:5000/admin/dashboard | (After login) |

## Troubleshooting

### Port Already in Use
If you get an error that port 5000 is already in use:
1. Close other applications using port 5000, OR
2. Edit `app.py` (line ~523) and change the port:
   ```python
   app.run(debug=True, host='0.0.0.0', port=5001)
   ```
   Then access at: http://localhost:5001

### Database Errors
If you encounter database errors:
1. Delete the `bakery.db` file (if it exists)
2. Restart the application - it will create a fresh database

### Module Not Found Errors
Make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

## Windows Users
You can also double-click `run.bat` to automatically install dependencies and start the server.

## What Happens on First Run

1. Database (`bakery.db`) is automatically created
2. Default admin user is created:
   - Username: `admin`
   - Password: `admin123`
3. Upload folder (`static/uploads/`) is created for product images

## Next Steps After Running

1. **Login to Admin Panel** and change the default password
2. **Add Categories** via Admin > Categories
3. **Add Products** via Admin > Products (with images)
4. **Test the Customer Site** by browsing and adding items to cart

Enjoy your bakery store! 🎂


