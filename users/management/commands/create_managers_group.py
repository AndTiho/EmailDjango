from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission

class Command(BaseCommand):
    help = 'Создаёт (или перезаписывает) группу "Менеджеры" и назначает ей набор разрешений'

    def handle(self, *args, **options):
        group_name = 'Менеджеры'
        # Список разрешений для назначения
        permissions_to_assign = [
            ('mailer', 'can_view_recipient_list'),
            ('mailer', 'can_view_recipient_detail'),
            ('mailer', 'can_view_message_list'),
            ('mailer', 'can_view_message_detail'),
            ('mailer', 'can_view_mailing_list'),
            ('mailer', 'can_view_mailing_detail'),
            ('users', 'can_view_user_list'),
            ('users', 'can_block_user'),
            ('mailer', 'can_disable_mailing'),
        ]

        # 1. Удаляем группу, если она уже существует
        try:
            group = Group.objects.get(name=group_name)
            group.delete()
            self.stdout.write(self.style.WARNING(f'Группа "{group_name}" удалена (будет создана заново)'))
        except Group.DoesNotExist:
            pass  # Группа не существовала — ничего делать не нужно

        # 2. Создаём группу заново
        group = Group.objects.create(name=group_name)
        self.stdout.write(self.style.SUCCESS(f'Группа "{group_name}" успешно создана'))

        # 3. Назначаем все разрешения из списка
        success_count = 0
        for app_label, codename in permissions_to_assign:
            try:
                # Ищем разрешение
                permission = Permission.objects.filter(
                    content_type__app_label=app_label,
                    codename=codename
                ).first()

                if not permission:
                    self.stdout.write(
                        self.style.ERROR(
                        (f'Разрешение "{codename}" не найдено в приложении "{app_label}". '
                         'Проверьте Meta.permissions модели.')
                        )
                    )
                    continue  # Переходим к следующему разрешению

                # Назначаем разрешение группе
                group.permissions.add(permission)
                self.stdout.write(
                    self.style.SUCCESS(f'Разрешению "{codename}" назначено группе "{group_name}"')
                )
                success_count += 1

            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Ошибка при назначении разрешения "{codename}": {e}')
                )

        # 4. Итоговый вывод
        if success_count == len(permissions_to_assign):
            self.stdout.write(self.style.SUCCESS('Все разрешения успешно назначены!'))
        else:
            self.stdout.write(
                self.style.WARNING(
                (f'Назначено {success_count} из {len(permissions_to_assign)} разрешений. '
                 'Проверьте ошибки выше.')
                )
            )

        self.stdout.write(self.style.SUCCESS('Готово!'))
