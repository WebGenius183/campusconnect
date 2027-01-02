from django.urls import path
from . import views

app_name = 'posts'

urlpatterns = [
    path('', views.timeline, name='timeline'),
    path("new/", views.create_post, name="create"),
    path("post/<int:post_id>/", views.post_detail, name="post_detail"),
    path("post/<int:post_id>/edit/", views.edit_post, name="edit"),
    path("post/<int:post_id>/delete/", views.delete_post, name="delete"),
    path("<int:pk>/like/", views.toggle_like, name="toggle_like"),
    path("<int:pk>/reply/", views.reply_to_post, name="reply"),
    path("<int:pk>/repost/", views.toggle_repost, name="toggle_repost"),
    path('notifications/', views.notifications, name='notifications'),
    path('notifications/unread-count/', views.notifications_unread_count, name='notifications_unread_count'),
    path('notifications/mark-read/', views.mark_notifications_read, name='mark_notifications_read'),
    path("tag/<str:name>/", views.hashtag_detail, name="hashtag"),
]
