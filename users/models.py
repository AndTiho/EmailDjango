from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    country = models.CharField(max_length=150, blank=True, null=True)

    token = models.CharField(max_length=100, verbose_name="Token", blank=True, null=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = [
        "username",
    ]

    def __str__(self):
        return self.email

    @property
    def successful_attempts_count(self):
        return self.mailing_attempts.filter(status="success").count()

    @property
    def failed_attempts_count(self):
        return self.mailing_attempts.filter(status="failed").count()

    @property
    def total_sent_messages(self):
        return self.mailing_attempts.count()

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ["email"]
        permissions = [
            ("can_view_user_list", "может просматривать список пользователей"),
            ("can_block_user", "Может блокировать пользователей"),
        ]
