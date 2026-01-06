from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.views.generic import ListView, DetailView, TemplateView
from django.db.models import Q
from django.shortcuts import get_object_or_404

from .models import Recipient, Message, Mailing
from mailer.forms import RecipientForm, MessageForm, MailingForm
from .services import send_mailing


class HomeView(TemplateView):
    template_name = 'mailer/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        now = timezone.now()

        # 1. Общее количество рассылок
        context['total_mailings'] = Mailing.objects.count()

        # 2. Активные рассылки: время в диапазоне И статус «Запущена»
        context['active_mailings'] = Mailing.objects.filter(
            Q(start_time__lte=now) & Q(end_time__gte=now)
        ).count()

        # 3. Уникальные получатели
        context['total_recipients'] = Recipient.objects.count()

        return context

# Представления для Recipient

class RecipientCreateView(CreateView, LoginRequiredMixin):
    """Класс для добавления Клиента"""
    model = Recipient
    form_class = RecipientForm
    template_name = 'mailer/recipient_add.html'
    success_url = reverse_lazy('mailer:recipient_list')

    def form_valid(self, form):
        recipient = form.save()
        user = self.request.user
        recipient.owner = user
        recipient.save()
        return super().form_valid(form)


class RecipientDetailView(DetailView):
    """Класс для детальной информации по Клиенту"""
    model = Recipient
    template_name = 'mailer/recipient_detail.html'
    context_object_name = 'recipient'


class RecipientListView(ListView):
    """Класс для просмотра списка всех Клиентов"""
    model = Recipient
    template_name = 'mailer/recipient_list.html'
    context_object_name = 'recipients'


class RecipientUpdateView(UpdateView):
    """ Класс для изменения информации о Клиенте"""
    model = Recipient
    form_class = RecipientForm
    template_name = 'mailer/recipient_add.html'
    success_url = reverse_lazy('mailer:recipient_list')


class RecipientDeleteView(DeleteView):
    """Класс для удаления Клиента"""
    model = Recipient
    template_name = 'mailer/recipient_confirm_delete.html'
    success_url = reverse_lazy('mailer:recipient_list')

# Представления для Message

class MessageCreateView(CreateView):
    """Класс для добавления Сообщения"""
    model = Message
    form_class = MessageForm
    template_name = 'mailer/message_add.html'
    success_url = reverse_lazy('mailer:message_list')


class MessageDetailView(DetailView):
    """Класс для детальной информации по Сообщению"""
    model = Message
    template_name = 'mailer/message_detail.html'
    context_object_name = 'message'


class MessageListView(ListView):
    """Класс для просмотра списка всех Сообщений"""
    model = Message
    template_name = 'mailer/message_list.html'
    context_object_name = 'messages'


class MessageUpdateView(UpdateView):
    """ Класс для изменения Сообщения"""
    model = Message
    form_class = MessageForm
    template_name = 'mailer/message_add.html'
    success_url = reverse_lazy('mailer:message_list')


class MessageDeleteView(DeleteView):
    """Класс для удаления Сообщения"""
    model = Message
    template_name = 'mailer/message_confirm_delete.html'
    success_url = reverse_lazy('mailer:message_list')

# Представления для Рассылок

class MailingCreateView(CreateView):
    """Класс для добавления Рассылки"""
    model = Mailing
    form_class = MailingForm
    template_name = 'mailer/mailing_add.html'
    success_url = reverse_lazy('mailer:mailing_list')

class MailingDetailView(DetailView):
    """Класс для детальной информации по Рассылке"""
    model = Mailing
    template_name = 'mailer/mailing_detail.html'
    context_object_name = 'mailing'

class MailingListView(ListView):
    """Класс для просмотра списка всех Рассылок"""
    model = Mailing
    template_name = 'mailer/mailing_list.html'
    context_object_name = 'mailings'

class MailingUpdateView(UpdateView):
    """ Класс для изменения Рассылки"""
    model = Mailing
    form_class = MailingForm
    template_name = 'mailer/mailing_add.html'
    success_url = reverse_lazy('mailer:mailing_list')

class MailingDeleteView(DeleteView):
    """Класс для удаления Рассылки"""
    model = Mailing
    template_name = 'mailer/mailing_confirm_delete.html'
    success_url = reverse_lazy('mailer:mailing_list')


class SendMailingView(View):
    def post(self, request, mailing_id):
        try:
            mailing = Mailing.objects.get(id=mailing_id)
        except Mailing.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Рассылка не найдена'
            }, status=404)

        # Запуск отправки
        success_count, failed_count, results = send_mailing(mailing)

        return JsonResponse({
            'success': True,
            'message': f'Отправка завершена: {success_count} успехов, {failed_count} ошибок',
            'results': results
        })


