from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.validators import MinValueValidator
from django.db import models

class UserManager(BaseUserManager):
    def create_user(self, email, name, phone, password=None, role='customer'):
        if not email:
            raise ValueError("Users must have an email")

        email = self.normalize_email(email)

        user = self.model(
            email=email,
            name=name,
            phone=phone,
            role=role,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, phone, password):
        user = self.create_user(
            email=email,
            name=name,
            phone=phone,
            password=password,
            role='admin',
        )
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user


class User(AbstractBaseUser, PermissionsMixin):
    class RoleChoices(models.TextChoices):
        ADMIN = 'admin', 'Admin'
        PROVIDER = 'provider', 'Service Provider'
        CUSTOMER = 'customer', 'Customer'

    email = models.EmailField(unique=True)
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=15)
    role = models.CharField(
        max_length=20,
        choices=RoleChoices.choices,
        default=RoleChoices.CUSTOMER,
    )

    profile_image = models.ImageField(upload_to='profiles/', null=True, blank=True)
    address = models.TextField(blank=True)

    # Provider specific fields
    PAKISTAN_LOCATION_CHOICES = [
        ('Punjab', 'Punjab'),
        ('Sindh', 'Sindh'),
        ('Khyber Pakhtunkhwa', 'Khyber Pakhtunkhwa'),
        ('Balochistan', 'Balochistan'),
        ('Islamabad', 'Islamabad'),
        ('Gilgit-Baltistan', 'Gilgit-Baltistan'),
        ('Azad Kashmir', 'Azad Kashmir'),
        ('Other Pakistan', 'Other (Pakistan)'),
    ]

    experience = models.TextField(blank=True, help_text="Years of experience or description")
    skills = models.TextField(blank=True, help_text="Comma-separated skills")
    location = models.CharField(
        max_length=255,
        choices=PAKISTAN_LOCATION_CHOICES,
        blank=True,
        default='Punjab',
        help_text='Province/region in Pakistan',
    )
    availability = models.CharField(max_length=100, blank=True, help_text="e.g., Weekdays 9-5")
    cnic_upload = models.FileField(upload_to='cnic/', blank=True, null=True)
    certificate_upload = models.FileField(upload_to='certificates/', blank=True, null=True)
    rating = models.FloatField(default=0, validators=[MinValueValidator(0)])

    created_at = models.DateTimeField(auto_now_add=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name', 'phone']

    def __str__(self):
        return self.email