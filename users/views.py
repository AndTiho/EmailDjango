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
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.tokens import default_token_generator
from django.shortcuts import render, redirect
from django.utils.http import urlsafe_base64_decode
from django.views import View
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.views import View
from django.contrib import messages

load_dotenv(override=True)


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
    return render(request, 'users/user_stats.html', context)


class PasswordResetRequestView(View):
    def get(self, request):
        return render(request, 'users/password_reset_request.html')

    def post(self, request):
        email = request.POST.get('email')
        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            messages.error(request, 'Пользователь с такой почтой не найден.')
            return redirect('password_reset_request')

        # Генерируем токен и uid
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))

        # Ссылка для сброса
        reset_link = request.build_absolute_uri(
            reverse('users:password_reset_confirm', kwargs={'uidb64': uid, 'token': token})
        )

        # Отправляем письмо
        send_mail(
            subject='Восстановление пароля',
            message=f'Перейдите по ссылке для смены пароля: {reset_link}',
            from_email=os.getenv("EMAIL_HOST_USER"),
            recipient_list=[email],
            fail_silently=False,
        )

        return redirect('users:password_reset_done')


class PasswordResetConfirmView(View):
    def get(self, request, uidb64, token):
        try:
            uid = urlsafe_base64_decode(uidb64).decode()
            user = CustomUser.objects.get(pk=uid)
        except (CustomUser.DoesNotExist, ValueError, TypeError, OverflowError):
            user = None

        if user is not None and default_token_generator.check_token(user, token):
            form = SetPasswordForm(user=user)
            return render(request, 'users/password_reset_confirm.html', {'form': form})
        else:
            return redirect('users:password_reset_done')

    def post(self, request, uidb64, token):
        try:
            uid = urlsafe_base64_decode(uidb64).decode()
            user = CustomUser.objects.get(pk=uid)
        except (CustomUser.DoesNotExist, ValueError, TypeError, OverflowError):
            user = None

        if user is not None and default_token_generator.check_token(user, token):
            form = SetPasswordForm(user=user, data=request.POST)
            if form.is_valid():
                form.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Пароль успешно изменён!")
                return redirect('users:password_reset_complete')
            else:
                messages.error(request, "Проверьте правильность введённых данных.")
                return render(request, 'users/password_reset_confirm.html', {'form': form})
        else:
            messages.error(request, "Ссылка для сброса пароля недействительна.")
            return redirect('users:password_reset_done')


class PasswordResetDoneView(View):
    def get(self, request):
        return render(request, 'users/password_reset_done.html')

class PasswordResetCompleteView(View):
    def get(self, request):
        return render(request, 'users/password_reset_complete.html')