#!/bin/bash
set -e
echo "🌐 Đang khởi động Cloudflare Tunnel (bebat-tunnel) cho domain bebat-trongtrung.io.vn..."
cloudflared tunnel run bebat-tunnel
