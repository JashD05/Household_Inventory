from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db import models
from django.db.models import Sum, Count, F, Value
from django.db.models.functions import Coalesce

from apps.inventory.models import Item, Category, Shop, ShoppingListItem
from apps.inventory.serializers import (
    ItemSerializer,
    ItemListSerializer,
    ItemCreateUpdateSerializer,
    QuickQuantityUpdateSerializer,
    ItemAggregateSerializer,
    CategorySerializer,
    ShopSerializer,
    ShoppingListItemSerializer
)


class FamilyScopedMixin:
    """Mixin to filter queryset by user's family."""
    
    def get_family_queryset(self, model):
        """Get queryset filtered by user's family."""
        family = self.request.user.family
        if family:
            return model.objects.filter(family=family)
        return model.objects.none()


# Category Views
class CategoryListCreateView(FamilyScopedMixin, generics.ListCreateAPIView):
    """List or create categories."""
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        family = self.request.user.family
        if family:
            return Category.objects.filter(
                models.Q(family=family) | models.Q(is_default=True)
            )
        return Category.objects.filter(is_default=True)
    
    def perform_create(self, serializer):
        serializer.save(family=self.request.user.family)


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get, update, or delete a category."""
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        family = self.request.user.family
        if family:
            return Category.objects.filter(family=family)
        return Category.objects.none()


# Shop Views
class ShopListCreateView(FamilyScopedMixin, generics.ListCreateAPIView):
    """List or create shops."""
    serializer_class = ShopSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        family = self.request.user.family
        if family:
            return Shop.objects.filter(
                models.Q(family=family) | models.Q(is_default=True)
            )
        return Shop.objects.filter(is_default=True)
    
    def perform_create(self, serializer):
        serializer.save(family=self.request.user.family)


class ShopDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get, update, or delete a shop."""
    serializer_class = ShopSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        family = self.request.user.family
        if family:
            return Shop.objects.filter(family=family)
        return Shop.objects.none()


# Item Views
class ItemListCreateView(generics.ListCreateAPIView):
    """List or create items."""
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'shop', 'is_daily_use']
    search_fields = ['name', 'local_name', 'description', 'translated_name']
    ordering_fields = ['name', 'quantity', 'purchase_date', 'created_at', 'price']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ItemCreateUpdateSerializer
        return ItemListSerializer
    
    def get_queryset(self):
        family = self.request.user.family
        if not family:
            return Item.objects.none()
        
        queryset = Item.objects.filter(family=family)
        
        # Additional date filters
        purchase_date_from = self.request.query_params.get('purchase_date_from')
        purchase_date_to = self.request.query_params.get('purchase_date_to')
        
        if purchase_date_from:
            queryset = queryset.filter(purchase_date__gte=purchase_date_from)
        if purchase_date_to:
            queryset = queryset.filter(purchase_date__lte=purchase_date_to)
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(
            family=self.request.user.family,
            added_by=self.request.user
        )
    
    def create(self, request, *args, **kwargs):
        """Override create to implement quantity stacking and return full ItemSerializer in response."""
        family = request.user.family
        if not family:
            return Response(
                {'error': 'User must belong to a family to create items.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Check for existing item with same name and category
        item_name = serializer.validated_data.get('name', '')
        item_category = serializer.validated_data.get('category')
        new_quantity = serializer.validated_data.get('quantity', 1)
        
        existing_item = Item.objects.filter(
            family=family,
            name__iexact=item_name,
            category=item_category
        ).first()
        
        if existing_item:
            # Merge: increment quantity on existing item
            existing_item.quantity += new_quantity
            existing_item.save()
            output_serializer = ItemSerializer(existing_item)
            headers = self.get_success_headers(output_serializer.data)
            headers['X-Item-Merged'] = 'true'
            return Response(output_serializer.data, status=status.HTTP_200_OK, headers=headers)
        
        # No existing item, create new
        self.perform_create(serializer)
        instance = serializer.instance
        output_serializer = ItemSerializer(instance)
        headers = self.get_success_headers(output_serializer.data)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED, headers=headers)


class ItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get, update, or delete an item."""
    serializer_class = ItemSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        family = self.request.user.family
        if family:
            return Item.objects.filter(family=family)
        return Item.objects.none()
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return ItemCreateUpdateSerializer
        return ItemSerializer


class ItemQuantityUpdateView(generics.UpdateAPIView):
    """Quick update for item quantity."""
    serializer_class = QuickQuantityUpdateSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        family = self.request.user.family
        if family:
            return Item.objects.filter(family=family)
        return Item.objects.none()


class ItemAggregateView(APIView):
    """Get aggregated items grouped by name and category."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        family = request.user.family
        if not family:
            return Response([], status=status.HTTP_200_OK)
        
        items = Item.objects.filter(family=family).select_related('category', 'shop')
        
        # Apply filters if provided
        category_id = request.query_params.get('category')
        shop_id = request.query_params.get('shop')
        is_daily_use = request.query_params.get('is_daily_use')
        search = request.query_params.get('search')
        
        if category_id:
            items = items.filter(category_id=category_id)
        if shop_id:
            items = items.filter(shop_id=shop_id)
        if is_daily_use is not None:
            items = items.filter(is_daily_use=is_daily_use.lower() == 'true')
        if search:
            items = items.filter(
                models.Q(name__icontains=search) |
                models.Q(local_name__icontains=search) |
                models.Q(translated_name__icontains=search)
            )
        
        # Group by name and category
        grouped = {}
        for item in items:
            key = (item.name, item.category_id)
            if key not in grouped:
                grouped[key] = {
                    'name': item.name,
                    'local_name': item.local_name,
                    'translated_name': item.translated_name,
                    'category_id': item.category_id,
                    'category_name': item.category.name if item.category else None,
                    'category_icon': item.category.icon if item.category else None,
                    'total_quantity': 0,
                    'item_count': 0,
                    'item_ids': [],
                    'total_value': 0,
                    'shops': set(),
                }
            grouped[key]['total_quantity'] += item.quantity
            grouped[key]['item_count'] += 1
            grouped[key]['item_ids'].append(item.id)
            if item.price and item.quantity:
                grouped[key]['total_value'] += float(item.price) * item.quantity
            if item.shop:
                grouped[key]['shops'].add(item.shop.name)
        
        # Convert to list and clean up
        result = []
        for data in grouped.values():
            data['shops'] = sorted(list(data['shops']))
            if data['total_value'] == 0:
                data['total_value'] = None
            result.append(data)
        
        # Sort by name
        result.sort(key=lambda x: x['name'].lower())
        
        serializer = ItemAggregateSerializer(result, many=True)
        return Response(serializer.data)


# Shopping List Views
class ShoppingListView(APIView):
    """Manage shopping list - view low stock items and add/remove from shopping list."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get all items in shopping list and items that are low stock."""
        family = request.user.family
        if not family:
            return Response([], status=status.HTTP_200_OK)
        
        # Get items already in shopping list
        shopping_list_items = ShoppingListItem.objects.filter(
            family=family
        ).select_related('item', 'item__category')
        shopping_serializer = ShoppingListItemSerializer(shopping_list_items, many=True)
        
        return Response(shopping_serializer.data)
    
    def post(self, request):
        """Add item to shopping list or mark as purchased."""
        family = request.user.family
        if not family:
            return Response(
                {'error': 'User must belong to a family.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        item_id = request.data.get('item_id')
        purchased = request.data.get('purchased', False)
        quantity_to_buy = request.data.get('quantity_to_buy', 1)
        notes = request.data.get('notes', '')
        
        if not item_id:
            return Response(
                {'error': 'item_id is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            item = Item.objects.get(id=item_id, family=family)
        except Item.DoesNotExist:
            return Response(
                {'error': 'Item not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if purchased:
            # Mark as purchased: increment item quantity and remove from shopping list
            purchase_quantity = request.data.get('purchase_quantity', quantity_to_buy)
            item.quantity += purchase_quantity
            item.save()
            
            # Remove from shopping list if exists
            ShoppingListItem.objects.filter(item=item, family=family).delete()
            
            return Response({
                'message': f'Item purchased. Quantity increased by {purchase_quantity}.',
                'item': ItemSerializer(item).data
            }, status=status.HTTP_200_OK)
        else:
            # Add to shopping list
            shopping_item, created = ShoppingListItem.objects.get_or_create(
                item=item,
                family=family,
                defaults={
                    'quantity_to_buy': quantity_to_buy,
                    'notes': notes
                }
            )
            
            if not created:
                # Update existing entry
                shopping_item.quantity_to_buy = quantity_to_buy
                shopping_item.notes = notes
                shopping_item.save()
            
            serializer = ShoppingListItemSerializer(shopping_item)
            return Response(serializer.data, status=status.HTTP_200_OK if not created else status.HTTP_201_CREATED)
    
    def delete(self, request):
        """Remove item from shopping list."""
        family = request.user.family
        if not family:
            return Response(
                {'error': 'User must belong to a family.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        item_id = request.data.get('item_id')
        if not item_id:
            return Response(
                {'error': 'item_id is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        deleted, _ = ShoppingListItem.objects.filter(
            item_id=item_id,
            family=family
        ).delete()
        
        if deleted:
            return Response({'message': 'Item removed from shopping list.'}, status=status.HTTP_200_OK)
        return Response({'error': 'Item not found in shopping list.'}, status=status.HTTP_404_NOT_FOUND)


class LowStockItemsView(APIView):
    """Get items that are at or below their low stock threshold."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Return items where quantity <= low_stock_threshold."""
        family = request.user.family
        if not family:
            return Response([], status=status.HTTP_200_OK)
        
        # Get items where quantity <= low_stock_threshold
        low_stock_items = Item.objects.filter(
            family=family,
            quantity__lte=models.F('low_stock_threshold')
        ).select_related('category')
        
        serializer = ItemListSerializer(low_stock_items, many=True)
        return Response(serializer.data)
