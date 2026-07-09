# 🚀 Quick Start - Admin Panel

## Start Admin Panel

```bash
python app_admin.py
```

## Access Admin Panel

**URL**: http://localhost:5001/admin/login

**Credentials**:
- Username: `admin`
- Password: `admin123`

## What You Can Do

1. **Dashboard** - View statistics and recent products
2. **Products** - See all products and manage variations
3. **Variations** - Add/delete size, flavor, color options

## Quick Workflow

1. Login at http://localhost:5001/admin/login
2. Click "Products" in sidebar
3. Click "Manage Variations" for any product
4. Add variations (Size, Flavor, Color)
5. Check product detail page - variations appear!

## Running Both Servers

**Terminal 1** (Customer Site):
```bash
python app_mavee.py
# http://localhost:5000
```

**Terminal 2** (Admin Panel):
```bash
python app_admin.py
# http://localhost:5001
```

That's it! Your admin panel is ready! 🎉


