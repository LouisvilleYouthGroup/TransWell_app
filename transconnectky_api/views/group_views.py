# myapp/views/group_views.py
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from ..models import Group
from ..serializers import GroupSerializer

class GroupViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Group.objects.all()
    serializer_class = GroupSerializer