from django.db import models

class Recipient(models.Model):
    """ Модель для создания получателя рассылки """

    email = models.EmailField(unique=True, verbose_name='Почта')
    full_name = models.CharField(max_length=150, verbose_name='ФИО')
    comment = models.CharField(max_length=400, blank=True, null=True, verbose_name='Комментарий')

    class Meta:
        verbose_name= 'Получатель рассылки'
        verbose_name_plural = 'Получатели рассылок'
        ordering = ['full_name']

    def __str__(self):
        return f'ФИО: {self.full_name}. Почта: {self.email}'


class Massage(models.Model):
    """ Модель для сообщения, которое будет рассылаться """
    theme =  models.CharField(max_length=50, verbose_name='Тема')
    text = models.CharField(max_length=1000, verbose_name='Текст сообщения')

    class Meta:
        verbose_name = 'Сообщения'
        verbose_name_plural = 'Сообщения'
        ordering = ['theme']

    def __str__(self):
        return f'{self.theme}'

class Sender(models.Model):
    CREATED = 'first'
    STARTED = 'second'
    ENDED = 'third'

    STATUS_CHOICES = [
        (CREATED, 'Создана'),
        (STARTED, 'Запущена'),
        (ENDED, 'Завершена'),
    ]

    send_start = models.DateTimeField(auto_now_add=True, verbose_name='Дата и время первой отправки')
    send_end = models.DateTimeField(auto_now=True, verbose_name='Дата и время окончания отправки')
    status = models.CharField(
        max_length=9,
        choices=STATUS_CHOICES,
        default=CREATED,
        verbose_name='Статус рассылки'
    )
    massage = models.ForeignKey(Massage, related_name='рассылки', on_delete=models.PROTECT, verbose_name='Сообщение')
    recipient = models.ManyToManyField(Recipient, related_name='получатель', verbose_name='Получатель') # СПРОСИТЬ



    def __str__(self):
        return f'{self.massage}. Статус: {self.status}'

    class Meta:
        verbose_name = 'Рассылка'
        verbose_name_plural = 'Рассылки'
        ordering = ['status']