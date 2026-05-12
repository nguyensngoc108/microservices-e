from django.urls import path, include

urlpatterns = [
    path('api/', include('notifications_app.urls')),
]
