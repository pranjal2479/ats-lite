from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    candidate_name = serializers.CharField(source='candidate.name', read_only=True)

    class Meta:
        model = Notification
        fields = ['id', 'candidate_name', 'message', 'is_read', 'created_at']