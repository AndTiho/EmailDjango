from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
                  path("admin/", admin.site.urls),
                  path('mailer/', include('mailer.urls', namespace='mailer')),
                  # path('users/', include('users.urls', namespace='users')),
                  # path('accounts/', include('users.urls')),
              ] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
