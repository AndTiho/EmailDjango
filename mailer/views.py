from django.urls import reverse_lazy
from django.views import View
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.views.generic import ListView, DetailView, TemplateView

from .models import Recipient
from mailer.forms import RecipientForm

class HomeView(TemplateView):
    """Контролер для отображения Главной страницы"""
    template_name = 'mailer/home.html'

class RecipientCreateView(CreateView):
    """Класс для добавления Клиента"""
    model = Recipient
    form_class = RecipientForm
    template_name = 'mailer/recipient_add.html'
    success_url = reverse_lazy('mailer:recipient_list')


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
    template_name = 'mailer/recipient_delete.html'
    success_url = reverse_lazy('mailer:recipient_list')


