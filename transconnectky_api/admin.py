from django.contrib import admin
from .models import (
    Post, Resource, Group, FeaturedPost, Comment, Reaction,
    Message, Friendship, Pin,
    ServiceListing, ServiceExchange, TimeWallet, TimeTransaction, Dispute,
    ChatSubscription, FeedEvent,
    Notification, UserNotification,
)
from django.contrib.auth import get_user_model
User = get_user_model()

class CommentInline(admin.TabularInline):
    model = Comment
    extra = 3

class PostAdmin(admin.ModelAdmin):
    inlines = [CommentInline]

class TransconnectkyAdmin(admin.ModelAdmin):
    list_display = ["username", "email", "city", "status_message", "flair"]

class ServiceListingAdmin(admin.ModelAdmin):
    list_display = ["title", "creator", "type", "category", "status", "estimated_minutes", "created_at"]
    list_filter = ["type", "status", "category"]

class ServiceExchangeAdmin(admin.ModelAdmin):
    list_display = ["id", "listing", "provider", "receiver", "agreed_minutes", "completion_state", "created_at"]
    list_filter = ["completion_state"]

class TimeWalletAdmin(admin.ModelAdmin):
    list_display = ["user", "balance_minutes", "pending_minutes", "lifetime_earned_minutes", "lifetime_spent_minutes"]

class TimeTransactionAdmin(admin.ModelAdmin):
    list_display = ["id", "wallet", "direction", "minutes", "status", "reason", "created_by", "created_at"]
    list_filter = ["status", "direction", "reason"]

class DisputeAdmin(admin.ModelAdmin):
    list_display = ["id", "exchange", "raised_by", "reason_code", "status", "created_at"]
    list_filter = ["status", "reason_code"]

admin.site.register(User, TransconnectkyAdmin)
admin.site.register(Post, PostAdmin)
admin.site.register(Resource)
admin.site.register(Group)
admin.site.register(FeaturedPost)
admin.site.register(Comment)
admin.site.register(Reaction)
admin.site.register(Message)
admin.site.register(Friendship)
admin.site.register(Pin)
admin.site.register(ServiceListing, ServiceListingAdmin)
admin.site.register(ServiceExchange, ServiceExchangeAdmin)
admin.site.register(TimeWallet, TimeWalletAdmin)
admin.site.register(TimeTransaction, TimeTransactionAdmin)
admin.site.register(Dispute, DisputeAdmin)


class ChatSubscriptionAdmin(admin.ModelAdmin):
    list_display = ["user", "group", "muted", "created_at"]
    list_filter = ["muted"]


class FeedEventAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "type", "group", "post", "actor", "is_read", "activity_timestamp"]
    list_filter = ["type", "is_read"]


admin.site.register(ChatSubscription, ChatSubscriptionAdmin)
admin.site.register(FeedEvent, FeedEventAdmin)


class UserNotificationInline(admin.TabularInline):
    model = UserNotification
    extra = 0
    readonly_fields = ['user', 'is_read', 'read_at', 'delivered_at']


class NotificationAdmin(admin.ModelAdmin):
    list_display = ['title', 'audience', 'priority', 'sender', 'created_at']
    list_filter = ['audience', 'priority']
    inlines = [UserNotificationInline]


class UserNotificationAdmin(admin.ModelAdmin):
    list_display = ['notification', 'user', 'is_read', 'delivered_at']
    list_filter = ['is_read']


admin.site.register(Notification, NotificationAdmin)
admin.site.register(UserNotification, UserNotificationAdmin)