from django.db.models import Count, Exists, OuterRef, Q, Subquery
from django.db.models.functions import Coalesce, Greatest

from .models import Like, Repost, Post, Notification


def with_post_data(queryset, user):
    queryset = queryset.prefetch_related("media").annotate(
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

def following_feed(user):
    circle_ids = list(user.following.values_list("pk", flat=True)) + [user.pk]

    # the most recent repost of a given post made by someone in the circle
    # (a person reposting their own post doesn't count)
    latest_circle_repost = (
        Repost.objects.filter(post=OuterRef("pk"), user_id__in=circle_ids)
        .exclude(user_id=OuterRef("author_id"))
        .order_by("-created_at")
    )

    posts = Post.objects.select_related("author__profile").filter(
        Q(author_id__in=circle_ids)
        | Q(pk__in=Repost.objects.filter(user_id__in=circle_ids).values("post")),
        parent__isnull=True,
    )

    posts = (
        with_post_data(posts, user)
        .annotate(
            repost_time=Subquery(latest_circle_repost.values("created_at")[:1]),
            reposter_username=Subquery(latest_circle_repost.values("user__username")[:1]),
        )
        .annotate(
            activity_at=Greatest("created_at", Coalesce("repost_time", "created_at"))
        )
    )
    return posts.order_by("-activity_at", "-id")

def notify(recipient, actor, type, post=None):
    """Create a notification, but only if actor != recipient (no self-notifs)."""
    if recipient == actor:
        return None
    return Notification.objects.create(
        recipient=recipient,
        actor=actor,
        type=type,
        post=post,
    )