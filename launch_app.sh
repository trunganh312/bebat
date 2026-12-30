#!/usr/bin/env bash
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

# 1. Kiểm tra xem port 8008 đã hoạt động chưa
if ! curl -s http://127.0.0.1:8008/api/v1/system/config/ > /dev/null 2>&1; then
    echo "Đang khởi động Bebat Studio..."
    nohup "$DIR/api/.venv/bin/python" "$DIR/desktop_app.py" > "$DIR/app.log" 2>&1 &
    for i in {1..15}; do
        if curl -s http://127.0.0.1:8008/api/v1/system/config/ > /dev/null 2>&1; then
            break
        fi
        sleep 0.5
    done
fi

# 2. Mở trình duyệt Web UI
if which xdg-open > /dev/null 2>&1; then
    xdg-open "http://localhost:8008" > /dev/null 2>&1 &
elif which google-chrome > /dev/null 2>&1; then
    google-chrome "http://localhost:8008" > /dev/null 2>&1 &
elif which sensible-browser > /dev/null 2>&1; then
    sensible-browser "http://localhost:8008" > /dev/null 2>&1 &
fi
