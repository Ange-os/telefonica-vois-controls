#!/bin/sh
# Primera vez en el VPS (CloudPanel ya apunta a 127.0.0.1:5173).
# Uso: sh deploy/vps-first-boot.sh

set -eu

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Editá .env: POSTGRES_PASSWORD, JWT_SECRET, CORS_ORIGINS=https://telefonica.xia.ar, DEEPSEEK_API_KEY"
  exit 1
fi

docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml ps
echo "Listo. Probar: curl -sS http://127.0.0.1:5173/health"
