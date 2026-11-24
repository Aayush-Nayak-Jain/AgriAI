from django.db import models
from django.contrib.auth.models import User


class DiagnosticRecord(models.Model):
    """
    Stores individual soil diagnostic and crop prediction records associated with a user.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="diagnostics",
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    n_value = models.FloatField(verbose_name="Nitrogen (N)")
    p_value = models.FloatField(verbose_name="Phosphorus (P)")
    k_value = models.FloatField(verbose_name="Potassium (K)")
    ph_value = models.FloatField(verbose_name="Soil pH")
    temperature = models.FloatField(verbose_name="Temperature (°C)")
    humidity = models.FloatField(verbose_name="Humidity (%)")
    rainfall = models.FloatField(verbose_name="Rainfall (mm)")
    predicted_crop = models.CharField(max_length=100)
    confidence = models.FloatField(default=1.0)
    fertility_score = models.FloatField(default=0.0)
    fertility_grade = models.CharField(max_length=50, default="Moderate")
    deficiencies = models.TextField(blank=True, default="None")
    primary_recommendation = models.TextField(blank=True, default="")
    ai_advisory = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Diagnostic Record"
        verbose_name_plural = "Diagnostic Records"

    def __str__(self):
        username = self.user.username if self.user else "Anonymous"
        return f"{self.predicted_crop} ({username}) on {self.created_at.strftime('%Y-%m-%d %H:%M')}"
