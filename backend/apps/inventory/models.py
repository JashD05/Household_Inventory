from django.db import models
from django.conf import settings
from deep_translator import GoogleTranslator


# Keyword-to-category mapping for auto-categorization
CATEGORY_KEYWORDS = {
    'Food & Groceries': [
        'milk', 'bread', 'rice', 'flour', 'sugar', 'oil', 'salt', 'pepper',
        'egg', 'cheese', 'butter', 'meat', 'chicken', 'fish', 'vegetable',
        'fruit', 'apple', 'banana', 'orange', 'tomato', 'onion', 'garlic',
        'pasta', 'noodle', 'soup', 'sauce', 'ketchup', 'mayo', 'mustard',
        'cereal', 'oat', 'coffee', 'tea', 'juice', 'water', 'soda', 'beer',
        'wine', 'snack', 'chip', 'cookie', 'chocolate', 'candy', 'spice',
        'herb', 'bean', 'lentil', 'grain', 'cereal', 'yogurt', 'cream'
    ],
    'Cleaning Supplies': [
        'soap', 'detergent', 'bleach', 'towel', 'sponge', 'mop', 'broom',
        'dust', 'clean', 'wash', 'wipe', 'scrub', 'brush', 'bucket',
        'cleaner', 'disinfectant', 'sanitizer', 'spray', 'wax', 'polish'
    ],
    'Toiletries': [
        'shampoo', 'conditioner', 'toothpaste', 'toothbrush', 'lotion',
        'cream', 'razor', 'blade', 'deodorant', 'perfume', 'cologne',
        'soap', 'tissue', 'cotton', 'swab', 'floss', 'mouthwash', 'bath'
    ],
    'Electronics': [
        'cable', 'charger', 'battery', 'phone', 'laptop', 'computer',
        'tablet', 'monitor', 'keyboard', 'mouse', 'headphone', 'speaker',
        'usb', 'hdmi', 'adapter', 'plug', 'socket', 'wire', 'remote'
    ],
    'Furniture': [
        'chair', 'table', 'desk', 'sofa', 'couch', 'bed', 'mattress',
        'shelf', 'cabinet', 'drawer', 'wardrobe', 'bookcase', 'stool',
        'bench', 'ottoman', 'desk', 'dresser'
    ],
    'Clothing': [
        'shirt', 'pant', 'dress', 'shoe', 'sock', 'underwear', 'jacket',
        'coat', 'hat', 'cap', 'scarf', 'glove', 'belt', 'tie', 'short',
        'skirt', 'blouse', 'sweater', 'hoodie', 'jean', 'boot', 'sneaker'
    ],
    'Kitchen Items': [
        'pot', 'pan', 'knife', 'fork', 'spoon', 'plate', 'bowl', 'cup',
        'mug', 'glass', 'utensil', 'spatula', 'whisk', 'grater', 'peeler',
        'can opener', 'cutting board', 'container', 'jar', 'bottle',
        'teapot', 'kettle', 'toaster', 'blender', 'mixer', 'oven', 'stove'
    ],
    'Tools & Hardware': [
        'hammer', 'screwdriver', 'wrench', 'pliers', 'drill', 'saw',
        'nail', 'screw', 'bolt', 'nut', 'washer', 'tape', 'glue',
        'paint', 'brush', 'roller', 'ladder', 'flashlight', 'meter'
    ],
    'Medicine & Health': [
        'medicine', 'pill', 'tablet', 'capsule', 'vitamin', 'supplement',
        'bandage', 'gauze', 'antiseptic', 'thermometer', 'first aid',
        'pain', 'fever', 'cold', 'flu', 'allergy', 'prescription'
    ],
    'Stationery': [
        'pen', 'pencil', 'paper', 'notebook', 'folder', 'stapler',
        'clip', 'tape', 'scissors', 'eraser', 'ruler', 'marker',
        'highlighter', 'envelope', 'stamp', 'calculator', 'glue'
    ],
}


def get_auto_category(item_name):
    """
    Automatically determine category based on item name.
    Returns category name or None if no match found.
    """
    name_lower = item_name.lower()
    for category_name, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in name_lower for keyword in keywords):
            return category_name
    return None


class Category(models.Model):
    """
    Category model for organizing inventory items.
    Can be default (system-provided) or custom (user-created).
    """
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=10, blank=True, default='')
    is_default = models.BooleanField(default=False)
    family = models.ForeignKey(
        'families.Family',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='categories'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'categories'
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ['name']
        unique_together = ['name', 'family']
    
    def __str__(self):
        return self.name


class Shop(models.Model):
    """
    Shop model representing where items were purchased.
    Can be default (system-provided) or custom (user-created).
    """
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=255, blank=True, default='')
    website = models.URLField(blank=True, default='')
    is_default = models.BooleanField(default=False)
    family = models.ForeignKey(
        'families.Family',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='shops'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'shops'
        verbose_name = 'Shop'
        verbose_name_plural = 'Shops'
        ordering = ['name']
        unique_together = ['name', 'family']
    
    def __str__(self):
        return self.name


class Item(models.Model):
    """
    Item model representing a household inventory item.
    """
    name = models.CharField(max_length=200)
    local_name = models.CharField(max_length=200, blank=True, default='')
    translated_name = models.CharField(max_length=200, blank=True, null=True)
    description = models.TextField(blank=True, default='')
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    purchase_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True, default='')
    is_daily_use = models.BooleanField(default=False)
    low_stock_threshold = models.PositiveIntegerField(default=5)
    
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='items'
    )
    shop = models.ForeignKey(
        Shop,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='items'
    )
    family = models.ForeignKey(
        'families.Family',
        on_delete=models.CASCADE,
        related_name='items'
    )
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='items_added'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'items'
        verbose_name = 'Item'
        verbose_name_plural = 'Items'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        """Override save to automatically translate name and categorize."""
        # Auto-translate name if changed
        should_translate = False
        if self.name:
            if not self.pk:
                should_translate = True
            else:
                try:
                    old_item = Item.objects.get(pk=self.pk)
                    if old_item.name != self.name:
                        should_translate = True
                except Item.DoesNotExist:
                    should_translate = True
        
        if should_translate:
            try:
                translated = GoogleTranslator(source='auto', target='en').translate(text=self.name)
                if translated.lower() != self.name.lower():
                    self.translated_name = translated
                else:
                    self.translated_name = None
            except Exception:
                pass
        
        # Auto-categorize if no category is set
        if not self.category and self.name:
            auto_category_name = get_auto_category(self.name)
            if auto_category_name:
                try:
                    # Try to find the category (default or family-specific)
                    category = Category.objects.filter(
                        name=auto_category_name,
                        family=self.family
                    ).first()
                    if not category:
                        # Try default category
                        category = Category.objects.filter(
                            name=auto_category_name,
                            is_default=True
                        ).first()
                    if category:
                        self.category = category
                except Exception:
                    pass
        
        super().save(*args, **kwargs)
    
    @property
    def total_value(self):
        """Calculate total value of this item (quantity * price)."""
        if self.price:
            return self.quantity * self.price
        return None
    
    @property
    def is_low_stock(self):
        """Check if item quantity is at or below the low stock threshold."""
        return self.quantity <= self.low_stock_threshold


class ShoppingListItem(models.Model):
    """
    Shopping list item model for tracking items to purchase.
    Links to an inventory item and tracks purchase status.
    """
    item = models.OneToOneField(
        Item,
        on_delete=models.CASCADE,
        related_name='shopping_list_entry'
    )
    family = models.ForeignKey(
        'families.Family',
        on_delete=models.CASCADE,
        related_name='shopping_list_items'
    )
    quantity_to_buy = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, default='')
    
    class Meta:
        db_table = 'shopping_list_items'
        verbose_name = 'Shopping List Item'
        verbose_name_plural = 'Shopping List Items'
        ordering = ['-added_at']
    
    def __str__(self):
        return f"Shopping: {self.item.name}"
