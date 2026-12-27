"""Settings are read once at start-up, so each test starts a fresh Python."""
import json
import os
import subprocess
import sys

from django.conf import settings
from django.test import SimpleTestCase

READ_SETTINGS = '''
import json
from config import settings as s
print(json.dumps({
    name: getattr(s, name, None) for name in (
        'DEBUG', 'ALLOWED_HOSTS', 'SECRET_KEY',
        'SESSION_COOKIE_SECURE', 'CSRF_COOKIE_SECURE')}))
'''


def load_settings(**variables):
    env = {name: value for name, value in os.environ.items()
           if not name.startswith('DJANGO_')}
    env.update(variables)
    output = subprocess.check_output(
        [sys.executable, '-c', READ_SETTINGS],
        cwd=settings.BASE_DIR, env=env, text=True)
    return json.loads(output)


class LiveSettingsTests(SimpleTestCase):
    def test_this_computer_needs_no_variables(self):
        loaded = load_settings()

        self.assertTrue(loaded['DEBUG'])
        self.assertEqual(loaded['ALLOWED_HOSTS'], [])
        self.assertFalse(loaded['SESSION_COOKIE_SECURE'])

    def test_debug_can_be_switched_off(self):
        loaded = load_settings(DJANGO_DEBUG='0')

        self.assertFalse(loaded['DEBUG'])
        self.assertTrue(loaded['SESSION_COOKIE_SECURE'])
        self.assertTrue(loaded['CSRF_COOKIE_SECURE'])

    def test_web_addresses_come_from_a_variable(self):
        loaded = load_settings(DJANGO_ALLOWED_HOSTS='a.example, b.example')

        self.assertEqual(loaded['ALLOWED_HOSTS'], ['a.example', 'b.example'])

    def test_secret_key_can_come_from_a_variable(self):
        self.assertEqual(
            load_settings(DJANGO_SECRET_KEY='abc')['SECRET_KEY'], 'abc')
