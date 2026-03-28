from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Avg, Count
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

from .models import Service, Category
from .forms import ServiceForm
from .filters import ServiceFilter
from bookings.models import Booking
from users.models import User


def home_view(request):
    """Home page with featured services and categories."""
    categories = Category.objects.all()
    pakistan_locations = [choice[0] for choice in User.PAKISTAN_LOCATION_CHOICES]
    featured_services = Service.objects.filter(status='active', provider__location__in=pakistan_locations, provider__is_active=True).order_by('-rating')[:6]
    recent_services = Service.objects.filter(status='active', provider__location__in=pakistan_locations, provider__is_active=True).order_by('-created_at')[:8]
    
    context = {
        'categories': categories,
        'featured_services': featured_services,
        'recent_services': recent_services,
        'total_services': Service.objects.filter(status='active', provider__location__in=pakistan_locations).count(),
        'total_categories': categories.count(),
    }
    
    return render(request, 'services/home.html', context)


def categories_view(request):
    """View all service categories."""
    categories = Category.objects.prefetch_related('services').all()
    
    context = {
        'categories': categories,
        'total_categories': categories.count(),
    }
    
    return render(request, 'services/categories.html', context)


def category_detail_view(request, category_id):
    """View services in a specific category with filters."""
    category = get_object_or_404(Category, id=category_id)
    pakistan_locations = [choice[0] for choice in User.PAKISTAN_LOCATION_CHOICES]
    services = category.services.filter(status='active', provider__location__in=pakistan_locations, provider__is_active=True).select_related('provider')

    # Apply filters (excluding category since we're already filtering by it)
    service_filter = ServiceFilter(request.GET, queryset=services)
    service_filter.form.fields.pop('category', None)  # Remove category filter since we're in a specific category

    # Get filtered services
    filtered_services = service_filter.qs

    # Pagination
    page = request.GET.get('page', 1)
    paginator = Paginator(filtered_services, 12)

    try:
        services_page = paginator.page(page)
    except PageNotAnInteger:
        services_page = paginator.page(1)
    except EmptyPage:
        services_page = paginator.page(paginator.num_pages)

    context = {
        'category': category,
        'services': services_page,
        'filter': service_filter,
        'paginator': paginator,
        'is_paginated': services_page.has_other_pages(),
        'page_obj': services_page,
        'service_count': paginator.count,
    }

    return render(request, 'services/category_detail.html', context)


def service_list_view(request):
    """Search and filter services with pagination."""
    # Get all active Pakistan services
    pakistan_locations = [choice[0] for choice in User.PAKISTAN_LOCATION_CHOICES]
    services = Service.objects.filter(status='active', provider__location__in=pakistan_locations, provider__is_active=True).select_related('category', 'provider')

    # Apply filters
    service_filter = ServiceFilter(request.GET, queryset=services)

    # Get filtered services
    filtered_services = service_filter.qs

    # Pagination
    page = request.GET.get('page', 1)
    paginator = Paginator(filtered_services, 12)  # 12 services per page

    try:
        services_page = paginator.page(page)
    except PageNotAnInteger:
        services_page = paginator.page(1)
    except EmptyPage:
        services_page = paginator.page(paginator.num_pages)

    # Get all categories for filter dropdown
    categories = Category.objects.all()

    context = {
        'services': services_page,
        'filter': service_filter,
        'categories': categories,
        'paginator': paginator,
        'is_paginated': services_page.has_other_pages(),
        'page_obj': services_page,
    }

    return render(request, 'services/service_list.html', context)


def service_detail_view(request, service_id):
    """View detailed information about a service."""
    service = get_object_or_404(Service, id=service_id, status='active', provider__is_active=True)
    related_services = Service.objects.filter(
        category=service.category,
        status='active'
    ).exclude(id=service_id)[:5]
    
    # Check if user has booked this service
    user_booking = None
    if request.user.is_authenticated:
        user_booking = service.bookings.filter(customer=request.user).first()
    
    context = {
        'service': service,
        'related_services': related_services,
        'user_booking': user_booking,
    }
    
    return render(request, 'services/service_detail.html', context)


@login_required
@require_POST
def book_service_view(request, service_id):
    """Book a service (AJAX)."""
    if request.user.role != 'customer':
        return JsonResponse({'success': False, 'message': 'Only customers can book services'}, status=403)
    
    service = get_object_or_404(Service, id=service_id)
    date = request.POST.get('date')
    time = request.POST.get('time')
    address = request.POST.get('address', '')
    
    if not date or not time:
        return JsonResponse({'success': False, 'message': 'Please select date and time'})

    # Enforce Pakistan location in address
    if address and 'pakistan' not in address.lower():
        address = address.strip() + ', Pakistan'

    try:
        booking = Booking.objects.create(
            service=service,
            customer=request.user,
            provider=service.provider,
            date=date,
            time=time,
            address=address,
        )
        
        messages.success(request, f'Service "{service.title}" booked successfully!')
        return JsonResponse({
            'success': True,
            'message': 'Booking successful!',
            'booking_id': booking.id,
            'redirect': f'/bookings/{booking.id}/'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)


@login_required
def add_service_view(request):
    """Allow providers to add new services."""

    if request.user.role != 'provider':
        messages.error(request, 'Access denied.')
        return redirect('users:dashboard')

    warning_message = None

    if request.method == 'POST':
        form = ServiceForm(request.POST, request.FILES)
        if form.is_valid():
            service = form.save(commit=False)
            service.provider = request.user
            service.save()
            
            # Show warning if form had title-category mismatch
            if hasattr(form, 'warning_message'):
                messages.warning(request, form.warning_message)
            
            messages.success(request, 'Service added successfully.')
            return redirect('services:my_services')
        else:
            # Pass warning message if it exists (form didn't validate)
            if hasattr(form, 'warning_message'):
                warning_message = form.warning_message
    else:
        form = ServiceForm()

    return render(request, 'services/add_service.html', {
        'form': form,
        'warning_message': warning_message
    })


@login_required
def my_services_view(request):
    """Show services for the logged-in provider."""

    if request.user.role != 'provider':
        messages.error(request, 'Access denied.')
        return redirect('users:dashboard')

    services = Service.objects.filter(provider=request.user).order_by('-created_at')

    context = {
        'services': services,
    }

    return render(request, 'services/my_services.html', context)


def provider_profile_view(request, provider_id):
    """Public provider profile view - shows provider info and their services."""
    provider = get_object_or_404(User, id=provider_id, role='provider', is_active=True)
    
    # Get provider's services and stats
    pakistan_locations = [choice[0] for choice in User.PAKISTAN_LOCATION_CHOICES]
    services = Service.objects.filter(
        provider=provider,
        status='active',
        provider__location__in=pakistan_locations,
    ).order_by('-rating')
    
    # Get stats
    total_services = services.count()
    completed_bookings = Booking.objects.filter(
        provider=provider, 
        status='completed'
    ).count()
    
    # Calculate average rating from bookings/reviews
    avg_rating = provider.rating
    
    # Get reviews for this provider
    from reviews.models import Review
    reviews = Review.objects.filter(provider=provider).order_by('-created_at')
    
    # Get review stats
    total_reviews = reviews.count()
    avg_rating_calc = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    
    stats = {
        'total_reviews': total_reviews,
        'avg_rating': round(avg_rating_calc, 1) if avg_rating_calc else 0,
        'one_star_count': reviews.filter(rating=1).count(),
        'two_star_count': reviews.filter(rating=2).count(),
        'three_star_count': reviews.filter(rating=3).count(),
        'four_star_count': reviews.filter(rating=4).count(),
        'five_star_count': reviews.filter(rating=5).count(),
    }
    
    # Create star distribution list for template
    star_distribution = [
        (5, stats['five_star_count']),
        (4, stats['four_star_count']),
        (3, stats['three_star_count']),
        (2, stats['two_star_count']),
        (1, stats['one_star_count']),
    ]
    
    # Update avg_rating from calculation
    if avg_rating_calc:
        avg_rating = round(avg_rating_calc, 1)
    
    # Split skills into list for template
    skills_list = []
    if provider.skills:
        skills_list = [skill.strip() for skill in provider.skills.split(',') if skill.strip()]
    
    context = {
        'provider': provider,
        'services': services,
        'total_services': total_services,
        'completed_bookings': completed_bookings,
        'avg_rating': avg_rating or 0,
        'skills_list': skills_list,
        'reviews': reviews,
        'stats': stats,
        'star_distribution': star_distribution,
    }
    
    return render(request, 'services/provider_profile.html', context)
