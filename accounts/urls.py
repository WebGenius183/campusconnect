from django.urls import path
from django.contrib.auth import views as auth_views
from . import views 

app_name = 'accounts'

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path("login/", auth_views.LoginView.as_view(template_name="accounts/login.html", redirect_authenticated_user=True), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("profile/edit", views.profile_edit, name="profile_edit"),
    path("profile/<str:username>/", views.profile_detail, name="profile"),
    path("follow/<str:username>/", views.toggle_follow, name="toggle_follow"),
    path("profile/<str:username>/followers/", views.follower_list, name="followers"),
path("profile/<str:username>/following/", views.following_list, name="following"),
]