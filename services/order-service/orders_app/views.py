from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
import redis
import json
import os
from kafka import KafkaProducer
from django.conf import settings
import logging

from .models import Order
from .serializers import OrderSerializer

logger = logging.getLogger(__name__)

# Redis connection
redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379/1')
redis_client = redis.from_url(redis_url)

# Kafka producer
kafka_brokers = settings.KAFKA_BROKERS
kafka_producer = KafkaProducer(
    bootstrap_servers=kafka_brokers,
    value_serializer=lambda v: json.dumps(v).encode('utf-8'),
    retries=3
)

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    def create(self, request, *args, **kwargs):
        """Create order and publish event to Kafka"""
        response = super().create(request, *args, **kwargs)
        
        # Publish order created event to Kafka
        try:
            order_id = response.data['id']
            event = {
                'event_type': 'order_created',
                'order_id': order_id,
                'user_id': response.data['user_id'],
                'total': str(response.data['total']),
                'status': response.data['status'],
                'timestamp': response.data['created_at']
            }
            kafka_producer.send('order-events', value=event)
            logger.info(f"Published order created event for order {order_id}")
        except Exception as e:
            logger.error(f"Failed to publish Kafka event: {str(e)}")
        
        return response

    def update(self, request, *args, **kwargs):
        """Update order and publish event to Kafka"""
        response = super().update(request, *args, **kwargs)
        
        # Publish order updated event to Kafka
        try:
            order_id = response.data['id']
            event = {
                'event_type': 'order_updated',
                'order_id': order_id,
                'user_id': response.data['user_id'],
                'status': response.data['status'],
                'timestamp': response.data['updated_at']
            }
            kafka_producer.send('order-events', value=event)
            logger.info(f"Published order updated event for order {order_id}")
        except Exception as e:
            logger.error(f"Failed to publish Kafka event: {str(e)}")
        
        return response

    @action(detail=False, methods=['get'])
    def health(self, request):
        """Health check endpoint"""
        return Response({'status': 'Order Service is healthy'}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel an order"""
        order = self.get_object()
        order.status = 'cancelled'
        order.save()
        
        # Publish cancel event
        try:
            event = {
                'event_type': 'order_cancelled',
                'order_id': order.id,
                'user_id': order.user_id,
                'timestamp': order.updated_at.isoformat()
            }
            kafka_producer.send('order-events', value=event)
        except Exception as e:
            logger.error(f"Failed to publish Kafka event: {str(e)}")
        
        return Response({'status': 'Order cancelled'}, status=status.HTTP_200_OK)
