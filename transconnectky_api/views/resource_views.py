# myapp/views/resource_views.py
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Avg, Count
from ..serializers import ResourceSerializer # Note the relative import
from ..models import Resource # Note the relative import
from ..permissions import IsOwnerOrReadOnlyPublic # Note the relative import

class ResourceViewSet(viewsets.ModelViewSet):
    serializer_class = ResourceSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnlyPublic]

    def get_queryset(self):
        user = self.request.user
        
        # Annotate the queryset with average_rating and rating_count
        queryset = Resource.objects.annotate(
            average_rating=Avg('ratings__rating'),
            rating_count=Count('ratings')
        )
        
        if user.is_authenticated:
            # Users see their own resources + all public ones
            return queryset.filter(Q(user=user) | Q(public=True)).distinct()
        else:
            # Unauthenticated users see only public resources
            return queryset.filter(public=True)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)