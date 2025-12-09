from django.contrib import admin
from .models import (
    Post,
    Resource,
    Group,
    FeaturedPost,
    Comment,
    Reaction,
    Message,
    Friendship,
    PostImage,
    StatusImage,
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


class PostImageAdmin(admin.ModelAdmin):
    list_display = ["id", "post", "created_at"]
    list_filter = ["created_at", "post"]


class StatusImageAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "created_at"]
    list_filter = ["created_at", "user"]


admin.site.register(User, TransconnectkyAdmin)
admin.site.register(Post, PostAdmin)
admin.site.register(Resource)
admin.site.register(Group)
admin.site.register(FeaturedPost)
admin.site.register(Comment)
admin.site.register(Reaction)
admin.site.register(Message)
admin.site.register(Friendship)
admin.site.register(PostImage, PostImageAdmin)
admin.site.register(StatusImage, StatusImageAdmin)
