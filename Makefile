.PHONY: help build up down logs clean test

help:
	@echo "Available commands:"
	@echo "  make build       - Build Docker images"
	@echo "  make up          - Start services with Docker Compose"
	@echo "  make down        - Stop services"
	@echo "  make logs        - Show logs from all services"
	@echo "  make test        - Run tests"
	@echo "  make clean       - Clean up volumes and containers"
	@echo "  make migrations  - Run Django migrations"
	@echo "  make k8s-deploy  - Deploy to Kubernetes"
	@echo "  make k8s-down    - Remove Kubernetes deployments"

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

ps:
	docker-compose ps

clean:
	docker-compose down -v
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

migrations:
	docker-compose run user-service python manage.py migrate
	docker-compose run order-service python manage.py migrate
	docker-compose run notification-service python manage.py migrate

test:
	docker-compose exec user-service python manage.py test
	docker-compose exec order-service python manage.py test
	docker-compose exec notification-service python manage.py test

k8s-deploy:
	kubectl apply -f k8s/redis.yaml
	kubectl apply -f k8s/kafka.yaml
	sleep 30
	kubectl apply -f k8s/user-service.yaml
	kubectl apply -f k8s/order-service.yaml
	kubectl apply -f k8s/notification-service.yaml

k8s-down:
	kubectl delete -f k8s/notification-service.yaml
	kubectl delete -f k8s/order-service.yaml
	kubectl delete -f k8s/user-service.yaml
	kubectl delete -f k8s/kafka.yaml
	kubectl delete -f k8s/redis.yaml

k8s-status:
	kubectl get pods
	kubectl get services

k8s-logs:
	kubectl logs -f deployment/user-service
	kubectl logs -f deployment/order-service
	kubectl logs -f deployment/notification-service
