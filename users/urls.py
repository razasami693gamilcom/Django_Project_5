from django.urls import path

from . import views

app_name = 'users'

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('admin/users/', views.manage_users_view, name='manage_users'),
    path('admin/providers/', views.manage_providers_view, name='manage_providers'),
    path('admin/providers/<int:provider_id>/approve/', views.approve_provider_view, name='approve_provider'),
    path('admin/providers/<int:provider_id>/toggle/', views.toggle_provider_status_view, name='toggle_provider_status'),

    path('admin/services/', views.manage_services_view, name='manage_services'),
    path('admin/services/<int:service_id>/toggle/', views.toggle_service_status_view, name='toggle_service_status'),
    path('admin/services/<int:service_id>/delete/', views.delete_service_view, name='delete_service'),

    path('admin/bookings/', views.manage_bookings_view, name='manage_bookings'),
    path('admin/bookings/<int:booking_id>/status/', views.update_booking_status_view, name='update_booking_status'),

    path('provider/profile/', views.provider_profile_view, name='provider_profile'),
    path('customer/profile/', views.customer_profile_view, name='customer_profile'),
]
