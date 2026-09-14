.PHONY: db api app migrate superuser test clean

db:
	./run_databases.sh

api:
	cd api && .venv/bin/python manage.py runserver 0.0.0.0:8000

app:
	cd app/dashboard && pnpm dev

migrate:
	cd api && .venv/bin/python manage.py migrate

superuser:
	cd api && .venv/bin/python scripts/create_superuser.py

seed:
	cd api && .venv/bin/python scripts/seed_products.py
	cd api && .venv/bin/python scripts/sync_raw_videos.py

all:
	@echo "Dùng ./run_databases.sh sau đó chạy riêng 'make api' và 'make app'"
