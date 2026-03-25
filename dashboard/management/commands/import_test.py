from django.core.management.base import BaseCommand
from dashboard.models import FAQJson


class Command(BaseCommand):
    help = 'Creates test data for the chatbot'

    def handle(self, *args, **options):
        self.stdout.write("🚀 Creating test FAQ data...")

        # Clear existing test data (optional)
        FAQJson.objects.filter(id_original__startswith='TEST').delete()

        # Create sample FAQ entries
        test_faqs = [
            {
                'id_original': 'TEST001',
                'question': 'Comment organiser les rendez-vous médicaux multiples de mon enfant ?',
                'reponse': 'Créez un calendrier partagé ou utilisez une application dédiée pour centraliser tous les rendez-vous.',
                'tags': ['santé', 'organisation', 'rendez-vous'],
                'urgence': 'normale',
                'search_tokens': 'organiser rendez-vous médicaux enfant'
            },
            {
                'id_original': 'TEST002',
                'question': 'Comment prévenir efficacement les escarres ?',
                'reponse': 'Changer de position régulièrement, utiliser des matelas et coussins adaptés, et maintenir une bonne hygiène de la peau.',
                'tags': ['escarres', 'prévention', 'soins'],
                'urgence': 'normale',
                'search_tokens': 'prévenir escarres efficacement'
            }
        ]

        # Save each FAQ to the database
        for faq_data in test_faqs:
            FAQJson.objects.create(**faq_data)

        # Confirm success
        count = FAQJson.objects.filter(id_original__startswith='TEST').count()
        self.stdout.write(self.style.SUCCESS(f"✅ {count} test questions created successfully!"))
        self.stdout.write("💡 You can now test the chatbot at: http://127.0.0.1:8000/chat/")