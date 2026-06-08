import json

collection = {
    "info": {
        "name": "Restaurant Management System",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
    },
    "item": [
        {
            "name": "User & Auth Service",
            "item": [
                {
                    "name": "Register",
                    "request": {
                        "method": "POST",
                        "header": [],
                        "body": {
                            "mode": "raw",
                            "raw": "{\\\"name\\\": \\\"Admin\\\", \\\"email\\\": \\\"admin@test.com\\\", \\\"password\\\": \\\"password\\\", \\\"password_confirmation\\\": \\\"password\\\", \\\"role\\\": \\\"admin\\\"}",
                            "options": {"raw": {"language": "json"}}
                        },
                        "url": {"raw": "http://localhost:8000/api/register", "protocol": "http", "host": ["localhost"], "port": "8000", "path": ["api", "register"]}
                    }
                },
                {
                    "name": "Login",
                    "request": {
                        "method": "POST",
                        "header": [],
                        "body": {
                            "mode": "raw",
                            "raw": "{\\\"email\\\": \\\"admin@test.com\\\", \\\"password\\\": \\\"password\\\"}",
                            "options": {"raw": {"language": "json"}}
                        },
                        "url": {"raw": "http://localhost:8000/api/login", "protocol": "http", "host": ["localhost"], "port": "8000", "path": ["api", "login"]}
                    }
                },
                {
                    "name": "GraphQL - Get Users",
                    "request": {
                        "method": "POST",
                        "header": [],
                        "body": {
                            "mode": "graphql",
                            "graphql": {"query": "query {\\n  users {\\n    data {\\n      id\\n      name\\n      email\\n      role\\n    }\\n  }\\n}", "variables": ""}
                        },
                        "url": {"raw": "http://localhost:8000/graphql", "protocol": "http", "host": ["localhost"], "port": "8000", "path": ["graphql"]}
                    }
                }
            ]
        },
        {
            "name": "Menu & Inventory Service",
            "item": [
                {
                    "name": "Get Menus",
                    "request": {
                        "method": "GET",
                        "header": [],
                        "url": {"raw": "http://localhost:8001/api/menus", "protocol": "http", "host": ["localhost"], "port": "8001", "path": ["api", "menus"]}
                    }
                },
                {
                    "name": "Create Menu",
                    "request": {
                        "method": "POST",
                        "header": [],
                        "body": {
                            "mode": "raw",
                            "raw": "{\\\"name\\\": \\\"Nasi Goreng\\\", \\\"description\\\": \\\"Fried Rice\\\", \\\"price\\\": 25.00, \\\"stock\\\": 100}",
                            "options": {"raw": {"language": "json"}}
                        },
                        "url": {"raw": "http://localhost:8001/api/menus", "protocol": "http", "host": ["localhost"], "port": "8001", "path": ["api", "menus"]}
                    }
                }
            ]
        },
        {
            "name": "Order & Reservation Service",
            "item": [
                {
                    "name": "Create Reservation",
                    "request": {
                        "method": "POST",
                        "header": [],
                        "body": {
                            "mode": "raw",
                            "raw": "{\\\"customer_name\\\": \\\"John Doe\\\", \\\"table_number\\\": 5, \\\"reservation_time\\\": \\\"2023-12-01 19:00:00\\\"}",
                            "options": {"raw": {"language": "json"}}
                        },
                        "url": {"raw": "http://localhost:8002/api/reservations", "protocol": "http", "host": ["localhost"], "port": "8002", "path": ["api", "reservations"]}
                    }
                },
                {
                    "name": "Create Order",
                    "request": {
                        "method": "POST",
                        "header": [],
                        "body": {
                            "mode": "raw",
                            "raw": "{\\\"customer_name\\\": \\\"John Doe\\\", \\\"items\\\": [{\\\"menu_id\\\": 1, \\\"quantity\\\": 2, \\\"price\\\": 25.00}]}",
                            "options": {"raw": {"language": "json"}}
                        },
                        "url": {"raw": "http://localhost:8002/api/orders", "protocol": "http", "host": ["localhost"], "port": "8002", "path": ["api", "orders"]}
                    }
                }
            ]
        },
        {
            "name": "Hasura GraphQL",
            "item": [
                {
                    "name": "Get Orders via Hasura",
                    "request": {
                        "method": "POST",
                        "header": [
                            {"key": "x-hasura-admin-secret", "value": "myadminsecretkey"}
                        ],
                        "body": {
                            "mode": "graphql",
                            "graphql": {"query": "query {\\n  orders {\\n    id\\n    customer_name\\n    total_amount\\n    order_items {\\n      menu_id\\n      quantity\\n    }\\n  }\\n}", "variables": ""}
                        },
                        "url": {"raw": "http://localhost:8080/v1/graphql", "protocol": "http", "host": ["localhost"], "port": "8080", "path": ["v1", "graphql"]}
                    }
                }
            ]
        }
    ]
}

with open("postman_collection.json", "w") as f:
    json.dump(collection, f, indent=2)

print("Postman collection generated.")
