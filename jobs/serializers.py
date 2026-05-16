from rest_framework import serializers
from .models import Job, Candidate


class JobSerializer(serializers.ModelSerializer):
    class Meta:
        model = Job
        fields = ['id', 'title', 'description', 'required_skills', 'created_at']


class CandidateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Candidate
        fields = ['id', 'name', 'email', 'skills', 'job', 'score', 'applied_at']
        read_only_fields = ['score', 'applied_at', 'job']