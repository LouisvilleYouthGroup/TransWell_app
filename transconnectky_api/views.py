# myapp/views.py
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from .serializers import UserRegisterSerializer, UserSerializer, UserUpdateSerializer, ResourceSerializer, PostSerializer
from .models import Resource, Post 
from django.db.models import Q
from .permissions import IsOwnerOrReadOnlyPublic

class UserSignUpView(APIView):
    permission_classes = [AllowAny] # Allow anyone to sign up

    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, created = Token.objects.get_or_create(user=user)
            return Response(
                {'message': 'User registered successfully!', 'token': token.key},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserLoginView(APIView):
    permission_classes = [AllowAny] # Allow anyone to log in

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(username=username, password=password)

        if user:
            token, created = Token.objects.get_or_create(user=user)
            return Response({'token': token.key}, status=status.HTTP_200_OK)
        return Response({'error': 'Invalid Credentials'}, status=status.HTTP_400_BAD_REQUEST)

class UserLogoutView(APIView):
    permission_classes = [IsAuthenticated] # Only authenticated users can log out

    def post(self, request):
        request.user.auth_token.delete() # Delete the user's token
        return Response({'message': 'Successfully logged out.'}, status=status.HTTP_200_OK)

class UserUpdateView(APIView):
    permission_classes = [IsAuthenticated] # Only authenticated users can update their profile

    def get(self, request):
        """
        Allows an authenticated user to retrieve their own profile details.
        """
        serializer = UserSerializer(request.user) # Use UserSerializer to display current data
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request):
        """
        Allows an authenticated user to fully update their own profile details.
        Requires all fields to be sent.
        """
        # Pass the request.user instance to the serializer for update
        serializer = UserSerializer(request.user, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK) # Return updated data
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request):
        """
        Allows an authenticated user to partially update their own profile details.
        Only send the fields you want to change.
        """
        # Pass the request.user instance and partial=True for partial updates
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK) # Return updated data
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class TestTokenView(APIView):
    permission_classes = [IsAuthenticated] # Only authenticated users can access this

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(
            {'message': 'Token is valid', 'user': serializer.data},
            status=status.HTTP_200_OK
        )

class ResourceViewSet(viewsets.ModelViewSet):
    serializer_class = ResourceSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnlyPublic] # Apply permissions

    def get_queryset(self):
        """
        Custom queryset to filter resources based on ownership and public status.
        - Authenticated users see their own resources + all public resources.
        - Unauthenticated users see only public resources.
        """
        user = self.request.user
        if user.is_authenticated:
            # Return resources owned by the user OR resources that are public
            return Resource.objects.filter(Q(user=user) | Q(public=True)).distinct()
        else:
            # For unauthenticated users, only show public resources
            return Resource.objects.filter(public=True)

    def perform_create(self, serializer):
        """
        Automatically set the user for a new resource to the requesting user.
        """
        serializer.save(user=self.request.user)

class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnlyPublic] # Apply permissions

    def get_queryset(self):
        """
        Custom queryset to filter post based on ownership and public status.
        - Authenticated users see their own post + all public post.
        - Unauthenticated users see only public post.
        """
        user = self.request.user
        if user.is_authenticated:
            # Return post owned by the user OR post that are public
            return Post.objects.filter(Q(user=user) | Q(public=True)).distinct()
        else:
            # For unauthenticated users, only show public post
            return Post.objects.filter(public=True)

    def perform_create(self, serializer):
        """
        Automatically set the user for a new resource to the requesting user.
        """
        serializer.save(user=self.request.user)