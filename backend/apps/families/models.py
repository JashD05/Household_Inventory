import uuid
from django.db import models


class Family(models.Model):
    """
    Family model to group users together.
    Users in the same family share inventory items.
    """
    name = models.CharField(max_length=100)
    invite_code = models.CharField(max_length=10, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'families'
        verbose_name = 'Family'
        verbose_name_plural = 'Families'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.invite_code:
            self.invite_code = self.generate_invite_code()
        super().save(*args, **kwargs)
    
    @staticmethod
    def generate_invite_code():
        """Generate a unique 8-character invite code."""
        return uuid.uuid4().hex[:8].upper()
    
    @property
    def member_count(self):
        """Return the number of members in this family."""
        return self.members.count()
