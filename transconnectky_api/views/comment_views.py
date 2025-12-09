# myapp/views/comment_views.py
from rest_framework import viewsets, status
from rest_framework.response import Response
from django.db.models import Q
from django.utils import timezone

from ..serializers import CommentSerializer
from ..models import Comment
from ..permissions import IsOwnerOrModeratorOrReadOnlyPublic


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsOwnerOrModeratorOrReadOnlyPublic]

    def get_queryset(self):
        """
        Comments visibility:
        - Always exclude soft-deleted comments.
        - Authenticated users see:
          * their own comments
          * comments on public posts
          * comments on their own posts (even if not public)
        - Unauthenticated users see only comments on public posts.
        """
        user = self.request.user
        base_qs = Comment.objects.filter(is_deleted=False)

        if user.is_authenticated:
            return base_qs.filter(
                Q(user=user) | Q(post__public=True) | Q(post__user=user)
            ).distinct()

        return base_qs.filter(post__public=True)

    def perform_create(self, serializer):
        """
        Automatically set the user for a new comment.
        """
        serializer.save(user=self.request.user)

    def destroy(self, request, *args, **kwargs):
        """
        Soft-delete a comment: mark as deleted and record who/when.
        """
        instance = self.get_object()
        instance.is_deleted = True
        instance.deleted_at = timezone.now()
        instance.deleted_by = request.user if request.user.is_authenticated else None
        instance.save(update_fields=['is_deleted', 'deleted_at', 'deleted_by'])
        return Response(status=status.HTTP_204_NO_CONTENT)
