import csv
from io import StringIO, TextIOWrapper
from django.http import HttpResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from apps.inventory.models import Item, Category, Shop


class ExportCSVView(APIView):
    """Export all items to CSV file."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        family = request.user.family
        if not family:
            return Response({'error': 'User is not in a family.'}, status=400)
        
        items = Item.objects.filter(family=family).select_related(
            'category', 'shop'
        )
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="inventory_export.csv"'
        
        writer = csv.writer(response)
        
        # Write header
        writer.writerow([
            'name', 'local_name', 'description', 'quantity', 'price',
            'purchase_date', 'is_daily_use', 'category', 'shop', 'notes'
        ])
        
        # Write data
        for item in items:
            writer.writerow([
                item.name,
                item.local_name,
                item.description,
                item.quantity,
                item.price or '',
                item.purchase_date or '',
                item.is_daily_use,
                item.category.name if item.category else '',
                item.shop.name if item.shop else '',
                item.notes
            ])
        
        return response


class ImportCSVView(APIView):
    """Import items from CSV file."""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        family = request.user.family
        if not family:
            return Response({'error': 'User is not in a family.'}, status=400)
        
        csv_file = request.FILES.get('file')
        if not csv_file:
            return Response({'error': 'No file provided.'}, status=400)
        
        if not csv_file.name.endswith('.csv'):
            return Response({'error': 'File must be a CSV.'}, status=400)
        
        # Decode file
        try:
            decoded_file = TextIOWrapper(csv_file.file, encoding='utf-8')
            reader = csv.DictReader(decoded_file)
        except Exception as e:
            return Response({'error': f'Error reading file: {str(e)}'}, status=400)
        
        created_count = 0
        error_count = 0
        errors = []
        
        for row_num, row in enumerate(reader, start=2):  # Start at 2 (1 is header)
            try:
                # Get or create category
                category = None
                if row.get('category'):
                    category, _ = Category.objects.get_or_create(
                        name=row['category'],
                        family=family,
                        defaults={'is_default': False}
                    )
                
                # Get or create shop
                shop = None
                if row.get('shop'):
                    shop, _ = Shop.objects.get_or_create(
                        name=row['shop'],
                        family=family,
                        defaults={'is_default': False}
                    )
                
                # Support both old (is_necessity) and new (is_daily_use) field names
                is_daily_use = False
                if row.get('is_daily_use'):
                    is_daily_use = row.get('is_daily_use', '').lower() == 'true'
                elif row.get('is_necessity'):
                    is_daily_use = row.get('is_necessity', '').lower() == 'true'
                
                # Create item
                Item.objects.create(
                    name=row['name'],
                    local_name=row.get('local_name', ''),
                    description=row.get('description', ''),
                    quantity=int(row.get('quantity', 1)),
                    price=row.get('price') or None,
                    purchase_date=row.get('purchase_date') or None,
                    is_daily_use=is_daily_use,
                    category=category,
                    shop=shop,
                    notes=row.get('notes', ''),
                    family=family,
                    added_by=request.user
                )
                created_count += 1
            except Exception as e:
                error_count += 1
                errors.append(f'Row {row_num}: {str(e)}')
        
        return Response({
            'message': f'Import complete. {created_count} items created.',
            'created_count': created_count,
            'error_count': error_count,
            'errors': errors[:10]  # Return first 10 errors
        })
