from rest_framework import viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q, Max

from ..models import ChatSubscription, FeedEvent, Group
from ..serializers import ChatSubscriptionSerializer, FeedEventSerializer


class ChatSubscriptionViewSet(viewsets.ViewSet):
    """
    Subscription management for Groups (chats).

    POST   /api/groups/{group_id}/subscribe/    — subscribe
    DELETE /api/groups/{group_id}/subscribe/     — unsubscribe
    GET    /api/users/me/chat-subscriptions/     — list all subscriptions
    """
    permission_classes = [IsAuthenticated]

    def subscribe(self, request, group_id=None):
        """POST — subscribe to a group."""
        try:
            group = Group.objects.get(pk=group_id)
        except Group.DoesNotExist:
            return Response(
                {'detail': 'Group not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        sub, created = ChatSubscription.objects.get_or_create(
            user=request.user,
            group=group,
        )
        return Response(
            ChatSubscriptionSerializer(sub).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    def unsubscribe(self, request, group_id=None):
        """DELETE — unsubscribe from a group."""
        deleted, _ = ChatSubscription.objects.filter(
            user=request.user,
            group_id=group_id,
        ).delete()

        if deleted:
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response(
            {'detail': 'Not subscribed to this group.'},
            status=status.HTTP_404_NOT_FOUND,
        )


class MySubscriptionsViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """
    GET /api/users/me/chat-subscriptions/ — current user's subscriptions.
    """
    serializer_class = ChatSubscriptionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            ChatSubscription.objects
            .filter(user=self.request.user)
            .select_related('group')
        )


class FeedViewSet(viewsets.GenericViewSet):
    """
    Home feed powered by chat subscriptions.

    GET  /api/users/me/feed/                   — paginated feed (cursor-based)
    POST /api/users/me/feed/mark-read/         — bulk mark items read
    GET  /api/users/me/feed/unread-count/      — unread badge count
    """
    serializer_class = FeedEventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            FeedEvent.objects
            .filter(user=self.request.user)
            .select_related(
                'group', 'post', 'post__user',
                'comment', 'comment__user', 'actor',
            )
        )

    # ── list (cursor pagination via query params) ─────────────────────
    def list(self, request, *args, **kwargs):
        qs = self.get_queryset()

        # Cursor: client sends ?cursor_ts=<iso>&cursor_id=<int> for next page
        cursor_ts = request.query_params.get('cursor_ts')
        cursor_id = request.query_params.get('cursor_id')
        if cursor_ts and cursor_id:
            qs = qs.filter(
                Q(activity_timestamp__lt=cursor_ts)
                | Q(activity_timestamp=cursor_ts, id__lt=int(cursor_id))
            )

        # Optional filters
        event_type = request.query_params.get('type')
        if event_type:
            qs = qs.filter(type=event_type)

        is_read = request.query_params.get('is_read')
        if is_read is not None:
            qs = qs.filter(is_read=is_read.lower() == 'true')

        limit = min(int(request.query_params.get('limit', 20)), 100)
        page = list(qs[:limit])

        serializer = self.get_serializer(page, many=True)
        data = serializer.data

        # Build next cursor
        next_cursor = None
        if len(page) == limit:
            last = page[-1]
            next_cursor = {
                'cursor_ts': last.activity_timestamp.isoformat(),
                'cursor_id': last.id,
            }

        return Response({
            'results': data,
            'next_cursor': next_cursor,
            'count': len(data),
        })

    # ── mark-read ─────────────────────────────────────────────────────
    @action(detail=False, methods=['post'], url_path='mark-read')
    def mark_read(self, request):
        """Bulk mark feed items as read. Body: {"ids": [1, 2, 3]}"""
        ids = request.data.get('ids', [])
        if not isinstance(ids, list):
            return Response(
                {'detail': '"ids" must be a list.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        updated = FeedEvent.objects.filter(
            user=request.user, id__in=ids, is_read=False,
        ).update(is_read=True)
        return Response({'marked_read': updated})

    # ── unread-count ──────────────────────────────────────────────────
    @action(detail=False, methods=['get'], url_path='unread-count')
    def unread_count(self, request):
        count = FeedEvent.objects.filter(
            user=request.user, is_read=False,
        ).count()
        return Response({'unread_count': count})
