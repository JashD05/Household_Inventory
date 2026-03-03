from django.urls import path

from apps.csv_handler.views import ExportCSVView, ImportCSVView

urlpatterns = [
    path('export/', ExportCSVView.as_view(), name='export_csv'),
    path('import/', ImportCSVView.as_view(), name='import_csv'),
]
