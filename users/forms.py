from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from .models import User


class UserSignupForm(UserCreationForm):
    """Signup form for new users."""

    role = forms.ChoiceField(
        choices=[
            (User.RoleChoices.PROVIDER, "Service Provider"),
            (User.RoleChoices.CUSTOMER, "Customer"),
        ],
        widget=forms.Select(attrs={"class": "form-select", "id": "id_role"}),
        initial=User.RoleChoices.CUSTOMER,
        label="Account type",
    )

    class Meta:
        model = User
        fields = [
            "name",
            "email",
            "phone",
            "role",
            "profile_image",
            "address",
            "experience",
            "skills",
            "location",
            "availability",
            "cnic_upload",
            "certificate_upload",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Full name"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "Email address"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "Phone number"}),
            "address": forms.Textarea(
                attrs={"class": "form-control", "placeholder": "Address", "rows": 3}
            ),
            "profile_image": forms.FileInput(attrs={"class": "form-control"}),
            "experience": forms.Textarea(attrs={"class": "form-control provider-field", "rows": 3, "placeholder": "Describe your experience"}),
            "skills": forms.Textarea(attrs={"class": "form-control provider-field", "rows": 2, "placeholder": "Comma-separated skills"}),
            "location": forms.Select(choices=User.PAKISTAN_LOCATION_CHOICES, attrs={"class": "form-select provider-field"}),
            "availability": forms.TextInput(attrs={"class": "form-control provider-field", "placeholder": "e.g., Weekdays 9-5"}),
            "cnic_upload": forms.FileInput(attrs={"class": "form-control provider-field"}),
            "certificate_upload": forms.FileInput(attrs={"class": "form-control provider-field"}),
        }

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email


class UserLoginForm(AuthenticationForm):
    username = forms.EmailField(
        widget=forms.EmailInput(attrs={"autofocus": True, "class": "form-control"}),
        label="Email",
    )
    password = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )


class ProviderProfileForm(forms.ModelForm):
    """Form for updating provider profile."""

    class Meta:
        model = User
        fields = [
            'experience', 'skills', 'location', 'availability', 'cnic_upload', 'certificate_upload'
        ]
        widgets = {
            'experience': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe your experience'}),
            'skills': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Comma-separated skills'}),
            'location': forms.Select(choices=User.PAKISTAN_LOCATION_CHOICES, attrs={'class': 'form-select'}),
            'availability': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Weekdays 9-5'}),
            'cnic_upload': forms.FileInput(attrs={'class': 'form-control'}),
            'certificate_upload': forms.FileInput(attrs={'class': 'form-control'}),
        }


class CustomerProfileForm(forms.ModelForm):
    """Form for updating customer profile."""

    class Meta:
        model = User
        fields = ['name', 'phone', 'address', 'profile_image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full name'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone number'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Your address'}),
            'profile_image': forms.FileInput(attrs={'class': 'form-control'}),
        }
