# myapp/views/comment_views.py
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from ..serializers import CommentSerializer
from ..models import Comment # Ensure Comment is imported
from ..permissions import IsOwnerOrReadOnlyPublic # Ensure this permission is correctly defined
from ..feed_service import generate_comment_feed_events

class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnlyPublic]

    def get_queryset(self):
        """
        Custom queryset to filter comments based on ownership and the parent post's public status.
        - Authenticated users see their own comments + comments on public posts.
        - Unauthenticated users see only comments on public posts.
        """
        user = self.request.user
        if user.is_authenticated:
            return Comment.objects.filter(Q(user=user) | Q(post__public=True)).select_related('user__time_wallet').distinct()
        else:
            return Comment.objects.filter(post__public=True).select_related('user__time_wallet')

    def perform_create(self, serializer):
        """
        Automatically set the user for a new comment and fan out feed events.
        """
        comment = serializer.save(user=self.request.user)
        generate_comment_feed_events(comment)
