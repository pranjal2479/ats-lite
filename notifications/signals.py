from django.db.models.signals import post_save
from django.dispatch import receiver
from jobs.models import Candidate
from .models import Notification


@receiver(post_save, sender=Candidate)
def create_notification(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            candidate=instance,
            message=f"{instance.name} applied for '{instance.job.title}' with a score of {instance.score}%"
        )