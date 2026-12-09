import unittest
from unittest.mock import patch

from application import app
from application.routes import route as auth_routes


class AuthIntroTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_successful_login_shows_intro_before_home(self):
        user = {
            "Email": "trader@example.com",
            "Password": "hashed-password",
            "RowKey": "user-123",
            "UserName": "Trader",
            "Persona": "swing",
            "TermsAccepted": True,
            "EmailVerified": True,
        }
        with (
            patch.object(auth_routes, "_fetch_user_by_email", return_value=user),
            patch.object(auth_routes, "_verify_password", return_value=True),
            patch.object(auth_routes.verification, "is_user_verified", return_value=True),
            patch.object(auth_routes.user_table_client, "update_entity"),
            patch.object(auth_routes, "track_event"),
        ):
            response = self.client.post(
                "/login",
                data={"email": "trader@example.com", "password": "password"},
            )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith("/auth-intro"))
        intro = self.client.get(response.location)
        self.assertEqual(intro.status_code, 200)
        self.assertIn(b"window.showLoginIntro().then", intro.data)
        self.assertIn(b"Scripts/auth-intro.js", intro.data)

    def test_verified_signup_shows_intro_before_persona_setup(self):
        with self.client.session_transaction() as session:
            session["pending_verify_email"] = "newtrader@example.com"
            session["pending_verify_user_id"] = "new-user-123"
            session["pending_verify_name"] = "New Trader"
            session["_meta_pixel_event_after_verification"] = "CompleteRegistration"

        with (
            patch.object(auth_routes.verification, "verify", return_value=(True, "")),
            patch.object(auth_routes, "track_event"),
            patch.object(auth_routes, "_send_welcome_email"),
        ):
            response = self.client.post("/verify-email", data={"code": "123456"})

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith("/auth-intro"))
        intro = self.client.get(response.location)
        self.assertEqual(intro.status_code, 200)
        self.assertIn(b"window.showLoginIntro().then", intro.data)
        self.assertIn(b"Scripts/auth-intro.js", intro.data)

    def test_intro_script_mounts_live_fullscreen_overlay(self):
        response = self.client.get("/static/Scripts/auth-intro.js")
        script = response.data
        response.close()

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"position: fixed; inset: 0; z-index: 9999", script)
        self.assertIn(b"background: #0e2248; display: flex", script)
        self.assertIn(b"@keyframes ring-in", script)
        self.assertIn(b"document.body.appendChild(overlay)", script)
        self.assertIn(b"}, 1800);", script)


if __name__ == "__main__":
    unittest.main()
