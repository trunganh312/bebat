"""
Video Remix & Automation Services cho Bể Bạt Trọng Trung.
Tích hợp: Gemini 3.6 + Edge-TTS + FFmpeg Sub-clip Slicer + TikTok No-Watermark Downloader + Sleep Flow.
"""

import os
import sys
import time
import re
import random
import subprocess
import tempfile
import asyncio
import shutil
import secrets
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Optional, Dict, Any
import requests
from django.conf import settings
from apps.videos.voice_manager import VoiceEngineUnavailable

# Đảm bảo PATH chứa ffmpeg (hỗ trợ cả Windows và Linux)
venv_bin = os.path.dirname(sys.executable)
project_bin = str(Path(__file__).resolve().parents[3] / "bin")
extra_paths = [p for p in [venv_bin, project_bin] if p and p not in os.environ.get("PATH", "")]
if extra_paths:
    os.environ["PATH"] = os.pathsep.join(extra_paths) + os.pathsep + os.environ.get("PATH", "")
from apps.core.constants import (
    BRAND_NAME, BRAND_FULL_NAME, BRAND_SLOGAN, BRAND_CTA,
    BE_BAT_PRODUCTS, WORDS_PER_SECOND, DEFAULT_FLOW_DURATION,
    DEFAULT_THICKNESS, THICKNESS_DESC, GENERAL_VIDEO_TOPICS,
    DEFAULT_HASHTAGS, SEO_TITLES_BOSS
)
from apps.core.models import get_dynamic_constant, get_active_profile
from apps.core.ai_client import get_ffmpeg_bin, get_ffprobe_bin
from apps.videos.step_log import slog, slog_step, timed_step, StepLogger, set_logger, clear_logger, run_ffmpeg_logged
from .content_engine import generate_tiktok_caption, generate_full_script_with_hook, get_all_preset_topics

def clean_script(raw_text: str) -> str:
    text = re.sub(r"\[.*?\]", "", raw_text)
    text = re.sub(r"\(.*?\)", "", text)
    text = re.sub(r"[#*`_~]", "", text)
    text = re.sub(r"^\s*[-*•]\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\n+", " ", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


def ascii_filename(name: str) -> str:
    """Tên file an toàn cho mọi hệ điều hành: bỏ dấu tiếng Việt, chỉ giữ chữ-số-._- (ffmpeg trên Windows hay lỗi với đường dẫn có dấu)."""
    import unicodedata
    base, dot, ext = (name or "video").rpartition(".")
    if not dot:
        base, ext = name, ""
    base = base.replace("đ", "d").replace("Đ", "D")
    base = unicodedata.normalize("NFKD", base).encode("ascii", "ignore").decode("ascii")
    base = re.sub(r"[^A-Za-z0-9._-]+", "_", base).strip("._") or "video"
    ext = re.sub(r"[^A-Za-z0-9]", "", ext)
    return f"{base}.{ext}" if ext else base


def get_duration(file_path: str) -> float:
    """
    Đọc thời lượng video, thử lần lượt: ffprobe (nếu có) -> `ffmpeg -i` -> mutagen (thuần Python, không phụ thuộc đường dẫn).
    Lỗi thì báo rõ lý do (stderr của ffmpeg) để dễ tìm nguyên nhân thay vì chỉ "không đọc được".
    """
    probe = get_ffprobe_bin()
    if probe != "ffprobe" or shutil.which("ffprobe"):
        try:
            res = subprocess.run(
                [probe, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", file_path],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", check=True,
            )
            return float(res.stdout.strip())
        except Exception:
            pass

    detail = ""
    try:
        res = subprocess.run(
            [get_ffmpeg_bin(), "-hide_banner", "-i", file_path],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
        )
        m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr or "")
        if m:
            return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        detail = (res.stderr or "").strip().splitlines()[-1:] or [""]
        detail = detail[0][:200]
    except Exception as e:
        detail = f"{type(e).__name__}: {e}"

    try:
        import mutagen
        mf = mutagen.File(file_path)
        if mf is not None and getattr(mf, "info", None) and getattr(mf.info, "length", 0):
            return float(mf.info.length)
    except Exception:
        pass
    raise RuntimeError(f"Không đọc được thời lượng video: {file_path} (ffmpeg: {detail or 'không có phản hồi'}; tồn tại file: {os.path.exists(file_path)})")


def trim_tiktok_outro(video_path: str) -> bool:
    """Cắt bỏ 2.0 giây outro đen logo TikTok cuối clip bằng Stream Copy 0% CPU."""
    try:
        dur = get_duration(video_path)
        if dur > 5.0:
            clean_dur = f"{dur - 2.0:.2f}"
            tmp_clean = video_path + ".trimmed.mp4"
            cmd = [get_ffmpeg_bin(), "-y", "-i", video_path, "-t", clean_dur, "-c", "copy", tmp_clean]
            subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
            if os.path.exists(tmp_clean) and os.path.getsize(tmp_clean) > 0:
                os.replace(tmp_clean, video_path)
                return True
    except Exception:
        pass
    return False


def download_tiktok_no_watermark(url: str, output_folder: str, remove_outro: bool = True) -> Optional[str]:
    """Tải video TikTok sạch 100% không logo, tự cắt outro đen."""
    url = url.strip()
    if not url:
        return None

    # Tự động phân giải link rút gọn điện thoại: vt.tiktok.com hoặc vm.tiktok.com
    if "vt.tiktok.com" in url or "vm.tiktok.com" in url:
        try:
            r = requests.head(
                url,
                allow_redirects=True,
                timeout=8,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            )
            if r.url and "tiktok.com" in r.url:
                url = r.url
        except Exception:
            pass

    os.makedirs(output_folder, exist_ok=True)
    m = re.search(r'/video/(\d+)', url)
    vid_id = m.group(1) if m else f"tk_{random.randint(1000, 9999)}"
    rnd_id = f"{int(time.time())}_{random.randint(100, 999)}"

    # 1. Thử TikWM
    try:
        api_url = "https://www.tikwm.com/api/"
        headers = {"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15"}
        res = requests.post(api_url, data={"url": url}, headers=headers, timeout=8)
        if res.status_code == 200:
            data = res.json()
            if data.get("code") == 0 and "data" in data:
                play_url = data["data"].get("play")
                if play_url:
                    out_path = os.path.join(output_folder, f"tiktok_{vid_id}_{rnd_id}.mp4")
                    r_vid = requests.get(play_url, headers=headers, stream=True, timeout=20)
                    if r_vid.status_code == 200:
                        with open(out_path, "wb") as f:
                            for chunk in r_vid.iter_content(chunk_size=1024*1024):
                                if chunk: f.write(chunk)
                        if remove_outro:
                            trim_tiktok_outro(out_path)
                        return out_path
    except Exception:
        pass

    # 2. Thử yt-dlp fallback
    try:
        import yt_dlp
        out_tmpl = os.path.join(output_folder, f"tiktok_{vid_id}_{rnd_id}.%(ext)s")
        ydl_opts = {
            'outtmpl': out_tmpl,
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'quiet': True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filepath = ydl.prepare_filename(info)
            if remove_outro and os.path.exists(filepath):
                trim_tiktok_outro(filepath)
            return filepath
    except Exception:
        pass

    return None


def crawl_niche_videos(keyword: str, count: int, output_folder: str, pexels_key: str = "") -> List[str]:
    """Cào video theo ngành hàng thủy sản / bể bạt sạch 100% không logo."""
    os.makedirs(output_folder, exist_ok=True)
    downloaded = []

    # 1. Thử Pexels API nếu có key cấu hình trong Dynamic Constants
    effective_pexels_key = pexels_key or get_dynamic_constant("PEXELS_API_KEY", "")
    if effective_pexels_key:
        try:
            api_url = "https://api.pexels.com/videos/search"
            headers = {"Authorization": effective_pexels_key.strip()}
            params = {"query": keyword, "orientation": "portrait", "per_page": min(count * 2, 20)}
            res = requests.get(api_url, headers=headers, params=params, timeout=10)
            if res.status_code == 200:
                videos = res.json().get("videos", [])
                for idx, v in enumerate(videos[:count]):
                    v_files = v.get("video_files", [])
                    best = next((f for f in v_files if f.get("height", 0) >= 1080), v_files[0] if v_files else None)
                    if best and best.get("link"):
                        out_p = os.path.join(output_folder, f"pexels_{idx}_{int(time.time())}.mp4")
                        r = requests.get(best["link"], stream=True, timeout=20)
                        if r.status_code == 200:
                            with open(out_p, "wb") as f:
                                for ch in r.iter_content(chunk_size=1024*1024):
                                    if ch: f.write(ch)
                            downloaded.append(out_p)
        except Exception:
            pass

    # 2. Cơ chế tìm kiếm Video TikTok thật theo ngành hàng qua Search Engine & Bóc Watermark
    if len(downloaded) < count:
        try:
            from curl_cffi import requests as c_requests
            import urllib.parse

            search_query = f'site:tiktok.com "{keyword}"'
            search_url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(search_query)}"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
            }
            res = c_requests.get(search_url, headers=headers, impersonate="chrome124", timeout=12)
            if res.status_code == 200:
                encoded_links = re.findall(r"uddg=([^&\"]+)", res.text)
                decoded_urls = [urllib.parse.unquote(l) for l in encoded_links]
                tiktok_urls = []
                for u in decoded_urls:
                    if "tiktok.com" in u and "/video/" in u:
                        clean_u = u.split("?")[0]
                        if clean_u not in tiktok_urls:
                            tiktok_urls.append(clean_u)

                from apps.videos.models import VideoRaw
                for u in tiktok_urls:
                    if len(downloaded) >= count:
                        break
                    # Bóc ID kiểm tra trùng lặp trong kho VideoRaw
                    m = re.search(r'/video/(\d+)', u)
                    vid_id = m.group(1) if m else ""
                    if vid_id and VideoRaw.objects.filter(source_url__icontains=vid_id).exists():
                        continue  # Đã có trong kho -> BỎ QUA VÀ QUÉT TIẾP ĐỂ BÙ!

                    saved_path = download_tiktok_no_watermark(u, output_folder, remove_outro=True)
                    if saved_path and os.path.exists(saved_path) and os.path.getsize(saved_path) > 10000:
                        downloaded.append(saved_path)
        except Exception:
            pass

    # 3. Fallback lấy từ CRAWL_VIDEO_SOURCES cấu hình trong Dynamic Constants trên Django Admin
    if len(downloaded) < count:
        preset_sources = get_dynamic_constant("CRAWL_VIDEO_SOURCES", [])
        if isinstance(preset_sources, list):
            for u in preset_sources:
                if len(downloaded) >= count:
                    break
                if isinstance(u, str) and u.startswith("http"):
                    try:
                        saved_path = download_tiktok_no_watermark(u, output_folder, remove_outro=True)
                        if saved_path and os.path.exists(saved_path) and os.path.getsize(saved_path) > 10000:
                            downloaded.append(saved_path)
                    except Exception:
                        pass

    return downloaded


def generate_gemini_script_with_brand(
    api_key: str,
    topic: str = "",
    target_seconds: int = DEFAULT_FLOW_DURATION,
    specific_product: Optional[Dict] = None,
    profile: Optional[Any] = None
) -> str:
    """
    Sinh kịch bản video ngắn (mặc định 40s) chuẩn theo BrandProfile của Shop:
    - Đọc thương hiệu, ngành hàng, USP, sản phẩm chủ lực và CTA từ cấu hình Shop.
    - Nếu user tự ghi topic: viết đúng theo topic đó.
    - Nếu không ghi topic: làm kịch bản giới thiệu shop & sản phẩm theo profile.
    """
    import google.generativeai as genai
    genai.configure(api_key=api_key, transport="rest")

    target_words = int(target_seconds * WORDS_PER_SECOND)
    min_words = max(20, target_words - 8)
    max_words = target_words + 8

    from apps.core.models import get_active_profile
    if not profile:
        profile = get_active_profile()

    # Xác định chủ đề kịch bản
    if topic and topic.strip():
        base_topic = topic.strip()
    elif specific_product:
        dim_str = specific_product.get("dimensions", "") or specific_product.get("name", "")
        base_topic = f"{profile.name} - Sản phẩm {dim_str} ({profile.niche})"
    else:
        base_topic = f"Giới thiệu sản phẩm {profile.name} ({profile.niche})"

    product_context = ""
    if specific_product:
        product_context = f"Thông tin chi tiết sản phẩm: {specific_product}."

    from apps.core.ai_client import call_ai_chat, build_creative_video_prompt
    prompt = build_creative_video_prompt(
        topic=base_topic,
        brand_name=profile.name,
        niche=profile.niche,
        main_products=profile.main_products,
        usp_highlights=profile.usp_highlights,
        target_audience=profile.target_audience,
        tone_of_voice=profile.get_tone_of_voice_display(),
        custom_instructions=profile.custom_prompt_instructions,
        cta=profile.default_cta,
        min_words=min_words,
        max_words=max_words,
        product_context=product_context,
        include_hook_title=False
    )
    # Gọi AI sinh kịch bản (Ưu tiên 9Router Claude Sonnet 4.6, fallback Google Gemini)
    try:
        raw_script = call_ai_chat(
            prompt=prompt,
            system_prompt=profile.get_effective_system_prompt() if profile else "",
            timeout=35
        )
        script_cleaned = clean_script(raw_script)
        final_script = script_cleaned if (script_cleaned and len(script_cleaned) > 20) else (raw_script if raw_script and len(raw_script) > 20 else "")
        if final_script:
            # Lệch nhiều so với mục tiêu (dài hơn 30% hoặc ngắn hơn 25%) thì nhờ AI VIẾT LẠI cho trọn ý, KHÔNG cắt cụt; lệch nhẹ giữ nguyên
            n_words = len(final_script.split())
            if n_words > target_words * 1.3 or n_words < target_words * 0.75:
                final_script = ai_rewrite_script_to_words(final_script, target_words, profile=profile, topic=base_topic)
            return final_script
    except Exception as e:
        raise RuntimeError(f"Lỗi tạo kịch bản AI: {e}")

    raise RuntimeError("Không thể tạo nội dung kịch bản AI. Vui lòng bấm 'Thử Lại'!")


def generate_tts_audio_with_alignment(
    text: str,
    voice_id: str = "vi-VN-NamMinhNeural",
    output_path: str = "",
    speed: float = None
) -> Tuple[str, List[Dict[str, Any]], float]:
    """
    Tạo giọng đọc ĐÚNG giọng và ĐÚNG tốc độ được chọn (voice_id, speed=1.25 nghĩa là nhanh gấp 1.25 lần).
    Không tự thay giọng khác khi lỗi: thử lại 1 lần với lỗi mạng tạm thời, nếu vẫn lỗi thì báo rõ lý do.
    Trả về: (output_path, sentences_info, total_duration) kèm mốc thời gian từng câu để khớp phụ đề và hình.
    """
    import re
    from apps.videos.voice_manager import generate_speech_advanced

    last_err = None
    for attempt in (1, 2, 3):
        try:
            out_p, sents, dur = generate_speech_advanced(text=text, voice_id=voice_id, output_path=output_path, speed=speed)
            if os.path.exists(out_p) and os.path.getsize(out_p) > 1000 and dur > 0:
                # nếu engine không trả mốc câu thì chia theo tỉ lệ số từ
                if not sents and dur > 0.5:
                    parts = [p.strip() for p in re.split(r'(?<=[.!?\n])\s+', (text or "")) if p.strip()] or [(text or "").strip()]
                    wc = [max(1, len(p.split())) for p in parts]
                    tw, cur = sum(wc), 0.0
                    sents = []
                    for ptxt, w in zip(parts, wc):
                        pd = dur * (w / tw)
                        sents.append({"text": ptxt, "start": round(cur, 3), "duration": round(pd, 3), "end": round(min(dur, cur + pd), 3)})
                        cur += pd
                return out_p, sents, dur
            last_err = RuntimeError("file giọng đọc tạo ra bị rỗng")
        except RuntimeError as e:
            # Chỉ re-raise nếu là lỗi cấu hình engine cục bộ (ví dụ máy chưa cài VieNeu)
            err_msg = str(e).lower()
            if "vieneu" in err_msg and "chưa cài" in err_msg:
                raise
            last_err = e
            if attempt < 3:
                time.sleep(2 * attempt)
        except Exception as e:
            last_err = e
            if attempt < 3:
                time.sleep(2 * attempt)
    raise RuntimeError(f"Không tạo được giọng đọc '{voice_id}' (tốc độ {speed or 1.0}x): {last_err}")


def generate_tts_audio(text: str, voice_id: str = "vi-VN-NamMinhNeural", output_path: str = "", speed: float = None) -> None:
    """Wrapper tương thích ngược cho generate_tts_audio."""
    generate_tts_audio_with_alignment(text, voice_id, output_path, speed)


def ai_rewrite_script_to_words(script: str, target_words: int, profile=None, topic: str = "") -> str:
    """
    Nhờ AI VIẾT LẠI kịch bản cho đạt khoảng `target_words` từ — RÚT GỌN hoặc MỞ RỘNG tùy bản gốc — nhưng luôn trọn vẹn:
    mở đầu cuốn hút, đủ ý, kết bằng lời kêu gọi. Không cắt cụt. Lỗi/AI không đạt thì trả nguyên bản gốc.
    """
    original = (script or "").strip()
    if not original or target_words < 20:
        return original
    cur = len(original.split())
    lengthen = target_words > cur
    try:
        from apps.core.ai_client import call_ai_chat
        brand = (getattr(profile, "name", "") or "").strip()
        usp = (getattr(profile, "usp_highlights", "") or "").strip()
        action = (
            "DÀI HƠN: bổ sung thêm ý hữu ích (lợi ích, ưu điểm, cách dùng, đối tượng phù hợp, lý do nên chọn) dựa trên thông tin shop; "
            "TUYỆT ĐỐI không bịa số liệu, giá, khuyến mãi hay cam kết không có thật; không lặp ý."
            if lengthen else
            "GỌN HƠN: giữ các ý quan trọng nhất, bỏ ý trùng lặp, KHÔNG cắt cụt giữa chừng."
        )
        prompt = (
            f"Hãy viết lại kịch bản lời đọc video ngắn dưới đây thành bản {action}\n"
            f"- Độ dài khoảng {target_words} từ (trong khoảng {int(target_words * 0.9)}–{int(target_words * 1.1)} từ). Bản gốc hiện có {cur} từ.\n"
            "- Giữ nguyên giọng văn; câu mở đầu thật cuốn hút; kết thúc bằng lời kêu gọi tự nhiên; ý trọn vẹn, mạch lạc từ đầu đến cuối.\n"
            "- Đây là lời đọc liền mạch: KHÔNG tiêu đề, KHÔNG gạch đầu dòng, KHÔNG ký hiệu, KHÔNG chú thích.\n"
            "- Chỉ trả về nội dung lời đọc.\n"
            + (f"- Thương hiệu: {brand}.\n" if brand else "")
            + (f"- Điểm mạnh của shop: {usp}.\n" if usp and lengthen else "")
            + (f"- Chủ đề: {topic}.\n" if topic else "")
            + f"\nKỊCH BẢN GỐC:\n{original}"
        )
        raw = call_ai_chat(prompt=prompt, system_prompt="", timeout=60)
        cleaned = clean_script(raw) if raw else ""
        words = len(cleaned.split()) if cleaned else 0
        # chấp nhận khi đúng hướng (dài hơn nếu cần mở rộng / ngắn hơn nếu cần rút gọn) và không lệch quá xa mục tiêu
        right_way = (words > cur) if lengthen else (words < cur)
        if cleaned and right_way and int(target_words * 0.7) <= words <= int(target_words * 1.35):
            return cleaned
    except Exception as e:
        print(f"⚠️ AI chưa viết lại được kịch bản (giữ nguyên bản đầy đủ): {e}")
    return original


def ai_condense_script(script: str, target_words: int, profile=None, topic: str = "") -> str:
    return ai_rewrite_script_to_words(script, target_words, profile=profile, topic=topic)


def fit_tts_to_target(script_text: str, voice_id: str, output_path: str, speed: float,
                      target_seconds: float, tolerance_sec: float = 5.0, max_rounds: int = 3,
                      profile=None, topic: str = ""):
    """
    Tạo giọng đọc sao cho thời lượng nằm trong [mục tiêu - tolerance_sec, mục tiêu + tolerance_sec] (vd 40s -> 35–45s).
    Ngoài khoảng đó thì nhờ AI VIẾT LẠI kịch bản (rút gọn hoặc mở rộng, luôn trọn ý — không cắt cụt) rồi tạo lại giọng;
    Tuyệt đối không tự đổi giọng hay tốc độ đã chọn. Giữ bản gần mục tiêu nhất.
    Trả (audio_path, sentences_info, audio_dur, script_cuối_cùng).
    """
    base_speed = float(speed) if speed else 1.0
    lo, hi = (target_seconds - tolerance_sec, target_seconds + tolerance_sec) if target_seconds else (0, 1e9)

    def synth(txt, spd):
        with slog_step(f"Tạo giọng đọc '{voice_id}' ({len(txt.split())} từ, tốc độ {spd:.2f}x)"):
            res = generate_tts_audio_with_alignment(text=txt, voice_id=voice_id, output_path=output_path, speed=spd)
        slog(f"   🎧 Giọng đọc dài {res[2]:.1f}s" + (f" (mục tiêu {target_seconds:.0f}s, cho phép {lo:.0f}–{hi:.0f}s)" if target_seconds else ""))
        return res

    script, cur_speed = script_text, base_speed
    audio_path, sentences_info, audio_dur = synth(script, cur_speed)
    best = (abs(audio_dur - target_seconds) if target_seconds else 0.0, script, cur_speed)

    for _ in range(max_rounds):
        if not target_seconds or lo <= audio_dur <= hi:
            break
        words = len(script.split())
        goal_words = max(25, int(round(words * target_seconds / audio_dur)))
        with slog_step(f"AI viết lại kịch bản (mục tiêu ~{goal_words} từ)"):
            rewritten = ai_rewrite_script_to_words(script, goal_words, profile=profile, topic=topic)
        if rewritten and rewritten != script:
            slog(f"✍️ Giọng đọc {audio_dur:.0f}s lệch mục tiêu {target_seconds:.0f}s (cho phép {lo:.0f}–{hi:.0f}s) -> AI viết lại kịch bản {words} -> {len(rewritten.split())} từ")
            script = rewritten
        else:
            # AI không viết lại được: GIỮ NGUYÊN giọng và tốc độ người dùng chọn, chấp nhận độ dài hiện có (không chỉnh ngầm)
            slog(f"ℹ️ AI chưa viết lại được -> giữ nguyên kịch bản, giọng và tốc độ {cur_speed:.2f}x như đã chọn (video {audio_dur:.0f}s)")
            break
        try:
            new_p, new_sents, new_dur = synth(script, cur_speed)
            audio_path, sentences_info, audio_dur = new_p, new_sents, new_dur
            dist = abs(audio_dur - target_seconds)
            if dist < best[0]:
                best = (dist, script, cur_speed)
        except Exception as e_synth:
            slog(f"⚠️ Tạo giọng cho kịch bản viết lại gặp sự cố ({e_synth}) -> giữ nguyên bản đọc hợp lệ trước đó.")
            break

    # nếu lần cuối không phải bản gần mục tiêu nhất thì tạo lại bản tốt nhất
    if target_seconds and abs(audio_dur - target_seconds) > best[0] + 0.5:
        try:
            script, cur_speed = best[1], best[2]
            audio_path, sentences_info, audio_dur = synth(script, cur_speed)
        except Exception:
            pass
    return audio_path, sentences_info, audio_dur, script


def get_system_bold_font() -> str:
    """Trả về đường dẫn font TTF nét đậm hỗ trợ tiếng Việt trên hệ thống."""
    candidate_fonts = [
        # Windows
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/tahomabd.ttf",
        # Linux
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for fp in candidate_fonts:
        if os.path.exists(fp):
            return fp
    return ""


def ffmpeg_filter_path(path: str) -> str:
    """Escape đường dẫn dùng trong filter ffmpeg (Windows: đổi \\ thành / và escape dấu ':' của ổ đĩa)."""
    return str(path).replace("\\", "/").replace(":", "\\:")


def format_hook_text(raw_text: str, max_words_per_line: int = 5) -> str:
    """
    Format câu hook giật tít:
    - Viết hoa toàn bộ
    - Tự động bẻ dòng bằng \\n nếu dài hơn max_words_per_line để vừa khung hình 1080px 9:16
    """
    cleaned = re.sub(r'["\']', '', raw_text).strip()
    cleaned = re.sub(r'\s+', ' ', cleaned)
    words = cleaned.split()
    if not words:
        from apps.core.models import get_active_profile
        prof = get_active_profile()
        return f"{prof.name.upper()} CHÍNH HÃNG" if prof else "SẢN PHẨM CHÍNH HÃNG"

    # Nếu câu dài trên 5 từ, bẻ thành 2 dòng cân đối
    if len(words) > max_words_per_line:
        mid = (len(words) + 1) // 2
        line1 = " ".join(words[:mid])
        line2 = " ".join(words[mid:])
        return f"{line1.upper()}\n{line2.upper()}"
    return cleaned.upper()


def extract_hook_candidate(script_text: str, topic: str = "") -> str:
    """
    Tự động nhờ AI sáng tạo câu Hook giật tít đắt giá (3-7 từ) chuẩn ĐA NGÀNH HÀNG:
    - AI tự phân tích nội dung kịch bản và ngành hàng để sinh hook giữ chân người xem.
    - Tuyệt đối không fix cứng bất kỳ sản phẩm hay ngành hàng nào.
    """
    from apps.core.models import get_active_profile
    from apps.videos.content_engine import generate_ai_hook_for_script
    prof = get_active_profile()
    return generate_ai_hook_for_script(script_text=script_text, topic=topic, profile=prof)


def build_hook_drawtext_filter(
    hook_text: str,
    temp_dir: str,
    hook_style: str = "intro_3s",
    hook_color: str = "yellow",
    hook_duration: float = 0.1
) -> Optional[str]:
    """
    Sinh chuỗi filter FFmpeg drawtext vẽ câu Hook chuẩn CapCut lên video 1080x1920:
    - Tách từng dòng vẽ độc lập để tránh bug missing glyph newline trong ffmpeg drawtext.
    - hook_style:
      + 'intro_3s' / 'intro_2s' / 'intro_flash': Giật tít to ở 0.1s đầu video (Flash Cover Frame) để ăn Thumbnail TikTok/Reels nhưng không che video người xem
      + 'top_banner': Cố định ở 1/4 phía trên màn hình xuyên suốt video
      + 'top_banner_2s': Nằm phía trên nhưng cũng tự biến mất sau hook_duration (mặc định 0.1s)
    - hook_color:
      + 'yellow': Chữ vàng tươi TikTok #FFE600, viền đen 3px, hộp đen mờ bo góc
      + 'white': Chữ trắng #FFFFFF, viền đen 3px, hộp đen mờ bo góc
    - hook_duration: Mặc định 0.1s (Chuẩn Flash Thumbnail giật tít mở đầu video ngắn).
    """
    font_path = get_system_bold_font()
    if not font_path:
        return None

    formatted_text = format_hook_text(hook_text)
    lines = [line.strip() for line in formatted_text.splitlines() if line.strip()]
    if not lines:
        return None

    # Style màu sắc chuẩn CapCut giật tít
    if hook_color == "white" or "WHITE" in hook_style:
        color_props = "fontcolor=white:borderw=4:bordercolor=black"
        box_props = "box=1:boxcolor=black@0.85:boxborderw=18"
    elif "RED" in hook_style:
        color_props = "fontcolor=white:borderw=4:bordercolor=black"
        box_props = "box=1:boxcolor=0xCC0000@0.9:boxborderw=18"
    elif "CYAN" in hook_style:
        color_props = "fontcolor=0x00FFFF:borderw=4:bordercolor=black"
        box_props = "box=1:boxcolor=black@0.85:boxborderw=18"
    elif "EMERALD" in hook_style:
        color_props = "fontcolor=white:borderw=4:bordercolor=0x064E3B"
        box_props = "box=1:boxcolor=0x059669@0.9:boxborderw=18"
    else:
        # Mặc định BLACK_YELLOW (chuẩn CapCut giật tít TikTok Hot): Chữ vàng tươi #FFE600, viền đen nét đậm, hộp đen mờ
        color_props = "fontcolor=0xFFE600:borderw=4:bordercolor=black"
        box_props = "box=1:boxcolor=black@0.85:boxborderw=18"

    # Cỡ chữ TO HƠN (76px) & Khoảng cách dòng chuẩn
    font_size = 76
    line_step = 108

    # Vị trí trục Y & Thời gian hiển thị:
    dur_val = f"{hook_duration:g}"
    if hook_style == "cover_only":
        # CHẾ ĐỘ ẢNH BÌA (Cover Flash Frame): Chỉ xuất hiện đúng 0.08s đầu tiên (2 frame) để TikTok/Reels/Shorts bắt làm Ảnh Bìa trên trang cá nhân.
        # Khi người xem bấm vào video xem thì xem như hoàn toàn KHÔNG THẤY chữ này, video sạch bóng 100%!
        total_block_h = (len(lines) - 1) * line_step + font_size
        base_y = int((1920 - total_block_h) / 2)
        enable_filter = ":enable='between(t,0,0.08)'"
    elif hook_style == "top_banner":
        base_y = 360 if len(lines) == 1 else 300
        enable_filter = ""
    elif hook_style in ["top_banner_2s", "top_2s"]:
        base_y = 360 if len(lines) == 1 else 300
        enable_filter = f":enable='between(t,0,{dur_val})'"
    else:
        # intro_3s / intro_2s: Đặt ngay trọng tâm chính giữa màn hình (Center Y = 960) giật tít đúng 0.1s đầu rồi biến mất
        total_block_h = (len(lines) - 1) * line_step + font_size
        base_y = int((1920 - total_block_h) / 2)
        enable_filter = f":enable='between(t,0,{dur_val})'"

    sub_filters = []
    for idx, line_str in enumerate(lines):
        line_txt_file = os.path.join(temp_dir, f"hook_line_{idx}_{int(time.time())}_{secrets.token_hex(2)}.txt")
        with open(line_txt_file, "w", encoding="utf-8") as f:
            f.write(line_str)
        curr_y = base_y + (idx * line_step)
        sub_filters.append(
            f"drawtext=expansion=none:fontfile='{ffmpeg_filter_path(font_path)}':textfile='{ffmpeg_filter_path(line_txt_file)}':"
            f"fontsize={font_size}:{color_props}:{box_props}:"
            f"x=(w-text_w)/2:y={curr_y}{enable_filter}"
        )

    return ",".join(sub_filters)


def smart_sub_chunking(script_text: str, target_words: int = 5) -> List[str]:
    """
    Cắt kịch bản thành từng cụm từ 3-5 từ tự nhiên cho phụ đề nhảy theo giọng đọc CapCut:
    - Ngắt theo mệnh đề dấu câu (, . ! ? ; : \n)
    - Nếu mệnh đề dài, chia đều thành các cụm 3-5 từ để không bị ngắt cụm từ vô lý.
    """
    text = re.sub(r'[\*#_\[\]\(\)\{\}\\\/<>~`]', '', script_text or "").strip()
    text = re.sub(r'\s+', ' ', text)
    if not text:
        return []

    raw_clauses = re.split(r'([.,!?;:\n]+)', text)
    clauses = []
    for i in range(0, len(raw_clauses) - 1, 2):
        c = raw_clauses[i].strip()
        p = raw_clauses[i + 1].strip()
        if c:
            clauses.append((c, p))
    if len(raw_clauses) % 2 == 1 and raw_clauses[-1].strip():
        clauses.append((raw_clauses[-1].strip(), ''))

    chunks = []
    for clause_text, punct in clauses:
        words = clause_text.split()
        if not words:
            continue

        if len(words) <= 6:
            chunks.append(f"{clause_text}{punct}")
            continue

        total_w = len(words)
        n_chunks = max(2, (total_w + target_words - 1) // target_words)
        avg = total_w // n_chunks
        rem = total_w % n_chunks

        idx = 0
        for c_idx in range(n_chunks):
            count = avg + (1 if c_idx < rem else 0)
            chunk_words = words[idx : idx + count]
            idx += count
            p_to_add = punct if c_idx == n_chunks - 1 else ''
            chunks.append(' '.join(chunk_words) + p_to_add)

    return chunks


def format_ass_time(seconds: float) -> str:
    """Format thời gian theo chuẩn ASS: H:MM:SS.cs"""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    cs = int(round((seconds - int(seconds)) * 100))
    if cs >= 100:
        cs = 99
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def generate_ass_subtitles(
    script_text: str,
    total_duration: float,
    output_ass_path: str,
    style_mode: str = "karaoke_yellow",
    sentences_info: Optional[List[Dict[str, Any]]] = None
) -> bool:
    """
    Tự động sinh file phụ đề .ass chuẩn CapCut / TikTok viral nhảy chữ theo nhịp nói:
    - style_mode:
      + 'karaoke_yellow' (mặc định): Chữ trắng viền đen dày, chữ đang phát âm VÀNG RỰC viền đen (Chuẩn TikTok Viral)
      + 'box_yellow': Chữ vàng tươi TikTok &H0000E6FF, hộp đen mờ bo viền
      + 'box_white': Chữ trắng &H00FFFFFF, hộp đen mờ bo viền
    - Nếu có sentences_info: Dùng mốc thời gian thực tế của từng câu từ Edge-TTS / VieNeu -> Đồng bộ chính xác 100%.
    - Vị trí an toàn: MarginV=420 (nằm ngay phía trên vùng caption bài viết TikTok).
    """
    is_karaoke = (style_mode in ["karaoke_yellow", "highlight_yellow", "karaoke", "default"]) or (style_mode not in ["box_yellow", "box_white"])

    if is_karaoke:
        # Kiểu chữ trắng viền đen sắc nét, nảy chữ vàng theo từng từ phát âm (Không hộp đen mờ)
        style_header = "Style: CapCutSub,Liberation Sans,68,&H00FFFFFF,&H0000F2FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,0,2,50,50,420,1"
    elif style_mode == "box_white":
        primary_col = "&H00FFFFFF"
        back_col = "&HB0000000"
        style_header = f"Style: CapCutSub,Liberation Sans,54,{primary_col},&H000000FF,&H00000000,{back_col},-1,0,0,0,100,100,1,0,3,10,0,2,60,60,420,1"
    else:
        primary_col = "&H0000E6FF"
        back_col = "&HB0000000"
        style_header = f"Style: CapCutSub,Liberation Sans,54,{primary_col},&H000000FF,&H00000000,{back_col},-1,0,0,0,100,100,1,0,3,10,0,2,60,60,420,1"

    ass_lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        style_header,
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"
    ]

    def _build_highlight_dialogues(part_words: List[str], p_st: float, p_end: float) -> List[str]:
        lines = []
        tot_w = len(part_words)
        p_dur = p_end - p_st
        if tot_w == 0 or p_dur <= 0.05:
            return lines

        if not is_karaoke:
            txt = " ".join(part_words).upper()
            lines.append(f"Dialogue: 0,{format_ass_time(p_st)},{format_ass_time(p_end)},CapCutSub,,0,0,0,,{txt}")
            return lines

        # Tính thời lượng từng từ theo độ dài ký tự
        word_lens = [max(1, len(w)) for w in part_words]
        sum_len = max(1, sum(word_lens))

        cur_w_st = p_st
        for k in range(tot_w):
            w_dur = p_dur * (word_lens[k] / sum_len)
            cur_w_end = min(p_end, cur_w_st + w_dur) if k < tot_w - 1 else p_end

            # Tạo dòng chữ trong đó từ thứ k màu vàng chanh TikTok, các từ khác màu trắng
            tokens = []
            for idx, item in enumerate(part_words):
                if idx == k:
                    tokens.append(f"{{\\c&H0000F2FF&}}{item}{{\\c&H00FFFFFF&}}")
                else:
                    tokens.append(item)

            line_text = " ".join(tokens)
            lines.append(f"Dialogue: 0,{format_ass_time(cur_w_st)},{format_ass_time(cur_w_end)},CapCutSub,,0,0,0,,{line_text}")
            cur_w_st = cur_w_end

        return lines

    # ƯU TIÊN 1: Dùng sentences_info mốc thời gian thực tế chuẩn xác 100% từ Edge-TTS / VieNeu
    if sentences_info:
        for s in sentences_info:
            txt = s.get("text", "").strip()
            s_st = float(s.get("start", 0.0))
            s_dur = float(s.get("duration", 0.0))
            s_end = float(s.get("end", s_st + s_dur))
            if not txt or s_dur <= 0.2:
                continue

            words = txt.split()
            tot_w = len(words)

            if tot_w <= 6:
                ass_lines.extend(_build_highlight_dialogues(words, s_st, s_end))
            elif tot_w <= 12:
                mid = tot_w // 2
                half_dur = s_dur * (mid / tot_w)
                ass_lines.extend(_build_highlight_dialogues(words[:mid], s_st, s_st + half_dur))
                ass_lines.extend(_build_highlight_dialogues(words[mid:], s_st + half_dur, s_end))
            else:
                step = (tot_w + 2) // 3
                w_idx = 0
                cur_st = s_st
                for p_idx in range(3):
                    cnt = min(step, tot_w - w_idx)
                    if cnt <= 0:
                        break
                    part_words = words[w_idx : w_idx + cnt]
                    w_idx += cnt
                    part_dur = s_dur * (cnt / tot_w)
                    part_end = min(s_end, cur_st + part_dur) if p_idx < 2 else s_end
                    ass_lines.extend(_build_highlight_dialogues(part_words, cur_st, part_end))
                    cur_st = part_end

        try:
            out_d = os.path.dirname(output_ass_path)
            if out_d:
                os.makedirs(out_d, exist_ok=True)
            with open(output_ass_path, "w", encoding="utf-8") as f:
                f.write("\n".join(ass_lines))
            return True
        except Exception as e:
            print(f"⚠️ Lỗi ghi file ASS subtitle từ sentences_info: {e}")
            return False

    # ƯU TIÊN 2: Fallback theo cụm từ và tỷ lệ trọng số
    chunks = smart_sub_chunking(script_text)
    if not chunks or total_duration <= 0.5:
        return False

    weights = []
    for c in chunks:
        words = c.split()
        w = len(words) * 1.0 + len(c) * 0.05
        if c.endswith(('.', '!', '?')):
            w += 0.4
        elif c.endswith((',', ';', ':')):
            w += 0.2
        weights.append(max(w, 0.5))

    sum_w = sum(weights)
    if sum_w <= 0:
        return False

    curr_time = 0.0
    for idx, (c, w) in enumerate(zip(chunks, weights)):
        dur = total_duration * (w / sum_w)
        if dur < 0.5:
            dur = 0.5
        start_t = curr_time
        end_t = min(curr_time + dur, total_duration)
        if idx == len(chunks) - 1:
            end_t = total_duration

        words = c.strip().split()
        ass_lines.extend(_build_highlight_dialogues(words, start_t, end_t))
        curr_time = end_t
        if curr_time >= total_duration:
            break

    try:
        out_d = os.path.dirname(output_ass_path)
        if out_d:
            os.makedirs(out_d, exist_ok=True)
        with open(output_ass_path, "w", encoding="utf-8") as f:
            f.write("\n".join(ass_lines))
        return True
    except Exception as e:
        print(f"⚠️ Lỗi ghi file ASS subtitle: {e}")
        return False
        return False


def replace_audio_in_single_video(
    source_video_path: str,
    audio_path: str,
    target_duration: float,
    output_path: str,
    hook_text: str = "",
    hook_style: str = "intro_3s",
    hook_color: str = "yellow",
    hook_duration: float = 0.1,
    enable_sub: bool = True,
    sub_style: str = "box_yellow",
    script_text: str = "",
    sentences_info: Optional[List[Dict[str, Any]]] = None
) -> Tuple[bool, str, int]:
    """
    CHẾ ĐỘ 1 VIDEO: GIỮ NGUYÊN VẸN 100% VIDEO GỐC (VOICEOVER REPLACEMENT):
    - Không cắt lát 4-7s, không xáo trộn cảnh.
    - Giữ trọn vẹn mạch hình ảnh video gốc từ đầu đến cuối.
    - Xóa bỏ hoàn toàn âm thanh cũ, đè giọng đọc AI thuyết minh mới.
    - Scale chuẩn dọc 9:16 Full HD (1080x1920) tràn viền điện thoại.
    - In câu Hook CapCut giật tít lên video nếu có.
    - In phụ đề tự động (Auto Subtitles CapCut) nhảy theo nhịp nói nếu có.
    - Nếu video gốc ngắn hơn audio thuyết minh: tự động lặp lại video (-stream_loop -1).
    - Nếu video gốc dài hơn audio thuyết minh: tự động khớp chính xác thời lượng theo audio (-t target_duration).
    """
    try:
        dur_video = get_duration(source_video_path)
    except Exception as e:
        return False, f"Không đọc được thời lượng video gốc: {e}", 0

    if dur_video <= 0:
        return False, "Thời lượng video gốc không hợp lệ", 0

    out_p = os.path.dirname(output_path)
    if out_p:
        os.makedirs(out_p, exist_ok=True)
    dur_str = f"{target_duration:.3f}"

    # Scale chuẩn 1080x1920 30fps Full HD tràn viền điện thoại
    vf = ["scale=1080:1920:force_original_aspect_ratio=increase", "crop=1080:1920", "setsar=1", "fps=30"]
    temp_dir_to_clean = None
    if hook_text or (enable_sub and script_text):
        temp_dir_to_clean = tempfile.mkdtemp(prefix="bebat_hook_sub_")

    if hook_text and temp_dir_to_clean:
        h_filter = build_hook_drawtext_filter(hook_text, temp_dir_to_clean, hook_style, hook_color, hook_duration)
        if h_filter:
            vf.append(h_filter)

    if enable_sub and script_text and temp_dir_to_clean:
        ass_path = os.path.join(temp_dir_to_clean, "subtitles.ass")
        if generate_ass_subtitles(script_text, target_duration, ass_path, style_mode=sub_style, sentences_info=sentences_info):
            vf.append(f"subtitles='{ffmpeg_filter_path(ass_path)}'")

    vf_str = ",".join(vf)

    # Nếu video gốc ngắn hơn audio kịch bản -> loop video cho đến khi hết lời bình
    loop_args = ["-stream_loop", "-1"] if dur_video < (target_duration - 0.5) else []

    cmd = [
        get_ffmpeg_bin(), "-y",
        *loop_args,
        "-i", source_video_path,
        "-i", audio_path,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-vf", vf_str,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        "-map_metadata", "-1",
        "-t", dur_str,
        "-shortest",
        output_path
    ]

    try:
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            return True, "Đã lồng giọng đọc mới thành công và giữ trọn vẹn 100% video gốc", 1
    except subprocess.CalledProcessError as e:
        err_msg = e.stderr.decode('utf-8', errors='ignore') if e.stderr else str(e)
        print(f"⚠️ Lỗi replace_audio_in_single_video: {err_msg}")
        try:
            # Fallback giữ nguyên kích thước gốc nếu filter lỗi
            cmd_fallback = [
                get_ffmpeg_bin(), "-y",
                *loop_args,
                "-i", source_video_path,
                "-i", audio_path,
                "-map", "0:v:0",
                "-map", "1:a:0",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k",
                "-movflags", "+faststart",
                "-map_metadata", "-1",
                "-t", dur_str,
                "-shortest",
                output_path
            ]
            slog("⚠️ Render nhanh lỗi -> chạy lại bằng chế độ nén an toàn (chậm hơn)...")
            run_ffmpeg_logged(cmd_fallback, "Render dự phòng", total_sec=float(target_duration))
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                return True, "Đã lồng giọng đọc mới thành công (Fallback)", 1
        except Exception as e2:
            return False, f"Lỗi render video: {e2}", 0

    finally:
        if temp_dir_to_clean and os.path.exists(temp_dir_to_clean):
            shutil.rmtree(temp_dir_to_clean, ignore_errors=True)

    return False, "Không tạo được file video đầu ra", 0


KEYWORD_TAG_RULES = [
    {
        "tag": "water_drain",
        "keywords": ["xả đáy", "rốn xả", "thoát nước", "van xả", "gom cặn", "cặn bẩn", "hút đáy", "xả nước", "thay nước", "rút ống", "rốn phễu", "xả sạch"]
    },
    {
        "tag": "canvas_quality",
        "keywords": ["5 zem", "độ dày", "bạt pvc", "2 lớp", "bền bỉ", "dẻo dai", "rách", "thấm", "chịu lực", "hàn nhiệt", "tia uv", "chống thấm", "độ bền", "nguyên sinh", "mối hàn"]
    },
    {
        "tag": "feeding",
        "keywords": ["cho ăn", "cám", "mồi", "thức ăn", "máng nổi", "ăn khỏe", "bắt mồi", "đói"]
    },
    {
        "tag": "fish_eel",
        "keywords": ["nuôi lươn", "con giống", "nuôi cá", "ốc nhồi", "ba ba", "cá trê", "cá lóc", "tăng trọng", "da vàng", "mật độ", "thủy sản", "lươn không bùn", "ốc bươu"]
    },
    {
        "tag": "setup_diy",
        "keywords": ["lắp đặt", "dựng khung", "ống kẽm", "đóng cọc", "trải bạt", "tự làm", "30 phút", "đất trống", "sân vườn", "mặt bích", "khung sắt", "cắm cọc"]
    },
    {
        "tag": "farm_overview",
        "keywords": ["trang trại", "quy mô", "tiết kiệm", "hồ xi măng", "mô hình", "khởi nghiệp", "kinh tế", "doanh thu", "chi phí", "thu tiền", "sân vườn", "sau nhà"]
    }
]


def select_balanced_3_basket_clips(raw_videos: List[Any], target_seconds: float = 40.0) -> List[Any]:
    """
    Chọn tổ hợp các clip 3-4s cân đối từ 3 mục (HOOK -> EXPERIENCE -> DETAIL)
    ưu tiên các clip ít dùng nhất (usage_count thấp nhất) để ghép thành video hoàn chỉnh.
    """
    if not raw_videos:
        return []

    total_needed = max(6, min(18, int(round(target_seconds / 3.2)) + 2))
    hooks = [v for v in raw_videos if getattr(v, "basket_type", "") == "HOOK"]
    exps = [v for v in raw_videos if getattr(v, "basket_type", "") == "EXPERIENCE"]
    details = [v for v in raw_videos if getattr(v, "basket_type", "") == "DETAIL"]
    others = [v for v in raw_videos if getattr(v, "basket_type", "") not in ("HOOK", "EXPERIENCE", "DETAIL")]

    for group in (hooks, exps, details, others):
        group.sort(key=lambda v: (getattr(v, "usage_count", 0) or 0, random.random()))

    n_hook = max(2, int(round(total_needed * 0.25)))
    n_exp = max(3, int(round(total_needed * 0.45)))
    n_det = max(2, total_needed - n_hook - n_exp)

    selected = []
    selected.extend(hooks[:n_hook])
    selected.extend(exps[:n_exp])
    selected.extend(details[:n_det])

    # Nếu mục nào thiếu thì bù từ các mục còn dư
    if len(selected) < total_needed:
        used_ids = {v.id for v in selected if hasattr(v, "id")}
        remaining = [v for v in (hooks + exps + details + others) if getattr(v, "id", None) not in used_ids]
        remaining.sort(key=lambda v: (getattr(v, "usage_count", 0) or 0, random.random()))
        selected.extend(remaining[: total_needed - len(selected)])

    return selected


def plan_contextual_slices(
    source_video_paths: List[str],
    durations: Dict[str, float],
    target_duration: float,
    script_text: str = "",
    min_slice: float = 3.0,
    max_slice: float = 4.0,
    sentences_info: Optional[List[Dict[str, Any]]] = None
) -> List[Dict[str, Any]]:
    """
    THUẬT TOÁN GHÉP VIDEO TỪ 3 MỤC CLIP 3-4 GIÂY (HOOK -> TRẢI NGHIỆM -> CHI TIẾT):
    - Không còn cắt từ video dài. Toàn bộ kho là các clip ngắn 3-4s chia vào 3 mục:
      1. Mục HOOK (3-4s/clip): Dùng cho phần mở đầu thu hút người xem.
      2. Mục EXPERIENCE / Trải nghiệm (3-4s/clip): Dùng cho phần giữa (quay sản phẩm đang dùng thực tế).
      3. Mục DETAIL / Chi tiết (3-4s/clip): Dùng cho phần cuối (cận cảnh chất liệu, tính năng & CTA).
    - Mỗi phân đoạn dài chuẩn 3.0s - 4.0s (lấy trọn vẹn clip ngắn 3-4s trong kho).
    """
    from apps.videos.models import VideoRaw

    if not source_video_paths:
        return []

    raw_map = {}
    basket_pools: Dict[str, List[str]] = {
        "HOOK": [],
        "EXPERIENCE": [],
        "DETAIL": [],
        "GENERAL": []
    }
    for p in source_video_paths:
        base = os.path.basename(p)
        vr = VideoRaw.objects.filter(file__icontains=base).first()
        if vr:
            raw_map[p] = vr
            b_type = getattr(vr, "basket_type", "GENERAL") or "GENERAL"
            if b_type in basket_pools:
                basket_pools[b_type].append(p)
            else:
                basket_pools["GENERAL"].append(p)
        else:
            basket_pools["GENERAL"].append(p)

    # Shuffle nhẹ từng rổ nhưng ưu tiên điểm chất lượng cao
    for b_key in basket_pools:
        basket_pools[b_key].sort(
            key=lambda p: (
                getattr(raw_map.get(p), "usage_count", 0) if raw_map.get(p) else 0,
                -(getattr(raw_map.get(p), "quality_score", 8.0) if raw_map.get(p) else 8.0),
                random.random()
            )
        )

    planned_slices = []
    accumulated_dur = 0.0
    used_sources_in_video = set()
    last_src = None

    basket_label_map = {
        "HOOK": "🎯 Mục 1: Hook mở đầu",
        "EXPERIENCE": "✨ Mục 2: Trải nghiệm thực tế",
        "DETAIL": "🔍 Mục 3: Chi tiết & Tính năng",
    }

    while accumulated_dur < (target_duration - 0.3):
        needed = target_duration - accumulated_dur
        progress_ratio = accumulated_dur / max(1.0, target_duration)

        # Xác định mục (rổ) theo đúng thứ tự 3 phần:
        # - Đầu video (clip đầu tiên hoặc < 22% thời lượng): HOOK
        # - Giữa video (22% -> 68% thời lượng): EXPERIENCE (Trải nghiệm)
        # - Cuối video (> 68% thời lượng): DETAIL (Chi tiết)
        if len(planned_slices) == 0 or progress_ratio < 0.22:
            preferred_basket = "HOOK"
        elif progress_ratio < 0.68:
            preferred_basket = "EXPERIENCE"
        else:
            preferred_basket = "DETAIL"

        # Chọn clip từ mục tương ứng (ưu tiên clip chưa xuất hiện trong video này)
        candidates = [p for p in basket_pools.get(preferred_basket, []) if p not in used_sources_in_video]
        if not candidates:
            candidates = [p for p in basket_pools.get(preferred_basket, []) if p != last_src]
        if not candidates:
            # Fallback sang các mục khác nếu mục hiện tại hết clip
            all_unseen = [p for p in source_video_paths if p not in used_sources_in_video]
            candidates = all_unseen if all_unseen else ([p for p in source_video_paths if p != last_src] or source_video_paths)

        pick_src = candidates[0] if len(candidates) == 1 else random.choice(candidates[:max(1, min(4, len(candidates)))])
        src_dur = durations.get(pick_src, 3.6)

        # Mỗi clip vốn dài 3-4s -> lấy trọn clip từ 0.0s (tối đa 3.0s - 4.0s)
        clip_target_dur = min(src_dur, random.uniform(3.2, 3.9))
        if needed < 2.2 and planned_slices:
            # Nếu phần đuôi còn quá ngắn (< 2.2s) và clip trước còn dư thời lượng thì cộng nhẹ, hoặc lấy clip ngắn vừa khít
            slot_len = max(1.5, needed)
        else:
            slot_len = min(needed, max(3.0, clip_target_dur))

        if slot_len > src_dur:
            slot_len = src_dur

        st = 0.0
        if src_dur > slot_len + 0.8:
            st = round(random.uniform(0.0, max(0.0, src_dur - slot_len - 0.2)), 2)

        vr_obj = raw_map.get(pick_src)
        srt_hint = (getattr(vr_obj, "srt_transcript", "") or getattr(vr_obj, "title", "") or "")[:45]
        b_label = basket_label_map.get(preferred_basket, preferred_basket)

        planned_slices.append({
            "src": pick_src,
            "start": st,
            "duration": round(slot_len, 2),
            "tag": preferred_basket.lower(),
            "basket": preferred_basket,
            "desc": f"{b_label}: {srt_hint} ({slot_len:.1f}s)"
        })

        used_sources_in_video.add(pick_src)
        accumulated_dur += slot_len
        last_src = pick_src

        if len(planned_slices) > 35:
            break

    # Căn chỉnh tổng thời lượng khớp 100% với audio
    if planned_slices:
        total_planned = sum(p["duration"] for p in planned_slices)
        diff_time = target_duration - total_planned
        if abs(diff_time) > 0.05:
            last_item = planned_slices[-1]
            last_src_dur = durations.get(last_item["src"], last_item["duration"])
            new_last_dur = max(1.2, min(last_src_dur, last_item["duration"] + diff_time))
            last_item["duration"] = round(new_last_dur, 3)

    return planned_slices


def plan_random_shuffle_slices(
    source_video_paths: List[str],
    durations: Dict[str, float],
    target_duration: float,
    min_slice: float = 3.0,
    max_slice: float = 4.0
) -> List[Dict]:
    """
    GHÉP XÁO TRỘN TỪ 3 MỤC CLIP 3-4 GIÂY (HOOK -> TRẢI NGHIỆM -> CHI TIẾT):
    - Vẫn tuân thủ cấu trúc 3 phần (Mở đầu lấy từ Hook -> Thân lấy từ Trải nghiệm -> Cuối lấy từ Chi tiết)
      nhưng bốc ngẫu nhiên hoàn toàn giữa các clip 3-4s trong từng mục để đổi mã hash lách bản quyền.
    """
    return plan_contextual_slices(
        source_video_paths=source_video_paths,
        durations=durations,
        target_duration=target_duration,
        min_slice=3.0,
        max_slice=4.0,
        sentences_info=None
    )


def remix_videos_to_tiktok_format(
    source_video_paths: List[str],
    audio_path: str,
    target_duration: float,
    output_path: str,
    min_slice: Optional[float] = None,
    max_slice: Optional[float] = None,
    enable_flip: bool = False,
    script_text: str = "",
    remix_mode: str = "ai",
    hook_text: str = "",
    hook_style: str = "intro_3s",
    hook_color: str = "yellow",
    hook_duration: float = 0.1,
    enable_sub: bool = True,
    sub_style: str = "box_yellow",
    sentences_info: Optional[List[Dict[str, Any]]] = None
) -> Tuple[bool, str, int]:
    """
    THUẬT TOÁN GHÉP VIDEO HỖ TRỢ 2 CHẾ ĐỘ:
    - Mode 1 ('shuffle'): Trộn ngẫu nhiên, cắt lát tối thiểu 5s (5-8s) xáo trộn footage lách bản quyền TikTok.
    - Mode 2 ('ai'): Nhờ AI ghép thông minh (Hook 3s đầu, khớp câu kịch bản voiceover, lọc sạch cảnh rác).
    - Hỗ trợ in câu Hook giật tít CapCut / TikTok lên màn hình video.
    - Hỗ trợ in phụ đề tự động (Auto Subtitles CapCut) nhảy theo nhịp nói.
    """
    if min_slice is None:
        try:
            min_slice = float(get_dynamic_constant("MIN_SLICE_DURATION", 5.0))
        except Exception:
            min_slice = 5.0
    if max_slice is None:
        try:
            max_slice = float(get_dynamic_constant("MAX_SLICE_DURATION", 8.0))
        except Exception:
            max_slice = 8.0

    durations = {}
    for p in source_video_paths:
        try:
            d = get_duration(p)
            if d > 1.5:
                durations[p] = d
        except Exception:
            continue

    if not durations:
        return False, "Không đọc được video nguồn nào!", 0

    valid_sources = list(durations.keys())

    # Nếu chỉ chọn 1 video và video đó không có metadata -> giữ nguyên vẹn clip gốc
    from apps.videos.models import VideoRaw
    has_any_meta = False
    for p in valid_sources:
        base = os.path.basename(p)
        vr = VideoRaw.objects.filter(file__icontains=base).first()
        if vr and vr.scene_metadata:
            has_any_meta = True
            break

    if len(valid_sources) == 1 and not has_any_meta:
        return replace_audio_in_single_video(
            source_video_path=valid_sources[0],
            audio_path=audio_path,
            target_duration=target_duration,
            output_path=output_path,
            hook_text=hook_text,
            hook_style=hook_style,
            hook_color=hook_color,
            hook_duration=hook_duration,
            enable_sub=enable_sub,
            sub_style=sub_style,
            script_text=script_text,
            sentences_info=sentences_info
        )

    # LỰA CHỌN GIỮA 2 CHẾ ĐỘ (1: TRỘN NGẪU NHIÊN ÍT NHẤT 5S, 2: NHỜ AI)
    is_shuffle = str(remix_mode).strip().lower() in ["shuffle", "random", "tron", "tro_ngau_nhien"]
    if is_shuffle:
        shuffle_min = max(5.0, min_slice)
        shuffle_max = max(shuffle_min + 2.5, max_slice)
        planned_items = plan_random_shuffle_slices(
            source_video_paths=valid_sources,
            durations=durations,
            target_duration=target_duration,
            min_slice=shuffle_min,
            max_slice=shuffle_max
        )
    else:
        # Mode 2: Nhờ AI Ghép Thông Minh
        planned_items = plan_contextual_slices(
            source_video_paths=valid_sources,
            durations=durations,
            target_duration=target_duration,
            script_text=script_text,
            min_slice=min_slice,
            max_slice=max_slice,
            sentences_info=sentences_info
        )

    if not planned_items:
        return False, "Không thể lập kế hoạch phân đoạn video!", 0

    with tempfile.TemporaryDirectory() as td:
        slice_files = []
        vf = ["scale=1080:1920:force_original_aspect_ratio=increase", "crop=1080:1920", "setsar=1", "fps=30"]

        slog(f"📐 Kế hoạch cắt: {len(planned_items)} lát từ {len(valid_sources)} clip nguồn, tổng {sum(float(x['duration']) for x in planned_items):.1f}s")
        for idx, item in enumerate(planned_items):
            _t_slice = time.time()
            slice_vf = ["scale=1080:1920:force_original_aspect_ratio=increase", "crop=1080:1920", "setsar=1", "fps=30"]
            # ĐA DẠNG HÓA THỊ GIÁC: Ngẫu nhiên 40% cơ hội lật gương ngang (hflip)
            # Giúp góc máy trông hoàn toàn mới lạ và lách thuật toán kiểm duyệt trùng lặp
            if random.random() < 0.4:
                slice_vf.append("hflip")

            slice_out = os.path.join(td, f"seg_{idx:03d}.ts")
            cmd_slice = [
                get_ffmpeg_bin(), "-y",
                "-ss", str(item["start"]),
                "-i", item["src"],
                "-t", str(item["duration"]),
                "-vf", ",".join(slice_vf),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
                "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-an",
                slice_out
            ]
            try:
                subprocess.run(cmd_slice, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
                if os.path.exists(slice_out) and os.path.getsize(slice_out) > 0:
                    slice_files.append(slice_out)
                    slog(f"   ✂️ Lát {idx+1}/{len(planned_items)}: {item['duration']:.1f}s — {str(item.get('desc') or '')[:40]} ({time.time() - _t_slice:.1f}s)")
            except Exception as e_slice:
                print(f"⚠️ Lỗi cắt phân đoạn {idx}: {e_slice}")

        if not slice_files:
            return False, "Không tạo được phân đoạn video nào!", 0

        # Nối video theo đúng trình tự kịch bản (KHÔNG xáo trộn ngẫu nhiên)
        concat_txt = os.path.join(td, "concat.txt")
        with open(concat_txt, "w", encoding="utf-8") as f:
            for s in slice_files:
                f.write(f"file '{s}'\n")

        out_p = os.path.dirname(output_path)
        if out_p:
            os.makedirs(out_p, exist_ok=True)
        dur_str = f"{target_duration:.3f}"

        # Sinh filter vẽ câu Hook CapCut và Subtitles nếu có
        vf_merge = []
        if hook_text:
            hook_filter = build_hook_drawtext_filter(hook_text, td, hook_style, hook_color, hook_duration)
            if hook_filter:
                vf_merge.append(hook_filter)

        if enable_sub and script_text:
            ass_path = os.path.join(td, "subtitles.ass")
            if generate_ass_subtitles(script_text, target_duration, ass_path, style_mode=sub_style, sentences_info=sentences_info):
                vf_merge.append(f"subtitles='{ffmpeg_filter_path(ass_path)}'")

        # Merge video + new audio (thêm -movflags +faststart và -map_metadata -1 để load cực nhanh, loại bỏ metadata rác)
        if vf_merge:
            cmd_merge = [
                get_ffmpeg_bin(), "-y",
                "-f", "concat", "-safe", "0", "-i", concat_txt,
                "-i", audio_path,
                "-map", "0:v:0", "-map", "1:a:0",
                "-vf", ",".join(vf_merge),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k",
                "-movflags", "+faststart",
                "-map_metadata", "-1",
                "-t", dur_str,
                "-shortest",
                output_path
            ]
        else:
            cmd_merge = [
                get_ffmpeg_bin(), "-y",
                "-f", "concat", "-safe", "0", "-i", concat_txt,
                "-i", audio_path,
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy",
                "-c:a", "aac", "-b:a", "128k",
                "-movflags", "+faststart",
                "-map_metadata", "-1",
                "-t", dur_str,
                "-shortest",
                output_path
            ]
        try:
            slog(f"🎞️ Ghép {len(slice_files)} lát + lồng giọng + render video cuối...")
            run_ffmpeg_logged(cmd_merge, "Render cuối", total_sec=float(target_duration))
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                slog("   ✅ Render cuối xong")
                return True, f"Cắt trộn thành công {len(slice_files)} phân đoạn", len(slice_files)
        except Exception:
            # Fallback encode tối ưu chất lượng cao
            cmd_fallback = [
                get_ffmpeg_bin(), "-y",
                "-f", "concat", "-safe", "0", "-i", concat_txt,
                "-i", audio_path,
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "25",
                "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k",
                "-movflags", "+faststart",
                "-map_metadata", "-1",
                "-t", dur_str,
                "-shortest",
                output_path
            ]
            subprocess.run(cmd_fallback, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                return True, f"Cắt trộn thành công (Fallback Nén Tối Ưu) {len(slice_files)} phân đoạn", len(slice_files)

    return False, "Lỗi render video", 0


def execute_sleep_flow(
    flow_obj,
    api_key: str,
    output_dir: str,
    inputs_dir: str,
    selected_video_ids: Optional[List[str]] = None
) -> None:
    """
    THỰC THI AUTO FLOW: AI TỰ ĐỘNG LÀM VIDEO HÀNG LOẠT TỪ KHO THEO TỪNG SHOP:
    1. Bóc tách danh sách từ khóa/chủ đề từ keywords_list (mỗi dòng 1 từ khóa).
    2. Nếu có yêu cầu cào thêm (crawl_count > 0 & competitors_list): Quét cào bổ sung vào kho.
    3. Gom toàn bộ video nguyên liệu từ kho VideoRaw của Shop hiện tại.
    4. Sản xuất hàng loạt N video (video_count) theo độ dài chỉ định (duration_per_video).
    5. Mỗi video lấy 1 từ khóa trong list để Gemini viết kịch bản voiceover & hook banner theo đúng Shop.
    6. Bốc ngẫu nhiên K clip nguồn trong kho để cắt lát xào trộn, đè giọng đọc AI Edge-TTS, gắn sub vàng karaoke, xuất xưởng kèm Full Caption SEO.
    """
    import re
    from apps.videos.models import VideoFlow, VideoRendered, VideoScript, VideoRaw
    from apps.videos.content_engine import (
        get_all_preset_topics,
        generate_full_script_with_hook,
        generate_unlimited_content_ideas
    )

    profile = flow_obj.profile or get_active_profile()
    b_name = profile.name if profile else get_dynamic_constant("BRAND_NAME", BRAND_NAME)

    flow_obj.status = VideoFlow.FlowStatus.RENDERING
    if flow_obj.created_videos_count > 0:
        flow_obj.log += f"\n🔄 TIẾP TỤC SẢN XUẤT: Kích hoạt chạy bù {flow_obj.video_count - flow_obj.created_videos_count} video còn lại (từ video #{flow_obj.created_videos_count + 1} đến #{flow_obj.video_count})...\n"
    else:
        flow_obj.log = f"🚀 KHỞI ĐỘNG CỖ MÁY AI TỰ LÀM VIDEO CHO SHOP: {b_name}\n"
        flow_obj.log += f"• Mục tiêu: {flow_obj.video_count} video ({flow_obj.duration_per_video}s)\n"
        flow_obj.log += f"• Tỉ lệ trộn: {flow_obj.sources_per_video} clip nguồn / 1 video thành phẩm\n"
    flow_obj.save()

    crawled = []

    # 1. Bóc tách List từ khóa / chủ đề (mỗi dòng 1 từ khóa)
    raw_kw = (flow_obj.keywords_list or "").strip()
    keywords = [k.strip() for k in re.split(r'[\r\n]+', raw_kw) if k.strip()]

    # TỰ ĐỘNG GEN CHỦ ĐỀ NẾU TRỐNG HOẶC KHÔNG ĐỦ SỐ LƯỢNG (CHỈ KHI CHẠY LẦN ĐẦU):
    if not keywords and flow_obj.created_videos_count == 0:
        flow_obj.log += f"🤖 Bạn không nhập từ khóa: Kích hoạt chế độ AI Gemini tự động sáng tạo {flow_obj.video_count} chủ đề mới lạ cho {b_name}...\n"
        flow_obj.save()
        try:
            ai_ideas = generate_unlimited_content_ideas(
                api_key=api_key,
                count=flow_obj.video_count,
                profile=profile
            )
            if ai_ideas:
                keywords = ai_ideas
                flow_obj.log += f"✅ AI đã tự nghĩ thành công {len(keywords)} chủ đề độc lạ cho từng video!\n"
                flow_obj.save()
        except Exception as ex:
            flow_obj.log += f"⚠️ AI sinh chủ đề gặp lỗi: {str(ex)}. Chuyển sang bốc ngẫu nhiên từ kho Trụ Cột Thực Chiến của Shop...\n"
            flow_obj.save()
            preset_topics = get_all_preset_topics(profile)
            if preset_topics:
                keywords = random.sample(preset_topics, min(flow_obj.video_count, len(preset_topics)))
    elif len(keywords) < flow_obj.video_count:
        # Nếu nhập thiếu so với số lượng video yêu cầu -> Bổ sung thêm cho đủ
        needed = flow_obj.video_count - len(keywords)
        flow_obj.log += f"💡 Bạn nhập {len(keywords)} từ khóa cho {flow_obj.video_count} video. AI sẽ tự động sinh thêm {needed} chủ đề để các video không trùng nhau...\n"
        flow_obj.save()
        try:
            more_ideas = generate_unlimited_content_ideas(
                api_key=api_key,
                count=needed,
                profile=profile
            )
            if more_ideas:
                keywords.extend(more_ideas)
        except Exception:
            preset_topics = get_all_preset_topics(profile)
            if preset_topics:
                candidates = [t for t in preset_topics if t not in keywords]
                if candidates:
                    keywords.extend(random.sample(candidates, min(needed, len(candidates))))

    # 2. Cào bổ sung nếu có yêu cầu đối thủ và crawl_count > 0 (chỉ khi chạy lần đầu)
    raw_comp = (flow_obj.competitors_list or "").strip()
    competitors = [c.strip() for c in re.split(r'[\r\n,;]+', raw_comp) if c.strip()]

    if competitors and flow_obj.crawl_count > 0 and flow_obj.created_videos_count == 0:
        flow_obj.status = VideoFlow.FlowStatus.CRAWLING
        per_comp_count = max(2, flow_obj.crawl_count // len(competitors)) if len(competitors) > 1 else flow_obj.crawl_count
        flow_obj.log += f"🎯 Cào bổ sung từ {len(competitors)} kênh đối thủ: {', '.join(competitors[:3])}...\n"
        flow_obj.save()

        for comp in competitors:
            try:
                comp_crawled = crawl_competitor_channel(comp, per_comp_count, inputs_dir)
                crawled.extend(comp_crawled)
                for cf in comp_crawled:
                    if os.path.exists(cf):
                        try:
                            rel_p = os.path.relpath(cf, settings.BASE_DIR / "media")
                            dur = get_duration(cf)
                            match_vid = re.search(r'tiktok_(\d+)', cf)
                            s_url = f"https://www.tiktok.com/@tiktok/video/{match_vid.group(1)}" if match_vid else comp
                            v_obj, _ = VideoRaw.objects.get_or_create(
                                file=rel_p,
                                defaults={
                                    "profile": profile,
                                    "title": f"Cào [{comp.split('/')[-1] if '/' in comp else comp}] - {os.path.basename(cf)[:18]}",
                                    "duration": dur,
                                    "source_url": s_url
                                }
                            )
                            from apps.videos.scene_inspector import split_video_into_3_baskets
                            split_clips = split_video_into_3_baskets(v_obj, max_clip_dur=3.8, delete_original=True, max_clips_per_video=3)
                            for sc in split_clips:
                                if sc.file and os.path.exists(sc.file.path):
                                    crawled.append(sc.file.path)
                        except Exception:
                            pass
            except Exception as e:
                flow_obj.log += f"⚠️ Lỗi cào đối thủ '{comp}': {str(e)}\n"
                flow_obj.save()

    # 3. Gom footage từ Kho nguyên liệu VideoRaw của Shop hiện tại
    if selected_video_ids:
        raw_qs = VideoRaw.objects.filter(id__in=selected_video_ids, is_active=True)
    elif profile:
        raw_qs = VideoRaw.objects.filter(profile=profile, is_active=True)
        if not raw_qs.exists():
            # Nếu kho riêng chưa có, fallback dùng kho chung
            raw_qs = VideoRaw.objects.filter(is_active=True)
    else:
        raw_qs = VideoRaw.objects.filter(is_active=True)

    footage_paths = [v.file.path for v in raw_qs if v.file and os.path.exists(v.file.path)]
    all_footage = list(set(crawled + footage_paths))

    if not all_footage:
        flow_obj.status = VideoFlow.FlowStatus.FAILED
        flow_obj.log += "❌ Lỗi: Kho video trống! Vui lòng tải clip lên Kho Video trước khi chạy.\n"
        flow_obj.save()
        return

    remix_mode = getattr(flow_obj, "remix_mode", "ai") or "ai"
    is_shuffle = str(remix_mode).strip().lower() in ["shuffle", "random", "tron", "tro_ngau_nhien"]
    mode_name = "🎲 Trộn Ngẫu Nhiên" if is_shuffle else "🌟 AI Ghép Thông Minh (Khớp Kịch Bản & Hook)"

    # Đọc đầy đủ các cấu hình Mode chọn như làm thủ công:
    avoid_text = getattr(flow_obj, "avoid_text", True)
    enable_hook = getattr(flow_obj, "enable_hook", False)
    hook_style = getattr(flow_obj, "hook_style", "intro_3s") or "intro_3s"
    hook_color = getattr(flow_obj, "hook_color", "yellow") or "yellow"
    hook_duration = float(getattr(flow_obj, "hook_duration", 0.1) or 0.1)
    enable_sub = getattr(flow_obj, "enable_sub", True)
    sub_style = getattr(flow_obj, "sub_style", "karaoke_yellow") or "karaoke_yellow"
    voice_speed = float(getattr(flow_obj, "voice_speed", 1.15) or 1.15)
    slice_pacing = str(getattr(flow_obj, "slice_pacing", "dynamic") or "dynamic").lower().strip()
    sources_k = max(2, getattr(flow_obj, "sources_per_video", 3) or 3)

    min_slice = 4.0
    max_slice = 7.0
    if slice_pacing == "fast":
        min_slice = 3.0
        max_slice = 4.8
    elif slice_pacing in ["slow", "calm"]:
        min_slice = 6.0
        max_slice = 9.5

    # Lọc tránh clip có chữ / watermark nếu bật AI Scan
    if avoid_text:
        clean_footage = []
        for fp in all_footage:
            vr = VideoRaw.objects.filter(file__icontains=os.path.basename(fp)).first()
            if vr and getattr(vr, "has_text", False):
                continue
            clean_footage.append(fp)
        if len(clean_footage) >= sources_k:
            all_footage = clean_footage

    flow_obj.log += f"📦 Đã sẵn sàng {len(all_footage)} clip nguyên liệu trong kho. Chế độ: {mode_name}.\n"
    flow_obj.log += f"⚙️ Cấu hình: Hook Banner ({'Bật' if enable_hook else 'Tắt'}) • Sub Karaoke ({'Bật' if enable_sub else 'Tắt'}) • AI Scan Tránh Chữ ({'Bật' if avoid_text else 'Tắt'}) • Tốc độ: {voice_speed}x\n"
    flow_obj.log += f"🎬 Bắt đầu sản xuất {flow_obj.video_count} video thành phẩm...\n"

    def _flow_log_sink(line, _f=flow_obj):
        from django.utils import timezone as _tz
        _f.log += line + "\n"
        _f.updated_at = _tz.now()
        _f.save(update_fields=["log", "updated_at"])
    set_logger(StepLogger(_flow_log_sink))
    flow_obj.status = VideoFlow.FlowStatus.RENDERING
    flow_obj.save()

    # 4. Sản xuất từng video
    target_sec = flow_obj.duration_per_video or DEFAULT_FLOW_DURATION
    sources_k = max(2, flow_obj.sources_per_video or 3)
    output_dir, today_str = get_daily_output_dir(profile)
    audio_dir, audio_today = get_daily_audio_dir(profile)

    flow_prefix = str(flow_obj.id)[:6]
    preset_topics = get_all_preset_topics(profile)

    # 🤖 CHỐNG TRÙNG LẶP NỘI DUNG TUYỆT ĐỐI (ANTI-DUPLICATE CONTENT ENGINE):
    # Nếu người dùng để trống danh sách từ khóa, AI Gemini sẽ tự động nghiên cứu kho và sáng tạo
    # N chủ đề độc lạ HOÀN TOÀN MỚI, loại trừ 100% các chủ đề đã từng sản xuất trong database!
    from apps.videos.content_engine import generate_unlimited_content_ideas, get_existing_topics_for_profile
    if not keywords or len(keywords) == 0:
        try:
            flow_obj.log += f"🤖 Đang kích hoạt AI Gemini sáng tạo {flow_obj.video_count} chủ đề mới lạ (chống trùng lặp kho cũ)...\n"
            flow_obj.save()
            existing_cooked = get_existing_topics_for_profile(profile, limit=60)
            ai_topics = generate_unlimited_content_ideas(
                api_key=api_key,
                count=flow_obj.video_count,
                profile=profile,
                exclude_topics=existing_cooked
            )
            if ai_topics and len(ai_topics) > 0:
                keywords = ai_topics
                flow_obj.log += f"✅ AI đã sáng tạo xong {len(ai_topics)} chủ đề độc nhất không trùng lặp!\n"
                flow_obj.save()
        except Exception as e:
            flow_obj.log += f"⚠️ AI gen chủ đề tự động gặp lỗi ({e}), chuyển sang fallback mẫu shop.\n"
            flow_obj.save()

    # Strict Anti-Reuse Diversity Engine:
    # 1. Tải bản đồ usage_count toàn cục trong DB để ưu tiên tuyệt đối clip chưa từng lên sóng
    db_usage_map: Dict[str, int] = {}
    for vr in VideoRaw.objects.filter(is_active=True):
        if vr.file:
            db_usage_map[os.path.basename(vr.file.name)] = int(vr.usage_count or 0)

    # 2. Theo dõi tần suất clip sử dụng trong phiên chạy hiện tại
    footage_usage_in_flow: Dict[str, int] = {p: 0 for p in all_footage}
    last_mix_sources: Set[str] = set()

    target_count = flow_obj.video_count
    max_flow_attempts = target_count + 5  # Cho phép chạy bù tối đa 5 lượt nếu có video bị lỗi mạng gián đoạn
    total_runs = flow_obj.created_videos_count

    while flow_obj.created_videos_count < target_count and total_runs < max_flow_attempts:
        total_runs += 1
        current_video_num = flow_obj.created_videos_count + 1
        _t_video = time.time()
        slog(f"━━━━━ VIDEO #{current_video_num}/{target_count} (Lượt {total_runs}) ━━━━━")
        try:
            # Thuật toán phân bổ công bằng & Chống trùng lặp nghiêm ngặt (Strict Anti-Reuse):
            # Điểm phạt = (flow_usage * 100) + (db_usage * 25) + (500 nếu vừa xuất hiện ở video trước)
            def compute_diversity_penalty(p: str):
                base = os.path.basename(p)
                db_c = db_usage_map.get(base, 0)
                fl_c = footage_usage_in_flow.get(p, 0)
                adj_penalty = 500 if p in last_mix_sources else 0
                return (adj_penalty + (fl_c * 100) + (db_c * 25), random.random())

            sorted_footage = sorted(all_footage, key=compute_diversity_penalty)
            # Mỗi clip trong kho dài 3-4s -> cần lấy khoảng 10-14 clip từ 3 mục (Hook, Trải nghiệm, Chi tiết) cho 1 video 30-45s
            clips_needed_for_flow = max(8, min(18, int(round(target_sec / 3.2)) + 2))
            if len(sorted_footage) >= clips_needed_for_flow:
                mix_sources = sorted_footage[:clips_needed_for_flow]
            else:
                mix_sources = sorted_footage
            random.shuffle(mix_sources)
            last_mix_sources = set(mix_sources)
            slog(f"📦 Chọn {len(mix_sources)} clip nguyên liệu (ưu tiên clip ít dùng) từ kho {len(all_footage)} clip")

            for p in mix_sources:
                footage_usage_in_flow[p] = footage_usage_in_flow.get(p, 0) + 1
                base = os.path.basename(p)
                db_usage_map[base] = db_usage_map.get(base, 0) + 1

            # Lấy chủ đề từ list từ khóa người dùng nhập (hoặc fallback từ trụ cột nội dung shop)
            if keywords and len(keywords) > 0:
                cur_kw = keywords[(total_runs - 1) % len(keywords)]
                topic = cur_kw
            elif preset_topics and len(preset_topics) > 0:
                topic = preset_topics[(total_runs - 1) % len(preset_topics)]
            else:
                topic = f"Sản phẩm chất lượng cao {b_name} siêu ưu đãi"

            slog(f"💡 Chủ đề: {topic}")
            # AI Gemini viết kịch bản voiceover & hook title theo đúng Profile Shop
            try:
                hook_title, script_text, word_count = timed_step("AI viết kịch bản & hook", generate_full_script_with_hook,
                    api_key=api_key,
                    topic=topic,
                    target_seconds=target_sec,
                    profile=profile
                )
            except Exception as e:
                # Fallback kịch bản nếu AI timeout
                hook_title = topic[:30].upper()
                script_text = f"Bà con nuôi thủy sản hay làm mô hình lưu ý nhé: {topic} thì chọn dòng bạt PVC 5 zem của {b_name} là chuẩn bài nhất. Bạt dẻo dai nguyên sinh, hàn nhiệt chống rò rỉ tuyệt đối, xài nắng mưa 4-5 năm vô tư. Bà con nhấp ngay giỏ hàng góc trái màn hình nhận giá xưởng tốt nhất nha!"
                word_count = len(script_text.split())

            script_obj = VideoScript.objects.create(
                profile=profile,
                topic=topic,
                target_duration=target_sec,
                target_words=word_count,
                content=script_text,
                model_used="ai-auto-flow"
            )

            # Tạo giọng đọc AI Edge-TTS kèm mốc thời gian từng câu
            audio_name = f"flow_{flow_prefix}_{current_video_num}_{int(time.time())}.mp3"
            audio_path = os.path.join(audio_dir, audio_name)
            audio_path, sentences_info, audio_dur, script_text = fit_tts_to_target(
                script_text, flow_obj.voice, audio_path, voice_speed, target_sec,
                profile=profile, topic=topic
            )
            if script_text != script_obj.content:
                script_obj.content = script_text
                script_obj.target_words = len(script_text.split())
                script_obj.save(update_fields=["content", "target_words", "updated_at"])

            # Cắt trộn K video nguồn thành video 9:16 Full HD
            out_name = f"remix_flow_{flow_prefix}_{current_video_num}_{int(time.time())}.mp4"
            out_path = os.path.join(output_dir, out_name)

            ok, msg, slices_cnt = timed_step("Cắt ghép + lồng giọng + phụ đề (render video)", remix_videos_to_tiktok_format,
                source_video_paths=mix_sources,
                audio_path=audio_path,
                target_duration=audio_dur,
                output_path=out_path,
                min_slice=min_slice,
                max_slice=max_slice,
                script_text=script_text,
                remix_mode=remix_mode,
                hook_text=hook_title if enable_hook else "",
                hook_style=hook_style,
                hook_color=hook_color,
                hook_duration=hook_duration,
                enable_sub=enable_sub,
                sub_style=sub_style,
                sentences_info=sentences_info
            )

            if ok:
                from apps.videos.content_engine import generate_quad_captions
                cap_tt, cap_sp, cap_fb, cap_yt = timed_step("AI viết caption cho 4 kênh", generate_quad_captions,
                    topic,
                    hook_title=hook_title,
                    profile=profile,
                    script_text=script_text,
                    api_key=api_key
                )
                tags = profile.default_hashtags if profile else DEFAULT_HASHTAGS
                _rendered_obj = VideoRendered.objects.create(
                    profile=profile,
                    title=f"[{b_name}] {hook_title or topic[:40]} ({audio_dur:.1f}s)",
                    script=script_obj,
                    file=f"{today_str}/{out_name}",
                    audio_file=f"{audio_today}/{audio_name}",
                    duration=audio_dur,
                    slices_count=slices_cnt,
                    voice_used=flow_obj.voice,
                    caption=cap_fb,
                    caption_ecommerce=cap_tt,
                    caption_social=cap_fb,
                    caption_tiktok=cap_tt,
                    caption_shopee=cap_sp,
                    caption_facebook=cap_fb,
                    caption_youtube=cap_yt,
                    hashtags=tags
                )
                try:
                    from apps.videos.cover import maybe_generate_cover
                    timed_step("Tạo ảnh bìa (chọn khung hình đẹp nhất)", maybe_generate_cover, _rendered_obj,
                               enabled=bool(getattr(flow_obj, "enable_cover", True)),
                               hook_text=hook_title or topic[:60], profile=profile)
                except Exception as _e_cover:
                    print(f"⚠️ Bỏ qua ảnh bìa: {_e_cover}")
                flow_obj.created_videos_count += 1
                slog(f"⏱️ Video #{current_video_num} hoàn tất trong {time.time() - _t_video:.0f}s")
                flow_obj.log += f"✅ Đã làm xong Video #{current_video_num}/{flow_obj.video_count}: {hook_title or topic[:30]} ({audio_dur:.1f}s, trộn từ {len(mix_sources)} clip, {slices_cnt} lát cắt)\n"
                flow_obj.save()

                # Cập nhật usage_count vào DB cho các clip vừa dùng
                try:
                    from django.utils import timezone
                    from django.db.models import F
                    base_names = [os.path.basename(p) for p in mix_sources]
                    for bn in base_names:
                        VideoRaw.objects.filter(file__icontains=bn).update(
                            usage_count=F("usage_count") + 1,
                            last_used_at=timezone.now()
                        )
                except Exception:
                    pass

                # Khoảng nghỉ 3.0s giữa 2 video để giải phóng tài nguyên mạng & Edge-TTS WebSocket
                time.sleep(3.0)
        except VoiceEngineUnavailable as e:
            # Lỗi cấu hình (thiếu VieNeu): thử lại mỗi lượt vẫn lỗi y hệt, nên dừng flow luôn
            flow_obj.log += f"❌ Dừng flow: {str(e)}\n"
            flow_obj.status = VideoFlow.FlowStatus.FAILED
            flow_obj.save()
            return
        except Exception as e:
            flow_obj.log += f"❌ Lỗi khi làm video #{current_video_num}: {str(e)}\n"
            flow_obj.save()
            time.sleep(3.0)  # Nghỉ 3 giây trước khi bù lượt tiếp theo

    flow_obj.status = VideoFlow.FlowStatus.COMPLETED
    flow_obj.log += f"🎉 HOÀN THÀNH TOÀN BỘ! Đã xuất xưởng {flow_obj.created_videos_count}/{flow_obj.video_count} video thành phẩm chuẩn TikTok Shop.\n"
    flow_obj.save()


def search_tiktok_urls_via_engine(query_or_kw: str, count: int = 15) -> List[str]:
    """
    Tìm kiếm và bóc tách link video TikTok thật bằng Search Engine (DuckDuckGo Chrome Impersonate),
    vượt 100% WAF bot detection của TikTok web.
    """
    import urllib.parse
    import re
    from curl_cffi import requests as c_requests

    clean_kw = query_or_kw.strip().replace("https://www.tiktok.com/", "").replace("@", "")
    search_queries = [
        f'site:tiktok.com "{clean_kw}"',
        f'site:tiktok.com {clean_kw}',
    ]

    urls = []
    seen = set()

    for sq in search_queries:
        if len(urls) >= count:
            break
        try:
            search_url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(sq)}"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
            }
            res = c_requests.get(search_url, headers=headers, impersonate="chrome124", timeout=12)
            if res.status_code == 200:
                encoded_links = re.findall(r"uddg=([^&\"]+)", res.text)
                for l in encoded_links:
                    u = urllib.parse.unquote(l).split("?")[0].strip()
                    if "tiktok.com" in u and "/video/" in u and u not in seen:
                        seen.add(u)
                        urls.append(u)
                        if len(urls) >= count:
                            break
        except Exception as e:
            print(f"[search_tiktok_urls_via_engine] Lỗi truy vấn DDG cho '{sq}': {e}")

    return urls


def scrape_tiktok_playwright(query_or_url: str, count: int = 12) -> List[str]:
    """
    Sử dụng Playwright bóc tách danh sách video từ TikTok:
    - Hỗ trợ link rút gọn di động: vt.tiktok.com hoặc vm.tiktok.com
    - Hỗ trợ link profile đối thủ (@username hoặc https://www.tiktok.com/@username)
    - Tự động vượt WAF challenge (dd9808.js) và gỡ bỏ modal captcha/backdrop
    - Vòng lặp Infinite Scroll cuộn trang vô tận cho tới khi đạt chỉ tiêu count hoặc vét sạch đáy kênh.
    - Fallback đa tầng chống chặn: Nếu kênh bật audience control / private, tự động tìm kiếm video của user qua search engine.
    """
    from playwright.sync_api import sync_playwright
    import urllib.parse
    import requests

    raw_input = query_or_url.strip()
    if not raw_input:
        return []

    # 1. Tự động giải mã link rút gọn: vt.tiktok.com / vm.tiktok.com
    if "vt.tiktok.com" in raw_input or "vm.tiktok.com" in raw_input:
        try:
            r = requests.get(
                raw_input,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
                allow_redirects=True,
                timeout=8
            )
            if r.url and "tiktok.com" in r.url:
                raw_input = r.url
        except Exception:
            pass

    # 2. Xác định URL mục tiêu và chế độ quét
    is_profile = False
    username_clean = ""
    if "/@" in raw_input:
        m = re.search(r'/@([^/?#]+)', raw_input)
        username_clean = m.group(1) if m else raw_input.replace("https://www.tiktok.com/", "").replace("@", "")
        target_url = f"https://www.tiktok.com/@{username_clean}"
        is_profile = True
    elif raw_input.startswith("@"):
        username_clean = raw_input.lstrip("@").strip()
        target_url = f"https://www.tiktok.com/@{username_clean}"
        is_profile = True
    elif "/search" in raw_input and "q=" in raw_input:
        parsed = urllib.parse.urlparse(raw_input)
        qs = urllib.parse.parse_qs(parsed.query)
        kw = qs.get("q", [""])[0]
        target_url = f"https://www.tiktok.com/search?q={urllib.parse.quote(kw)}"
    elif raw_input.startswith("http"):
        target_url = raw_input
    else:
        target_url = f"https://www.tiktok.com/search?q={urllib.parse.quote(raw_input)}"

    video_ids = []
    seen = set()

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                    '--no-first-run',
                    '--no-zygote'
                ]
            )
            context = browser.new_context(
                viewport={'width': 1366, 'height': 768},
                locale='vi-VN'
            )
            page = context.new_page()

            # Mở URL mục tiêu với commit để đợi WAF challenge
            page.goto(target_url, wait_until='commit', timeout=25000)
            # Chờ 4s để DOM khởi tạo và tải danh sách video ban đầu
            page.wait_for_timeout(4000)

            # Gỡ bỏ các dialog / modal / backdrop che khuất nếu có
            try:
                page.evaluate('''() => {
                    document.querySelectorAll('[role="dialog"], div[class*="Modal"], div[class*="mask"], div[class*="Mask"]').forEach(el => el.remove());
                }''')
                page.wait_for_timeout(300)
            except Exception:
                pass

            # Vòng lặp Cuộn Trang Vô Tận (Infinite Scroll Loop) - Không giới hạn, hỗ trợ tới 1000+ video
            max_scrolls = min(2000, max(25, int(count * 1.5)))
            no_new_streak = 0

            for _ in range(max_scrolls):
                # 1. Trích xuất video từ DOM
                try:
                    found_hrefs = page.evaluate('''() => {
                        const feed = document.querySelector('#user-post-item-list') || document;
                        const anchors = Array.from(feed.querySelectorAll('a[href*="/video/"]'));
                        return anchors.map(a => a.href);
                    }''')
                    for h in found_hrefs:
                        m = re.search(r'/video/(\d+)', h)
                        if m:
                            vid = m.group(1)
                            if vid not in seen:
                                seen.add(vid)
                                video_ids.append(vid)
                except Exception:
                    pass

                # Quét thêm bằng regex từ page content
                html = page.content()
                for vid in re.findall(r'/video/(\d+)', html):
                    if vid not in seen:
                        seen.add(vid)
                        video_ids.append(vid)

                # Nếu đã thu thập đủ chỉ tiêu -> dừng ngay
                if len(video_ids) >= count:
                    break

                prev_count = len(video_ids)

                # 2. Cuộn chuột xuống đáy trang
                page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
                page.wait_for_timeout(1800)

                # Kiểm tra xem lần cuộn này có thêm video mới không
                if len(video_ids) == prev_count:
                    no_new_streak += 1
                    if no_new_streak >= 3:
                        # Đã cuộn 3 lần liên tiếp không có video mới -> Đã vét sạch đáy kênh!
                        break
                else:
                    no_new_streak = 0

            browser.close()
    except Exception as e:
        print("Lỗi Playwright scrape:", e)

    # Fallback: Nếu không ra video nào (ví dụ kênh bật Audience Control yêu cầu login)
    if not video_ids and is_profile and username_clean:
        try:
            from curl_cffi import requests as c_requests
            ddg_query = f'site:tiktok.com/@{username_clean}/video/'
            ddg_url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(ddg_query)}"
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            res = c_requests.get(ddg_url, headers=headers, impersonate='chrome124', timeout=10)
            if res.status_code == 200:
                encoded_links = re.findall(r"uddg=([^&\"]+)", res.text)
                for l in encoded_links:
                    dec = urllib.parse.unquote(l)
                    m = re.search(r'/video/(\d+)', dec)
                    if m and m.group(1) not in seen:
                        seen.add(m.group(1))
                        video_ids.append(m.group(1))
        except Exception:
            pass

    return [f"https://www.tiktok.com/@tiktok/video/{vid}" for vid in video_ids]



def crawl_competitor_channel(channel_input: str, count: int, output_folder: str, engine: str = "browserskill", min_score: float = 45.0) -> List[str]:
    """
    Cào video từ kênh đối thủ:
    - Ưu tiên sử dụng BrowserSkill (trình duyệt thật Chrome) kèm bộ lọc tương đồng VideoRelevanceScorer.
    - Fallback Playwright nếu BrowserSkill chưa sẵn sàng.
    - Tự động bỏ qua các video đã có trong kho VideoRaw (chống trùng lặp).
    - CRAWL BÙ: Nếu video bị trùng hoặc tải lỗi, tự động duyệt tiếp các clip phía sau cho đến khi TẢI ĐỦ chỉ tiêu count mới dừng.
    """
    from apps.videos.models import VideoRaw
    os.makedirs(output_folder, exist_ok=True)
    video_urls = []

    # 1. Ưu tiên BrowserSkill Scout (Chrome thật + Lọc tương đồng)
    try:
        from apps.videos.browserskill_crawler import BrowserSkillScout
        scout = BrowserSkillScout()
        if scout.is_available() and engine in ["browserskill", "auto"]:
            candidates = scout.scout_tiktok(
                query_or_channel=channel_input,
                target_count=max(count * 3, 15),
                min_score=min_score
            )
            video_urls = [c["url"] for c in candidates if c.get("url")]
    except Exception as e:
        print("[crawl_competitor_channel] BrowserSkill fallback:", e)

    # 2. Fallback sang Playwright nếu BrowserSkill chưa lấy được
    if not video_urls:
        video_urls = scrape_tiktok_playwright(channel_input, count=max(count * 4, 25))
    
    downloaded = []

    for u in video_urls:
        if len(downloaded) >= count:
            break

        # Kiểm tra trùng lặp với kho dữ liệu
        m = re.search(r'/video/(\d+)', u)
        vid_id = m.group(1) if m else ""
        if vid_id and VideoRaw.objects.filter(source_url__icontains=vid_id).exists():
            continue  # ĐÃ CÓ TRONG KHO -> BỎ QUA VÀ QUÉT TIẾP ĐỂ BÙ!

        try:
            saved = download_tiktok_no_watermark(u, output_folder, remove_outro=True)
            if saved and os.path.exists(saved) and os.path.getsize(saved) > 10000:
                downloaded.append(saved)
        except Exception:
            continue  # Tải lỗi -> tiếp tục duyệt clip sau để bù!

    return downloaded



# ==========================================
# BACKGROUND JOB QUEUE SYSTEM (THREAD POOL)
# ==========================================
from concurrent.futures import ThreadPoolExecutor
import uuid

job_executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="bebat_job_worker")



def _job_logged(fn):
    """Gắn nhật ký chi tiết vào VideoJob.log: mỗi dòng ghi thẳng DB để màn hình Nhiệm vụ thấy ngay khi đang chạy."""
    import functools

    @functools.wraps(fn)
    def wrapper(job_id, *args, **kwargs):
        from django.db.models import F, Value
        from django.db.models.functions import Concat
        from apps.videos.models import VideoJob

        def sink(line):
            from django.utils import timezone as _tz
            VideoJob.objects.filter(id=job_id).update(log=Concat(F("log"), Value(line + "\n")), progress_message=line.strip()[:240], updated_at=_tz.now())

        set_logger(StepLogger(sink))
        _t0 = time.time()
        slog("🚀 Bắt đầu xử lý công việc")
        try:
            return fn(job_id, *args, **kwargs)
        except Exception as _e:
            slog(f"❌ Công việc dừng vì lỗi sau {time.time() - _t0:.0f}s: {str(_e)[:200]}")
            raise
        finally:
            slog(f"🏁 Kết thúc công việc ({time.time() - _t0:.0f}s)")
            clear_logger()
    return wrapper


@_job_logged
def execute_remix_job(job_id: str):
    """Worker thực thi remix video trong background queue."""
    from apps.videos.models import VideoJob, VideoRaw, VideoScript, VideoRendered
    from django.db import connection

    connection.close()

    try:
        job = VideoJob.objects.get(id=job_id)
    except VideoJob.DoesNotExist:
        return

    try:
        job.status = VideoJob.Status.PROCESSING
        job.progress = 10
        job.progress_message = "Khởi tạo công việc cắt ghép video..."
        job.save(update_fields=["status", "progress", "progress_message", "updated_at"])

        topic = job.params.get("topic", "")
        custom_script = (job.params.get("custom_script") or job.params.get("script") or "").strip()
        custom_audio = (job.params.get("custom_audio") or "").strip()
        speed_param = job.params.get("speed", None)
        try:
            speed = float(speed_param) if speed_param is not None else None
        except (ValueError, TypeError):
            speed = None

        target_seconds = int(job.params.get("target_seconds", 40))
        voice = job.params.get("voice", "vi-VN-NamMinhNeural")
        video_ids = job.params.get("video_ids", [])
        api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")

        from apps.core.models import get_active_profile, BrandProfile
        from apps.videos.content_engine import generate_ai_topic_for_script, generate_ai_hook_for_script

        prof_id = job.params.get("profile_id")
        active_prof = None
        if prof_id:
            active_prof = BrandProfile.objects.filter(id=prof_id).first()
        if not active_prof and hasattr(job, "profile") and job.profile:
            active_prof = job.profile
        if not active_prof:
            active_prof = get_active_profile()

        # 1. Kịch bản (Dùng kịch bản do bạn đưa hoặc AI tự sinh)
        if custom_script:
            job.progress = 25
            job.progress_message = "Sử dụng kịch bản lời đọc do bạn cung cấp..."
            job.save(update_fields=["progress", "progress_message", "updated_at"])
            script_text = custom_script
        else:
            job.progress = 25
            job.progress_message = f"AI đang sáng tác kịch bản theo hồ sơ {active_prof.name} ({active_prof.niche})..."
            job.save(update_fields=["progress", "progress_message", "updated_at"])

            script_text = timed_step("AI viết kịch bản", generate_gemini_script_with_brand,
                api_key=api_key,
                topic=topic,
                target_seconds=target_seconds,
                profile=active_prof
            )

        # Xác định Topic: Nếu không có topic, AI tự động tóm tắt thành topic chuẩn ĐA NGÀNH HÀNG
        final_topic = topic.strip() if topic and topic.strip() else ""
        if not final_topic and script_text:
            final_topic = timed_step("AI tóm tắt chủ đề", generate_ai_topic_for_script,script_text, profile=active_prof)

        script_obj = VideoScript.objects.create(
            profile=active_prof,
            topic=final_topic,
            target_duration=target_seconds,
            target_words=len(script_text.split()),
            content=script_text
        )

        # 2. Gom footage từ kho
        job.progress = 35
        job.progress_message = "Đang gom video nguyên liệu từ kho..."
        job.save(update_fields=["progress", "progress_message", "updated_at"])

        if video_ids:
            raw_videos = list(VideoRaw.objects.filter(id__in=video_ids, is_active=True))
        else:
            raw_videos = list(VideoRaw.objects.filter(is_active=True))

        # Thuật toán phân bổ công bằng (Fair Rotation):
        # 1. Ưu tiên các clip có usage_count thấp nhất (chưa được dùng hoặc ít lên sóng).
        # 2. Với các clip cùng usage_count, xáo trộn ngẫu nhiên hoàn toàn.
        # Đảm bảo tuyệt đối không bị dồn cục vào các video đầu danh sách!
        raw_videos.sort(key=lambda v: (getattr(v, "usage_count", 0), random.random()))

        avoid_text = job.params.get("avoid_text", True)
        if isinstance(avoid_text, str):
            avoid_text = avoid_text.strip().lower() not in ["false", "0", "no", "off"]
        else:
            avoid_text = bool(avoid_text)

        # Chọn tổ hợp clip 3-4s cân đối từ 3 mục (Hook -> Trải nghiệm -> Chi tiết)
        sources_needed = max(8, min(18, int(round(target_seconds / 3.2)) + 2))

        if avoid_text and raw_videos:
            job.progress = 45
            job.progress_message = "🛡️ AI đang chọn lọc các clip 3-4s sạch từ 3 mục (Hook • Trải nghiệm • Chi tiết)..."
            job.save(update_fields=["progress", "progress_message", "updated_at"])
            try:
                from apps.videos.scene_inspector import filter_clean_videos_for_remix
                clean_videos, text_videos = filter_clean_videos_for_remix(raw_videos, avoid_text=True, max_clean_needed=len(raw_videos))
                if clean_videos:
                    raw_videos = select_balanced_3_basket_clips(clean_videos, target_seconds)
                    job.progress_message = f"✅ AI đã chọn {len(raw_videos)} clip 3-4s từ 3 mục (Hook • Trải nghiệm • Chi tiết)."
                    job.save(update_fields=["progress_message", "updated_at"])
                else:
                    raw_videos = select_balanced_3_basket_clips(raw_videos, target_seconds)
            except Exception as scan_err:
                print(f"⚠️ Lỗi trong quá trình AI scan text: {scan_err}")
                raw_videos = select_balanced_3_basket_clips(raw_videos, target_seconds)
        else:
            if len(raw_videos) > 1:
                raw_videos = select_balanced_3_basket_clips(raw_videos, target_seconds)

        raw_paths = [v.file.path for v in raw_videos if v.file and os.path.exists(v.file.path)]
        if not raw_paths:
            inp_dir = settings.BASE_DIR / "media" / "inputs"
            for r, _, files in os.walk(inp_dir):
                for f in files:
                    if f.endswith((".mp4", ".mov")):
                        raw_paths.append(os.path.join(r, f))

        if not raw_paths:
            raise ValueError("Không tìm thấy video footage nào trong kho để cắt ghép!")

        # 3. Audio Giọng Đọc (Tái sử dụng file âm thanh có sẵn hoặc tạo mới từ script)
        job.progress = 60
        job.progress_message = f"Đang chuẩn bị giọng đọc AI thuyết minh ({voice})..."
        job.save(update_fields=["progress", "progress_message", "updated_at"])

        audio_dir, audio_today = get_daily_audio_dir(active_prof)

        resolved_audio = ""
        if custom_audio:
            if "/media/" in custom_audio:
                rel = custom_audio.split("/media/", 1)[1]
                cand = str(settings.BASE_DIR / "media" / rel)
                if os.path.exists(cand):
                    resolved_audio = cand
            elif os.path.exists(custom_audio):
                resolved_audio = custom_audio
            else:
                clean_path = custom_audio.lstrip("/")
                if clean_path.startswith("media/"):
                    clean_path = clean_path.split("media/", 1)[1]
                cand = str(settings.BASE_DIR / "media" / clean_path)
                if os.path.exists(cand):
                    resolved_audio = cand

        sentences_info = []
        if resolved_audio:
            temp_audio = resolved_audio
            audio_duration = get_duration(temp_audio)
            print(f"✅ Tái sử dụng file âm thanh có sẵn: {temp_audio}")
            # 1. Thử đọc file JSON metadata kèm theo
            meta_json = temp_audio.rsplit(".", 1)[0] + ".json"
            if os.path.exists(meta_json):
                try:
                    with open(meta_json, "r", encoding="utf-8") as f_meta:
                        data_meta = json.load(f_meta)
                        sentences_info = data_meta.get("sentences_info", [])
                        if sentences_info:
                            print(f"🎯 Đã nạp {len(sentences_info)} mốc thời gian câu nói từ {meta_json}")
                except Exception as ex_m:
                    print(f"⚠️ Lỗi đọc {meta_json}: {ex_m}")

            # 2. Nếu sentences_info vẫn rỗng và có script_obj.content:
            # TỰ ĐỘNG sinh alignment microsecond để đảm bảo 100% khớp sub và hình
            if not sentences_info and script_obj and script_obj.content:
                print("⚡ Đang tạo alignment microsecond từ kịch bản để khớp hình và sub 100%...")
                temp_audio = os.path.join(audio_dir, f"voice_{int(time.time())}_{uuid.uuid4().hex[:6]}.mp3")
                temp_audio, sentences_info, audio_duration = generate_tts_audio_with_alignment(
                    script_obj.content, voice, temp_audio, speed=speed
                )
                try:
                    meta_json_path = temp_audio.rsplit(".", 1)[0] + ".json"
                    with open(meta_json_path, "w", encoding="utf-8") as f_meta:
                        json.dump({
                            "text": script_obj.content,
                            "voice": voice,
                            "speed": speed,
                            "duration": audio_duration,
                            "sentences_info": sentences_info
                        }, f_meta, ensure_ascii=False, indent=2)
                except Exception:
                    pass
        else:
            temp_audio = os.path.join(audio_dir, f"voice_{int(time.time())}_{uuid.uuid4().hex[:6]}.mp3")
            if custom_script:
                # Kịch bản do người dùng tự viết: tôn trọng nguyên văn, không rút gọn
                temp_audio, sentences_info, audio_duration = generate_tts_audio_with_alignment(
                    script_obj.content, voice, temp_audio, speed=speed
                )
            else:
                temp_audio, sentences_info, audio_duration, _fitted = fit_tts_to_target(
                    script_obj.content, voice, temp_audio, speed, target_seconds,
                    profile=active_prof, topic=final_topic
                )
                if _fitted != script_obj.content:
                    script_obj.content = _fitted
                    script_obj.target_words = len(_fitted.split())
                    script_obj.save(update_fields=["content", "target_words", "updated_at"])
                    script_text = _fitted
            try:
                meta_json_path = temp_audio.rsplit(".", 1)[0] + ".json"
                with open(meta_json_path, "w", encoding="utf-8") as f_meta:
                    json.dump({
                        "text": script_obj.content,
                        "voice": voice,
                        "speed": speed,
                        "duration": audio_duration,
                        "sentences_info": sentences_info
                    }, f_meta, ensure_ascii=False, indent=2)
            except Exception:
                pass

        # 4. Render Video (Nếu chọn 1 video: giữ nguyên vẹn 100% clip gốc & lồng giọng; Nếu >=2 video: chạy theo Mode đã chọn)
        is_single = len(raw_paths) == 1
        remix_mode = job.params.get("remix_mode", "ai")
        is_shuffle = str(remix_mode).strip().lower() in ["shuffle", "random", "tron", "tro_ngau_nhien"]

        job.progress = 75
        if is_single:
            job.progress_message = "Đang lồng giọng đọc mới & giữ nguyên vẹn 100% video gốc (không cắt cảnh)..."
        elif is_shuffle:
            job.progress_message = "🎲 [Mode 1: Trộn Ngẫu Nhiên] Đang băm lát từ 5.0s (5-8s) xáo trộn lách bản quyền TikTok..."
        else:
            job.progress_message = "🌟 [Mode 2: Nhờ AI Ghép] Đang khớp hình ảnh & phụ đề theo từng câu kịch bản..."
        job.save(update_fields=["progress", "progress_message", "updated_at"])

        out_dir, out_today = get_daily_output_dir(active_prof)
        out_name = f"remix_tiktok_{int(time.time())}_{uuid.uuid4().hex[:6]}.mp4"
        out_path = os.path.join(out_dir, out_name)

        slice_pacing = str(job.params.get("slice_pacing", "balanced")).lower().strip()
        min_slice = None
        max_slice = None
        if slice_pacing == "fast":
            min_slice = 3.0
            max_slice = 4.8
        elif slice_pacing == "slow":
            min_slice = 6.0
            max_slice = 9.5
        elif slice_pacing == "balanced":
            min_slice = 4.0
            max_slice = 7.0
        elif job.params.get("min_slice"):
            min_slice = float(job.params.get("min_slice"))
            max_slice = float(job.params.get("max_slice", min_slice + 3.0))

        enable_hook = job.params.get("enable_hook", False)
        if isinstance(enable_hook, str):
            enable_hook = enable_hook.lower().strip() not in ["false", "0", "no", "off"]
        else:
            enable_hook = bool(enable_hook)

        hook_text = str(job.params.get("hook_text", "")).strip()
        hook_style = str(job.params.get("hook_style", "intro_3s")).strip()
        hook_color = str(job.params.get("hook_color", "yellow")).strip()
        try:
            hook_duration = float(job.params.get("hook_duration", 0.1))
        except (ValueError, TypeError):
            hook_duration = 0.1

        # Câu hook dùng cho tiêu đề / caption / ảnh bìa (luôn có), TÁCH khỏi hook in đè lên video (mặc định tắt)
        meta_hook = hook_text or extract_hook_candidate(script_obj.content, script_obj.topic)
        if enable_hook and not hook_text:
            hook_text = meta_hook
        elif not enable_hook:
            hook_text = ""

        enable_sub = job.params.get("enable_sub", True)
        if isinstance(enable_sub, str):
            enable_sub = enable_sub.lower().strip() not in ["false", "0", "no", "off"]
        else:
            enable_sub = bool(enable_sub)
        sub_style = str(job.params.get("sub_style", "box_yellow")).strip()

        if hook_text:
            print(f"🏷️ In câu Hook CapCut lên video: '{hook_text}' (Style: {hook_style}, Duration: {hook_duration}s)")
        if enable_sub:
            print(f"📝 Bật phụ đề tự động (Auto Subtitles CapCut) chuẩn xác theo từng câu thoại (Style: {sub_style})")

        ok, msg, slices_cnt = timed_step("Cắt ghép + lồng giọng + phụ đề (render video)", remix_videos_to_tiktok_format,
            source_video_paths=raw_paths,
            audio_path=temp_audio,
            target_duration=audio_duration,
            output_path=out_path,
            script_text=script_obj.content,
            remix_mode=remix_mode,
            min_slice=min_slice,
            max_slice=max_slice,
            hook_text=hook_text,
            hook_style=hook_style,
            hook_color=hook_color,
            hook_duration=hook_duration,
            enable_sub=enable_sub,
            sub_style=sub_style,
            sentences_info=sentences_info
        )

        if not ok:
            raise RuntimeError(f"Lỗi FFmpeg render: {msg}")

        from apps.core.models import get_active_profile
        from apps.videos.content_engine import generate_quad_captions
        from apps.publishing.utils import clean_video_title
        active_prof = get_active_profile()
        clean_headline = clean_video_title(hook_text or meta_hook or script_obj.topic)
        cap_tt, cap_sp, cap_fb, cap_yt = timed_step("AI viết caption cho 4 kênh", generate_quad_captions,
            script_obj.topic,
            hook_title=clean_headline,
            profile=active_prof,
            script_text=script_obj.content
        )
        rel_output_file = f"{out_today}/{out_name}"
        rendered = VideoRendered.objects.create(
            profile=active_prof,
            script=script_obj,
            title=f"[{active_prof.name}] {clean_headline}",
            file=rel_output_file,
            audio_file=os.path.relpath(temp_audio, settings.BASE_DIR / "media"),
            duration=audio_duration,
            slices_count=slices_cnt,
            voice_used=voice,
            caption=cap_fb,
            caption_ecommerce=cap_tt,
            caption_social=cap_fb,
            caption_tiktok=cap_tt,
            caption_shopee=cap_sp,
            caption_facebook=cap_fb,
            caption_youtube=cap_yt,
            hashtags=active_prof.default_hashtags
        )

        # Ảnh bìa từ khung hình thật đẹp nhất (tick "Tạo ảnh bìa"); lỗi cũng không làm hỏng video
        try:
            from apps.videos.cover import maybe_generate_cover
            _ec = job.params.get("enable_cover", True)
            if isinstance(_ec, str):
                _ec = _ec.lower().strip() not in ["false", "0", "no", "off"]
            timed_step("Tạo ảnh bìa (chọn khung hình đẹp nhất)", maybe_generate_cover, rendered, enabled=bool(_ec), hook_text=clean_headline, profile=active_prof)
        except Exception as _e_cover:
            print(f"⚠️ Bỏ qua ảnh bìa: {_e_cover}")

        # Cập nhật usage_count & last_used_at cho các VideoRaw đã dùng
        try:
            from django.utils import timezone
            from django.db.models import F
            used_raw_ids = [v.id for v in raw_videos if hasattr(v, "id")]
            if used_raw_ids:
                VideoRaw.objects.filter(id__in=used_raw_ids).update(
                    usage_count=F("usage_count") + 1,
                    last_used_at=timezone.now()
                )
        except Exception as upd_err:
            print(f"⚠️ Lỗi update usage_count: {upd_err}")

        job.status = VideoJob.Status.COMPLETED
        job.progress = 100
        if is_single:
            job.progress_message = "Hoàn thành xuất sắc! Đã lồng giọng đọc AI mới và giữ trọn vẹn mạch video gốc."
        else:
            job.progress_message = f"Hoàn thành xuất sắc! Đã ghép {slices_cnt} lát cắt mượt mà."
        job.result_data = {
            "rendered_id": str(rendered.id),
            "title": rendered.title,
            "duration": rendered.duration,
            "slices_count": rendered.slices_count,
            "file": f"http://localhost:8008/media/{rel_output_file}",
            "file_url": f"http://localhost:8008/media/{rel_output_file}",
            "caption": cap_fb,
            "caption_text": cap_fb,
            "caption_ecommerce": cap_tt,
            "caption_social": cap_fb,
            "caption_tiktok": cap_tt,
            "caption_shopee": cap_sp,
            "caption_facebook": cap_fb,
            "caption_youtube": cap_yt,
            "hashtags": active_prof.default_hashtags if active_prof else DEFAULT_HASHTAGS,
            "hook_text": hook_text,
            "enable_sub": enable_sub,
            "sub_style": sub_style
        }

        job.save(update_fields=["status", "progress", "progress_message", "result_data", "updated_at"])

    except Exception as e:
        job.status = VideoJob.Status.FAILED
        job.error_message = str(e)
        job.progress_message = f"Gặp lỗi: {str(e)}"
        job.save(update_fields=["status", "error_message", "progress_message", "updated_at"])
    finally:
        connection.close()


def execute_crawl_job(job_id: str):
    """Worker thực thi crawl video (Tự Động hoặc Kênh Đối Thủ) trong background queue kèm LỌC TRÙNG 100% & CÀO BÙ ĐA KÊNH."""
    from apps.videos.models import VideoJob, VideoRaw
    from apps.core.constants import DEFAULT_COMPETITORS_LIST
    from django.db import connection

    connection.close()

    try:
        job = VideoJob.objects.get(id=job_id)
    except VideoJob.DoesNotExist:
        return

    try:
        job.status = VideoJob.Status.PROCESSING
        job.progress = 15
        job.save(update_fields=["status", "progress", "updated_at"])

        mode = job.params.get("mode", "auto")
        count = int(job.params.get("count", 5))
        inp_dir = get_daily_input_dir(job.profile)[0]

        if mode == "competitor":
            target_input = (job.params.get("channel_url") or job.params.get("channel") or "").strip()
            # Nếu user dán link rút gọn vt.tiktok.com -> tự resolve lấy profile đối thủ
            if "vt.tiktok.com" in target_input or "vm.tiktok.com" in target_input:
                try:
                    r_head = requests.head(
                        target_input,
                        allow_redirects=True,
                        timeout=8,
                        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
                    )
                    if r_head.url and "tiktok.com" in r_head.url:
                        target_input = r_head.url
                except Exception:
                    pass

            label = f"Kênh đối thủ {target_input.split('@')[-1].split('/')[0][:20]}"
            job.progress_message = f"Đang dùng BrowserSkill quét và kiểm tra video phù hợp từ {label}..."
        else:
            from apps.core.models import get_active_profile
            prof = get_active_profile()
            default_kw = f"{prof.name} {prof.niche}".strip()
            target_input = job.params.get("keyword", default_kw).strip() or default_kw
            label = f"Từ khóa '{target_input}'"
            job.progress_message = f"Đang dùng BrowserSkill quét và kiểm tra video phù hợp từ {label}..."

        job.save(update_fields=["progress_message", "updated_at"])

        engine = job.params.get("engine", "auto")
        min_score = float(job.params.get("min_score", 45.0))

        # 1. Quét danh sách video: Ưu tiên dùng BrowserSkill để vượt Anti-bot & chấm điểm tương đồng
        scraped_urls = []
        candidates_metadata = {}

        try:
            from apps.videos.browserskill_crawler import BrowserSkillScout, VideoRelevanceScorer
            scout = BrowserSkillScout()
            if scout.is_available() and engine in ["browserskill", "auto"]:
                job.progress_message = f"Đang dùng BrowserSkill quét và chấm điểm tương đồng video từ {label}..."
                job.save(update_fields=["progress_message", "updated_at"])
                scout_items = scout.scout_tiktok(
                    query_or_channel=target_input,
                    target_count=count * 2,
                    min_score=min_score
                )
                for item in scout_items:
                    u = item["url"]
                    scraped_urls.append(u)
                    candidates_metadata[u] = item
        except Exception as e:
            print("[execute_crawl_job] BrowserSkill scout fallback:", e)

        # Nếu BrowserSkill chưa có kết quả -> Fallback sang Playwright
        if not scraped_urls:
            job.progress_message = f"Đang dùng Playwright quét video từ {label}..."
            job.save(update_fields=["progress_message", "updated_at"])
            scraped_urls = scrape_tiktok_playwright(target_input, count=count)

        # Nếu Playwright bị WAF chặn hoặc rỗng -> Fallback sang Search Engine Scout
        if not scraped_urls and mode in ["auto", "keyword"]:
            job.progress_message = f"Đang dùng Search Engine Scout quét video sạch từ {label}..."
            job.save(update_fields=["progress_message", "updated_at"])
            scraped_urls = search_tiktok_urls_via_engine(target_input, count=count * 4)

        # 2. Tải và kiểm tra chống trùng lặp
        job.progress = 30
        job.progress_message = f"Đã phát hiện {len(scraped_urls)} video từ {label}. Bắt đầu tải và tự động lọc trùng..."
        job.save(update_fields=["progress", "progress_message", "updated_at"])

        created_objs = []
        skipped_count = 0
        visited_urls = set()

        def process_urls(url_list, src_label):
            nonlocal skipped_count
            for u in url_list:
                if len(created_objs) >= count:
                    break
                if u in visited_urls:
                    continue
                visited_urls.add(u)

                m = re.search(r'/video/(\d+)', u)
                vid_id = m.group(1) if m else u

                # Kiểm tra trùng lặp trong kho VideoRaw
                if VideoRaw.objects.filter(source_url__icontains=vid_id).exists():
                    skipped_count += 1
                    continue

                curr_idx = len(created_objs) + 1
                pct = 30 + int((len(created_objs) / max(1, min(count, len(url_list)))) * 65)
                job.progress = min(95, pct)
                job.progress_message = f"Đang nạp video #{curr_idx} từ {src_label} (Bỏ qua {skipped_count} clip trùng)..."
                job.save(update_fields=["progress", "progress_message", "updated_at"])

                try:
                    saved = download_tiktok_no_watermark(u, inp_dir, remove_outro=True)
                    if saved and os.path.exists(saved) and os.path.getsize(saved) > 10000:
                        rel_p = os.path.relpath(saved, settings.BASE_DIR / "media")
                        dur = get_duration(saved)
                        
                        # Lấy metadata chấm điểm tương đồng từ BrowserSkill (nếu có)
                        cand_meta = candidates_metadata.get(u, {})
                        v_category = cand_meta.get("category", "OTHER")
                        from apps.videos.models import VideoCategory
                        if v_category not in VideoCategory.values:
                            v_category = VideoCategory.OTHER
                        v_score = cand_meta.get("score", 0.0)

                        v = VideoRaw.objects.create(
                            profile=job.profile,
                            title=f"[{src_label}] Clip {os.path.basename(saved).rsplit('.', 1)[0]}",
                            file=rel_p,
                            duration=dur,
                            category=v_category,
                            quality_score=v_score,
                            source_url=u
                        )
                        from apps.videos.scene_inspector import split_video_into_3_baskets
                        split_clips = split_video_into_3_baskets(v, max_clip_dur=3.8, delete_original=True, max_clips_per_video=3)
                        for sc in split_clips:
                            created_objs.append(str(sc.id))
                except Exception:
                    continue

        # Duyệt qua các video của kênh chỉ định (CHỈ CÀO DUY NHẤT KÊNH NÀY)
        process_urls(scraped_urls, label)

        # 3. NẾU LÀ CHẾ ĐỘ TỪ KHÓA (keyword / auto) VÀ CHƯA ĐỦ THÌ MỚI QUÉT THÊM
        if len(created_objs) < count and mode in ["keyword", "auto"]:
            niche_fallback = crawl_niche_videos(target_input, count - len(created_objs), inp_dir)
            for ff in niche_fallback:
                if len(created_objs) >= count:
                    break
                if os.path.exists(ff):
                    rel_p = os.path.relpath(ff, settings.BASE_DIR / "media")
                    v = VideoRaw.objects.create(
                        profile=job.profile,
                        title=f"[{label}] Clip {os.path.basename(ff)[:15]}",
                        file=rel_p,
                        duration=get_duration(ff)
                    )
                    from apps.videos.scene_inspector import split_video_into_3_baskets
                    split_clips = split_video_into_3_baskets(v, max_clip_dur=3.8, delete_original=True, max_clips_per_video=3)
                    for sc in split_clips:
                        created_objs.append(str(sc.id))

        # 4. Xử lý kết quả cuối cùng
        if not created_objs:
            if skipped_count > 0:
                job.status = VideoJob.Status.COMPLETED
                job.progress = 100
                job.progress_message = f"Hoàn thành: Toàn bộ {skipped_count} video của {label} ĐÃ CÓ trong kho của bạn (Chống trùng 100%)."
                job.result_data = {
                    "count": 0,
                    "skipped_duplicates": skipped_count,
                    "video_ids": []
                }
                job.save(update_fields=["status", "progress", "progress_message", "result_data", "updated_at"])
                return
            else:
                raise ValueError(f"Không tìm thấy clip video nào từ {label}. Vui lòng kiểm tra lại kênh hoặc link.")

        job.status = VideoJob.Status.COMPLETED
        job.progress = 100
        if mode == "competitor" and len(created_objs) < count:
            msg = f"Hoàn thành xuất sắc: Kênh {label} có tổng cộng {len(scraped_urls)} clip trên TikTok. Hệ thống đã vét sạch 100% kênh và nạp {len(created_objs)} video mới vào kho (Bỏ qua {skipped_count} clip đã có)."
        else:
            msg = f"Hoàn thành xuất sắc! Đã nạp {len(created_objs)} video mới vào kho từ {label} (Bỏ qua {skipped_count} clip trùng)."

        job.progress_message = msg
        job.result_data = {
            "count": len(created_objs),
            "skipped_duplicates": skipped_count,
            "video_ids": created_objs
        }
        job.save(update_fields=["status", "progress", "progress_message", "result_data", "updated_at"])

    except Exception as e:
        job.status = VideoJob.Status.FAILED
        job.error_message = str(e)
        job.progress_message = f"Lỗi cào video: {str(e)}"
        job.save(update_fields=["status", "error_message", "progress_message", "updated_at"])
    finally:
        connection.close()


@_job_logged
def execute_tiktok_download_and_remix_job(job_id: str):
    """
    Quy trình 1-Click: Tải danh sách link TikTok -> Bóc logo -> Trộn video -> Lồng giọng AI -> Xuất video.
    """
    from django.db import connection
    connection.close()

    try:
        job = VideoJob.objects.get(id=job_id)
        job.status = VideoJob.Status.PROCESSING
        job.progress = 10
        job.progress_message = "Đang bắt đầu tải các video TikTok và bóc watermark..."
        job.save(update_fields=["status", "progress", "progress_message", "updated_at"])

        urls = job.params.get("urls", [])
        topic = job.params.get("topic", "")
        target_seconds = int(job.params.get("target_seconds", 40))
        voice = job.params.get("voice", "vi-VN-NamMinhNeural")

        inp_dir = get_daily_input_dir(job.profile)[0]

        downloaded_raws = []
        raw_paths = []

        total_urls = len(urls)
        for idx, u in enumerate(urls):
            saved_file = download_tiktok_no_watermark(u, inp_dir, remove_outro=True)
            if saved_file and os.path.exists(saved_file):
                rel_path = os.path.relpath(saved_file, settings.BASE_DIR / "media")
                dur = get_duration(saved_file)
                v = VideoRaw.objects.create(
                    title=f"[TikTok Link] Clip {os.path.basename(saved_file).rsplit('.', 1)[0]}",
                    file=rel_path,
                    duration=dur,
                    source_url=u
                )
                from apps.videos.scene_inspector import split_video_into_3_baskets
                split_clips = split_video_into_3_baskets(v, max_clip_dur=3.8, delete_original=True, max_clips_per_video=3)
                for sc in split_clips:
                    downloaded_raws.append(sc)
                    if sc.file and os.path.exists(sc.file.path):
                        raw_paths.append(sc.file.path)

            step_pct = 10 + int(((idx + 1) / total_urls) * 35)
            job.progress = min(step_pct, 45)
            job.progress_message = f"Đã tải & bóc logo {idx + 1}/{total_urls} video..."
            job.save(update_fields=["progress", "progress_message", "updated_at"])

        if not raw_paths:
            raise ValueError("Không tải được video nào hợp lệ từ danh sách link TikTok!")

        # 2. Sinh kịch bản & Audio
        from apps.core.models import get_active_profile, BrandProfile
        prof_id = job.params.get("profile_id")
        prof = None
        if prof_id:
            prof = BrandProfile.objects.filter(id=prof_id).first()
        if not prof and hasattr(job, "profile") and job.profile:
            prof = job.profile
        if not prof:
            prof = get_active_profile()

        job.progress = 55
        job.progress_message = f"Đang tạo kịch bản thuyết minh thương hiệu {prof.name}..."
        job.save(update_fields=["progress", "progress_message", "updated_at"])

        api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        script_text = timed_step("AI viết kịch bản", generate_gemini_script_with_brand,
            api_key=api_key,
            topic=topic,
            target_seconds=target_seconds,
            profile=prof
        )

        script_obj = VideoScript.objects.create(
            profile=prof,
            topic=topic or f"{prof.name} ({prof.niche}) - Video từ link TikTok",
            target_duration=target_seconds,
            target_words=len(script_text.split()),
            content=script_text
        )

        # 3. Audio Edge-TTS
        job.progress = 65
        job.progress_message = f"Đang tạo giọng đọc AI thuyết minh ({voice})..."
        job.save(update_fields=["progress", "progress_message", "updated_at"])

        audio_dir = get_daily_audio_dir(prof)[0]
        temp_audio = os.path.join(audio_dir, f"voice_{int(time.time())}_{uuid.uuid4().hex[:6]}.mp3")
        temp_audio, _si, audio_duration, _fitted = fit_tts_to_target(
            script_obj.content, voice, temp_audio, None, target_seconds,
            profile=prof, topic=topic
        )
        if _fitted != script_obj.content:
            script_obj.content = _fitted
            script_obj.target_words = len(_fitted.split())
            script_obj.save(update_fields=["content", "target_words", "updated_at"])

        # 4. Render Video (Nếu 1 video: giữ nguyên vẹn 100% clip gốc & lồng giọng; Nếu >=2 video: chạy theo Mode đã chọn)
        is_single = len(raw_paths) == 1
        remix_mode = job.params.get("remix_mode", "ai")
        is_shuffle = str(remix_mode).strip().lower() in ["shuffle", "random", "tron", "tro_ngau_nhien"]

        job.progress = 80
        if is_single:
            job.progress_message = "Đang lồng giọng đọc mới & giữ nguyên vẹn 100% video TikTok vừa tải (không cắt cảnh)..."
        elif is_shuffle:
            job.progress_message = f"🎲 [Mode 1: Trộn Ngẫu Nhiên] Đang băm lát từ 5.0s (5-8s) từ {len(raw_paths)} video TikTok vừa tải & xáo trộn..."
        else:
            job.progress_message = f"🌟 [Mode 2: Nhờ AI Ghép] Đang bốc Hook 3s & ghép khớp kịch bản từ {len(raw_paths)} video TikTok..."
        job.save(update_fields=["progress", "progress_message", "updated_at"])

        out_dir, today_str = get_daily_output_dir(job.profile)
        out_name = f"remix_tiktok_{int(time.time())}_{uuid.uuid4().hex[:6]}.mp4"
        out_path = os.path.join(out_dir, out_name)

        ok, msg, slices_cnt = timed_step("Cắt ghép + lồng giọng + phụ đề (render video)", remix_videos_to_tiktok_format,
            source_video_paths=raw_paths,
            audio_path=temp_audio,
            target_duration=audio_duration,
            output_path=out_path,
            script_text=script_obj.content,
            remix_mode=remix_mode
        )

        if not ok:
            raise RuntimeError(f"Lỗi FFmpeg render: {msg}")

        from apps.core.models import get_active_profile
        from apps.videos.content_engine import generate_quad_captions
        from apps.publishing.utils import clean_video_title
        active_prof = get_active_profile()
        clean_headline = clean_video_title(script_obj.topic)
        cap_tt, cap_sp, cap_fb, cap_yt = timed_step("AI viết caption cho 4 kênh", generate_quad_captions,
            script_obj.topic,
            hook_title=clean_headline,
            profile=active_prof,
            script_text=script_obj.content
        )
        rel_output_file = f"{today_str}/{out_name}"
        rendered = VideoRendered.objects.create(
            profile=active_prof,
            script=script_obj,
            title=f"[{active_prof.name}] {clean_headline}",
            file=rel_output_file,
            audio_file=os.path.relpath(temp_audio, settings.BASE_DIR / "media"),
            duration=audio_duration,
            slices_count=slices_cnt,
            voice_used=voice,
            caption=cap_fb,
            caption_ecommerce=cap_tt,
            caption_social=cap_fb,
            caption_tiktok=cap_tt,
            caption_shopee=cap_sp,
            caption_facebook=cap_fb,
            caption_youtube=cap_yt,
            hashtags=active_prof.default_hashtags
        )

        try:
            from apps.videos.cover import maybe_generate_cover
            _ec = job.params.get("enable_cover", True)
            if isinstance(_ec, str):
                _ec = _ec.lower().strip() not in ["false", "0", "no", "off"]
            timed_step("Tạo ảnh bìa (chọn khung hình đẹp nhất)", maybe_generate_cover, rendered, enabled=bool(_ec), profile=active_prof)
        except Exception as _e_cover:
            print(f"⚠️ Bỏ qua ảnh bìa: {_e_cover}")

        # Cập nhật usage_count & last_used_at cho các VideoRaw đã dùng
        try:
            from django.utils import timezone
            from django.db.models import F
            used_raw_ids = [v.id for v in downloaded_raws if hasattr(v, "id")]
            if used_raw_ids:
                VideoRaw.objects.filter(id__in=used_raw_ids).update(
                    usage_count=F("usage_count") + 1,
                    last_used_at=timezone.now()
                )
        except Exception as upd_err:
            print(f"⚠️ Lỗi update usage_count: {upd_err}")

        job.status = VideoJob.Status.COMPLETED
        job.progress = 100
        if is_single:
            job.progress_message = "Hoàn thành xuất sắc! Đã lồng giọng đọc AI mới và giữ trọn vẹn mạch video TikTok vừa tải."
        else:
            job.progress_message = f"Hoàn thành xuất sắc! Đã tải {len(raw_paths)} clip TikTok và băm ghép {slices_cnt} lát cắt."
        job.result_data = {
            "rendered_id": str(rendered.id),
            "title": rendered.title,
            "duration": rendered.duration,
            "slices_count": rendered.slices_count,
            "file": f"/media/{rel_output_file}",
            "file_url": f"/media/{rel_output_file}",
            "caption": cap_fb,
            "caption_text": cap_fb,
            "caption_ecommerce": cap_tt,
            "caption_social": cap_fb,
            "caption_tiktok": cap_tt,
            "caption_shopee": cap_sp,
            "caption_facebook": cap_fb,
            "caption_youtube": cap_yt,
            "hashtags": active_prof.default_hashtags if active_prof else DEFAULT_HASHTAGS,
            "downloaded_clips": len(raw_paths)
        }
        job.save(update_fields=["status", "progress", "progress_message", "result_data", "updated_at"])

    except Exception as e:
        job.status = VideoJob.Status.FAILED
        job.error_message = str(e)
        job.progress_message = f"Gặp lỗi: {str(e)}"
        job.save(update_fields=["status", "error_message", "progress_message", "updated_at"])
    finally:
        connection.close()


def get_daily_output_dir(profile=None) -> Tuple[str, str]:
    """
    Trả về (thư mục tuyệt đối, đường dẫn tương đối) cho video thành phẩm: media/shops/<shop>/<ngày>/outputs.
    Đường dẫn tương đối dùng trực tiếp làm tiền tố lưu vào DB: f"{rel}/{ten_file}".
    """
    from apps.videos.storage_paths import daily_dir
    return daily_dir(profile, "outputs")


def get_daily_audio_dir(profile=None) -> Tuple[str, str]:
    """Như trên, cho giọng đọc: media/shops/<shop>/<ngày>/audio."""
    from apps.videos.storage_paths import daily_dir
    return daily_dir(profile, "audio")


def get_daily_input_dir(profile=None) -> Tuple[str, str]:
    """Như trên, cho video thô / clip: media/shops/<shop>/<ngày>/inputs."""
    from apps.videos.storage_paths import daily_dir
    return daily_dir(profile, "inputs")


def revoice_single_video(
    video_rendered,
    text: str,
    voice: str = "vi-VN-NamMinhNeural",
    replace_original: bool = True,
    new_title: Optional[str] = None
) -> Tuple[bool, str, Optional[object]]:
    """
    Tạo file audio mới từ text bằng voice chỉ định,
    sau đó lồng audio mới vào video thành phẩm (xóa bỏ audio cũ, giữ nguyên 100% hình ảnh lát cắt).
    Được chia thư mục theo ngày: outputs/YYYY-MM-DD/ và audio/YYYY-MM-DD/.
    """
    source_path = video_rendered.file.path
    if not os.path.exists(source_path):
        return False, "File video nguồn không tồn tại trên hệ thống!", None

    audio_dir, audio_rel = get_daily_audio_dir(video_rendered.profile)
    out_dir, out_rel = get_daily_output_dir(video_rendered.profile)

    timestamp = int(time.time())
    rand_suffix = secrets.token_hex(3)
    audio_filename = f"voice_{timestamp}_{rand_suffix}.mp3"
    audio_path = os.path.join(audio_dir, audio_filename)

    # 1. Sinh TTS audio
    try:
        generate_tts_audio(text=text, voice_id=voice, output_path=audio_path)
    except Exception as e:
        return False, f"Lỗi sinh giọng đọc AI: {e}", None

    if not os.path.exists(audio_path) or os.path.getsize(audio_path) == 0:
        return False, "Không thể tạo file âm thanh thuyết minh!", None

    try:
        audio_dur = get_duration(audio_path)
    except Exception:
        audio_dur = video_rendered.duration or 30.0

    # 2. Tạo video mới với audio đã lồng
    if replace_original:
        temp_out = os.path.join(out_dir, f"temp_revoice_{timestamp}_{rand_suffix}.mp4")
        ok, msg, _ = replace_audio_in_single_video(
            source_video_path=source_path,
            audio_path=audio_path,
            target_duration=audio_dur,
            output_path=temp_out
        )
        if not ok or not os.path.exists(temp_out) or os.path.getsize(temp_out) == 0:
            if os.path.exists(temp_out):
                try:
                    os.remove(temp_out)
                except Exception:
                    pass
            return False, f"Lỗi ghép tiếng vào video: {msg}", None

        # Ghi đè file gốc
        shutil.move(temp_out, source_path)

        # Cập nhật thông tin video
        video_rendered.audio_file = f"{audio_rel}/{audio_filename}"
        video_rendered.voice_used = voice
        video_rendered.duration = audio_dur
        if new_title:
            video_rendered.title = new_title
        video_rendered.save()
        return True, "Đã gen lại tiếng và cập nhật vào video thành công!", video_rendered
    else:
        new_video_filename = f"remix_revoice_{timestamp}_{rand_suffix}.mp4"
        new_video_path = os.path.join(out_dir, new_video_filename)
        ok, msg, _ = replace_audio_in_single_video(
            source_video_path=source_path,
            audio_path=audio_path,
            target_duration=audio_dur,
            output_path=new_video_path
        )
        if not ok or not os.path.exists(new_video_path) or os.path.getsize(new_video_path) == 0:
            if os.path.exists(new_video_path):
                try:
                    os.remove(new_video_path)
                except Exception:
                    pass
            return False, f"Lỗi ghép tiếng vào video mới: {msg}", None

        from apps.videos.models import VideoRendered
        new_obj = VideoRendered.objects.create(
            campaign=video_rendered.campaign,
            script=video_rendered.script,
            title=f"{new_title or video_rendered.title} (Bản lồng tiếng mới)",
            file=f"{out_rel}/{new_video_filename}",
            audio_file=f"{audio_rel}/{audio_filename}",
            duration=audio_dur,
            slices_count=video_rendered.slices_count,
            voice_used=voice,
            is_published=False,
            caption=video_rendered.caption,
            hashtags=video_rendered.hashtags
        )
        return True, "Đã gen lại tiếng và tạo thành video mới trong kho!", new_obj



