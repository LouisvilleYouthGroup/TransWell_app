from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    # Add your custom fields here
    city = models.CharField(max_length=200)
    status_message = models.CharField(max_length=128, blank=True, null=True)
    flair = models.CharField(max_length=200, blank=True, null=True)
    avatarUrl = models.CharField(max_length=200, blank=True, null=True)
    profilePicUrl = models.CharField(max_length=200, blank=True, null=True)

    def __str__(self):
        return self.username
    
class Resource(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='resources')
    name = models.CharField(max_length=200)
    type = models.CharField(max_length=200)
    url  = models.CharField(max_length=200)
    pub_date = models.DateTimeField("date published", auto_now_add=True) # auto_now_add for creation time
    public = models.BooleanField(default=False) # Default to false for privacy

    def __str__(self):
        return f"{self.name} ({self.user.username})"

    class Meta:
        ordering = ['-pub_date'] # Order by most recent first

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
    body = models.CharField()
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
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    content = models.CharField(max_length=10, blank=True, null=True) 
    pub_date = models.DateTimeField("date published", auto_now_add=True)
    def __str__(self):
        return f"{self.title} ({self.user.username})"

class Reaction(models.Model):
    type = models.CharField(max_length=32)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)