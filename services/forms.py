from django import forms
from .models import Service, Category


class ServiceForm(forms.ModelForm):
    """Form for creating and updating services."""

    class Meta:
        model = Service
        fields = ['title', 'description', 'price', 'category', 'image']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Service title', 'id': 'id_title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe your service'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'category': forms.Select(attrs={'class': 'form-select', 'id': 'id_category'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }

    # Category keywords mapping for validation
    CATEGORY_KEYWORDS = {
        'plumbing': ['plumb', 'pipe', 'drain', 'water', 'leak', 'tap', 'toilet', 'sink', 'valve', 'repair', 'installation'],
        'electrician': ['electric', 'wiring', 'circuit', 'light', 'switch', 'socket', 'voltage', 'repair', 'installation'],
        'cleaning': ['clean', 'dust', 'sweep', 'wash', 'mop', 'vacuum', 'laundry', 'scrub', 'polish'],
        'carpentry': ['wood', 'cabinet', 'door', 'shelf', 'furniture', 'install', 'repair', 'build', 'craft'],
        'painting': ['paint', 'color', 'brush', 'wall', 'exterior', 'interior', 'renovation'],
        'garden': ['garden', 'plant', 'flower', 'lawn', 'tree', 'landscap', 'yard', 'green'],
        'hvac': ['hvac', 'air', 'condition', 'heat', 'cool', 'temperature', 'furnace', 'ventilation'],
        'pest': ['pest', 'bug', 'insect', 'rodent', 'termite', 'spray', 'control', 'exterminator'],
        'appliance': ['appliance', 'refrigerator', 'washer', 'oven', 'microwave', 'dishwasher', 'repair'],
        'locksmith': ['lock', 'key', 'door', 'security', 'install', 'unlock', 'repair'],
    }

    def _get_category_keywords(self, category_name):
        """Get keywords for a category (case-insensitive check)."""
        category_lower = category_name.lower()
        # Check direct match first
        if category_lower in self.CATEGORY_KEYWORDS:
            return self.CATEGORY_KEYWORDS[category_lower]
        # Check if any keyword matches the category name
        for key, keywords in self.CATEGORY_KEYWORDS.items():
            if key in category_lower or category_lower in key:
                return keywords
        return []

    def _title_matches_category(self, title, category_keywords):
        """Check if title contains any category keywords."""
        if not category_keywords:
            return True  # If no keywords defined, accept any title
        title_lower = title.lower()
        return any(keyword in title_lower for keyword in category_keywords)

    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get('title', '').strip()
        category = cleaned_data.get('category')

        if title and category:
            category_keywords = self._get_category_keywords(category.name)
            
            if not self._title_matches_category(title, category_keywords):
                # Store warning but don't prevent submission
                # (Provider might have a valid reason for creative naming)
                self.warning_message = (
                    f"⚠️  Warning: '{title}' may not match the '{category.name}' category. "
                    f"Consider including words like: {', '.join(category_keywords[:3])} "
                    f"for better discoverability."
                )

        return cleaned_data