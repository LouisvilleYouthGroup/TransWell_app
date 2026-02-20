#!/bin/bash

# Exit immediately if a command exits with a non-zero status
set -e

echo "--- Starting Deployment Script ---"

# 1. Build and Start Containers
echo "--- Building and starting containers ---"
docker compose up -d --build

# 2. Wait for Database to be ready
echo "--- Waiting for database to initialize... ---"
# This checks if postgres is accepting connections on port 5432
while ! docker compose exec db pg_isready -U ${DATABASE_USERNAME:-postgres}; do
  sleep 2
done
echo "--- Database is ready! ---"

# 3. Run Migrations
echo "--- Running database migrations ---"
docker compose exec web python manage.py migrate --noinput

# 4. Collect Static Files
echo "--- Collecting static files ---"
docker compose exec web python manage.py collectstatic --noinput

# 5. Seed Data Groups, Tags, and Resrouces. 
docker compose exec web python manage.py loaddata groups
docker compose exec web python manage.py loaddata tags
docker compose exec web python manage.py seed_resources

echo "--- Deployment Complete! ---"