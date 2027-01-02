from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from core.utils import redirect_back

from .forms import PostEditForm, PostForm
from .models import Like, Notification, Post, PostMedia, Repost, Hashtag
from .queries import annotate_following, following_feed, notify, with_post_data, sync_hashtags


# ---------- helpers ----------

def attach_media(post, images, video):
    if video:
        PostMedia.objects.create(post=post, kind=PostMedia.VIDEO, video=video)
    for position, f in enumerate(images):
        PostMedia.objects.create(
            post=post, kind=PostMedia.IMAGE, image=f, position=position
        )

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
        # notify only when the like/repost is created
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
    ).order_by("?")
    if tab == "following" and user.is_authenticated:
        posts = following_feed(user)
    elif tab == "campus" and user.is_authenticated:
        profile = getattr(user, "profile", None)
        uni = profile.university if profile else None
        posts = base.filter(author__profile__university=uni) if uni else base.none()
    else:
        tab = "for_you"
        posts = base

    posts = annotate_following(posts, user, "author", "author_is_following")

    return render(
        request,
        "main/feeds.html",
        {
            "posts": posts,
            "tab": tab,
        },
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
            with transaction.atomic():
                post = form.save(commit=False)
                post.author = request.user
                post.save()
                sync_hashtags(post)
                attach_media(post, form.cleaned_data["images"], form.cleaned_data["video"])
            return redirect("posts:timeline")
    else:
        form = PostForm()

    return render(request, "main/create.html", {"form": form})


@login_required
def edit_post(request, post_id):
    post = get_owned_post(request, post_id)

    if request.method == "POST":
        form = PostEditForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            sync_hashtags(post)
            return redirect("posts:timeline")
    else:
        form = PostEditForm(instance=post)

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
            sync_hashtags(reply)
        attach_media(parent, form.cleaned_data["images"], form.cleaned_data["video"])
        notify(recipient=parent.author, actor=request.user,
              type=Notification.TYPE_REPLY, post=reply)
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
        .select_related("actor", "actor__profile", "post", "post__author")
        .order_by("-created_at")
    )

    paginator = Paginator(qs, 30)
    page_obj = paginator.get_page(request.GET.get("page"))

    # Run the query NOW, so the unread flags are captured before we mark them read.
    page_obj.object_list = list(page_obj.object_list)
    
    unread_ids = [n.pk for n in page_obj.object_list if not n.is_read]
    if unread_ids:
        Notification.objects.filter(pk__in=unread_ids).update(is_read=True)
    
    Notification.objects.filter(
        recipient=request.user, is_read=False
    ).update(is_read=True)

    return render(request, "notifications.html", {
        "notifications": page_obj,
        "page_obj": page_obj,
    })


@login_required
def notifications_unread_count(request):
    count = Notification.objects.filter(
        recipient=request.user, is_read=False
    ).count()
    return JsonResponse({"count": count})


@login_required
@require_POST
def mark_notifications_read(request):
    Notification.objects.filter(
        recipient=request.user, is_read=False
    ).update(is_read=True)
    return JsonResponse({"success": True})

def hashtag_detail(request, name):
    hashtag = get_object_or_404(Hashtag, name=name.lower())
    sort = "top" if request.GET.get("sort") == "top" else "latest"

    posts = with_post_data(
        Post.objects.filter(hashtags=hashtag, parent__isnull=True)
        .select_related("author__profile"),
        request.user,
    )
    posts = annotate_following(posts, request.user, "author", "author_is_following")

    if sort == "top":
        posts = posts.order_by("-like_count", "-created_at", "-id")
    else:
        posts = posts.order_by("-created_at", "-id")

    page_obj = Paginator(posts, 10).get_page(request.GET.get("page"))

    return render(
        request,
        "main/hashtag.html",
        {
            "hashtag": hashtag,
            "posts": page_obj,
            "page_obj": page_obj,
            "sort": sort,
            "post_count": page_obj.paginator.count,
        },
    )