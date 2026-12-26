from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()

PASSWORD = 'Lagos-afrobeat-2026'


class SignUpTests(TestCase):
    def test_signing_up_creates_an_account_and_logs_in(self):
        response = self.client.post(reverse('signup'), {
            'username': 'ada',
            'password1': PASSWORD,
            'password2': PASSWORD,
        }, follow=True)

        self.assertRedirects(response, reverse('home'))
        self.assertTrue(User.objects.filter(username='ada').exists())
        self.assertEqual(response.context['user'].username, 'ada')

    def test_passwords_that_differ_create_no_account(self):
        response = self.client.post(reverse('signup'), {
            'username': 'ada',
            'password1': PASSWORD,
            'password2': 'something-else-2026',
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.exists())


class LogInAndOutTests(TestCase):
    def setUp(self):
        User.objects.create_user(username='ada', password=PASSWORD)

    def test_can_log_in(self):
        response = self.client.post(reverse('login'), {
            'username': 'ada',
            'password': PASSWORD,
        }, follow=True)

        self.assertRedirects(response, reverse('home'))
        self.assertTrue(response.context['user'].is_authenticated)

    def test_can_log_out(self):
        self.client.login(username='ada', password=PASSWORD)

        response = self.client.post(reverse('logout'), follow=True)

        self.assertRedirects(response, reverse('home'))
        self.assertFalse(response.context['user'].is_authenticated)


class MenuTests(TestCase):
    def test_visitor_sees_sign_up_and_log_in(self):
        response = self.client.get(reverse('home'))

        self.assertContains(response, reverse('signup'))
        self.assertContains(response, reverse('login'))
        self.assertNotContains(response, reverse('logout'))

    def test_logged_in_user_sees_log_out(self):
        User.objects.create_user(username='ada', password=PASSWORD)
        self.client.login(username='ada', password=PASSWORD)

        response = self.client.get(reverse('home'))

        self.assertContains(response, reverse('logout'))
        self.assertNotContains(response, reverse('signup'))
