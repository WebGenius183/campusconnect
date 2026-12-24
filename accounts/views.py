from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required

from .forms import ProfileForm, SignUpForm
from .models import User, Follow
from core.utils import redirect_back
from django.views.decorators.http import require_POST
from django.core.exceptions import PermissionDenied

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
    profile_user = get_object_or_404(
        User.objects.select_related("profile__university"), username=username
    )
    is_following = (
        request.user.is_authenticated
        and request.user.following.filter(pk=profile_user.pk).exists()
    )
    return render(
        request,
        "accounts/profile.html",
        {
            "profile_user": profile_user,
            "posts": profile_user.posts.all(),
            "is_following": is_following,
        },
    )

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

@login_required
@require_POST
def toggle_follow(request, username):
    target = get_object_or_404(User, username=username)
    if target == request.user:
        raise PermissionDenied("You can't follow yourself.")

    link, created = Follow.objects.get_or_create(
        follower=request.user, following=target
    )
    if not created:
        link.delete()  # already following, so unfollow

    return redirect_back(request, "accounts:profile", username=username)