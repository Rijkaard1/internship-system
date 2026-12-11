from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('', include('internships.urls')),
    path('api-auth/', include('rest_framework.urls')),  # DRF Browsable API Login
]