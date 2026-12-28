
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