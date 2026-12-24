
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import PostForm
from .models import Post, Like
from django.core.exceptions import PermissionDenied
from django.views.decorators.http import require_POST
from core.utils import redirect_back

from django.db.models import Count, Exists, OuterRef, Q


def timeline(request):
    tab = request.GET.get("tab", "for_you")

    posts = Post.objects.select_related("author__profile").annotate(
        like_count=Count("likes", distinct=True)
    )

    if request.user.is_authenticated:
        posts = posts.annotate(
            liked=Exists(
                Like.objects.filter(post=OuterRef("pk"), user=request.user)
            )
        )

    if tab == "following" and request.user.is_authenticated:
        posts = posts.filter(
            Q(author__in=request.user.following.all()) | Q(author=request.user)
        )
    else:
        tab = "for_you"

    return render(request, "main/feeds.html", {"posts": posts, "tab": tab})

@login_required
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST)

        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect("posts:timeline")

    else:
        form = PostForm()

    return render(request, 'main/create.html', {"form": form})


@login_required
def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    return render(request, 'main/post_detail.html', {'post': post})

def get_owned_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        raise PermissionDenied
    return post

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
def toggle_like(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        like.delete()
    return redirect_back(request, "posts:timeline")