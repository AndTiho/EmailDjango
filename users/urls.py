from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views
from .views import BlockUserView, CustomLoginView, RegisterView, UnblockUserView, email_verification

app_name = "users"

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", CustomLoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(next_page="mailer:home"), name="logout"),
    path(
        "profile/detail/<int:pk>/",
        views.CustomUserDetailView.as_view(),
        name="profile_detail",
    ),
    path(
        "profile/update/<int:pk>/",
        views.CustomUserUpdateView.as_view(),
        name="profile_update",
    ),
    path("email-confirm/<str:token>/", email_verification, name="email-confirm"),
    path("user/list/", views.CustomUserListView.as_view(), name="user_list"),
    path("user/<int:user_id>/block/", BlockUserView.as_view(), name="block_user"),
    path("user/<int:user_id>/unblock/", UnblockUserView.as_view(), name="unblock_user"),
    path("user-stats/<int:pk>/", views.user_stats, name="user_stats"),
    path(
        "password-reset/",
        views.PasswordResetRequestView.as_view(),
        name="password_reset_request",
    ),
    path(
        "password-reset/<uidb64>/<token>/",
        views.PasswordResetConfirmView.as_view(),
        name="password_reset_confirm",
    ),
    path(
        "password-reset/done/",
        views.PasswordResetDoneView.as_view(),
        name="password_reset_done",
    ),
    path(
        "password-reset/complete/",
        views.PasswordResetCompleteView.as_view(),
        name="password_reset_complete",
    ),
]
