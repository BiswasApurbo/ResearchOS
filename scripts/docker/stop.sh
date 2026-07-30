#!/bin/bash
# stop.sh - Stop the ResearchOS Production Stack

echo "Stopping ResearchOS Docker Stack..."
docker compose down

echo "Stack stopped. Data volumes are preserved."
