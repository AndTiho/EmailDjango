from django.core.mail import send_mail
from django.utils import timezone
from .models import MailingAttempt

def send_mailing(mailing):
    """
    Отправляет рассылку и сохраняет результаты попыток
    Возвращает: (success_count, failed_count, results)
    """
    now = timezone.now()

    # 1. Проверка временного окна
    if not (mailing.start_time <= now <= mailing.end_time):
        return 0, 0, [{
            'status': 'error',
            'message': 'Рассылка вне временного окна (start_time ≤ now ≤ end_time)'
        }]

    success_count = 0
    failed_count = 0
    results = []

    # 2. Получаем всех получателей
    recipients = mailing.recipients.all()

    for recipient in recipients:
        try:
            # 3. Отправка письма
            send_mail(
                subject=mailing.message.theme,
                message=mailing.message.text,
                from_email=None,  # используйте настройки DEFAULT_FROM_EMAIL
                recipient_list=[recipient.email],
                fail_silently=False,
            )

            # 4. Успешная попытка
            MailingAttempt.objects.create(
                status='success',
                mailing=mailing,
                recipient_email=recipient.email
            )
            success_count += 1
            results.append({
                'recipient': recipient.email,
                'status': 'success',
                'message': 'Письмо отправлено успешно'
            })

        except Exception as e:
            # 5. Ошибка отправки
            MailingAttempt.objects.create(
                status='failed',
                server_response=str(e),
                mailing=mailing,
                recipient_email=recipient.email
            )
            failed_count += 1
            results.append({
                'recipient': recipient.email,
                'status': 'failed',
                'message': str(e)
            })

    return success_count, failed_count, results
