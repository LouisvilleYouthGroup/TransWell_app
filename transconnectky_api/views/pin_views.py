from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from ..serializers import PinSerializer
from ..models import Pin
from ..permissions import IsOwnerOrReadOnlyPublic

class PinViewSet(viewsets.ModelViewSet):
    serializer_class = PinSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnlyPublic]

    def get_queryset(self):
        """
        Custom queryset to filter pins.
        - Authenticated users see their own pins + all public pins.
        - Unauthenticated users see only public pins.
        """
        user = self.request.user
        base_queryset = Pin.objects.all()

        if user.is_authenticated:
            queryset = base_queryset.filter(Q(user=user) | Q(public=True))
        else:
            queryset = base_queryset.filter(public=True)
        
        return queryset.distinct()

    def perform_create(self, serializer):
        """
        Automatically set the user for a new pin.
        """
        serializer.save(user=self.request.user)