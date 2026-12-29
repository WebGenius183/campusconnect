from django.db import models
from django.conf import settings
from django.utils.text import slugify
from django.contrib.auth.models import AbstractUser
from django.db.models import F,Q


class User(AbstractUser):
    following = models.ManyToManyField("self", through="Follow", through_fields=("follower", "following"), symmetrical=False, related_name="followers", blank=True)

class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name="following_link")
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name="follower_link")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["follower", "following"], name="unique_follow"
            ),
            models.CheckConstraint(
                condition=~Q(follower=F("following")), name="no_self_follow"
            ),
        ]

    def __str__(self):
        return f"{self.follower} → {self.following}"

class University(models.Model):
    name = models.CharField(max_length=150, unique=True)
    short_name = models.CharField(max_length=20, blank=True)
    state = models.CharField(max_length=50, blank=True)
    slug = models.SlugField(unique=True, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "universities"

    def __str__(self):
        return f"{self.name} ({self.short_name})" if self.short_name else self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.short_name or self.name)
        super().save(*args, **kwargs)

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    display_name = models.CharField(max_length=50, blank=True)
    bio = models.CharField(max_length=160, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    university = models.ForeignKey(University, on_delete=models.PROTECT, null=True, blank=True, related_name="students",)
    department = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"Profile of {self.user.username}"

    @property
    def name(self):
        return self.display_name or self.username

    @property
    def avatar_thumb(self):
        """200x200 crop centred on the face, in the best format and quality."""
        if not self.avatar:
            return ""
        return self.avatar.url.replace(
            "/upload/", "/upload/c_fill,g_face,w_200,h_200,f_auto,q_auto/", 1
        )