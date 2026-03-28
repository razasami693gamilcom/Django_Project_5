from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    path('add/<int:booking_id>/', views.add_review_view, name='add_review'),
    path('provider/<int:provider_id>/', views.provider_reviews_view, name='provider_reviews'),
]
