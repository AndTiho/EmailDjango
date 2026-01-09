from django.conf import settings
from django.conf.urls.static import static
from django.urls import path

from . import views
from .views import DisableMailingView, EnableMailingView, SendMailingView

app_name = "mailer"

urlpatterns = [
    path("home/", views.HomeView.as_view(), name="home"),
    path("recipient/list/", views.RecipientListView.as_view(), name="recipient_list"),
    path("recipient/add/", views.RecipientCreateView.as_view(), name="recipient_add"),
    path(
        "recipient/update/<int:pk>/",
        views.RecipientUpdateView.as_view(),
        name="recipient_update",
    ),
    path(
        "recipient/detail/<int:pk>/",
        views.RecipientDetailView.as_view(),
        name="recipient_detail",
    ),
    path(
        "recipient/delete/<int:pk>/",
        views.RecipientDeleteView.as_view(),
        name="recipient_confirm_delete",
    ),
    path("message/list/", views.MessageListView.as_view(), name="message_list"),
    path("message/add/", views.MessageCreateView.as_view(), name="message_add"),
    path(
        "message/update/<int:pk>/",
        views.MessageUpdateView.as_view(),
        name="message_update",
    ),
    path(
        "message/detail/<int:pk>/",
        views.MessageDetailView.as_view(),
        name="message_detail",
    ),
    path(
        "message/delete/<int:pk>/",
        views.MessageDeleteView.as_view(),
        name="message_confirm_delete",
    ),
    path(
        "mailing/<int:mailing_id>/disable/",
        DisableMailingView.as_view(),
        name="disable_mailing",
    ),
    path(
        "mailing/<int:mailing_id>/enable/",
        EnableMailingView.as_view(),
        name="enable_mailing",
    ),
    path("mailing/list/", views.MailingListView.as_view(), name="mailing_list"),
    path("mailing/add/", views.MailingCreateView.as_view(), name="mailing_add"),
    path(
        "mailing/update/<int:pk>/",
        views.MailingUpdateView.as_view(),
        name="mailing_update",
    ),
    path(
        "mailing/detail/<int:pk>/",
        views.MailingDetailView.as_view(),
        name="mailing_detail",
    ),
    path(
        "mailing/delete/<int:pk>/",
        views.MailingDeleteView.as_view(),
        name="mailing_confirm_delete",
    ),
    path("mailing/send/<int:mailing_id>/", SendMailingView.as_view(), name="send_mailing"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
