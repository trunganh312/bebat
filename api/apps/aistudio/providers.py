"""Nơi gọi AI thật (apivn.vn, fal.ai) và bản giả lập chạy trên máy, không tốn tiền."""
import base64
import io
import os
import re
import subprocess
import time

import requests
from PIL import Image, ImageOps

from apps.core.ai_client import get_ffmpeg_bin
from apps.core.models import get_dynamic_constant

from .catalog import IMAGE_MODELS, VIDEO_MODELS

QUEUE_BASE = "https://queue.fal.run/"
APIVN_BASE = "https://apivn.vn/v1"
APIVN_KEY_NAME = "AI_STUDIO_APIVN_KEY"
POLL_SECONDS = 4
MAX_WAIT_SECONDS = 20 * 60
MAX_POLL_ERRORS = 15
MAX_DOWNLOAD_BYTES = 500 * 1024 * 1024
FRAME = (720, 1280)


class ProviderError(Exception):
    """AI từ chối hoặc báo lỗi: không có kết quả."""


class StillPending(Exception):
    """Yêu cầu đã gửi (có thể đã tính tiền) nhưng chưa lấy được kết quả; chạy lại sẽ lấy tiếp, không gửi mới."""


class Cancelled(Exception):
    pass


def fal_key() -> str:
    return os.getenv("FAL_KEY", "").strip()


def apivn_key() -> str:
    """Key riêng của AI Studio, nhập ngay trên trang; không dùng chung với key trộn video."""
    return str(get_dynamic_constant(APIVN_KEY_NAME, "") or "").strip()


def check_apivn_key(key: str) -> None:
    """Hỏi danh sách model bằng key này (không tốn tiền). Ném ProviderError nếu key không tạo được clip."""
    try:
        resp = requests.get(f"{APIVN_BASE}/models", timeout=20,
                            headers={"Authorization": f"Bearer {key}", "User-Agent": "BebatStudio/1.0"})
    except requests.RequestException:
        raise ProviderError("Không kết nối được apivn.vn để kiểm tra key. Kiểm tra mạng rồi lưu lại.")
    if resp.status_code in (401, 403):
        raise ProviderError("apivn.vn không nhận key này. Kiểm tra lại key đã chép đủ chưa.")
    try:
        available = {m.get("id") for m in resp.json()["data"]} if resp.ok else None
    except (ValueError, KeyError, TypeError, AttributeError):
        available = None
    if available is None:
        raise ProviderError("apivn.vn đang bận nên chưa kiểm tra được key. Hãy lưu lại sau ít phút.")
    if not available & {m["endpoint"] for m in VIDEO_MODELS.values() if m["provider"] == "apivn"}:
        raise ProviderError("Key này không có quyền dùng model tạo clip. Tạo key có nhóm Video trên apivn.vn.")


KEYS = {"apivn": apivn_key, "fal": fal_key}
PROVIDER_NAMES = {"apivn": "apivn.vn", "fal": "fal.ai"}


def is_ready(provider: str) -> bool:
    return bool(KEYS[provider]())


def model_of(node) -> dict:
    return (IMAGE_MODELS if node["type"] == "compose" else VIDEO_MODELS)[node["data"]["model"]]


def _headers() -> dict:
    return {"Authorization": f"Key {fal_key()}"}


def _data_uri(path: str) -> str:
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((1536, 1536))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=92)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def _error_text(resp) -> str:
    if resp.status_code in (401, 403):
        return "fal.ai từ chối key hoặc tài khoản hết số dư. Kiểm tra FAL_KEY và số dư trên fal.ai."
    try:
        detail = resp.json().get("detail")
        if isinstance(detail, list):
            detail = "; ".join(str(d.get("msg", d)) for d in detail)
    except (ValueError, AttributeError):
        detail = None
    return f"fal.ai báo lỗi {resp.status_code}: {str(detail or resp.text)[:300]}"


def build_request(node, input_paths) -> tuple:
    """Trả (endpoint, body) cho node compose hoặc video."""
    data = node["data"]
    if node["type"] == "compose":
        model = IMAGE_MODELS[data["model"]]
        body = {
            "prompt": data["prompt"],
            "image_urls": [_data_uri(p) for p in input_paths],
            "num_images": 1,
            "aspect_ratio": "9:16",
            "output_format": "png",
            **model["extra"],
        }
    else:
        model = VIDEO_MODELS[data["model"]]
        body = {
            "prompt": data["prompt"],
            model["image_field"]: _data_uri(input_paths[0]),
            "duration": model["duration_type"](data["duration"]),
            **model["extra"],
        }
    return model["endpoint"], body


def fal_submit(endpoint: str, body: dict) -> dict:
    # Không tự gửi lại khi lỗi mạng: yêu cầu có thể đã được nhận và tính tiền.
    try:
        resp = requests.post(QUEUE_BASE + endpoint, json=body, headers=_headers(), timeout=90)
    except requests.RequestException as e:
        raise ProviderError(f"Không gửi được yêu cầu tới fal.ai ({type(e).__name__}). Xem lịch sử trên fal.ai trước khi chạy lại.")
    if not resp.ok:
        raise ProviderError(_error_text(resp))
    info = resp.json()
    request = {k: info.get(k) or "" for k in ("request_id", "status_url", "response_url", "cancel_url")}
    # key chỉ được gửi tới đúng máy chủ hàng đợi của fal
    if not all(request[k].startswith(QUEUE_BASE) for k in ("status_url", "response_url")):
        raise ProviderError("fal.ai trả về địa chỉ theo dõi không hợp lệ.")
    return request


def fal_wait(request: dict, should_cancel, on_status) -> str:
    """Chờ kết quả, trả URL file."""
    deadline = time.time() + MAX_WAIT_SECONDS
    errors = 0
    while True:
        if should_cancel():
            if request.get("cancel_url", "").startswith(QUEUE_BASE):
                try:
                    requests.put(request["cancel_url"], headers=_headers(), timeout=20)
                except requests.RequestException:
                    pass
            raise Cancelled()
        if time.time() > deadline:
            raise StillPending("Chờ quá 20 phút. Bấm chạy lại để lấy tiếp kết quả, không bị tính tiền lần nữa.")
        try:
            resp = requests.get(request["status_url"], headers=_headers(), timeout=30)
            if resp.status_code >= 500 or resp.status_code == 429:
                raise requests.ConnectionError(str(resp.status_code))
        except requests.RequestException:
            errors += 1
            if errors >= MAX_POLL_ERRORS:
                raise StillPending("Mất kết nối tới fal.ai. Bấm chạy lại để lấy tiếp kết quả.")
            time.sleep(POLL_SECONDS)
            continue
        errors = 0
        if not resp.ok:
            raise ProviderError(_error_text(resp))
        info = resp.json()
        if info.get("status") == "COMPLETED":
            if info.get("error"):
                raise ProviderError(f"AI báo lỗi: {str(info['error'])[:300]}")
            break
        pos = info.get("queue_position")
        on_status(f"Đang xếp hàng (trước bạn {pos})" if info.get("status") == "IN_QUEUE" else "AI đang tạo...")
        time.sleep(POLL_SECONDS)

    try:
        resp = requests.get(request["response_url"], headers=_headers(), timeout=60)
    except requests.RequestException:
        raise StillPending("AI đã xong nhưng chưa tải được kết quả. Bấm chạy lại để lấy tiếp.")
    if resp.status_code >= 500:
        raise StillPending("AI đã xong nhưng fal.ai đang bận. Bấm chạy lại để lấy tiếp.")
    if not resp.ok:
        raise ProviderError(_error_text(resp))
    result = resp.json()
    images = result.get("images") or []
    url = (result.get("video") or {}).get("url") or (images[0].get("url") if images else "")
    if not url.startswith("https://"):
        raise ProviderError("AI không trả về file nào.")
    return url


def download(url: str, dest: str, headers=None) -> None:
    part = dest + ".part"
    try:
        with requests.get(url, stream=True, timeout=120, headers=headers) as resp:
            resp.raise_for_status()
            size = 0
            with open(part, "wb") as f:
                for chunk in resp.iter_content(1 << 20):
                    size += len(chunk)
                    if size > MAX_DOWNLOAD_BYTES:
                        raise ProviderError("File AI trả về quá lớn.")
                    f.write(chunk)
        os.replace(part, dest)
    except requests.RequestException:
        raise StillPending("Đã tạo xong nhưng tải file về bị lỗi. Bấm chạy lại để tải tiếp.")
    finally:
        if os.path.exists(part):
            os.remove(part)


# ---------------------------------------------------------------- apivn.vn

VIDEO_RULES = (
    " The product keeps exactly the same shape, colors and details as in the image and never deforms or morphs."
    " No new objects appear. Realistic hands. Realistic smartphone video, steady camera. No text on screen, no subtitles, no music."
)
SILENT_RULES = " Nobody speaks."
SPEECH_RULES = (
    " The person looks into the camera and speaks Vietnamese with a natural Northern Vietnamese (Hanoi) accent:"
    " a warm, friendly {voice}, relaxed tone, clear pronunciation, accurate lip sync, natural room tone only."
    ' The person says exactly this and nothing else: "{speech}"'
)
VOICES = {"nam": "middle-aged male voice, medium pitch, slightly husky", "nu": "adult female voice, medium pitch, gentle"}


def video_prompt(data) -> str:
    """Mô tả gửi cho AI tạo clip, kèm lời thoại nếu người trong clip nói."""
    speech = data.get("speech")
    if not speech:
        return data["prompt"] + VIDEO_RULES + SILENT_RULES
    return data["prompt"] + SPEECH_RULES.format(voice=VOICES[data["speaker"]], speech=speech.replace('"', "'")) + VIDEO_RULES


def _apivn_headers() -> dict:
    return {"Authorization": f"Bearer {apivn_key()}", "User-Agent": "BebatStudio/1.0"}


def _apivn_error(resp) -> str:
    try:
        error = resp.json().get("error")
        detail = error.get("message") if isinstance(error, dict) else error
    except (ValueError, AttributeError):
        detail = None
    detail = str(detail or resp.text)[:300]
    if resp.status_code == 401:
        return "apivn.vn từ chối key. Kiểm tra lại key đang dùng."
    if resp.status_code in (402, 403):
        return f"apivn.vn từ chối yêu cầu, thường do hết số dư: {detail}"
    if resp.status_code == 429:
        return "apivn.vn đang quá tải hoặc hết lượt dùng, hãy thử lại sau ít phút."
    return f"apivn.vn báo lỗi {resp.status_code}: {detail}"


def apivn_submit(node, input_paths) -> dict:
    # Không tự gửi lại khi lỗi mạng: yêu cầu có thể đã được nhận và tính tiền.
    body = {
        "model": model_of(node)["endpoint"],
        "prompt": video_prompt(node["data"]),
        "seconds": str(node["data"]["duration"]),
        "size": "720x1280",
        "input_reference": _data_uri(input_paths[0]),
    }
    try:
        resp = requests.post(f"{APIVN_BASE}/videos", json=body, headers=_apivn_headers(), timeout=120)
    except requests.RequestException as e:
        raise ProviderError(f"Không gửi được yêu cầu tới apivn.vn ({type(e).__name__}). Xem lịch sử trên apivn.vn trước khi chạy lại.")
    if not resp.ok:
        raise ProviderError(_apivn_error(resp))
    info = resp.json()
    request_id = str(info.get("id") or info.get("task_id") or "")
    if not re.fullmatch(r"[A-Za-z0-9_.:-]+", request_id):
        raise ProviderError("apivn.vn không trả về mã theo dõi video.")
    return {"provider": "apivn", "request_id": request_id}


def apivn_fetch(request: dict, dest: str, should_cancel, on_status) -> None:
    """Chờ clip rồi tải về."""
    url = f"{APIVN_BASE}/videos/{request['request_id']}"
    started, errors = time.time(), 0
    while True:
        if should_cancel():
            raise Cancelled()
        if time.time() - started > MAX_WAIT_SECONDS:
            raise StillPending("Chờ quá 20 phút. Bấm chạy lại để lấy tiếp kết quả, không bị tính tiền lần nữa.")
        try:
            resp = requests.get(url, headers=_apivn_headers(), timeout=30)
            if resp.status_code >= 500 or resp.status_code == 429:
                raise requests.ConnectionError(str(resp.status_code))
            info = resp.json() if resp.ok else {}
        except (requests.RequestException, ValueError):
            errors += 1
            if errors >= MAX_POLL_ERRORS:
                raise StillPending("Mất kết nối tới apivn.vn. Bấm chạy lại để lấy tiếp kết quả.")
            time.sleep(POLL_SECONDS)
            continue
        errors = 0
        if not resp.ok:
            raise StillPending(_apivn_error(resp) + " Bấm chạy lại để lấy tiếp.")
        status = info.get("status")
        if status in ("completed", "succeeded"):
            break
        if status in ("failed", "cancelled", "expired"):
            error = info.get("error")
            detail = error.get("message") if isinstance(error, dict) else error
            raise ProviderError(f"AI không tạo được clip: {str(detail or 'không rõ lý do')[:300]}. apivn.vn hoàn tiền cho clip lỗi.")
        on_status(f"AI đang quay, đã {int(time.time() - started) // 60} phút (thường 3 đến 8 phút)")
        time.sleep(POLL_SECONDS * 2)
    on_status("Đang tải clip về...")
    download(url + "/content", dest, headers=_apivn_headers())


def _reference_image(paths) -> bytes:
    """Một ảnh thì giữ nguyên; nhiều ảnh thì xếp cạnh nhau, vì apivn.vn chỉ nhận một ảnh tham chiếu."""
    images = []
    for p in paths:
        with Image.open(p) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
        if len(paths) == 1:
            im.thumbnail((1536, 1536))
        else:
            im = im.resize((max(1, round(im.width * 1024 / im.height)), 1024))
        images.append(im)
    gap = 40
    sheet = Image.new("RGB", (sum(i.width for i in images) + gap * (len(images) - 1), max(i.height for i in images)), "white")
    x = 0
    for im in images:
        sheet.paste(im, (x, 0))
        x += im.width + gap
    sheet.thumbnail((3072, 3072))
    buf = io.BytesIO()
    sheet.save(buf, "JPEG", quality=92)
    return buf.getvalue()


def apivn_image(node, input_paths, dest: str) -> None:
    """Tạo ảnh qua apivn.vn: gọi một lần là có kết quả ngay."""
    model = model_of(node)
    count = len(input_paths)
    prompt = node["data"]["prompt"]
    if count > 1:
        prompt = (f"Ảnh tham chiếu gồm {count} ảnh đặt cạnh nhau, tính từ trái sang phải là ảnh 1 đến ảnh {count}. "
                  f"Dùng chúng để tạo MỘT ảnh duy nhất, không chia khung, không xếp ảnh cạnh nhau.\n{prompt}")
    prompt += ("\nGiữ đúng hình dáng, màu sắc, chất liệu và chi tiết của sản phẩm trong ảnh tham chiếu. "
               "Không thêm bộ phận, phụ kiện hay đồ vật nào mà ảnh tham chiếu không có. "
               "Người và sản phẩm chung một ánh sáng, tay chạm thật vào sản phẩm, bàn tay đủ năm ngón. "
               "Ảnh chụp thật bằng điện thoại, khung dọc 9:16. Không có chữ, logo hay watermark.")
    reference = _reference_image(input_paths)
    try:
        resp = requests.post(
            f"{APIVN_BASE}/images/edits", timeout=240, headers=_apivn_headers(),
            data={"model": model["endpoint"], "prompt": prompt, "size": "1024x1536"},
            files={"image": ("anh.jpg", reference, "image/jpeg")})
    except requests.ConnectionError:
        raise ProviderError("Không kết nối được apivn.vn.")
    except requests.RequestException as e:
        raise ProviderError(f"apivn.vn không trả lời kịp ({type(e).__name__}). Hãy chạy lại.")
    if not resp.ok:
        raise ProviderError(_apivn_error(resp))
    try:
        item = (resp.json().get("data") or [{}])[0]
        encoded = item.get("b64_json") or (item.get("url") or "").partition("base64,")[2]
        with Image.open(io.BytesIO(base64.b64decode(encoded))) as im:
            ImageOps.fit(im.convert("RGB"), (min(im.width, im.height * 9 // 16), min(im.height, im.width * 16 // 9))).save(dest)
    except (ValueError, AttributeError, OSError):
        raise ProviderError("apivn.vn không trả về ảnh nào. Thử viết lại mô tả rồi chạy lại.")


# ---------------------------------------------------------------- cửa chung

def submit(node, input_paths) -> dict:
    """Gửi yêu cầu cho nơi làm theo hàng đợi, trả thông tin để theo dõi."""
    if model_of(node)["provider"] == "apivn":
        return apivn_submit(node, input_paths)
    return {"provider": "fal", **fal_submit(*build_request(node, input_paths))}


def is_queued(node) -> bool:
    """Nơi làm theo hàng đợi: gửi xong phải chờ, app tắt giữa chừng vẫn lấy lại được."""
    return node["type"] == "video" or model_of(node)["provider"] == "fal"


def fetch(request: dict, dest: str, should_cancel, on_status) -> None:
    if request.get("provider") == "apivn":
        apivn_fetch(request, dest, should_cancel, on_status)
    else:
        download(fal_wait(request, should_cancel, on_status), dest)


# ---------------------------------------------------------------- giả lập

def _mock_frame(paths) -> Image.Image:
    with Image.open(paths[0]) as im:
        canvas = ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), FRAME)
    for i, p in enumerate(paths[1:4]):
        with Image.open(p) as im:
            small = ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), (220, 300))
        canvas.paste(small, (20 + i * 235, FRAME[1] - 330))
    return canvas


def mock_generate(node, input_paths, dest: str) -> None:
    if node["type"] == "compose":
        _mock_frame(input_paths).save(dest)
        return
    still = dest + ".png"
    try:
        _mock_frame(input_paths).save(still)
        frames = node["data"]["duration"] * 24
        subprocess.run(
            [get_ffmpeg_bin(), "-y", "-i", still,
             "-vf", f"zoompan=z='1+0.15*on/{frames}':d={frames}:s={FRAME[0]}x{FRAME[1]}:fps=24",
             "-frames:v", str(frames), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", dest],
            check=True, capture_output=True,
        )
    finally:
        if os.path.exists(still):
            os.remove(still)
