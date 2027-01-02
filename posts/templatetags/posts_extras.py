from datetime import timedelta

from django import template
from django.core.cache import cache
from django.db.models import Count
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape, format_html
from django.utils.safestring import mark_safe

from posts.models import Hashtag
from posts.text import HASHTAG_RE, is_real_tag

register = template.Library()

TRENDING_HOURS = 48
TRENDING_CACHE_SECONDS = 300


@register.filter
def rich_text(value):
    """Escape the post text, turn #hashtags into links, keep line breaks."""
    if not value:
        return ""
    text = str(value)

    parts = []
    last = 0
    for match in HASHTAG_RE.finditer(text):
        name = match.group(1)
        if not is_real_tag(name):
            continue
        parts.append(escape(text[last:match.start()]))
        parts.append(
            format_html(
                '<a href="{}" class="hashtag">#{}</a>',
                reverse("posts:hashtag", args=[name.lower()]),
                name,
            )
        )
        last = match.end()
    parts.append(escape(text[last:]))

    html = "".join(str(p) for p in parts)
    html = html.replace("\r\n", "\n").replace("\n", "<br>")
    return mark_safe(html)


@register.simple_tag
def trending_hashtags(limit=5):
    """The most-used tags on top-level posts in the last 48 hours (cached for 5 minutes)."""

    def compute():
        since = timezone.now() - timedelta(hours=TRENDING_HOURS)
        return list(
            Hashtag.objects
            .filter(posts__created_at__gte=since, posts__parent__isnull=True)
            .annotate(post_count=Count("posts", distinct=True))
            .order_by("-post_count", "name")[:limit]
        )

    return cache.get_or_set(f"trending_hashtags:{limit}", compute, TRENDING_CACHE_SECONDS)