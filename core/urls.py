from django.contrib import admin
from django.urls import path, include
from accounts.views import root_view

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", root_view, name="root"),
    path("accounts/", include("accounts.urls")),
]
