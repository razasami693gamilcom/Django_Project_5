from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from services.models import Category, Service
from decimal import Decimal
import random

User = get_user_model()


class Command(BaseCommand):
    help = 'Populate database with sample categories and services'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        # Create categories
        categories_data = [
            {
                'name': 'Electrician',
                'icon': 'fa-plug',
                'description': 'Professional electrical services for homes and businesses'
            },
            {
                'name': 'Plumber',
                'icon': 'fa-wrench',
                'description': 'Expert plumbing solutions for all your needs'
            },
            {
                'name': 'Cleaner',
                'icon': 'fa-broom',
                'description': 'Professional cleaning services for residential and commercial spaces'
            },
            {
                'name': 'Painter',
                'icon': 'fa-paint-brush',
                'description': 'Quality painting services for interior and exterior'
            },
            {
                'name': 'AC Repair',
                'icon': 'fa-snowflake',
                'description': 'Air conditioning repair and maintenance services'
            },
            {
                'name': 'Carpenter',
                'icon': 'fa-hammer',
                'description': 'Expert carpentry and woodwork services'
            },
        ]

        categories = {}
        for cat_data in categories_data:
            cat, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'icon': cat_data['icon'],
                    'description': cat_data['description'],
                }
            )
            categories[cat_data['name']] = cat
            if created:
                self.stdout.write(f'  ✓ Created category: {cat.name}')
            else:
                self.stdout.write(f'  • Category already exists: {cat.name}')

        # Create a sample provider user if not exists
        provider_user, created = User.objects.get_or_create(
            email='provider@example.com',
            defaults={
                'name': 'John Service Provider',
                'phone': '+1 234-567-8900',
                'role': 'provider',
            }
        )
        if created:
            provider_user.set_password('provider123')
            provider_user.save()
            self.stdout.write(f'  ✓ Created provider user: {provider_user.name}')
        else:
            self.stdout.write(f'  • Provider user already exists')

        # Create services
        services_data = [
            {
                'category': 'Electrician',
                'title': 'Electrical Wiring Installation',
                'description': 'Professional electrical wiring installation for new constructions and renovations. Includes circuit design, safety compliance, and inspections.',
                'price': '150.00',
            },
            {
                'category': 'Electrician',
                'title': 'Light Fixture Installation',
                'description': 'Expert installation of ceiling fans, chandeliers, pendant lights, and other light fixtures. Includes maintenance and repairs.',
                'price': '85.00',
            },
            {
                'category': 'Plumber',
                'title': 'Pipe Repair & Installation',
                'description': 'Fix leaky pipes, install new plumbing systems, and handle emergency repairs. Professional workmanship guaranteed.',
                'price': '120.00',
            },
            {
                'category': 'Plumber',
                'title': 'Drain Cleaning',
                'description': 'Professional drain cleaning and maintenance to keep your plumbing system flowing smoothly.',
                'price': '95.00',
            },
            {
                'category': 'Cleaner',
                'title': 'Home Deep Cleaning',
                'description': 'Comprehensive deep cleaning service including all rooms, carpets, and hard-to-reach areas.',
                'price': '200.00',
            },
            {
                'category': 'Cleaner',
                'title': 'Office Cleaning',
                'description': 'Professional office and commercial space cleaning services. Flexible scheduling available.',
                'price': '250.00',
            },
            {
                'category': 'Painter',
                'title': 'Interior Painting',
                'description': 'High-quality interior painting with premium paints and professional application techniques.',
                'price': '180.00',
            },
            {
                'category': 'Painter',
                'title': 'Exterior Painting',
                'description': 'Weather-resistant exterior painting with preparation. Transform your home\'s curb appeal.',
                'price': '220.00',
            },
            {
                'category': 'AC Repair',
                'title': 'AC Unit Maintenance',
                'description': 'Regular maintenance to keep your AC unit running efficiently and extend its lifespan.',
                'price': '100.00',
            },
            {
                'category': 'AC Repair',
                'title': 'Emergency AC Repair',
                'description': 'Emergency repair services available 24/7 for broken air conditioning units.',
                'price': '150.00',
            },
            {
                'category': 'Carpenter',
                'title': 'Custom Furniture Assembly',
                'description': 'Expert assembly and installation of custom furniture and cabinetry.',
                'price': '130.00',
            },
            {
                'category': 'Carpenter',
                'title': 'Door & Window Installation',
                'description': 'Professional installation of doors, windows, and related woodwork.',
                'price': '175.00',
            },
        ]

        for service_data in services_data:
            service, created = Service.objects.get_or_create(
                title=service_data['title'],
                provider=provider_user,
                defaults={
                    'category': categories[service_data['category']],
                    'description': service_data['description'],
                    'price': Decimal(service_data['price']),
                    'status': 'active',
                    'rating': Decimal('4.2') + Decimal(str(random.randint(1, 8) / 10)),
                    'reviews_count': random.randint(3, 15),
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created service: {service.title}')
            else:
                self.stdout.write(f'  • Service already exists: {service.title}')

        self.stdout.write(self.style.SUCCESS('✓ Sample data creation completed!'))
        self.stdout.write('\nYou can now log in with:')
        self.stdout.write('  Email: provider@example.com')
        self.stdout.write('  Password: provider123')
