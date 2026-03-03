from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.families.models import Family
from apps.families.serializers import (
    FamilySerializer,
    FamilyCreateSerializer,
    FamilyJoinSerializer
)
from apps.accounts.serializers import UserSerializer


class FamilyCreateView(generics.CreateAPIView):
    """Create a new family."""
    serializer_class = FamilyCreateSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        family = serializer.save()
        user = self.request.user
        user.family = family
        user.role = 'admin'
        user.save()


class FamilyDetailView(generics.RetrieveUpdateAPIView):
    """Get or update family details."""
    serializer_class = FamilySerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        return self.request.user.family


class FamilyJoinView(APIView):
    """Join a family using an invite code."""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = FamilyJoinSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        invite_code = serializer.validated_data['invite_code']
        family = Family.objects.get(invite_code=invite_code)
        user = request.user
        
        if user.family == family:
            return Response(
                {'message': 'You are already a member of this family.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.family = family
        user.role = 'member'
        user.save()
        
        return Response({
            'message': f'Successfully joined {family.name}.',
            'family': FamilySerializer(family).data
        })


class FamilyMembersView(generics.ListAPIView):
    """List all members of the current user's family."""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        family = self.request.user.family
        if family:
            return family.members.all()
        return []
