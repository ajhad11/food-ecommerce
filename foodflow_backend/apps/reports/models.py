from django.db import models
from django.conf import settings
from apps.core.models import TimeStampedModel

class AuditLog(TimeStampedModel):
    action = models.CharField(max_length=150)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    details = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        db_table = 'foodflow_audit_logs'
        ordering = ['-created_at']

    def __str__(self):
        user_str = self.user.email if self.user else 'System'
        return f"[{self.created_at}] {user_str}: {self.action}"
