from django.db.models import Count, Exists, OuterRef

from .models import Like, Repost


def with_post_data(queryset, user):
    queryset = queryset.annotate(
        like_count=Count("likes", distinct=True),
        reply_count=Count("comments", distinct=True),
        repost_count=Count("reposts", distinct=True),
    )
    if user.is_authenticated:
        queryset = queryset.annotate(
            liked=Exists(Like.objects.filter(post=OuterRef("pk"), user=user)),
            reposted=Exists(Repost.objects.filter(post=OuterRef("pk"), user=user)),
        )
    return queryset