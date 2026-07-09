"""
Admin script to manage product variations (size, flavor, color)
Run this script to add/edit/delete variations for products

Usage:
    python admin_variations.py
"""

from models import (
    get_all_products,
    get_product_by_sku,
    get_product_variations,
    add_product_variation,
    delete_product_variation,
    delete_all_product_variations,
    init_database
)

# Common cake sizes
COMMON_SIZES = [
    "0.5 kg", "1 kg", "1.5 kg", "2 kg", "2.5 kg", 
    "3 kg", "4 kg", "5 kg", "6 kg", "7 kg", "8 kg",
    "Half kg", "1 Pound", "2 Pounds"
]

# Common cake flavors
COMMON_FLAVORS = [
    "Chocolate", "Vanilla", "Strawberry", "Butterscotch", 
    "Red Velvet", "Black Forest", "Pineapple", "Mango",
    "Blueberry", "Coffee", "Caramel", "Pistachio",
    "Orange", "Lemon", "Banana", "Coconut", "Almond"
]

# Common colors
COMMON_COLORS = [
    "Red", "Blue", "Green", "Yellow", "Pink", "Purple",
    "Orange", "Black", "White", "Brown", "Neutral",
    "Cyan", "Magenta", "Gold", "Silver", "Rainbow"
]


def show_menu():
    """Display main menu."""
    print("\n" + "="*60)
    print("Product Variations Manager")
    print("="*60)
    print("1. View all products")
    print("2. View variations for a product")
    print("3. Add variation to product")
    print("4. Delete variation from product")
    print("5. Clear all variations for a product")
    print("6. Bulk add common variations")
    print("0. Exit")
    print("="*60)


def view_all_products():
    """List all products."""
    products = get_all_products()
    print(f"\nTotal Products: {len(products)}")
    print("\nProducts:")
    for i, p in enumerate(products, 1):
        print(f"{i}. {p['sku']} - {p.get('title', 'N/A')[:60]}")


def view_product_variations():
    """View variations for a specific product."""
    sku = input("\nEnter Product SKU: ").strip()
    product = get_product_by_sku(sku)
    
    if not product:
        print(f"Product with SKU '{sku}' not found!")
        return
    
    print(f"\nProduct: {product.get('title', 'N/A')}")
    print(f"SKU: {sku}")
    
    variations = get_product_variations(sku)
    
    print("\nVariations:")
    if variations['size']:
        print(f"  Sizes: {', '.join(variations['size'])}")
    else:
        print("  Sizes: None")
    
    if variations['flavor']:
        print(f"  Flavors: {', '.join(variations['flavor'])}")
    else:
        print("  Flavors: None")
    
    if variations['color']:
        print(f"  Colors: {', '.join(variations['color'])}")
    else:
        print("  Colors: None")


def add_variation():
    """Add a variation to a product."""
    sku = input("\nEnter Product SKU: ").strip()
    product = get_product_by_sku(sku)
    
    if not product:
        print(f"Product with SKU '{sku}' not found!")
        return
    
    print(f"\nProduct: {product.get('title', 'N/A')}")
    
    print("\nVariation Types:")
    print("1. Size")
    print("2. Flavor")
    print("3. Color")
    
    choice = input("\nSelect variation type (1-3): ").strip()
    type_map = {'1': 'size', '2': 'flavor', '3': 'color'}
    
    if choice not in type_map:
        print("Invalid choice!")
        return
    
    var_type = type_map[choice]
    
    if var_type == 'size':
        print("\nCommon sizes:")
        for i, size in enumerate(COMMON_SIZES, 1):
            print(f"{i}. {size}")
        print("Or enter custom size:")
    elif var_type == 'flavor':
        print("\nCommon flavors:")
        for i, flavor in enumerate(COMMON_FLAVORS, 1):
            print(f"{i}. {flavor}")
        print("Or enter custom flavor:")
    elif var_type == 'color':
        print("\nCommon colors:")
        for i, color in enumerate(COMMON_COLORS, 1):
            print(f"{i}. {color}")
        print("Or enter custom color:")
    
    value = input(f"Enter {var_type}: ").strip()
    
    if not value:
        print("Value cannot be empty!")
        return
    
    add_product_variation(sku, var_type, value)
    print(f"✓ Added {var_type}: {value} to product {sku}")


def delete_variation():
    """Delete a variation from a product."""
    sku = input("\nEnter Product SKU: ").strip()
    product = get_product_by_sku(sku)
    
    if not product:
        print(f"Product with SKU '{sku}' not found!")
        return
    
    variations = get_product_variations(sku)
    
    print("\nCurrent variations:")
    all_vars = []
    if variations['size']:
        for v in variations['size']:
            all_vars.append(('size', v))
    if variations['flavor']:
        for v in variations['flavor']:
            all_vars.append(('flavor', v))
    if variations['color']:
        for v in variations['color']:
            all_vars.append(('color', v))
    
    if not all_vars:
        print("No variations found!")
        return
    
    for i, (vtype, vval) in enumerate(all_vars, 1):
        print(f"{i}. {vtype.capitalize()}: {vval}")
    
    choice = input("\nEnter number to delete: ").strip()
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(all_vars):
            vtype, vval = all_vars[idx]
            delete_product_variation(sku, vtype, vval)
            print(f"✓ Deleted {vtype}: {vval}")
        else:
            print("Invalid choice!")
    except ValueError:
        print("Invalid input!")


def clear_all_variations():
    """Clear all variations for a product."""
    sku = input("\nEnter Product SKU: ").strip()
    product = get_product_by_sku(sku)
    
    if not product:
        print(f"Product with SKU '{sku}' not found!")
        return
    
    confirm = input(f"Are you sure you want to delete ALL variations for {sku}? (yes/no): ").strip().lower()
    if confirm == 'yes':
        delete_all_product_variations(sku)
        print(f"✓ Cleared all variations for {sku}")
    else:
        print("Cancelled.")


def bulk_add_common():
    """Bulk add common variations to a product."""
    sku = input("\nEnter Product SKU: ").strip()
    product = get_product_by_sku(sku)
    
    if not product:
        print(f"Product with SKU '{sku}' not found!")
        return
    
    print("\nWhat variations to add?")
    print("1. All (Size, Flavor, Color)")
    print("2. Size only")
    print("3. Flavor only")
    print("4. Color only")
    
    choice = input("Select (1-4): ").strip()
    
    if choice == '1' or choice == '2':
        print("\nAdding common sizes...")
        for size in COMMON_SIZES[:5]:  # Add first 5 sizes
            add_product_variation(sku, 'size', size)
        print(f"✓ Added {len(COMMON_SIZES[:5])} sizes")
    
    if choice == '1' or choice == '3':
        print("Adding common flavors...")
        for flavor in COMMON_FLAVORS[:5]:  # Add first 5 flavors
            add_product_variation(sku, 'flavor', flavor)
        print(f"✓ Added {len(COMMON_FLAVORS[:5])} flavors")
    
    if choice == '1' or choice == '4':
        print("Adding common colors...")
        for color in COMMON_COLORS[:5]:  # Add first 5 colors
            add_product_variation(sku, 'color', color)
        print(f"✓ Added {len(COMMON_COLORS[:5])} colors")
    
    print("\n✓ Bulk add completed!")


def main():
    """Main function."""
    init_database()
    
    while True:
        show_menu()
        choice = input("\nEnter your choice: ").strip()
        
        if choice == '0':
            print("Goodbye!")
            break
        elif choice == '1':
            view_all_products()
        elif choice == '2':
            view_product_variations()
        elif choice == '3':
            add_variation()
        elif choice == '4':
            delete_variation()
        elif choice == '5':
            clear_all_variations()
        elif choice == '6':
            bulk_add_common()
        else:
            print("Invalid choice!")
        
        input("\nPress Enter to continue...")


if __name__ == '__main__':
    main()


