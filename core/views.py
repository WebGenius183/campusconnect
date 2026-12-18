from django.shortcuts import render

def home(request):
    return render(request, 'index.html')

def feed(request):
    return render(request, 'main/feeds.html')