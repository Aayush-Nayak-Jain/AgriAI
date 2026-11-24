"""
Automated Test Suite for Django Frontend
Uses standard Django TestCase to test authentication, user-based diagnostic history,
search, and AI plan generation.
"""

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "soil_project.settings")
django.setup()

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from dashboard.models import DiagnosticRecord


class DjangoFrontendTests(TestCase):
    def setUp(self):
        self.client = Client()
        import uuid
        self.username = f"john_{uuid.uuid4().hex[:6]}"
        self.test_user = User.objects.create_user(
            username=self.username,
            password="secure_password123"
        )

    def test_diagnostic_view_get(self):
        """Test that the diagnostic home page renders with HTTP 200."""
        response = self.client.get(reverse("diagnostic"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")
        self.assertIn("AgriAI", content)
        self.assertIn("Parameter Input", content)

    def test_diagnostic_view_post_valid_rice(self):
        """Test POST request with valid rice parameters generates predictions and saves to user history."""
        self.client.login(username=self.username, password="secure_password123")
        payload = {
            "N": "80",
            "P": "40",
            "K": "40",
            "ph": "6.5",
            "temperature": "24.0",
            "humidity": "82.0",
            "rainfall": "220.0"
        }
        response = self.client.post(reverse("diagnostic"), data=payload)
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")
        self.assertIn("Rice", content)
        self.assertIn("Optimal Recommended Crop", content)
        self.assertIn("AI Plan Generation", content)
        # Ensure no mention of Gemini in rendered plan
        self.assertNotIn("gemini", content.lower())

        # Verify saved in user's personal diagnostic history
        self.assertTrue(
            DiagnosticRecord.objects.filter(user=self.test_user, predicted_crop="rice").exists()
        )

    def test_diagnostic_view_post_invalid_out_of_bounds(self):
        """Test POST request with invalid out-of-bounds parameters returns error messages."""
        payload = {
            "N": "-50",
            "P": "40",
            "K": "40",
            "ph": "16.0",
            "temperature": "24.0",
            "humidity": "150.0",
            "rainfall": "200.0"
        }
        response = self.client.post(reverse("diagnostic"), data=payload)
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")
        self.assertIn("out of acceptable bounds", content)

    def test_history_requires_login(self):
        """Test unauthenticated access to history redirects to login."""
        response = self.client.get(reverse("history"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_user_based_search_history(self):
        """Test that history displays only the logged-in user's records and supports keyword search."""
        # Create records for test_user
        DiagnosticRecord.objects.create(
            user=self.test_user,
            n_value=80, p_value=40, k_value=40, ph_value=6.5,
            temperature=24, humidity=82, rainfall=220,
            predicted_crop="rice", confidence=0.98,
            fertility_score=95.0, fertility_grade="Excellent",
            deficiencies="None", primary_recommendation="Maintain organic matter"
        )
        DiagnosticRecord.objects.create(
            user=self.test_user,
            n_value=100, p_value=30, k_value=30, ph_value=6.8,
            temperature=26, humidity=58, rainfall=160,
            predicted_crop="coffee", confidence=0.95,
            fertility_score=90.0, fertility_grade="Excellent",
            deficiencies="Low Potassium", primary_recommendation="Apply MOP"
        )

        # Create record for another user
        import uuid
        other_username = f"bob_{uuid.uuid4().hex[:6]}"
        other_user = User.objects.create_user(username=other_username, password="password123")
        DiagnosticRecord.objects.create(
            user=other_user,
            n_value=120, p_value=45, k_value=20, ph_value=6.9,
            temperature=24, humidity=80, rainfall=80,
            predicted_crop="cotton", confidence=0.92,
            fertility_score=85.0, fertility_grade="Good",
            deficiencies="None", primary_recommendation="Maintain soil"
        )

        self.client.login(username=self.username, password="secure_password123")
        response = self.client.get(reverse("history"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")
        self.assertIn("Rice", content)
        self.assertIn("Coffee", content)
        self.assertNotIn("Cotton", content)  # Bob's crop must not be visible to John

        # Test search query
        search_response = self.client.get(reverse("history") + "?q=rice")
        self.assertEqual(search_response.status_code, 200)
        search_content = search_response.content.decode("utf-8")
        self.assertIn("Rice", search_content)
        self.assertNotIn("Coffee", search_content)

    def test_clear_user_history(self):
        """Test clearing history deletes only the logged-in user's records."""
        DiagnosticRecord.objects.create(
            user=self.test_user,
            n_value=80, p_value=40, k_value=40, ph_value=6.5,
            temperature=24, humidity=82, rainfall=220,
            predicted_crop="rice", confidence=0.98,
            fertility_score=95.0, fertility_grade="Excellent"
        )

        self.client.login(username=self.username, password="secure_password123")
        self.assertEqual(DiagnosticRecord.objects.filter(user=self.test_user).count(), 1)

        response = self.client.post(reverse("clear_history"))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(DiagnosticRecord.objects.filter(user=self.test_user).count(), 0)

    def test_auth_workflow_register_and_logout(self):
        """Test registration and logout lifecycle."""
        import uuid
        unique_user = f"farmer_{uuid.uuid4().hex[:6]}"
        reg_payload = {
            "username": unique_user,
            "password1": "ComplexPass123!",
            "password2": "ComplexPass123!"
        }
        response = self.client.post(reverse("register"), data=reg_payload)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username=unique_user).exists())

        # Logout
        logout_response = self.client.get(reverse("logout"))
        self.assertEqual(logout_response.status_code, 302)

    def test_preset_api_endpoint(self):
        """Test preset JSON API returns valid scenario payload."""
        response = self.client.get(reverse("preset_api", kwargs={"preset_key": "paddy"}))
        self.assertEqual(response.status_code, 200)
        json_data = response.json()
        self.assertEqual(json_data["status"], "success")
        self.assertEqual(json_data["preset"]["N"], 80.0)

    def test_v1_version_tag_removed(self):
        """Test that v1.0.0 badge has been removed from UI templates."""
        response = self.client.get(reverse("diagnostic"))
        self.assertNotIn("v1.0.0", response.content.decode("utf-8"))

        guide_res = self.client.get(reverse("guide"))
        self.assertNotIn("v1.0.0", guide_res.content.decode("utf-8"))

    def test_history_navbar_visibility_requires_auth(self):
        """Test that My History navigation option is hidden for anonymous users and visible when logged in."""
        # Anonymous user
        anon_res = self.client.get(reverse("diagnostic"))
        anon_content = anon_res.content.decode("utf-8")
        self.assertNotIn('<i class="bi bi-clock-history me-1"></i> My History', anon_content)

        # Logged in user
        self.client.login(username=self.username, password="secure_password123")
        auth_res = self.client.get(reverse("diagnostic"))
        auth_content = auth_res.content.decode("utf-8")
        self.assertIn('<i class="bi bi-clock-history me-1"></i> My History', auth_content)

    def test_system_architecture_removed_from_guide(self):
        """Test that the System Architecture section is completely removed from Science & Docs webpage."""
        guide_res = self.client.get(reverse("guide"))
        content = guide_res.content.decode("utf-8")
        self.assertNotIn("System Architecture", content)
        self.assertIn("Agronomic Science & Reference Standards", content)
        self.assertIn("Macronutrient Benchmarks", content)
        self.assertIn("Soil pH Classification", content)

    def test_ai_plan_output_organized_no_raw_hashes_or_double_percent(self):
        """Test that AI Plan Generation output is organized into semantic HTML without ### or %% in content."""
        payload = {
            "N": "80", "P": "40", "K": "40", "ph": "6.5",
            "temperature": "24.0", "humidity": "82.0", "rainfall": "220.0"
        }
        response = self.client.post(reverse("diagnostic"), data=payload)
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")
        
        # Check that AI Plan tab is organized
        self.assertIn("AI Agronomic Extension Advisory", content)
        # Raw ### header symbols must be rendered/stripped
        self.assertNotIn("### 🌾", content)
        self.assertNotIn("#### 1.", content)
        # Double %% must not appear in content
        self.assertNotIn("%%", content)
