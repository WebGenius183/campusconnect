from django.core.management.base import BaseCommand

from posts.models import Post
from posts.queries import sync_hashtags


class Command(BaseCommand):
    help = "Read the #hashtags from every existing post and save them"

    def handle(self, *args, **options):
        count = 0
        for post in Post.objects.exclude(body="").iterator():
            sync_hashtags(post)
            count += 1
        self.stdout.write(self.style.SUCCESS(f"Checked {count} posts."))