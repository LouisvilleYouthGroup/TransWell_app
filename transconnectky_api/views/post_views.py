# myapp/views/post_views.py
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Prefetch
from django.utils import timezone

from ..serializers import PostSerializer, PostReportSerializer
from ..models import Post, Comment, PostReport
from ..permissions import IsOwnerOrModeratorOrReadOnlyPublic, IsModerator


class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer
    permission_classes = [IsOwnerOrModeratorOrReadOnlyPublic]

    def get_queryset(self):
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
        serializer.save(user=self.request.user)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.deleted_at = timezone.now()
        instance.deleted_by = request.user if request.user.is_authenticated else None
        instance.save(update_fields=['is_deleted', 'deleted_at', 'deleted_by'])
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['post'], url_path='report', permission_classes=[IsAuthenticated])
    def report(self, request, *args, **kwargs):
        """
        Any authenticated user can report a post.
        Body: { "reason": "<choice>", "note": "<optional>" }
        """
        instance = self.get_object()
        reason = request.data.get('reason', 'other')
        note = request.data.get('note', '')

        report, created = PostReport.objects.get_or_create(
            post=instance,
            reporter=request.user,
            defaults={'reason': reason, 'note': note}
        )
        if not created:
            # Optionally update reason/note if user reports again
            changed = False
            if reason and reason != report.reason:
                report.reason = reason; changed = True
            if note and note != report.note:
                report.note = note; changed = True
            if changed:
                report.save(update_fields=['reason', 'note'])
            return Response({'status': 'already_reported'}, status=status.HTTP_200_OK)

        return Response({'status': 'reported'}, status=status.HTTP_201_CREATED)


class PostReportViewSet(viewsets.ModelViewSet):
    """
    Moderator-only review of post reports.
    GET /post-reports/?status=open|resolved|dismissed
    PATCH /post-reports/{id}/ { "status": "resolved"|"dismissed" }
    """
    serializer_class = PostReportSerializer
    permission_classes = [IsModerator]
    http_method_names = ['get', 'patch', 'head', 'options']

    def get_queryset(self):
        qs = PostReport.objects.select_related('post', 'reporter').all()
        status_param = self.request.query_params.get('status', 'open')
        if status_param:
            qs = qs.filter(status=status_param)
        return qs

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        new_status = request.data.get('status')
        if new_status not in ('open', 'resolved', 'dismissed'):
            return Response({'detail': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)

        instance.status = new_status
        instance.handled_by = request.user
        instance.handled_at = timezone.now()
        instance.save(update_fields=['status', 'handled_by', 'handled_at'])

        serializer = self.get_serializer(instance)
        return Response(serializer.data, status=status.HTTP_200_OK)
