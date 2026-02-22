from django.contrib import admin
from .models import Post, Resource, Group, FeaturedPost, Comment, Reaction, Message, Friendship, Pin
from django.contrib.auth import get_user_model
User = get_user_model()

class CommentInline(admin.TabularInline):
    model = Comment
    extra = 3

class PostAdmin(admin.ModelAdmin):
    inlines = [CommentInline]

class TransconnectkyAdmin(admin.ModelAdmin):
    list_display = ["username", "email", "city", "status_message", "flair"]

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