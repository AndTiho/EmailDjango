from django.contrib import admin

from .models import Mailing, MailingAttempt, Message, Recipient


@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):
    list_display = ("id", "email")


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("id", "theme")


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    list_display = ("id", "start_time", "end_time", "get_status")
    list_filter = ("start_time", "end_time")


@admin.register(MailingAttempt)
class MailingAttemptAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "mailing",
        "recipient_email",
        "status",
        "attempt_time",
    ]
    list_filter = [
        "status",
        "attempt_time",
        "mailing",  # фильтрация по рассылке
    ]
    search_fields = [
        "recipient_email",
        "mailing__message__theme",  # поиск по теме сообщения
    ]
    date_hierarchy = "attempt_time"  # шкала времени вверху
    readonly_fields = ["attempt_time"]  # чтобы не меняли время вручную
    ordering = ["-attempt_time"]  # сортировка: новые сверху
