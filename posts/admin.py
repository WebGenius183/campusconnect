from django.contrib import admin
from .models import Post, PostMedia, Repost, Like, Notification


class PostMediaInline(admin.TabularInline):
    model = PostMedia
    extra = 0


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("author", "body", "created_at")
    search_fields = ("body", "author__username")
    list_filter = ("created_at",)
    inlines = [PostMediaInline]

admin.site.register(Repost)
admin.site.register(Like)
admin.site.register(Notification)