import os

def write_env(path, db_conn, db_host, db_port, db_name, queue_conn, extra_lines=""):
    env_content = f"""APP_NAME=Laravel
APP_ENV=local
APP_KEY=base64:7K/b1zZ4yO0u7F9Q+X2P1h9B4U8xW7E3s9L8V4M3n9c=
APP_DEBUG=true
APP_URL=http://localhost

LOG_CHANNEL=stack
LOG_DEPRECATIONS_CHANNEL=null
LOG_LEVEL=debug

DB_CONNECTION={db_conn}
DB_HOST={db_host}
DB_PORT={db_port}
DB_DATABASE={db_name}
DB_USERNAME=root
DB_PASSWORD=secret

BROADCAST_DRIVER=log
CACHE_DRIVER=file
FILESYSTEM_DISK=local
QUEUE_CONNECTION={queue_conn}
SESSION_DRIVER=file
SESSION_LIFETIME=120

{extra_lines}
"""
    with open(path, "w") as f:
        f.write(env_content)

rabbitmq_config = """
RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
RABBITMQ_USER=guest
RABBITMQ_PASSWORD=guest
RABBITMQ_VHOST=/
"""

write_env("user-service/.env", "mysql", "user-service-db", "3306", "user_db", "sync")
write_env("menu-service/.env", "mysql", "menu-service-db", "3306", "menu_db", "rabbitmq", rabbitmq_config)
write_env("order-service/.env", "pgsql", "order-service-db", "5432", "order_db", "rabbitmq", rabbitmq_config)
write_env("notification-service/.env", "mysql", "notification-service-db", "3306", "notification_db", "rabbitmq", rabbitmq_config)

print("Environment files generated.")
