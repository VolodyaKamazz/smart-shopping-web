from django.urls import path

from . import views

app_name = "reviews"
urlpatterns = [
    path("offers/<int:offer_id>/reviews/", views.offer_reviews, name="offer"),
]
