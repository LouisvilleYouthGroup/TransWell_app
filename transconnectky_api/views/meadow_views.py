# transconnectky_api/views/meadow_views.py
from django.utils import timezone
from django.db.models import Q
from rest_framework import viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ..models import MeadowFlower, MeadowFlowerComment, Friendship, CustomUser
from ..serializers import MeadowFlowerSerializer, MeadowFlowerCommentSerializer


class MeadowFlowerViewSet(viewsets.ModelViewSet):
    """
    CRUD for Meadow flowers (temporary live-chat topics).
    - Anyone can list/view flowers.
    - Authenticated users can create temporary flowers.
    - The permanent 'Say Hi' flower cannot be deleted.
    """
    serializer_class = MeadowFlowerSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return MeadowFlower.objects.prefetch_related(
            'comments', 'comments__user'
        ).select_related('creator')

    def perform_create(self, serializer):
        import random
        serializer.save(
            creator=self.request.user,
            is_permanent=False,
            position_x=random.uniform(15, 85),
            position_y=random.uniform(25, 85),
        )

    def destroy(self, request, *args, **kwargs):
        flower = self.get_object()
        if flower.is_permanent:
            return Response(
                {"detail": "The 'Say Hi' flower cannot be deleted."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if flower.creator != request.user and not request.user.is_staff:
            return Response(
                {"detail": "You can only delete flowers you created."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().destroy(request, *args, **kwargs)


class MeadowFlowerCommentViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    """
    Comments inside a Meadow flower live-chat.
    Creating a comment bumps the flower's last_activity_at.
    """
    serializer_class = MeadowFlowerCommentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        flower_id = self.kwargs.get('flower_id')
        return MeadowFlowerComment.objects.filter(
            flower_id=flower_id
        ).select_related('user')

    def perform_create(self, serializer):
        flower_id = self.kwargs.get('flower_id')
        flower = MeadowFlower.objects.get(pk=flower_id)
        serializer.save(user=self.request.user, flower=flower)
        # Bump activity timestamp
        flower.last_activity_at = timezone.now()
        flower.save(update_fields=['last_activity_at'])


class MeadowPresenceView(viewsets.ViewSet):
    """
    Returns the list of users currently 'in' the Meadow
    with their butterfly data (profile pic, username, id).
    The mobile app hits this to know which butterflies to render.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """
        Return all users who have been active in The Meadow
        in the last 5 minutes (approximation of 'online in meadow').
        """
        # Users who commented on any flower in the last 5 minutes
        cutoff = timezone.now() - timezone.timedelta(minutes=5)
        recent_user_ids = MeadowFlowerComment.objects.filter(
            created_at__gte=cutoff
        ).values_list('user_id', flat=True).distinct()

        # Always include the requesting user
        user_ids = set(recent_user_ids) | {request.user.id}

        users = CustomUser.objects.filter(id__in=user_ids).values(
            'id', 'username', 'profile_pic'
        )

        return Response(list(users))


class MeadowFriendCheckView(viewsets.ViewSet):
    """
    Check if the current user is friends with a target user
    (used by the Meadow UI to decide if DM is allowed).
    """
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, pk=None):
        target_user_id = pk
        is_friend = Friendship.objects.filter(
            Q(from_user=request.user, to_user_id=target_user_id, status='accepted') |
            Q(from_user_id=target_user_id, to_user=request.user, status='accepted')
        ).exists()
        return Response({
            'user_id': int(target_user_id),
            'is_friend': is_friend,
        })
