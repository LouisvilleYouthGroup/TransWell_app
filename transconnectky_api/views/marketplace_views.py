"""
Server-rendered marketplace views.

These views render HTML templates that call the existing REST API
endpoints via JavaScript for dynamic data loading.
"""
from django.shortcuts import render
from django.contrib.auth.decorators import login_required


def marketplace_view(request):
    """Main marketplace page showing service listings with timebank balances."""
    return render(request, 'transconnectky_api/marketplace.html')


def user_profile_view(request, user_id=None):
    """User profile page showing timebank balance and stats."""
    context = {'profile_user_id': user_id}
    return render(request, 'transconnectky_api/user_profile.html', context)
