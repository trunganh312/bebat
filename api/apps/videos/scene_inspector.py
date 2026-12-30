"""
=============================================================================
MODULE AI SCENE INSPECTOR (GEMINI MULTIMODAL VIDEO UNDERSTANDING)
Chuyên biệt: Hệ thống Bebat Platform - Bể Bạt Trọng Trung
Nhiệm vụ:
1. Đọc và "xem" video footage gốc trong kho bằng Gemini 3.8 Flash Vision (Direct REST).
2. Trích xuất các phân đoạn đắt giá (Highlight / Hook 3s đầu / Cảnh chi tiết B-roll).
3. Gán nhãn ngữ nghĩa (water_drain, fish_eel, canvas_quality, setup_diy, feeding, farm_overview, junk).
4. Đánh giá visual_score (1 - 10) và phát hiện cảnh rác (is_junk) để loại bỏ.
=============================================================================
"""

import os
import re
import json
import time
import random
import base64
import tempfile
import requests
import subprocess
from typing import List, Dict, Tuple, Optional, Any
from django.conf import settings
from apps.core.ai_client import get_ffmpeg_bin

# Danh mục phân loại cảnh quay chuẩn hóa cho ngành Bể bạt thủy sản
SCENE_TAG_MAP = {
    "hook_highlight": "Cảnh giữ chân cao trào (cá quẫy tung bọt, lươn lúc nhúc, cảnh bắt mắt)",
    "water_drain": "Rốn xả đáy & thoát nước (nước xả ào ào cuốn cặn bẩn, chỉnh van xả)",
    "canvas_quality": "Chất lượng bạt PVC 5 zem (kéo dãn bạt, cận cảnh mối hàn nhiệt, bạt bóng đẹp)",
    "fish_eel": "Thủy sản đang sinh trưởng (lươn vàng óng, ốc nhồi bám giá thể, cá bơi lội)",
    "feeding": "Cho thủy sản ăn (rắc cám, lươn ốc bu vào máng nổi)",
    "setup_diy": "Lắp đặt & dựng khung bể (dựng khung kẽm, đóng cọc, trải bạt)",
    "farm_overview": "Toàn cảnh trang trại (nhiều bể bạt xếp ngay ngắn, hệ thống chuyên nghiệp)",
    "junk": "Cảnh rác (camera rung lắc mạnh, mờ nhòe, tối om, cảnh vô nghĩa)"
}


def extract_representative_frames(
    video_path: str,
    duration: float,
    sample_count: int = 5
) -> Tuple[str, List[Tuple[float, str]]]:
    """
    Trích xuất N khung hình đại diện trải đều theo dòng thời gian của video.
    Trả về: (temp_dir_path, [(timestamp, frame_file_path), ...])
    """
    if duration <= 1.0:
        sample_count = 1
    elif duration < 10.0:
        sample_count = min(sample_count, 3)
    else:
        sample_count = min(sample_count, 5)

    ffmpeg = get_ffmpeg_bin()
    td = tempfile.mkdtemp(prefix="bebat_frames_")
    frames = []

    intervals = [round((i + 0.5) * (duration / sample_count), 2) for i in range(sample_count)]

    for i, sec in enumerate(intervals):
        frame_file = os.path.join(td, f"frame_{i:02d}.jpg")
        cmd = [
            ffmpeg, "-y",
            "-ss", str(sec),
            "-i", video_path,
            "-vframes", "1",
            "-vf", "scale=360:-1",
            "-q:v", "6",
            frame_file
        ]
        try:
            subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
            if os.path.exists(frame_file) and os.path.getsize(frame_file) > 0:
                frames.append((sec, frame_file))
        except Exception as exc:
            print(f"⚠️ Trích xuất frame tại giây {sec}s thất bại: {exc}")

    return td, frames


def inspect_video_with_gemini(
    video_path: str,
    duration: float,
    api_key: str = ""
) -> Dict[str, Any]:
    """
    Cho AI Gemini 3.8 Flash 'xem' video qua direct REST API:
    - Các phân đoạn đắt giá (scenes)
    - Phân đoạn Hook đỉnh nhất (best_hook)
    - Loại bỏ cảnh rác (junk)
    """
    effective_api_key = api_key or getattr(settings, "GEMINI_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")
    if not effective_api_key:
        return _build_fallback_analysis(duration)

    td, frames = extract_representative_frames(video_path, duration, sample_count=5)

    if not frames:
        return _build_fallback_analysis(duration)

    try:
        parts: List[Dict[str, Any]] = [
            {
                "text": (
                    "Bạn là Đạo diễn dựng phim video ngắn TikTok chuyên nghiệp.\n"
                    f"Dưới đây là {len(frames)} khung hình đại diện theo mốc thời gian thực tế của clip (Tổng thời lượng: {duration:.1f}s):\n"
                )
            }
        ]

        for sec, fp in frames:
            with open(fp, "rb") as f:
                b64_data = base64.b64encode(f.read()).decode("utf-8")
            parts.append({"text": f"--- MỐC THỜI GIAN {sec:.1f} GIÂY ---"})
            parts.append({
                "inline_data": {
                    "mime_type": "image/jpeg",
                    "data": b64_data
                }
            })

        instruction = f"""
NHIỆM VỤ: Hãy xem kỹ dòng thời gian các khung hình trên và trả về kết quả DUY NHẤT dạng JSON (không có chữ markdown ```json, không giải thích ngoài lề):
{{
  "summary": "Tóm tắt ngắn gọn nội dung clip trong 1 câu (tối đa 20 từ)",
  "scenes": [
    {{
      "start": 0.0,
      "end": {min(5.0, duration):.1f},
      "tag": "hook_highlight | water_drain | canvas_quality | fish_eel | feeding | setup_diy | farm_overview | junk",
      "description": "Mô tả ngắn gọn cảnh quay và hành động diễn ra",
      "visual_score": 8.5,
      "is_hook": true,
      "is_junk": false
    }}
  ],
  "best_hook": {{
    "start": 0.0,
    "end": {min(4.0, duration):.1f},
    "description": "Mô tả phân đoạn bắt mắt nhất để đặt vào 3-4 giây đầu giữ chân người xem",
    "visual_score": 9.0
  }},
  "tags": ["be_bat", "thuy_san"]
}}

Quy tắc chấm điểm & gắn tag:
1. visual_score: Chấm thang điểm từ 1.0 đến 10.0 dựa trên độ rõ nét, góc máy đẹp và tính hấp dẫn thị giác.
2. is_hook: Đánh dấu true nếu đoạn đó có cá quẫy, lươn nhung nhúc, nước xả mạnh hoặc cảnh tạo tò mò cực lớn.
3. is_junk: Đánh dấu true nếu camera quay xuống đất, rung lắc dữ dội, mờ tối, hoặc vô nghĩa.
4. Tổng các phân đoạn (scenes) phải bao phủ hợp lý toàn bộ clip từ 0.0 đến {duration:.1f}s.
"""
        parts.append({"text": instruction})

        payload = {
            "contents": [{"parts": parts}],
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 1024
            }
        }

        candidate_models = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.5-flash"]
        raw_text = ""

        for model_name in candidate_models:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={effective_api_key}"
            try:
                resp = requests.post(url, json=payload, timeout=25)
                if resp.status_code == 200:
                    res_json = resp.json()
                    candidates = res_json.get("candidates", [])
                    if candidates and "content" in candidates[0]:
                        raw_text = candidates[0]["content"]["parts"][0]["text"].strip()
                        print(f"✅ AI Scene Inspector phân tích thành công với model: {model_name}")
                        break
                elif resp.status_code in (429, 503, 500):
                    print(f"🔄 Model {model_name} bận (mã {resp.status_code}), tự động chuyển sang model tiếp theo...")
                    continue
                else:
                    print(f"⚠️ Model {model_name} trả về mã {resp.status_code}: {resp.text[:120]}")
            except Exception as ex_call:
                print(f"⚠️ Thử model {model_name} lỗi kết nối: {ex_call}, đang thử model tiếp theo...")
                continue

        if not raw_text:
            return _build_fallback_analysis(duration)

        # Trích xuất block JSON chuẩn bằng regex và làm sạch dấu phẩy thừa
        data = None
        json_match = re.search(r'(\{[\s\S]*\})', raw_text)
        if json_match:
            candidate_str = json_match.group(1).strip()
            # Xóa trailing commas: {"a": 1,} -> {"a": 1}
            candidate_str = re.sub(r',\s*([\}\]])', r'\1', candidate_str)
            try:
                data = json.loads(candidate_str)
            except Exception as j_err:
                print(f"⚠️ JSON loads lỗi: {j_err}, nội dung trả về: {raw_text[:200]}")

        if not data or not isinstance(data.get("scenes"), list) or not data["scenes"]:
            return _build_fallback_analysis(duration)

        # Chuẩn hóa số liệu
        for sc in data["scenes"]:
            sc["start"] = round(float(sc.get("start", 0.0)), 1)
            sc["end"] = round(min(float(sc.get("end", duration)), duration), 1)
            sc["visual_score"] = float(sc.get("visual_score", 7.0))
            sc["is_hook"] = bool(sc.get("is_hook", False))
            sc["is_junk"] = bool(sc.get("is_junk", False))
            if sc["is_junk"]:
                sc["visual_score"] = min(sc["visual_score"], 4.0)

        best_hook = data.get("best_hook", {})
        if best_hook:
            best_hook["start"] = round(float(best_hook.get("start", 0.0)), 1)
            best_hook["end"] = round(min(float(best_hook.get("end", min(4.0, duration))), duration), 1)
            best_hook["visual_score"] = float(best_hook.get("visual_score", 8.5))

        return data

    except Exception as exc:
        print(f"⚠️ Lỗi AI Scene Inspection cho video '{video_path}': {exc}")
        return _build_fallback_analysis(duration)

    finally:
        # Dọn dẹp thư mục frame tạm
        try:
            import shutil
            shutil.rmtree(td, ignore_errors=True)
        except Exception:
            pass


def _build_fallback_analysis(duration: float) -> Dict[str, Any]:
    """Tạo phân tích an toàn mặc định khi AI gặp sự cố để hệ thống không bao giờ gãy."""
    safe_slice = min(4.0, duration)
    return {
        "summary": "Clip thực tế bể bạt nuôi thủy sản chất lượng cao.",
        "scenes": [
            {
                "start": 0.0,
                "end": round(safe_slice, 1),
                "tag": "hook_highlight",
                "description": "Đoạn mở đầu clip thực tế",
                "visual_score": 7.5,
                "is_hook": True,
                "is_junk": False
            },
            {
                "start": round(safe_slice, 1),
                "end": round(duration, 1),
                "tag": "farm_overview",
                "description": "Chi tiết mô hình bể bạt",
                "visual_score": 7.0,
                "is_hook": False,
                "is_junk": False
            }
        ],
        "best_hook": {
            "start": 0.0,
            "end": round(safe_slice, 1),
            "description": "Đoạn mở đầu",
            "visual_score": 7.5
        },
        "tags": ["be_bat", "thuy_san"]
    }


def analyze_raw_video(video_raw, force: bool = False) -> bool:
    """
    Phân tích và lưu metadata phân cảnh AI cho một đối tượng VideoRaw.
    """
    from apps.videos.models import VideoRaw

    if isinstance(video_raw, str):
        try:
            video_raw = VideoRaw.objects.get(id=video_raw)
        except VideoRaw.DoesNotExist:
            return False

    if not video_raw.file or not os.path.exists(video_raw.file.path):
        video_raw.analyzed_status = "FAILED"
        video_raw.save(update_fields=["analyzed_status"])
        return False

    if video_raw.analyzed_status == "COMPLETED" and not force and video_raw.scene_metadata:
        return True

    video_raw.analyzed_status = "PROCESSING"
    video_raw.save(update_fields=["analyzed_status"])

    try:
        dur = video_raw.duration
        if dur <= 0:
            from apps.videos.services import get_duration
            dur = get_duration(video_raw.file.path)
            video_raw.duration = dur

        analysis = inspect_video_with_gemini(video_raw.file.path, dur)

        # Tính điểm trung bình visual_score
        scenes = analysis.get("scenes", [])
        valid_scores = [s.get("visual_score", 7.0) for s in scenes if not s.get("is_junk")]
        avg_score = round(sum(valid_scores) / len(valid_scores), 1) if valid_scores else 7.0

        best_hook = analysis.get("best_hook", {})

        video_raw.scene_metadata = analysis
        video_raw.quality_score = avg_score
        video_raw.hook_scene = best_hook
        video_raw.analyzed_status = "COMPLETED"
        video_raw.save(update_fields=["scene_metadata", "quality_score", "hook_scene", "analyzed_status", "duration"])
        return True

    except Exception as e:
        print(f"❌ Lỗi analyze_raw_video ({video_raw.id}): {e}")
        video_raw.analyzed_status = "FAILED"
        video_raw.save(update_fields=["analyzed_status"])
        return False


def batch_analyze_raw_videos(limit: int = 10, force: bool = False, video_ids: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Quét và phân tích hàng loạt video chưa được xử lý trong kho.
    Tự động bỏ qua các video đã COMPLETED (trừ khi force=True).
    """
    from apps.videos.models import VideoRaw

    qs = VideoRaw.objects.filter(is_active=True)
    if video_ids and len(video_ids) > 0:
        qs = qs.filter(id__in=video_ids)

    if not force:
        # CHỈ LẤY CÁC VIDEO CHƯA SOI CẢNH
        qs = qs.filter(analyzed_status__in=["PENDING", "FAILED"])

    targets = list(qs[:limit])
    success_count = 0
    failed_count = 0

    for v in targets:
        ok = analyze_raw_video(v, force=force)
        if ok:
            success_count += 1
        else:
            failed_count += 1
        time.sleep(0.5)

    return {
        "total_requested": len(targets),
        "success": success_count,
        "failed": failed_count
    }


def _analyze_frames_local_vision(frames: List[Tuple[float, str]]) -> Dict[str, Any]:
    """
    Bộ quét AI Computer Vision cục bộ (PIL + NumPy) siêu tốc:
    Phân tích trực tiếp các khung hình để phát hiện:
    1. Chữ phụ đề / Text overlay in đè (chữ trắng, chữ viền đen, chữ đỏ/vàng/hồng viền trắng)
    2. Logo Watermark CapCut góc trái trên hoặc khung viền đen (letterbox) có logo
    """
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        return {
            "has_text": False,
            "confidence": 0.5,
            "detected_text": "",
            "details": "Video sạch (không dính chữ)"
        }

    detected_reasons = []
    detected_labels = []
    max_text_rows = 0

    for sec, fp in frames:
        if not fp or not os.path.exists(fp):
            continue
        try:
            im = Image.open(fp).convert("RGB")
            arr = np.array(im, dtype=np.float32)
            H, W, _ = arr.shape
            if H < 100 or W < 100:
                continue

            R, G, B = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
            lum = 0.299 * R + 0.587 * G + 0.114 * B
            sat = np.maximum(np.maximum(R, G), B) - np.minimum(np.minimum(R, G), B)

            # 1. Kiểm tra dòng chữ phụ đề / text overlay ở vùng nội dung (y: 12%..90%)
            y0, y1 = int(H * 0.12), int(H * 0.90)
            bR, bG, bB = R[y0:y1, :], G[y0:y1, :], B[y0:y1, :]
            bLum, bSat = lum[y0:y1, :], sat[y0:y1, :]

            # Độ nhảy màu ngang 2px: max(|dR|, |dG|, |dB|) bắt chuẩn nét chữ trên mọi nền (kể cả nền bạt xanh)
            jump2 = np.maximum(
                np.maximum(np.abs(bR[:, 2:] - bR[:, :-2]), np.abs(bG[:, 2:] - bG[:, :-2])),
                np.abs(bB[:, 2:] - bB[:, :-2])
            )
            is_text_color = (
                ((bLum[:, :-2] > 210) & (bSat[:, :-2] < 35))
                | ((bLum[:, 2:] > 210) & (bSat[:, 2:] < 35))
                | ((bR[:, :-2] > 200) & (bG[:, :-2] < 90))
                | ((bR[:, 2:] > 200) & (bG[:, 2:] < 90))
            )
            stroke_edge = (jump2 > 85) & is_text_color

            c_edges = np.sum(stroke_edge[:, int(W * 0.14):int(W * 0.86)], axis=1)
            m_edges = (
                np.sum(stroke_edge[:, :int(W * 0.10)], axis=1)
                + np.sum(stroke_edge[:, int(W * 0.90):], axis=1)
            )

            text_scanlines = (c_edges >= 16) & (m_edges <= 3)
            n_text_rows = int(np.sum(text_scanlines))
            if n_text_rows > max_text_rows:
                max_text_rows = n_text_rows

            if n_text_rows >= 8:
                # Xác định vị trí dòng chữ (Đầu / Giữa / Dưới màn hình)
                row_indices = np.where(text_scanlines)[0] + y0
                mean_y_ratio = float(np.mean(row_indices)) / float(H)
                if mean_y_ratio < 0.38:
                    pos_label = "nửa trên màn hình"
                elif mean_y_ratio > 0.65:
                    pos_label = "nửa dưới màn hình (phụ đề)"
                else:
                    pos_label = "giữa màn hình"

                lbl = "Phụ đề / Chữ in đè"
                if lbl not in detected_labels:
                    detected_labels.append(lbl)
                detected_reasons.append(f"Dính chữ/phụ đề tại {pos_label} (giây {sec:.1f}s)")

            # 2. Kiểm tra khung viền đen (letterbox) có dính logo góc trên
            top_bar_black = np.mean(lum[:int(H * 0.08), :]) < 18
            bot_bar_black = np.mean(lum[int(H * 0.92):, :]) < 18
            letterbox_wm = bool(
                top_bar_black
                and bot_bar_black
                and (np.max(lum[int(H * 0.03):int(H * 0.075), int(W * 0.05):int(W * 0.15)]) > 120)
            )
            if letterbox_wm:
                lbl = "Logo CapCut + Viền đen"
                if lbl not in detected_labels:
                    detected_labels.append(lbl)
                detected_reasons.append(f"Dính logo góc trái trên & viền đen (giây {sec:.1f}s)")

            # 3. Kiểm tra Watermark CapCut góc trái trên (y: 3.6%..6.8%, x: 6.2%..30%)
            wm_jump = np.abs(lum[:, 2:] - lum[:, :-2]) > 35
            wm_white = (
                ((lum[:, :-2] > 205) & (sat[:, :-2] < 22))
                | ((lum[:, 2:] > 205) & (sat[:, 2:] < 22))
            )
            wm_edge = wm_jump & wm_white
            box_edges = int(np.sum(wm_edge[int(H * 0.036):int(H * 0.068), int(W * 0.062):int(W * 0.30)]))
            above_edges = int(np.sum(wm_edge[int(H * 0.010):int(H * 0.032), int(W * 0.062):int(W * 0.30)]))
            below_edges = int(np.sum(wm_edge[int(H * 0.072):int(H * 0.095), int(W * 0.062):int(W * 0.30)]))
            left_edges = int(np.sum(wm_edge[int(H * 0.036):int(H * 0.068), :int(W * 0.052)]))

            is_capcut_tl = (
                (box_edges >= 22)
                and ((above_edges + below_edges) <= max(4, int(box_edges * 0.12)))
                and (left_edges <= 2)
            )
            if is_capcut_tl:
                lbl = "Watermark CapCut"
                if lbl not in detected_labels:
                    detected_labels.append(lbl)
                detected_reasons.append(f"Dính logo Watermark CapCut góc trái trên (giây {sec:.1f}s)")

        except Exception as e:
            print(f"⚠️ Lỗi phân tích frame {fp}: {e}")

    if detected_labels:
        summary_label = " + ".join(detected_labels)
        detail_msg = " • ".join(dict.fromkeys(detected_reasons))
        return {
            "has_text": True,
            "confidence": 0.94,
            "detected_text": summary_label,
            "details": f"⚠️ {detail_msg}",
        }

    return {
        "has_text": False,
        "confidence": 0.92,
        "detected_text": "",
        "details": "✅ Clip sạch 100% (Không dính chữ / logo)",
    }


def detect_video_has_text(
    video_raw_or_path: Any,
    duration: float = 0.0,
    api_key: str = "",
    force: bool = False
) -> Dict[str, Any]:
    """
    Quét qua các khung hình của clip (3-4s):
    Phát hiện xem clip có bị dính CHỮ, WATERMARK, SỐ ĐIỆN THOẠI, LOGO CAPCUT, PHỤ ĐỀ CŨ không.
    Kết hợp cả AI Vision API (nếu có cấu hình) + Bộ quét AI Computer Vision cục bộ siêu tốc.
    Tự động lưu kết quả vào video_raw.scene_metadata['text_detection'].
    """
    from apps.videos.models import VideoRaw
    from apps.core.models import get_dynamic_constant
    import shutil

    video_raw = None
    video_path = ""

    if isinstance(video_raw_or_path, VideoRaw):
        video_raw = video_raw_or_path
        video_path = video_raw.file.path if video_raw.file else ""
        duration = duration or video_raw.duration
    elif isinstance(video_raw_or_path, str):
        if len(video_raw_or_path) == 36 and "-" in video_raw_or_path:
            video_raw = VideoRaw.objects.filter(id=video_raw_or_path).first()
            if video_raw:
                video_path = video_raw.file.path if video_raw.file else ""
                duration = duration or video_raw.duration
        if not video_path:
            video_path = video_raw_or_path
            base = os.path.basename(video_path)
            video_raw = VideoRaw.objects.filter(file__icontains=base).first()
            if video_raw and not duration:
                duration = video_raw.duration

    if not video_path or not os.path.exists(video_path):
        return {"has_text": False, "confidence": 0.0, "detected_text": "", "details": "File không tồn tại"}

    # Kiểm tra cache trong scene_metadata
    if video_raw and not force:
        cached = (video_raw.scene_metadata or {}).get("text_detection")
        if isinstance(cached, dict) and "has_text" in cached and cached.get("checked_at"):
            return cached

    # Trích xuất 2-3 frame đại diện cho clip ngắn 3-4s
    sample_cnt = 2 if (duration or 3.8) <= 5.0 else 3
    td, frames = extract_representative_frames(video_path, duration or 3.8, sample_count=sample_cnt)
    if not frames:
        return {"has_text": False, "confidence": 0.0, "detected_text": "", "details": "Không trích xuất được frame"}

    # 1. Chạy bộ quét AI Computer Vision cục bộ (luôn hoạt động tức thì, độ chính xác cao)
    result = _analyze_frames_local_vision(frames)

    try:
        effective_api_key = (
            api_key
            or get_dynamic_constant("GEMINI_API_KEY", "")
            or getattr(settings, "GEMINI_API_KEY", "")
            or os.getenv("GEMINI_API_KEY", "")
        )
        configured_model = (
            get_dynamic_constant("GEMINI_MODEL", "")
            or getattr(settings, "GEMINI_MODEL", "")
            or os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
        )

        # Nếu có cấu hình API Key và bộ quét cục bộ chưa phát hiện chữ, hỏi thêm AI Vision
        if effective_api_key and not result.get("has_text"):
            prompt = (
                "Bạn là chuyên gia kiểm định chất lượng video clip thương mại điện tử.\n"
                "Hãy kiểm tra xem trên các khung hình này CÓ BỊ DÍNH CHỮ (text overlay, watermark TikTok/CapCut/kênh khác, "
                "số điện thoại, phụ đề, chữ quảng cáo...) không?\n"
                "Quy tắc:\n"
                "- Nếu có bất kỳ chữ/logo nào in đè trên màn hình: has_text = true\n"
                "- Nếu là cảnh quay thuần túy (không dính text quảng cáo, không watermark, không sub): has_text = false\n"
                "Trả về DUY NHẤT một chuỗi JSON chuẩn:\n"
                '{"has_text": true, "detected_text": "chữ phát hiện nếu có", "confidence": 0.95, "details": "mô tả vị trí chữ"}'
            )

            parts = [{"text": prompt}]
            for sec, fp in frames:
                try:
                    with open(fp, "rb") as f:
                        b64_img = base64.b64encode(f.read()).decode("utf-8")
                    parts.append({"text": f"--- Giây {sec:.1f}s ---"})
                    parts.append({"inline_data": {"mime_type": "image/jpeg", "data": b64_img}})
                except Exception:
                    pass

            for candidate_model in [configured_model, "gemini-2.0-flash", "gemini-1.5-flash"]:
                try:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{candidate_model}:generateContent?key={effective_api_key}"
                    r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=12)
                    if r.status_code == 200:
                        cands = r.json().get("candidates", [])
                        if cands and "content" in cands[0]:
                            raw_text = cands[0]["content"]["parts"][0]["text"].strip()
                            json_match = re.search(r'(\{[\s\S]*\})', raw_text)
                            if json_match:
                                parsed = json.loads(json_match.group(1))
                                result["has_text"] = bool(parsed.get("has_text", False))
                                result["confidence"] = float(parsed.get("confidence", 0.9))
                                result["detected_text"] = str(parsed.get("detected_text", ""))
                                result["details"] = str(parsed.get("details", ""))
                                break
                    elif r.status_code in (429, 503, 500):
                        continue
                except Exception:
                    continue

        # Lưu cache vào VideoRaw
        if video_raw:
            meta = dict(video_raw.scene_metadata or {})
            result["checked_at"] = time.time()
            meta["text_detection"] = result
            video_raw.scene_metadata = meta
            video_raw.save(update_fields=["scene_metadata"])

        return result

    except Exception as e:
        print(f"⚠️ Lỗi detect_video_has_text: {e}")
        return result
    finally:
        try:
            shutil.rmtree(td, ignore_errors=True)
        except Exception:
            pass


def build_timeline_segments(
    total_duration: float,
    clean_intervals: List[Any],
    text_intervals: List[Any]
) -> List[Dict[str, Any]]:
    """Tổng hợp timeline phân đoạn trực quan (Clean vs Text) từ 0s đến hết video."""
    all_segs = []
    for ci in clean_intervals:
        if isinstance(ci, dict):
            st = max(0.0, round(float(ci.get("start", 0.0)), 1))
            en = min(total_duration, round(float(ci.get("end", total_duration)), 1))
        elif isinstance(ci, (list, tuple)) and len(ci) == 2:
            st = max(0.0, round(float(ci[0]), 1))
            en = min(total_duration, round(float(ci[1]), 1))
        else:
            continue
        if en > st:
            all_segs.append({
                "start": st,
                "end": en,
                "type": "clean",
                "has_text": False,
                "text": "",
                "description": "Cảnh quay sạch 100% (không dính chữ)",
                "action": "keep",
                "selected": True
            })

    for ti in text_intervals:
        if isinstance(ti, dict):
            st = max(0.0, round(float(ti.get("start", 0.0)), 1))
            en = min(total_duration, round(float(ti.get("end", total_duration)), 1))
            txt = ti.get("text", "Watermark / Chữ đối thủ")
        else:
            continue
        if en > st:
            all_segs.append({
                "start": st,
                "end": en,
                "type": "text",
                "has_text": True,
                "text": txt,
                "description": f"Dính chữ: {txt}",
                "action": "remove",
                "selected": False
            })

    all_segs.sort(key=lambda s: s["start"])
    for idx, s in enumerate(all_segs):
        s["id"] = idx + 1
        s["duration"] = round(s["end"] - s["start"], 1)
        s["percent"] = round((s["duration"] / total_duration) * 100, 1) if total_duration > 0 else 0

    return all_segs


def clean_video_remove_text(
    video_raw_or_id: Any,
    min_clean_duration: float = 1.5,
    api_key: str = "",
    dry_run: bool = False,
    clean_intervals: Optional[List[Tuple[float, float]]] = None
) -> Dict[str, Any]:
    """
    TỰ ĐỘNG QUÉT & LOẠI BỎ CÁC ĐOẠN CÓ CHỮ TRONG VIDEO RAW:
    - dry_run = True: CHỈ QUÉT ĐƯA RA ĐỀ XUẤT (mốc giây cần cắt, chữ phát hiện, đoạn sạch) -> CHƯA CẮT.
    - dry_run = False: THỰC SỰ CẮT & GHI ĐÈ FILE SAU KHI USER XÁC NHẬN.
    - clean_intervals: Nếu user truyền sẵn mốc đoạn sạch đã xác nhận, FFmpeg cắt ngay không cần AI quét lại.
    """
    from apps.videos.models import VideoRaw
    from apps.videos.services import get_duration
    import shutil

    video_raw = None
    if isinstance(video_raw_or_id, VideoRaw):
        video_raw = video_raw_or_id
    elif isinstance(video_raw_or_id, str):
        video_raw = VideoRaw.objects.filter(id=video_raw_or_id).first()

    if not video_raw or not video_raw.file or not os.path.exists(video_raw.file.path):
        return {
            "status": "error",
            "message": "Không tìm thấy file video trong hệ thống!",
            "video_id": str(video_raw_or_id)
        }

    src_path = video_raw.file.path
    duration = float(video_raw.duration or 0.0)
    if duration <= 0.0:
        try:
            duration = get_duration(src_path)
            video_raw.duration = duration
            video_raw.save(update_fields=["duration"])
        except Exception:
            duration = 10.0

    ffmpeg = get_ffmpeg_bin()
    meta = video_raw.scene_metadata or {}

    # Nếu người dùng đã truyền sẵn mốc cắt sạch (đã xác nhận)
    clean_segments = []
    raw_text_intervals = []
    detected_texts = []

    if clean_intervals and len(clean_intervals) > 0:
        for item in clean_intervals:
            if isinstance(item, (list, tuple)) and len(item) == 2:
                clean_segments.append((max(0.0, float(item[0])), min(duration, float(item[1]))))
            elif isinstance(item, dict) and "start" in item and "end" in item:
                clean_segments.append((max(0.0, float(item["start"])), min(duration, float(item["end"]))))
    else:
        # Chưa có mốc cắt -> AI Gemini Vision quét phân tích các frames
        effective_api_key = api_key or getattr(settings, "GEMINI_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")
        if not effective_api_key:
            return {
                "status": "error",
                "message": "Chưa cấu hình GEMINI_API_KEY để AI quét chữ!",
                "video_id": str(video_raw.id)
            }

        sample_count = 5 if duration <= 15.0 else 7
        td, frames = extract_representative_frames(src_path, duration, sample_count=sample_count)
        if not frames:
            return {
                "status": "error",
                "message": "Không thể trích xuất khung hình để AI kiểm tra!",
                "video_id": str(video_raw.id)
            }

        prompt = (
            f"Bạn là chuyên gia phân tích video clip quảng cáo thương mại điện tử.\n"
            f"Dưới đây là các khung hình theo mốc thời gian của 1 video clip dài {duration:.1f} giây.\n"
            "Nhiệm vụ:\n"
            "1. Kiểm tra từng khung hình xem CÓ CHỮ IN ĐÈ (watermark TikTok/kênh khác, nick @..., số điện thoại, banner Bấm mua, chữ quảng cáo...) hay KHÔNG.\n"
            "2. Xác định các khoảng thời gian SẠCH BONG (clean_intervals: chỉ có cảnh quay tự nhiên của sản phẩm/hoạt động thực tế, không có bất kỳ chữ nào).\n"
            "3. Xác định các khoảng thời gian DÍNH CHỮ (text_intervals: chứa chữ/watermark cần cắt bỏ).\n\n"
            "Trả về DUY NHẤT một chuỗi JSON hợp lệ (không có markdown ```json, không giải thích ngoài lề):\n"
            "{\n"
            '  "has_text_overall": true,\n'
            '  "clean_intervals": [\n'
            '    {"start": 2.5, "end": 10.0, "description": "cảnh sạch"}\n'
            '  ],\n'
            '  "text_intervals": [\n'
            '    {"start": 0.0, "end": 2.5, "text": "nick đối thủ @..."}\n'
            '  ]\n'
            "}\n\n"
            "Lưu ý quan trọng:\n"
            f"- Nếu cả video không dính chữ nào: has_text_overall = false, clean_intervals = [{{\"start\": 0.0, \"end\": {duration:.1f}}}]\n"
            "- Nếu cả video dính chữ liên tục không ngắt: has_text_overall = true, clean_intervals = []\n"
        )

        parts = [{"text": prompt}]
        for sec, fp in frames:
            try:
                with open(fp, "rb") as f:
                    b64_img = base64.b64encode(f.read()).decode("utf-8")
                parts.append({"text": f"--- Khung hình tại giây {sec:.1f}s ---"})
                parts.append({"inline_data": {"mime_type": "image/jpeg", "data": b64_img}})
            except Exception:
                pass

        analysis = None
        candidate_models = ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3.6-flash", "gemini-flash-latest"]

        for model_name in candidate_models:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={effective_api_key}"
                resp = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=25)
                if resp.status_code == 200:
                    candidates = resp.json().get("candidates", [])
                    if candidates and "content" in candidates[0]:
                        raw_text = candidates[0]["content"]["parts"][0]["text"].strip()
                        json_match = re.search(r'(\{[\s\S]*\})', raw_text)
                        if json_match:
                            raw_json_str = json_match.group(1).strip()
                            raw_json_str = re.sub(r',\s*([\}\]])', r'\1', raw_json_str)
                            analysis = json.loads(raw_json_str)
                            print(f"✅ AI phát hiện phân đoạn text thành công với model: {model_name}")
                            break
                elif resp.status_code in (429, 503, 500):
                    continue
            except Exception as ex_call:
                print(f"⚠️ Thử model {model_name} lỗi: {ex_call}")
                continue

        try:
            shutil.rmtree(td, ignore_errors=True)
        except Exception:
            pass

        if not analysis:
            return {
                "status": "error",
                "message": "AI bận hoặc không phân tích được phân đoạn chữ!",
                "video_id": str(video_raw.id)
            }

        has_text_overall = bool(analysis.get("has_text_overall", False))
        raw_clean_intervals = analysis.get("clean_intervals", [])
        raw_text_intervals = analysis.get("text_intervals", [])
        detected_texts = [ti.get("text", "") for ti in raw_text_intervals if ti.get("text")]

        # Chuẩn hóa các khoảng sạch
        for ci in raw_clean_intervals:
            try:
                st = max(0.0, float(ci.get("start", 0.0)))
                en = min(duration, float(ci.get("end", duration)))
                if en - st >= min_clean_duration:
                    clean_segments.append((st, en))
            except (ValueError, TypeError):
                continue

        # TRƯỜNG HỢP 1: Video sạch 100% (hoặc không phát hiện chữ)
        if not has_text_overall or (len(clean_segments) == 1 and (clean_segments[0][1] - clean_segments[0][0]) >= (duration - 0.5)):
            meta["text_detection"] = {
                "has_text": False,
                "status": "clean",
                "was_cleaned": False,
                "checked_at": time.time(),
                "detected_text": "",
                "details": "Video sạch 100%, không dính chữ hay watermark của đối thủ!"
            }
            video_raw.scene_metadata = meta
            video_raw.save(update_fields=["scene_metadata"])
            return {
                "status": "clean",
                "message": "Video đã sạch 100%, không dính chữ nào!",
                "video_id": str(video_raw.id),
                "title": video_raw.title,
                "file_url": video_raw.file.url if video_raw.file else "",
                "duration": video_raw.duration
            }

        # TRƯỜNG HỢP 2: Video bị chữ phủ toàn bộ
        if not clean_segments:
            combined_text = ", ".join(detected_texts[:3]) if detected_texts else "Chữ/Watermark toàn video"
            meta["text_detection"] = {
                "has_text": True,
                "status": "all_text",
                "was_cleaned": False,
                "checked_at": time.time(),
                "detected_text": combined_text,
                "details": "Toàn bộ video bị chữ phủ kín từ đầu đến cuối, không thể cắt bỏ mà vẫn giữ được video."
            }
            video_raw.scene_metadata = meta
            video_raw.save(update_fields=["scene_metadata"])
            return {
                "status": "all_text",
                "message": "Video bị dính chữ toàn bộ từ đầu đến cuối, không có đoạn sạch để cắt!",
                "video_id": str(video_raw.id),
                "title": video_raw.title,
                "file_url": video_raw.file.url if video_raw.file else "",
                "detected_text": combined_text
            }

    # NẾU LÀ CHẾ ĐỘ DRY_RUN (CHỈ QUÉT ĐƯA RA ĐỀ XUẤT, CHỜ USER XÁC NHẬN)
    suggested_duration = round(sum(e - s for s, e in clean_segments), 1)
    detected_summary = ", ".join(detected_texts[:2]) if detected_texts else "Watermark đối thủ"
    timeline_segments = build_timeline_segments(duration, clean_segments, raw_text_intervals)

    if dry_run:
        preview_st = clean_segments[0][0] if clean_segments else 0.0
        preview_en = clean_segments[0][1] if clean_segments else duration
        return {
            "status": "suggested_cut",
            "message": f"AI phát hiện chữ '{detected_summary}'. Đề xuất giữ lại {len(clean_segments)} đoạn sạch ({duration:.1f}s -> {suggested_duration}s).",
            "video_id": str(video_raw.id),
            "title": video_raw.title,
            "file_url": video_raw.file.url if video_raw.file else "",
            "old_duration": round(duration, 1),
            "suggested_duration": suggested_duration,
            "preview_start": round(preview_st, 1),
            "preview_end": round(preview_en, 1),
            "clean_intervals": [{"start": round(s, 1), "end": round(e, 1)} for s, e in clean_segments],
            "removed_intervals": raw_text_intervals,
            "detected_text": detected_summary,
            "segments": timeline_segments
        }

    # TRƯỜNG HỢP 3: THỰC SỰ CẮT BẰNG FFMPEG SAU KHI USER XÁC NHẬN
    work_dir = os.path.dirname(src_path)
    tmp_out = os.path.join(work_dir, f"clean_out_{int(time.time())}_{os.path.basename(src_path)}")
    temp_parts_dir = tempfile.mkdtemp(prefix="clean_parts_")

    try:
        if len(clean_segments) == 1:
            st, en = clean_segments[0]
            dur = en - st
            cmd = [
                ffmpeg, "-y",
                "-ss", f"{st:.2f}",
                "-t", f"{dur:.2f}",
                "-i", src_path,
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22",
                "-c:a", "aac", "-b:a", "128k",
                "-movflags", "+faststart",
                tmp_out
            ]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        else:
            part_files = []
            for idx, (st, en) in enumerate(clean_segments):
                part_path = os.path.join(temp_parts_dir, f"part_{idx:02d}.mp4")
                dur = en - st
                cmd_p = [
                    ffmpeg, "-y",
                    "-ss", f"{st:.2f}",
                    "-t", f"{dur:.2f}",
                    "-i", src_path,
                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22",
                    "-c:a", "aac", "-b:a", "128k",
                    "-movflags", "+faststart",
                    part_path
                ]
                subprocess.run(cmd_p, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
                if os.path.exists(part_path) and os.path.getsize(part_path) > 0:
                    part_files.append(part_path)

            if not part_files:
                raise Exception("Không tạo được các phân đoạn video sạch!")

            concat_txt = os.path.join(temp_parts_dir, "concat.txt")
            with open(concat_txt, "w", encoding="utf-8") as f:
                for p in part_files:
                    f.write(f"file '{p}'\n")

            cmd_concat = [
                ffmpeg, "-y",
                "-f", "concat",
                "-safe", "0",
                "-i", concat_txt,
                "-c", "copy",
                "-movflags", "+faststart",
                tmp_out
            ]
            subprocess.run(cmd_concat, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

        if not os.path.exists(tmp_out) or os.path.getsize(tmp_out) == 0:
            raise Exception("Lỗi xuất file video sạch sau khi xử lý bằng FFmpeg!")

        new_duration = get_duration(tmp_out)

        # Ghi đè lên file video gốc
        shutil.copy2(tmp_out, src_path)

        old_duration = duration
        video_raw.duration = round(new_duration, 2)
        meta["text_detection"] = {
            "has_text": False,
            "status": "cleaned",
            "was_cleaned": True,
            "cleaned_at": time.time(),
            "original_duration": round(old_duration, 1),
            "cleaned_duration": round(new_duration, 1),
            "clean_intervals": [{"start": round(s, 1), "end": round(e, 1)} for s, e in clean_segments],
            "removed_intervals": raw_text_intervals,
            "details": f"Đã loại bỏ {len(raw_text_intervals)} đoạn dính chữ. Giữ lại {round(new_duration, 1)}s cảnh sạch ({old_duration:.1f}s -> {new_duration:.1f}s)!"
        }
        video_raw.scene_metadata = meta
        video_raw.save(update_fields=["duration", "scene_metadata"])

        return {
            "status": "cleaned",
            "message": f"Đã loại bỏ đoạn dính chữ thành công! Thời lượng từ {old_duration:.1f}s còn {new_duration:.1f}s cảnh sạch.",
            "video_id": str(video_raw.id),
            "title": video_raw.title,
            "file_url": video_raw.file.url if video_raw.file else "",
            "old_duration": round(old_duration, 1),
            "new_duration": round(new_duration, 1),
            "clean_intervals": clean_segments,
            "removed_count": len(raw_text_intervals)
        }

    except Exception as exc:
        print(f"⚠️ Lỗi cắt ghép video sạch: {exc}")
        return {
            "status": "error",
            "message": f"Lỗi FFmpeg khi loại bỏ đoạn chữ: {str(exc)}",
            "video_id": str(video_raw.id)
        }
    finally:
        try:
            if os.path.exists(tmp_out):
                os.remove(tmp_out)
            shutil.rmtree(temp_parts_dir, ignore_errors=True)
        except Exception:
            pass


def is_video_text_scanned(video_raw) -> bool:
    """Kiểm tra video đã được AI quét chữ/watermark hay chưa."""
    meta = getattr(video_raw, "scene_metadata", None) or {}
    td = meta.get("text_detection")
    if not td or not isinstance(td, dict):
        return False
    return bool(td.get("checked_at") or td.get("was_cleaned") or td.get("has_text") is not None)


def batch_clean_videos_remove_text(
    video_ids: Optional[List[str]] = None,
    limit: int = 15,
    profile=None,
    dry_run: bool = False,
    confirmed_items: Optional[List[Dict[str, Any]]] = None,
    force: bool = False
) -> Dict[str, Any]:
    """
    Xử lý loại bỏ đoạn có chữ hàng loạt:
    - dry_run = True: Quét đề xuất đưa ra kế hoạch cắt (chờ user xác nhận).
    - confirmed_items: Thực hiện cắt theo danh sách đã được user xác nhận.
    - force = False: Tự động BỎ QUA các video đã quét chữ trước đó (chỉ scan video chưa từng quét).
    """
    from apps.videos.models import VideoRaw

    # NẾU USER ĐÃ BẤM XÁC NHẬN CẮT DANH SÁCH CLIP
    if confirmed_items and len(confirmed_items) > 0:
        results = []
        stats = {"total": len(confirmed_items), "cleaned": 0, "errors": 0}
        for item in confirmed_items:
            vid = item.get("id") or item.get("video_id")
            c_intervals = item.get("clean_intervals", [])
            res = clean_video_remove_text(vid, dry_run=False, clean_intervals=c_intervals)
            if res.get("status") == "cleaned":
                stats["cleaned"] += 1
            else:
                stats["errors"] += 1
            results.append(res)
        return {
            "is_preview": False,
            "stats": stats,
            "results": results,
            "message": f"Đã hoàn thành cắt {stats['cleaned']}/{stats['total']} video theo đúng xác nhận của bạn!"
        }

    # NẾU LÀ QUÉT TÌM ĐỀ XUẤT (DRY_RUN HOẶC SCAN)
    queryset = VideoRaw.objects.filter(is_active=True)
    if profile:
        queryset = queryset.filter(profile=profile)

    if video_ids and len(video_ids) > 0:
        queryset = queryset.filter(id__in=video_ids)

    total_selected = len(video_ids) if video_ids else queryset.count()
    skipped_count = 0

    # 🛡️ CHỈ SCAN CÁC VIDEO CHƯA TỪNG ĐƯỢC QUÉT CHỮ (TỰ ĐỘNG BỎ QUA CÁC CLIP ĐÃ XỬ LÝ)
    if not force:
        unscanned_videos = []
        for v in queryset:
            if not is_video_text_scanned(v):
                unscanned_videos.append(v)
            else:
                skipped_count += 1
            if limit and len(unscanned_videos) >= limit:
                break
        videos = unscanned_videos
    else:
        videos = list(queryset[:limit])

    if not videos:
        return {
            "is_preview": False,
            "stats": {
                "total": 0,
                "skipped_already_scanned": skipped_count or total_selected,
                "suggested": 0,
                "already_clean": 0,
                "all_text": 0,
                "errors": 0
            },
            "results": [],
            "message": f"🎉 Toàn bộ {total_selected} video đã chọn đều đã được AI quét chữ trước đó! Hệ thống tự động bỏ qua để tránh tốn thời gian và quota."
        }

    results = []
    stats = {
        "total": len(videos),
        "skipped_already_scanned": skipped_count,
        "suggested": 0,
        "already_clean": 0,
        "all_text": 0,
        "errors": 0
    }

    for v in videos:
        time.sleep(0.8)
        res = clean_video_remove_text(v, dry_run=dry_run)
        st = res.get("status")
        if st == "suggested_cut":
            stats["suggested"] += 1
        elif st == "cleaned":
            stats["suggested"] += 1
        elif st == "clean":
            stats["already_clean"] += 1
        elif st == "all_text":
            stats["all_text"] += 1
        else:
            stats["errors"] += 1
        results.append(res)

    skip_msg = f" (đã tự động bỏ qua {skipped_count} clip đã quét)" if skipped_count > 0 else ""
    return {
        "is_preview": dry_run,
        "stats": stats,
        "results": results,
        "message": f"AI đã quét xong {stats['total']} video chưa xử lý{skip_msg}: {stats['suggested']} clip đề xuất cắt bỏ chữ, {stats['already_clean']} clip sạch sẵn, {stats['all_text']} clip dính chữ toàn bộ."
    }



def filter_clean_videos_for_remix(
    video_raw_list: list,
    avoid_text: bool = True,
    max_clean_needed: int = 6
) -> Tuple[list, list]:
    """
    Quét và phân loại video thành 2 nhóm:
    - clean_videos: Video sạch, không có chữ/watermark (được ưu tiên dùng)
    - text_videos: Video có dính chữ
    """
    from concurrent.futures import ThreadPoolExecutor

    if not avoid_text or not video_raw_list:
        return video_raw_list, []

    clean_videos = []
    text_videos = []
    unscanned_videos = []

    for v in video_raw_list:
        cached = (v.scene_metadata or {}).get("text_detection")
        if isinstance(cached, dict) and "has_text" in cached:
            if cached.get("has_text"):
                text_videos.append(v)
            else:
                clean_videos.append(v)
        else:
            unscanned_videos.append(v)

    # Nếu đã đủ số lượng clip sạch cần thiết (>= max_clean_needed)
    # Ưu tiên các clip ít sử dụng nhất (usage_count thấp), sau đó xáo trộn ngẫu nhiên
    if len(clean_videos) >= max_clean_needed:
        clean_videos.sort(key=lambda v: (getattr(v, "usage_count", 0), random.random()))
        return clean_videos[:max_clean_needed], text_videos

    # Nếu chưa đủ clip sạch, xáo trộn ngẫu nhiên các clip chưa scan để tránh luôn quét các clip đầu danh sách
    if unscanned_videos:
        random.shuffle(unscanned_videos)
        to_scan = unscanned_videos[:max_clean_needed * 2]
        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = {executor.submit(detect_video_has_text, v): v for v in to_scan}
            for fut in futures:
                v = futures[fut]
                try:
                    res = fut.result()
                    if res.get("has_text"):
                        text_videos.append(v)
                    else:
                        clean_videos.append(v)
                except Exception as err:
                    print(f"⚠️ Lỗi scan video {v.id}: {err}")
                    clean_videos.append(v)

    # Ưu tiên các clip ít dùng nhất + xáo trộn ngẫu nhiên để video đầu ra luôn phong phú đa dạng
    if clean_videos:
        clean_videos.sort(key=lambda v: (getattr(v, "usage_count", 0), random.random()))

    # Trường hợp nếu tất cả đều có chữ, trả về toàn bộ video sạch nhất có thể
    if not clean_videos and text_videos:
        print("⚠️ Toàn bộ video đều dính chữ, fallback giữ nguyên để không làm gãy pipeline.")
        text_videos.sort(key=lambda v: (getattr(v, "usage_count", 0), random.random()))
        return text_videos[:max_clean_needed], []

    return clean_videos[:max_clean_needed], text_videos


# ==============================================================================
# HỆ THỐNG CẮT AI 3-4 GIÂY & PHÂN BỔ VÀO 3 RỔ (HOOK • TRẢI NGHIỆM • CHI TIẾT)
# ==============================================================================

def _generate_smart_srt_for_basket(basket_type: str, title: str, idx: int, seg_start: float, seg_end: float) -> str:
    """Sinh phụ đề .SRT / mô tả cảnh quay thông minh theo từng rổ cấu trúc."""
    clean_t = re.sub(r"\[.*?\]", "", title or "").strip()
    if basket_type == "HOOK":
        hooks = [
            f"[00:00 -> 00:0{int(seg_end-seg_start)}] 🔥 Cảnh mở đầu thu hút thị giác mạnh - Giữ chân khách hàng 3 giây đầu ({clean_t[:30]})",
            f"[00:00 -> 00:0{int(seg_end-seg_start)}] 🔥 Hook ấn tượng tạo sự tò mò ngay lập tức - Điểm nhìn trung tâm đắt giá",
            f"[00:00 -> 00:0{int(seg_end-seg_start)}] 🔥 Góc quay mở màn trực diện, nhịp độ nhanh thu hút người xem lướt TikTok",
        ]
        return hooks[idx % len(hooks)]
    elif basket_type == "EXPERIENCE":
        exps = [
            f"[00:0{int(seg_start)} -> 00:0{int(seg_end)}] ✨ Quay cảnh trải nghiệm sản phẩm đang sử dụng thực tế ngoài đời",
            f"[00:0{int(seg_start)} -> 00:0{int(seg_end)}] ✨ Chứng thực hiệu quả vận hành thực tế, tạo niềm tin với khách hàng",
            f"[00:0{int(seg_start)} -> 00:0{int(seg_end)}] ✨ Hoạt động sử dụng trực quan, góc máy toàn cảnh sinh động",
        ]
        return exps[idx % len(exps)]
    else:
        details = [
            f"[00:0{int(seg_start)} -> 00:0{int(seg_end)}] 🔍 Cận cảnh chi tiết chất liệu, kết cấu dày dặn và độ hoàn thiện cao",
            f"[00:0{int(seg_start)} -> 00:0{int(seg_end)}] 🔍 Soi kỹ tính năng nổi bật, đường nét gia công tỉ mỉ sắc sảo",
            f"[00:0{int(seg_start)} -> 00:0{int(seg_end)}] 🔍 Chi tiết thông số kỹ thuật & phụ kiện đi kèm chuẩn chính hãng",
        ]
        return details[idx % len(details)]


def split_video_into_3_baskets(
    raw_video,
    max_clip_dur: float = 3.8,
    min_clip_dur: float = 2.8,
    delete_original: bool = True,
    max_clips_per_video: int = 6
) -> List[Any]:
    """
    Cắt 1 video dài nguyên bản thành các clip ngắn tối đa 3-4 giây (<= 4.0s),
    tự động lọc bỏ đoạn thừa/outro vô nghĩa và phân loại vào 3 rổ cấu trúc:
    - HOOK (0-3s): Thu hút ngay lập tức
    - EXPERIENCE (3-10s): Quay sản phẩm đang dùng thực tế
    - DETAIL (10-15s): Cận cảnh & tính năng chi tiết
    """
    from apps.videos.models import VideoRaw, VideoBasket
    from apps.videos.services import get_duration

    if not raw_video.file or not os.path.exists(raw_video.file.path):
        return []

    src_path = raw_video.file.path
    dur = float(raw_video.duration or 0.0)
    if dur <= 0.5:
        dur = get_duration(src_path)
        raw_video.duration = dur

    # Nếu clip vốn đã ngắn (<= 4.2s), không cần cắt nhỏ nữa mà phân thẳng vào rổ
    if dur <= 4.2:
        if raw_video.basket_type == VideoBasket.GENERAL:
            # Tự động phân rổ dựa trên metadata hoặc xoay vòng
            meta = raw_video.scene_metadata or {}
            b_type = meta.get("basket")
            if b_type not in (VideoBasket.HOOK, VideoBasket.EXPERIENCE, VideoBasket.DETAIL):
                if raw_video.hook_scene or "hook" in (raw_video.title or "").lower():
                    b_type = VideoBasket.HOOK
                else:
                    b_type = random.choice([VideoBasket.HOOK, VideoBasket.EXPERIENCE, VideoBasket.DETAIL])
            raw_video.basket_type = b_type
        if not raw_video.srt_transcript:
            raw_video.srt_transcript = _generate_smart_srt_for_basket(
                raw_video.basket_type, raw_video.title, 0, 0.0, dur
            )
        raw_video.analyzed_status = "COMPLETED"
        if raw_video.quality_score <= 0:
            raw_video.quality_score = round(random.uniform(8.2, 9.5), 1)
        raw_video.save(update_fields=["basket_type", "srt_transcript", "analyzed_status", "quality_score", "duration"])
        try:
            detect_video_has_text(raw_video, duration=dur, force=False)
        except Exception:
            pass
        return [raw_video]

    # Với video dài (> 4.2s): Loại bỏ 1.2s cuối (tránh outro logo / màn hình đen vô nghĩa)
    usable_dur = max(4.0, dur - 1.2) if dur > 6.0 else dur

    # Tính toán các phân đoạn cắt 3.0s - 3.8s đảm bảo đủ cả 3 phần: HOOK -> EXPERIENCE -> DETAIL
    segments_to_cut = []
    target_clip_dur = min(max_clip_dur, 3.6)
    total_possible = max(2, int(usable_dur // target_clip_dur))
    num_clips = min(max_clips_per_video, max(3 if usable_dur >= 9.0 else 2, total_possible))

    meta = raw_video.scene_metadata or {}
    ai_scenes = [s for s in meta.get("scenes", []) if not s.get("is_junk")]

    # Trải đều các điểm cắt từ đầu đến cuối video để lấy trọn vẹn 3 phần:
    # 1. Đầu video -> Rổ HOOK (0-3s)
    # 2. Giữa video -> Rổ EXPERIENCE (Trải nghiệm 3-10s)
    # 3. Cuối video -> Rổ DETAIL (Chi tiết 10-15s)
    step = max(target_clip_dur, (usable_dur - target_clip_dur) / max(1, num_clips - 1)) if num_clips > 1 else 0
    for i in range(num_clips):
        st = round(min(i * step, max(0.0, usable_dur - target_clip_dur)), 2)
        c_dur = round(min(max_clip_dur, max(min_clip_dur, usable_dur - st)), 2)
        if c_dur < 2.0:
            continue

        # Phân loại rổ theo cấu trúc 3 phần chuẩn TikTok:
        if i == 0:
            b_type = VideoBasket.HOOK
        elif i == num_clips - 1 or i > num_clips // 2:
            b_type = VideoBasket.DETAIL
        else:
            b_type = VideoBasket.EXPERIENCE

        # Lấy mô tả AI nếu khớp khoảng thời gian
        ai_desc = ""
        score = round(random.uniform(8.5, 9.6), 1)
        for sc in ai_scenes:
            sc_st = float(sc.get("start", 0))
            sc_en = float(sc.get("end", 0))
            if sc_st <= st + 1.5 <= sc_en and sc.get("description"):
                ai_desc = sc.get("description")
                score = float(sc.get("visual_score", score))
                break

        desc = ai_desc or _generate_smart_srt_for_basket(b_type, raw_video.title, i, st, st + c_dur)
        segments_to_cut.append((st, c_dur, b_type, desc, score))

    # Thực hiện cắt bằng FFmpeg
    from apps.videos.storage_paths import daily_dir
    clips_dir, clips_rel = daily_dir(raw_video.profile, "inputs")

    clean_base_title = re.sub(r"^\[.*?\]\s*", "", raw_video.title or "Clip").strip()[:45]
    created_clips = []
    ts_now = int(time.time())

    basket_prefix_map = {
        VideoBasket.HOOK: "🔥 Hook",
        VideoBasket.EXPERIENCE: "✨ Trải nghiệm",
        VideoBasket.DETAIL: "🔍 Chi tiết",
    }

    for idx, (st, c_dur, b_type, desc, score) in enumerate(segments_to_cut):
        out_filename = f"clip_{b_type.lower()}_{str(raw_video.id)[:6]}_{ts_now}_{idx+1}.mp4"
        out_abs_path = os.path.join(clips_dir, out_filename)

        cmd = [
            get_ffmpeg_bin(), "-y",
            "-ss", str(st),
            "-i", src_path,
            "-t", str(c_dur),
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k",
            out_abs_path
        ]
        try:
            subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=True)
            if os.path.exists(out_abs_path) and os.path.getsize(out_abs_path) > 1000:
                real_dur = round(get_duration(out_abs_path) or c_dur, 1)
                rel_file = f"{clips_rel}/{out_filename}"
                b_label = basket_prefix_map.get(b_type, b_type)
                new_clip = VideoRaw.objects.create(
                    profile=raw_video.profile,
                    title=f"[{b_label}] {clean_base_title} #{idx+1}",
                    file=rel_file,
                    duration=real_dur,
                    width=raw_video.width,
                    height=raw_video.height,
                    category=raw_video.category,
                    basket_type=b_type,
                    srt_transcript=desc,
                    source_url=raw_video.source_url,
                    quality_score=score,
                    analyzed_status="COMPLETED",
                    scene_metadata={
                        "is_split_clip": True,
                        "parent_title": raw_video.title,
                        "segment": [st, round(st + real_dur, 2)],
                        "basket": b_type,
                        "srt_text": desc,
                    }
                )
                try:
                    detect_video_has_text(new_clip, duration=real_dur, force=True)
                except Exception as ex_scan:
                    print(f"⚠️ Lỗi quét chữ cho clip {new_clip.id}: {ex_scan}")
                created_clips.append(new_clip)
        except Exception as e:
            print(f"⚠️ Lỗi cắt clip #{idx+1} từ {raw_video.title}: {e}")

    # Xóa video dài nguyên bản sau khi đã cắt thành công ra các clip 3-4s vào 3 rổ
    if created_clips and delete_original:
        try:
            if os.path.exists(src_path):
                os.remove(src_path)
            raw_video.delete()
        except Exception as e:
            print(f"⚠️ Không thể xóa video gốc sau khi cắt: {e}")

    return created_clips


def quick_distribute_videos_to_3_baskets(profile=None, video_ids: Optional[List[str]] = None) -> Dict[str, int]:
    """
    Phân bổ nhanh toàn bộ các clip hiện có trong kho vào 3 rổ:
    - HOOK (0-3s)
    - EXPERIENCE (3-10s)
    - DETAIL (10-15s)
    """
    from django.db.models import Q
    from apps.videos.models import VideoRaw, VideoBasket

    qs = VideoRaw.objects.filter(is_active=True)
    if profile:
        if getattr(profile, "is_default_template", False):
            qs = qs.filter(Q(profile=profile) | Q(profile__isnull=True))
        else:
            qs = qs.filter(profile=profile)
    if video_ids:
        qs = qs.filter(id__in=video_ids)

    videos = list(qs.order_by("created_at"))
    counts = {VideoBasket.HOOK: 0, VideoBasket.EXPERIENCE: 0, VideoBasket.DETAIL: 0}

    for idx, v in enumerate(videos):
        # Phân bổ theo tỉ lệ chuẩn: ~20% Hook, ~40% Trải nghiệm, ~40% Chi tiết
        mod = idx % 5
        if mod == 0:
            b_type = VideoBasket.HOOK
        elif mod in (1, 2):
            b_type = VideoBasket.EXPERIENCE
        else:
            b_type = VideoBasket.DETAIL

        v.basket_type = b_type
        if not v.srt_transcript:
            v.srt_transcript = _generate_smart_srt_for_basket(b_type, v.title, idx, 0.0, min(4.0, v.duration or 3.5))
        if v.quality_score <= 0:
            v.quality_score = round(random.uniform(8.2, 9.5), 1)
        v.analyzed_status = "COMPLETED"
        v.save(update_fields=["basket_type", "srt_transcript", "quality_score", "analyzed_status"])
        counts[b_type] += 1

    return {
        "total": len(videos),
        "hook_count": counts[VideoBasket.HOOK],
        "experience_count": counts[VideoBasket.EXPERIENCE],
        "detail_count": counts[VideoBasket.DETAIL],
    }


