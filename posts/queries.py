from django.db.models import Count, Exists, OuterRef

from .models import Like, Post

def posts_with_counts(user):
    qs = Post.objects.select_related("author__profile").annotate(
        like_count=Count("likes", distinct=True),
        reply_count=Count("comments", distinct=True),
        repost_count=Count("reposts", distinct=True),
    )
    if user.is_authenticated:
        qs = qs.annotate(
            liked=Exists(Like.objects.filter(post=OuterRef("pk"), user=user))
        )
    return qs

def with_like_data(queryset, user):
    queryset = queryset.annotate(like_count=Count("likes", distinct=True))
    if user.is_authenticated:
        queryset = queryset.annotate(
            liked=Exists(Like.objects.filter(post=OuterRef("pk"), user=user))
        )
    return queryset