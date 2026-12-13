from datetime import datetime, timedelta, timezone

import jwt

from app.config import settings
from app.models import Reservation
from tests.security_support import SecurityAPITestCase


class AuthenticationSecurityTests(SecurityAPITestCase):
    def test_security_authentication_login_rejects_excessive_form_fields_and_size(self):
        bodies = {
            "too_many_fields": "&".join(f"field{i}=x" for i in range(1001)),
            "oversized_field": "username=" + "a" * (1024 * 1024 + 1),
        }
        for scenario, body in bodies.items():
            with self.subTest(scenario=scenario):
                response = self.client.post(
                    "/api/auth/login", content=body,
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                )
                self.assertEqual(response.status_code, 400, response.text)

    def test_security_authentication_invalid_tokens_are_rejected(self):
        claims = {
            "sub": "anna@example.com",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        }
        tokens = {
            "expired": jwt.encode(
                {**claims, "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
                settings.SECRET_KEY, algorithm=settings.ALGORITHM,
            ),
            "wrong_signature": jwt.encode(
                claims, "another-secret-key-for-security-tests", algorithm=settings.ALGORITHM,
            ),
            "wrong_algorithm": jwt.encode(claims, settings.SECRET_KEY, algorithm="HS384"),
            "unsigned": jwt.encode(claims, key="", algorithm="none"),
            "missing_subject": jwt.encode(
                {"exp": claims["exp"]}, settings.SECRET_KEY, algorithm=settings.ALGORITHM,
            ),
            "malformed": "not-a-jwt",
        }
        for scenario, token in tokens.items():
            with self.subTest(scenario=scenario):
                response = self.client.get(
                    "/api/users/me", headers={"Authorization": f"Bearer {token}"},
                )
                self.assertEqual(response.status_code, 401, response.text)
                self.assertEqual(response.headers["WWW-Authenticate"], "Bearer")

    def test_security_authentication_requests_without_token_are_rejected_without_writes(self):
        self.assertEqual(self.client.get("/api/users/me").status_code, 401)
        response = self.client.post("/api/reservations", json=self.slot)
        self.assertEqual(response.status_code, 401, response.text)
        with self.session() as db:
            self.assertEqual(db.query(Reservation).count(), 0)

    def test_security_authentication_wrong_password_and_unknown_email_have_same_error(self):
        self.assertEqual(self.login().status_code, 200)
        wrong = self.login(password="Wrong123!")
        unknown = self.login(username="unknown@example.com")
        self.assertEqual(wrong.status_code, 401, wrong.text)
        self.assertEqual(unknown.status_code, 401, unknown.text)
        self.assertEqual(wrong.json(), unknown.json())

    def test_security_authentication_sixth_login_attempt_is_rate_limited(self):
        for attempt in range(5):
            with self.subTest(attempt=attempt + 1):
                response = self.login(password="Wrong123!")
                self.assertEqual(response.status_code, 401, response.text)
        response = self.login(password="Wrong123!")
        self.assertEqual(response.status_code, 429, response.text)
        self.assertEqual(response.headers["Retry-After"], "60")
