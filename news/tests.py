from django.test import TestCase
from django.urls import reverse
from .models import Topic

class TopicModelTests(TestCase):
    def test_slug_is_generated(self):
        topic = Topic.objects.create(name="East Africa")
        self.assertEqual(topic.slug, "east-africa")

class TopicViewTests(TestCase):
    def setUp(self):
        self.topic = Topic.objects.create(name="Kenya", is_active=True)

    def test_home_page_loads(self):
        response = self.client.get(reverse("news:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Kenya")

    def test_topic_page_loads(self):
        response = self.client.get(reverse("news:topic", kwargs={"slug": self.topic.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Kenya")

    def test_inactive_topic_is_not_public(self):
        self.topic.is_active = False
        self.topic.save()
        response = self.client.get(reverse("news:topic", kwargs={"slug": self.topic.slug}))
        self.assertEqual(response.status_code, 404)
