from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

app_name = 'mailer'

urlpatterns = [
    path('home/', views.HomeView.as_view(), name='home'),

    path('recipient/list/', views.RecipientListView.as_view(), name='recipient_list'),
    path('recipient/add/', views.RecipientCreateView.as_view(), name='recipient_add'),
    path('recipient/update/<int:pk>/', views.RecipientUpdateView.as_view(), name='recipient_update'),
    path('recipient/detail/<int:pk>/', views.RecipientDetailView.as_view(), name='recipient_detail'),
    path('recipient/delete/<int:pk>/', views.RecipientDeleteView.as_view(), name='recipient_delete'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
