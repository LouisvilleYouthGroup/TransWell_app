"""TransWell API URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path, path
from django.conf import settings
from django.conf.urls.static import static
from transconnectky_api.views.feedback_views import feedback_view
from transconnectky_api.views.marketplace_views import marketplace_view, user_profile_view
from transconnectky_api.views.meadow_template_view import meadow_view
from transconnectky_api.views.calendar_views import calendar_view
from transconnectky_api.views.admin_notification_portal_view import admin_notifications_view

urlpatterns = [
    path("api/", include("transconnectky_api.urls")),
    # Admin Notification Portal (must be before admin/ catch-all)
    path('admin/notifications/', admin_notifications_view, name='admin-notifications-portal'),
    path('admin/', admin.site.urls),
    path('api-auth/', include('rest_framework.urls', namespace='rest_framework')),
    path('feedback/', feedback_view, name='feedback'),
    # Marketplace & profile pages
    path('marketplace/', marketplace_view, name='marketplace'),
    path('profile/', user_profile_view, name='my-profile'),
    path('profile/<int:user_id>/', user_profile_view, name='user-profile'),
    # The Meadow
    path('meadow/', meadow_view, name='meadow'),
    # Calendar
    path('calendar/', calendar_view, name='calendar'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
