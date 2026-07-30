#!/bin/bash
# restore.sh - Restore PostgreSQL data

if [ -z "$1" ]; then
    echo "Usage: ./restore.sh <backup_file.sql>"
    exit 1
fi

BACKUP_FILE=$1

if [ ! -f "$BACKUP_FILE" ]; then
    echo "File not found: $BACKUP_FILE"
    exit 1
fi

echo "WARNING: This will overwrite current database data!"
read -p "Are you sure you want to continue? [y/N] " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]
then
    echo "Restoring database from $BACKUP_FILE..."
    cat "$BACKUP_FILE" | docker compose exec -T postgres psql -U researchos researchos_db
    echo "Restore complete."
else
    echo "Aborted."
fi
