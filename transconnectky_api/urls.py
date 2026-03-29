# myapp/urls.py
from django.urls import path, include
from .views import (
    UserSignUpView, UserLoginView, UserLogoutView, TestTokenView,
    UserUpdateView, ResourceViewSet, PostViewSet, UserPostsViewSet,
    CommentViewSet, GroupViewSet, MessageViewSet, UserSearchAPIView,
    FriendRequestAPIView, UserListView, PinViewSet,
    # Time Bank + Marketplace
    ServiceListingViewSet, ExchangeViewSet,
    TimeWalletView, TimeTransactionViewSet, TimeBankSummaryView, TransferView,
    AdminDisputeViewSet, AdminAdjustView, AdminAuditLogViewSet,
    # Chat Subscriptions + Feed
    ChatSubscriptionViewSet, MySubscriptionsViewSet, FeedViewSet,
)
from rest_framework.authtoken.views import obtain_auth_token # DRF's built-in login
from rest_framework.routers import DefaultRouter
from . import consumers
from .views.notification_views import UserNotificationViewSet
from .views.admin_notification_views import AdminNotificationViewSet

router = DefaultRouter()
router.register(r'resources', ResourceViewSet, basename='resource') # Register the ResourceViewSet
router.register(r'posts', PostViewSet, basename='post') # Register the PostViewSet
router.register(r'comments', CommentViewSet, basename='comment')
router.register(r'groups', GroupViewSet)
router.register(r'messages', MessageViewSet, basename='message')
router.register(r'pins', PinViewSet, basename='pin')
router.register(r'user-posts', UserPostsViewSet, basename='user-posts')

# Marketplace + Time Bank routers
router.register(r'listings', ServiceListingViewSet, basename='listing')
router.register(r'exchanges', ExchangeViewSet, basename='exchange')

# Time Bank sub-routes
timebank_router = DefaultRouter()
timebank_router.register(r'wallet', TimeWalletView, basename='timebank-wallet')
timebank_router.register(r'transactions', TimeTransactionViewSet, basename='timebank-transaction')
timebank_router.register(r'summary', TimeBankSummaryView, basename='timebank-summary')
timebank_router.register(r'transfer', TransferView, basename='timebank-transfer')

# Admin Time Bank sub-routes
admin_timebank_router = DefaultRouter()
admin_timebank_router.register(r'disputes', AdminDisputeViewSet, basename='admin-dispute')
admin_timebank_router.register(r'adjust', AdminAdjustView, basename='admin-adjust')
admin_timebank_router.register(r'audit-log', AdminAuditLogViewSet, basename='admin-audit-log')

# Notification routers
notification_router = DefaultRouter()
notification_router.register(r'', UserNotificationViewSet, basename='notification')

admin_notification_router = DefaultRouter()
admin_notification_router.register(r'', AdminNotificationViewSet, basename='admin-notification')

# Feed sub-routes
feed_router = DefaultRouter()
feed_router.register(r'feed', FeedViewSet, basename='feed')
feed_router.register(r'chat-subscriptions', MySubscriptionsViewSet, basename='my-chat-subscriptions')

# Subscription view instances
subscription_view = ChatSubscriptionViewSet.as_view({
    'post': 'subscribe',
    'delete': 'unsubscribe',
})

urlpatterns = [
    # Custom routes
    path('signup/', UserSignUpView.as_view(), name='user-signup'),
    path('login/', UserLoginView.as_view(), name='user-login'),
    path('logout/', UserLogoutView.as_view(), name='user-logout'),
    path('test-token/', TestTokenView.as_view(), name='test-token'),
    path('profile/', UserUpdateView.as_view(), name='user-profile-update'),
    path('api-token-auth/', obtain_auth_token, name='api_token_auth'),
    path('friends/search/', UserSearchAPIView.as_view(), name='user-search'),
    path('friends/requests/', FriendRequestAPIView.as_view(), name='friend-requests'),
    path('users/', UserListView.as_view(), name='user-list'),
    # Time Bank + Marketplace
    path('timebank/', include(timebank_router.urls)),
    path('admin/timebank/', include(admin_timebank_router.urls)),
    # Notifications
    path('notifications/', include(notification_router.urls)),
    path('admin/notifications/', include(admin_notification_router.urls)),
    # Chat subscriptions
    path('groups/<int:group_id>/subscribe/', subscription_view, name='group-subscribe'),
    # Feed + subscriptions list
    path('users/me/', include(feed_router.urls)),
    path('', include(router.urls)), # Include all router-generated URLs
]