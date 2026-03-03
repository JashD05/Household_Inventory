from rest_framework import serializers
from apps.inventory.models import Item, Category, Shop, ShoppingListItem


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for Category model."""
    item_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = [
            'id', 'name', 'icon', 'is_default', 'family',
            'item_count', 'created_at'
        ]
        read_only_fields = ['id', 'is_default', 'family', 'created_at']
    
    def get_item_count(self, obj):
        return obj.items.count()


class ShopSerializer(serializers.ModelSerializer):
    """Serializer for Shop model."""
    item_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Shop
        fields = [
            'id', 'name', 'address', 'website', 'is_default', 'family',
            'item_count', 'created_at'
        ]
        read_only_fields = ['id', 'is_default', 'family', 'created_at']
    
    def get_item_count(self, obj):
        return obj.items.count()


class ItemSerializer(serializers.ModelSerializer):
    """Serializer for Item model."""
    total_value = serializers.ReadOnlyField()
    is_low_stock = serializers.ReadOnlyField()
    category_name = serializers.CharField(source='category.name', read_only=True)
    shop_name = serializers.CharField(source='shop.name', read_only=True)
    added_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Item
        fields = [
            'id', 'name', 'local_name', 'translated_name', 'description', 'quantity', 'price',
            'purchase_date', 'notes', 'is_daily_use', 'low_stock_threshold', 'is_low_stock',
            'category', 'category_name', 'shop', 'shop_name', 'family',
            'added_by', 'added_by_name', 'total_value', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'family', 'added_by', 'translated_name', 'created_at', 'updated_at']
    
    def get_added_by_name(self, obj):
        if obj.added_by:
            return obj.added_by.username
        return None


class ItemListSerializer(serializers.ModelSerializer):
    """Simplified serializer for item listing."""
    category_name = serializers.CharField(source='category.name', read_only=True)
    is_low_stock = serializers.ReadOnlyField()
    
    class Meta:
        model = Item
        fields = [
            'id', 'name', 'local_name', 'translated_name', 'quantity', 'price',
            'purchase_date', 'is_daily_use', 'low_stock_threshold', 'is_low_stock', 'category_name'
        ]


class ItemCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating and updating items."""
    
    class Meta:
        model = Item
        fields = [
            'name', 'local_name', 'description', 'quantity', 'price',
            'purchase_date', 'notes', 'is_daily_use', 'low_stock_threshold', 'category',
            'shop'
        ]
    
    def validate_quantity(self, value):
        if value < 0:
            raise serializers.ValidationError('Quantity cannot be negative.')
        return value


class QuickQuantityUpdateSerializer(serializers.ModelSerializer):
    """Serializer for quick quantity updates."""
    
    class Meta:
        model = Item
        fields = ['quantity']


class ItemAggregateSerializer(serializers.Serializer):
    """Serializer for aggregated item data grouped by name and category."""
    name = serializers.CharField()
    local_name = serializers.CharField()
    translated_name = serializers.CharField(allow_null=True)
    category_id = serializers.IntegerField(allow_null=True)
    category_name = serializers.CharField(allow_null=True)
    category_icon = serializers.CharField(allow_null=True)
    total_quantity = serializers.IntegerField()
    item_count = serializers.IntegerField()
    item_ids = serializers.ListField(child=serializers.IntegerField())
    total_value = serializers.DecimalField(max_digits=12, decimal_places=2, allow_null=True)
    shops = serializers.ListField(child=serializers.CharField())


class ShoppingListItemSerializer(serializers.ModelSerializer):
    """Serializer for shopping list items."""
    item_name = serializers.CharField(source='item.name', read_only=True)
    item_quantity = serializers.IntegerField(source='item.quantity', read_only=True)
    item_low_stock_threshold = serializers.IntegerField(source='item.low_stock_threshold', read_only=True)
    category_name = serializers.CharField(source='item.category.name', read_only=True)
    
    class Meta:
        model = ShoppingListItem
        fields = [
            'id', 'item', 'item_name', 'item_quantity', 'item_low_stock_threshold',
            'category_name', 'quantity_to_buy', 'notes', 'added_at'
        ]
        read_only_fields = ['id', 'family', 'added_at']
