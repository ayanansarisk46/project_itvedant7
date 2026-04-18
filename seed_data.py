import os
import django
import random
from datetime import timedelta
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from dashboard.models import Category, Artwork, Order, OrderItem

def seed_data():
    print("Clearing old data...")
    OrderItem.objects.all().delete()
    Order.objects.all().delete()
    Artwork.objects.all().delete()
    Category.objects.all().delete()
    User.objects.filter(is_superuser=False).delete()

    print("Creating categories...")
    categories = ['Abstract', 'Portrait', 'Landscape', 'Sculpture', 'Digital']
    cat_objs = [Category.objects.create(name=name) for name in categories]

    print("Creating artworks...")
    artworks = []
    for i in range(20):
        art = Artwork.objects.create(
            title=f"Masterpiece #{i+1}",
            category=random.choice(cat_objs),
            price=random.randint(500, 5000)
        )
        artworks.append(art)

    print("Creating users and orders...")
    regions = ['North', 'South', 'East', 'West', 'Central']
    
    for i in range(15):
        username = f"user_{i}"
        user = User.objects.create_user(username=username, password="password123")
        user.date_joined = timezone.now() - timedelta(days=random.randint(0, 30))
        user.save()
        
        # Create 1-3 orders per user
        for _ in range(random.randint(1, 3)):
            order_date = timezone.now() - timedelta(days=random.randint(0, 30))
            order = Order.objects.create(
                user=user,
                total_amount=0,
                region=random.choice(regions)
            )
            order.created_at = order_date
            order.save()
            
            # Add items to order
            total = 0
            for _ in range(random.randint(1, 4)):
                art = random.choice(artworks)
                OrderItem.objects.create(
                    order=order,
                    artwork=art,
                    price=art.price,
                    quantity=random.randint(1, 2)
                )
                total += art.price
            
            order.total_amount = total
            order.save()

    print("Seeding complete! Admin ready.")
    if not User.objects.filter(is_superuser=True).exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print("Superuser created: admin / admin123")

if __name__ == '__main__':
    seed_data()
