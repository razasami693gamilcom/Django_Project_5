from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    """Form for creating and editing reviews."""

    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.RadioSelect(
                choices=Review.RATING_CHOICES,
                attrs={'class': 'rating-radio'}
            ),
            'comment': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Share your feedback about the service quality, professionalism, and experience...',
                }
            ),
        }
        labels = {
            'rating': 'Rating *',
            'comment': 'Your Review',
        }
