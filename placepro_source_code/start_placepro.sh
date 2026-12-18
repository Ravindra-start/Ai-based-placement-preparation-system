#!/bin/bash
# =============================================================
# PlacePro — Startup Script
# Run this once after every Mac reboot to start the app.
# Usage:  bash start_placepro.sh
# =============================================================

DATADIR="/Users/pavaniravi/placepro_db"
SOCKET="/tmp/mysql_placepro.sock"
PID_FILE="/tmp/mysql_placepro.pid"
PORT=3307
MYSQL_BIN="/Applications/XAMPP/xamppfiles/bin/mysql"
MYSQLD_BIN="/Applications/XAMPP/xamppfiles/sbin/mariadbd"
PROJECT_DIR="/Users/pavaniravi/project"

echo ""
echo "============================================"
echo "  PlacePro Startup"
echo "============================================"

# ── Step 1: Check if MySQL is already running ─────────────────
if nc -z 127.0.0.1 $PORT 2>/dev/null; then
    echo "[MySQL]  Already running on port $PORT — skipping start."
else
    echo "[MySQL]  Starting database..."
    "$MYSQLD_BIN" \
        --no-defaults \
        --user="$(whoami)" \
        --datadir="$DATADIR" \
        --socket="$SOCKET" \
        --port=$PORT \
        --bind-address=127.0.0.1 \
        --tmpdir=/tmp \
        --pid-file="$PID_FILE" \
        --innodb-data-home-dir="$DATADIR" \
        --innodb-log-group-home-dir="$DATADIR" \
        --log-error="$DATADIR/mariadbd.log" &

    echo "[MySQL]  Waiting for database to be ready..."
    for i in {1..15}; do
        sleep 1
        if nc -z 127.0.0.1 $PORT 2>/dev/null; then
            echo "[MySQL]  Ready!"
            break
        fi
        if [ $i -eq 15 ]; then
            echo "[MySQL]  ERROR: Database did not start in time."
            echo "         Check log: $DATADIR/mariadbd.log"
            exit 1
        fi
    done
fi

# ── Step 2: Start Flask ───────────────────────────────────────
echo "[Flask]  Starting PlacePro web server..."
cd "$PROJECT_DIR"
source venv/bin/activate
python app.py &
FLASK_PID=$!

sleep 2

echo ""
echo "============================================"
echo "  PlacePro is RUNNING"
echo "============================================"
echo "  Local:   http://127.0.0.1:5001"
echo "  Network: http://$(ipconfig getifaddr en0 2>/dev/null || echo 'check-your-ip'):5001"
echo ""
echo "  Press Ctrl+C to stop Flask."
echo "  (Database keeps running in background)"
echo "============================================"
echo ""

# Keep script alive so Ctrl+C stops Flask cleanly
wait $FLASK_PID
