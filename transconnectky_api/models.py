from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models import Avg, Count
from taggit.managers import TaggableManager
from django.conf import settings

class CustomUser(AbstractUser):
    # Define the choices for the user type
    USER_TYPE_CHOICES = (
        ("user", "User"),
        ("org", "Organization"),
        ("admin", "Admin"),
    )

    # Add your custom fields here
    city = models.CharField(max_length=200)
    status_message = models.CharField(max_length=128, blank=True, null=True)
    flair = models.CharField(max_length=200, blank=True, null=True)
    profile_pic = models.ImageField(upload_to='post_images/', blank=True, null=True)
    
    # Add the user_type field
    user_type = models.CharField(
        max_length=20, 
        choices=USER_TYPE_CHOICES, 
        default="user",
        help_text="The type of user (e.g., 'user', 'org', 'admin')"
    )

    def __str__(self):
        return self.username
    
class Resource(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='resources')
    name = models.CharField(max_length=200)
    type = models.CharField(max_length=200)
    url = models.CharField(max_length=200)
    pub_date = models.DateTimeField("date published", auto_now_add=True)
    public = models.BooleanField(default=False)
    
    # New Fields
    description = models.TextField(blank=True)
    provider = models.CharField(max_length=200, blank=True)
    tags = TaggableManager() # For filtering
    
    def __str__(self):
        return f"{self.name} ({self.user.username})"

    class Meta:
        ordering = ['-pub_date']

class ResourceRating(models.Model):
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)]) # 1-5 star rating
    
    class Meta:
        unique_together = ('resource', 'user') # One rating per user per resource


class ResourceRecommendation(models.Model):
    """A user 'stars' / recommends a resource."""
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='recommendations')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='resource_recommendations')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('resource', 'user')

    def __str__(self):
        return f"{self.user.username} recommends {self.resource.name}"


class ResourceReview(models.Model):
    """A user review / post about a resource."""
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='resource_reviews')
    title = models.CharField(max_length=200)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Review by {self.user.username} on {self.resource.name}"


class Group(models.Model):
    name = models.CharField(max_length=200, blank=True, null=True)
    description = models.CharField(max_length=200, blank=True, null=True)
    avatarUrl = models.CharField(max_length=200, blank=True, null=True)
    def __str__(self):
        return self.name

class Post(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    body = models.CharField(max_length=500)
    emoji  = models.CharField(max_length=10, blank=True, null=True) 
    # image = models.ImageField()
    feeling  = models.CharField(max_length=128)
    pub_date = models.DateTimeField("date published", auto_now_add=True) # auto_now_add for creation time
    public = models.BooleanField(default=False) # Default to false for privacy
    
    def __str__(self):
        return f"{self.title} ({self.user.username})"

    class Meta:
        ordering = ['-pub_date'] # Order by most recent first

class FeaturedPost(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    content = models.CharField(max_length=500, blank=True, null=True) 
    pub_date = models.DateTimeField("date published", auto_now_add=True)
    def __str__(self):
        return f"{self.content} ({self.user.username})"

class Reaction(models.Model):
    type = models.CharField(max_length=32)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)

class Message(models.Model):
    """
    Represents a message sent between two users.
    """
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        help_text="The user who sent the message."
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='received_messages',
        help_text="The user who received the message."
    )
    content = models.TextField(
        help_text="The content of the message."
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        help_text="The date and time the message was sent."
    )
    is_read = models.BooleanField(
        default=False,
        help_text="Indicates whether the recipient has read the message."
    )

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Message from {self.sender.username} to {self.recipient.username}"

class Friendship(models.Model):
    # The user who initiates the friend request
    from_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='friendship_requests_sent',
        on_delete=models.CASCADE
    )
    # The user who is invited to be a friend
    to_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='friendship_requests_received',
        on_delete=models.CASCADE
    )
    # Status: 'pending' (waiting for acceptance), 'accepted' (they are friends)
    status = models.CharField(
        max_length=10, 
        choices=[('pending', 'Pending'), ('accepted', 'Accepted')], 
        default='pending'
    )
    # Timestamp for when the request was made
    created_at = models.DateTimeField(auto_now_add=True)
    # Timestamp for when the request was accepted
    accepted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        # Ensures that a unique relationship exists between two users
        unique_together = ('from_user', 'to_user')
        # Add an index on status for faster lookups
        indexes = [
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.from_user.username} to {self.to_user.username} - {self.status}"

class Pin(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='pins')
    title = models.CharField(max_length=200)
    descriptionMd = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=50) # e.g., 'active', 'hidden'
    password = models.CharField(max_length=128) # In a real app, this would be hashed
    lat = models.FloatField(null=True, blank=True)
    lng = models.FloatField(null=True, blank=True)
    createdAt = models.DateTimeField(auto_now_add=True)
    updatedAt = models.DateTimeField(auto_now=True)
    public = models.BooleanField(default=False) # To control visibility similar to posts and resources

    def __str__(self):
        return f"{self.title} by {self.user.username}"

    class Meta:
        ordering = ['-createdAt']


# ---------------------------------------------------------------------------
# Time Bank + Marketplace Models
# ---------------------------------------------------------------------------

class ServiceListing(models.Model):
    """Marketplace listing: an offer or request for service exchange."""
    TYPE_CHOICES = [
        ('offer', 'Offer'),
        ('request', 'Request'),
    ]
    RATE_MODE_CHOICES = [
        ('fixed', 'Fixed'),
        ('hourly', 'Hourly'),
    ]
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('matched', 'Matched'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='service_listings',
    )
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100, blank=True)
    estimated_minutes = models.PositiveIntegerField(
        help_text="Estimated duration in minutes."
    )
    rate_mode = models.CharField(
        max_length=10,
        choices=RATE_MODE_CHOICES,
        default='fixed',
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_type_display()}: {self.title} ({self.creator.username})"


class ServiceExchange(models.Model):
    """A matched exchange between provider and receiver."""
    COMPLETION_STATE_CHOICES = [
        ('pending_confirmation', 'Pending Confirmation'),
        ('provider_confirmed', 'Provider Confirmed'),
        ('receiver_confirmed', 'Receiver Confirmed'),
        ('approved', 'Approved'),
        ('disputed', 'Disputed'),
    ]

    listing = models.ForeignKey(
        ServiceListing,
        on_delete=models.CASCADE,
        related_name='exchanges',
    )
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='exchanges_as_provider',
    )
    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='exchanges_as_receiver',
    )
    agreed_minutes = models.PositiveIntegerField()
    actual_minutes = models.PositiveIntegerField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    completion_state = models.CharField(
        max_length=25,
        choices=COMPLETION_STATE_CHOICES,
        default='pending_confirmation',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return (
            f"Exchange #{self.pk}: {self.provider.username} → "
            f"{self.receiver.username} ({self.listing.title})"
        )


class TimeWallet(models.Model):
    """Per-user time-credit wallet."""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='time_wallet',
    )
    balance_minutes = models.IntegerField(default=0)
    pending_minutes = models.IntegerField(default=0)
    lifetime_earned_minutes = models.PositiveIntegerField(default=0)
    lifetime_spent_minutes = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Wallet({self.user.username}): {self.balance_minutes} min"


class TimeTransaction(models.Model):
    """Double-entry ledger row for time credits."""
    DIRECTION_CHOICES = [
        ('credit', 'Credit'),
        ('debit', 'Debit'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('posted', 'Posted'),
        ('reversed', 'Reversed'),
    ]
    REASON_CHOICES = [
        ('service_completion', 'Service Completion'),
        ('adjustment', 'Adjustment'),
        ('dispute_resolution', 'Dispute Resolution'),
        ('bonus', 'Bonus'),
        ('transfer', 'Transfer'),
    ]

    exchange = models.ForeignKey(
        ServiceExchange,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transactions',
    )
    wallet = models.ForeignKey(
        TimeWallet,
        on_delete=models.CASCADE,
        related_name='transactions',
    )
    direction = models.CharField(max_length=6, choices=DIRECTION_CHOICES)
    minutes = models.PositiveIntegerField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    reason = models.CharField(max_length=25, choices=REASON_CHOICES, default='service_completion')
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='time_transactions_created',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return (
            f"{self.get_direction_display()} {self.minutes}min → "
            f"{self.wallet.user.username} ({self.get_status_display()})"
        )


class Dispute(models.Model):
    """Dispute raised on a service exchange."""
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('under_review', 'Under Review'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    ]
    REASON_CHOICES = [
        ('incomplete_service', 'Incomplete Service'),
        ('no_show', 'No Show'),
        ('time_disagreement', 'Time Disagreement'),
        ('quality', 'Quality Issue'),
        ('other', 'Other'),
    ]

    exchange = models.ForeignKey(
        ServiceExchange,
        on_delete=models.CASCADE,
        related_name='disputes',
    )
    raised_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='disputes_raised',
    )
    reason_code = models.CharField(max_length=25, choices=REASON_CHOICES)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='open')
    resolution_note = models.TextField(blank=True)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='disputes_resolved',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Dispute #{self.pk} on Exchange #{self.exchange_id} ({self.get_status_display()})"


# ---------------------------------------------------------------------------
# Chat Subscription + Feed Event Models
# ---------------------------------------------------------------------------

class ChatSubscription(models.Model):
    """Tracks a user's subscription to a Group (chat) for home-feed propagation."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='chat_subscriptions',
    )
    group = models.ForeignKey(
        'Group',
        on_delete=models.CASCADE,
        related_name='subscriptions',
    )
    muted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'group')
        indexes = [
            models.Index(fields=['user', 'group']),
        ]

    def __str__(self):
        return f"{self.user.username} → {self.group.name}"


class FeedEvent(models.Model):
    """Denormalized feed item generated when subscribed-chat activity occurs."""
    EVENT_TYPE_CHOICES = [
        ('chat_post_created', 'Chat Post Created'),
        ('chat_post_commented', 'Chat Post Commented'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='feed_events',
        help_text="The user whose feed this event belongs to.",
    )
    type = models.CharField(max_length=25, choices=EVENT_TYPE_CHOICES)
    group = models.ForeignKey(
        'Group',
        on_delete=models.CASCADE,
        related_name='feed_events',
    )
    post = models.ForeignKey(
        'Post',
        on_delete=models.CASCADE,
        related_name='feed_events',
    )
    comment = models.ForeignKey(
        'Comment',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='feed_events',
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='feed_events_caused',
        help_text="The user who performed the action.",
    )
    activity_timestamp = models.DateTimeField(
        help_text="Timestamp of the underlying action (post/comment creation).",
    )
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-activity_timestamp', '-id']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['user', 'type', 'post', 'comment']),
        ]
        # Idempotency: prevent duplicate events for the same action
        unique_together = ('user', 'type', 'post', 'comment')

    def __str__(self):
        return f"FeedEvent({self.get_type_display()}) for {self.user.username}"


# ---------------------------------------------------------------------------
# Admin Notifications
# ---------------------------------------------------------------------------

class Notification(models.Model):
    """A notification composed by an admin and sent to targeted users."""
    AUDIENCE_CHOICES = [
        ('all', 'All Users'),
        ('user', 'Regular Users'),
        ('org', 'Organizations'),
        ('admin', 'Admins'),
        ('custom', 'Custom List'),
    ]
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
    ]

    title = models.CharField(max_length=200)
    body = models.TextField()
    audience = models.CharField(max_length=10, choices=AUDIENCE_CHOICES, default='all')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='normal')
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='sent_notifications',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification: {self.title} ({self.get_audience_display()})"


class UserNotification(models.Model):
    """Per-user delivery record for a notification."""
    notification = models.ForeignKey(
        Notification,
        on_delete=models.CASCADE,
        related_name='deliveries',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-delivered_at']
        unique_together = ('notification', 'user')
        indexes = [
            models.Index(fields=['user', '-delivered_at']),
            models.Index(fields=['user', 'is_read']),
        ]

    def __str__(self):
        return f"{self.notification.title} → {self.user.username}"


# ---------------------------------------------------------------------------
# Meadow Flower (Temporary Live-Chat Topics)
# ---------------------------------------------------------------------------

class MeadowFlower(models.Model):
    """
    A temporary conversation topic ("flower") in The Meadow.
    Comments auto-delete after 24 hours of inactivity.
    The permanent "Say Hi" flower is always present.
    """
    FLOWER_CHOICES = [
        ('say_hi', 'Say Hi'),         # permanent, default flower
        ('daisy', 'Daisy'),
        ('sunflower', 'Sunflower'),
        ('tulip', 'Tulip'),
        ('rose', 'Rose'),
        ('lavender', 'Lavender'),
        ('lily', 'Lily'),
    ]

    title = models.CharField(max_length=200)
    flower_type = models.CharField(max_length=20, choices=FLOWER_CHOICES, default='daisy')
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='meadow_flowers',
    )
    is_permanent = models.BooleanField(
        default=False,
        help_text="Permanent flowers (e.g. 'Say Hi') are never auto-deleted.",
    )
    # Position in the meadow (percentage 0-100 for responsive layout)
    position_x = models.FloatField(default=50.0)
    position_y = models.FloatField(default=50.0)
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_permanent', '-last_activity_at']

    def __str__(self):
        return f"🌸 {self.title} ({'permanent' if self.is_permanent else 'temp'})"


class MeadowFlowerComment(models.Model):
    """A chat message / comment inside a MeadowFlower conversation."""
    flower = models.ForeignKey(
        MeadowFlower,
        on_delete=models.CASCADE,
        related_name='comments',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='meadow_comments',
    )
    content = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.user.username}: {self.content[:40]}"


# ---------------------------------------------------------------------------
# Calendar Events
# ---------------------------------------------------------------------------

class CalendarEvent(models.Model):
    """A community event displayed on the calendar."""
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_events',
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=300, blank=True)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)
    all_day = models.BooleanField(default=False)
    color = models.CharField(
        max_length=7, default='#6366f1',
        help_text="Hex colour for the calendar dot/chip.",
    )
    public = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['start_time']
        indexes = [
            models.Index(fields=['start_time']),
        ]

    def __str__(self):
        return f"{self.title} ({self.start_time:%b %d %Y})"


class EventFavorite(models.Model):
    """A user's bookmark / favourite on a CalendarEvent."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='event_favorites',
    )
    event = models.ForeignKey(
        CalendarEvent,
        on_delete=models.CASCADE,
        related_name='favorites',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'event')
        ordering = ['event__start_time']

    def __str__(self):
        return f"{self.user.username} ★ {self.event.title}"