#!/bin/bash
# Double-click this file to start PlacePro

DATADIR="/Users/pavaniravi/placepro_db"
SOCKET="/tmp/mysql_placepro.sock"
PORT=3307
MYSQL_BIN="/Applications/XAMPP/xamppfiles/bin/mysql"
MYSQLD_BIN="/Applications/XAMPP/xamppfiles/sbin/mariadbd"
PROJECT_DIR="/Users/pavaniravi/project"

clear
echo "============================================"
echo "       PlacePro — AI Placement System"
echo "============================================"
echo ""

# ── Start MySQL if not already running ───────────────────────
if nc -z 127.0.0.1 $PORT 2>/dev/null; then
    echo "✅ Database already running."
else
    echo "🔄 Starting database..."
    "$MYSQLD_BIN" \
        --no-defaults \
        --user="$(whoami)" \
        --datadir="$DATADIR" \
        --socket="$SOCKET" \
        --port=$PORT \
        --bind-address=127.0.0.1 \
        --tmpdir=/tmp \
        --pid-file=/tmp/mysql_placepro.pid \
        --innodb-data-home-dir="$DATADIR" \
        --innodb-log-group-home-dir="$DATADIR" \
        --log-error="$DATADIR/mariadbd.log" &

    for i in {1..15}; do
        sleep 1
        if nc -z 127.0.0.1 $PORT 2>/dev/null; then
            echo "✅ Database ready."
            break
        fi
    done
fi

# ── Start Flask ───────────────────────────────────────────────
echo "🔄 Starting web server..."
cd "$PROJECT_DIR"
source venv/bin/activate
python app.py &

sleep 2

# ── Open browser automatically ────────────────────────────────
open "http://127.0.0.1:5001"

echo ""
echo "============================================"
echo "✅ PlacePro is RUNNING!"
echo ""
echo "   http://127.0.0.1:5001"
echo ""
echo "   Close this window to stop the server."
echo "============================================"

wait
