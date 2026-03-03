from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Count, Q
from django.db.models.functions import Coalesce, ExtractYear, ExtractMonth

from apps.inventory.models import Item, Category, Shop


class ReportSummaryView(APIView):
    """Get summary statistics for inventory."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        family = request.user.family
        if not family:
            return Response({'error': 'User is not in a family.'}, status=400)
        
        items = Item.objects.filter(family=family)
        
        total_items = items.count()
        total_quantity = items.aggregate(total=Sum('quantity'))['total'] or 0
        total_value = items.aggregate(
            total=Sum('price')
        )['total'] or 0
        daily_use_count = items.filter(is_daily_use=True).count()
        low_stock_count = items.filter(quantity__lte=5).count()
        
        return Response({
            'total_items': total_items,
            'total_quantity': total_quantity,
            'total_value': total_value,
            'daily_use_count': daily_use_count,
            'low_stock_count': low_stock_count,
        })


class ReportByCategoryView(APIView):
    """Get items grouped by category."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        family = request.user.family
        if not family:
            return Response({'error': 'User is not in a family.'}, status=400)
        
        categories = Category.objects.filter(
            Q(family=family) | Q(is_default=True)
        ).annotate(
            item_count=Count('items'),
            total_quantity=Coalesce(Sum('items__quantity'), 0)
        ).values('id', 'name', 'icon', 'item_count', 'total_quantity')
        
        return Response(categories)


class ReportByShopView(APIView):
    """Get items grouped by shop."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        family = request.user.family
        if not family:
            return Response({'error': 'User is not in a family.'}, status=400)
        
        shops = Shop.objects.filter(
            Q(family=family) | Q(is_default=True)
        ).annotate(
            item_count=Count('items'),
            total_quantity=Coalesce(Sum('items__quantity'), 0),
            total_spent=Coalesce(Sum('items__price'), 0)
        ).values('id', 'name', 'item_count', 'total_quantity', 'total_spent')
        
        return Response(shops)


class ReportByPurchaseDateView(APIView):
    """Get items grouped by purchase date."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        family = request.user.family
        if not family:
            return Response({'error': 'User is not in a family.'}, status=400)
        
        items = Item.objects.filter(family=family)
        
        # Group by year and month
        items_by_date = items.annotate(
            year=ExtractYear('purchase_date'),
            month=ExtractMonth('purchase_date')
        ).values('year', 'month').annotate(
            item_count=Count('id'),
            total_quantity=Sum('quantity'),
            total_value=Sum('price')
        ).order_by('-year', '-month')
        
        return Response(items_by_date)
