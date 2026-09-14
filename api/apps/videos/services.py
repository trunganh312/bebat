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
from pathlib import Path
from typing import List, Tuple, Optional, Dict
import requests
from django.conf import settings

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
from apps.core.models import get_dynamic_constant
from .content_engine import generate_tiktok_caption

def clean_script(raw_text: str) -> str:
    text = re.sub(r"\[.*?\]", "", raw_text)
    text = re.sub(r"\(.*?\)", "", text)
    text = re.sub(r"[#*`_~]", "", text)
    text = re.sub(r"^\s*[-*•]\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\n+", " ", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


def get_duration(file_path: str) -> float:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        file_path
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
    return float(res.stdout.strip())


def trim_tiktok_outro(video_path: str) -> bool:
    """Cắt bỏ 2.0 giây outro đen logo TikTok cuối clip bằng Stream Copy 0% CPU."""
    try:
        dur = get_duration(video_path)
        if dur > 5.0:
            clean_dur = f"{dur - 2.0:.2f}"
            tmp_clean = video_path + ".trimmed.mp4"
            cmd = ["ffmpeg", "-y", "-i", video_path, "-t", clean_dur, "-c", "copy", tmp_clean]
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
    specific_product: Optional[Dict] = None
) -> str:
    """
    Sinh kịch bản video ngắn (mặc định 40s) chuẩn thương hiệu BỂ BẠT TRỌNG TRUNG:
    - Bạt PVC 2 lớp xanh bộ đội độ dày 5 ZEM (0.5mm) bền bỉ 3-5 năm.
    - Nếu user tự ghi topic: viết đúng theo topic đó.
    - Nếu không ghi topic: làm kịch bản chung chung giới thiệu xưởng & mô hình nuôi thủy sản bể bạt.
    """
    import google.generativeai as genai
    genai.configure(api_key=api_key)

    target_words = int(target_seconds * WORDS_PER_SECOND)
    min_words = max(20, target_words - 8)
    max_words = target_words + 8

    # Xác định chủ đề kịch bản
    if topic and topic.strip():
        base_topic = topic.strip()
    elif specific_product:
        dim_str = specific_product.get("dimensions", "")
        base_topic = f"Bể bạt PVC 5 zem kích thước {dim_str}m nuôi thủy sản"
    else:
        base_topic = random.choice(GENERAL_VIDEO_TOPICS)

    product_context = ""
    if specific_product:
        product_context = f"Kích thước cụ thể nếu muốn đề cập: {specific_product.get('dimensions')}m. Ứng dụng: {specific_product.get('desc')}."

    brand_name = get_dynamic_constant("BRAND_NAME", BRAND_NAME)
    thickness = get_dynamic_constant("DEFAULT_THICKNESS", DEFAULT_THICKNESS)
    cta = get_dynamic_constant("BRAND_CTA", "Bà con nhấp ngay tay vào giỏ hàng màu vàng ở góc dưới video để chọn kích thước và đặt mua trực tiếp từ xưởng Bể Bạt Trọng Trung nhé!")

    prompt = f"""Bạn là chuyên gia biên kịch video ngắn TikTok Shop triệu view cho thương hiệu: "{brand_name}".
Chủ đề video: "{base_topic}".
{product_context}

YÊU CẦU NỘI DUNG BẮT BUỘC:
1. Nhắc đến thương hiệu "{brand_name}" tối thiểu 2 lần (ở phần mở đầu câu view và phần kết thúc kêu gọi hành động).
2. NÊU BẬT THÔNG SỐ KỸ THUẬT: Bạt PVC 2 lớp xanh bộ đội độ dày ĐÚNG {thickness}, dẻo dai, chống thấm nước tuyệt đối, độ bền thực tế 3 đến 5 năm ngoài trời nắng mưa bền bỉ (TUYỆT ĐỐI KHÔNG PHÓNG ĐẠI, KHÔNG nói quá sự thật).
3. Nhấn mạnh lợi ích vượt trội:
   - Tiết kiệm hơn 70% chi phí so với việc xây hồ xi măng cố định.
   - Lắp đặt nhanh trong 30 phút, dễ dàng tháo dỡ di dời chuồng trại khi cần.
   - Phù hợp nuôi lươn không bùn, nuôi ốc nhồi, cá chạch, cá koi, ếch, hồ bơi cho bé, trữ nước tưới tiêu.
   - Xưởng nhận may ép nhiệt công nghiệp theo mọi kích thước bà con yêu cầu, có sẵn van rốn xả đáy xả bùn sạch sẽ.
4. QUY TẮC CẤM KỴ KHI ĐĂNG TIKTOK SHOP:
   - TUYỆT ĐỐI KHÔNG ĐƯỢC BẢO KHÁCH CẦM ĐỒ NHỌN XIÊN BẠT, KHÔNG thách thức dao kéo chọc rạch hay làm trò nguy hiểm.
   - TUYỆT ĐỐI KHÔNG PHÓNG ĐẠI: Không nói bền vĩnh viễn hay 8-10 năm, chỉ khẳng định đúng độ bền thực tế 3-5 năm.
   - TUYỆT ĐỐI KHÔNG được bảo khách để lại số điện thoại hoặc liên hệ ngoài nền tảng (sẽ bị TikTok quét vi phạm chính sách và bóp tương tác).
   - BẮT BUỘC kết thúc bằng lời kêu gọi chuẩn TikTok Shop: "{cta}"
5. Phong cách giọng điệu: Dân dã, mộc mạc, hào sảng, chân thành như người nhà nông chia sẻ kinh nghiệm làm giàu.

QUY TẮC KỸ THUẬT:
- Độ dài: Từ {min_words} đến {max_words} từ tiếng Việt (vừa vặn {target_seconds} giây đọc).
- KHÔNG viết tiêu đề, KHÔNG để chú thích cảnh (như [Cảnh 1], [Nhạc nền]), KHÔNG có ngoặc đơn/ngoặc vuông.
- Chỉ trả về DUY NHẤT một đoạn văn bản thuần túy của lời đọc voiceover.
"""
    for m in ["gemini-3.6-flash", "gemini-3.8-flash", "gemini-flash-latest", "gemini-1.5-flash"]:
        try:
            model = genai.GenerativeModel(m)
            res = model.generate_content(prompt)
            if res and res.text:
                return clean_script(res.text)
        except Exception:
            continue

    return f"Bà con đang tìm giải pháp nuôi lươn không bùn, nuôi ốc nhồi chi phí rẻ và bền đẹp? Đến ngay với {brand_name}! Xưởng chuyên may ép bể bạt PVC hai lớp xanh bộ đội chuẩn độ dày {thickness} cực kỳ dẻo dai, chống thấm nước tuyệt đối, độ bền từ ba đến năm năm ngoài trời nắng mưa. Tiết kiệm bảy mươi phần trăm chi phí so với xây hồ xi măng, lắp đặt chỉ ba mươi phút là thả giống được ngay. Xưởng nhận may ép theo mọi kích thước yêu cầu, có sẵn rốn xả đáy tiện lợi. {cta}"


def generate_tts_audio(text: str, voice_id: str, output_path: str) -> None:
    """
    Sinh file âm thanh thuyết minh AI tiếng Việt bằng Edge-TTS:
    - Làm sạch văn bản (bỏ markdown, bỏ emoji, bỏ ký tự lạ).
    - Chuẩn hóa voice_id: Microsoft Edge-TTS chính thức chỉ hỗ trợ vi-VN-NamMinhNeural và vi-VN-HoaiMyNeural.
    - Tự động fallback nếu voice bị lỗi (như vi-VN-DaLatNeural bị loại bỏ) để đảm bảo luôn tạo file audio thành công 100%.
    """
    import edge_tts
    import re

    # 1. Làm sạch văn bản kịch bản cho Edge-TTS đọc trơn tru
    clean_text = re.sub(r'[\*#_\[\]\(\)\{\}\\\/<>~`]', ' ', text or "")
    # Bỏ các emoji không phát âm được
    clean_text = re.sub(r'[\U00010000-\U0010ffff]', '', clean_text)
    clean_text = " ".join(clean_text.split()).strip()

    if not clean_text:
        clean_text = "Bể bạt Trọng Trung chất lượng cao, bền bỉ ba đến năm năm, bảo hành uy tín cho bà con nông dân."

    # 2. Chuẩn hóa giọng đọc tiếng Việt chính thức
    valid_voices = {
        "vi-VN-NamMinhNeural": "vi-VN-NamMinhNeural",
        "vi-VN-HoaiMyNeural": "vi-VN-HoaiMyNeural"
    }
    chosen_voice = valid_voices.get(voice_id, "vi-VN-NamMinhNeural")

    async def _run_tts(v_name: str):
        comm = edge_tts.Communicate(text=clean_text, voice=v_name)
        await comm.save(output_path)

    def _execute(v_name: str):
        try:
            asyncio.run(_run_tts(v_name))
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(_run_tts(v_name))
            loop.close()

    try:
        _execute(chosen_voice)
    except Exception as e:
        print(f"⚠️ Lỗi Edge-TTS với voice '{chosen_voice}': {e}. Đang tự động fallback về vi-VN-NamMinhNeural...")
        try:
            _execute("vi-VN-NamMinhNeural")
        except Exception as e2:
            print(f"⚠️ Fallback thư viện thất bại: {e2}. Đang chuyển sang gọi CLI Edge-TTS chính thức...")
            try:
                import subprocess
                edge_bin = str(settings.BASE_DIR / ".venv" / "bin" / "edge-tts")
                if not os.path.exists(edge_bin):
                    edge_bin = "edge-tts"
                subprocess.run([edge_bin, "--voice", "vi-VN-NamMinhNeural", "--text", clean_text, "--write-media", output_path], check=True)
            except Exception as e3:
                print(f"⚠️ CLI Edge-TTS thất bại: {e3}")
                raise e3


def remix_videos_to_tiktok_format(
    source_video_paths: List[str],
    audio_path: str,
    target_duration: float,
    output_path: str,
    min_slice: Optional[float] = None,
    max_slice: Optional[float] = None,
    enable_flip: bool = False
) -> Tuple[bool, str, int]:
    """
    THUẬT TOÁN BĂM NHỎ 4.0 - 7.0S (KHÔNG BỊ GIẬT) & XÁO TRỘN LÁCH BẢN QUYỀN:
    - Băm vừa phải (4.0s - 7.0s) để khung hình êm ái, người xem nhìn rõ chi tiết ao bể.
    - Xáo trộn ngẫu nhiên thứ tự các phân đoạn.
    - Chuẩn hóa Full màn hình dọc 9:16 (1080x1920) chuẩn điện thoại / TikTok.
    - TUYỆT ĐỐI KHÔNG lật ngược (hflip) để tránh chữ/logo/biển hiệu trên video bị ngược gương.
    - Xóa sạch 100% âm thanh gốc, đè giọng đọc AI Edge-TTS mới.
    """
    if min_slice is None:
        try:
            min_slice = float(get_dynamic_constant("MIN_SLICE_DURATION", 4.0))
        except Exception:
            min_slice = 4.0
    if max_slice is None:
        try:
            max_slice = float(get_dynamic_constant("MAX_SLICE_DURATION", 7.0))
        except Exception:
            max_slice = 7.0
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

    with tempfile.TemporaryDirectory() as td:
        slice_files = []
        acc_dur = 0.0
        idx = 0

        while acc_dur < (target_duration + 0.5):
            src = valid_sources[idx % len(valid_sources)]
            src_dur = durations[src]
            slice_len = round(random.uniform(min_slice, max_slice), 2)
            slice_len = min(slice_len, src_dur)

            max_start = max(0.0, src_dur - slice_len - 0.5)
            start_t = round(random.uniform(0.0, max_start), 2) if max_start > 0 else 0.0

            # KHÔNG dùng hflip để tránh làm ngược chữ và logo trên clip
            vf = ["scale=1080:1920:force_original_aspect_ratio=increase", "crop=1080:1920", "setsar=1", "fps=30"]

            slice_out = os.path.join(td, f"seg_{idx:03d}.ts")
            cmd_slice = [
                "ffmpeg", "-y",
                "-ss", str(start_t),
                "-i", src,
                "-t", str(slice_len),
                "-vf", ",".join(vf),
                "-c:v", "libx264", "-preset", "ultrafast", "-tune", "fastdecode",
                "-an",
                slice_out
            ]
            try:
                subprocess.run(cmd_slice, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
                if os.path.exists(slice_out) and os.path.getsize(slice_out) > 0:
                    slice_files.append(slice_out)
                    acc_dur += slice_len
            except Exception:
                pass

            idx += 1
            if idx > 80:
                break

        if not slice_files:
            return False, "Không tạo được phân đoạn video nào!", 0

        # Xáo trộn các lát cắt
        random.shuffle(slice_files)

        concat_txt = os.path.join(td, "concat.txt")
        with open(concat_txt, "w", encoding="utf-8") as f:
            for s in slice_files:
                f.write(f"file '{s}'\n")

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        dur_str = f"{target_duration:.3f}"

        # Merge video + new audio
        cmd_merge = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", concat_txt,
            "-i", audio_path,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "128k",
            "-t", dur_str,
            "-shortest",
            output_path
        ]
        try:
            subprocess.run(cmd_merge, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                return True, f"Cắt trộn thành công {len(slice_files)} phân đoạn", len(slice_files)
        except Exception:
            # Fallback encode
            cmd_fallback = [
                "ffmpeg", "-y",
                "-f", "concat", "-safe", "0", "-i", concat_txt,
                "-i", audio_path,
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k",
                "-t", dur_str,
                "-shortest",
                output_path
            ]
            subprocess.run(cmd_fallback, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                return True, f"Cắt trộn thành công (Fallback Ultrafast) {len(slice_files)} phân đoạn", len(slice_files)

    return False, "Lỗi render video", 0


def execute_sleep_flow(
    flow_obj,
    api_key: str,
    output_dir: str,
    inputs_dir: str,
    selected_video_ids: Optional[List[str]] = None
) -> None:
    """
    THỰC THI 'FLOW ĐI NGỦ' - BỂ BẠT TRỌNG TRUNG CHUYÊN SÂU:
    1. Quét cào video theo List từ khóa (keywords_list).
    2. Quét cào video theo List đối thủ TikTok (competitors_list).
    3. Tự động lưu tất cả clip cào được vào Kho Footage Gốc (VideoRaw).
    4. Sản xuất hàng loạt N video (video_count) theo độ dài chỉ định (duration_per_video).
    5. Với mỗi video thành phẩm: bốc ngẫu nhiên K video nguồn (sources_per_video) để cắt lát & xào trộn lách bản quyền.
    6. Lồng tiếng AI Edge-TTS, đóng gói Full Caption chuẩn SEO và 5 hashtags bắt buộc.
    """
    import re
    from apps.videos.models import VideoFlow, VideoRendered, VideoScript, VideoRaw

    flow_obj.status = VideoFlow.FlowStatus.CRAWLING
    flow_obj.log = f"🚀 KHỞI ĐỘNG FLOW ĐI NGỦ: Mục tiêu {flow_obj.video_count} video ({flow_obj.duration_per_video}s), trộn {flow_obj.sources_per_video} clip/video.\n"
    flow_obj.save()

    crawled = []

    # 1. Bóc tách và cào theo List Từ Khóa
    raw_kw = (flow_obj.keywords_list or "").strip()
    keywords = [k.strip() for k in re.split(r'[\r\n,;]+', raw_kw) if k.strip()]
    if not keywords and flow_obj.crawl_keyword:
        keywords = [flow_obj.crawl_keyword.strip()]

    if keywords and flow_obj.crawl_count > 0:
        per_kw_count = max(2, flow_obj.crawl_count // len(keywords)) if len(keywords) > 1 else flow_obj.crawl_count
        flow_obj.log += f"🔍 Cào video theo {len(keywords)} từ khóa: {', '.join(keywords[:4])}...\n"
        flow_obj.save()

        for kw in keywords:
            try:
                kw_crawled = crawl_niche_videos(kw, per_kw_count, inputs_dir)
                crawled.extend(kw_crawled)
                for cf in kw_crawled:
                    if os.path.exists(cf):
                        try:
                            rel_p = os.path.relpath(cf, settings.BASE_DIR / "media")
                            dur = get_duration(cf)
                            match_vid = re.search(r'tiktok_(\d+)', cf)
                            s_url = f"https://www.tiktok.com/@tiktok/video/{match_vid.group(1)}" if match_vid else ""
                            VideoRaw.objects.get_or_create(
                                file=rel_p,
                                defaults={
                                    "title": f"Crawl [{kw}] - {os.path.basename(cf)[:18]}",
                                    "duration": dur,
                                    "source_url": s_url
                                }
                            )
                        except Exception:
                            pass
            except Exception as e:
                flow_obj.log += f"⚠️ Lỗi khi cào từ khóa '{kw}': {str(e)}\n"
                flow_obj.save()

    # 2. Bóc tách và cào theo List Kênh Đối Thủ
    raw_comp = (flow_obj.competitors_list or "").strip()
    competitors = [c.strip() for c in re.split(r'[\r\n,;]+', raw_comp) if c.strip()]

    if competitors:
        per_comp_count = max(3, flow_obj.crawl_count // len(competitors)) if len(competitors) > 1 else flow_obj.crawl_count
        flow_obj.log += f"🎯 Cào video từ {len(competitors)} kênh đối thủ: {', '.join(competitors[:3])}...\n"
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
                            VideoRaw.objects.get_or_create(
                                file=rel_p,
                                defaults={
                                    "title": f"Đối thủ [{comp.split('/')[-1] if '/' in comp else comp}] - {os.path.basename(cf)[:18]}",
                                    "duration": dur,
                                    "source_url": s_url
                                }
                            )
                        except Exception:
                            pass
            except Exception as e:
                flow_obj.log += f"⚠️ Lỗi khi cào đối thủ '{comp}': {str(e)}\n"
                flow_obj.save()

    # 3. Gom footage từ kho (kết hợp video vừa cào + video được chọn + video có sẵn trong kho)
    if selected_video_ids:
        raw_qs = VideoRaw.objects.filter(id__in=selected_video_ids, is_active=True)
    else:
        raw_qs = VideoRaw.objects.filter(is_active=True)

    footage_paths = [v.file.path for v in raw_qs if v.file and os.path.exists(v.file.path)]
    all_footage = list(set(crawled + footage_paths))

    if not all_footage:
        flow_obj.status = VideoFlow.FlowStatus.FAILED
        flow_obj.log += "❌ Lỗi: Không tìm thấy clip nào trong kho để cắt ghép!\n"
        flow_obj.save()
        return

    flow_obj.log += f"📦 Đã chuẩn bị {len(all_footage)} clip nguyên liệu trong kho. Chuyển sang giai đoạn Render...\n"
    flow_obj.status = VideoFlow.FlowStatus.RENDERING
    flow_obj.save()

    # 4. Sản xuất video (độ dài chỉ định, mỗi video trộn ngẫu nhiên K video nguồn)
    target_sec = flow_obj.duration_per_video or DEFAULT_FLOW_DURATION
    sources_k = max(2, flow_obj.sources_per_video or 3)
    media_root = os.path.dirname(output_dir)
    audio_dir = os.path.join(media_root, "audio")
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)

    flow_prefix = str(flow_obj.id)[:6]
    for i in range(1, flow_obj.video_count + 1):
        try:
            # Chọn K video nguồn ngẫu nhiên cho video này
            if len(all_footage) >= sources_k:
                mix_sources = random.sample(all_footage, sources_k)
            else:
                mix_sources = all_footage

            # Lấy chủ đề phù hợp theo từ khóa hoặc chủ đề bạt 5 zem
            if keywords and len(keywords) > 0:
                cur_kw = keywords[(i - 1) % len(keywords)]
                topic = f"Bể bạt PVC 5 zem chuyên dụng {cur_kw} - {BRAND_NAME}"
            else:
                topic = GENERAL_VIDEO_TOPICS[(i - 1) % len(GENERAL_VIDEO_TOPICS)]

            # Sinh kịch bản voiceover đúng độ dài target_sec
            script_text = generate_gemini_script_with_brand(
                api_key=api_key,
                topic=topic,
                target_seconds=target_sec
            )

            script_obj = VideoScript.objects.create(
                topic=topic,
                target_duration=target_sec,
                target_words=len(script_text.split()),
                content=script_text
            )

            # Tạo giọng đọc AI Edge-TTS
            audio_name = f"flow_{flow_prefix}_{i}.mp3"
            audio_path = os.path.join(audio_dir, audio_name)
            generate_tts_audio(script_text, flow_obj.voice, audio_path)
            audio_dur = get_duration(audio_path)

            # Cắt trộn K video nguồn
            out_name = f"video_bebat_{flow_prefix}_{i}.mp4"
            out_path = os.path.join(output_dir, out_name)

            ok, msg, slices_cnt = remix_videos_to_tiktok_format(
                source_video_paths=mix_sources,
                audio_path=audio_path,
                target_duration=audio_dur,
                output_path=out_path
            )

            if ok:
                flow_caption = generate_tiktok_caption(topic)
                VideoRendered.objects.create(
                    title=f"[{BRAND_NAME}] {topic[:40]} ({audio_dur:.1f}s)",
                    script=script_obj,
                    file=f"outputs/{out_name}",
                    audio_file=f"audio/{audio_name}",
                    duration=audio_dur,
                    slices_count=slices_cnt,
                    voice_used=flow_obj.voice,
                    caption=flow_caption,
                    hashtags=DEFAULT_HASHTAGS
                )
                flow_obj.created_videos_count += 1
                flow_obj.log += f"✅ Đã cook Video #{i}/{flow_obj.video_count}: {topic[:35]} ({audio_dur:.1f}s, trộn từ {len(mix_sources)} clip, {slices_cnt} lát cắt)\n"
                flow_obj.save()
        except Exception as e:
            flow_obj.log += f"❌ Lỗi khi render video #{i}: {str(e)}\n"
            flow_obj.save()

    flow_obj.status = VideoFlow.FlowStatus.COMPLETED
    flow_obj.log += f"🎉 HOÀN THÀNH TOÀN BỘ FLOW! Đã xuất xưởng {flow_obj.created_videos_count}/{flow_obj.video_count} video chuẩn TikTok.\n"
    flow_obj.save()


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



def crawl_competitor_channel(channel_input: str, count: int, output_folder: str) -> List[str]:
    """
    Cào video từ kênh đối thủ bằng Playwright:
    - Quét danh sách video rộng (gấp 4 lần số lượng cần lấy).
    - Tự động bỏ qua các video đã có trong kho VideoRaw (chống trùng lặp).
    - CRAWL BÙ: Nếu video bị trùng hoặc tải lỗi, tự động duyệt tiếp các clip phía sau cho đến khi TẢI ĐỦ chỉ tiêu count mới dừng.
    """
    from apps.videos.models import VideoRaw
    os.makedirs(output_folder, exist_ok=True)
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
        target_seconds = int(job.params.get("target_seconds", 40))
        voice = job.params.get("voice", "vi-VN-NamMinhNeural")
        video_ids = job.params.get("video_ids", [])
        api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")

        # 1. Kịch bản Gemini chuẩn thương hiệu Trọng Trung & bạt 5 zem
        job.progress = 25
        job.progress_message = "AI Gemini đang sáng tác kịch bản chuẩn TikTok Shop & bạt 5 zem..."
        job.save(update_fields=["progress", "progress_message", "updated_at"])

        script_text = generate_gemini_script_with_brand(
            api_key=api_key,
            topic=topic,
            target_seconds=target_seconds
        )
        script_obj = VideoScript.objects.create(
            topic=topic or "Bể bạt Trọng Trung 5 zem nuôi thủy sản",
            target_duration=target_seconds,
            target_words=len(script_text.split()),
            content=script_text
        )

        # 2. Gom footage từ kho
        job.progress = 40
        job.progress_message = "Đang gom video nguyên liệu từ kho..."
        job.save(update_fields=["progress", "progress_message", "updated_at"])

        if video_ids:
            raw_videos = list(VideoRaw.objects.filter(id__in=video_ids, is_active=True))
        else:
            raw_videos = list(VideoRaw.objects.filter(is_active=True))

        raw_paths = [v.file.path for v in raw_videos if v.file and os.path.exists(v.file.path)]
        if not raw_paths:
            inp_dir = settings.BASE_DIR / "media" / "inputs"
            for r, _, files in os.walk(inp_dir):
                for f in files:
                    if f.endswith((".mp4", ".mov")):
                        raw_paths.append(os.path.join(r, f))

        if not raw_paths:
            raise ValueError("Không tìm thấy video footage nào trong kho để cắt ghép!")

        # 3. Audio Edge-TTS
        job.progress = 60
        job.progress_message = f"Đang tạo giọng đọc AI thuyết minh ({voice})..."
        job.save(update_fields=["progress", "progress_message", "updated_at"])

        audio_dir = settings.BASE_DIR / "media" / "audio"
        os.makedirs(audio_dir, exist_ok=True)
        temp_audio = os.path.join(audio_dir, f"voice_{int(time.time())}_{uuid.uuid4().hex[:6]}.mp3")
        generate_tts_audio(script_obj.content, voice, temp_audio)
        audio_duration = get_duration(temp_audio)

        # 4. Render Remix 9:16 (Lát cắt 4.0 - 7.0s mượt mà, không giật)
        job.progress = 75
        job.progress_message = "Đang băm lát 4-7s, xáo trộn cảnh & chuyển đổi chuẩn dọc 9:16..."
        job.save(update_fields=["progress", "progress_message", "updated_at"])

        out_dir = settings.BASE_DIR / "media" / "outputs"
        os.makedirs(out_dir, exist_ok=True)
        out_name = f"remix_tiktok_{int(time.time())}_{uuid.uuid4().hex[:6]}.mp4"
        out_path = os.path.join(out_dir, out_name)

        ok, msg, slices_cnt = remix_videos_to_tiktok_format(
            source_video_paths=raw_paths,
            audio_path=temp_audio,
            target_duration=audio_duration,
            output_path=out_path
        )

        if not ok:
            raise RuntimeError(f"Lỗi FFmpeg render: {msg}")

        caption_text = generate_tiktok_caption(script_obj.topic)
        rendered = VideoRendered.objects.create(
            script=script_obj,
            title=f"[Bể Bạt Trọng Trung] {script_obj.topic[:50]}",
            file=f"outputs/{out_name}",
            audio_file=os.path.relpath(temp_audio, settings.BASE_DIR / "media"),
            duration=audio_duration,
            slices_count=slices_cnt,
            voice_used=voice,
            caption=caption_text,
            hashtags=DEFAULT_HASHTAGS
        )

        job.status = VideoJob.Status.COMPLETED
        job.progress = 100
        job.progress_message = f"Hoàn thành xuất sắc! Đã ghép {slices_cnt} lát cắt mượt mà."
        job.result_data = {
            "rendered_id": str(rendered.id),
            "title": rendered.title,
            "duration": rendered.duration,
            "slices_count": rendered.slices_count,
            "file": f"http://localhost:8000/media/outputs/{out_name}",
            "file_url": f"http://localhost:8000/media/outputs/{out_name}",
            "caption": caption_text,
            "hashtags": DEFAULT_HASHTAGS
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
        inp_dir = str(settings.BASE_DIR / "media" / "inputs")
        os.makedirs(inp_dir, exist_ok=True)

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
            job.progress_message = f"Đang dùng Playwright quét toàn bộ video từ {label}..."
        else:
            target_input = job.params.get("keyword", "bể bạt nuôi lươn").strip()
            label = f"Từ khóa '{target_input}'"
            job.progress_message = f"Đang dùng Playwright quét trang tìm kiếm: {label}..."

        job.save(update_fields=["progress_message", "updated_at"])

        # 1. Quét danh sách video URLs mục tiêu ban đầu từ DUY NHẤT kênh/từ khóa này
        scraped_urls = scrape_tiktok_playwright(target_input, count=count)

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
                        v = VideoRaw.objects.create(
                            title=f"[{src_label}] Clip {os.path.basename(saved).rsplit('.', 1)[0]}",
                            file=rel_p,
                            duration=dur,
                            source_url=u
                        )
                        created_objs.append(str(v.id))
                except Exception:
                    continue

        # Duyệt qua các video của kênh chỉ định (CHỈ CÀO DUY NHẤT KÊNH NÀY)
        process_urls(scraped_urls, label)

        # 3. NẾU LÀ CHẾ ĐỘ TỪ KHÓA (keyword) VÀ CHƯA ĐỦ THÌ MỚI QUÉT THÊM
        if len(created_objs) < count and mode == "keyword":
            niche_fallback = crawl_niche_videos(target_input, count - len(created_objs), inp_dir)
            for ff in niche_fallback:
                if len(created_objs) >= count:
                    break
                if os.path.exists(ff):
                    rel_p = os.path.relpath(ff, settings.BASE_DIR / "media")
                    v = VideoRaw.objects.create(
                        title=f"[{label}] Clip {os.path.basename(ff)[:15]}",
                        file=rel_p,
                        duration=get_duration(ff)
                    )
                    created_objs.append(str(v.id))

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

        inp_dir = str(settings.BASE_DIR / "media" / "inputs")
        os.makedirs(inp_dir, exist_ok=True)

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
                downloaded_raws.append(v)
                raw_paths.append(saved_file)

            step_pct = 10 + int(((idx + 1) / total_urls) * 35)
            job.progress = min(step_pct, 45)
            job.progress_message = f"Đã tải & bóc logo {idx + 1}/{total_urls} video..."
            job.save(update_fields=["progress", "progress_message", "updated_at"])

        if not raw_paths:
            raise ValueError("Không tải được video nào hợp lệ từ danh sách link TikTok!")

        # 2. Sinh kịch bản & Audio
        job.progress = 55
        job.progress_message = "Đang tạo kịch bản thuyết minh bạt 5 zem Trọng Trung..."
        job.save(update_fields=["progress", "progress_message", "updated_at"])

        api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        script_text = generate_gemini_script_with_brand(
            api_key=api_key,
            topic=topic,
            target_seconds=target_seconds
        )

        script_obj = VideoScript.objects.create(
            topic=topic or "Bể bạt Trọng Trung 5 zem nuôi thủy sản (Từ link TikTok)",
            target_duration=target_seconds,
            target_words=len(script_text.split()),
            content=script_text
        )

        # 3. Audio Edge-TTS
        job.progress = 65
        job.progress_message = f"Đang tạo giọng đọc AI thuyết minh ({voice})..."
        job.save(update_fields=["progress", "progress_message", "updated_at"])

        audio_dir = settings.BASE_DIR / "media" / "audio"
        os.makedirs(audio_dir, exist_ok=True)
        temp_audio = os.path.join(audio_dir, f"voice_{int(time.time())}_{uuid.uuid4().hex[:6]}.mp3")
        generate_tts_audio(script_obj.content, voice, temp_audio)
        audio_duration = get_duration(temp_audio)

        # 4. Render Remix 9:16 từ chính các video vừa tải
        job.progress = 80
        job.progress_message = f"Đang cắt lát 4-7s từ {len(raw_paths)} video TikTok vừa tải & ghép hoàn thiện..."
        job.save(update_fields=["progress", "progress_message", "updated_at"])

        out_dir = settings.BASE_DIR / "media" / "outputs"
        os.makedirs(out_dir, exist_ok=True)
        out_name = f"remix_tiktok_{int(time.time())}_{uuid.uuid4().hex[:6]}.mp4"
        out_path = os.path.join(out_dir, out_name)

        ok, msg, slices_cnt = remix_videos_to_tiktok_format(
            source_video_paths=raw_paths,
            audio_path=temp_audio,
            target_duration=audio_duration,
            output_path=out_path
        )

        if not ok:
            raise RuntimeError(f"Lỗi FFmpeg render: {msg}")

        caption_text = generate_tiktok_caption(script_obj.topic)
        rendered = VideoRendered.objects.create(
            script=script_obj,
            title=f"[Bể Bạt Trọng Trung] {script_obj.topic[:50]}",
            file=f"outputs/{out_name}",
            audio_file=os.path.relpath(temp_audio, settings.BASE_DIR / "media"),
            duration=audio_duration,
            slices_count=slices_cnt,
            voice_used=voice,
            caption=caption_text,
            hashtags=DEFAULT_HASHTAGS
        )

        job.status = VideoJob.Status.COMPLETED
        job.progress = 100
        job.progress_message = f"Hoàn thành xuất sắc! Đã tải {len(raw_paths)} clip TikTok và băm ghép {slices_cnt} lát cắt."
        job.result_data = {
            "rendered_id": str(rendered.id),
            "title": rendered.title,
            "duration": rendered.duration,
            "slices_count": rendered.slices_count,
            "file": f"http://localhost:8000/media/outputs/{out_name}",
            "file_url": f"http://localhost:8000/media/outputs/{out_name}",
            "caption": caption_text,
            "hashtags": DEFAULT_HASHTAGS,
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



