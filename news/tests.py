from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .access import hash_access_token
from .models import Office, Topic, UserAccessLink


class TopicModelTests(TestCase):
    def test_slug_is_generated(self):
        topic = Topic.objects.create(name="East Africa")
        self.assertEqual(topic.slug, "east-africa")


class TopicViewTests(TestCase):
    def setUp(self):
        self.topic = Topic.objects.create(name="Kenya", is_active=True)
        self.user = get_user_model().objects.create_user(username="staff-test", password="Strong-test-password-2026")
        self.office = Office.objects.create(name="Test office", latitude=1.0, longitude=36.0)
        self.token = "test-personal-access-token"
        self.link = UserAccessLink.objects.create(user=self.user, token_hash=hash_access_token(self.token))

    def grant_session(self):
        session = self.client.session
        from django.utils import timezone
        session["news_access_user_id"] = self.user.pk
        session["news_access_link_id"] = self.link.pk
        session["news_access_token_hash"] = self.link.token_hash
        session["news_access_verified_at"] = timezone.now().isoformat()
        session.save()

    def test_home_requires_workplace_access(self):
        response = self.client.get(reverse("news:home"))
        self.assertRedirects(response, reverse("news:access_required"))

    def test_home_page_loads_after_workplace_verification(self):
        self.grant_session()
        response = self.client.get(reverse("news:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Kenya")

    def test_topic_page_loads_after_workplace_verification(self):
        self.grant_session()
        response = self.client.get(reverse("news:topic", kwargs={"slug": self.topic.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Kenya")

    def test_inactive_topic_is_not_available_after_verification(self):
        self.topic.is_active = False
        self.topic.save()
        self.grant_session()
        response = self.client.get(reverse("news:topic", kwargs={"slug": self.topic.slug}))
        self.assertEqual(response.status_code, 404)

    def test_personal_link_grants_access_inside_office(self):
        response = self.client.post(
            reverse("news:access_link", kwargs={"token": self.token}),
            {"latitude": "1.0", "longitude": "36.0", "accuracy": "12"},
        )
        self.assertRedirects(response, reverse("news:home"))
        self.assertEqual(self.client.session["news_access_user_id"], self.user.pk)

    def test_personal_link_denies_access_outside_office(self):
        response = self.client.post(
            reverse("news:access_link", kwargs={"token": self.token}),
            {"latitude": "1.1", "longitude": "36.0", "accuracy": "12"},
        )
        self.assertEqual(response.status_code, 403)
