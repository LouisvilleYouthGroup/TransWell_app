from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    # Add your custom fields here
    city = models.CharField(max_length=200)
    status_message = models.CharField(max_length=128, blank=True, null=True)
    identiy = models.DateField(max_length=200, blank=True, null=True)

    def __str__(self):
        return self.username
    
class Resource(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    type = models.CharField(max_length=200)
    url  = models.CharField(max_length=200)
    pub_date = models.DateTimeField("date published")
    public = models.BooleanField()

class Post(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    body = models.CharField(max_length=200)
    emoji  = models.CharField(max_length=200)
    # image = models.ImageField()
    status_message  = models.CharField(max_length=200)
    pub_date = models.DateTimeField("date published")
    public = models.BooleanField()