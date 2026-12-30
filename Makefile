.PHONY: desktop build-ui check-key api app migrate seed clean

desktop:
	api/.venv/bin/python desktop_app.py

build-ui:
	cd app/dashboard && pnpm generate

check-key:
	cd api && .venv/bin/python scripts/check_api_key.py

api:
	cd api && .venv/bin/python manage.py runserver 0.0.0.0:8008

app:
	cd app/dashboard && pnpm dev

migrate:
	cd api && .venv/bin/python manage.py migrate

seed:
	cd api && .venv/bin/python scripts/seed_products.py
	cd api && .venv/bin/python scripts/sync_raw_videos.py

all:
	@echo "Dùng ./run_databases.sh sau đó chạy riêng 'make api' và 'make app'"
