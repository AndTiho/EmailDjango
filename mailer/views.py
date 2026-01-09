from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.cache import cache_page
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import DetailView, ListView, TemplateView
from django.views.generic.edit import CreateView, DeleteView, UpdateView

from mailer.forms import MailingForm, MessageForm, RecipientForm

from .models import Mailing, Message, Recipient
from .services import send_mailing


class HomeView(TemplateView):
    template_name = "mailer/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        now = timezone.now()

        # 1. Общее количество рассылок
        context["total_mailings"] = Mailing.objects.count()

        # 2. Активные рассылки: время в диапазоне И статус «Запущена»
        context["active_mailings"] = Mailing.objects.filter(Q(start_time__lte=now) & Q(end_time__gte=now)).count()

        # 3. Уникальные получатели
        context["total_recipients"] = Recipient.objects.count()

        return context


# Представления для Recipient


class RecipientCreateView(LoginRequiredMixin, CreateView):
    """Класс для добавления Клиента"""

    model = Recipient
    form_class = RecipientForm
    template_name = "mailer/recipient_add.html"
    success_url = reverse_lazy("mailer:recipient_list")

    def form_valid(self, form):
        recipient = form.save()
        user = self.request.user
        recipient.owner = user
        recipient.save()
        return super().form_valid(form)


@method_decorator(cache_page(60 * 15), name="dispatch")
class RecipientDetailView(LoginRequiredMixin, DetailView):
    """Класс для детальной информации по Клиенту"""

    model = Recipient
    template_name = "mailer/recipient_detail.html"
    context_object_name = "recipient"


class RecipientListView(LoginRequiredMixin, ListView):
    """Класс для просмотра списка всех Клиентов"""

    model = Recipient
    template_name = "mailer/recipient_list.html"
    context_object_name = "recipients"

    def get_queryset(self):
        user = self.request.user

        # Определяем базовый queryset
        if user.has_perm("mailer.can_view_recipient_list"):
            base_queryset = Recipient.objects.all()
        else:
            base_queryset = Recipient.objects.filter(owner=user)

        # Формируем ключ кэша
        cache_key = f'recipient_list_{user.id}_{user.has_perm("mailer.can_view_recipient_list")}'

        # Получаем данные из кэша (список объектов, а не queryset)
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return cached_data

        # Выполняем запрос и сохраняем результат в кэш
        result = list(base_queryset)  # Преобразуем в список объектов
        cache.set(cache_key, result, 60 * 15)  # 15 минут
        return result


class RecipientUpdateView(LoginRequiredMixin, UpdateView):
    """Класс для изменения информации о Клиенте"""

    model = Recipient
    form_class = RecipientForm
    template_name = "mailer/recipient_add.html"
    success_url = reverse_lazy("mailer:recipient_list")

    def get_form_class(self):
        user = self.request.user
        if user == self.object.owner:
            return RecipientForm
        raise PermissionDenied


class RecipientDeleteView(LoginRequiredMixin, DeleteView):
    """Класс для удаления Клиента"""

    model = Recipient
    template_name = "mailer/recipient_confirm_delete.html"
    success_url = reverse_lazy("mailer:recipient_list")

    def dispatch(self, request, *args, **kwargs):
        self.object = self.get_object()

        if request.user == self.object.owner:
            return super().dispatch(request, *args, **kwargs)
        raise PermissionDenied


# Представления для Message


class MessageCreateView(LoginRequiredMixin, CreateView):
    """Класс для добавления Сообщения"""

    model = Message
    form_class = MessageForm
    template_name = "mailer/message_add.html"
    success_url = reverse_lazy("mailer:message_list")

    def form_valid(self, form):
        message = form.save()
        user = self.request.user
        message.owner = user
        message.save()
        return super().form_valid(form)


@method_decorator(cache_page(60 * 15), name="dispatch")
class MessageDetailView(LoginRequiredMixin, DetailView):
    """Класс для детальной информации по Сообщению"""

    model = Message
    template_name = "mailer/message_detail.html"
    context_object_name = "message"


class MessageListView(LoginRequiredMixin, ListView):
    """Класс для просмотра списка всех Сообщений"""

    model = Message
    template_name = "mailer/message_list.html"
    context_object_name = "messages"

    def get_queryset(self):
        user = self.request.user

        # Определяем базовый queryset
        if user.has_perm("mailer.can_view_message_list"):
            base_queryset = Message.objects.all()
        else:
            base_queryset = Message.objects.filter(owner=user)

        # Формируем ключ кэша
        cache_key = f'message_list_{user.id}_{user.has_perm("mailer.can_view_message_list")}'

        # Получаем данные из кэша (список объектов, а не queryset)
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return cached_data

        # Выполняем запрос и сохраняем результат в кэш
        result = list(base_queryset)  # Преобразуем в список объектов
        cache.set(cache_key, result, 60 * 15)  # 15 минут
        return result


class MessageUpdateView(LoginRequiredMixin, UpdateView):
    """Класс для изменения Сообщения"""

    model = Message
    form_class = MessageForm
    template_name = "mailer/message_add.html"
    success_url = reverse_lazy("mailer:message_list")

    def get_form_class(self):
        user = self.request.user
        if user == self.object.owner:
            return MessageForm
        raise PermissionDenied


class MessageDeleteView(LoginRequiredMixin, DeleteView):
    """Класс для удаления Сообщения"""

    model = Message
    template_name = "mailer/message_confirm_delete.html"
    success_url = reverse_lazy("mailer:message_list")

    def dispatch(self, request, *args, **kwargs):
        self.object = self.get_object()

        if request.user == self.object.owner:
            return super().dispatch(request, *args, **kwargs)

        raise PermissionDenied


# Представления для Рассылок


class MailingCreateView(LoginRequiredMixin, CreateView):
    """Класс для добавления Рассылки"""

    model = Mailing
    form_class = MailingForm
    template_name = "mailer/mailing_add.html"
    success_url = reverse_lazy("mailer:mailing_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user  # Передаём пользователя в форму
        return kwargs

    def form_valid(self, form):
        mailing = form.save()
        user = self.request.user
        mailing.owner = user
        mailing.save()
        return super().form_valid(form)


@method_decorator(cache_page(60 * 15), name="dispatch")
class MailingDetailView(LoginRequiredMixin, DetailView):
    """Класс для детальной информации по Рассылке"""

    model = Mailing
    template_name = "mailer/mailing_detail.html"
    context_object_name = "mailing"


class MailingListView(LoginRequiredMixin, ListView):
    """Класс для просмотра списка всех Рассылок"""

    model = Mailing
    template_name = "mailer/mailing_list.html"
    context_object_name = "mailings"

    def get_queryset(self):
        user = self.request.user

        # Определяем базовый queryset
        if user.has_perm("mailer.can_view_mailing_list"):
            base_queryset = Mailing.objects.all()
        else:
            base_queryset = Mailing.objects.filter(owner=user)

        # Формируем ключ кэша
        cache_key = f'mailing_list_{user.id}_{user.has_perm("mailer.can_view_mailing_list")}'

        # Получаем данные из кэша (список объектов, а не queryset)
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return cached_data

        # Выполняем запрос и сохраняем результат в кэш
        result = list(base_queryset)  # Преобразуем в список объектов
        cache.set(cache_key, result, 60 * 15)  # 15 минут
        return result


class MailingUpdateView(LoginRequiredMixin, UpdateView):
    """Класс для изменения Рассылки"""

    model = Mailing
    form_class = MailingForm
    template_name = "mailer/mailing_add.html"
    success_url = reverse_lazy("mailer:mailing_list")

    def get_form_class(self):
        user = self.request.user
        if user == self.object.owner:
            return MailingForm
        raise PermissionDenied


class MailingDeleteView(LoginRequiredMixin, DeleteView):
    """Класс для удаления Рассылки"""

    model = Mailing
    template_name = "mailer/mailing_confirm_delete.html"
    success_url = reverse_lazy("mailer:mailing_list")

    def dispatch(self, request, *args, **kwargs):
        self.object = self.get_object()

        if request.user == self.object.owner:
            return super().dispatch(request, *args, **kwargs)

        raise PermissionDenied


class SendMailingView(LoginRequiredMixin, View):
    def post(self, request, mailing_id):
        try:
            mailing = Mailing.objects.get(id=mailing_id, owner=request.user)
        except Mailing.DoesNotExist:
            return JsonResponse({"success": False, "message": "Рассылка не найдена или недоступна"}, status=404)

        # Запускаем отправку
        success_count, failed_count, results = send_mailing(mailing)

        return JsonResponse(
            {"success": True, "message": f"Готово: {success_count} успехов, {failed_count} ошибок", "results": results}
        )


@method_decorator(csrf_exempt, name="dispatch")
class DisableMailingView(PermissionRequiredMixin, View):
    permission_required = "mailer.can_disable_mailing"

    def post(self, request, mailing_id):
        mailing = get_object_or_404(Mailing, id=mailing_id)
        mailing.is_active = False
        mailing.save()
        return JsonResponse({"status": "disabled"})


@method_decorator(csrf_exempt, name="dispatch")
class EnableMailingView(PermissionRequiredMixin, View):
    permission_required = "mailer.can_disable_mailing"

    def post(self, request, mailing_id):
        mailing = get_object_or_404(Mailing, id=mailing_id)
        mailing.is_active = True
        mailing.save()
        return JsonResponse({"status": "enabled"})
