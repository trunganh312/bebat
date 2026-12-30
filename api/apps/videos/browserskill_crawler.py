"""
Module tích hợp BrowserSkill Crawler & Bộ lọc độ tương đồng (Relevance Scorer) cho Bebat Platform.

Nhiệm vụ:
1. VideoRelevanceScorer: Chấm điểm và phân loại video dựa trên nội dung (caption, hashtags)
   so khớp với kho VideoRaw & Profile ngành hàng bể bạt thủy sản.
   - Chặn 100% video rác (đời sống, ăn nhậu, quần áo, thời trang, giải trí nhảm...)
   - Tự động gán đúng VideoCategory (Bể tròn, Bể chữ nhật, Nuôi lươn, Nuôi ốc, Nuôi cá, Quy trình).
2. BrowserSkillScout: Điều khiển trình duyệt thật (Chrome) thông qua `bsk` CLI để:
   - Vượt qua WAF / Cloudflare / Bot detection của TikTok
   - Tìm kiếm video theo từ khóa hoặc quét kênh đối thủ
   - Trích xuất metadata video sạch và chấm điểm tương đồng trước khi nạp vào DB.
"""

import os
import re
import json
import logging
import subprocess
from typing import List, Dict, Any, Tuple, Optional
from django.conf import settings

logger = logging.getLogger("bebat.browserskill")

# Đường dẫn mặc định của bsk binary
BSK_BIN_PATH = os.environ.get("BSK_PATH", os.path.expanduser("~/.local/bin/bsk"))


class VideoRelevanceScorer:
    """
    Bộ lọc ngữ nghĩa & chấm điểm độ tương đồng của video ứng viên
    so với kho nội dung của Bebat Platform.
    """

    # Bộ từ khóa cấm tuyệt đối (Blacklist) - Video dính từ này bị LOẠI 100%
    BLACKLIST_KEYWORDS = [
        "đám cưới", "tiệc cưới", "ăn nhậu", "uống bia", "uống rượu", "quán nhậu",
        "thời trang", "quần áo", "váy xinh", "váy ngắn", "đầm dự tiệc", "áo thun",
        "mỹ phẩm", "kem dưỡng", "kem body", "son môi", "trang điểm", "skincare",
        "liên quân", "free fire", "pubg", "gameplay", "streamer", "chơi game",
        "xe độ", "đua xe", "bắn cá", "karaoke", "hát nhảm", "nhảy đầm", "dance",
        "phim ngắn", "hài hước nhảm", "drama", "tình tay ba", "bóc phốt",
        "bất động sản", "mua đất", "bán nhà", "tiền số", "crypto", "forex"
    ]

    # Phân loại chuyên sâu theo danh mục VideoCategory của Bebat Platform
    CATEGORY_KEYWORDS = {
        "BE_TRON": [
            "bể tròn", "bể bạt tròn", "hồ tròn", "khung lưới thép", "lưới đan",
            "khung thép mạ kẽm", "đường kính", "bể tròn nổi", "hồ tròn lót bạt"
        ],
        "BE_VUONG": [
            "bể chữ nhật", "bể vuông", "hồ chữ nhật", "khung kẽm", "khung hộp",
            "ống kẽm", "khung sắt", "bể bạt vuông"
        ],
        "NUOI_LUON": [
            "nuôi lươn", "lươn không bùn", "lươn giống", "lươn thương phẩm",
            "con lươn", "lươn nấm", "trùn quế cho lươn", "giá thể nuôi lươn"
        ],
        "NUOI_OC": [
            "nuôi ốc", "ốc nhồi", "ốc bươu", "ốc bươu đen", "trứng ốc",
            "con ốc", "ốc giống", "ấp trứng ốc", "bèo cám cho ốc"
        ],
        "NUOI_CA": [
            "nuôi cá", "cá chạch", "cá trê", "cá koi", "cá tai tượng",
            "cá rô phi", "cá lóc", "cá chình", "ương cá giống"
        ],
        "QUY_TRINH": [
            "lắp đặt", "hướng dẫn lắp", "cách làm bể", "xả đáy", "rốn xả",
            "van xả", "hàn bạt", "đóng khoen", "thoát nước", "thay nước"
        ],
    }

    # Từ khóa chung cốt lõi của ngành hàng Bể Bạt & Thủy sản
    GENERAL_NICHE_KEYWORDS = [
        "bể bạt", "hồ bạt", "bạt lót", "bạt pvc", "bạt 5 zem", "5 zem",
        "xanh bộ đội", "bạt hdpe", "ao bạt", "thủy sản", "nhà nông",
        "lót ao hồ", "chống thấm", "nuôi trồng", "mô hình nuôi"
    ]

    @classmethod
    def evaluate(
        cls,
        text: str,
        hashtags: Optional[List[str]] = None,
        profile_keywords: Optional[List[str]] = None,
        target_keyword: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Đánh giá và kiểm tra tính phù hợp của một video TikTok:
        - Trả về:
            score (0 - 100): Điểm tương đồng.
            is_relevant (bool): Có phù hợp với mục tiêu cào hay không (score >= 35).
            category (str): Mã VideoCategory phù hợp nhất.
            category_name (str): Tên hiển thị của danh mục.
            matched_keywords (list): Các từ khóa đã khớp.
            rejected_reason (str): Lý do bị từ chối nếu không phù hợp.
        """
        clean_content = (text or "").lower()
        tag_content = " ".join([t.lower().replace("#", "") for t in (hashtags or [])])
        full_text = f"{clean_content} {tag_content}"

        # 1. KIỂM TRA BLACKLIST (Chặn tuyệt đối video lạc đề/nhảm nhí)
        for bad_word in cls.BLACKLIST_KEYWORDS:
            if bad_word in full_text:
                return {
                    "score": 0.0,
                    "is_relevant": False,
                    "category": "OTHER",
                    "category_name": "Khác",
                    "matched_keywords": [],
                    "rejected_reason": f"Video không phù hợp (dính từ cấm: '{bad_word}')",
                }

        matched_words = []
        general_matches = []
        category_matches_by_cat = {}

        # 2. KHỚP VỚI TỪ KHÓA TÌM KIẾM MỤC TIÊU CỦA USER
        keyword_score = 0.0
        if target_keyword:
            clean_kw = target_keyword.lower().strip()
            kw_tokens = [w for w in re.split(r'\s+', clean_kw) if len(w) > 1]
            matched_kw_tokens = [w for w in kw_tokens if w in full_text]
            if matched_kw_tokens:
                keyword_score = min(40.0, len(matched_kw_tokens) * 15.0)
                matched_words.extend(matched_kw_tokens)

        # 3. CHẤM ĐIỂM TỪ KHÓA CHUNG NGÀNH BỂ BẠT (Tối đa 40 điểm)
        for gw in cls.GENERAL_NICHE_KEYWORDS:
            if gw in full_text:
                general_matches.append(gw)
        
        general_score = min(40.0, len(general_matches) * 15.0)
        matched_words.extend(general_matches)

        # 4. CHẤM ĐIỂM THEO CATEGORY CHUYÊN BIỆT (Tối đa 50 điểm)
        best_category = "OTHER"
        max_cat_count = 0

        for cat, keywords in cls.CATEGORY_KEYWORDS.items():
            matches_in_cat = [kw for kw in keywords if kw in full_text]
            if matches_in_cat:
                category_matches_by_cat[cat] = matches_in_cat
                if len(matches_in_cat) > max_cat_count:
                    max_cat_count = len(matches_in_cat)
                    best_category = cat

        for cat_matches in category_matches_by_cat.values():
            matched_words.extend(cat_matches)

        cat_score = min(50.0, max_cat_count * 20.0)

        # 5. ĐIỂM THƯỞNG COMBO: Nếu vừa có từ khóa chung vừa có category chuyên biệt (+15 điểm)
        synergy_score = 15.0 if (general_matches and max_cat_count > 0) else 0.0

        # 6. CHẤM ĐIỂM BỔ SUNG THEO PROFILE SHOP (Tối đa 15 điểm)
        profile_score = 0.0
        if profile_keywords:
            for pk in profile_keywords:
                pk_clean = pk.lower().strip()
                if pk_clean and pk_clean in full_text:
                    matched_words.append(pk_clean)
                    profile_score += 10.0
        profile_score = min(15.0, profile_score)

        final_score = min(100.0, keyword_score + general_score + cat_score + synergy_score + profile_score)
        matched_words = list(dict.fromkeys(matched_words))  # Lọc trùng

        # Nếu không có từ khóa nào khớp -> Điểm về 0 (Không phù hợp)
        if not matched_words:
            final_score = 0.0

        is_relevant = final_score >= 30.0

        category_labels = {
            "BE_TRON": "Bể Bạt Tròn",
            "BE_VUONG": "Bể Bạt Chữ Nhật / Vuông",
            "NUOI_LUON": "Nuôi Lươn Không Bùn",
            "NUOI_OC": "Nuôi Ốc Nhồi / Ốc Bươu Đen",
            "NUOI_CA": "Nuôi Cá Chạch, Cá Trê, Cá Koi",
            "QUY_TRINH": "Quy Trình Lắp Đặt & Xả Đáy",
            "OTHER": "Khác",
        }

        return {
            "score": round(final_score, 1),
            "is_relevant": is_relevant,
            "category": best_category if is_relevant else "OTHER",
            "category_name": category_labels.get(best_category if is_relevant else "OTHER", "Khác"),
            "matched_keywords": matched_words,
            "rejected_reason": "" if is_relevant else "Nội dung không đủ liên quan tới bể bạt/thủy sản (Điểm < 45)",
        }


class BrowserSkillScout:
    """
    Điều khiển BrowserSkill daemon qua `bsk` CLI để quét và lấy video thật.
    """

    def __init__(self, bsk_path: Optional[str] = None):
        self.bsk_path = bsk_path or BSK_BIN_PATH

    def is_available(self) -> bool:
        """Kiểm tra binary bsk có sẵn và daemon có chạy không."""
        if not os.path.exists(self.bsk_path) and not self._which("bsk"):
            return False
        try:
            res = subprocess.run(
                [self.bsk_path, "status", "--json"],
                capture_output=True,
                text=True,
                timeout=10
            )
            return res.returncode == 0
        except Exception:
            return False

    @staticmethod
    def _which(cmd: str) -> bool:
        return any(
            os.access(os.path.join(path, cmd), os.X_OK)
            for path in os.environ.get("PATH", "").split(os.pathsep)
        )

    def scout_tiktok(
        self,
        query_or_channel: str,
        target_count: int = 10,
        min_score: float = 50.0,
        profile_keywords: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Dùng BrowserSkill mở Chrome điều hướng tới TikTok, trích xuất video cards,
        chấm điểm tương đồng và trả về danh sách clip chất lượng cao nhất.
        """
        if not self.is_available():
            logger.warning("[BrowserSkill] bsk CLI hoặc daemon không sẵn sàng, bỏ qua scout.")
            return []

        # Tạo URL mục tiêu
        query_or_channel = query_or_channel.strip()
        if query_or_channel.startswith("http"):
            target_url = query_or_channel
        elif query_or_channel.startswith("@"):
            target_url = f"https://www.tiktok.com/{query_or_channel}"
        else:
            import urllib.parse
            target_url = f"https://www.tiktok.com/search?q={urllib.parse.quote(query_or_channel)}"

        logger.info(f"[BrowserSkill] Bắt đầu scout: {target_url}")
        session_id = None

        try:
            # 1. Khởi động browser session
            start_res = subprocess.run(
                [self.bsk_path, "session", "start", "--json"],
                capture_output=True,
                text=True,
                timeout=15
            )
            if start_res.returncode != 0:
                logger.error(f"[BrowserSkill] Không thể mở session: {start_res.stderr}")
                return []

            try:
                data = json.loads(start_res.stdout)
                session_id = data.get("session_id") or data.get("id")
            except Exception:
                session_id = start_res.stdout.strip()

            if not session_id:
                logger.error("[BrowserSkill] Không nhận diện được session_id!")
                return []

            # 2. Điều hướng đến URL mục tiêu
            subprocess.run(
                [self.bsk_path, "navigate", target_url, "--session", session_id],
                capture_output=True,
                text=True,
                timeout=25
            )

            # Chờ 3 giây để DOM load
            subprocess.run(
                [self.bsk_path, "wait-ms", "3000"],
                capture_output=True,
                text=True,
                timeout=5
            )

            # Cuộn 1-2 lần để load thêm video
            for _ in range(2):
                subprocess.run(
                    [self.bsk_path, "wheel", "--delta-y", "1200", "--session", session_id],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                subprocess.run([self.bsk_path, "wait-ms", "1500"], capture_output=True, timeout=5)

            # 3. Trích xuất danh sách video bằng JavaScript evaluation trong browser thật
            extract_script = """
            (() => {
                const results = [];
                const cards = document.querySelectorAll('div[data-e2e="search_video-item"], [data-e2e="user-post-item"], div[class*="DivItemContainer"]');
                cards.forEach(card => {
                    const linkEl = card.querySelector('a[href*="/video/"]');
                    if (!linkEl) return;
                    const href = linkEl.href;
                    const descEl = card.querySelector('[data-e2e="search-card-video-caption"], [class*="desc"], a[title]');
                    const desc = descEl ? (descEl.innerText || descEl.getAttribute('title') || '') : '';
                    
                    const tags = [];
                    card.querySelectorAll('a[href*="/tag/"]').forEach(t => {
                        const txt = t.innerText.trim();
                        if (txt) tags.push(txt);
                    });

                    results.push({ url: href, description: desc, tags: tags });
                });
                return JSON.stringify(results);
            })()
            """
            eval_res = subprocess.run(
                [self.bsk_path, "evaluate", extract_script, "--session", session_id, "--json"],
                capture_output=True,
                text=True,
                timeout=10
            )

            raw_items = []
            if eval_res.returncode == 0:
                try:
                    parsed = json.loads(eval_res.stdout)
                    # result có thể được bọc trong field value
                    raw_str = parsed.get("result", parsed.get("value", ""))
                    if isinstance(raw_str, str):
                        raw_items = json.loads(raw_str)
                    elif isinstance(raw_str, list):
                        raw_items = raw_str
                except Exception as ex:
                    logger.warning(f"[BrowserSkill] Lỗi parse eval JSON: {ex}")

            # 4. CHẤM ĐIỂM TƯƠNG ĐỒNG BẰNG RELEVANCE SCORER
            scored_candidates = []
            seen_urls = set()

            for item in raw_items:
                url = item.get("url", "")
                if not url or url in seen_urls:
                    continue
                seen_urls.add(url)

                desc = item.get("description", "")
                tags = item.get("tags", [])

                eval_result = VideoRelevanceScorer.evaluate(
                    text=desc,
                    hashtags=tags,
                    profile_keywords=profile_keywords,
                    target_keyword=query_or_channel
                )

                if eval_result["is_relevant"] and eval_result["score"] >= min_score:
                    scored_candidates.append({
                        "url": url,
                        "description": desc,
                        "tags": tags,
                        "score": eval_result["score"],
                        "category": eval_result["category"],
                        "category_name": eval_result["category_name"],
                        "matched_keywords": eval_result["matched_keywords"],
                    })

            # Sắp xếp ưu tiên các video có điểm tương đồng cao nhất
            scored_candidates.sort(key=lambda x: x["score"], reverse=True)
            return scored_candidates[:target_count]

        except Exception as e:
            logger.error(f"[BrowserSkill] Lỗi trong quá trình scout: {e}")
            return []
        finally:
            # 5. Dọn dẹp đóng session
            if session_id:
                try:
                    subprocess.run(
                        [self.bsk_path, "session", "stop", session_id],
                        capture_output=True,
                        text=True,
                        timeout=10
                    )
                except Exception:
                    pass


def auto_crawl_similar_videos(
    target_query_or_channel: str,
    count: int = 5,
    min_score: float = 50.0,
    profile=None,
    auto_remix: bool = False
) -> Dict[str, Any]:
    """
    Hàm nghiệp vụ cấp cao:
    1. Lấy thông số thương hiệu (Profile keywords).
    2. Dùng BrowserSkill đi cào video có chọn lọc & chấm điểm tương đồng.
    3. Tải video sạch no-watermark và lưu vào kho VideoRaw đúng category.
    4. Tránh trùng lặp 100% với video đã có trong kho.
    """
    from apps.videos.models import VideoRaw, VideoCategory, VideoJob
    from apps.videos.services import download_tiktok_no_watermark, get_duration

    # Trích xuất từ khóa thương hiệu
    profile_keywords = []
    if profile:
        if profile.niche:
            profile_keywords.extend([k.strip() for k in profile.niche.split(",") if k.strip()])
        if profile.main_products:
            profile_keywords.extend([k.strip() for k in profile.main_products.split(",") if k.strip()])

    scout = BrowserSkillScout()
    candidates = scout.scout_tiktok(
        query_or_channel=target_query_or_channel,
        target_count=count * 2,  # Lấy dư để trừ hao trùng lặp
        min_score=min_score,
        profile_keywords=profile_keywords
    )

    if not candidates:
        return {
            "success": False,
            "message": "Không tìm thấy video nào đạt tiêu chuẩn tương đồng với ngành bể bạt!",
            "downloaded_count": 0,
            "videos": []
        }

    from apps.videos.storage_paths import daily_dir
    inp_dir = daily_dir(profile, "inputs")[0]

    imported_videos = []
    skipped_duplicate = 0

    for cand in candidates:
        if len(imported_videos) >= count:
            break

        url = cand["url"]
        m = re.search(r'/video/(\d+)', url)
        vid_id = m.group(1) if m else url

        # 1. Chống trùng lặp với kho VideoRaw
        if VideoRaw.objects.filter(source_url__icontains=vid_id).exists():
            skipped_duplicate += 1
            continue

        # 2. Tải video sạch không watermark
        saved_file = download_tiktok_no_watermark(url, inp_dir, remove_outro=True)
        if saved_file and os.path.exists(saved_file) and os.path.getsize(saved_file) > 10000:
            rel_path = os.path.relpath(saved_file, settings.BASE_DIR / "media")
            dur = get_duration(saved_file)

            cat_val = cand["category"]
            if cat_val not in VideoCategory.values:
                cat_val = VideoCategory.OTHER

            v = VideoRaw.objects.create(
                profile=profile,
                title=f"[{cand['category_name']}] {cand['description'][:60] or 'TikTok Footage'}",
                file=rel_path,
                duration=dur,
                category=cat_val,
                source_url=url,
                quality_score=cand["score"]
            )
            imported_videos.append({
                "id": str(v.id),
                "title": v.title,
                "category": v.get_category_display(),
                "score": cand["score"],
                "matched_keywords": cand["matched_keywords"]
            })

    return {
        "success": True,
        "message": f"Đã cào và nạp thành công {len(imported_videos)} video phù hợp chuẩn ngành bể bạt (Bỏ qua {skipped_duplicate} clip trùng)!",
        "downloaded_count": len(imported_videos),
        "videos": imported_videos
    }
