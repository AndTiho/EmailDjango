from django.core.mail import send_mail
from django.utils import timezone

from .models import MailingAttempt


def send_mailing(mailing):
    """
    Отправляет письма по списку получателей и сохраняет результаты.
    Возвращает: (успешно, с ошибкой, список результатов)
    """
    now = timezone.now()

    # Проверка временного окна (если нужно)
    if not (mailing.start_time <= now <= mailing.end_time):
        return (0, 0, [{"status": "error", "message": "Вне временного окна"}])

    success_count = 0
    failed_count = 0
    results = []

    for recipient in mailing.recipients.all():
        try:
            # Отправка
            send_mail(
                subject=mailing.message.theme,
                message=mailing.message.text,
                from_email=None,
                recipient_list=[recipient.email],
                fail_silently=False,  # Чтобы поймать ошибку
            )

            # Запись успешной попытки
            MailingAttempt.objects.create(
                status="success",
                mailing=mailing,
                recipient_email=recipient.email,
                user=mailing.owner,  # Предполагаем, что owner — инициатор рассылки
            )
            success_count += 1
            results.append({"recipient": recipient.email, "status": "success", "message": "Отправлено"})

        except Exception as e:
            # Запись ошибки
            error_msg = str(e)[:999]  # Обрезаем до 999 символов
            MailingAttempt.objects.create(
                status="failed",
                server_response=error_msg,
                mailing=mailing,
                recipient_email=recipient.email,
                user=mailing.owner,
            )
            failed_count += 1
            results.append({"recipient": recipient.email, "status": "failed", "message": error_msg})

    return success_count, failed_count, results
