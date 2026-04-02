from rest_framework import viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db import models
from django.db.models import Q
from django.contrib.auth import get_user_model
from ..models import Message, Friendship
from ..serializers import MessageSerializer

class MessageViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet
):
    """
    A viewset for handling user messages.
    """
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """
        Filters messages to show only those sent to or by the current user.
        """
        user = self.request.user
        return Message.objects.filter(recipient=user) | Message.objects.filter(sender=user)

    def perform_create(self, serializer):
        """
        Sets the sender of a new message to the current user.
        Only allows messaging users with an accepted friendship.
        """
        recipient_id = self.request.data.get('recipient')
        if recipient_id and recipient_id != self.request.user.id:
            try:
                recipient = self.request.user.__class__.objects.get(id=recipient_id)

                # Check that an accepted friendship exists between the two users
                is_friend = Friendship.objects.filter(
                    Q(from_user=self.request.user, to_user=recipient, status='accepted') |
                    Q(from_user=recipient, to_user=self.request.user, status='accepted')
                ).exists()

                if not is_friend:
                    return Response(
                        {"detail": "You must be friends with this user to send messages. Send a friend request first."},
                        status=status.HTTP_403_FORBIDDEN
                    )

                serializer.save(sender=self.request.user, recipient=recipient)

                # Trigger WebSocket Notification
                channel_layer = get_channel_layer()
                async_to_sync(channel_layer.group_send)(
                    f"user_{recipient.id}", # Target the recipient's group
                    {
                        "type": "send_notification",
                        "content": {
                            "type": "new_message",
                            "message_id": message.id,
                            "sender_username": self.request.user.username,
                            "content": message.content[:50] # Snippet
                        }
                    }
                )
            except self.request.user.__class__.DoesNotExist:
                return Response(
                    {"recipient": "Recipient does not exist."},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            return Response(
                {"recipient": "Invalid recipient ID."},
                status=status.HTTP_400_BAD_REQUEST
            )

    def retrieve(self, request, *args, **kwargs):
        """
        Retrieves a message and marks it as read.
        """
        instance = self.get_object()
        if request.user == instance.recipient and not instance.is_read:
            instance.is_read = True
            instance.save()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'])
    def messages_between(self, request):
        """
        Returns all messages between the authenticated user and a specified user.
        - Requires a 'user_id' query parameter.
        """
        # Get the other user's ID from the query parameters
        other_user_id = request.query_params.get('user_id')
        if not other_user_id:
            return Response(
                {"detail": "A 'user_id' query parameter is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            other_user = self.request.user.__class__.objects.get(id=other_user_id)
        except self.request.user.__class__.DoesNotExist:
            return Response(
                {"detail": "User not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Ensure the authenticated user is either the sender or the recipient
        user = request.user
        queryset = Message.objects.filter(
            (models.Q(sender=user) & models.Q(recipient=other_user)) |
            (models.Q(sender=other_user) & models.Q(recipient=user))
        ).order_by('timestamp')

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'])
    def active_conversations(self, request):
        """
        Returns a list of users (username and id) the current user has active conversations with.
        """
        user = request.user

        User = get_user_model() 

        sent_to_users = Message.objects.filter(sender=user).values_list('recipient', flat=True)

        received_from_users = Message.objects.filter(recipient=user).values_list('sender', flat=True)

        all_conversation_user_ids = set(list(sent_to_users) + list(received_from_users))

        if user.id in all_conversation_user_ids:
            all_conversation_user_ids.remove(user.id)
        conversation_users = User.objects.filter(id__in=all_conversation_user_ids).values('id', 'username').order_by('username')

        return Response(list(conversation_users))