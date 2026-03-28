from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('service', 'customer', 'provider', 'status', 'date', 'time', 'created_at')
    search_fields = ('service__title', 'customer__name', 'provider__name')
    list_filter = ('status', 'date', 'created_at')
    readonly_fields = ('created_at',)
    fieldsets = (
        ('Service & Users', {
            'fields': ('service', 'customer', 'provider')
        }),
        ('Booking Details', {
            'fields': ('date', 'time', 'address')
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Only show relevant bookings
        if not request.user.is_superuser:
            if request.user.role == 'customer':
                qs = qs.filter(customer=request.user)
            elif request.user.role == 'provider':
                qs = qs.filter(provider=request.user)
        return qs
