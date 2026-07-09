"""
Script to seed the database with sample data
Run this after setting up the database to populate it with sample products and categories
"""

from app import app, db, Category, Product, User
from werkzeug.security import generate_password_hash
from datetime import datetime

def seed_database():
    with app.app_context():
        # Clear existing data (optional - comment out if you want to keep existing data)
        # Product.query.delete()
        # Category.query.delete()
        
        # Create categories if they don't exist
        categories_data = [
            {"name": "Cakes", "slug": "cakes", "description": "Delicious cakes for all occasions"},
            {"name": "Desserts", "slug": "desserts", "description": "Sweet treats and desserts"},
            {"name": "Cookies", "slug": "cookies", "description": "Freshly baked cookies"},
            {"name": "Pastries", "slug": "pastries", "description": "Flaky and delicious pastries"},
            {"name": "Cupcakes", "slug": "cupcakes", "description": "Mini cakes with various flavors"},
        ]
        
        categories = {}
        for cat_data in categories_data:
            category = Category.query.filter_by(slug=cat_data["slug"]).first()
            if not category:
                category = Category(**cat_data)
                db.session.add(category)
                db.session.flush()
            categories[cat_data["slug"]] = category
        
        # Create sample products
        products_data = [
            {
                "name": "Rich Chocolate Truffle Cake",
                "slug": "rich-chocolate-truffle-cake",
                "description": "Decadent chocolate cake with rich truffle frosting, perfect for any celebration.",
                "price": 509,
                "category_id": categories["cakes"].id,
                "is_featured": True,
                "stock": 50,
                "rating": 4.9,
                "review_count": 7300
            },
            {
                "name": "Choco Chip Truffle Cake",
                "slug": "choco-chip-truffle-cake",
                "description": "Delicious chocolate cake with chocolate chips and truffle cream.",
                "price": 509,
                "category_id": categories["cakes"].id,
                "is_featured": True,
                "stock": 45,
                "rating": 4.9,
                "review_count": 1000
            },
            {
                "name": "Tropical Fruit n Almond Cake",
                "slug": "tropical-fruit-almond-cake",
                "description": "Fresh tropical fruits with almond layers, a refreshing delight.",
                "price": 649,
                "category_id": categories["cakes"].id,
                "is_featured": True,
                "stock": 30,
                "rating": 4.9,
                "review_count": 2000
            },
            {
                "name": "Rich Butterscotch Crunch Cake",
                "slug": "rich-butterscotch-crunch-cake",
                "description": "Creamy butterscotch with crunchy toppings, a classic favorite.",
                "price": 529,
                "category_id": categories["cakes"].id,
                "is_featured": True,
                "stock": 40,
                "rating": 4.9,
                "review_count": 2500
            },
            {
                "name": "Whipped Cream Pineapple Cake",
                "slug": "whipped-cream-pineapple-cake",
                "description": "Light and fluffy cake with fresh pineapple and whipped cream.",
                "price": 509,
                "category_id": categories["cakes"].id,
                "is_featured": True,
                "stock": 35,
                "rating": 4.9,
                "review_count": 1500
            },
            {
                "name": "Rose Petals N Pistachio Rasmalai Cake",
                "slug": "rose-pistachio-rasmalai-cake",
                "description": "Traditional Indian flavors with rose petals and pistachio, topped with rasmalai.",
                "price": 799,
                "discount_price": 649,
                "category_id": categories["cakes"].id,
                "is_featured": True,
                "stock": 25,
                "rating": 4.8,
                "review_count": 466
            },
            {
                "name": "Chocolate Vanilla Half & Half Cake",
                "slug": "chocolate-vanilla-half-half-cake",
                "description": "Best of both worlds - half chocolate, half vanilla, perfect for everyone.",
                "price": 509,
                "category_id": categories["cakes"].id,
                "is_featured": True,
                "stock": 42,
                "rating": 4.9,
                "review_count": 2800
            },
            {
                "name": "Classic Black Forest Cake",
                "slug": "classic-black-forest-cake",
                "description": "Traditional German cake with cherries, chocolate, and whipped cream.",
                "price": 509,
                "category_id": categories["cakes"].id,
                "is_featured": True,
                "stock": 38,
                "rating": 4.9,
                "review_count": 924
            },
            {
                "name": "Blueberry Cheesecake",
                "slug": "blueberry-cheesecake",
                "description": "Creamy cheesecake with fresh blueberry topping.",
                "price": 779,
                "category_id": categories["desserts"].id,
                "is_featured": True,
                "stock": 20,
                "rating": 4.9,
                "review_count": 667
            },
            {
                "name": "Choco Truffle Cake made With KitKat",
                "slug": "choco-truffle-kitkat-cake",
                "description": "Rich chocolate truffle cake decorated with KitKat bars.",
                "price": 649,
                "category_id": categories["cakes"].id,
                "is_featured": True,
                "stock": 28,
                "rating": 4.9,
                "review_count": 852
            },
        ]
        
        for prod_data in products_data:
            product = Product.query.filter_by(slug=prod_data["slug"]).first()
            if not product:
                product = Product(**prod_data)
                db.session.add(product)
        
        db.session.commit()
        print("Database seeded successfully!")
        print(f"Created {len(categories_data)} categories")
        print(f"Created {len(products_data)} products")

if __name__ == "__main__":
    seed_database()

