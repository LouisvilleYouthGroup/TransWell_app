from django.contrib import admin
from .models import Post, Resource
from django.contrib.auth import get_user_model
User = get_user_model()

class TransconnectkyAdmin(admin.ModelAdmin):
    list_display = ["username", "email", "city", "status_message", "identity"]

admin.site.register(User, TransconnectkyAdmin)
admin.site.register(Post)
admin.site.register(Resource)