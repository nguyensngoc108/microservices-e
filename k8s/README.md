# Kubernetes Deployment Instructions

## Prerequisites

- Minikube or Kubernetes cluster running
- kubectl configured
- Docker images built and pushed to a registry

## Deployment Steps

### 1. Update Image Names

Before deploying, update the image names in the YAML files to match your Docker registry:

```bash
# Replace yourusername with your Docker Hub username or registry
sed -i 's|yourusername|your-docker-username|g' *.yaml
```

### 2. Deploy Infrastructure

Start by deploying Redis and Kafka (required by services):

```bash
kubectl apply -f redis.yaml
kubectl apply -f kafka.yaml

# Wait for them to be ready
kubectl wait --for=condition=ready pod -l app=kafka --timeout=300s
```

### 3. Deploy Services

Deploy the microservices:

```bash
kubectl apply -f user-service.yaml
kubectl apply -f order-service.yaml
kubectl apply -f notification-service.yaml
```

### 4. Verify Deployment

```bash
# Check all pods
kubectl get pods

# Check services
kubectl get services

# View logs
kubectl logs -f deployment/user-service
kubectl logs -f deployment/order-service
kubectl logs -f deployment/notification-service
```

### 5. Access Services (Local Development with Minikube)

```bash
# Get service URLs
minikube service user-service
minikube service order-service
minikube service notification-service

# Or use port-forward for local access
kubectl port-forward svc/user-service 8001:8001 &
kubectl port-forward svc/order-service 8002:8002 &
kubectl port-forward svc/notification-service 8003:8003 &
```

### 6. Cleanup

```bash
kubectl delete -f notification-service.yaml
kubectl delete -f order-service.yaml
kubectl delete -f user-service.yaml
kubectl delete -f kafka.yaml
kubectl delete -f redis.yaml
```

## Notes

- Services use SQLite for persistence (ephemeral - data lost on pod restart)
- For production, use PostgreSQL or another persistent database
- Configure resource limits based on your cluster capacity
- Use persistent volumes for Redis and Kafka in production
- Implement ingress controller for external access management
