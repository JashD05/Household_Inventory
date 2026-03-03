from rest_framework import serializers
from apps.families.models import Family
from apps.accounts.serializers import UserSerializer


class FamilySerializer(serializers.ModelSerializer):
    """Serializer for Family model."""
    member_count = serializers.ReadOnlyField()
    members = UserSerializer(many=True, read_only=True)
    
    class Meta:
        model = Family
        fields = [
            'id', 'name', 'invite_code', 'member_count',
            'members', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'invite_code', 'created_at', 'updated_at']


class FamilyCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new family."""
    member_count = serializers.ReadOnlyField()
    
    class Meta:
        model = Family
        fields = ['id', 'name', 'invite_code', 'member_count', 'created_at']
        read_only_fields = ['id', 'invite_code', 'member_count', 'created_at']


class FamilyJoinSerializer(serializers.Serializer):
    """Serializer for joining a family via invite code."""
    invite_code = serializers.CharField(max_length=10)
    
    def validate_invite_code(self, value):
        try:
            family = Family.objects.get(invite_code=value.upper())
        except Family.DoesNotExist:
            raise serializers.ValidationError('Invalid invite code.')
        return value.upper()
