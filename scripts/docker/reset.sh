#!/bin/bash
# reset.sh - Stop and completely wipe the ResearchOS Docker Stack (DANGER)

echo "WARNING: This will DESTROY all data in PostgreSQL, Redis, and MinIO."
read -p "Are you sure you want to continue? [y/N] " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]
then
    echo "Destroying ResearchOS Docker Stack and volumes..."
    docker compose down -v
    echo "Stack and volumes destroyed."
else
    echo "Aborted."
fi
