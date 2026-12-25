import os
import subprocess
import sys
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

BASE_DIR = Path(settings.BASE_DIR)
SNIPPET = (
    "import json;from django.conf import settings as s;"
    "print(json.dumps({k: getattr(s, k, None) for k in ("
    "'SESSION_COOKIE_SECURE','CSRF_COOKIE_SECURE','SECURE_SSL_REDIRECT','SECURE_PROXY_SSL_HEADER',"
    "'SECURE_HSTS_SECONDS','SESSION_COOKIE_HTTPONLY','SESSION_COOKIE_SAMESITE','CSRF_COOKIE_SAMESITE',"
    "'EMAIL_BACKEND')}))"
)


def load_settings(**env):
    base = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_")}
    base.update({"DJANGO_IGNORE_DOTENV": "1", "DJANGO_SETTINGS_MODULE": "config.settings", "DJANGO_DEBUG": "0", "DJANGO_SECRET_KEY": "x" * 50})
    base.update(env)
    out = subprocess.run([sys.executable, "-c", "import django;django.setup();" + SNIPPET], cwd=BASE_DIR, env=base,
                         capture_output=True, text=True, check=True).stdout
    import json
    return json.loads(out.strip().splitlines()[-1])


class SecuritySettingsTests(SimpleTestCase):
    def test_cookies_are_httponly_and_samesite_lax(self):
        self.assertTrue(settings.SESSION_COOKIE_HTTPONLY)
        self.assertEqual(settings.SESSION_COOKIE_SAMESITE, "Lax")
        self.assertEqual(settings.CSRF_COOKIE_SAMESITE, "Lax")

    def test_server_defaults_use_secure_cookies(self):
        conf = load_settings()
        self.assertTrue(conf["SESSION_COOKIE_SECURE"])
        self.assertTrue(conf["CSRF_COOKIE_SECURE"])
        self.assertIn("smtp", conf["EMAIL_BACKEND"])

    def test_http_demo_server_can_turn_secure_cookies_off(self):
        conf = load_settings(DJANGO_HTTPS="0")
        self.assertFalse(conf["SESSION_COOKIE_SECURE"])
        self.assertFalse(conf["CSRF_COOKIE_SECURE"])

    def test_debug_mode_keeps_local_http_working(self):
        conf = load_settings(DJANGO_DEBUG="1")
        self.assertFalse(conf["SESSION_COOKIE_SECURE"])
        self.assertFalse(conf["SECURE_SSL_REDIRECT"])
        self.assertIn("console", conf["EMAIL_BACKEND"])

    def test_proxy_header_and_hsts_are_opt_in(self):
        default = load_settings()
        self.assertIsNone(default["SECURE_PROXY_SSL_HEADER"])
        self.assertEqual(default["SECURE_HSTS_SECONDS"], 0)
        self.assertFalse(default["SECURE_SSL_REDIRECT"])
        opted = load_settings(DJANGO_BEHIND_PROXY="1", DJANGO_HSTS_SECONDS="31536000", DJANGO_SSL_REDIRECT="1")
        self.assertEqual(opted["SECURE_PROXY_SSL_HEADER"], ["HTTP_X_FORWARDED_PROTO", "https"])
        self.assertEqual(opted["SECURE_HSTS_SECONDS"], 31536000)
        self.assertTrue(opted["SECURE_SSL_REDIRECT"])
