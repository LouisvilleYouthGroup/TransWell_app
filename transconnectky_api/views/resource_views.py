# myapp/views/resource_views.py
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from ..serializers import ResourceSerializer # Note the relative import
from ..models import Resource # Note the relative import
from ..permissions import IsOwnerOrReadOnlyPublic # Note the relative import

class ResourceViewSet(viewsets.ModelViewSet):
    serializer_class = ResourceSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnlyPublic]

    def get_queryset(self):
        """
        Custom queryset to filter resources based on ownership and public status.
        - Authenticated users see their own resources + all public resources.
        - Unauthenticated users see only public resources.
        """
        user = self.request.user
        if user.is_authenticated:
            return Resource.objects.filter(Q(user=user) | Q(public=True)).distinct()
        else:
            return Resource.objects.filter(public=True)

    def perform_create(self, serializer):
        """
        Automatically set the user for a new resource to the requesting user.
        """
        serializer.save(user=self.request.user)