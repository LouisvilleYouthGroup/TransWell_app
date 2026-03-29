from django.shortcuts import render


def feedback_view(request):
    return render(request, 'transconnectky_api/feedback.html')
