from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('', views.booking_list_view, name='booking_list'),
    path('<int:booking_id>/', views.booking_detail_view, name='booking_detail'),
    path('<int:booking_id>/accept/', views.accept_booking_view, name='accept_booking'),
    path('<int:booking_id>/reject/', views.reject_booking_view, name='reject_booking'),
    path('<int:booking_id>/complete/', views.complete_booking_view, name='complete_booking'),
]