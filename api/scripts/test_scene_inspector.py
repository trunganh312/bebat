import os
import sys
import json
import time
import subprocess
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bebat.settings")

import django
django.setup()

from django.conf import settings
from apps.core.ai_client import get_ffmpeg_bin
from apps.videos.models import VideoRaw
import google.generativeai as genai

raw = VideoRaw.objects.filter(is_active=True).exclude(file="").first()
video_path = raw.file.path
duration = raw.duration

print(f"Testing video: {raw.title} ({duration:.1f}s)")
ffmpeg = get_ffmpeg_bin()

# Trích xuất đúng 6 khung hình đại diện trải đều dọc timeline
sample_count = 6
intervals = [round((i + 0.5) * (duration / sample_count), 1) for i in range(sample_count)]

with tempfile.TemporaryDirectory() as td:
    content_parts = [
        "Bạn là Chuyên gia đạo diễn video ngắn TikTok triệu view cho Bể bạt nuôi thủy sản (Bể bạt Trọng Trung).\n"
        f"Dưới đây là {len(intervals)} khung hình đại diện theo mốc thời gian của clip:\n"
    ]

    t0 = time.time()
    for i, sec in enumerate(intervals):
        frame_file = os.path.join(td, f"frame_{i:02d}.jpg")
        cmd = [
            ffmpeg, "-y",
            "-ss", str(sec),
            "-i", video_path,
            "-vframes", "1",
            "-vf", "scale=480:-1",
            "-q:v", "5",
            frame_file
        ]
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        with open(frame_file, "rb") as f:
            img_bytes = f.read()
        content_parts.append(f"--- MỐC THỜI GIAN {sec:.1f}s ---")
        content_parts.append({"mime_type": "image/jpeg", "data": img_bytes})

    print(f"Extracted {sample_count} frames in {time.time() - t0:.2f}s")

    prompt = """
Hãy xem các khung hình trên và trả về kết quả JSON DUY NHẤT (không bọc mã markdown ```json, không thêm chữ gì ngoài JSON):
{
  "summary": "Tóm tắt ngắn gọn nội dung clip trong 1 câu",
  "scenes": [
    {
      "start": 0.0,
      "end": 8.0,
      "tag": "hook_highlight",
      "description": "Mô tả ngắn cảnh quay và hành động diễn ra",
      "visual_score": 8.5,
      "is_hook": true,
      "is_junk": false
    }
  ],
  "best_hook": {
    "start": 0.0,
    "end": 4.0,
    "description": "Đoạn bắt mắt nhất để đặt vào 3-4 giây đầu giữ chân người xem",
    "visual_score": 9.0
  },
  "tags": ["be_bat", "nuoi_ca", "van_xa_day"]
}
"""
    content_parts.append(prompt)

    genai.configure(api_key=settings.GEMINI_API_KEY, transport="rest")
    model = genai.GenerativeModel("gemini-3.8-flash")

    t1 = time.time()
    print("Calling Gemini 3.8 Flash for scene inspection...")
    res = model.generate_content(content_parts, request_options={"timeout": 20})
    print(f"Gemini responded in {time.time() - t1:.2f}s!")
    print("\n--- JSON OUTPUT ---")
    print(res.text)
