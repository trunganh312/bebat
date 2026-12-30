"""
Tạo ẢNH BÌA (9:16, 1080x1920) cho TikTok / Shopee từ KHUNG HÌNH THẬT đẹp nhất của chính video:
- Chọn khung: lấy mẫu nhiều khung, chấm điểm độ nét / độ sáng / tương phản / độ rực màu (không dùng AI sinh ảnh nên 100% hình thật).
- Dựng mẫu thương hiệu GIỐNG NHAU cho cả shop để lưới video trên trang cá nhân TikTok đồng bộ:
  viền màu thương hiệu, hook to ở vùng giữa-trên, dải chân (tên shop + câu kêu gọi) che luôn vùng phụ đề trong video.
- Vùng quan trọng nằm trong khung giữa 3:4 vì lưới TikTok cắt trên/dưới.
"""
import os
import re
import shutil
import subprocess
import tempfile
import logging
from typing import List, Optional, Tuple

from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)

W, H = 1080, 1920
SAMPLE_COUNT = 28  # lấy mẫu dày để có nhiều khung không dính phụ đề


def _find_bold_font() -> str:
    from apps.videos.services import get_system_bold_font
    return get_system_bold_font()


def _hex_to_rgb(value: str, default=(255, 230, 0)) -> Tuple[int, int, int]:
    m = re.match(r"^#?([0-9a-fA-F]{6})", (value or "").strip())
    if not m:
        return default
    h = m.group(1)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _extract_frame(video_path: str, t: float, out_path: str, width: int = 0) -> bool:
    from apps.core.ai_client import get_ffmpeg_bin
    cmd = [get_ffmpeg_bin(), "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", video_path, "-frames:v", "1", "-q:v", "2"]
    if width:
        cmd += ["-vf", f"scale={width}:-2"]
    cmd.append(out_path)
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        return os.path.exists(out_path) and os.path.getsize(out_path) > 0
    except Exception as e:
        logger.warning(f"Không trích được khung hình tại {t:.1f}s: {e}")
        return False


def _score_frame(img_path: str) -> Tuple[float, float, float, float]:
    """Trả (độ nét thô, điểm chất lượng phụ không gồm độ nét, tỉ lệ pixel giống chữ phụ đề ở vùng phụ đề)."""
    import numpy as np
    from PIL import Image

    img = Image.open(img_path).convert("RGB")
    arr = np.asarray(img, dtype="float32")
    h, w, _ = arr.shape
    y0, y1 = int(h * 0.12), int(h * 0.72)  # vùng trung tâm (nơi thường có sản phẩm)
    center = arr[y0:y1, int(w * 0.08):int(w * 0.92)]
    gray = center.mean(axis=2)

    lap = (4 * gray[1:-1, 1:-1] - gray[:-2, 1:-1] - gray[2:, 1:-1] - gray[1:-1, :-2] - gray[1:-1, 2:])
    sharp = float(lap.var())

    bright = float(gray.mean())
    bright_score = max(0.0, 1.0 - abs(bright - 125.0) / 125.0)
    contrast_score = min(1.0, float(gray.std()) / 64.0)

    r, g, b = center[..., 0], center[..., 1], center[..., 2]
    rg, yb = r - g, 0.5 * (r + g) - b
    colorful = (float(np.sqrt(rg.std() ** 2 + yb.std() ** 2)) + 0.3 * float(np.sqrt(rg.mean() ** 2 + yb.mean() ** 2))) / 80.0
    colorful_score = min(1.0, colorful)

    other = 0.30 * bright_score + 0.25 * contrast_score + 0.45 * colorful_score

    # phụ đề cháy sẵn trong video (trắng / vàng karaoke) nằm quanh 62%-82% chiều cao
    band = arr[int(h * 0.62):int(h * 0.82)]
    white = (band[..., 0] > 225) & (band[..., 1] > 225) & (band[..., 2] > 225)
    yellow = (band[..., 0] > 225) & (band[..., 1] > 190) & (band[..., 2] < 120)
    sub_ratio = float((white | yellow).mean())

    # chữ in sẵn trong cảnh quay ở VÙNG ĐẶT HOOK (42% phía trên): chữ vàng/trắng có viền tối bao quanh -> sẽ đè lên hook
    top = arr[: int(h * 0.42)]
    tr, tg, tb = top[..., 0], top[..., 1], top[..., 2]
    glyph = (((tr > 150) & (tg > 150) & (tb < 110) & (abs(tr - tg) < 70)) | ((tr > 220) & (tg > 220) & (tb > 220)))
    dark = (tr < 60) & (tg < 60) & (tb < 60)
    near_dark = (np.roll(dark, 1, 0) | np.roll(dark, -1, 0) | np.roll(dark, 1, 1) | np.roll(dark, -1, 1) | np.roll(dark, 2, 1) | np.roll(dark, -2, 1))
    text_like = glyph & near_dark
    top_text = float(text_like.mean()) if (text_like.mean(axis=1) > 0.03).sum() > 5 else float(text_like.mean()) * 0.1
    return sharp, other, sub_ratio, top_text


def pick_best_frame(video_path: str, duration: float, work_dir: str) -> Optional[Tuple[float, str]]:
    """Lấy mẫu nhiều khung hình, trả (giây, đường dẫn ảnh full-res) của khung đẹp nhất."""
    if duration <= 1.0:
        times = [max(0.0, duration / 2)]
    else:
        lo, hi = max(0.8, duration * 0.08), duration * 0.93
        step = (hi - lo) / max(1, SAMPLE_COUNT - 1)
        times = [min(lo + i * step, duration - 0.3) for i in range(SAMPLE_COUNT)]

    scored: List[Tuple[float, float, float, float, bool, float]] = []  # (t, sharp, other, sub_ratio, has_text, top_text)
    for i, t in enumerate(times):
        small = os.path.join(work_dir, f"s_{i}.jpg")
        if not _extract_frame(video_path, t, small, width=540):
            continue
        try:
            sharp, other, sub_ratio, top_text = _score_frame(small)
            # dùng lại bộ quét chữ cục bộ của app: khung có chữ in sẵn trong cảnh quay / watermark bị loại
            has_text = False
            try:
                from apps.videos.scene_inspector import _analyze_frames_local_vision
                has_text = bool(_analyze_frames_local_vision([(t, small)]).get("has_text"))
            except Exception:
                pass
            scored.append((t, sharp, other, sub_ratio, has_text, top_text))
        except Exception as e:
            logger.warning(f"Chấm điểm khung hình lỗi: {e}")
    if not scored:
        return None

    max_sharp = max(x[1] for x in scored) or 1.0
    # khung dính phụ đề bị phạt nặng; nếu mọi khung đều có phụ đề thì chọn khung ít chữ nhất
    best_t = max(scored, key=lambda x: 0.45 * (x[1] / max_sharp) + 0.55 * x[2] - (1.5 if x[3] > 0.004 else 0.0) - 20.0 * x[3] - (1.2 if x[4] else 0.0) - (1.5 if x[5] > 0.004 else 0.0) - 15.0 * x[5])[0]
    clean_count = sum(1 for x in scored if not x[4] and x[3] <= 0.004 and x[5] <= 0.004)
    logger.info(f"Ảnh bìa: {len(scored)} khung mẫu, {clean_count} khung sạch chữ")
    full = os.path.join(work_dir, "best.jpg")
    if not _extract_frame(video_path, best_t, full):
        return None
    return best_t, full


def _wrap_lines(draw, text: str, font, max_width: int, max_lines: int = 3) -> List[str]:
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        test = (cur + " " + w_).strip()
        if draw.textlength(test, font=font) <= max_width or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines if len(lines) <= max_lines else lines[:max_lines - 1] + [" ".join(lines[max_lines - 1:])]




# ---------------------------------------------------------------------------------------------
# FONT CHỮ: liệt kê font hệ thống HIỂN THỊ ĐƯỢC TIẾNG VIỆT + font người dùng tự tải lên (media/fonts/)
# ---------------------------------------------------------------------------------------------
_VI_TEST = "ẠẢẤẦẨẪẬĂẰẮẲẴẶỆỂỄỈỊỒỔỖỘỚỜỞỠỢƯỨỪỬỮỰỲỴỶỸĐ"
_SYSTEM_FONT_CANDIDATES = [
    # (id, tên hiển thị, [đường dẫn ứng viên theo hệ điều hành])
    ("arial", "Arial Đậm", ["C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", "/Library/Fonts/Arial Bold.ttf"]),
    ("segoe", "Segoe UI Đậm", ["C:/Windows/Fonts/segoeuib.ttf"]),
    ("tahoma", "Tahoma Đậm", ["C:/Windows/Fonts/tahomabd.ttf"]),
    ("verdana", "Verdana Đậm", ["C:/Windows/Fonts/verdanab.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]),
    ("trebuchet", "Trebuchet Đậm", ["C:/Windows/Fonts/trebucbd.ttf"]),
    ("times", "Times New Roman Đậm (có chân)", ["C:/Windows/Fonts/timesbd.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]),
    ("georgia", "Georgia Đậm (có chân)", ["C:/Windows/Fonts/georgiab.ttf"]),
    ("impact", "Impact (nén, mạnh)", ["C:/Windows/Fonts/impact.ttf"]),
    ("noto", "Noto Sans Đậm", ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"]),
    ("dejavu", "DejaVu Sans Đậm", ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]),
    ("liberation_mono", "Liberation Mono Đậm", ["/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"]),
]
_font_cache: dict = {}


def _supports_vietnamese(path: str) -> bool:
    """Font có vẽ được tiếng Việt không: so hình vẽ từng ký tự có dấu với ký tự 'không có trong font' (ô vuông thiếu glyph)."""
    if path in _font_cache:
        return _font_cache[path]
    ok = False
    try:
        from PIL import Image, ImageDraw, ImageFont
        f = ImageFont.truetype(path, 48)

        def sig(ch):
            im = Image.new("L", (96, 96), 0)
            ImageDraw.Draw(im).text((8, 8), ch, font=f, fill=255)
            return im.tobytes()

        missing = sig("\uFFFF")
        blank = Image.new("L", (96, 96), 0).tobytes()
        good = sum(1 for ch in _VI_TEST if sig(ch) not in (missing, blank))
        ok = good >= int(len(_VI_TEST) * 0.95)
    except Exception:
        ok = False
    _font_cache[path] = ok
    return ok


def custom_fonts_dir() -> str:
    d = os.path.join(str(settings.MEDIA_ROOT), "fonts")
    os.makedirs(d, exist_ok=True)
    return d


def list_cover_fonts() -> List[dict]:
    """Danh sách font dùng được: [{id, label, path, custom}]. Chỉ giữ font hiển thị được tiếng Việt."""
    out = []
    for fid, label, paths in _SYSTEM_FONT_CANDIDATES:
        for pth in paths:
            if os.path.exists(pth) and _supports_vietnamese(pth):
                out.append({"id": fid, "label": label, "path": pth, "custom": False})
                break
    try:
        for fn in sorted(os.listdir(custom_fonts_dir())):
            if fn.lower().endswith((".ttf", ".otf")):
                pth = os.path.join(custom_fonts_dir(), fn)
                if _supports_vietnamese(pth):
                    out.append({"id": f"custom:{fn}", "label": f"{os.path.splitext(fn)[0]} (tải lên)", "path": pth, "custom": True})
    except Exception:
        pass
    return out


def resolve_font_path(font_id: str = "") -> str:
    fonts = list_cover_fonts()
    for f in fonts:
        if f["id"] == font_id:
            return f["path"]
    return fonts[0]["path"] if fonts else _find_bold_font()


# ---------------------------------------------------------------------------------------------
# KIỂU ẢNH BÌA: mẫu có sẵn + tùy chỉnh tự do (lưu ở BrandProfile.cover_style, mỗi shop 1 kiểu)
# ---------------------------------------------------------------------------------------------
PRESETS = {
    "vang_dam": {"label": "Vàng đậm (mặc định)", "brand_color": "#FFE600", "hook_color": "#FFE600", "band_text_color": "#141414",
                 "show_border": True, "show_band": True, "band_position": "bottom", "hook_position": "upper", "hook_size": "m", "shade": 55},
    "trang_sach": {"label": "Trắng sạch", "brand_color": "#FFFFFF", "hook_color": "#FFFFFF", "band_text_color": "#141414",
                   "show_border": True, "show_band": True, "band_position": "bottom", "hook_position": "upper", "hook_size": "m", "shade": 60},
    "do_khuyen_mai": {"label": "Đỏ khuyến mãi", "brand_color": "#E5252A", "hook_color": "#FFFFFF", "band_text_color": "#FFFFFF",
                      "show_border": True, "show_band": True, "band_position": "bottom", "hook_position": "upper", "hook_size": "l", "shade": 55},
    "xanh_tin_cay": {"label": "Xanh uy tín", "brand_color": "#0A84FF", "hook_color": "#FFFFFF", "band_text_color": "#FFFFFF",
                     "show_border": True, "show_band": True, "band_position": "bottom", "hook_position": "upper", "hook_size": "m", "shade": 55},
    "hong_pop": {"label": "Hồng nổi bật", "brand_color": "#FF3B7F", "hook_color": "#FFFFFF", "band_text_color": "#FFFFFF",
                 "show_border": True, "show_band": True, "band_position": "bottom", "hook_position": "center", "hook_size": "l", "shade": 50},
    "toi_chuyen_nghiep": {"label": "Tối chuyên nghiệp", "brand_color": "#1B1F2A", "hook_color": "#FFD60A", "band_text_color": "#FFD60A",
                          "show_border": False, "show_band": True, "band_position": "bottom", "hook_position": "upper", "hook_size": "m", "shade": 65},
    "toi_gian": {"label": "Tối giản (chỉ chữ hook)", "brand_color": "#FFFFFF", "hook_color": "#FFFFFF", "band_text_color": "#141414",
                 "show_border": False, "show_band": False, "band_position": "bottom", "hook_position": "lower", "hook_size": "m", "shade": 70},
}
DEFAULT_STYLE = dict(
    PRESETS["vang_dam"], preset="vang_dam", show_shop_name=True, shop_name_text="", cta_text="BẤM GIỎ HÀNG NHẬN ƯU ĐÃI",
    hook_font="", hook_size_px=120, hook_stroke_px=11, hook_uppercase=True, hook_line_max=3,
    band_font="", band_title_size=74, band_sub_size=52,
)
HOOK_SIZES = {"s": 96, "m": 120, "l": 144}
HOOK_Y = {"upper": 470, "center": 760, "lower": 1080}


def resolve_style(profile=None, overrides: Optional[dict] = None) -> dict:
    """Gộp: mặc định -> mẫu đã chọn -> tùy chỉnh đã lưu của shop -> overrides (xem trước)."""
    saved = dict(getattr(profile, "cover_style", None) or {}) if profile is not None else {}
    if overrides:
        saved.update(overrides)
    st = dict(DEFAULT_STYLE)
    # tương thích cấu hình cũ (2 trường riêng)
    if profile is not None:
        if getattr(profile, "cover_brand_color", ""):
            st["brand_color"] = profile.cover_brand_color
            st["hook_color"] = profile.cover_brand_color
        if getattr(profile, "cover_cta_text", None) is not None:
            st["cta_text"] = profile.cover_cta_text
    preset = saved.get("preset")
    if preset in PRESETS:
        st.update(PRESETS[preset])
        st["preset"] = preset
    for k, v in saved.items():
        if k in DEFAULT_STYLE or k in ("preset",):
            st[k] = v
    st["hook_position"] = st.get("hook_position") if st.get("hook_position") in HOOK_Y else "upper"
    st["hook_size"] = st.get("hook_size") if st.get("hook_size") in HOOK_SIZES else "m"
    st["band_position"] = "top" if st.get("band_position") == "top" else "bottom"
    try:
        st["shade"] = max(0, min(100, int(st.get("shade", 55))))
    except Exception:
        st["shade"] = 55
    def _num(key, lo, hi, default):
        try:
            st[key] = max(lo, min(hi, int(float(st.get(key, default)))))
        except Exception:
            st[key] = default
    # cỡ chữ hook: ưu tiên số px tự nhập; nếu chỉ chọn s/m/l thì quy đổi
    if "hook_size_px" not in saved and st.get("hook_size") in HOOK_SIZES:
        st["hook_size_px"] = HOOK_SIZES[st["hook_size"]]
    _num("hook_size_px", 40, 240, 120)
    _num("hook_stroke_px", 0, 24, 11)
    _num("hook_line_max", 1, 5, 3)
    _num("band_title_size", 28, 140, 74)
    _num("band_sub_size", 20, 110, 52)
    st["hook_uppercase"] = bool(st.get("hook_uppercase", True))
    return st


def compose_cover(frame_path: str, out_path: str, hook_text: str = "", shop_name: str = "",
                  cta_text: str = None, brand_color: str = None, style: Optional[dict] = None) -> str:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFont

    st = dict(style or resolve_style())
    if brand_color:
        st["brand_color"] = brand_color
    if cta_text is not None:
        st["cta_text"] = cta_text
    brand = _hex_to_rgb(st["brand_color"])
    hook_rgb = _hex_to_rgb(st.get("hook_color") or st["brand_color"])
    band_text_rgb = _hex_to_rgb(st.get("band_text_color") or "#141414", (20, 20, 20))
    hook_font_path = resolve_font_path(st.get("hook_font") or "")
    band_font_path = resolve_font_path(st.get("band_font") or st.get("hook_font") or "")

    base = Image.open(frame_path).convert("RGB")
    # phủ kín khung 1080x1920 (cắt đều hai bên nếu lệch tỉ lệ)
    scale = max(W / base.width, H / base.height)
    base = base.resize((int(base.width * scale) + 1, int(base.height * scale) + 1), Image.LANCZOS)
    left, top = (base.width - W) // 2, (base.height - H) // 2
    base = base.crop((left, top, left + W, top + H))
    base = ImageEnhance.Contrast(base).enhance(1.08)
    base = ImageEnhance.Color(base).enhance(1.12)
    base = ImageEnhance.Sharpness(base).enhance(1.15)

    canvas = base.convert("RGBA")

    # lớp tối dần để chữ hook nổi bật (độ đậm do shop chỉnh)
    shade_max = int(255 * st["shade"] / 100 * 0.45)
    if shade_max > 0:
        shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shade)
        top_hook = st["hook_position"] == "upper"
        for y in range(0, 1000):
            alpha = int(shade_max * (1 - y / 1000) ** 1.6)
            sd.line([(0, y if top_hook else H - 1 - y), (W, y if top_hook else H - 1 - y)], fill=(0, 0, 0, alpha))
        if st["hook_position"] == "center":
            for y in range(560, 960):
                a_ = int(shade_max * 0.8 * (1 - abs(y - 760) / 200))
                if a_ > 0:
                    sd.line([(0, y), (W, y)], fill=(0, 0, 0, a_))
        canvas = Image.alpha_composite(canvas, shade)

    d = ImageDraw.Draw(canvas)

    def font(size, kind="hook"):
        fp = hook_font_path if kind == "hook" else band_font_path
        return ImageFont.truetype(fp, size) if fp else ImageFont.load_default()

    # --- HOOK (nằm trong khung giữa 3:4 của lưới trang cá nhân)
    hook = re.sub(r"\s+", " ", (hook_text or "").strip())
    if st.get("hook_uppercase", True):
        hook = hook.upper()
    if hook:
        max_lines = st["hook_line_max"]
        size = st["hook_size_px"]
        while size > 40:
            f = font(size)
            lines = _wrap_lines(d, hook, f, W - 200, max_lines)
            if all(d.textlength(l, font=f) <= W - 160 for l in lines) and len(lines) <= max_lines:
                break
            size -= 4
        f = font(size)
        lines = _wrap_lines(d, hook, f, W - 200, max_lines)
        line_h = int(size * 1.18)
        block_h = line_h * len(lines)
        y = HOOK_Y[st["hook_position"]] - block_h // 2
        stroke = int(round(st["hook_stroke_px"] * size / max(1, st["hook_size_px"])))
        outline = (0, 0, 0, 255)
        for ln in lines:
            tw = d.textlength(ln, font=f)
            d.text(((W - tw) / 2, y), ln, font=f, fill=hook_rgb + (255,), stroke_width=stroke, stroke_fill=outline)
            y += line_h

    # --- DẢI CHÂN / DẢI ĐẦU (che phụ đề cháy sẵn trong video khi ở chân): tên shop + câu kêu gọi
    if st.get("show_band", True):
        shop = ((st.get("shop_name_text") or shop_name) if st.get("show_shop_name", True) else "").strip().upper()
        cta = (st.get("cta_text") or "").strip().upper()
        if shop or cta:
            band_h = max(220, int((int(st["band_title_size"]) * 1.25 + 14 if shop else 0) + (int(st["band_sub_size"]) * 1.25 if cta else 0)) + 70)
            band_top, band_bottom = (1380, 1380 + band_h) if st["band_position"] == "bottom" else (260, 260 + band_h)
            band = Image.new("RGBA", (W, band_bottom - band_top), brand + (255,))
            canvas.alpha_composite(band, (0, band_top))
            d = ImageDraw.Draw(canvas)
            text_fill = band_text_rgb + (255,)
            title_sz, sub_sz = st["band_title_size"], st["band_sub_size"]
            total_h = (int(title_sz * 1.25) + 14 if shop else 0) + (int(sub_sz * 1.25) if cta else 0)
            cy = band_top + max(24, ((band_bottom - band_top) - total_h) // 2 - 6)
            if shop:
                fs = title_sz
                fshop = font(fs, "band")
                while d.textlength(shop, font=fshop) > W - 140 and fs > 24:
                    fs -= 4
                    fshop = font(fs, "band")
                d.text(((W - d.textlength(shop, font=fshop)) / 2, cy), shop, font=fshop, fill=text_fill)
                cy += int(fs * 1.25) + 14
            if cta:
                fs = sub_sz
                fcta = font(fs, "band")
                while d.textlength(cta, font=fcta) > W - 160 and fs > 20:
                    fs -= 3
                    fcta = font(fs, "band")
                d.text(((W - d.textlength(cta, font=fcta)) / 2, cy), cta, font=fcta, fill=text_fill)

    # --- VIỀN thương hiệu (giống nhau ở mọi ảnh bìa)
    if st.get("show_border", True):
        d = ImageDraw.Draw(canvas)
        d.rectangle([0, 0, W - 1, H - 1], outline=brand + (255,), width=18)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    canvas.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)
    return out_path


def generate_cover_for_rendered(rendered, hook_text: str = "", profile=None, save: bool = True, style_overrides: Optional[dict] = None) -> Optional[str]:
    """Tạo ảnh bìa cho 1 VideoRendered, lưu vào media/covers/<ngày>/ và gán vào rendered.cover_image. Trả đường dẫn tương đối."""
    video_path = rendered.file.path
    if not os.path.exists(video_path):
        return None
    profile = profile or rendered.profile
    shop = (getattr(profile, "name", "") or "").strip()
    style = resolve_style(profile, style_overrides)

    hook = (hook_text or "").strip()
    if not hook:
        # tách phần hook từ tiêu đề "[Shop] Hook (35.0s)"
        hook = re.sub(r"^\[[^\]]*\]\s*", "", rendered.title or "")
        hook = re.sub(r"\s*\(\d+(\.\d+)?s\)\s*$", "", hook).strip()

    work = tempfile.mkdtemp(prefix="bebat_cover_")
    try:
        picked = pick_best_frame(video_path, float(rendered.duration or 0) or 20.0, work)
        if not picked:
            return None
        t, frame = picked
        from apps.videos.storage_paths import daily_rel_dir
        rel = f"{daily_rel_dir(profile, 'covers')}/cover_{str(rendered.id)[:8]}.jpg"
        out_abs = os.path.join(str(settings.MEDIA_ROOT), rel)
        compose_cover(frame, out_abs, hook_text=hook, shop_name=shop, style=style)
        # lưu khung hình gốc (chưa dựng) để xem trước kiểu ảnh bìa nhanh về sau
        try:
            sample_rel = f"covers/_frames/{str(rendered.id)[:8]}.jpg"
            sample_abs = os.path.join(str(settings.MEDIA_ROOT), sample_rel)
            os.makedirs(os.path.dirname(sample_abs), exist_ok=True)
            shutil.copy(frame, sample_abs)
        except Exception:
            pass
        logger.info(f"Đã tạo ảnh bìa từ khung hình {t:.1f}s: {rel}")
        if save:
            rendered.cover_image = rel
            rendered.cover_frame_time = float(t)
            rendered.save(update_fields=["cover_image", "cover_frame_time", "updated_at"])
        return rel
    except Exception as e:
        logger.error(f"Lỗi tạo ảnh bìa: {e}", exc_info=True)
        return None
    finally:
        shutil.rmtree(work, ignore_errors=True)


def render_style_preview(profile, style_overrides: Optional[dict], hook_text: str = "") -> Optional[bytes]:
    """Dựng ảnh bìa xem trước (JPEG bytes) từ khung hình thật gần nhất của shop; chưa có video thì dùng ảnh mẫu."""
    from PIL import Image, ImageDraw
    from apps.videos.models import VideoRendered

    frames_dir = os.path.join(str(settings.MEDIA_ROOT), "covers", "_frames")
    sample = None
    qs = VideoRendered.objects.filter(profile=profile).order_by("-created_at")[:20] if profile is not None else []
    for v in qs:
        cand = os.path.join(frames_dir, f"{str(v.id)[:8]}.jpg")
        if os.path.exists(cand):
            sample = cand
            break

    work = tempfile.mkdtemp(prefix="bebat_cover_prev_")
    try:
        if not sample:
            # ảnh mẫu trung tính (chưa có video nào của shop)
            img = Image.new("RGB", (W, H), (70, 110, 80))
            dr = ImageDraw.Draw(img)
            for yy in range(H):
                c = int(60 + 90 * yy / H)
                dr.line([(0, yy), (W, yy)], fill=(c // 2, c, c // 2 + 20))
            sample = os.path.join(work, "sample.jpg")
            img.save(sample, "JPEG", quality=90)
        out = os.path.join(work, "preview.jpg")
        style = resolve_style(profile, style_overrides)
        shop = (getattr(profile, "name", "") or "Tên Shop Của Bạn").strip()
        compose_cover(sample, out, hook_text=hook_text or "HOOK GIẬT TÍT CỦA VIDEO", shop_name=shop, style=style)
        with open(out, "rb") as f:
            return f.read()
    except Exception as e:
        logger.error(f"Lỗi dựng xem trước ảnh bìa: {e}", exc_info=True)
        return None
    finally:
        shutil.rmtree(work, ignore_errors=True)


def maybe_generate_cover(rendered, enabled: bool = True, hook_text: str = "", profile=None):
    """Gọi sau khi dựng xong video; KHÔNG bao giờ làm hỏng việc dựng video nếu tạo bìa lỗi."""
    if not enabled:
        return None
    try:
        return generate_cover_for_rendered(rendered, hook_text=hook_text, profile=profile)
    except Exception as e:
        logger.error(f"maybe_generate_cover: {e}", exc_info=True)
        return None
