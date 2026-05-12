# Django Microservices Project

A learning project demonstrating microservices architecture with Django, Kafka, Redis, Docker, and Kubernetes.

## Project Structure

- **services/** - Three Django microservices
  - user-service: User management
  - order-service: Order processing
  - notification-service: Event notifications via Kafka
- **k8s/** - Kubernetes manifests
- **docker-compose.yml** - Local development orchestration

## To Run Locally

```bash
# Start all services with Docker Compose
docker-compose up --build

# Services will be available at:
# - User Service: http://localhost:8001
# - Order Service: http://localhost:8002
# - Notification Service: http://localhost:8003
# - Redis: localhost:6379
# - Kafka: localhost:9092
```

## To Deploy to Kubernetes

```bash
# Build and push Docker images (requires Docker Hub account)
docker build -t yourusername/user-service:latest ./services/user-service
docker build -t yourusername/order-service:latest ./services/order-service
docker build -t yourusername/notification-service:latest ./services/notification-service

docker push yourusername/user-service:latest
docker push yourusername/order-service:latest
docker push yourusername/notification-service:latest

# Update image names in k8s/*.yaml files

# Deploy to Kubernetes
kubectl apply -f k8s/
```

## Architecture

- **User Service**: REST API for user management
- **Order Service**: REST API for order creation (publishes events to Kafka)
- **Notification Service**: Consumes Kafka events and sends notifications
- **Redis**: Caching layer
- **Kafka**: Event streaming/message queue
