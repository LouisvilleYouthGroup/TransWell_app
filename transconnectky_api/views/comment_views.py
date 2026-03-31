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
        Custom queryset to filter comments based on ownership and public status.
        - Authenticated users see their own comments + all public comments.
        - Unauthenticated users see only public comments.
        Note: This assumes the Comment model has a 'public' field.
        If comment visibility is tied to the parent Post's public status,
        this logic would need to be adjusted to filter through the Post.
        """
        user = self.request.user
        if user.is_authenticated:
            # Filter for comments owned by the user OR comments that are public
            return Comment.objects.filter(Q(user=user) | Q(public=True)).select_related('user__time_wallet').distinct()
        else:
            # For unauthenticated users, only show public comments
            return Comment.objects.filter(public=True).select_related('user__time_wallet')

    def perform_create(self, serializer):
        """
        Automatically set the user for a new comment and fan out feed events.
        """
        comment = serializer.save(user=self.request.user)
        generate_comment_feed_events(comment)
