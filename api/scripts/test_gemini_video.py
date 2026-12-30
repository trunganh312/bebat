import os
import sys
import time
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bebat.settings")

import django
django.setup()

from django.conf import settings
import google.generativeai as genai

genai.configure(api_key=settings.GEMINI_API_KEY, transport="rest")
file_path = "/home/ocg/workspace/bebat-platform/api/media/inputs/tiktok_7525051600876932370_1789307479_492.mp4"

print("Uploading file to Google AI Files API...")
t0 = time.time()
video_file = genai.upload_file(path=file_path)
print(f"Uploaded: {video_file.name}, initial state: {video_file.state.name}, took {time.time() - t0:.2f}s")

# Wait for processing if necessary
while video_file.state.name == "PROCESSING":
    print("Waiting for Google AI video processing...")
    time.sleep(2)
    video_file = genai.get_file(video_file.name)

if video_file.state.name == "FAILED":
    raise RuntimeError("Google AI video processing failed.")

print(f"File ready! State: {video_file.state.name}")

# Use gemini-2.5-flash for fast and accurate multimodal video analysis
model = genai.GenerativeModel("gemini-2.5-flash")

prompt = """
Bạn là Chuyên gia đạo diễn dựng phim video ngắn TikTok triệu view cho ngành Bể bạt nuôi thủy sản.
Hãy xem kỹ toàn bộ video và phân tích các phân cảnh (scenes).
Mục tiêu: Tìm các đoạn gay cấn, cảnh đẹp, hành động hấp dẫn (cá quẫy, rốn xả nước chảy mạnh, bạt căng, nuôi lươn...) và lọc bỏ các đoạn rung lắc mờ nhòe.

Trả về kết quả dưới dạng JSON thuần túy (không kèm markdown):
{
  "summary": "Tóm tắt nội dung video trong 1 câu",
  "scenes": [
    {
      "start": 0.0,
      "end": 4.5,
      "tag": "hook_highlight | feature_broll | water_drain | fish_eel | canvas_quality | setup_diy | junk",
      "description": "Mô tả ngắn cảnh quay và hành động diễn ra",
      "visual_score": 8.5,
      "is_hook": true,
      "is_junk": false
    }
  ],
  "best_hook": {
    "start": 0.0,
    "end": 4.0,
    "description": "Đoạn bắt mắt nhất để đặt vào 3-4 giây đầu giữ chân người xem"
  },
  "tags": ["be_bat", "nuoi_ca", "van_xa_day"]
}
"""

t1 = time.time()
print("Generating video analysis from Gemini...")
res = model.generate_content([video_file, prompt])
print(f"Gemini analysis done in {time.time() - t1:.2f}s!")
print("\n--- RAW RESPONSE ---")
print(res.text)

# Cleanup
try:
    genai.delete_file(video_file.name)
    print("Cleaned up temporary Google AI file.")
except Exception as e:
    print("Cleanup notice:", e)
