# myapp/views/post_views.py
from rest_framework import viewsets, status
from rest_framework.response import Response
from django.db.models import Q, Prefetch
from django.utils import timezone

from ..serializers import PostSerializer
from ..models import Post, Comment
from ..permissions import IsOwnerOrModeratorOrReadOnlyPublic


class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer
    permission_classes = [IsOwnerOrModeratorOrReadOnlyPublic]

    def get_queryset(self):
        """
        Custom queryset to filter posts and prefetch related comments.
        - Excludes soft-deleted posts/comments.
        - Authenticated users see their own posts + all public posts.
        - Unauthenticated users see only public posts.
        """
        user = self.request.user
        base_queryset = Post.objects.filter(is_deleted=False)

        if user.is_authenticated:
            queryset = base_queryset.filter(Q(user=user) | Q(public=True))
        else:
            queryset = base_queryset.filter(public=True)

        prefetch_comments = Prefetch(
            'comments',
            queryset=Comment.objects.filter(is_deleted=False)
        )
        return queryset.prefetch_related(prefetch_comments).distinct()

    def perform_create(self, serializer):
        """
        Automatically set the user for a new resource.
        """
        serializer.save(user=self.request.user)

    def destroy(self, request, *args, **kwargs):
        """
        Soft-delete a post: mark as deleted and record who/when.
        """
        instance = self.get_object()
        instance.is_deleted = True
        instance.deleted_at = timezone.now()
        instance.deleted_by = request.user if request.user.is_authenticated else None
        instance.save(update_fields=['is_deleted', 'deleted_at', 'deleted_by'])
        return Response(status=status.HTTP_204_NO_CONTENT)
