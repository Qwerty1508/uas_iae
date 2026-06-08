#!/bin/bash

set -e  # Stop the script if any command fails

wait_for_container() {
  local container=$1
  echo "⏳ Waiting for $container to be ready..."
  until docker exec "$container" php artisan --version >/dev/null 2>&1; do
    sleep 2
  done
  echo "✅ $container is ready."
}

# Create Docker network if it doesn't exist
echo "🔧 Creating Docker network 'restaurant-net' if not exists..."
docker network inspect restaurant-net >/dev/null 2>&1 || \
docker network create restaurant-net

echo "🚀 Starting all containers via docker-compose..."
docker-compose up -d --build

# Wait for databases to be ready
echo "⏳ Waiting for databases to initialize..."
sleep 15

wait_for_container user-service-app
echo "✅ Running migrations and seeding for User Service..."
docker exec user-service-app php artisan migrate:refresh --seed

wait_for_container menu-service-app
echo "✅ Running migrations and seeding for Menu Service..."
docker exec menu-service-app php artisan migrate:refresh --seed
echo "🚀 Starting queue worker in Menu Service..."
docker exec -d menu-service-app php artisan queue:work rabbitmq

wait_for_container order-service-app
echo "✅ Running migrations and seeding for Order Service..."
docker exec order-service-app php artisan migrate:refresh --seed

wait_for_container notification-service-app
echo "✅ Running migrations and seeding for Notification Service..."
docker exec notification-service-app php artisan migrate:refresh --seed
echo "🚀 Starting queue worker in Notification Service..."
docker exec -d notification-service-app php artisan queue:work rabbitmq

echo "✅ All services have been started and configured successfully."
echo "🔗 Hasura GraphQL Console available at: http://localhost:8080"
