from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required

from .forms import ProfileForm, SignUpForm
from .models import User

def  signup(request):
    if  request.user.is_authenticated:
        return redirect("posts:timeline")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("accounts:profile_edit")
    else:
        form = SignUpForm()

    return render(request, "accounts/signup.html", {'form': form})

def profile_detail(request, username):
    profile_user = get_object_or_404(User.objects.select_related("profile"), username=username)
    posts = profile_user.posts.all()
    return render(request, "accounts/profile.html", {"profile_user": profile_user, "posts": posts})

@login_required
def profile_edit(request):
    profile = request.user.profile

    if request.method == "POST":
        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():
            form.save()
            return redirect(
                "accounts:profile",
                username=request.user.username
            )

    else:
        form = ProfileForm(instance=profile)

    return render(
        request,
        "accounts/profile_edit.html",
        {"form": form}
    )