from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import redirect, render

from posts.models import Post
from posts.queries import annotate_following, with_post_data

def home(request):
    if  request.user.is_authenticated:
            return redirect("posts:timeline")
    return render(request, 'index.html')

def search(request):
    query = request.GET.get("q", "").strip()
    tab = request.GET.get("tab", "people")
    if tab not in ("people", "posts"):
        tab = "people"

    UserModel = get_user_model()
    people_count = posts_count = 0
    page_obj = None

    if query:
        # plain filters: used for the tab counts, and as the base for display
        people_base = UserModel.objects.filter(
            Q(username__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(profile__display_name__icontains=query)
            | Q(profile__university__name__icontains=query)
        )
        posts_base = Post.objects.filter(
            Q(body__icontains=query)
            | Q(author__username__icontains=query)
            | Q(author__first_name__icontains=query)
            | Q(author__last_name__icontains=query)
            | Q(author__profile__display_name__icontains=query)
        )

        people_count = people_base.count()
        posts_count = posts_base.count()

        if tab == "posts":
            posts = with_post_data(
                posts_base.select_related("author__profile"), request.user
            )
            posts = annotate_following(
                posts, request.user, "author", "author_is_following"
            ).order_by("-created_at", "-id")
            page_obj = Paginator(posts, 15).get_page(request.GET.get("page"))
        else:
            people = annotate_following(
                people_base.select_related("profile__university"),
                request.user,
                "pk",
                "is_following",
            ).order_by("username")
            page_obj = Paginator(people, 20).get_page(request.GET.get("page"))

    context = {
        "query": query,
        "tab": tab,
        "page_obj": page_obj,
        "people_count": people_count,
        "posts_count": posts_count,
    }
    if tab == "posts":
        context["posts"] = page_obj
    else:
        context["people"] = page_obj

    return render(request, "search.html", context)

def get_suggested_users(request, limit=3):
    """Return up to `limit` users the current user doesn't follow yet.
    Excludes self. Prioritizes users with more followers (active accounts),
    falls back to newest users."""
    User = get_user_model()

    qs = (
        User.objects
        .exclude(is_staff=True)
        .exclude(is_superuser=True)
        .select_related('profile')
    )

    if request.user.is_authenticated:
        # exclude self
        qs = qs.exclude(pk=request.user.pk)

        # exclude people already followed
        following_ids = list(
            request.user.following.values_list('pk', flat=True)
        )
        if following_ids:
            qs = qs.exclude(pk__in=following_ids)

    # prioritize users with followers (popular/active), then newest
    qs = qs.annotate(follower_count=Count('followers')).order_by('-follower_count', '-date_joined')

    # annotate is_following for the returned users
    suggestions = list(qs[:limit])

    for person in suggestions:
        if request.user.is_authenticated:
            person.is_following = False  # by definition, we excluded followed users
        else:
            person.is_following = False

    return suggestions
