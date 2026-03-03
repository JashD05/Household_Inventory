from django.urls import path
from apps.inventory.views import (
    CategoryListCreateView,
    CategoryDetailView,
    ShopListCreateView,
    ShopDetailView,
    ItemListCreateView,
    ItemDetailView,
    ItemQuantityUpdateView,
    ItemAggregateView,
    ShoppingListView,
    LowStockItemsView,
)

urlpatterns = [
    # Categories
    path('categories/', CategoryListCreateView.as_view(), name='category-list-create'),
    path('categories/<int:pk>/', CategoryDetailView.as_view(), name='category-detail'),
    
    # Shops
    path('shops/', ShopListCreateView.as_view(), name='shop-list-create'),
    path('shops/<int:pk>/', ShopDetailView.as_view(), name='shop-detail'),
    
    # Items
    path('items/', ItemListCreateView.as_view(), name='item-list-create'),
    path('items/aggregate/', ItemAggregateView.as_view(), name='item-aggregate'),
    path('items/<int:pk>/', ItemDetailView.as_view(), name='item-detail'),
    path('items/<int:pk>/quantity/', ItemQuantityUpdateView.as_view(), name='item-quantity'),
    
    # Shopping List
    path('shopping-list/', ShoppingListView.as_view(), name='shopping-list'),
    path('low-stock/', LowStockItemsView.as_view(), name='low-stock-items'),
]
