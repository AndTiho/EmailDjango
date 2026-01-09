from django.db import models
from django.utils import timezone

from users.models import CustomUser


class Recipient(models.Model):
    """ Модель для создания получателя рассылки """

    email = models.EmailField(unique=True, verbose_name='Почта')
    full_name = models.CharField(max_length=150, verbose_name='ФИО')
    comment = models.CharField(max_length=400, blank=True, null=True, verbose_name='Комментарий')
    owner = models.ForeignKey(CustomUser, verbose_name='Владелец', help_text='Укажите владельца', blank=True, null=True,
                              on_delete=models.SET_NULL)

    class Meta:
        verbose_name = 'Получатель рассылки'
        verbose_name_plural = 'Получатели рассылок'
        ordering = ['full_name']
        permissions = [
            ('can_view_recipient_detail', 'может просматривать детали получателя рассылок'),
            ('can_view_recipient_list', 'может просматривать список получателей рассылок'),
        ]

    def __str__(self):
        return f'ФИО: {self.full_name}. Почта: {self.email}'


class Message(models.Model):
    """ Модель для сообщения, которое будет рассылаться """
    theme = models.CharField(max_length=50, verbose_name='Тема')
    text = models.CharField(max_length=1000, verbose_name='Текст сообщения')
    owner = models.ForeignKey(CustomUser, verbose_name='Владелец', help_text='Укажите владельца', blank=True, null=True,
                              on_delete=models.SET_NULL)

    class Meta:
        verbose_name = 'Сообщения'
        verbose_name_plural = 'Сообщения'
        ordering = ['theme']
        permissions = [
            ('can_view_message_detail', 'может просматривать детали сообщений'),
            ('can_view_message_list', 'может просматривать список сообщений'),
        ]

    def __str__(self):
        return f'{self.theme}'


class Mailing(models.Model):
    """Модель для создания рассылки"""
    start_time = models.DateTimeField(
        verbose_name='Дата и время начала отправки',
        help_text='Время начала рассылки (МСК). Сохраняется в UTC.'
    )
    end_time = models.DateTimeField(
        verbose_name='Дата и время окончания отправки',
        help_text='Время окончания рассылки (МСК). Сохраняется в UTC.'
    )
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        verbose_name='Сообщение'
    )
    recipients = models.ManyToManyField(
        Recipient,
        verbose_name='Получатели'
    )
    owner = models.ForeignKey(
        CustomUser,
        verbose_name='Владелец',
        help_text='Укажите владельца',
        blank=True, null=True,
        on_delete=models.SET_NULL
    )
    is_active = models.BooleanField(default=True)

    def get_status(self):
        """
        Определяет статус рассылки на основе текущего времени (в UTC).
        Сравнение идёт в UTC, так как это «универсальное» время хранения.
        """
        now = timezone.now()  # UTC
        if now < self.start_time:
            return 'Создана'
        elif self.start_time <= now <= self.end_time:
            return 'Запущена'
        else:
            return 'Завершена'

    status = property(get_status)

    def __str__(self):
        return f"Рассылка {self.id} ({self.get_status()})"

    # def send_manually(self):
    #     from mailer.services import send_mailing
    #     return send_mailing(self)

    def clean(self):
        """
        Валидация временных интервалов с учётом часового пояса.
        Все сравнения проводятся в локальном времени (МСК), чтобы соответствовать ожиданиям пользователя.
        """
        from django.core.exceptions import ValidationError

        local_tz = timezone.get_current_timezone()  # 'Europe/Moscow'

        # Переводим в локальный пояс для сравнения
        start_local = self.start_time.astimezone(local_tz)
        end_local = self.end_time.astimezone(local_tz)
        now_local = timezone.now().astimezone(local_tz)

        # Проверка на None
        if self.start_time is None:
            raise ValidationError({'start_time': 'Время начала не может быть пустым.'})
        if self.end_time is None:
            raise ValidationError({'end_time': 'Время окончания не может быть пустым.'})

        # 1. Начало должно быть раньше окончания
        if start_local >= end_local:
            raise ValidationError(
                'Время начала должно быть строго раньше времени окончания.'
            )

        # 2. Начало не может быть в прошлом (относительно текущего локального времени)
        if start_local < now_local:
            raise ValidationError(
                'Время начала не может быть в прошлом.'
            )

        # 3. Окончание должно быть позже начала (уже проверено выше, но оставляем для ясности)
        if end_local <= start_local:
            raise ValidationError(
                'Время окончания должно быть строго позже времени начала.'
            )

    def can_send_now(self):
        """Проверяет, можно ли отправить рассылку сейчас"""
        now = timezone.now()
        return self.start_time <= now <= self.end_time

    def get_attempts_summary(self):
        """Возвращает статистику по попыткам"""
        attempts = self.attempts.all()
        total = attempts.count()
        success = attempts.filter(status='success').count()
        failed = attempts.filter(status='failed').count()
        return {
            'total': total,
            'success': success,
            'failed': failed
        }

    class Meta:
        verbose_name = 'Рассылка'
        verbose_name_plural = 'Рассылки'
        ordering = ['start_time']
        # Уточняем, что поля хранят время в UTC, но отображаются в локальном поясе
        constraints = [
            models.CheckConstraint(
                condition=models.Q(start_time__lt=models.F('end_time')),  # ← исправлено
                name='start_before_end'
            ),
        ]
        permissions = [
            ('can_view_mailing_detail', 'может просматривать детали рассылок'),
            ('can_view_mailing_list', 'может просматривать список рассылок'),
            ('can_disable_mailing', 'Может отключать рассылки')
        ]


class MailingAttempt(models.Model):
    """
    История попыток отправки писем в рамках рассылки
    """
    STATUS_CHOICES = [
        ('success', 'Успешно'),
        ('failed', 'Не успешно'),
    ]

    attempt_time = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата и время попытки'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        verbose_name='Статус'
    )
    server_response = models.TextField(
        blank=True,
        null=True,
        verbose_name='Ответ почтового сервера'
    )
    mailing = models.ForeignKey(
        'Mailing',
        on_delete=models.CASCADE,
        related_name='attempts',
        verbose_name='Рассылка',
    )
    recipient_email = models.EmailField(
        verbose_name='Email получателя'
    )

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='mailing_attempts',
        verbose_name='Пользователь',
        null=True,
        default=None,
        blank=True
    )

    def __str__(self):
        return f"{self.mailing} - {self.recipient_email} - {self.status}"

    class Meta:
        verbose_name = 'Попытка отправки'
        verbose_name_plural = 'Попытки отправки'
        ordering = ['-attempt_time']

