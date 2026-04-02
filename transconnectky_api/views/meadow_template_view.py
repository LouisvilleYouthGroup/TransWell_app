from django.shortcuts import render


def meadow_view(request):
    return render(request, 'transconnectky_api/meadow.html')
