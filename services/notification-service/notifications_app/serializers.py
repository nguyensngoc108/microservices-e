from rest_framework import serializers
from .models import Notification

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'notification_type', 'user_id', 'order_id', 'message', 'is_sent', 'created_at', 'sent_at']
        read_only_fields = ['created_at', 'sent_at']
