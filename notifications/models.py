from django.db import models
from jobs.models import Candidate


class Notification(models.Model):
    candidate = models.ForeignKey(
        Candidate, 
        on_delete=models.CASCADE,  # ← auto delete notification when candidate deleted
        related_name='notifications'
    )
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification → {self.candidate.name}"