from django.urls import path
from . import views

app_name = 'services'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('categories/', views.categories_view, name='categories'),
    path('categories/<int:category_id>/', views.category_detail_view, name='category_detail'),
    path('services/', views.service_list_view, name='service_list'),
    path('services/<int:service_id>/', views.service_detail_view, name='service_detail'),
    path('services/<int:service_id>/book/', views.book_service_view, name='book_service'),
    path('provider/<int:provider_id>/', views.provider_profile_view, name='provider_profile'),
    path('add-service/', views.add_service_view, name='add_service'),
    path('my-services/', views.my_services_view, name='my_services'),
]
