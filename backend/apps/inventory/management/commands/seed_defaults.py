from django.core.management.base import BaseCommand
from apps.inventory.models import Category, Shop


class Command(BaseCommand):
    help = 'Seed default categories and shops'
    
    DEFAULT_CATEGORIES = [
        {'name': 'Food & Groceries', 'icon': '🍎'},
        {'name': 'Cleaning Supplies', 'icon': '🧹'},
        {'name': 'Toiletries', 'icon': '🧴'},
        {'name': 'Electronics', 'icon': '💻'},
        {'name': 'Furniture', 'icon': '🪑'},
        {'name': 'Clothing', 'icon': '👕'},
        {'name': 'Kitchen Items', 'icon': '🍳'},
        {'name': 'Tools & Hardware', 'icon': '🔧'},
        {'name': 'Medicine & Health', 'icon': '💊'},
        {'name': 'Stationery', 'icon': '✏️'},
        {'name': 'Other', 'icon': '📦'},
    ]
    
    DEFAULT_SHOPS = [
        {'name': 'Amazon', 'website': 'https://www.amazon.co.uk'},
        {'name': 'Tesco', 'website': 'https://www.tesco.com'},
        {'name': 'Sainsburys', 'website': 'https://www.sainsburys.co.uk'},
        {'name': 'Asda', 'website': 'https://www.asda.com'},
        {'name': 'Argos', 'website': 'https://www.argos.co.uk'},
        {'name': 'IKEA', 'website': 'https://www.ikea.com'},
        {'name': 'Other', 'website': ''},
    ]
    
    def handle(self, *args, **options):
        self.stdout.write('Seeding default data...')
        
        # Seed categories
        categories_created = 0
        for cat_data in self.DEFAULT_CATEGORIES:
            _, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'icon': cat_data['icon'],
                    'is_default': True,
                    'family': None
                }
            )
            if created:
                categories_created += 1
        
        self.stdout.write(
            self.style.SUCCESS(f'Created {categories_created} categories')
        )
        
        # Seed shops
        shops_created = 0
        for shop_data in self.DEFAULT_SHOPS:
            _, created = Shop.objects.get_or_create(
                name=shop_data['name'],
                defaults={
                    'website': shop_data['website'],
                    'is_default': True,
                    'family': None
                }
            )
            if created:
                shops_created += 1
        
        self.stdout.write(
            self.style.SUCCESS(f'Created {shops_created} shops')
        )
        
        self.stdout.write(
            self.style.SUCCESS('Seeding complete!')
        )
