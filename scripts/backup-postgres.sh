#!/usr/bin/env bash
set -euo pipefail
BACKUP_DIR="$(dirname "$0")/../backups"
mkdir -p "$BACKUP_DIR"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
OUT_FILE="$BACKUP_DIR/handtoyou_${TIMESTAMP}.sql"

docker exec handtoyou-postgres pg_dump -U postgres handtoyou > "$OUT_FILE"
echo "✅ PostgreSQL backup saved to: $OUT_FILE"
