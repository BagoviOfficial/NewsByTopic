from django.core.management.base import BaseCommand
from news.models import Topic

TOPICS = [
    ("Kenya", "Latest reporting and developments from Kenya.", True, 10),
    ("Somalia", "News and analysis from Somalia.", True, 20),
    ("Ethiopia", "News and analysis from Ethiopia.", True, 30),
    ("East Africa", "Regional developments across East Africa.", True, 40),
    ("Africa", "News from across the African continent.", True, 50),
    ("World", "Major international news and developments.", True, 60),
    ("Geopolitics", "Diplomacy, international relations and strategic affairs.", True, 70),
    ("Technology", "Technology, innovation and the digital economy.", True, 80),
    ("Cybersecurity", "Cyber threats, digital security and resilience.", True, 90),
    ("Business", "Markets, companies, trade and the economy.", False, 100),
]

class Command(BaseCommand):
    help = "Create or update the default NewsByTopic topic catalogue."

    def handle(self, *args, **options):
        for name, description, featured, order in TOPICS:
            topic, created = Topic.objects.update_or_create(
                name=name,
                defaults={"description": description, "is_featured": featured, "display_order": order, "is_active": True},
            )
            self.stdout.write(self.style.SUCCESS(f"{'Created' if created else 'Updated'}: {topic.name}"))
