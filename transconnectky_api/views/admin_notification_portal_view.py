from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render


@staff_member_required
def admin_notifications_view(request):
    return render(request, 'transconnectky_api/admin_notifications.html')
