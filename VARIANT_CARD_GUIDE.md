# 🎴 Variant Card Grid System (Amazon-style)

## ✅ What's New

A beautiful **Amazon-style variant selector** with card grid layout! Each variant (flavor/size/color) is displayed as a card with:
- Individual SKU
- Price and discount
- Stock status
- Click to select

## 🎨 Features

### For Users:
- **Card Grid Layout** - Beautiful cards showing all variants
- **Price Display** - MRP, SP, and discount on each card
- **Stock Status** - Shows if variant is in stock
- **Click to Select** - Visual selection with checkmark
- **Auto-select First** - First variant selected by default

### For Admin:
- **Manage Variant SKUs** - Create variants with individual pricing
- **Set Discounts** - Auto-calculated or manual discount %
- **Stock Management** - Set stock for each variant
- **Easy Management** - Simple form to add/delete variants

## 🚀 How to Use

### Step 1: Add Variant SKUs via Admin Panel

1. **Login** to admin panel: http://localhost:5001/admin/login
2. Go to **Products** → Select a product → **Manage Variations**
3. Click **"Manage Variant SKUs"** button
4. Fill the form:
   - **Variant SKU**: Unique SKU (e.g., `MV_IG_Chocolate_2.5kg`)
   - **Size**: Optional (e.g., `2.5 kg`)
   - **Flavor**: Optional (e.g., `Chocolate`)
   - **Color**: Optional (e.g., `Red`)
   - **MRP**: Maximum Retail Price
   - **SP**: Selling Price (required)
   - **Discount %**: Auto-calculated or manual
   - **Stock**: Stock quantity
5. Click **"Add Variant SKU"**

### Step 2: View on Product Page

Once variant SKUs are added, they automatically appear as cards on the product detail page!

## 📋 Example Workflow

### Creating Variants for a Cake:

1. **Base Product**: `MV_IG_Neutral_2.5kg`

2. **Add Variants**:
   - Variant 1:
     - SKU: `MV_IG_Chocolate_2.5kg`
     - Flavor: `Chocolate`
     - MRP: ₹500
     - SP: ₹450
     - Stock: 50
   
   - Variant 2:
     - SKU: `MV_IG_Vanilla_2.5kg`
     - Flavor: `Vanilla`
     - MRP: ₹500
     - SP: ₹475
     - Stock: 30
   
   - Variant 3:
     - SKU: `MV_IG_Strawberry_2.5kg`
     - Flavor: `Strawberry`
     - MRP: ₹550
     - SP: ₹495
     - Stock: 20

3. **Result**: Product page shows 3 cards with different flavors and prices!

## 🎯 Card Features

Each card displays:
- ✅ **Variant Name** (Flavor/Size)
- ✅ **Discount Badge** (if discount > 0)
- ✅ **Size & Color** (if applicable)
- ✅ **SKU** (small text)
- ✅ **Price** (MRP strikethrough + SP)
- ✅ **Stock Status** (In Stock / Out of Stock)

## 💡 Tips

1. **Variant SKU Format**: Use descriptive SKUs like `MV_IG_Chocolate_2.5kg`
2. **Discount Auto-calculation**: If you set MRP and SP, discount is auto-calculated
3. **Stock Management**: Set stock to 0 to show "Out of Stock"
4. **Multiple Variants**: Add as many variants as needed - they'll appear in a grid

## 🔄 Fallback System

- **If variant SKUs exist**: Shows card grid (Amazon-style)
- **If no variant SKUs**: Falls back to dropdown selectors (old system)

## 📱 Responsive Design

The card grid is fully responsive:
- **Desktop**: 3-4 cards per row
- **Tablet**: 2 cards per row
- **Mobile**: 1 card per row

## 🎨 Visual Design

- **Selected Card**: Highlighted with border and checkmark
- **Hover Effect**: Cards lift up on hover
- **Discount Badge**: Red badge showing discount %
- **Stock Indicator**: Green for in stock, red for out of stock

## ✨ Example Card Structure

```
┌─────────────────────────┐
│ Chocolate        [10% OFF] ✓│
│                         │
│ Size: 2.5 kg            │
│ SKU: MV_IG_Choc_2.5kg   │
│                         │
│ ₹500  ₹450              │
│                         │
│ ✓ In Stock (50)         │
└─────────────────────────┘
```

## 🚀 Quick Start

1. **Add variant SKUs** via admin panel
2. **Visit product page** - cards appear automatically!
3. **Click a card** to select variant
4. **Add to cart** - uses selected variant SKU

Enjoy your Amazon-style variant selector! 🎉


