from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import BooleanField, Exists, OuterRef, Q, Value
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import Follow
from core.utils import redirect_back

from .forms import PostForm, PostEditForm
from .models import Like, Notification, Post, Repost, PostMedia
from .queries import with_post_data, following_feed
from .queries import notify
from  django.db import transaction


# ---------- helpers ----------
def attach_images(post, files):
    for position, f in enumerate(files):
        PostMedia.objects.create(post=post, image=f, position=position)


def get_owned_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        raise PermissionDenied
    return post


def _toggle_relation(request, model, pk):
    post = get_object_or_404(Post, pk=pk)
    obj, created = model.objects.get_or_create(user=request.user, post=post)
    if not created:
        obj.delete()
    else:
        # Notification on create only
        if model is Like:
            notify(
                recipient=post.author,
                actor=request.user,
                type=Notification.TYPE_LIKE,
                post=post,
            )
        elif model is Repost:
            notify(
                recipient=post.author,
                actor=request.user,
                type=Notification.TYPE_REPOST,
                post=post,
            )
    return redirect_back(request, "posts:timeline")


# ---------- feed ----------

def timeline(request):
    user = request.user
    tab = request.GET.get("tab")

    base = with_post_data(
        Post.objects.select_related("author__profile").filter(parent__isnull=True),
        user,
    ).order_by("-created_at", "-id")

    if tab == "following" and user.is_authenticated:
        posts = following_feed(user)
    elif tab == "campus" and user.is_authenticated:
        profile = getattr(user, "profile", None)
        uni = profile.university if profile else None
        posts = base.filter(author__profile__university=uni) if uni else base.none()
    else:
        tab = "for_you"
        posts = base

    if user.is_authenticated:
        posts = posts.annotate(
            author_is_following=Exists(
                Follow.objects.filter(follower=user, following=OuterRef("author"))
            )
        )
    else:
        posts = posts.annotate(
            author_is_following=Value(False, output_field=BooleanField())
        )

    paginator = Paginator(posts, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "main/feeds.html",
        {"posts": page_obj, "page_obj": page_obj, "tab": tab},
    )


# ---------- single post ----------

def post_detail(request, post_id):
    base = Post.objects.select_related("author__profile")

    post = get_object_or_404(with_post_data(base, request.user), pk=post_id)
    replies = with_post_data(base.filter(parent=post), request.user).order_by("created_at")

    return render(
        request,
        "main/post_detail.html",
        {"post": post, "replies": replies},
    )


@login_required
def create_post(request):
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            attach_images(post, form.cleaned_data["images"])
            return redirect("posts:timeline")
    else:
        form = PostForm()

    return render(request, "main/create.html", {"form": form})


@login_required
def edit_post(request, post_id):
    post = get_owned_post(request, post_id)

    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect("posts:timeline")
    else:
        form = PostForm(instance=post)

    return render(request, "main/edit.html", {"form": form, "post": post})


@login_required
def delete_post(request, post_id):
    post = get_owned_post(request, post_id)

    if request.method == "POST":
        post.delete()
        return redirect("posts:timeline")

    return render(request, "main/delete_confirm.html", {"post": post})


@login_required
@require_POST
def reply_to_post(request, pk):
    parent = get_object_or_404(Post, pk=pk)
    form = PostForm(request.POST, request.FILES)
    if form.is_valid():
        with transaction.atomic():
            reply = form.save(commit=False)
            reply.author = request.user
            reply.parent = parent
            reply.save()
            attach_images(reply, form.cleaned_data["images"])
    return redirect("posts:post_detail", post_id=pk)


# ---------- likes and reposts ----------

@login_required
@require_POST
def toggle_like(request, pk):
    return _toggle_relation(request, Like, pk)


@login_required
@require_POST
def toggle_repost(request, pk):
    return _toggle_relation(request, Repost, pk)


# ---------- notifications ----------

@login_required
def notifications(request):
    qs = (
        Notification.objects
        .filter(recipient=request.user)
        .select_related('actor', 'actor__profile', 'post', 'post__author')
        .order_by('-created_at')
    )

    paginator = Paginator(qs, 30)
    page_obj = paginator.get_page(request.GET.get('page'))

    # Mark all as read on visit
    Notification.objects.filter(
        recipient=request.user, is_read=False
    ).update(is_read=True)

    return render(request, 'notifications.html', {
        'notifications': page_obj,
        'page_obj': page_obj,
    })


@login_required
def notifications_unread_count(request):
    count = Notification.objects.filter(
        recipient=request.user, is_read=False
    ).count()
    return JsonResponse({'count': count})


@login_required
@require_POST
def mark_notifications_read(request):
    Notification.objects.filter(
        recipient=request.user, is_read=False
    ).update(is_read=True)
    return JsonResponse({'success': True})