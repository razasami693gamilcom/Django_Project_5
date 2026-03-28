from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import Booking


@login_required
def booking_list_view(request):
    """View booking history for customers and providers."""
    if request.user.role == 'customer':
        bookings = request.user.bookings.all()
    elif request.user.role == 'provider':
        bookings = request.user.provided_bookings.all()
    else:
        bookings = Booking.objects.all()

    context = {
        'bookings': bookings,
    }
    return render(request, 'bookings/booking_list.html', context)


@login_required
def booking_detail_view(request, booking_id):
    """View detailed information about a booking."""
    booking = get_object_or_404(Booking, id=booking_id)

    # Check permissions
    if request.user.role == 'customer' and booking.customer != request.user:
        messages.error(request, 'Access denied.')
        return redirect('bookings:booking_list')
    elif request.user.role == 'provider' and booking.provider != request.user:
        messages.error(request, 'Access denied.')
        return redirect('bookings:booking_list')

    context = {
        'booking': booking,
    }
    return render(request, 'bookings/booking_detail.html', context)


@login_required
@require_POST
def accept_booking_view(request, booking_id):
    """Provider accepts a booking."""
    if request.user.role != 'provider':
        return JsonResponse({'success': False, 'message': 'Only providers can accept bookings'}, status=403)

    booking = get_object_or_404(Booking, id=booking_id, provider=request.user)

    if booking.status != 'pending':
        return JsonResponse({'success': False, 'message': 'Booking is not pending'}, status=400)

    booking.status = 'accepted'
    booking.save()

    messages.success(request, f'Booking for {booking.service.title} accepted.')
    return JsonResponse({'success': True, 'message': 'Booking accepted successfully!'})


@login_required
@require_POST
def reject_booking_view(request, booking_id):
    """Provider rejects a booking."""
    if request.user.role != 'provider':
        return JsonResponse({'success': False, 'message': 'Only providers can reject bookings'}, status=403)

    booking = get_object_or_404(Booking, id=booking_id, provider=request.user)

    if booking.status != 'pending':
        return JsonResponse({'success': False, 'message': 'Booking is not pending'}, status=400)

    booking.status = 'cancelled'
    booking.save()

    messages.success(request, f'Booking for {booking.service.title} rejected.')
    return JsonResponse({'success': True, 'message': 'Booking rejected successfully!'})


@login_required
@require_POST
def complete_booking_view(request, booking_id):
    """Provider marks booking as completed."""
    if request.user.role != 'provider':
        return JsonResponse({'success': False, 'message': 'Only providers can complete bookings'}, status=403)

    booking = get_object_or_404(Booking, id=booking_id, provider=request.user)

    if booking.status != 'in_progress':
        return JsonResponse({'success': False, 'message': 'Booking is not in progress'}, status=400)

    booking.status = 'completed'
    booking.save()

    messages.success(request, f'Booking for {booking.service.title} completed.')
    return JsonResponse({'success': True, 'message': 'Booking completed successfully!'})
