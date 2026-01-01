from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

app_name = 'mailer'

urlpatterns = [
    path('home/', views.HomeView.as_view(), name='home'),
    path('recipient/list/', views.RecipientListView.as_view(), name='recipient_list'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
