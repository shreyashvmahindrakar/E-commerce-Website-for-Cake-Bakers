# How to Add Multiple Variants for a Product

## ✅ System Overview

Your website already supports adding **multiple variants** for a single product! Each variant can have:
- Different **Flavor**, **Size**, or **Color**
- Individual **pricing** (MRP, SP, Discount)
- Individual **stock** levels
- All variants display in a beautiful **Amazon-style card grid**

## 🚀 Step-by-Step Guide

### Step 1: Access Admin Panel

1. Start the admin server:
   ```bash
   python app_admin.py
   ```

2. Login at: **http://localhost:5001/admin/login**
   - Username: `admin`
   - Password: `admin123`

### Step 2: Navigate to Product Variations

1. Go to **Products** in the sidebar
2. Find the product you want to add variants to
3. Click **"Manage Variations"** button
4. Click **"Manage Variant SKUs"** button

### Step 3: Add Multiple Variants

For each variant, fill out the form:

**Example: Adding Flavor Variants for a Spread**

1. **First Variant (Redvelvet):**
   - Variant SKU: `MV_Spread_Redvelvet_1kg`
   - Flavor: `Redvelvet`
   - MRP: `1500`
   - SP: `999`
   - Stock: `100`
   - Click **"Add Variant SKU"**

2. **Second Variant (Brownie):**
   - Variant SKU: `MV_Spread_Brownie_1kg`
   - Flavor: `Brownie`
   - MRP: `1500`
   - SP: `999`
   - Stock: `100`
   - Click **"Add Variant SKU"**

3. **Third Variant (Pistachio):**
   - Variant SKU: `MV_Spread_Pistachio_1kg`
   - Flavor: `Pistachio`
   - MRP: `1800`
   - SP: `1199`
   - Stock: `50`
   - Click **"Add Variant SKU"**

4. **Continue adding more variants** (Caramelised Biscuit, Hazelnut Cocoa, etc.)

### Step 4: View on Product Page

1. Start the main website:
   ```bash
   python app_mavee.py
   ```

2. Visit the product page: **http://localhost:5000/products/[SKU]**

3. You'll see:
   - **Section Title**: "Flavour Name:" (or "Size:" / "Color:" based on variant type)
   - **Variant Cards Grid**: All variants displayed as cards
   - Each card shows:
     - Flavour Name (bold)
     - Current Price (₹999.00)
     - Price per 100g (₹99.90/100 g)
     - Original Price (₹1,500.00) - strike-through if discounted
   - **Selected variant** has a **blue border**

## 📋 Variant Card Display

Each variant card shows:
- ✅ **Flavour/Size/Color Name** (bold, at top)
- ✅ **Current Price** (₹999.00)
- ✅ **Price per 100g** (₹99.90/100 g) - calculated from pack weight
- ✅ **Original Price** (₹1,500.00) - strike-through if MRP > SP

## 🎨 Visual Features

- **Grid Layout**: Variants displayed in a responsive grid
- **Blue Border**: Selected variant highlighted with blue border
- **Grey Borders**: Unselected variants have subtle grey borders
- **Click to Select**: Click any card to select that variant
- **Auto-select First**: First variant is automatically selected on page load

## 💡 Tips

1. **Variant SKU**: Must be unique across all products
2. **Pricing**: Discount is auto-calculated if MRP and SP are provided
3. **Pack Weight**: Price per 100g is calculated from the base product's `pack_weight_kg`
4. **Stock**: Set stock to 0 if variant is out of stock
5. **Multiple Types**: You can have variants with different sizes, flavors, OR colors (not mixed in one product)

## 🔍 Example: Complete Variant Setup

**Product**: Mavee's Spread (Base SKU: `MV_Spread_Base_1kg`)

**Variants Added:**
1. Redvelvet - ₹999 (MRP: ₹1,500)
2. Brownie - ₹999 (MRP: ₹1,500)
3. Caramelised Biscuit - ₹999 (MRP: ₹1,500)
4. Hazelnut Cocoa - ₹849 (MRP: ₹1,300)
5. Pistachio - ₹1,199 (MRP: ₹1,800)

**Result**: All 5 variants appear as cards in the "Flavour Name:" section on the product page!

---

**Note**: The variant cards automatically appear when you add variant SKUs via the admin panel. No additional configuration needed!


