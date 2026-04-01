from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone

from ..models import ServiceListing, ServiceExchange
from ..serializers import ServiceListingSerializer, ServiceExchangeSerializer


class ServiceListingViewSet(viewsets.ModelViewSet):
    """
    CRUD for service listings (offers & requests).

    GET  /api/listings/                     — browse / search
    POST /api/listings/                     — create listing
    GET  /api/listings/{id}/                — detail
    POST /api/listings/{id}/match/          — accept / start a match
    """
    serializer_class = ServiceListingSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        qs = ServiceListing.objects.select_related('creator', 'creator__time_wallet')
        # filter by type, category, status via query params
        listing_type = self.request.query_params.get('type')
        category = self.request.query_params.get('category')
        listing_status = self.request.query_params.get('status')
        if listing_type:
            qs = qs.filter(type=listing_type)
        if category:
            qs = qs.filter(category__icontains=category)
        if listing_status:
            qs = qs.filter(status=listing_status)
        return qs

    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)

    def perform_update(self, serializer):
        # Only the creator may edit their listing
        if serializer.instance.creator != self.request.user:
            self.permission_denied(self.request)
        serializer.save()

    def perform_destroy(self, instance):
        if instance.creator != self.request.user:
            self.permission_denied(self.request)
        instance.delete()

    # ── custom action: match ──────────────────────────────────────────
    @action(detail=True, methods=['post'], url_path='match')
    def match(self, request, pk=None):
        """Accept a listing and create a ServiceExchange."""
        listing = self.get_object()

        if listing.status != 'open':
            return Response(
                {'detail': 'This listing is no longer open.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if listing.creator == request.user:
            return Response(
                {'detail': 'You cannot match your own listing.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Determine provider / receiver based on listing type
        if listing.type == 'offer':
            provider = listing.creator
            receiver = request.user
        else:  # request
            provider = request.user
            receiver = listing.creator

        agreed_minutes = request.data.get('agreed_minutes', listing.estimated_minutes)

        exchange = ServiceExchange.objects.create(
            listing=listing,
            provider=provider,
            receiver=receiver,
            agreed_minutes=agreed_minutes,
        )
        listing.status = 'matched'
        listing.save(update_fields=['status'])

        return Response(
            ServiceExchangeSerializer(exchange).data,
            status=status.HTTP_201_CREATED,
        )
