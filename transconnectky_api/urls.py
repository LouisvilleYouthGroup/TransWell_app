# myapp/urls.py
from django.urls import path, include
from .views import UserSignUpView, UserLoginView, UserLogoutView, TestTokenView, UserUpdateView, ResourceViewSet, PostViewSet, CommentViewSet, GroupViewSet, MessageViewSet
from rest_framework.authtoken.views import obtain_auth_token # DRF's built-in login
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'resources', ResourceViewSet, basename='resource') # Register the ResourceViewSet
router.register(r'posts', PostViewSet, basename='post') # Register the PostViewSet
router.register(r'comments', CommentViewSet, basename='comment')
router.register(r'groups', GroupViewSet)
router.register(r'messages', MessageViewSet, basename='message')

urlpatterns = [
    # Custom routes
    path('signup/', UserSignUpView.as_view(), name='user-signup'),
    path('login/', UserLoginView.as_view(), name='user-login'),
    path('logout/', UserLogoutView.as_view(), name='user-logout'),
    path('test-token/', TestTokenView.as_view(), name='test-token'),
    path('profile/', UserUpdateView.as_view(), name='user-profile-update'),
    # DRF's built-in token obtain view (optional, but good to know)
    path('api-token-auth/', obtain_auth_token, name='api_token_auth'),
    path('', include(router.urls)), # Include all router-generated URLs
]