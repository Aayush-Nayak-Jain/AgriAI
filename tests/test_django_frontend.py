"""
Automated Test Suite for Django Frontend
Verifies routes, templates, views, parameter handling, and visual charts.
"""

import os
import pytest
from django.test import Client
from django.urls import reverse


@pytest.fixture
def client():
    """Django test client fixture."""
    # Ensure DJANGO_SETTINGS_MODULE is set
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "soil_project.settings")
    import django
    django.setup()
    return Client()


def test_diagnostic_view_get(client):
    """Test that the diagnostic home page renders with HTTP 200."""
    response = client.get(reverse("diagnostic"))
    assert response.status_code == 200
    assert "AgriAI" in response.content.decode("utf-8")
    assert "Parameter Input" in response.content.decode("utf-8")


def test_diagnostic_view_post_valid_rice(client):
    """Test POST request with valid rice parameters generates predictions and charts."""
    payload = {
        "N": "80",
        "P": "40",
        "K": "40",
        "ph": "6.5",
        "temperature": "24.0",
        "humidity": "82.0",
        "rainfall": "220.0"
    }
    response = client.post(reverse("diagnostic"), data=payload)
    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert "Rice" in content
    assert "Optimal Recommended Crop" in content
    assert "data:image/png;base64," in content  # Verifies charts rendered


def test_diagnostic_view_post_invalid_out_of_bounds(client):
    """Test POST request with invalid out-of-bounds parameters returns error messages."""
    payload = {
        "N": "-50",  # Invalid negative
        "P": "40",
        "K": "40",
        "ph": "16.0",  # Out of 0-14 bounds
        "temperature": "24.0",
        "humidity": "150.0",  # Over 100%
        "rainfall": "200.0"
    }
    response = client.post(reverse("diagnostic"), data=payload)
    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert "out of acceptable bounds" in content


def test_history_view_get(client):
    """Test history view renders with HTTP 200."""
    response = client.get(reverse("history"))
    assert response.status_code == 200
    assert "Historical Soil Diagnostics" in response.content.decode("utf-8")


def test_export_history_csv(client):
    """Test exporting history CSV produces text/csv attachment."""
    response = client.get(reverse("export_history"))
    assert response.status_code == 200
    assert response["Content-Type"] == "text/csv"
    assert "attachment; filename=\"soil_analysis_history.csv\"" in response["Content-Disposition"]


def test_guide_view_get(client):
    """Test guide view renders with HTTP 200."""
    response = client.get(reverse("guide"))
    assert response.status_code == 200
    assert "Agronomic Standards" in response.content.decode("utf-8")


def test_preset_api_endpoint(client):
    """Test preset JSON API returns valid scenario payload."""
    response = client.get(reverse("preset_api", kwargs={"preset_key": "paddy"}))
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["status"] == "success"
    assert json_data["preset"]["N"] == 80.0
    assert json_data["preset"]["rainfall"] == 220.0
