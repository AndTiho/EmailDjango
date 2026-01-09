from django import forms
from django.utils import timezone

from .models import Recipient, Message, Mailing


class RecipientForm(forms.ModelForm):
    class Meta:
        model = Recipient
        fields = ['email', 'full_name', 'comment', ]

    def __init__(self, *args, **kwargs):
        super(RecipientForm, self).__init__(*args, **kwargs)

        self.fields['email'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Введите почту Клиента'
        })

        self.fields['full_name'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Введите ФИО Клиента'
        })

        self.fields['comment'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Оставьте комментарий о Клиенте'
        })

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['theme', 'text']

    def __init__(self, *args, **kwargs):
        super(MessageForm, self).__init__(*args, **kwargs)

        self.fields['theme'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Введите тему сообщения'
        })

        self.fields['text'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Введите текст сообщения'
        })


class MailingForm(forms.ModelForm):
    class Meta:
        model = Mailing
        fields = ['start_time', 'end_time', 'message', 'recipients']
        widgets = {
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    # def clean(self):
    #     cleaned_data = super().clean()
    #     start_time = cleaned_data.get('start_time')
    #     end_time = cleaned_data.get('end_time')
    #
    #     if start_time and start_time < timezone.now():
    #         self.add_error('start_time', 'Дата начала не может быть в прошлом.')
    #     if start_time and end_time and start_time >= end_time:
    #         self.add_error('end_time', 'Дата начала должна быть раньше даты окончания.')
    #     return cleaned_data