# myapp/views/resource_views.py
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q, Avg, Count
from ..serializers import ResourceSerializer, ResourceReviewSerializer
from ..models import Resource, ResourceRecommendation, ResourceReview
from ..permissions import IsOwnerOrReadOnlyPublic

class ResourceViewSet(viewsets.ModelViewSet):
    serializer_class = ResourceSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnlyPublic]

    def get_queryset(self):
        user = self.request.user
        
        # Annotate the queryset with average_rating, rating_count, and recommendation_count
        queryset = Resource.objects.annotate(
            average_rating=Avg('ratings__rating'),
            rating_count=Count('ratings', distinct=True),
            recommendation_count=Count('recommendations', distinct=True),
        )
        
        if user.is_authenticated:
            # Users see their own resources + all public ones
            return queryset.filter(Q(user=user) | Q(public=True)).distinct()
        else:
            # Unauthenticated users see only public resources
            return queryset.filter(public=True)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'], url_path='recommend')
    def toggle_recommend(self, request, pk=None):
        """Toggle the current user's recommendation (star) on a resource."""
        resource = self.get_object()
        rec, created = ResourceRecommendation.objects.get_or_create(
            resource=resource, user=request.user,
        )
        if not created:
            rec.delete()
            recommended = False
        else:
            recommended = True

        count = resource.recommendations.count()
        return Response({
            'recommended': recommended,
            'recommendation_count': count,
        })

    @action(detail=True, methods=['get', 'post'], url_path='reviews')
    def reviews(self, request, pk=None):
        """List or create reviews for a resource."""
        resource = self.get_object()

        if request.method == 'GET':
            reviews = resource.reviews.all()
            serializer = ResourceReviewSerializer(reviews, many=True)
            return Response(serializer.data)

        serializer = ResourceReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user, resource=resource)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['delete'], url_path='reviews/(?P<review_id>[0-9]+)')
    def delete_review(self, request, pk=None, review_id=None):
        """Delete a review (only the author may delete)."""
        resource = self.get_object()
        try:
            review = resource.reviews.get(pk=review_id, user=request.user)
        except ResourceReview.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)