#!/bin/bash

# Exit immediately if a command exits with a non-zero status
set -e

# Determine which compose file to use
COMPOSE_FILE="${COMPOSE_FILE:-docker-compose/dev-docker-compose.yml}"
DC="docker compose -f $COMPOSE_FILE"

echo "--- Starting Deployment Script (using $COMPOSE_FILE) ---"

# 1. Build and Start Containers
echo "--- Building and starting containers ---"
$DC up -d --build

# 2. Wait for Database to be ready
echo "--- Waiting for database to initialize... ---"
# This checks if postgres is accepting connections on port 5432
while ! $DC exec db pg_isready -U ${DATABASE_USERNAME:-postgres}; do
  sleep 2
done
echo "--- Database is ready! ---"

# 3. Run Migrations
echo "--- Running database migrations ---"
$DC exec web python manage.py migrate --noinput

# 4. Collect Static Files
echo "--- Collecting static files ---"
$DC exec web python manage.py collectstatic --noinput

# 5. Seed Data Groups, Tags, and Resrouces. 
$DC exec web python manage.py loaddata groups
$DC exec web python manage.py loaddata tags
$DC exec web python manage.py seed_resources

echo "--- Deployment Complete! ---"