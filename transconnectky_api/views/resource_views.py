# myapp/views/resource_views.py
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q, Count, Avg
from ..serializers import ResourceSerializer, ResourceReviewSerializer
from ..models import Resource, ResourceRecommendation, ResourceReview, ResourceRating
from ..permissions import IsOwnerOrReadOnlyPublic

class ResourceViewSet(viewsets.ModelViewSet):
    serializer_class = ResourceSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnlyPublic]

    def get_queryset(self):
        user = self.request.user
        
        # Annotate the queryset with recommendation_count and average_rating
        queryset = Resource.objects.annotate(
            recommendation_count=Count('recommendations', distinct=True),
            avg_rating=Avg('ratings__rating'),
            rating_count=Count('ratings', distinct=True),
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

    @action(detail=True, methods=['post'], url_path='recommend',
            permission_classes=[IsAuthenticated])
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

    @action(detail=True, methods=['post'], url_path='rate',
            permission_classes=[IsAuthenticated])
    def rate(self, request, pk=None):
        """Rate a resource 1-5 stars. Sending the same rating again removes it."""
        resource = self.get_object()
        rating_value = request.data.get('rating')
        try:
            rating_value = int(rating_value)
        except (TypeError, ValueError):
            return Response({'detail': 'rating must be an integer 1-5.'},
                            status=status.HTTP_400_BAD_REQUEST)
        if rating_value < 1 or rating_value > 5:
            return Response({'detail': 'rating must be between 1 and 5.'},
                            status=status.HTTP_400_BAD_REQUEST)

        obj, created = ResourceRating.objects.get_or_create(
            resource=resource, user=request.user,
            defaults={'rating': rating_value},
        )
        if not created:
            if obj.rating == rating_value:
                obj.delete()
                user_rating = None
            else:
                obj.rating = rating_value
                obj.save()
                user_rating = rating_value
        else:
            user_rating = rating_value

        from django.db.models import Avg
        stats = resource.ratings.aggregate(avg=Avg('rating'), cnt=Count('id'))
        return Response({
            'user_rating': user_rating,
            'average_rating': round(stats['avg'], 1) if stats['avg'] else None,
            'rating_count': stats['cnt'],
        })

    @action(detail=True, methods=['get', 'post'], url_path='reviews',
            permission_classes=[IsAuthenticated])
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