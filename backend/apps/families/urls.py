from django.urls import path

from apps.families.views import (
    FamilyCreateView,
    FamilyDetailView,
    FamilyJoinView,
    FamilyMembersView
)

urlpatterns = [
    path('', FamilyCreateView.as_view(), name='family_create'),
    path('<int:pk>/', FamilyDetailView.as_view(), name='family_detail'),
    path('join/', FamilyJoinView.as_view(), name='family_join'),
    path('<int:pk>/members/', FamilyMembersView.as_view(), name='family_members'),
]
