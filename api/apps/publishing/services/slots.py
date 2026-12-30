"""
Chế độ đăng theo KHUNG GIỜ của Shop: bấm đăng -> tự tìm khung giờ trống gần nhất.
- Mỗi khung giờ nhận 1 video / ngày (đã có bài hẹn vào đúng khung đó = "đầy").
- Hôm nay khung nào còn trống (và đủ xa hiện tại) thì đăng vào khung đó; hết thì sang khung kế tiếp, rồi sang ngày mai...
"""
import re
import datetime
from typing import List, Optional

from django.utils import timezone

# TikTok yêu cầu giờ hẹn cách hiện tại tối thiểu ~15 phút (và tối đa 30 ngày) -> chừa dư 20 phút
MIN_LEAD_MINUTES = 20
MAX_DAYS_AHEAD = 28
_TIME_RE = re.compile(r"^([01]?\d|2[0-3]):([0-5]\d)$")


def normalize_slots(raw) -> List[str]:
    """Chuẩn hóa danh sách khung giờ -> ['01:00','02:00',...] không trùng, sắp xếp tăng dần. Bỏ giá trị sai định dạng."""
    out = set()
    for item in raw or []:
        m = _TIME_RE.match(str(item).strip())
        if m:
            # TikTok chỉ cho chọn phút theo bước 5 -> làm tròn để khung giờ luôn khớp 100% với ô chọn của TikTok
            total = min(int(m.group(1)) * 60 + round(int(m.group(2)) / 5) * 5, 23 * 60 + 55)
            out.add(f"{total // 60:02d}:{total % 60:02d}")
    return sorted(out)


def _occupied_keys(profile, since: datetime.datetime, platforms=None) -> set:
    """
    Tập (ngày, 'HH:MM') theo giờ địa phương đã có bài hẹn/đăng của shop.
    Khung giờ tính RIÊNG TỪNG KÊNH: chỉ bài cùng kênh mới chiếm khung (TikTok đã dùng 19:30 không chặn Shopee 19:30).
    Bài thất bại (hoặc kênh đó trong bài bị lỗi) không chiếm khung.
    """
    from apps.publishing.models import PublishingTask

    wanted = {str(p).upper() for p in (platforms or [])}
    qs = PublishingTask.objects.filter(profile=profile, scheduled_at__gte=since).exclude(
        status=PublishingTask.TaskStatus.FAILED
    )
    keys = set()
    for task in qs.only("scheduled_at", "target_platforms", "platform_results"):
        if wanted:
            results = task.platform_results or {}
            used = {
                str(pl).upper()
                for pl in (task.target_platforms or [])
                if (results.get(pl) or {}).get("success") is not False
            }
            if not (used & wanted):
                continue
        local = timezone.localtime(task.scheduled_at)
        keys.add((local.date(), local.strftime("%H:%M")))
    return keys


def compute_next_slot(profile, now: Optional[datetime.datetime] = None, platforms=None) -> Optional[datetime.datetime]:
    """Trả về datetime (aware) của khung giờ trống kế tiếp, hoặc None nếu shop chưa cấu hình khung giờ / hết chỗ."""
    slots = normalize_slots(getattr(profile, "posting_slots", None))
    if not slots:
        return None

    now = timezone.localtime(now or timezone.now())
    earliest = now + datetime.timedelta(minutes=MIN_LEAD_MINUTES)
    occupied = _occupied_keys(profile, since=now - datetime.timedelta(days=1), platforms=platforms)
    tz = timezone.get_current_timezone()

    for day_offset in range(0, MAX_DAYS_AHEAD + 1):
        day = (now + datetime.timedelta(days=day_offset)).date()
        for hhmm in slots:
            h, m = map(int, hhmm.split(":"))
            candidate = timezone.make_aware(datetime.datetime(day.year, day.month, day.day, h, m), tz)
            if candidate < earliest:
                continue
            if (day, hhmm) in occupied:
                continue
            return candidate
    return None
