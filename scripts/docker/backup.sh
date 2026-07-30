#!/bin/bash
# backup.sh - Backup PostgreSQL data

BACKUP_FILE="researchos_pg_backup_$(date +%Y%m%d_%H%M%S).sql"

echo "Backing up PostgreSQL database to $BACKUP_FILE..."
docker compose exec -T postgres pg_dump -U researchos researchos_db > "$BACKUP_FILE"

echo "Backup complete: $BACKUP_FILE"
