from rest_framework import viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.contrib.auth import get_user_model

from ..models import Notification, UserNotification
from ..serializers import (
    NotificationCreateSerializer,
    NotificationDetailSerializer,
    AudiencePreviewSerializer,
)

User = get_user_model()


def _resolve_recipients(audience, recipient_ids=None):
    """Return a queryset of active users matching the audience filter."""
    qs = User.objects.filter(is_active=True)
    if audience == 'all':
        return qs
    elif audience == 'custom':
        return qs.filter(id__in=(recipient_ids or []))
    else:
        # audience matches a user_type value: 'user', 'org', 'admin'
        return qs.filter(user_type=audience)


class AdminNotificationViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """
    Admin notification management.

    GET   /api/admin/notifications/              — list sent notifications
    POST  /api/admin/notifications/              — compose & send
    GET   /api/admin/notifications/{id}/         — detail with read stats
    POST  /api/admin/notifications/preview/      — preview recipient count
    GET   /api/admin/notifications/user-types/   — list user types + counts
    """
    permission_classes = [IsAdminUser]

    def get_serializer_class(self):
        if self.action == 'create':
            return NotificationCreateSerializer
        return NotificationDetailSerializer

    def get_queryset(self):
        return Notification.objects.select_related('sender').all()

    # ---- Create & fan-out --------------------------------------------------
    def create(self, request, *args, **kwargs):
        serializer = NotificationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        recipient_ids = data.pop('recipient_ids', [])

        notification = Notification.objects.create(
            sender=request.user,
            **data,
        )

        recipients = _resolve_recipients(notification.audience, recipient_ids)
        deliveries = [
            UserNotification(notification=notification, user=user)
            for user in recipients
        ]
        UserNotification.objects.bulk_create(deliveries)

        # Push real-time via WebSocket channel layer
        channel_layer = get_channel_layer()
        if channel_layer:
            payload = {
                'type': 'admin_notification',
                'id': notification.id,
                'title': notification.title,
                'body': notification.body,
                'priority': notification.priority,
            }
            for user in recipients:
                async_to_sync(channel_layer.group_send)(
                    f'user_{user.id}',
                    {'type': 'send_notification', 'content': payload},
                )

        out = NotificationDetailSerializer(notification)
        return Response(out.data, status=status.HTTP_201_CREATED)

    # ---- Preview recipients before sending ---------------------------------
    @action(detail=False, methods=['post'], url_path='preview')
    def preview(self, request):
        audience = request.data.get('audience', 'all')
        recipient_ids = request.data.get('recipient_ids', [])

        recipients = _resolve_recipients(audience, recipient_ids)
        user_list = list(
            recipients.values('id', 'username', 'user_type')[:50]
        )

        serializer = AudiencePreviewSerializer({
            'audience': audience,
            'recipient_ids': recipient_ids,
            'count': recipients.count(),
            'users': user_list,
        })
        return Response(serializer.data)

    # ---- List user types + counts for the subdivision screen ---------------
    @action(detail=False, methods=['get'], url_path='user-types')
    def user_types(self, request):
        from django.db.models import Count
        counts = (
            User.objects.filter(is_active=True)
            .values('user_type')
            .annotate(count=Count('id'))
            .order_by('user_type')
        )
        type_map = dict(User.USER_TYPE_CHOICES) if hasattr(User, 'USER_TYPE_CHOICES') else {}
        result = [
            {
                'value': entry['user_type'],
                'label': type_map.get(entry['user_type'], entry['user_type']),
                'count': entry['count'],
            }
            for entry in counts
        ]
        total = User.objects.filter(is_active=True).count()
        result.insert(0, {'value': 'all', 'label': 'All Users', 'count': total})
        return Response(result)
