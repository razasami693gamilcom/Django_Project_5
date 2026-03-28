from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'provider', 'rating_display', 'created_at')
    search_fields = ('customer__name', 'provider__name', 'booking__service__title')
    list_filter = ('rating', 'created_at')
    readonly_fields = ('created_at', 'customer', 'provider', 'booking')

    fieldsets = (
        ('Booking & Users', {
            'fields': ('booking', 'customer', 'provider')
        }),
        ('Review', {
            'fields': ('rating', 'comment')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

    def rating_display(self, obj):
        """Display rating with stars."""
        stars = '⭐' * obj.rating
        return f"{stars} {obj.rating}/5"

    rating_display.short_description = 'Rating'

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Only show relevant reviews
        if not request.user.is_superuser:
            if request.user.role == 'customer':
                qs = qs.filter(customer=request.user)
            elif request.user.role == 'provider':
                qs = qs.filter(provider=request.user)
        return qs
