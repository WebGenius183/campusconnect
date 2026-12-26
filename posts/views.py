from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import BooleanField, Exists, OuterRef, Q, Value
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import Follow
from core.utils import redirect_back

from .forms import PostForm
from .models import Like, Post, Repost
from .queries import with_post_data


# ---------- helpers ----------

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
    return redirect_back(request, "posts:timeline")


# ---------- feed ----------

def timeline(request):
    user = request.user
    tab = request.GET.get("tab")

    posts = with_post_data(
        Post.objects.select_related("author__profile").filter(parent__isnull=True),
        user,
    )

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

    if tab == "following" and user.is_authenticated:
        posts = posts.filter(Q(author__in=user.following.all()) | Q(author=user))
    elif tab == "campus" and user.is_authenticated:
        profile = getattr(user, "profile", None)
        uni = profile.university if profile else None
        posts = posts.filter(author__profile__university=uni) if uni else posts.none()
    else:
        tab = "for_you"

    posts = posts.order_by("-created_at", "-id")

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
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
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
    form = PostForm(request.POST)
    if form.is_valid():
        reply = form.save(commit=False)
        reply.author = request.user
        reply.parent = parent
        reply.save()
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