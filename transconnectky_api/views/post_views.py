# myapp/views/post_views.py
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from ..serializers import PostSerializer # Note the relative import
from ..models import Post # Note the relative import
from ..permissions import IsOwnerOrReadOnlyPublic # Note the relative import

class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnlyPublic]

    def get_queryset(self):
        """
        Custom queryset to filter post based on ownership and public status.
        - Authenticated users see their own post + all public post.
        - Unauthenticated users see only public post.
        """
        user = self.request.user
        if user.is_authenticated:
            return Post.objects.filter(Q(user=user) | Q(public=True)).distinct()
        else:
            return Post.objects.filter(public=True)

    def perform_create(self, serializer):
        """
        Automatically set the user for a new resource to the requesting user.
        """
        serializer.save(user=self.request.user)