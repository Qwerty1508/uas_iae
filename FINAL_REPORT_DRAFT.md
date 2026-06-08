# Restaurant Management and Reservation System - Final Report

## 1. Project Overview

This project is a fully integrated backend system for a Restaurant Management and Reservation system using a Microservices architecture. It has been transformed from a base RESTful microservice repository to a robust, scalable restaurant management system. The architecture relies on isolated Docker containers, RESTful APIs, RabbitMQ for asynchronous communication, and a Dual GraphQL strategy (Manual and Hasura).

## 2. Microservice Architecture

The system is divided into four distinct microservices, each running in its own container with its own database, ensuring full isolation and decoupling.

### 2.1 User & Authentication Service (Port 8000)
- **Database:** `user_db` (MySQL)
- **Features:** Handles user registration, authentication, and role management (customer vs admin).
- **Tech Stack:** Laravel Sanctum provides secure token-based authentication. Additionally, Nuwave Lighthouse provides a manual GraphQL endpoint (`/graphql`) to query and mutate user data.

### 2.2 Menu & Inventory Service (Port 8001)
- **Database:** `menu_db` (MySQL)
- **Features:** Manages the restaurant's food and beverage catalog along with pricing. It acts as the source of truth for stock availability.
- **Tech Stack:** Laravel REST API. It contains a RabbitMQ Queue Worker that listens to the `order_stock_queue`.

### 2.3 Order & Reservation Service (Port 8002)
- **Database:** `order_db` (PostgreSQL)
- **Features:** Processes table bookings and food orders. When an order is placed, this service publishes a job to RabbitMQ to decrement stock asynchronously without blocking the client.
- **Tech Stack:** Laravel REST API. This service also serves as the data source for the **Hasura GraphQL Engine** (running on Port 8080), which auto-generates a powerful GraphQL API over the reservations and orders schema.

### 2.4 Notification Service (Port 8003)
- **Database:** `notification_db` (MySQL)
- **Features:** An isolated background service that simulates sending email or push notifications.
- **Tech Stack:** Runs exclusively as a RabbitMQ Queue Worker listening to `notification_queue`. When an order or reservation is created, this service processes the notification event asynchronously.

## 3. Data Flow: Asynchronous Order and Stock Processing

To demonstrate the robustness of the system, here is the step-by-step data flow when a user places a food order:

1. **Client Request:** The client sends a `POST /api/orders` request to the Order & Reservation Service (Port 8002) with the selected menu items and quantities.
2. **Synchronous DB Write:** The Order Service synchronously saves the order and order items into its PostgreSQL database (`order_db`), calculating the total amount.
3. **Asynchronous Dispatch (RabbitMQ):** Immediately after saving the order, the Order Service publishes an `OrderStockJob` to the `order_stock_queue` exchange on RabbitMQ. It also publishes a `NotificationJob` to the `notification_queue`. The client receives a `201 Created` response instantly without waiting for stock updates or emails.
4. **Queue Worker Processing (Menu Service):** The RabbitMQ Queue Worker running inside the Menu & Inventory Service picks up the message from `order_stock_queue`. It looks up the requested menu items in `menu_db` and decrements their stock values accordingly.
5. **Queue Worker Processing (Notification Service):** Simultaneously, the RabbitMQ Queue Worker in the Notification Service picks up the message from `notification_queue` and processes the simulated email confirmation, writing logs.

## 4. Dual GraphQL Implementation

- **Manual GraphQL:** The User Service implements a custom GraphQL schema using `nuwave/lighthouse`. This provides a tailored graph for specific UI needs, such as retrieving a user profile with strict security rules.
- **Hasura GraphQL:** A separate Hasura container connects directly to the `order_db` PostgreSQL database. It instantly provides rich CRUD capabilities, filtering, and subscriptions over orders and reservations, minimizing backend boilerplate code.

## 5. Deployment

The entire architecture is deployable via a single `docker-compose.yml` file and orchestrated via the `start-all.sh` script, which automates container building, database migrations, seeding, and queue worker initialization.
