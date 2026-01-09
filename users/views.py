import os
import secrets

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy, reverse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import DetailView, ListView
from django.views.generic.edit import CreateView, UpdateView
from dotenv import load_dotenv
from config.settings import EMAIL_HOST_USER

from .forms import CustomUserCreationForm, CustomUserUpdateForm
from django.core.mail import send_mail

from .models import CustomUser

load_dotenv(override=True)


class RegisterView(CreateView):
    template_name = 'users/register.html'
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('mailer:home')

    def form_valid(self, form):
        user = form.save()
        user.is_active = False
        token = secrets.token_hex(16)
        user.token = token
        user.save()
        host = self.request.get_host()
        url = f"http://{host}/users/email-confirm/{token}/"
        send_mail(
            subject='Подтверждение почты',
            message=f"Привет. перейди по ссылке для подтверждения почты {url}.",
            from_email=EMAIL_HOST_USER,
            recipient_list=[user.email],
        )
        return super().form_valid(form)

def email_verification(request, token):
    user = get_object_or_404(CustomUser, token=token)
    user.is_active = True
    user.save()
    return redirect(reverse('users:login'))


class CustomUserDetailView(DetailView):
    model = CustomUser
    template_name = 'users/profile_detail.html'
    context_object_name = 'profile'


class CustomUserUpdateView(UpdateView):
    model = CustomUser
    form_class = CustomUserUpdateForm  # Используем новую форму
    template_name = 'users/profile_update.html'

    def get_success_url(self):
        return reverse_lazy('users:profile_detail', kwargs={'pk': self.object.pk})


class CustomLoginView(LoginView):
    template_name = 'users/login.html'

    def get_success_url(self):
        if self.request.user.is_superuser:
            return reverse_lazy('admin:index')
        return reverse_lazy('mailer:home')

class CustomUserListView(ListView):
    """Класс для просмотра списка всех Пользователей"""
    model = CustomUser
    template_name = 'users/user_list.html'
    context_object_name = 'users'

    def get_queryset(self):
        user = self.request.user

        if user.has_perm('users.can_view_user_list'):
            return CustomUser.objects.all()
        else:
            raise PermissionDenied


@method_decorator(csrf_exempt, name='dispatch')
class BlockUserView(PermissionRequiredMixin, View):
    permission_required = 'users.can_block_user'

    def post(self, request, user_id):
        user = get_object_or_404(CustomUser, id=user_id)
        user.is_active = False
        user.save()
        return JsonResponse({'status': 'blocked'})


@method_decorator(csrf_exempt, name='dispatch')
class UnblockUserView(PermissionRequiredMixin, View):
    permission_required = 'users.can_block_user'

    def post(self, request, user_id):
        user = get_object_or_404(CustomUser, id=user_id)
        user.is_active = True
        user.save()
        return JsonResponse({'status': 'unblocked'})


@login_required  # Только для авторизованных (опционально)
def user_stats(request, pk):
    user = get_object_or_404(CustomUser, pk=pk)
    context = {'user': user}
    return render(request, 'users/user_stats.html', context)  # ← важно: 'users/'