from django.db import models

class Job(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    required_skills = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Candidate(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    skills = models.JSONField()
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='candidates')
    score = models.FloatField(default=0.0)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)  # ← add this
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} → {self.job.title}"