# myapp/serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    Resource, Group, Post, Comment, Message, Friendship, Pin,
    ServiceListing, ServiceExchange, TimeWallet, TimeTransaction, Dispute,
    ChatSubscription, FeedEvent,
    Notification, UserNotification,
    ResourceRecommendation, ResourceReview,
    MeadowFlower, MeadowFlowerComment,
    CalendarEvent, EventFavorite,
)
User = get_user_model()

class UserRegisterSerializer(serializers.ModelSerializer):
    
    password = serializers.CharField(write_only=True, required=True)
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = (
            'username', 
            'email',
            'password', 
            'password2',
            'city',
            'status_message',
            'flair'
            )
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return data

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            city=validated_data['city'],
            status_message=validated_data['status_message'],
            flair=validated_data['flair']
        )
        return user

class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'username', 
            'email', 
            'city',
            'status_message',
            'flair',
            'profile_pic',
            )
        read_only_fields = ('username',) # Optional: make username read-only after creation

    def __init__(self, *args, **kwargs):
        # Call the super constructor
        super().__init__(*args, **kwargs)
        # Make all fields optional for partial updates
        for field_name, field in self.fields.items():
            field.required = False

    def validate_email(self, value):
        # Optional: Add validation to ensure email is unique if it's being updated
        # This will prevent users from setting an email that already exists for another user.
        if self.instance and self.instance.email == value:
            return value # Email not changed, no need to validate uniqueness against itself

        if User.objects.filter(email=value).exclude(id=self.instance.id if self.instance else None).exists():
            raise serializers.ValidationError("This email is already in use by another account.")
        return value

    def update(self, instance, validated_data):
        # The default ModelSerializer update method handles updating fields
        # that are present in validated_data. No need for manual field updates.
        return super().update(instance, validated_data)

class UserSerializer(serializers.ModelSerializer):
    # Add a field to hold the list of friends
    friends = serializers.SerializerMethodField()
    timebank_balance = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'city', 'status_message', 'flair', 'profile_pic', 'friends', 'timebank_balance')
        # Add 'friends' to the fields tuple

    def get_friends(self, obj):
        """
        Returns a list of users who have an 'accepted' friendship with the current user.
        """
        # Get users where 'obj' is the 'from_user' and status is 'accepted'
        friends_from = User.objects.filter(
            friendship_requests_sent__to_user=obj, 
            friendship_requests_sent__status='accepted'
        )
        # Get users where 'obj' is the 'to_user' and status is 'accepted'
        friends_to = User.objects.filter(
            friendship_requests_received__from_user=obj, 
            friendship_requests_received__status='accepted'
        )
        
        # Combine and remove duplicates (though unique_together should prevent most)
        all_friends = (friends_from | friends_to).distinct()
        
        # Serialize the combined list
        return FriendSerializer(all_friends, many=True).data

    def get_timebank_balance(self, obj):
        """Return the user's timebank wallet balance in minutes."""
        wallet = getattr(obj, 'time_wallet', None)
        if wallet is None:
            try:
                wallet = obj.time_wallet
            except TimeWallet.DoesNotExist:
                return 0
        return wallet.balance_minutes

class ResourceReviewSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    user_id = serializers.ReadOnlyField(source='user.id')

    class Meta:
        model = ResourceReview
        fields = ('id', 'resource', 'user', 'user_id', 'title', 'body', 'created_at', 'updated_at')
        read_only_fields = ('user', 'resource', 'created_at', 'updated_at')


class ResourceSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    
    # New fields
    tags = serializers.SerializerMethodField()
    recommendation_count = serializers.IntegerField(read_only=True)
    is_recommended = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()
    rating_count = serializers.IntegerField(read_only=True, default=0)
    user_rating = serializers.SerializerMethodField()
    reviews = ResourceReviewSerializer(many=True, read_only=True)

    class Meta:
        model = Resource
        fields = (
            'id', 'user', 'name', 'type', 'url', 'pub_date', 'public',
            'description', 'provider', 'tags',
            'recommendation_count', 'is_recommended',
            'average_rating', 'rating_count', 'user_rating',
            'reviews',
        )
        read_only_fields = ('user', 'pub_date',
                            'recommendation_count', 'is_recommended',
                            'average_rating', 'rating_count', 'user_rating')

    def get_tags(self, obj):
        # Returns a list of tag names
        return [tag.name for tag in obj.tags.all()]

    def get_is_recommended(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.recommendations.filter(user=request.user).exists()
        return False

    def get_average_rating(self, obj):
        avg = getattr(obj, 'avg_rating', None)
        if avg is not None:
            return round(avg, 1)
        return None

    def get_user_rating(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            try:
                return obj.ratings.get(user=request.user).rating
            except obj.ratings.model.DoesNotExist:
                pass
        return None


class CommentSerializer(serializers.ModelSerializer):
    # Display username instead of user ID for the 'user' field
    user = serializers.ReadOnlyField(source='user.username')
    user_id = serializers.ReadOnlyField(source='user.id')
    post_name = serializers.CharField(source='post.title', read_only=True)
    user_timebank_balance = serializers.SerializerMethodField()

    # Option 2: Allow setting comment by ID (writable)
    # This is often what you need for POST/PUT requests where you provide the comment's ID.
    post = serializers.PrimaryKeyRelatedField(queryset=Post.objects.all())

    class Meta:
        model = Comment
        fields = ('id', 'user', 'user_id', 'post', 'post_name', 'content', 'pub_date', 'user_timebank_balance')
        # 'user' and 'pub_date' are set automatically by the view/model
        # 'post_name' is read-only because it's a derived field
        read_only_fields = ('user', 'pub_date' )

    def get_user_timebank_balance(self, obj):
        """Return the commenter's timebank balance."""
        try:
            return obj.user.time_wallet.balance_minutes
        except TimeWallet.DoesNotExist:
            return 0

    def create(self, validated_data):
        # The 'user' field is automatically set to the requesting user in the view,
        # so we don't need to handle it here unless you want more complex logic.
        # Ensure that the 'comment' object is correctly passed if using PrimaryKeyRelatedField
        return Comment.objects.create(**validated_data)
        
class PostSerializer(serializers.ModelSerializer):
    # Display username instead of user ID for the 'user' field
    user = serializers.ReadOnlyField(source='user.username')
    user_id = serializers.ReadOnlyField(source='user.id')
    user_timebank_balance = serializers.SerializerMethodField()

    # Option 1: Display group name (read-only)
    # This is suitable if you want to display the group name in GET requests,
    # but for POST/PUT, you'll need to send the group ID.
    group_name = serializers.CharField(source='group.name', read_only=True)

    # Option 2: Allow setting group by ID (writable)
    # This is often what you need for POST/PUT requests where you provide the group's ID.
    group = serializers.PrimaryKeyRelatedField(queryset=Group.objects.all())
    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        model = Post
        fields = ('id', 'user', 'user_id', 'user_timebank_balance', 'group', 'group_name', 'title', 'body', 'emoji', 'feeling', 'pub_date', 'public', 'comments')
        # 'user' and 'pub_date' are set automatically by the view/model
        # 'group_name' is read-only because it's a derived field
        read_only_fields = ('user', 'pub_date', 'group_name')

    def get_user_timebank_balance(self, obj):
        """Return the post author's timebank balance."""
        try:
            return obj.user.time_wallet.balance_minutes
        except TimeWallet.DoesNotExist:
            return 0

    def create(self, validated_data):
        # The 'user' field is automatically set to the requesting user in the view,
        # so we don't need to handle it here unless you want more complex logic.
        # Ensure that the 'group' object is correctly passed if using PrimaryKeyRelatedField
        return Post.objects.create(**validated_data)

class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ['id', 'name', 'description', 'avatarUrl']

class MessageSerializer(serializers.ModelSerializer):
    """
    Serializer for the Message model.
    """
    # Use a nested serializer to represent the sender and recipient
    sender = serializers.SerializerMethodField()
    recipient = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = ['id', 'sender', 'recipient', 'content', 'timestamp', 'is_read']
        read_only_fields = ['id', 'sender', 'timestamp', 'is_read']

    def get_sender(self, obj):
        return {
            'id': obj.sender.id,
            'username': obj.sender.username
        }

    def get_recipient(self, obj):
        return {
            'id': obj.recipient.id,
            'username': obj.recipient.username
        }

class BasicUserSerializer(serializers.ModelSerializer):
    """
    A basic serializer for listing users without the 'friends' relation lookup, 
    improving performance for the all-user list view.
    """
    timebank_balance = serializers.SerializerMethodField()

    class Meta:
        model = User
        # Exclude 'friends' and potentially other sensitive/large fields
        fields = ('id', 'username', 'city', 'status_message', 'flair', 'profile_pic', 'timebank_balance')

    def get_timebank_balance(self, obj):
        """Return the user's timebank wallet balance in minutes."""
        wallet = getattr(obj, 'time_wallet', None)
        if wallet is None:
            try:
                wallet = obj.time_wallet
            except TimeWallet.DoesNotExist:
                return 0
        return wallet.balance_minutes

class FriendSerializer(serializers.ModelSerializer):
    """
    Minimal serializer for a user's friend list.
    """
    class Meta:
        model = User
        fields = ('id', 'username', 'city', 'status_message', 'flair', 'profile_pic')

class FriendshipSerializer(serializers.ModelSerializer):
    # Only need to expose 'to_user' ID when creating a request
    # 'from_user' is derived from the request's authenticated user
    to_username = serializers.CharField(source='to_user.username', read_only=True)
    to_user_pic = serializers.CharField(source='to_user.profile_pic', read_only=True)
    from_username = serializers.CharField(source='from_user.username', read_only=True)
    from_user_pic = serializers.CharField(source='from_user.profile_pic', read_only=True)

    class Meta:
        model = Friendship
        fields = ('id', 'from_user', 'to_user', 'from_username', 'from_user_pic', 'to_username', 'to_user_pic', 'status', 'created_at')
        read_only_fields = ('from_user', 'status')

class PinSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Pin
        fields = ('id', 'user', 'title', 'descriptionMd', 'status', 'password', 'lat', 'lng', 'createdAt', 'updatedAt', 'public')
        read_only_fields = ('user', 'createdAt', 'updatedAt')


# ---------------------------------------------------------------------------
# Time Bank + Marketplace Serializers
# ---------------------------------------------------------------------------

class ServiceListingSerializer(serializers.ModelSerializer):
    creator_username = serializers.ReadOnlyField(source='creator.username')
    creator_profile_pic = serializers.ImageField(source='creator.profile_pic', read_only=True)
    creator_timebank_balance = serializers.SerializerMethodField()

    class Meta:
        model = ServiceListing
        fields = (
            'id', 'creator', 'creator_username', 'creator_profile_pic',
            'creator_timebank_balance', 'type', 'title',
            'description', 'category', 'estimated_minutes', 'rate_mode',
            'status', 'created_at', 'updated_at',
        )
        read_only_fields = ('creator', 'status', 'created_at', 'updated_at')

    def get_creator_timebank_balance(self, obj):
        """Return the listing creator's timebank balance."""
        try:
            return obj.creator.time_wallet.balance_minutes
        except TimeWallet.DoesNotExist:
            return 0


class ServiceExchangeSerializer(serializers.ModelSerializer):
    provider_username = serializers.ReadOnlyField(source='provider.username')
    receiver_username = serializers.ReadOnlyField(source='receiver.username')
    listing_title = serializers.ReadOnlyField(source='listing.title')

    class Meta:
        model = ServiceExchange
        fields = (
            'id', 'listing', 'listing_title',
            'provider', 'provider_username',
            'receiver', 'receiver_username',
            'agreed_minutes', 'actual_minutes',
            'started_at', 'ended_at',
            'completion_state', 'created_at', 'updated_at',
        )
        read_only_fields = (
            'provider', 'receiver', 'listing',
            'started_at', 'ended_at',
            'completion_state', 'created_at', 'updated_at',
        )


class TimeWalletSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = TimeWallet
        fields = (
            'id', 'username', 'balance_minutes', 'pending_minutes',
            'lifetime_earned_minutes', 'lifetime_spent_minutes',
            'updated_at',
        )
        read_only_fields = fields


class TimeTransactionSerializer(serializers.ModelSerializer):
    wallet_username = serializers.ReadOnlyField(source='wallet.user.username')
    created_by_username = serializers.ReadOnlyField(source='created_by.username')

    class Meta:
        model = TimeTransaction
        fields = (
            'id', 'exchange', 'wallet', 'wallet_username',
            'direction', 'minutes', 'status', 'reason', 'note',
            'created_by', 'created_by_username', 'created_at',
        )
        read_only_fields = fields


class DisputeSerializer(serializers.ModelSerializer):
    raised_by_username = serializers.ReadOnlyField(source='raised_by.username')
    resolved_by_username = serializers.ReadOnlyField(source='resolved_by.username')

    class Meta:
        model = Dispute
        fields = (
            'id', 'exchange', 'raised_by', 'raised_by_username',
            'reason_code', 'notes', 'status',
            'resolution_note', 'resolved_by', 'resolved_by_username',
            'created_at', 'updated_at',
        )
        read_only_fields = (
            'raised_by', 'status', 'resolution_note',
            'resolved_by', 'created_at', 'updated_at',
        )


class DisputeResolveSerializer(serializers.Serializer):
    """Used by admins to resolve a dispute."""
    status = serializers.ChoiceField(choices=['resolved', 'rejected'])
    resolution_note = serializers.CharField(required=False, allow_blank=True, default='')
    adjust_minutes = serializers.IntegerField(
        required=False, default=0,
        help_text="Positive = credit provider / debit receiver; negative = reverse.",
    )


class AdminAdjustSerializer(serializers.Serializer):
    """Admin manual wallet adjustment."""
    user_id = serializers.IntegerField()
    minutes = serializers.IntegerField()
    direction = serializers.ChoiceField(choices=['credit', 'debit'])
    reason = serializers.CharField(max_length=255)


class TransferSerializer(serializers.Serializer):
    """Peer-to-peer time gift."""
    recipient_id = serializers.IntegerField()
    minutes = serializers.IntegerField(min_value=1)


# ---------------------------------------------------------------------------
# Chat Subscription + Feed Serializers
# ---------------------------------------------------------------------------

class ChatSubscriptionSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username')
    group_name = serializers.ReadOnlyField(source='group.name')
    group_avatar = serializers.ReadOnlyField(source='group.avatarUrl')

    class Meta:
        model = ChatSubscription
        fields = (
            'id', 'user', 'username',
            'group', 'group_name', 'group_avatar',
            'muted', 'created_at',
        )
        read_only_fields = ('user', 'created_at')


class FeedEventSerializer(serializers.ModelSerializer):
    # Actor info
    actor_username = serializers.ReadOnlyField(source='actor.username')
    actor_profile_pic = serializers.ImageField(source='actor.profile_pic', read_only=True)

    # Group summary
    group_name = serializers.ReadOnlyField(source='group.name')

    # Post summary
    post_title = serializers.ReadOnlyField(source='post.title')
    post_body = serializers.ReadOnlyField(source='post.body')
    post_author = serializers.ReadOnlyField(source='post.user.username')

    # Comment summary (nullable)
    comment_content = serializers.ReadOnlyField(source='comment.content')
    comment_author = serializers.SerializerMethodField()

    class Meta:
        model = FeedEvent
        fields = (
            'id', 'type', 'activity_timestamp', 'is_read', 'created_at',
            # group
            'group', 'group_name',
            # post
            'post', 'post_title', 'post_body', 'post_author',
            # comment
            'comment', 'comment_content', 'comment_author',
            # actor
            'actor', 'actor_username', 'actor_profile_pic',
        )
        read_only_fields = fields

    def get_comment_author(self, obj):
        if obj.comment:
            return obj.comment.user.username
        return None


# ---------------------------------------------------------------------------
# Notification Serializers
# ---------------------------------------------------------------------------

class NotificationCreateSerializer(serializers.ModelSerializer):
    """Used by admins to compose and send a notification."""
    recipient_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        help_text="Required when audience is 'custom'. List of user IDs to notify.",
    )
    recipient_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Notification
        fields = (
            'id', 'title', 'body', 'audience', 'priority',
            'recipient_ids', 'recipient_count', 'created_at',
        )
        read_only_fields = ('id', 'created_at')

    def get_recipient_count(self, obj):
        return obj.deliveries.count()

    def validate(self, data):
        audience = data.get('audience', 'all')
        recipient_ids = data.get('recipient_ids', [])
        if audience == 'custom' and not recipient_ids:
            raise serializers.ValidationError({
                'recipient_ids': 'You must provide recipient IDs when audience is "custom".'
            })
        return data


class NotificationDetailSerializer(serializers.ModelSerializer):
    """Read-only detail view for admins reviewing sent notifications."""
    sender_username = serializers.ReadOnlyField(source='sender.username')
    recipient_count = serializers.SerializerMethodField()
    read_count = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = (
            'id', 'title', 'body', 'audience', 'priority',
            'sender', 'sender_username',
            'recipient_count', 'read_count', 'created_at',
        )
        read_only_fields = fields

    def get_recipient_count(self, obj):
        return obj.deliveries.count()

    def get_read_count(self, obj):
        return obj.deliveries.filter(is_read=True).count()


class UserNotificationSerializer(serializers.ModelSerializer):
    """Notification as seen by a regular user."""
    title = serializers.ReadOnlyField(source='notification.title')
    body = serializers.ReadOnlyField(source='notification.body')
    priority = serializers.ReadOnlyField(source='notification.priority')
    sender_username = serializers.SerializerMethodField()

    class Meta:
        model = UserNotification
        fields = (
            'id', 'title', 'body', 'priority',
            'sender_username', 'is_read', 'read_at', 'delivered_at',
        )
        read_only_fields = (
            'id', 'title', 'body', 'priority',
            'sender_username', 'read_at', 'delivered_at',
        )

    def get_sender_username(self, obj):
        sender = obj.notification.sender
        return sender.username if sender else None


class AudiencePreviewSerializer(serializers.Serializer):
    """Preview how many users match a given audience filter."""
    audience = serializers.ChoiceField(choices=Notification.AUDIENCE_CHOICES)
    recipient_ids = serializers.ListField(
        child=serializers.IntegerField(), required=False, default=[],
    )
    count = serializers.IntegerField(read_only=True)
    users = serializers.ListField(read_only=True)


# ---------------------------------------------------------------------------
# Meadow Flower Serializers
# ---------------------------------------------------------------------------

class MeadowFlowerCommentSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username')
    user_id = serializers.ReadOnlyField(source='user.id')
    profile_pic = serializers.ImageField(source='user.profile_pic', read_only=True)

    class Meta:
        model = MeadowFlowerComment
        fields = ('id', 'flower', 'user_id', 'username', 'profile_pic', 'content', 'created_at')
        read_only_fields = ('user', 'created_at')


class MeadowFlowerSerializer(serializers.ModelSerializer):
    creator_username = serializers.ReadOnlyField(source='creator.username')
    creator_id = serializers.ReadOnlyField(source='creator.id')
    creator_profile_pic = serializers.ImageField(source='creator.profile_pic', read_only=True)
    comments = MeadowFlowerCommentSerializer(many=True, read_only=True)
    comment_count = serializers.SerializerMethodField()
    viewers = serializers.SerializerMethodField()

    class Meta:
        model = MeadowFlower
        fields = (
            'id', 'title', 'flower_type', 'creator_id', 'creator_username',
            'creator_profile_pic', 'is_permanent',
            'position_x', 'position_y',
            'created_at', 'last_activity_at',
            'comments', 'comment_count', 'viewers',
        )
        read_only_fields = ('creator', 'is_permanent', 'last_activity_at', 'created_at')

    def get_comment_count(self, obj):
        return obj.comments.count()

    def get_viewers(self, obj):
        """Return list of users currently viewing this flower (from context)."""
        viewer_data = self.context.get('flower_viewers', {})
        return viewer_data.get(obj.id, [])


# ---------------------------------------------------------------------------
# Calendar Event Serializers
# ---------------------------------------------------------------------------

class CalendarEventSerializer(serializers.ModelSerializer):
    creator_username = serializers.ReadOnlyField(source='creator.username')
    creator_profile_pic = serializers.ImageField(source='creator.profile_pic', read_only=True)
    favorite_count = serializers.SerializerMethodField()
    is_favorited = serializers.SerializerMethodField()

    class Meta:
        model = CalendarEvent
        fields = (
            'id', 'creator', 'creator_username', 'creator_profile_pic',
            'title', 'description', 'location',
            'start_time', 'end_time', 'all_day', 'color', 'public',
            'favorite_count', 'is_favorited',
            'created_at', 'updated_at',
        )
        read_only_fields = ('creator', 'created_at', 'updated_at')

    def get_favorite_count(self, obj):
        return obj.favorites.count()

    def get_is_favorited(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.favorites.filter(user=request.user).exists()
        return False