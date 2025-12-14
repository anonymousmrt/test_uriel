#!/bin/bash
set -e

echo "🚀 Starting CSV Data Transformer API..."

# Fix permissions cho uploads directory
echo "🔧 Setting up uploads directory permissions..."
mkdir -p /app/uploads
chmod 755 /app/uploads

# Nếu có UID/GID từ environment, set ownership
# Lưu ý: Chỉ hoạt động nếu chạy với root user
if [ "$(id -u)" = "0" ] && [ -n "$HOST_UID" ] && [ -n "$HOST_GID" ]; then
    echo "👤 Setting ownership to UID:$HOST_UID GID:$HOST_GID"
    chown -R $HOST_UID:$HOST_GID /app/uploads
elif [ "$(id -u)" = "0" ]; then
    # Nếu chạy root và không có UID/GID, set cho appuser
    chown -R appuser:appuser /app/uploads
fi

echo "✅ Permissions configured!"
echo "   Directory: /app/uploads"
echo "   Permissions: 755 (rwxr-xr-x)"

# Nếu đang chạy root, switch sang appuser trước khi exec
if [ "$(id -u)" = "0" ]; then
    echo "🔄 Switching to appuser..."
    exec gosu appuser "$@"
else
    # Execute the main command (uvicorn)
    exec "$@"
fi

