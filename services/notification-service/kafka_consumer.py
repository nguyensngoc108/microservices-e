import os
import json
import logging
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from kafka import KafkaConsumer
from notifications_app.models import Notification

logger = logging.getLogger(__name__)

def consume_events():
    """Consume events from Kafka and create notifications"""
    kafka_brokers = settings.KAFKA_BROKERS
    
    consumer = KafkaConsumer(
        'order-events',
        bootstrap_servers=kafka_brokers,
        auto_offset_reset='earliest',
        enable_auto_commit=True,
        group_id='notification-service',
        value_deserializer=lambda m: json.loads(m.decode('utf-8')),
        consumer_timeout_ms=5000
    )
    
    logger.info("Starting Kafka consumer for order-events topic...")
    
    try:
        for message in consumer:
            try:
                event = message.value
                event_type = event.get('event_type')
                
                if event_type == 'order_created':
                    notification = Notification.objects.create(
                        notification_type='order_created',
                        user_id=event['user_id'],
                        order_id=event['order_id'],
                        message=f"Your order #{event['order_id']} has been created. Total: ${event['total']}"
                    )
                    logger.info(f"Created order_created notification {notification.id}")
                
                elif event_type == 'order_updated':
                    notification = Notification.objects.create(
                        notification_type='order_updated',
                        user_id=event['user_id'],
                        order_id=event['order_id'],
                        message=f"Your order #{event['order_id']} status is now {event['status']}"
                    )
                    logger.info(f"Created order_updated notification {notification.id}")
                
                elif event_type == 'order_cancelled':
                    notification = Notification.objects.create(
                        notification_type='order_cancelled',
                        user_id=event['user_id'],
                        order_id=event['order_id'],
                        message=f"Your order #{event['order_id']} has been cancelled"
                    )
                    logger.info(f"Created order_cancelled notification {notification.id}")
                
            except Exception as e:
                logger.error(f"Error processing message: {str(e)}")
    
    except KeyboardInterrupt:
        logger.info("Consumer interrupted")
    finally:
        consumer.close()

if __name__ == '__main__':
    consume_events()
