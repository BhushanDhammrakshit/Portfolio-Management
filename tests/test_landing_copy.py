import unittest

from application import app


class LandingCopyTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_landing_has_canonical_metadata_and_disclosures(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b'<link rel="canonical" href="https://www.financecandle.com/"',
            response.data,
        )
        self.assertIn(b"All analytics, indicators and AI-generated outputs", response.data)
        self.assertIn(b"not guaranteed predictions or trading signals", response.data)
        self.assertIn(b"mailto:financecandleservice@gmail.com", response.data)

    def test_missing_policy_pages_are_not_mislabeled_as_terms(self):
        response = self.client.get("/")

        self.assertIn("Privacy Policy — content pending".encode("utf-8"), response.data)
        self.assertIn("Refund Policy — content pending".encode("utf-8"), response.data)
        self.assertNotIn(b'href="/terms">Privacy', response.data)
        self.assertNotIn(b'href="/terms">Refund policy', response.data)

    def test_signup_page_uses_neutral_copy_and_canonical_host(self):
        response = self.client.get("/signup")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b'<link rel="canonical" href="https://www.financecandle.com/signup"',
            response.data,
        )
        self.assertIn(b"AI-powered portfolio data analysis", response.data)
        self.assertNotIn(b"AI portfolio analyst", response.data)

    def test_terms_and_disclaimer_are_public_and_acceptance_remains_for_signed_in_users(self):
        public_response = self.client.get("/terms")

        self.assertEqual(public_response.status_code, 200)
        self.assertIn(b"Terms of Use &amp; Disclaimer", public_response.data)
        self.assertIn(b"Investments in securities are subject to market risks", public_response.data)
        self.assertNotIn(b'name="agree_terms"', public_response.data)

        with self.client.session_transaction() as session:
            session["email"] = "terms@example.com"
            session["user_id"] = "user-123"
        acceptance_response = self.client.get("/terms")

        self.assertEqual(acceptance_response.status_code, 200)
        self.assertIn(b'name="agree_terms"', acceptance_response.data)


if __name__ == "__main__":
    unittest.main()
