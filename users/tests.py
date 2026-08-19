from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

class UserAccountManagementTests(TestCase):
    def setUp(self):
        self.username = 'testcandidate'
        self.password = 'securepass123'
        self.email = 'candidate@example.com'
        self.user = User.objects.create_user(
            username=self.username,
            email=self.email,
            password=self.password
        )

    def test_anonymous_profile_redirect(self):
        """Anonymous user trying to access profile is redirected to login."""
        response = self.client.get(reverse('profile'))
        self.assertNotEqual(response.status_code, 200)
        self.assertTrue(response.url.startswith(reverse('login')))

    def test_logged_in_profile_access(self):
        """Logged in user can access their profile page successfully."""
        self.client.login(username=self.username, password=self.password)
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.username)
        self.assertContains(response, self.email)

    def test_anonymous_password_change_redirect(self):
        """Anonymous user trying to change password is redirected to login."""
        response = self.client.get(reverse('password_change'))
        self.assertNotEqual(response.status_code, 200)

    def test_logged_in_password_change_access(self):
        """Logged in user can load the password change form."""
        self.client.login(username=self.username, password=self.password)
        response = self.client.get(reverse('password_change'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Change Password")

    def test_password_reset_page_access(self):
        """Reset password page is accessible to everyone."""
        response = self.client.get(reverse('password_reset'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Reset Password")

    def test_password_reset_submission(self):
        """Submitting a password reset request redirects to reset done confirmation."""
        response = self.client.post(reverse('password_reset'), {
            'email': self.email
        })
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('password_reset_done'))
