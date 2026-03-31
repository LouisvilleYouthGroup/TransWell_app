# myapp/views/post_views.py
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from ..serializers import PostSerializer
from ..models import Post
from ..permissions import IsOwnerOrReadOnlyPublic
from ..feed_service import generate_post_feed_events

class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnlyPublic]

    def get_queryset(self):
        """
        Custom queryset to filter posts and prefetch related comments.
        - Authenticated users see their own posts + all public posts.
        - Unauthenticated users see only public posts.
        """
        user = self.request.user
        base_queryset = Post.objects.all()

        if user.is_authenticated:
            # Prefetch comments and the user for the comments
            queryset = base_queryset.filter(Q(user=user) | Q(public=True))
        else:
            queryset = base_queryset.filter(public=True)

        # Use prefetch_related for the many-to-one relationship (Post to Comment)
        # select_related on user__time_wallet avoids N+1 for timebank badge
        return queryset.select_related('user__time_wallet').prefetch_related('comments', 'comments__user__time_wallet').distinct()

    def perform_create(self, serializer):
        """
        Automatically set the user for a new resource and fan out feed events.
        """
        post = serializer.save(user=self.request.user)
        generate_post_feed_events(post)

class UserPostsViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """
        This view should return a list of all the posts
        for the currently authenticated user.
        """
        user = self.request.user
        return Post.objects.filter(user=user).select_related('user__time_wallet').prefetch_related('comments', 'comments__user__time_wallet')