from django.shortcuts import render, redirect
from django.core.paginator import Paginator
from django.contrib.auth import get_user_model
from django.db.models import Q, Exists, OuterRef, Value, BooleanField, Count
from posts.models import Post
from accounts.models import Follow
from posts.queries import with_post_data


def home(request):
    if  request.user.is_authenticated:
            return redirect("posts:timeline")
    return render(request, 'index.html')

def search(request):
    query = request.GET.get('q', '').strip()
    tab = request.GET.get('tab', 'people')

    User = get_user_model()
    people_qs = User.objects.none()
    posts_qs = Post.objects.none()

    if query:
        # People search
        people_qs = (
            User.objects
            .filter(
                Q(username__icontains=query) |
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query) |
                Q(profile__display_name__icontains=query) |
                Q(profile__university__name__icontains=query)
            )
            .select_related('profile', 'profile__university')
            .order_by('username')
            .distinct()
        )

        # Posts search — use with_post_data just like timeline
        posts_qs = with_post_data(
            Post.objects
            .filter(
                Q(body__icontains=query) |
                Q(author__username__icontains=query) |
                Q(author__first_name__icontains=query) |
                Q(author__last_name__icontains=query) |
                Q(author__profile__display_name__icontains=query)
            )
            .select_related('author', 'author__profile')
            .order_by('-created_at')
            .distinct(),
            request.user,
        )

    # Annotate author_is_following for people tab
    if query and tab != 'posts' and request.user.is_authenticated:
        following_ids = set(
            Follow.objects
            .filter(follower=request.user)
            .values_list('following_id', flat=True)
        )
        # paginate first, then annotate the page's slice for efficiency
        paginator = Paginator(people_qs, 20)
        page_obj = paginator.get_page(request.GET.get('page'))
        for person in page_obj:
            person.is_following = person.id in following_ids
    else:
        if tab == 'posts':
            paginator = Paginator(posts_qs, 15)
        else:
            paginator = Paginator(people_qs, 20)
        page_obj = paginator.get_page(request.GET.get('page'))

    # Annotate author_is_following for posts tab (same as timeline)
    if tab == 'posts' and query:
        if request.user.is_authenticated:
            page_obj.object_list = page_obj.object_list.annotate(
                author_is_following=Exists(
                    Follow.objects.filter(
                        follower=request.user,
                        following=OuterRef("author"),
                    )
                )
            )
        else:
            page_obj.object_list = page_obj.object_list.annotate(
                author_is_following=Value(False, output_field=BooleanField())
            )

    context = {
        'query': query,
        'tab': tab,
        'page_obj': page_obj,
        'people_count': people_qs.count() if query else 0,
        'posts_count': posts_qs.count() if query else 0,
    }

    if tab == 'posts':
        context['posts'] = page_obj
    else:
        context['people'] = page_obj

    return render(request, 'search.html', context)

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
