#!/bin/sh
# Creates the FinPact database, all tables and the demo data.
# Usage (from the project root): sh deployment/setup_db.sh [mysql_user]
USER="${1:-root}"
mysql -u "$USER" -p < src/database/schema.sql && \
mysql -u "$USER" -p < src/database/seed.sql && \
echo "FinPact database ready."
