#!/usr/bin/env python3
"""
Đóng gói Bebat Studio thành 1 file ZIP "sạch" để đưa cho máy khác trong nhà dùng (Windows, giải nén là chạy).

ZIP KHÔNG chứa dữ liệu/khóa của máy bạn:
  - api/db.sqlite3 (token Facebook/YouTube, hồ sơ shop...) -> máy mới tự tạo DB trống + dữ liệu mẫu
  - config.env và api/.env (API key AI, OAuth/TikTok client secret...) -> config.env thay bằng bản trống; api/.env bỏ hẳn
  - api/initial_data.json (dữ liệu demo: video, kịch bản...)
  - api/media, app.log, .venv, node_modules, .git, profile đăng nhập TikTok
Chạy:  python3 make_portable_zip.py   ->  dist/BebatStudio_Portable.zip
"""
import os
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist" / "BebatStudio_Portable.zip"

EXCLUDE_DIRS = {".git", ".nuxt", ".venv", "venv", "node_modules", "__pycache__", "dist", ".idea", ".vscode", ".claude"}
EXCLUDE_PREFIXES = ("api/media/", "api/storage/voices/clones/_private/", "api/staticfiles/admin/", "api/verification_files/")
EXCLUDE_FILES = {"api/db.sqlite3", "api/db.sqlite3-journal", "config.env", "api/.env", "api/.env.local", "api/initial_data.json", "app.log", ".DS_Store"}
EXCLUDE_SUFFIXES = (".pyc", ".log")

BLANK_CONFIG = """# BEBAT STUDIO - CẤU HÌNH (mỗi người tự điền key của mình, hoặc nhập trong giao diện app: Cài Đặt AI)
AI_BASE_URL=
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.0-flash
TTS_SPEED=1.15
PORT=8008
"""


# Gói vieneu cài thêm package top-level "apps" và "examples" (ví dụ Gradio). Trên Windows, site-packages đứng
# trước thư mục api trong sys.path nên "apps" của vieneu sẽ che mất "apps" của dự án -> lỗi "No module named apps.core".
STRAY_TOP_LEVEL = ("python_runtime/site-packages/apps/", "python_runtime/site-packages/examples/")


def should_skip(rel: str) -> bool:
    if rel.startswith(STRAY_TOP_LEVEL):
        return True
    parts = rel.split("/")
    if any(p in EXCLUDE_DIRS for p in parts):
        return True
    if rel in EXCLUDE_FILES or rel.endswith(EXCLUDE_SUFFIXES):
        return True
    return rel.startswith(EXCLUDE_PREFIXES)


def main() -> int:
    OUT.parent.mkdir(exist_ok=True)
    if OUT.exists():
        OUT.unlink()
    count = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
            for name in files:
                path = Path(base) / name
                rel = path.relative_to(ROOT).as_posix()
                if should_skip(rel):
                    continue
                z.write(path, f"BebatStudio/{rel}")
                count += 1
        z.writestr("BebatStudio/config.env", BLANK_CONFIG)
        z.writestr("BebatStudio/api/media/.keep", "")
    print(f"OK: {count} file -> {OUT} ({OUT.stat().st_size / 1e6:.0f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
