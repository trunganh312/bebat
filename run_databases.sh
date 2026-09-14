#!/bin/bash
# run_databases.sh - Khởi chạy isolated database cho dự án Bebat Platform
set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}=== Đang khởi chạy Bebat Platform Databases (PostgreSQL 5433, Redis 6385) ===${NC}"
docker compose -f .devcontainer/docker-compose.yml up -d

echo -e "\n${GREEN}✅ Databases đã khởi chạy thành công trong phân vùng độc lập!${NC}"
echo -e "PostgreSQL: 127.0.0.1:5433 (DB: bebat_db, User: bebat_user)"
echo -e "Redis: 127.0.0.1:6385"
docker compose -f .devcontainer/docker-compose.yml ps
