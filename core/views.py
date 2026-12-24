from django.shortcuts import render, redirect


def home(request):
    if  request.user.is_authenticated:
            return redirect("posts:timeline")
    return render(request, 'index.html')

def feed(request):
    return render(request, 'main/feeds.html')