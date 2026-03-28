from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import F, Sum
from django.shortcuts import redirect, render, get_object_or_404
from django.utils.http import url_has_allowed_host_and_scheme

from bookings.models import Booking
from services.models import Service
from .forms import UserLoginForm, UserSignupForm, ProviderProfileForm, CustomerProfileForm
from .models import User


def signup_view(request):
    """Allow new users to sign up."""

    if request.user.is_authenticated:
        return redirect('users:dashboard')

    if request.method == 'POST':
        form = UserSignupForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            if user.role == User.RoleChoices.PROVIDER:
                user.is_active = False
                user.save()
                messages.success(request, 'Provider account created and pending approval. Please wait for admin approval.')
                return redirect('users:login')

            user.is_active = True
            user.save()
            login(request, user)
            messages.success(request, 'Welcome! Your account has been created.')
            return redirect('users:dashboard')
    else:
        form = UserSignupForm()

    return render(request, 'users/signup.html', {'form': form})


def login_view(request):
    """Log users in and redirect based on their role."""

    if request.user.is_authenticated:
        return redirect('users:dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.name}!')

            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                return redirect(next_url)

            return redirect('users:dashboard')
    else:
        form = UserLoginForm()

    return render(request, 'users/login.html', {'form': form})


@login_required
def logout_view(request):
    """Log the user out and take them to the login screen."""

    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('users:login')


def admin_required(fn):
    """Decorator ensuring only admin users can access this view."""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != User.RoleChoices.ADMIN:
            messages.error(request, 'Admin access required.')
            return redirect('users:dashboard')
        return fn(request, *args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper


@login_required
def dashboard_view(request):
    """Redirect users to the appropriate dashboard based on their role."""

    if request.user.role == User.RoleChoices.ADMIN:
        template_name = 'users/admin_dashboard.html'
        total_revenue = Booking.objects.filter(status='completed').aggregate(total=Sum(F('service__price')))['total'] or 0
        context = {
            'total_users': User.objects.count(),
            'total_providers': User.objects.filter(role='provider').count(),
            'total_customers': User.objects.filter(role='customer').count(),
            'total_services': Service.objects.count(),
            'total_bookings': Booking.objects.count(),
            'total_revenue': total_revenue,
            'pending_bookings': Booking.objects.filter(status='pending').count(),
            'pending_providers': User.objects.filter(role='provider', is_active=False).count(),
        }

    elif request.user.role == User.RoleChoices.PROVIDER:
        template_name = 'users/provider_dashboard.html'

        provider_fields = ['experience', 'skills', 'location', 'availability', 'cnic_upload', 'certificate_upload']
        profile_complete = all(bool(getattr(request.user, f)) for f in provider_fields)
        
        # Get review count
        from reviews.models import Review
        total_reviews = Review.objects.filter(provider=request.user).count()

        context = {
            'profile_complete': profile_complete,
            'missing_profile_fields': [f for f in provider_fields if not getattr(request.user, f)],
            'total_services': request.user.services.count(),
            'active_services': request.user.services.filter(status='active').count(),
            'recent_bookings': Booking.objects.filter(provider=request.user).order_by('-created_at')[:5],
            'pending_bookings': Booking.objects.filter(provider=request.user, status='pending').count(),
            'total_reviews': total_reviews,
        }

    else:
        template_name = 'users/customer_dashboard.html'
        context = {
            'recent_bookings': request.user.bookings.all().order_by('-created_at')[:5],
            'pending_bookings': request.user.bookings.filter(status='pending').count(),
            'completed_bookings': request.user.bookings.filter(status='completed').count(),
        }

    return render(request, template_name, context)


@admin_required
def manage_users_view(request):
    """Admin page for viewing all users."""
    users = User.objects.order_by('-created_at')
    return render(request, 'users/manage_users.html', {'users': users})


@admin_required
def manage_providers_view(request):
    """Admin page for viewing and approving providers."""
    providers = User.objects.filter(role=User.RoleChoices.PROVIDER).order_by('-created_at')
    return render(request, 'users/manage_providers.html', {'providers': providers})


@admin_required
def approve_provider_view(request, provider_id):
    provider = get_object_or_404(User, id=provider_id, role=User.RoleChoices.PROVIDER)
    provider.is_active = True
    provider.save(update_fields=['is_active'])
    messages.success(request, f'{provider.name} is now approved and active.')
    return redirect('users:manage_providers')


@admin_required
def toggle_provider_status_view(request, provider_id):
    provider = get_object_or_404(User, id=provider_id, role=User.RoleChoices.PROVIDER)
    provider.is_active = not provider.is_active
    provider.save(update_fields=['is_active'])
    status_text = 'active' if provider.is_active else 'inactive'
    messages.success(request, f'{provider.name} status set to {status_text}.')
    return redirect('users:manage_providers')


@admin_required
def manage_services_view(request):
    services = Service.objects.select_related('provider', 'category').order_by('-created_at')
    return render(request, 'users/manage_services.html', {'services': services})


@admin_required
def toggle_service_status_view(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    service.status = 'inactive' if service.status == 'active' else 'active'
    service.save(update_fields=['status'])
    messages.success(request, f'Service "{service.title}" is now {service.status}.')
    return redirect('users:manage_services')


@admin_required
def delete_service_view(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    service.delete()
    messages.success(request, f'Service "{service.title}" was deleted successfully.')
    return redirect('users:manage_services')


@admin_required
def manage_bookings_view(request):
    bookings = Booking.objects.select_related('service', 'customer', 'provider').order_by('-created_at')
    return render(request, 'users/manage_bookings.html', {'bookings': bookings})


@admin_required
def update_booking_status_view(request, booking_id):
    if request.method != 'POST':
        messages.error(request, 'Invalid request type.')
        return redirect('users:manage_bookings')

    booking = get_object_or_404(Booking, id=booking_id)
    new_status = request.POST.get('new_status')
    if new_status not in dict(Booking.STATUS_CHOICES):
        messages.error(request, 'Invalid booking status.')
        return redirect('users:manage_bookings')

    booking.status = new_status
    booking.save(update_fields=['status'])
    messages.success(request, f'Booking #{booking.id} status updated to {booking.status}.')
    return redirect('users:manage_bookings')


@login_required
def provider_profile_view(request):
    """Allow providers to update their profile."""

    if request.user.role != User.RoleChoices.PROVIDER:
        messages.error(request, 'Access denied.')
        return redirect('users:dashboard')

    if request.method == 'POST':
        form = ProviderProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('users:provider_profile')
    else:
        form = ProviderProfileForm(instance=request.user)

    return render(request, 'users/provider_profile.html', {'form': form})


@login_required
def customer_profile_view(request):
    """Allow customers to update their profile."""

    if request.user.role != User.RoleChoices.CUSTOMER:
        messages.error(request, 'Access denied.')
        return redirect('users:dashboard')

    if request.method == 'POST':
        form = CustomerProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('users:customer_profile')
    else:
        form = CustomerProfileForm(instance=request.user)

    return render(request, 'users/customer_profile.html', {'form': form})
