from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required

from .forms import ProfileForm, SignUpForm
from .models import User, Follow
from core.utils import redirect_back
from django.views.decorators.http import require_POST
from django.core.exceptions import PermissionDenied
from posts.queries import with_post_data

from posts.models import Post, Repost
from django.db.models import OuterRef, Q, Subquery
from django.db.models.functions import Coalesce
from django.core.paginator import Paginator
from posts.models import Notification
from posts.queries import notify
from django.http import JsonResponse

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

    reposted_by_profile = Repost.objects.filter(
        user=profile_user, post=OuterRef("pk")
    )

    posts = Post.objects.select_related("author__profile").filter(
        Q(author=profile_user, parent__isnull=True)
        | Q(pk__in=Repost.objects.filter(user=profile_user).values("post"))
    )

    posts = (
        with_post_data(posts, request.user)
        .annotate(repost_time=Subquery(reposted_by_profile.values("created_at")[:1]))
        .annotate(activity_at=Coalesce("repost_time", "created_at"))
        .order_by("-activity_at", "-id")
    )

    paginator = Paginator(posts, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "accounts/profile.html",
        {
            "profile_user": profile_user,
            "posts": page_obj,
            "page_obj": page_obj,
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

    action = request.POST.get("action")
    already = Follow.objects.filter(follower=request.user, following=target).exists()

    if action in ("follow", "unfollow"):
        want_follow = action == "follow"
    else:
        want_follow = not already  # plain form without JavaScript: flip it

    if want_follow:
        _, created = Follow.objects.get_or_create(
            follower=request.user, following=target
        )
        if created:
            notify(
                recipient=target,
                actor=request.user,
                type=Notification.TYPE_FOLLOW,
                post=None,
            )
    else:
        Follow.objects.filter(follower=request.user, following=target).delete()

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse(
            {
                "following": want_follow,
                "followers": target.followers.count(),
                "username": target.username,
            }
        )

    return redirect_back(request, "accounts:profile", username=username)

def _follow_list(request, username, relation, title):
    profile_user = get_object_or_404(User, username=username)
    users = getattr(profile_user, relation).select_related("profile").order_by("username")

    following_ids = set()
    if request.user.is_authenticated:
        following_ids = set(request.user.following.values_list("pk", flat=True))

    return render(
        request,
        "accounts/follow_list.html",
        {
            "profile_user": profile_user,
            "users": users,
            "title": title,
            "active": relation,
            "following_ids": following_ids,
        },
    )


def follower_list(request, username):
    return _follow_list(request, username, "followers", "Followers")


def following_list(request, username):
    return _follow_list(request, username, "following", "Following")