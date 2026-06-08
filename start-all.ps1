$ErrorActionPreference = "Stop"

function Wait-ForContainer {
    param([string]$container)
    Write-Host "Waiting for $container to be ready..."
    $ready = $false
    while (-not $ready) {
        $result = docker exec $container php artisan --version 2>&1
        if ($LASTEXITCODE -eq 0) {
            $ready = $true
        } else {
            Start-Sleep -Seconds 2
        }
    }
    Write-Host "READY: $container is ready."
}

Write-Host "Creating Docker network 'restaurant-net' if not exists..."
$networkExists = docker network ls --filter name=^restaurant-net$ --format "{{.Name}}"
if (-not $networkExists) {
    docker network create restaurant-net
}

Write-Host "Starting all containers via docker-compose..."
docker-compose up -d --build

Write-Host "Waiting for databases to initialize..."
Start-Sleep -Seconds 15

Wait-ForContainer "user-service-app"
Write-Host "Running migrations and seeding for User Service..."
docker exec user-service-app php artisan migrate:refresh --seed

Wait-ForContainer "menu-service-app"
Write-Host "Running migrations and seeding for Menu Service..."
docker exec menu-service-app php artisan migrate:refresh --seed
Write-Host "Starting queue worker in Menu Service..."
docker exec -d menu-service-app php artisan queue:work rabbitmq

Wait-ForContainer "order-service-app"
Write-Host "Running migrations and seeding for Order Service..."
docker exec order-service-app php artisan migrate:refresh --seed

Wait-ForContainer "notification-service-app"
Write-Host "Running migrations and seeding for Notification Service..."
docker exec notification-service-app php artisan migrate:refresh --seed
Write-Host "Starting queue worker in Notification Service..."
docker exec -d notification-service-app php artisan queue:work rabbitmq

Write-Host "All services have been started and configured successfully."
Write-Host "Hasura GraphQL Console available at: http://localhost:8080"

