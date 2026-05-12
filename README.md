# Django Microservices Architecture

A learning project demonstrating how to build and deploy microservices using Django, Kafka, Redis, Docker, and Kubernetes.

## Features

- **3 Django Microservices**: User Service, Order Service, Notification Service
- **Message Queue**: Kafka for asynchronous communication
- **Caching**: Redis for distributed caching
- **Containerization**: Docker with multi-stage builds
- **Orchestration**: Kubernetes deployment manifests
- **Local Development**: Docker Compose setup

## Prerequisites

- Docker & Docker Compose
- kubectl (for Kubernetes)
- Python 3.9+
- Minikube or Kubernetes cluster (for K8s deployment)

## Quick Start

### Local Development with Docker Compose

```bash
docker-compose up --build
```

This starts:
- User Service (port 8001)
- Order Service (port 8002)
- Notification Service (port 8003)
- Redis (port 6379)
- Kafka & Zookeeper (port 9092)

### Test the Services

```bash
# Create a user
curl -X POST http://localhost:8001/api/users/ \
  -H "Content-Type: application/json" \
  -d '{"name": "John", "email": "john@example.com"}'

# Create an order (publishes event to Kafka)
curl -X POST http://localhost:8002/api/orders/ \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "total": 99.99}'
```

## Project Structure

```
microservices-e/
├── services/
│   ├── user-service/          # User management service
│   │   ├── manage.py
│   │   ├── requirements.txt
│   │   ├── Dockerfile
│   │   ├── users_app/
│   │   └── config/
│   ├── order-service/         # Order processing service
│   │   ├── manage.py
│   │   ├── requirements.txt
│   │   ├── Dockerfile
│   │   ├── orders_app/
│   │   └── config/
│   └── notification-service/  # Notification consumer
│       ├── manage.py
│       ├── requirements.txt
│       ├── Dockerfile
│       ├── notifications_app/
│       └── config/
├── k8s/                       # Kubernetes manifests
│   ├── user-service.yaml
│   ├── order-service.yaml
│   ├── notification-service.yaml
│   ├── kafka.yaml
│   └── redis.yaml
├── docker-compose.yml
└── README.md
```

## Service Descriptions

### User Service
- REST API for user CRUD operations
- Caches user data in Redis
- Port: 8001

### Order Service
- REST API for order creation
- Publishes order events to Kafka
- Uses Redis caching
- Port: 8002

### Notification Service
- Consumes Kafka topics for order events
- Sends notifications (logs for now, can be extended to email/SMS)
- Port: 8003

## Next Steps

1. **Explore Services**: Review code in each service to understand the structure
2. **Add Database**: Include PostgreSQL for persistence
3. **Add API Gateway**: Implement Kong or nginx as reverse proxy
4. **Monitoring**: Add Prometheus & Grafana for metrics
5. **Logging**: Integrate ELK stack (Elasticsearch, Logstash, Kibana)
6. **Service Discovery**: Use Consul or Kubernetes DNS

## Common Commands

```bash
# View logs
docker-compose logs -f user-service

# Stop services
docker-compose down

# Remove volumes
docker-compose down -v

# Deploy to Kubernetes
kubectl apply -f k8s/

# Check deployment status
kubectl get deployments
kubectl get pods
```

## Learning Resources

- Django: https://docs.djangoproject.com/
- Kafka: https://kafka.apache.org/documentation/
- Docker: https://docs.docker.com/
- Kubernetes: https://kubernetes.io/docs/
- Redis: https://redis.io/documentation/
