from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.utils import timezone
import redis
import os
import logging

from .models import Notification
from .serializers import NotificationSerializer

logger = logging.getLogger(__name__)

# Redis connection
redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379/2')
redis_client = redis.from_url(redis_url)

class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for notifications - mostly read-only"""
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer

    @action(detail=True, methods=['post'])
    def mark_as_sent(self, request, pk=None):
        """Mark a notification as sent"""
        notification = self.get_object()
        notification.is_sent = True
        notification.sent_at = timezone.now()
        notification.save()
        return Response({'status': 'Notification marked as sent'}, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get all pending notifications"""
        pending_notifs = Notification.objects.filter(is_sent=False)
        serializer = self.get_serializer(pending_notifs, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def health(self, request):
        """Health check endpoint"""
        return Response({'status': 'Notification Service is healthy'}, status=status.HTTP_200_OK)
