"""
Script to create reference XLSX file with product data structure
This file can be used as a reference for the database structure
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from datetime import datetime

# Create a new workbook
wb = Workbook()
ws = wb.active
ws.title = "Products Reference"

# Define headers
headers = [
    "ID", "Name", "Slug", "Description", "Price", "Discount Price", 
    "Category", "Category ID", "Image", "Featured", "Available", 
    "Stock", "Rating", "Review Count", "Created At"
]

# Style headers
header_fill = PatternFill(start_color="667eea", end_color="667eea", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF", size=12)

for col_num, header in enumerate(headers, 1):
    cell = ws.cell(row=1, column=col_num)
    cell.value = header
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center", vertical="center")

# Sample product data based on Bakingo reference
sample_products = [
    {
        "ID": 1,
        "Name": "Rich Chocolate Truffle Cake",
        "Slug": "rich-chocolate-truffle-cake",
        "Description": "Decadent chocolate cake with rich truffle frosting, perfect for any celebration.",
        "Price": 509,
        "Discount Price": None,
        "Category": "Cakes",
        "Category ID": 1,
        "Image": "chocolate-truffle.jpg",
        "Featured": True,
        "Available": True,
        "Stock": 50,
        "Rating": 4.9,
        "Review Count": 7300,
        "Created At": datetime.now().strftime("%Y-%m-%d")
    },
    {
        "ID": 2,
        "Name": "Choco Chip Truffle Cake",
        "Slug": "choco-chip-truffle-cake",
        "Description": "Delicious chocolate cake with chocolate chips and truffle cream.",
        "Price": 509,
        "Discount Price": None,
        "Category": "Cakes",
        "Category ID": 1,
        "Image": "choco-chip-truffle.jpg",
        "Featured": True,
        "Available": True,
        "Stock": 45,
        "Rating": 4.9,
        "Review Count": 1000,
        "Created At": datetime.now().strftime("%Y-%m-%d")
    },
    {
        "ID": 3,
        "Name": "Tropical Fruit n Almond Cake",
        "Slug": "tropical-fruit-almond-cake",
        "Description": "Fresh tropical fruits with almond layers, a refreshing delight.",
        "Price": 649,
        "Discount Price": None,
        "Category": "Cakes",
        "Category ID": 1,
        "Image": "tropical-fruit-almond.jpg",
        "Featured": True,
        "Available": True,
        "Stock": 30,
        "Rating": 4.9,
        "Review Count": 2000,
        "Created At": datetime.now().strftime("%Y-%m-%d")
    },
    {
        "ID": 4,
        "Name": "Rich Butterscotch Crunch Cake",
        "Slug": "rich-butterscotch-crunch-cake",
        "Description": "Creamy butterscotch with crunchy toppings, a classic favorite.",
        "Price": 529,
        "Discount Price": None,
        "Category": "Cakes",
        "Category ID": 1,
        "Image": "butterscotch-crunch.jpg",
        "Featured": True,
        "Available": True,
        "Stock": 40,
        "Rating": 4.9,
        "Review Count": 2500,
        "Created At": datetime.now().strftime("%Y-%m-%d")
    },
    {
        "ID": 5,
        "Name": "Whipped Cream Pineapple Cake",
        "Slug": "whipped-cream-pineapple-cake",
        "Description": "Light and fluffy cake with fresh pineapple and whipped cream.",
        "Price": 509,
        "Discount Price": None,
        "Category": "Cakes",
        "Category ID": 1,
        "Image": "pineapple-cake.jpg",
        "Featured": True,
        "Available": True,
        "Stock": 35,
        "Rating": 4.9,
        "Review Count": 1500,
        "Created At": datetime.now().strftime("%Y-%m-%d")
    },
    {
        "ID": 6,
        "Name": "Rose Petals N Pistachio Rasmalai Cake",
        "Slug": "rose-pistachio-rasmalai-cake",
        "Description": "Traditional Indian flavors with rose petals and pistachio, topped with rasmalai.",
        "Price": 799,
        "Discount Price": 649,
        "Category": "Cakes",
        "Category ID": 1,
        "Image": "rasmalai-cake.jpg",
        "Featured": True,
        "Available": True,
        "Stock": 25,
        "Rating": 4.8,
        "Review Count": 466,
        "Created At": datetime.now().strftime("%Y-%m-%d")
    },
    {
        "ID": 7,
        "Name": "Chocolate Vanilla Half & Half Cake",
        "Slug": "chocolate-vanilla-half-half-cake",
        "Description": "Best of both worlds - half chocolate, half vanilla, perfect for everyone.",
        "Price": 509,
        "Discount Price": None,
        "Category": "Cakes",
        "Category ID": 1,
        "Image": "half-half-cake.jpg",
        "Featured": True,
        "Available": True,
        "Stock": 42,
        "Rating": 4.9,
        "Review Count": 2800,
        "Created At": datetime.now().strftime("%Y-%m-%d")
    },
    {
        "ID": 8,
        "Name": "Classic Black Forest Cake",
        "Slug": "classic-black-forest-cake",
        "Description": "Traditional German cake with cherries, chocolate, and whipped cream.",
        "Price": 509,
        "Discount Price": None,
        "Category": "Cakes",
        "Category ID": 1,
        "Image": "black-forest.jpg",
        "Featured": True,
        "Available": True,
        "Stock": 38,
        "Rating": 4.9,
        "Review Count": 924,
        "Created At": datetime.now().strftime("%Y-%m-%d")
    },
    {
        "ID": 9,
        "Name": "Blueberry Cheesecake",
        "Slug": "blueberry-cheesecake",
        "Description": "Creamy cheesecake with fresh blueberry topping.",
        "Price": 779,
        "Discount Price": None,
        "Category": "Desserts",
        "Category ID": 2,
        "Image": "blueberry-cheesecake.jpg",
        "Featured": True,
        "Available": True,
        "Stock": 20,
        "Rating": 4.9,
        "Review Count": 667,
        "Created At": datetime.now().strftime("%Y-%m-%d")
    },
    {
        "ID": 10,
        "Name": "Choco Truffle Cake made With KitKat",
        "Slug": "choco-truffle-kitkat-cake",
        "Description": "Rich chocolate truffle cake decorated with KitKat bars.",
        "Price": 649,
        "Discount Price": None,
        "Category": "Cakes",
        "Category ID": 1,
        "Image": "kitkat-cake.jpg",
        "Featured": True,
        "Available": True,
        "Stock": 28,
        "Rating": 4.9,
        "Review Count": 852,
        "Created At": datetime.now().strftime("%Y-%m-%d")
    }
]

# Add sample data
for row_num, product in enumerate(sample_products, 2):
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=row_num, column=col_num)
        value = product.get(header, "")
        cell.value = value
        cell.alignment = Alignment(horizontal="left", vertical="center")

# Adjust column widths
column_widths = {
    'A': 8,   # ID
    'B': 30,  # Name
    'C': 30,  # Slug
    'D': 50,  # Description
    'E': 12,  # Price
    'F': 15,  # Discount Price
    'G': 15,  # Category
    'H': 12,  # Category ID
    'I': 25,  # Image
    'J': 10,  # Featured
    'K': 12,  # Available
    'L': 8,   # Stock
    'M': 8,   # Rating
    'N': 12,  # Review Count
    'O': 15   # Created At
}

for col, width in column_widths.items():
    ws.column_dimensions[col].width = width

# Create Categories sheet
ws_categories = wb.create_sheet("Categories Reference")

category_headers = ["ID", "Name", "Slug", "Description", "Image"]
category_fill = PatternFill(start_color="764ba2", end_color="764ba2", fill_type="solid")

for col_num, header in enumerate(category_headers, 1):
    cell = ws_categories.cell(row=1, column=col_num)
    cell.value = header
    cell.fill = category_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center", vertical="center")

sample_categories = [
    {
        "ID": 1,
        "Name": "Cakes",
        "Slug": "cakes",
        "Description": "Delicious cakes for all occasions",
        "Image": "cakes-category.jpg"
    },
    {
        "ID": 2,
        "Name": "Desserts",
        "Slug": "desserts",
        "Description": "Sweet treats and desserts",
        "Image": "desserts-category.jpg"
    },
    {
        "ID": 3,
        "Name": "Cookies",
        "Slug": "cookies",
        "Description": "Freshly baked cookies",
        "Image": "cookies-category.jpg"
    },
    {
        "ID": 4,
        "Name": "Pastries",
        "Slug": "pastries",
        "Description": "Flaky and delicious pastries",
        "Image": "pastries-category.jpg"
    },
    {
        "ID": 5,
        "Name": "Cupcakes",
        "Slug": "cupcakes",
        "Description": "Mini cakes with various flavors",
        "Image": "cupcakes-category.jpg"
    }
]

for row_num, category in enumerate(sample_categories, 2):
    for col_num, header in enumerate(category_headers, 1):
        cell = ws_categories.cell(row=row_num, column=col_num)
        value = category.get(header, "")
        cell.value = value
        cell.alignment = Alignment(horizontal="left", vertical="center")

# Adjust category column widths
category_widths = {'A': 8, 'B': 20, 'C': 20, 'D': 40, 'E': 25}
for col, width in category_widths.items():
    ws_categories.column_dimensions[col].width = width

# Save the workbook
wb.save("Bakery_Products_Reference.xlsx")
print("Reference XLSX file created successfully: Bakery_Products_Reference.xlsx")
print(f"Total products: {len(sample_products)}")
print(f"Total categories: {len(sample_categories)}")


