# myapp/views/friend_views.py 
from django.utils import timezone
from django.db.models import Q
from rest_framework import generics, status
from rest_framework.views import APIView 
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from ..serializers import FriendSerializer, FriendshipSerializer
from ..models import Friendship

User = get_user_model()


class FriendListView(APIView):
    """Return the authenticated user's accepted friends."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        friends_from = User.objects.filter(
            friendship_requests_sent__to_user=user,
            friendship_requests_sent__status='accepted',
        )
        friends_to = User.objects.filter(
            friendship_requests_received__from_user=user,
            friendship_requests_received__status='accepted',
        )
        all_friends = (friends_from | friends_to).distinct()
        serializer = FriendSerializer(all_friends, many=True)
        return Response(serializer.data)


class UserSearchAPIView(generics.ListAPIView):
    """
    API endpoint to search for users who are NOT currently friends 
    with the authenticated user.
    """
    serializer_class = FriendSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        query = self.request.query_params.get('q', None)
        
        # 1. Get the IDs of users who are already friends or have a pending request
        # Relationships where the user is 'from_user'
        q_sent = Q(friendship_requests_sent__from_user=user)
        # Relationships where the user is 'to_user'
        q_received = Q(friendship_requests_received__to_user=user)
        
        # Users involved in any kind of relationship with the current user
        related_user_ids = Friendship.objects.filter(q_sent | q_received).values_list('from_user_id', 'to_user_id')
        
        # Flatten the list of related IDs and ensure the user's own ID is included
        # to prevent self-search
        excluded_ids = set([user.id] + [id for pair in related_user_ids for id in pair])
        
        queryset = User.objects.exclude(id__in=excluded_ids)
        
        if query:
            # Filter the remaining users by username or email (case-insensitive contains)
            queryset = queryset.filter(
                Q(username__icontains=query) | Q(email__icontains=query)
            )
            
        return queryset.order_by('username')

class FriendRequestAPIView(APIView):
    """
    Handles sending, listing, accepting, and declining friend requests.
    """
    permission_classes = [IsAuthenticated]

    # POST: Send a friend request
    def post(self, request, *args, **kwargs):
        from_user = request.user
        to_username = request.data.get('username')

        if not to_username:
            return Response({"username": "This field is required."}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            to_user = User.objects.get(username=to_username)
        except User.DoesNotExist:
            return Response({"username": "User not found."}, status=status.HTTP_404_NOT_FOUND)
        
        if from_user == to_user:
            return Response({"detail": "You cannot send a friend request to yourself."}, status=status.HTTP_400_BAD_REQUEST)

        # Check for existing request (in either direction)
        if Friendship.objects.filter(
            Q(from_user=from_user, to_user=to_user) | 
            Q(from_user=to_user, to_user=from_user)
        ).exists():
            return Response({"detail": "A friend request already exists or they are already friends."}, status=status.HTTP_400_BAD_REQUEST)

        # Create the request
        Friendship.objects.create(from_user=from_user, to_user=to_user, status='pending')
        return Response({"detail": f"Friend request sent to {to_username}."}, status=status.HTTP_201_CREATED)

    # GET: List pending friend requests
    def get(self, request, *args, **kwargs):
        # Requests *received* by the current user
        pending_requests = Friendship.objects.filter(
            to_user=request.user, 
            status='pending'
        ).select_related('from_user')

        serializer = FriendshipSerializer(pending_requests, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # PATCH: Accept a friend request
    def patch(self, request, *args, **kwargs):
        # Expect the ID of the requesting user (the one who sent the request)
        from_username = request.data.get('username')
        action = request.data.get('action') # Should be 'accept' or 'decline'

        if not from_username or action not in ['accept', 'decline']:
            return Response({"detail": "Missing 'username' or invalid 'action'."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            from_user = User.objects.get(username=from_username)
        except User.DoesNotExist:
            return Response({"username": "User not found."}, status=status.HTTP_404_NOT_FOUND)

        try:
            # Find the *pending* request sent FROM the other user TO the current user
            request_to_update = Friendship.objects.get(
                from_user=from_user, 
                to_user=request.user, 
                status='pending'
            )
        except Friendship.DoesNotExist:
            return Response({"detail": "Pending request from this user not found."}, status=status.HTTP_404_NOT_FOUND)
        
        if action == 'accept':
            request_to_update.status = 'accepted'
            request_to_update.accepted_at = timezone.now()
            request_to_update.save()
            return Response({"detail": f"Friend request from {from_username} accepted."}, status=status.HTTP_200_OK)
        
        elif action == 'decline':
            request_to_update.delete() # Deleting is simpler for a decline
            return Response({"detail": f"Friend request from {from_username} declined."}, status=status.HTTP_204_NO_CONTENT)