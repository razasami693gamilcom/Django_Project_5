from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count, Q
from bookings.models import Booking
from .models import Review
from .forms import ReviewForm


@login_required
def add_review_view(request, booking_id):
    """Allow customers to write a review for a completed booking."""
    booking = get_object_or_404(Booking, id=booking_id)

    # Check if user is the customer and booking is completed
    if request.user != booking.customer:
        messages.error(request, 'Access denied.')
        return redirect('bookings:booking_list')

    if booking.status != 'completed':
        messages.error(request, 'You can only review completed bookings.')
        return redirect('bookings:booking_detail', booking_id=booking.id)

    # Check if review already exists
    if hasattr(booking, 'review'):
        messages.info(request, 'You have already reviewed this booking.')
        return redirect('bookings:booking_detail', booking_id=booking.id)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.booking = booking
            review.customer = request.user
            review.provider = booking.provider
            review.save()

            # Update provider rating
            update_provider_rating(booking.provider)

            messages.success(request, 'Thank you! Your review has been posted successfully.')
            return redirect('bookings:booking_detail', booking_id=booking.id)
    else:
        form = ReviewForm()

    context = {
        'booking': booking,
        'form': form,
    }
    return render(request, 'reviews/add_review.html', context)


@login_required
def provider_reviews_view(request, provider_id):
    """View all reviews for a provider."""
    from users.models import User
    provider = get_object_or_404(User, id=provider_id, role='provider')

    reviews = Review.objects.filter(provider=provider).select_related(
        'customer', 'booking', 'booking__service'
    )

    # Calculate statistics
    stats = reviews.aggregate(
        avg_rating=Avg('rating'),
        total_reviews=Count('id'),
        five_star=Count('id', filter=models.Q(rating=5)),
        four_star=Count('id', filter=models.Q(rating=4)),
        three_star=Count('id', filter=models.Q(rating=3)),
        two_star=Count('id', filter=models.Q(rating=2)),
        one_star=Count('id', filter=models.Q(rating=1)),
    )

    context = {
        'provider': provider,
        'reviews': reviews,
        'stats': stats,
    }
    return render(request, 'reviews/provider_reviews.html', context)


def update_provider_rating(provider):
    """Update provider's average rating based on their reviews."""
    avg_rating = Review.objects.filter(provider=provider).aggregate(
        Avg('rating')
    )['rating__avg']

    if avg_rating:
        provider.rating = round(avg_rating, 1)
    else:
        provider.rating = 0

    provider.save()


def get_provider_stats(provider):
    """Get provider review statistics."""
    from django.db.models import Q
    reviews = Review.objects.filter(provider=provider)

    stats = {
        'avg_rating': reviews.aggregate(Avg('rating'))['rating__avg'] or 0,
        'total_reviews': reviews.count(),
        'five_star': reviews.filter(rating=5).count(),
        'four_star': reviews.filter(rating=4).count(),
        'three_star': reviews.filter(rating=3).count(),
        'two_star': reviews.filter(rating=2).count(),
        'one_star': reviews.filter(rating=1).count(),
    }

    stats['avg_rating'] = round(stats['avg_rating'], 1)
    return stats
