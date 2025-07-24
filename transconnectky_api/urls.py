# myapp/urls.py
from django.urls import path
from .views import UserSignUpView, UserLoginView, UserLogoutView, TestTokenView
from rest_framework.authtoken.views import obtain_auth_token # DRF's built-in login

urlpatterns = [
    # Custom routes
    path('signup/', UserSignUpView.as_view(), name='user-signup'),
    path('login/', UserLoginView.as_view(), name='user-login'),
    path('logout/', UserLogoutView.as_view(), name='user-logout'),
    path('test-token/', TestTokenView.as_view(), name='test-token'),

    # DRF's built-in token obtain view (optional, but good to know)
    path('api-token-auth/', obtain_auth_token, name='api_token_auth'),
]