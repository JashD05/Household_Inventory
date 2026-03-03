from django.urls import path
from apps.reports.views import (
    ReportSummaryView,
    ReportByCategoryView,
    ReportByShopView,
    ReportByPurchaseDateView,
)

urlpatterns = [
    path('summary/', ReportSummaryView.as_view(), name='report-summary'),
    path('by-category/', ReportByCategoryView.as_view(), name='report-by-category'),
    path('by-shop/', ReportByShopView.as_view(), name='report-by-shop'),
    path('by-purchase-date/', ReportByPurchaseDateView.as_view(), name='report-by-purchase-date'),
]
