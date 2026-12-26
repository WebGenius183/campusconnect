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
]
