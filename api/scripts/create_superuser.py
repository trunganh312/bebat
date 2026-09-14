import os
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bebat.settings")
import django
django.setup()

from django.contrib.auth.models import User

username = "admin"
email = "admin@bebat.local"
password = "admin"

if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username=username, email=email, password=password)
    print(f"✅ Superuser created: Username='{username}', Password='{password}'")
else:
    print(f"ℹ️ Superuser '{username}' already exists.")
