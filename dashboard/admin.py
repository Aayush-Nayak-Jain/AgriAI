from django.contrib import admin
from .models import DiagnosticRecord


@admin.register(DiagnosticRecord)
class DiagnosticRecordAdmin(admin.ModelAdmin):
    list_display = ("predicted_crop", "user", "fertility_score", "fertility_grade", "created_at")
    list_filter = ("predicted_crop", "fertility_grade", "created_at")
    search_fields = ("predicted_crop", "user__username", "deficiencies")
