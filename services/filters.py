import django_filters
from django.db.models import Q
from django import forms
from .models import Service, Category


class ServiceFilter(django_filters.FilterSet):
    """Filter set for Service model with search and filters."""

    # Search field for title and description
    q = django_filters.CharFilter(
        method='search_filter',
        label='Search',
        widget=forms.TextInput(attrs={'placeholder': 'Service name, description, or provider...'})
    )

    # Category filter
    category = django_filters.ModelChoiceFilter(
        queryset=Category.objects.all(),
        field_name='category',
        label='Category',
        empty_label='All Categories'
    )

    # Location filter (based on provider's location)
    location = django_filters.CharFilter(
        method='location_filter',
        label='Location',
        widget=forms.TextInput(attrs={'placeholder': 'City, area, or location...'})
    )

    # Price range filters
    min_price = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='gte',
        label='Minimum Price',
        widget=forms.NumberInput(attrs={'placeholder': '0', 'step': '0.01'})
    )
    max_price = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='lte',
        label='Maximum Price',
        widget=forms.NumberInput(attrs={'placeholder': '1000', 'step': '0.01'})
    )

    # Rating filter
    min_rating = django_filters.NumberFilter(
        field_name='rating',
        lookup_expr='gte',
        label='Minimum Rating',
        widget=forms.NumberInput(attrs={'placeholder': '0', 'step': '0.1', 'min': '0', 'max': '5'})
    )

    # Ordering choices
    ordering = django_filters.OrderingFilter(
        choices=[
            ('price', 'Price (Low to High)'),
            ('-price', 'Price (High to Low)'),
            ('-rating', 'Rating (High to Low)'),
            ('rating', 'Rating (Low to High)'),
            ('-created_at', 'Newest First'),
            ('created_at', 'Oldest First'),
            ('title', 'Title (A-Z)'),
            ('-title', 'Title (Z-A)'),
        ],
        fields=[
            'price',
            'rating',
            'created_at',
            'title',
        ],
        field_labels={
            'price': 'Price',
            'rating': 'Rating',
            'created_at': 'Date Created',
            'title': 'Title',
        },
        label='Sort by',
        empty_label='Default (Newest)'
    )

    class Meta:
        model = Service
        fields = ['q', 'category', 'location', 'min_price', 'max_price', 'min_rating']

    def search_filter(self, queryset, name, value):
        """Custom search filter for title and description."""
        return queryset.filter(
            Q(title__icontains=value) |
            Q(description__icontains=value) |
            Q(provider__name__icontains=value)
        )

    def location_filter(self, queryset, name, value):
        """Custom filter for provider location."""
        return queryset.filter(provider__location__icontains=value)