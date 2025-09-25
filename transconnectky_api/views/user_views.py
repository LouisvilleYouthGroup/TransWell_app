# myapp/views/user_views.py
from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from ..serializers import UserSerializer # Note the relative import
from django.contrib.auth import get_user_model

User = get_user_model()

class UserUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Allows an authenticated user to retrieve their own profile details.
        """
        serializer = UserSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request):
        """
        Allows an authenticated user to fully update their own profile details.
        Requires all fields to be sent.
        """
        serializer = UserSerializer(request.user, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request):
        """
        Allows an authenticated user to partially update their own profile details.
        Only send the fields you want to change.
        """
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserListView(generics.ListAPIView):
    """
    Returns a list of all users with basic profile information.
    """
    # Use UserSerializer, which includes the friend list logic if you want all users' friends
    # OR create a new BasicUserSerializer without the friends list for performance
    serializer_class = UserSerializer 
    
    # You might want to restrict this to authenticated users, or allow anyone to see the list
    permission_classes = [IsAuthenticated] 
    
    # The queryset selects all users
    queryset = User.objects.all().order_by('username')