
from django.db import models
from django.conf import settings
from accounts.models import User


class Post(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posts'
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="comments",
    )

    body = models.CharField(max_length=280)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    hashtags = models.ManyToManyField("Hashtag", blank=True, related_name="posts")

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.author.username}: {self.body[:30]}'

class Like(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="likes")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "post"], name="unique_like")
        ]

    def __str__(self):
        return f"{self.user} likes post {self.post_id}"


class Repost(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reposts")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="reposts")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "post"], name="unique_repost")
        ]

    def __str__(self):
        return f"{self.user} reposted post {self.post_id}"

class Notification(models.Model):
    TYPE_LIKE = 'like'
    TYPE_REPLY = 'reply'
    TYPE_REPOST = 'repost'
    TYPE_FOLLOW = 'follow'
    TYPE_MENTION = 'mention'
    TYPE_CHOICES = [
        (TYPE_LIKE, 'Liked your post'),
        (TYPE_REPLY, 'Replied to your post'),
        (TYPE_REPOST, 'Reposted your post'),
        (TYPE_FOLLOW, 'Followed you'),
        (TYPE_MENTION, 'Mentioned you'),
    ]

    recipient = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='notifications'
    )
    actor = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='sent_notifications'
    )
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    post = models.ForeignKey(
        'Post', on_delete=models.CASCADE, null=True, blank=True, related_name='notifications'
    )
    is_read = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'is_read', 'created_at']),
        ]

    def __str__(self):
        return f"{self.actor.username} {self.type} → {self.recipient.username}"

from cloudinary_storage.storage import VideoMediaCloudinaryStorage


class PostMedia(models.Model):
    IMAGE = "image"
    VIDEO = "video"
    KIND_CHOICES = [(IMAGE, "Image"), (VIDEO, "Video")]

    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="media")
    kind = models.CharField(max_length=5, choices=KIND_CHOICES, default=IMAGE)
    image = models.ImageField(upload_to="posts/", blank=True)
    video = models.FileField(
        upload_to="posts/videos/",
        blank=True,
        storage=VideoMediaCloudinaryStorage(),
    )
    position = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self):
        return f"{self.kind} {self.pk} for post {self.post_id}"

    def url_with(self, transformation):
        # Cloudinary applies transformations through the URL itself
        return self.image.url.replace("/upload/", f"/upload/{transformation}/", 1)

    @property
    def display_url(self):
        if not self.image:
            return ""
        return self.url_with("c_limit,w_1000,f_auto,q_auto")

    @property
    def poster_url(self):
        """First frame of the video as a JPG, used as the cover image."""
        if not self.video:
            return ""
        head, _, tail = self.video.url.rpartition("/")
        name = tail.rsplit(".", 1)[0]  # drop the extension, if there is one
        url = f"{head}/{name}.jpg"
        return url.replace("/upload/", "/upload/so_0,c_limit,w_1000,q_auto/", 1)

class Hashtag(models.Model):
    name = models.CharField(max_length=50, unique=True)   # stored lowercase, without the #
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"#{self.name}"