# transconnectky_api/views/calendar_views.py
from django.shortcuts import render
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ..models import CalendarEvent, EventFavorite
from ..serializers import CalendarEventSerializer


class CalendarEventViewSet(viewsets.ModelViewSet):
    """
    CRUD for calendar events.
    All authenticated users can view public events.
    Only the creator can update/delete their own events.
    Admins/staff can manage any event.
    """
    serializer_class = CalendarEventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = CalendarEvent.objects.select_related('creator')

        # Optional month/year filter: ?year=2026&month=4
        year = self.request.query_params.get('year')
        month = self.request.query_params.get('month')
        if year and month:
            qs = qs.filter(
                start_time__year=int(year),
                start_time__month=int(month),
            )

        return qs

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['request'] = self.request
        return ctx

    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)

    def perform_update(self, serializer):
        event = self.get_object()
        if event.creator != self.request.user and not self.request.user.is_staff:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You can only edit your own events.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.creator != self.request.user and not self.request.user.is_staff:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You can only delete your own events.")
        instance.delete()

    # ── Toggle favourite ──────────────────────────────────────────
    @action(detail=True, methods=['post'], url_path='favorite')
    def toggle_favorite(self, request, pk=None):
        """POST — toggle favourite on/off for this event."""
        event = self.get_object()
        fav, created = EventFavorite.objects.get_or_create(
            user=request.user, event=event,
        )
        if not created:
            fav.delete()
            favorited = False
        else:
            favorited = True

        return Response({
            'favorited': favorited,
            'favorite_count': event.favorites.count(),
        })

    # ── My favourites (upcoming, chronological) ───────────────────
    @action(detail=False, methods=['get'], url_path='my-favorites')
    def my_favorites(self, request):
        """
        GET — return the user's favorited events that haven't ended yet,
        sorted chronologically. Supports ?limit=N (default 5).
        """
        now = timezone.now()
        limit = min(int(request.query_params.get('limit', 5)), 100)

        qs = (
            CalendarEvent.objects
            .filter(
                favorites__user=request.user,
                start_time__gte=now,
            )
            .select_related('creator')
            .order_by('start_time')
        )

        total = qs.count()
        events = qs[:limit]
        serializer = self.get_serializer(events, many=True)

        return Response({
            'results': serializer.data,
            'total': total,
            'has_more': total > limit,
        })

    # ── All favorites (paginated, for the "see more" screen) ──────
    @action(detail=False, methods=['get'], url_path='all-favorites')
    def all_favorites(self, request):
        """
        GET — return ALL of the user's favorited upcoming events.
        """
        now = timezone.now()
        qs = (
            CalendarEvent.objects
            .filter(
                favorites__user=request.user,
                start_time__gte=now,
            )
            .select_related('creator')
            .order_by('start_time')
        )
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)


def calendar_view(request):
    """Render the calendar template."""
    return render(request, 'transconnectky_api/calendar.html')
