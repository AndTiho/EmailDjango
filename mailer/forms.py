from django import forms

from .models import Mailing, Message, Recipient


class RecipientForm(forms.ModelForm):
    class Meta:
        model = Recipient
        fields = [
            "email",
            "full_name",
            "comment",
        ]

    def __init__(self, *args, **kwargs):
        super(RecipientForm, self).__init__(*args, **kwargs)

        self.fields["email"].widget.attrs.update({"class": "form-control", "placeholder": "Введите почту Клиента"})

        self.fields["full_name"].widget.attrs.update({"class": "form-control", "placeholder": "Введите ФИО Клиента"})

        self.fields["comment"].widget.attrs.update(
            {"class": "form-control", "placeholder": "Оставьте комментарий о Клиенте"}
        )


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ["theme", "text"]

    def __init__(self, *args, **kwargs):
        super(MessageForm, self).__init__(*args, **kwargs)

        self.fields["theme"].widget.attrs.update({"class": "form-control", "placeholder": "Введите тему сообщения"})

        self.fields["text"].widget.attrs.update({"class": "form-control", "placeholder": "Введите текст сообщения"})


class MailingForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)  # Получаем пользователя из kwargs
        super().__init__(*args, **kwargs)

        if user:
            # Фильтруем получателей (только свои)
            self.fields["recipients"].queryset = Recipient.objects.filter(owner=user)
            # Фильтруем сообщения (только свои)
            self.fields["message"].queryset = Message.objects.filter(owner=user)

    class Meta:
        model = Mailing
        fields = ["start_time", "end_time", "message", "recipients"]
        widgets = {
            "start_time": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "end_time": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
