from django.contrib import admin
from .models import Post, Resource
from django.contrib.auth import get_user_model
User = get_user_model()

admin.site.register(User)
admin.site.register(Post)
admin.site.register(Resource)