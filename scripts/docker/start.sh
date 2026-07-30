#!/bin/bash
# start.sh - Start the ResearchOS Production Stack

echo "Starting ResearchOS Docker Stack..."
docker compose up -d

echo "Waiting for services to become healthy..."
sleep 5
docker compose ps

echo "ResearchOS is available at http://localhost/"
