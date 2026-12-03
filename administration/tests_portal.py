from django.test import TestCase, Client
from django.urls import reverse

class PortalAccessTest(TestCase):
    def setUp(self):
        self.client = Client()
        # Ensure admin user exists; create if not present
        from django.contrib.auth import get_user_model
        User = get_user_model()
        if not User.objects.filter(username='INTICONGO').exists():
            User.objects.create_user(username='INTICONGO', password='intic_congo2026', is_staff=True, is_superuser=True)

    def test_portal_get(self):
        response = self.client.get(reverse('administration:portal'))
        self.assertEqual(response.status_code, 200)

    def test_portal_post_success_redirects_dashboard(self):
        post_data = {'portal_user': 'INTICONGO', 'portal_pass': 'intic_congo2026'}
        response = self.client.post(reverse('administration:portal'), data=post_data, follow=False)
        # Should be a redirect to dashboard
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('administration:dashboard'))

    def test_portal_post_success_follow(self):
        post_data = {'portal_user': 'INTICONGO', 'portal_pass': 'intic_congo2026'}
        response = self.client.post(reverse('administration:portal'), data=post_data, follow=True)
        # Final page should be dashboard
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.resolver_match.url_name, 'dashboard')
