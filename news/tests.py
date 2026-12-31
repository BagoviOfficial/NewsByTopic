from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .access import hash_access_token
from .models import AccessLog, Office, Topic, UserAccessLink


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

    def test_home_is_public_news_route(self):
        response = self.client.get(reverse("news:home"))
        self.assertEqual(response.status_code, 200)

    def test_topic_page_is_available_without_attendance_session(self):
        response = self.client.get(reverse("news:topic", kwargs={"slug": self.topic.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Kenya")

    def test_inactive_topic_is_not_available(self):
        self.topic.is_active = False
        self.topic.save()
        response = self.client.get(reverse("news:topic", kwargs={"slug": self.topic.slug}))
        self.assertEqual(response.status_code, 404)

    def test_personal_link_opens_quiet_auto_check_page(self):
        response = self.client.get(reverse("news:access_link", kwargs={"token": self.token}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Opening your news access")
        self.assertContains(response, "navigator.geolocation.getCurrentPosition")
        self.assertNotContains(response, "Location and device attendance notice")
        self.assertEqual(AccessLog.objects.count(), 0)

    def test_personal_link_marks_user_present_and_grants_news_access(self):
        response = self.client.post(
            reverse("news:access_link", kwargs={"token": self.token}),
            {"latitude": "1.0", "longitude": "36.0", "accuracy": "12"},
        )
        self.assertRedirects(response, reverse("news:home"))
        self.assertEqual(self.client.session["news_access_user_id"], self.user.pk)
        self.assertEqual(AccessLog.objects.latest("created_at").event, "present")

    def test_personal_link_marks_user_absent_but_still_grants_news_access(self):
        response = self.client.post(
            reverse("news:access_link", kwargs={"token": self.token}),
            {"latitude": "1.1", "longitude": "36.0", "accuracy": "12"},
        )
        self.assertRedirects(response, reverse("news:home"))
        self.assertEqual(AccessLog.objects.latest("created_at").event, "outside")

    def test_denied_location_is_logged_but_does_not_block_news(self):
        response = self.client.post(
            reverse("news:access_link", kwargs={"token": self.token}),
            {"location_error": "permission_denied"},
        )
        self.assertRedirects(response, reverse("news:home"))
        self.assertEqual(AccessLog.objects.latest("created_at").event, "denied")
