from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
import redis
import os
import json

from .models import User
from .serializers import UserSerializer

# Redis connection
redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
redis_client = redis.from_url(redis_url)

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_object(self):
        """Override to use Redis caching"""
        pk = self.kwargs.get('pk')
        cache_key = f'user:{pk}'
        
        # Try to get from cache
        cached_user = redis_client.get(cache_key)
        if cached_user:
            return User.objects.get(pk=pk)
        
        # Get from database and cache
        user = super().get_object()
        redis_client.setex(cache_key, 3600, 'cached')
        return user

    def create(self, request, *args, **kwargs):
        """Create user and clear cache"""
        response = super().create(request, *args, **kwargs)
        # Invalidate list cache
        redis_client.delete('users:list')
        return response

    def update(self, request, *args, **kwargs):
        """Update user and clear cache"""
        pk = kwargs.get('pk')
        response = super().update(request, *args, **kwargs)
        # Invalidate caches
        redis_client.delete(f'user:{pk}')
        redis_client.delete('users:list')
        return response

    def destroy(self, request, *args, **kwargs):
        """Delete user and clear cache"""
        pk = kwargs.get('pk')
        response = super().destroy(request, *args, **kwargs)
        # Invalidate caches
        redis_client.delete(f'user:{pk}')
        redis_client.delete('users:list')
        return response

    @action(detail=False, methods=['get'])
    def health(self, request):
        """Health check endpoint"""
        return Response({'status': 'User Service is healthy'}, status=status.HTTP_200_OK)
