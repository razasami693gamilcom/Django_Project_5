from django.contrib import admin
from .models import Category, Service


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'services_count', 'created_at')
    search_fields = ('name', 'description')
    list_filter = ('created_at',)
    fields = ('name', 'description', 'icon', 'image')

    def services_count(self, obj):
        return obj.services.count()
    services_count.short_description = 'Total Services'


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'provider', 'price', 'rating', 'status', 'created_at')
    search_fields = ('title', 'description', 'provider__name')
    list_filter = ('category', 'status', 'created_at')
    readonly_fields = ('created_at', 'updated_at', 'rating', 'reviews_count')
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'category', 'provider')
        }),
        ('Pricing & Image', {
            'fields': ('price', 'image')
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Ratings', {
            'fields': ('rating', 'reviews_count'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Only show services from the current provider if not superuser
        if not request.user.is_superuser:
            if request.user.role == 'provider':
                qs = qs.filter(provider=request.user)
        return qs
