
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import PostForm
from .models import Post
from django.core.exceptions import PermissionDenied


def timeline(request):
    posts = Post.objects.select_related("author")
    return render(
        request,
        "main/feeds.html",
        {"posts": posts}
    )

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

    return render(request, "posts/delete_confirm.html", {"post": post})