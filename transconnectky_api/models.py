from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models import Avg, Count
from taggit.managers import TaggableManager
from django.conf import settings
from django.core.exceptions import ValidationError


def validate_image_file_size(image):
    """
    Enforce a maximum image size of 10MB for all uploaded images.
    """
    max_size = 10 * 1024 * 1024  # 10 MB
    if image and hasattr(image, 'size') and image.size > max_size:
        raise ValidationError("Image file too large (max size is 10MB).")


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
    is_moderator = models.BooleanField(default=False)
    profile_pic = models.ImageField(
        upload_to='post_images/',
        blank=True,
        null=True,
        validators=[validate_image_file_size],
    )

    # Track when the user's status images were last updated
    status_updated_at = models.DateTimeField(blank=True, null=True)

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
    tags = TaggableManager()  # For filtering

    def __str__(self):
        return f"{self.name} ({self.user.username})"

    class Meta:
        ordering = ['-pub_date']


class ResourceRating(models.Model):
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])  # 1-5 star rating

    class Meta:
        unique_together = ('resource', 'user')  # One rating per user per resource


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
    emoji = models.CharField(max_length=10, blank=True, null=True)
    # image = models.ImageField()
    feeling = models.CharField(max_length=128)
    pub_date = models.DateTimeField("date published", auto_now_add=True)  # auto_now_add for creation time
    public = models.BooleanField(default=False)  # Default to false for privacy
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    deleted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='posts_deleted'
    )

    def __str__(self):
        return f"{self.title} ({self.user.username})"

    class Meta:
        ordering = ['-pub_date']  # Order by most recent first


class PostImage(models.Model):
    """
    Separate model for post images, allowing up to 4 images per post.
    """
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='images',
    )
    image = models.ImageField(
        upload_to='post_images/',
        validators=[validate_image_file_size],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for post {self.post_id}"


class FeaturedPost(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    content = models.CharField(max_length=500, blank=True, null=True)
    pub_date = models.DateTimeField("date published", auto_now_add=True)
    image = models.ImageField(
        upload_to='comment_images/',
        blank=True,
        null=True,
        validators=[validate_image_file_size],
    )
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    deleted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='comments_deleted'
    )

    def __str__(self):
        return f"{self.content} ({self.user.username})"


# Reporting/flagging
REPORT_REASON_CHOICES = [
    ('spam', 'Spam'),
    ('harassment', 'Harassment'),
    ('hate', 'Hate speech'),
    ('nudity', 'Nudity/sexual content'),
    ('self-harm', 'Self-harm'),
    ('other', 'Other'),
]

REPORT_STATUS_CHOICES = [
    ('open', 'Open'),
    ('resolved', 'Resolved'),
    ('dismissed', 'Dismissed'),
]


class PostReport(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='reports')
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='post_reports'
    )
    reason = models.CharField(max_length=32, choices=REPORT_REASON_CHOICES, default='other')
    note = models.CharField(max_length=500, blank=True)
    status = models.CharField(max_length=16, choices=REPORT_STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    handled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='post_reports_handled'
    )
    handled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('post', 'reporter')

    def __str__(self):
        return f"Report(post={self.post_id}, by={self.reporter_id}, status={self.status})"


class CommentReport(models.Model):
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='reports')
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comment_reports'
    )
    reason = models.CharField(max_length=32, choices=REPORT_REASON_CHOICES, default='other')
    note = models.CharField(max_length=500, blank=True)
    status = models.CharField(max_length=16, choices=REPORT_STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    handled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='comment_reports_handled'
    )
    handled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('comment', 'reporter')

    def __str__(self):
        return f"Report(comment={self.comment_id}, by={self.reporter_id}, status={self.status})"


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
    image = models.ImageField(
        upload_to='message_images/',
        blank=True,
        null=True,
        validators=[validate_image_file_size],
        help_text="Optional image attached to this message.",
    )

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Message from {self.sender.username} to {self.recipient.username}"


class StatusImage(models.Model):
    """
    Stores images used in a user's current status (status_images[]).
    """
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='status_images',
    )
    image = models.ImageField(
        upload_to='status_images/',
        validators=[validate_image_file_size],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Status image for {self.user.username}"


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
