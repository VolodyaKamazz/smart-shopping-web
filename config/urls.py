from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("", include("favorites.urls")),
    path("", include("reviews.urls")),
    path("", include("search.urls")),
]
