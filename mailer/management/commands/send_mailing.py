from django.core.management.base import BaseCommand
from django.utils import timezone
from mailer import services, models  # укажите правильный путь

class Command(BaseCommand):
    help = 'Отправляет указанную рассылку'

    def add_arguments(self, parser):
        parser.add_argument('mailing_id', type=int)

    def handle(self, *args, **options):
        mailing_id = options['mailing_id']
        try:
            mailing = models.Mailing.objects.get(id=mailing_id)
        except models.Mailing.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'Рассылка {mailing_id} не найдена')
            )
            return

        success_count, failed_count, results = services.send_mailing(mailing)

        self.stdout.write(
            self.style.SUCCESS(
                f'Отправлено: {success_count}, ошибок: {failed_count}'
            )
        )
