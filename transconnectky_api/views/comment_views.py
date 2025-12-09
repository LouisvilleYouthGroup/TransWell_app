# myapp/views/comment_views.py
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from django.utils import timezone

from ..serializers import CommentSerializer, CommentReportSerializer
from ..models import Comment, CommentReport
from ..permissions import IsOwnerOrModeratorOrReadOnlyPublic, IsModerator


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsOwnerOrModeratorOrReadOnlyPublic]

    def get_queryset(self):
        user = self.request.user
        base_qs = Comment.objects.filter(is_deleted=False)

        if user.is_authenticated:
            return base_qs.filter(
                Q(user=user) | Q(post__public=True) | Q(post__user=user)
            ).distinct()

        return base_qs.filter(post__public=True)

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
        Any authenticated user can report a comment.
        Body: { "reason": "<choice>", "note": "<optional>" }
        """
        instance = self.get_object()
        reason = request.data.get('reason', 'other')
        note = request.data.get('note', '')

        report, created = CommentReport.objects.get_or_create(
            comment=instance,
            reporter=request.user,
            defaults={'reason': reason, 'note': note}
        )
        if not created:
            changed = False
            if reason and reason != report.reason:
                report.reason = reason; changed = True
            if note and note != report.note:
                report.note = note; changed = True
            if changed:
                report.save(update_fields=['reason', 'note'])
            return Response({'status': 'already_reported'}, status=status.HTTP_200_OK)

        return Response({'status': 'reported'}, status=status.HTTP_201_CREATED)


class CommentReportViewSet(viewsets.ModelViewSet):
    """
    Moderator-only review of comment reports.
    GET /comment-reports/?status=open|resolved|dismissed
    PATCH /comment-reports/{id}/ { "status": "resolved"|"dismissed" }
    """
    serializer_class = CommentReportSerializer
    permission_classes = [IsModerator]
    http_method_names = ['get', 'patch', 'head', 'options']

    def get_queryset(self):
        qs = CommentReport.objects.select_related('comment', 'reporter').all()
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
