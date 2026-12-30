import os
import tempfile
import sys
import time
import logging
import asyncio
import re
from datetime import datetime
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)

DEFAULT_CHROME_COOKIE_PATH = os.path.expanduser("~/.config/google-chrome/Profile 4/Cookies")
PROFILES_ROOT = os.path.expanduser("~/.bebat/tiktok_profiles")


def clean_tiktok_product_title(raw_title: str) -> str:
    """
    Rút gọn tiêu đề sản phẩm thông minh <= 30 ký tự theo đúng chuẩn chính sách TikTok Shop:
    1. Cắt bỏ các phần phụ trong ngoặc đơn như '(Tặng van xả)', '(30m2)'
    2. Cắt bỏ các cụm từ khuyến mãi dài thừa thãi
    3. Giữ trọn từ cốt lõi, không cắt đứt từ giữa chừng
    """
    if not raw_title:
        return "Bể bạt PVC Trọng Trung"
    
    t = raw_title.strip()
    # Loại bỏ ngoặc đơn/kép
    t = re.sub(r"[\(\[\{][^\)\]\}]*[\)\]\}]", "", t).strip()
    
    # Loại bỏ các cụm từ khuyến mãi/mô tả phụ
    patterns_to_remove = [
        r"tặng\s+kèm\s+.*",
        r"tặng\s+van\s+.*",
        r"chất\s+liệu\s+PVC.*",
        r"đủ\s+kích\s+cỡ.*",
        r"nuôi\s+ếch\s+cá.*",
        r"nuôi\s+cá\s+ốc.*",
    ]
    for p in patterns_to_remove:
        if len(t) > 30:
            t = re.sub(p, "", t, flags=re.IGNORECASE).strip()

    t = re.sub(r"[\s\-_]+$", "", t).strip()
    if len(t) <= 30 and len(t) >= 4:
        return t

    # Cắt gọn theo từ cuối cùng để không vượt quá 30 ký tự
    words = t.split()
    shortened = ""
    for w in words:
        if len(shortened) + len(w) + (1 if shortened else 0) <= 30:
            shortened += (" " if shortened else "") + w
        else:
            break
    return shortened if len(shortened) >= 4 else t[:30].strip()


def extract_tiktok_cookies(cookie_db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Trích xuất và giải mã toàn bộ Cookie đăng nhập của TikTok từ Chrome Profile thật của xưởng.
    Hỗ trợ đầy đủ toàn bộ domain TikTok Creator, TikTok Shop, Seller Center.
    """
    path = cookie_db_path or DEFAULT_CHROME_COOKIE_PATH
    if not os.path.exists(path):
        fallback = os.path.expanduser("~/.config/google-chrome/Default/Cookies")
        if os.path.exists(fallback):
            path = fallback
        else:
            logger.warning(f"Không tìm thấy file Cookies Chrome tại: {path}")
            return []

    try:
        import rookiepy
        domains = [
            ".tiktok.com", "tiktok.com", "shop.tiktok.com", ".shop.tiktok.com",
            ".tiktokshop.com", "tiktokshop.com", "seller-vn.tiktok.com", ".seller-vn.tiktok.com",
            "www.tiktok.com", "partner.tiktokshop.com", "partner-sso.tiktok.com"
        ]
        raw_cookies = rookiepy.chromium_based(path, domains)
        
        playwright_cookies = []
        for c in raw_cookies:
            cookie = {
                "name": c["name"],
                "value": c["value"],
                "domain": c["domain"],
                "path": c.get("path", "/"),
                "httpOnly": bool(c.get("http_only", False)),
                "secure": bool(c.get("secure", False)),
            }
            if c.get("expires"):
                try:
                    cookie["expires"] = int(c["expires"])
                except Exception:
                    pass
            ss = str(c.get("same_site", "")).lower()
            if "lax" in ss:
                cookie["sameSite"] = "Lax"
            elif "strict" in ss:
                cookie["sameSite"] = "Strict"
            elif "none" in ss:
                cookie["sameSite"] = "None"
            playwright_cookies.append(cookie)

        logger.info(f"Đã trích xuất thành công {len(playwright_cookies)} cookies TikTok từ {path}")
        return playwright_cookies
    except Exception as e:
        logger.error(f"Lỗi trích xuất cookies Chrome: {e}")
        return []


from .browser_base import BrowserAutomatorBase, profile_lock


class TikTokStudioAutomator(BrowserAutomatorBase):
    """
    Tự động hóa hoàn toàn quy trình đăng video lên TikTok Studio Web:
    1. Upload file video MP4 từ kho bebat-platform
    2. Điền Caption + Hashtags ngành hàng
    3. Gắn giỏ hàng TikTok Shop (Product Showcase Anchor)
    4. Hẹn giờ lên lịch đăng (Schedule) hoặc Đăng ngay
    5. Đợi kiểm tra bản quyền âm thanh & bấm Xác nhận
    """

    def __init__(self, headless: bool = True, cookie_db_path: Optional[str] = None, browser_channel: Optional[str] = None, profile_key: str = "default"):
        # Mỗi shop 1 thư mục profile riêng -> mỗi shop đăng nhập 1 tài khoản TikTok riêng
        super().__init__(headless=headless, browser_channel=browser_channel, profile_key=profile_key, root=PROFILES_ROOT)
        self.cookie_db_path = cookie_db_path or DEFAULT_CHROME_COOKIE_PATH

    @staticmethod
    async def _cover_thumb_sig(page):
        """Ảnh nhỏ (xám 40x56) của ô Cover ngoài form để so sánh có dung sai (bỏ phần nút 'Edit cover' ở đáy)."""
        import io
        from PIL import Image
        loc = page.locator("text=Edit cover").first
        await loc.evaluate("e => e.scrollIntoView({block: 'center'})")  # đưa ô Cover vào giữa màn hình để vùng chụp không bị cắt
        await page.mouse.move(5, 5)  # tránh hiệu ứng hover đổi hình
        await page.wait_for_timeout(500)
        b = await loc.bounding_box()
        png = await page.screenshot(clip={"x": max(0, b["x"] - 20), "y": max(0, b["y"] - 170), "width": 150, "height": 125})
        return Image.open(io.BytesIO(png)).convert("L").resize((40, 56))

    @staticmethod
    def _img_diff(a, b) -> float:
        """Độ khác nhau 0..1 giữa hai ảnh nhỏ (trung bình sai khác điểm ảnh)."""
        import numpy as np
        if a is None or b is None:
            return 1.0
        return float(np.abs(np.asarray(a, dtype="float32") - np.asarray(b, dtype="float32")).mean() / 255.0)

    @staticmethod
    async def _cover_preview_sig(page) -> str:
        """Chữ ký vùng 'Preview in profile' trong hộp thoại (thay đổi khi ảnh bìa đổi)."""
        import hashlib
        t = page.locator("text=/Preview in profile/").first
        b = await t.bounding_box()
        if not b:
            return ""
        img = await page.screenshot(clip={"x": max(0, b["x"] - 120), "y": max(0, b["y"] - 540), "width": 400, "height": 520})
        return hashlib.md5(img).hexdigest()

    @staticmethod
    async def _wait_cover_dialog_ready(page, timeout: int = 60) -> bool:
        """Chờ hộp thoại ảnh bìa nạp XONG dải khung hình video (video lớn mất vài giây). Tải ảnh lên trước lúc này sẽ bị TikTok đặt lại."""
        last, stable = -2, 0
        for _ in range(timeout):
            n = await page.evaluate("()=>{const d=document.querySelector('[role=dialog]'); return d? d.querySelectorAll('img,canvas,video').length : -1}")
            stable = stable + 1 if (n >= 4 and n == last) else 0
            last = n
            if stable >= 3:
                return True
            await page.wait_for_timeout(1000)
        return False

    @staticmethod
    async def _apply_cover(page, cover_path: str) -> bool:
        """
        Edit cover -> (chờ dải khung nạp xong) -> Upload cover -> (chờ xem trước ổn định) -> Save -> kiểm tra ô Cover đã đổi.
        Không bắt buộc: lỗi thì trả False, bài vẫn được đăng. Thử tối đa 2 lần.
        """
        for attempt in (1, 2):
            try:
                dialog_open = await page.get_by_role("button", name="Save", exact=True).count() > 0
                if not dialog_open:
                    before = await TikTokStudioAutomator._cover_thumb_sig(page)
                    await page.locator("text=Edit cover").first.click(timeout=20000)
                else:
                    before = None  # hộp thoại đang mở sẵn từ lần trước: dùng tiếp
                dlg_input = page.locator('[role="dialog"] input[type="file"][accept*="image"], .common-modal input[type="file"][accept*="image"]').first
                await dlg_input.wait_for(state="attached", timeout=int(os.environ.get("BEBAT_COVER_INPUT_WAIT_MS", "90000")))
                await TikTokStudioAutomator._wait_cover_dialog_ready(page)
                sig0 = await TikTokStudioAutomator._cover_preview_sig(page)
                await dlg_input.set_input_files(cover_path)

                # chờ xem trước đổi sang ảnh bìa rồi đứng yên (không bị TikTok đặt lại)
                ok, stable_sig, same = False, "", 0
                for _ in range(40):
                    await page.wait_for_timeout(1000)
                    cur = await TikTokStudioAutomator._cover_preview_sig(page)
                    if cur and cur != sig0:
                        same = same + 1 if cur == stable_sig else 1
                        stable_sig = cur
                        if same >= 4:
                            ok = True
                            break
                    else:
                        same, stable_sig = 0, ""
                if not ok:
                    raise RuntimeError("xem trước ảnh bìa không đổi/không ổn định")

                await page.get_by_role("button", name="Save", exact=True).last.click(timeout=10000)
                for _ in range(20):
                    if not await page.get_by_role("button", name="Save", exact=True).count():
                        break
                    await page.wait_for_timeout(1000)
                await page.wait_for_timeout(2500)
                after = await TikTokStudioAutomator._cover_thumb_sig(page)
                if before is None or TikTokStudioAutomator._img_diff(before, after) > 0.05:
                    return True
                logger.warning(f"Ảnh bìa TikTok lần {attempt}: ô Cover chưa đổi sau khi Save")
            except Exception as e:
                logger.warning(f"Không áp dụng được ảnh bìa TikTok (lần {attempt}): {e}")
                await page.wait_for_timeout(1500)
        # lỡ để hộp thoại mở thì đóng lại (Cancel) để không chặn bước đăng
        try:
            cancel = page.get_by_role("button", name="Cancel", exact=True).last
            if await cancel.count() > 0 and await page.get_by_role("button", name="Save", exact=True).count() > 0:
                await cancel.click(timeout=5000)
        except Exception:
            pass
        return False

    @staticmethod
    async def _type_caption_with_hashtags(page, caption: str) -> int:
        """
        Điền caption vào ô Description (Draft.js). Chữ thường nạp bằng insert_text; mỗi #hashtag được GÕ PHÍM THẬT
        rồi CHỌN ĐÚNG gợi ý của TikTok -> thành hashtag thật (span.mention), không phải text thường.
        Trả về số hashtag thật đã tạo được.
        """
        parts = re.split(r"(#[^\s#]+)", caption)
        for part in parts:
            if not part:
                continue
            if not part.startswith("#"):
                await page.keyboard.insert_text(part)
                continue

            await page.keyboard.type(part, delay=35)
            picked = False
            items = page.locator(".hashtag-suggestion-item")
            for _ in range(8):  # chờ popup gợi ý tối đa ~4s
                await page.wait_for_timeout(500)
                n = await items.count()
                if n == 0:
                    continue
                for i in range(n):
                    first_line = ((await items.nth(i).inner_text()).strip().splitlines() or [""])[0].strip()
                    if first_line.lower() == part.lower():
                        await items.nth(i).click()
                        picked = True
                        break
                break
            if picked:
                await page.wait_for_timeout(300)  # TikTok tự chèn dấu cách sau hashtag
            else:
                # Không có gợi ý trùng khớp (tag mới): đóng popup, giữ tag dạng text, thêm dấu cách
                await page.keyboard.press("Escape")
                await page.keyboard.insert_text(" ")
        return await page.locator('[data-testid="mentionText"]').count()

    @staticmethod
    async def _logged_in(context, page) -> bool:
        """Đã đăng nhập khi có cookie phiên TikTok và không đứng ở trang login."""
        cookies = await context.cookies("https://www.tiktok.com")
        has_session = any(c["name"] in ("sessionid", "sid_tt") for c in cookies)
        return has_session and "login" not in page.url.lower()

    async def _async_connect(self, timeout_s: int = 300) -> Dict[str, Any]:
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            context, err = await self._open_context(p, headless=False)
            if context is None:
                return {"success": False, "error": err}
            try:
                page = await context.new_page()
                await page.goto("https://www.tiktok.com/tiktokstudio/upload", wait_until="domcontentloaded", timeout=45000)
                await page.wait_for_timeout(2500)
                if not await self._logged_in(context, page):
                    print("[LOGIN] Vui lòng đăng nhập TikTok của SHOP này trong cửa sổ vừa mở...")
                    for _ in range(timeout_s):
                        if await self._logged_in(context, page) and "tiktokstudio" in page.url.lower():
                            break
                        await page.wait_for_timeout(1000)
                if not await self._logged_in(context, page):
                    return {"success": False, "error": f"Hết thời gian chờ đăng nhập TikTok ({timeout_s // 60} phút)."}
                await page.wait_for_timeout(1500)  # để cookie/phiên kịp ghi xuống profile
                return {"success": True, "message": "Đã kết nối TikTok cho shop này. Phiên đăng nhập đã được lưu."}
            finally:
                await context.close()

    def connect(self) -> Dict[str, Any]:
        """Mở cửa sổ trình duyệt để người dùng tự đăng nhập TikTok cho shop (1 lần)."""
        with profile_lock(self.profile_dir):
            return asyncio.run(self._async_connect())

    def is_connected(self) -> bool:
        """Kiểm tra nhanh (không mở cửa sổ): profile của shop đã có phiên đăng nhập TikTok chưa."""
        async def _check():
            from playwright.async_api import async_playwright
            if not os.path.isdir(self.profile_dir):
                return False
            async with async_playwright() as p:
                context, _ = await self._open_context(p, headless=True)
                if context is None:
                    return False
                try:
                    return any(c["name"] in ("sessionid", "sid_tt") for c in await context.cookies("https://www.tiktok.com"))
                finally:
                    await context.close()
        with profile_lock(self.profile_dir):
            return asyncio.run(_check())


    async def _async_publish(
        self,
        video_path: str,
        caption: str = "",
        product_id: str = "",
        product_title: str = "",
        product_query: str = "",
        schedule_datetime: Optional[datetime] = None,
        dry_run: bool = False,
        attach_product: bool = False,
        cover_path: str = "",
    ) -> Dict[str, Any]:
        from playwright.async_api import async_playwright

        if not os.path.exists(video_path):
            return {
                "success": False,
                "error": f"Không tìm thấy file video: {video_path}"
            }

        os.makedirs(self.profile_dir, exist_ok=True)
        async with async_playwright() as p:
            context, launch_err = await self._open_context(p, self.headless)
            if context is None:
                return {"success": False, "error": launch_err}
            browser = context

            # Nạp cookie từ Chrome (chỉ Linux, tùy chọn) khi profile riêng chưa đăng nhập. Máy khác: đăng nhập trực tiếp.
            existing = await context.cookies("https://www.tiktok.com")
            if not any(c["name"] in ("sessionid", "sid_tt") for c in existing):
                # Chỉ seed khi bật tường minh (tránh shop mới bị nạp nhầm tài khoản TikTok của shop khác)
                cookies = extract_tiktok_cookies(self.cookie_db_path) if os.environ.get("BEBAT_SEED_TIKTOK_FROM_CHROME") == "1" else []
                if cookies:
                    await context.add_cookies(cookies)

            page = await context.new_page()
            screenshot_dir = os.path.join(tempfile.gettempdir(), "tiktok_studio_runs")
            os.makedirs(screenshot_dir, exist_ok=True)
            timestamp = int(time.time())

            async def inject_kill_overlays(p_page):
                """Inject CSS vô hiệu hoá Joyride tour guide che khuất giao diện."""
                try:
                    await p_page.evaluate('''() => {
                        let style = document.getElementById('kill-joyride-style');
                        if (!style) {
                            style = document.createElement('style');
                            style.id = 'kill-joyride-style';
                            document.head.appendChild(style);
                        }
                        style.innerHTML = '#react-joyride-portal, .react-joyride__overlay, .react-joyride__spotlight, [data-test-id="overlay"] { display: none !important; pointer-events: none !important; }';
                    }''')
                except Exception:
                    pass

            try:
                # Bước 1: Mở trang upload TikTok Studio
                logger.info("Đang điều hướng tới tiktokstudio/upload...")
                await page.goto("https://www.tiktok.com/tiktokstudio/upload", wait_until="domcontentloaded", timeout=45000)
                await page.wait_for_timeout(3000)
                await inject_kill_overlays(page)

                # Chưa đăng nhập -> mở cửa sổ thật cho người dùng tự đăng nhập (chỉ 1 lần, phiên được lưu lại)
                if not await self._logged_in(context, page):
                    if self.headless:
                        await page.screenshot(path=f"{screenshot_dir}/login_required_{timestamp}.png")
                        await context.close()
                        return {
                            "success": False,
                            "error": "TikTok yêu cầu đăng nhập. Hãy chạy lại với cửa sổ trình duyệt hiển thị (không headless) để đăng nhập một lần.",
                            "screenshot": f"{screenshot_dir}/login_required_{timestamp}.png",
                        }
                    print("[LOGIN] Vui lòng đăng nhập TikTok trong cửa sổ trình duyệt vừa mở (chờ tối đa 5 phút)...")
                    for _ in range(300):
                        if await self._logged_in(context, page) and "tiktokstudio" in page.url.lower():
                            break
                        await page.wait_for_timeout(1000)
                    if not await self._logged_in(context, page):
                        await context.close()
                        return {"success": False, "error": "Hết thời gian chờ đăng nhập TikTok (5 phút)."}
                    await page.goto("https://www.tiktok.com/tiktokstudio/upload", wait_until="domcontentloaded", timeout=45000)
                    await page.wait_for_timeout(3000)
                    await inject_kill_overlays(page)

                # Bỏ bản nháp dở của lần chạy trước (nếu có) vì nó chặn luồng upload mới
                try:
                    stale = page.locator('button:has-text("Discard"), button:has-text("Hủy bỏ")')
                    if await stale.count() > 0 and await page.locator('text=/wasn.t saved|chưa được lưu/i').count() > 0:
                        await stale.first.click(force=True)
                        await page.wait_for_timeout(800)
                        confirm = page.locator('div[role="dialog"] button:has-text("Discard"), div[role="dialog"] button:has-text("Hủy bỏ")').last
                        if await confirm.count() > 0:
                            await confirm.click(force=True)
                            await page.wait_for_timeout(1500)
                        logger.info("Đã bỏ bản nháp cũ trên TikTok Studio")
                except Exception as ex_draft:
                    logger.warning(f"Không bỏ được bản nháp cũ: {ex_draft}")

                # Bước 2: Nạp file video vào thẻ input[type="file"] & Check HTML
                logger.info(f"Đang nạp file video: {video_path}")
                await page.wait_for_selector('input[type="file"]', state="attached", timeout=25000)
                file_input = page.locator('input[type="file"]').first
                await file_input.set_input_files(video_path)
                print("[HTML Check 1] Đã nạp file vào input[type=file], đang chờ form Chi tiết & [data-e2e=anchor_container] render...")
                await page.wait_for_selector('[data-e2e="anchor_container"]', state="visible", timeout=30000)
                await page.wait_for_timeout(4000)
                await inject_kill_overlays(page)
                print("[HTML Check 1] OK -> Form Chi tiết và [data-e2e=anchor_container] đã hiển thị!")

                # Ảnh bìa đồng bộ trang cá nhân (nếu video có ảnh bìa đã dựng)
                cover_applied = False
                cover_sig_ok = None
                if cover_path and os.path.exists(cover_path):
                    cover_applied = await self._apply_cover(page, cover_path)
                    print(f"[HTML Check 1.5] Ảnh bìa: {'đã áp dụng' if cover_applied else 'KHÔNG áp dụng được (vẫn đăng với bìa tự động của TikTok)'}")
                    await inject_kill_overlays(page)
                    cover_sig_ok = await self._cover_thumb_sig(page) if cover_applied else None
                    if os.environ.get("BEBAT_DEBUG_COVER") and cover_sig_ok is not None:
                        cover_sig_ok.resize((150, 125)).save("/tmp/cover_ok.png")

                # Bước 3: Gắn Giỏ Hàng TikTok Shop (Cơ chế Resilient Retry Loop tối đa 3 lần - Chuẩn Song ngữ EN/VI)
                product_attached = False
                attached_product_title = ""
                target_pid = (product_id or "").strip()
                target_ptitle = (product_title or "").strip()
                target_pquery = (product_query or target_pid or target_ptitle).strip()

                if attach_product:
                    for attempt in range(1, 4):
                        print(f"\n[HTML Check 2] --- BẮT ĐẦU LẦN THỬ GẮN GIỎ HÀNG {attempt}/3 ---")
                        try:
                            # 1. Tự động đóng tooltip "Đã hiểu" / "Got it" nếu xuất hiện che màn hình
                            got_it = page.locator('button:has-text("Đã hiểu"), button:has-text("Got it")')
                            if await got_it.count() > 0:
                                try:
                                    await got_it.first.click(force=True)
                                    await page.wait_for_timeout(600)
                                except Exception:
                                    pass

                            # 2. Click nút '+ Thêm' / '+ Add' trong [data-e2e="anchor_container"]
                            add_btn = page.locator('[data-e2e="anchor_container"] button').first
                            await add_btn.click(force=True)
                            await page.wait_for_timeout(2500)

                            # 3. Modal 1 (Chọn loại liên kết Sản phẩm) -> Bấm nút 'Tiếp' / 'Next'
                            m1 = page.locator('.common-modal, div[role="dialog"]').first
                            m1_next = m1.locator('button.TUXButton--primary:has-text("Tiếp"), button.TUXButton--primary:has-text("Next"), button.TUXButton--primary').first
                            if await m1_next.count() == 0:
                                print(f"[HTML Check 2] Modal 1 chưa render kịp ở lần thử {attempt}, retry...")
                                continue
                            
                            await m1_next.wait_for(state="visible", timeout=8000)
                            print("[HTML Check 3] OK -> Modal 1 đã mở, tiến hành bấm nút Tiếp / Next...")
                            await page.wait_for_timeout(800)
                            await m1_next.click(force=True)
                            await page.wait_for_timeout(3000)

                            # 4. Modal 2 (Danh sách sản phẩm): Đảm bảo đang ở tab 'My shop' / 'Cửa hàng của tôi'
                            rows = page.locator('.product-tb-row')
                            rows_count = await rows.count()

                            # Nếu ban đầu chưa có sản phẩm, chủ động kích hoạt tab "My shop" / "Cửa hàng của tôi"
                            if rows_count == 0:
                                shop_tab = page.locator(
                                    '.TUXTabBar-item:has-text("My shop"), .TUXTabBar-item:has-text("Cửa hàng của tôi"), '
                                    '[role="tab"]:has-text("My shop"), [role="tab"]:has-text("Cửa hàng của tôi")'
                                ).first
                                if await shop_tab.count() > 0:
                                    print("[HTML Check 4] Kích hoạt tab 'My shop / Cửa hàng của tôi'...")
                                    await shop_tab.click(force=True)
                                    await page.wait_for_timeout(2000)
                                    rows_count = await rows.count()

                            # Chờ API Seller nạp danh sách sản phẩm tối đa 15s (polling mỗi 500ms)
                            if rows_count == 0:
                                print("[HTML Check 4] Đang chờ bảng sản phẩm nạp từ API Seller...")
                                for _ in range(30):
                                    if await rows.count() > 0:
                                        break
                                    await page.wait_for_timeout(500)
                                rows_count = await rows.count()

                            print(f"[HTML Check 4.1] Lần thử {attempt}: Số sản phẩm tìm thấy trong Modal 2 = {rows_count}")

                            # 5. Nếu có sản phẩm, tiến hành tìm kiếm và chọn sản phẩm
                            if rows_count > 0:
                                prod_row = None

                                # 5.1. Khớp theo Product ID số chính xác
                                if target_pid and target_pid.isdigit():
                                    cand = page.locator(f'.product-tb-row:has-text("{target_pid}")').first
                                    if await cand.count() > 0:
                                        prod_row = cand
                                        print(f"[HTML Check 4.2] OK -> Tìm thấy sản phẩm theo ID số: {target_pid}")

                                # 5.2. Khớp theo SKU nếu target_pid là mã SKU (ví dụ: SP_BEBAT_5ZEM)
                                if not prod_row and target_pid:
                                    cand = page.locator(f'.product-tb-row:has-text("{target_pid}")').first
                                    if await cand.count() > 0:
                                        prod_row = cand
                                        print(f"[HTML Check 4.2] OK -> Tìm thấy sản phẩm theo mã SKU: {target_pid}")

                                # 5.3. Khớp theo từ khóa tên sản phẩm trên bảng hiện tại
                                if not prod_row:
                                    search_phrase = target_pquery or target_ptitle
                                    if search_phrase:
                                        kws = [w for w in re.split(r"[\s\-_,\(\)]+", search_phrase) if len(w) >= 2 and w.lower() not in ["tặng", "kèm", "van", "đáy", "của", "cho"]]
                                        for kw in kws[:4]:
                                            cand = page.locator(f'.product-tb-row:has-text("{kw}")').first
                                            if await cand.count() > 0:
                                                prod_row = cand
                                                print(f"[HTML Check 4.2] OK -> Khớp từ khóa trên trang: '{kw}'")
                                                break

                                # 5.4. Nếu chưa thấy trên trang 1 và có ô Search products -> Search trực tiếp
                                if not prod_row and (target_pid or target_ptitle):
                                    search_inp = page.locator('input[placeholder*="Search products" i], input[placeholder*="Tìm kiếm sản phẩm" i], .product-selector-modal input[type="text"]').first
                                    if await search_inp.count() > 0:
                                        kw_search = target_pid if target_pid.isdigit() else (target_ptitle.split()[0] if target_ptitle else "")
                                        if kw_search:
                                            print(f"[HTML Check 4.2] Gõ từ khóa vào ô Search products: '{kw_search}'...")
                                            await search_inp.click(force=True)
                                            await search_inp.fill(kw_search)
                                            await page.keyboard.press("Enter")
                                            await page.wait_for_timeout(2000)
                                            if await page.locator('.product-tb-row').count() > 0:
                                                prod_row = page.locator('.product-tb-row').first
                                                print(f"[HTML Check 4.2] OK -> Đã tìm thấy sản phẩm sau khi Search!")

                                # 5.5. Đã cấu hình sản phẩm mà không tìm thấy -> DỪNG (không chọn đại sản phẩm khác để khỏi gắn sai giỏ hàng)
                                if not prod_row:
                                    if target_pid or target_ptitle:
                                        raise RuntimeError(f"Không tìm thấy sản phẩm '{target_ptitle or target_pid}' trong TikTok Shop của tài khoản này (kiểm tra Product ID ở Cấu Hình Shop và tài khoản TikTok đã đăng nhập).")
                                    prod_row = page.locator('.product-tb-row').first
                                    print("[HTML Check 4.2] Shop chưa cấu hình sản phẩm -> chọn dòng đầu tiên")

                                # Click chọn radio button
                                await prod_row.scroll_into_view_if_needed()
                                await page.wait_for_timeout(600)
                                radio_inp = prod_row.locator('.TUXRadioStandalone, input[type="radio"]').first
                                await radio_inp.click(force=True)
                                await page.wait_for_timeout(1200)

                                # Bấm nút 'Tiếp' / 'Next' của Modal 2
                                m2 = page.locator('.product-selector-modal, div[role="dialog"]').last
                                m2_btn = m2.locator('button.TUXButton--primary:has-text("Tiếp"), button.TUXButton--primary:has-text("Next"), button.TUXButton--primary').first
                                await m2_btn.wait_for(state="visible", timeout=10000)
                                print(f"[HTML Check 4.3] Bấm nút Tiếp / Next Modal 2 (disabled={await m2_btn.is_disabled()})...")
                                await m2_btn.click(force=True)
                                await page.wait_for_timeout(3000)

                                # 6. Modal 3: Điền Tên sản phẩm hiển thị trên video (chuẩn chính sách <= 30 ký tự)
                                m3_inp = page.locator('div[role="dialog"] input.TUXTextInputCore-input, input.TUXTextInputCore-input').first
                                await m3_inp.wait_for(state="visible", timeout=12000)
                                print("[HTML Check 5] OK -> Modal 3 đã mở!")

                                raw_t = target_ptitle or target_pquery or "Bể Bạt PVC Trọng Trung"
                                clean_display_title = clean_tiktok_product_title(raw_t)

                                await m3_inp.click(force=True)
                                await page.wait_for_timeout(300)
                                await page.keyboard.press("Control+A")
                                await page.keyboard.press("Backspace")
                                await page.wait_for_timeout(300)
                                await m3_inp.fill(clean_display_title)
                                await page.wait_for_timeout(800)
                                actual_val = await m3_inp.input_value()
                                print(f"[HTML Check 5.1] OK -> Đã điền Tên hiển thị giỏ hàng: '{actual_val}' ({len(actual_val)}/30 ký tự)")
                                attached_product_title = actual_val

                                # Bấm nút 'Thêm' / 'Add' Modal 3 (Song ngữ EN/VI)
                                m3_btn = page.locator(
                                    'div[role="dialog"] button.TUXButton--primary:has-text("Thêm"), '
                                    'div[role="dialog"] button.TUXButton--primary:has-text("Add"), '
                                    'div[role="dialog"] button.TUXButton--primary'
                                ).last
                                await m3_btn.click(force=True)
                                await page.wait_for_timeout(3500)

                                # Kiểm tra thẻ [data-e2e="anchor_container"] xác nhận gắn thành công
                                anchor_text = await page.locator('[data-e2e="anchor_container"]').first.inner_text()
                                print(f"[HTML Check 6] OK -> Nội dung [data-e2e=anchor_container]: {anchor_text.replace(chr(10), ' | ')}")
                                
                                if attached_product_title and attached_product_title in anchor_text:
                                    product_attached = True
                                    await page.screenshot(path=f"{screenshot_dir}/step_product_attached_{timestamp}.png")
                                    logger.info(f"🎉 GẮN THÀNH CÔNG GIỎ HÀNG TẠI LẦN THỬ {attempt}: {attached_product_title}")
                                    break
                            else:
                                print(f"[HTML Check 4.1] Lần thử {attempt} chưa nạp được sản phẩm. Đóng Modal để thử lại...")
                                cancel_btn = page.locator('div[role="dialog"] button:has-text("Hủy"), div[role="dialog"] button:has-text("Cancel")').first
                                if await cancel_btn.count() > 0:
                                    await cancel_btn.click(force=True)
                                else:
                                    await page.keyboard.press("Escape")
                                await page.wait_for_timeout(2500)

                        except Exception as ex_attempt:
                            print(f"[HTML Check WARN] Lần thử {attempt} gặp ngoại lệ: {ex_attempt}. Tiến hành đóng dialog để thử lại...")
                            try:
                                cancel_btn = page.locator('div[role="dialog"] button:has-text("Hủy"), div[role="dialog"] button:has-text("Cancel")').first
                                if await cancel_btn.count() > 0:
                                    await cancel_btn.click(force=True)
                                else:
                                    await page.keyboard.press("Escape")
                            except Exception:
                                pass
                            await page.wait_for_timeout(2000)

                # Guard quan trọng: Nếu user yêu cầu gắn giỏ hàng mà không thành công, DỪNG LẠI NGAY để tránh đăng video trần
                if attach_product and not product_attached:
                    err_msg = f"Không thể gắn giỏ hàng TikTok Shop với sản phẩm '{target_ptitle or target_pid}'! Hệ thống dừng quy trình để bảo vệ kênh (tránh đăng video trần không giỏ hàng)."
                    logger.error(err_msg)
                    err_screenshot = f"{screenshot_dir}/product_attach_failed_{timestamp}.png"
                    await page.screenshot(path=err_screenshot)
                    await browser.close()
                    return {
                        "success": False,
                        "error": err_msg,
                        "screenshot": err_screenshot
                    }

                # Bước 4: Điền Caption và Hashtags bằng keyboard.insert_text (KHÔNG dùng .fill() trên Draft.js contenteditable để tránh hỏng React VDOM)
                if caption:
                    logger.info("Đang điền Caption và Hashtags...")
                    desc_box = page.locator('div[contenteditable="true"]').first
                    if await desc_box.count() > 0:
                        await desc_box.scroll_into_view_if_needed()
                        await page.wait_for_timeout(500)
                        await desc_box.click()
                        await page.wait_for_timeout(300)
                        await page.keyboard.press("Control+A")
                        await page.wait_for_timeout(200)
                        await page.keyboard.press("Backspace")
                        await page.wait_for_timeout(400)
                        real_tags = await self._type_caption_with_hashtags(page, caption)
                        want_tags = len(set(t.lower() for t in re.findall(r"#[^\s#]+", caption)))
                        print(f"[HTML Check 7.1] Hashtag thật: {real_tags}/{want_tags}")
                        if real_tags < want_tags:
                            logger.warning(f"Chỉ {real_tags}/{want_tags} hashtag thành hashtag thật (phần còn lại là tag mới, TikTok sẽ tự nhận khi đăng)")
                        await page.wait_for_timeout(500)
                        # Đóng popup gợi ý hashtag (nếu còn mở) để nó không che/ăn nhầm cú bấm nút Đăng
                        await page.keyboard.press("Escape")
                        await page.locator('text=/^(Details|Chi tiết)$/').first.click(force=True) if await page.locator('text=/^(Details|Chi tiết)$/').count() > 0 else None
                        await page.wait_for_timeout(500)
                        filled_text = await desc_box.inner_text()
                        print(f"[HTML Check 7] OK -> Đã điền Caption ({len(filled_text.strip())} ký tự): {filled_text.strip()[:70]}...")

                # Bước 5: Hẹn giờ đăng trực tiếp trên máy chủ TikTok (Lên lịch chuẩn xác 100%)
                is_scheduled = False
                clicked_submit = False
                if schedule_datetime:
                    try:
                        from django.utils import timezone
                        import zoneinfo
                        vn_tz = zoneinfo.ZoneInfo("Asia/Ho_Chi_Minh")
                        if timezone.is_aware(schedule_datetime):
                            target_dt = schedule_datetime.astimezone(vn_tz)
                        else:
                            target_dt = schedule_datetime.replace(tzinfo=vn_tz)
                        now_vn = timezone.now().astimezone(vn_tz)
                        is_future = target_dt > now_vn
                    except Exception:
                        target_dt = schedule_datetime
                        is_future = True

                    if is_future:
                        target_day = target_dt.day
                        target_month = target_dt.month
                        target_year = target_dt.year
                        target_h = target_dt.hour
                        target_m = round(target_dt.minute / 5) * 5
                        if target_m >= 60:
                            target_m = 55
                        target_time_str = f"{target_h:02d}:{target_m:02d}"
                        print(f"[HTML Check 8] Bắt đầu cài đặt Lên lịch: Ngày {target_day}/{target_month}/{target_year} lúc {target_time_str}")

                        # Bật radio Lên lịch qua JS (Hỗ trợ cả radio input và container click)
                        await page.evaluate('''() => {
                            const radio = document.querySelector('input.Radio__input[value="schedule"], input[value="schedule"]');
                            if (radio) {
                                radio.click();
                                radio.dispatchEvent(new MouseEvent('click', { bubbles: true }));
                            }
                            const cancelBtn = Array.from(document.querySelectorAll('button')).find(b => (b.textContent.trim() === 'Hủy' || b.textContent.trim() === 'Cancel') && b.closest('div[role="dialog"]'));
                            if (cancelBtn) cancelBtn.click();
                        }''')
                        await page.wait_for_timeout(2000)

                        # 1. CHỌN NGÀY (DatePicker__day có aria-label đầy đủ; tự lật tháng, rồi đọc lại để xác nhận)
                        expected_date = f"{target_dt.strftime('%b')} {target_day}, {target_year}"
                        date_trigger = page.locator('div[role="combobox"][aria-label="Select date"], .Picker__trigger:has-text(",")').first
                        cur_date_text = (await date_trigger.inner_text()).strip() if await date_trigger.count() > 0 else ""
                        if cur_date_text != expected_date:
                            await inject_kill_overlays(page)
                            await date_trigger.scroll_into_view_if_needed()
                            value_el = date_trigger.locator('.Picker__value')
                            await (value_el if await value_el.count() > 0 else date_trigger).first.click()
                            await page.wait_for_timeout(1200)
                            day_btn = page.locator(
                                f'div[role="gridcell"][id$="-day-{target_day}"] button.DatePicker__day'
                                ':not([data-outside="true"]):not([data-disabled="true"])'
                            ).first
                            for _ in range(12):
                                if await day_btn.count() > 0:
                                    break
                                nxt = page.locator('button[aria-label*="Next" i], button[aria-label*="Tiếp" i]').first
                                if await nxt.count() == 0:
                                    break
                                await nxt.click(force=True)
                                await page.wait_for_timeout(500)
                            print(f"[HTML Check 8.1] Nút ngày tìm thấy: {await day_btn.count()}")
                            if await day_btn.count() > 0:
                                await day_btn.click(force=True)
                                await page.wait_for_timeout(1000)
                            cur_date_text = (await date_trigger.inner_text()).strip()
                        print(f"[HTML Check 8.1] Ngày trên lịch: '{cur_date_text}' (mong muốn '{expected_date}')")
                        if cur_date_text != expected_date:
                            raise RuntimeError(f"Không chọn được ngày hẹn: TikTok hiển thị '{cur_date_text}', cần '{expected_date}'")

                        # 2. CHỌN GIỜ & PHÚT CHUẨN XÁC 100% VỚI TIMEPICKER POPOVER
                        time_trigger = page.locator('div[role="combobox"][aria-label="Select time"], .Picker__trigger:has-text(":")').first
                        if await time_trigger.count() > 0:
                            try:
                                await time_trigger.click(force=True)
                                await page.wait_for_timeout(1200)
                                
                                # Chọn Giờ (TimePicker column 1)
                                await page.evaluate('''(h) => {
                                    const btn = document.querySelector(`button.TimePicker__item[aria-label="Hours ${h}"], button.TimePicker__item[aria-label="Giờ ${h}"]`);
                                    if (btn) {
                                        btn.scrollIntoView({ block: 'center' });
                                        btn.click();
                                    }
                                }''', f"{target_h:02d}")
                                await page.wait_for_timeout(800)

                                # Chọn Phút (TimePicker column 2)
                                await page.evaluate('''(m) => {
                                    const btn = document.querySelector(`button.TimePicker__item[aria-label="Minutes ${m}"], button.TimePicker__item[aria-label="Phút ${m}"]`);
                                    if (btn) {
                                        btn.scrollIntoView({ block: 'center' });
                                        btn.click();
                                    }
                                }''', f"{target_m:02d}")
                                await page.wait_for_timeout(1000)

                                # Đóng Popover bằng Escape
                                await page.keyboard.press("Escape")
                                await page.wait_for_timeout(800)

                                selected_time_text = (await time_trigger.inner_text()).strip()
                                print(f"[HTML Check 8.2] OK -> Đã chọn thời điểm phát sóng: {selected_time_text}")
                                is_scheduled = selected_time_text.startswith(target_time_str) or target_time_str in selected_time_text
                                if not is_scheduled:
                                    logger.error(f"Giờ hẹn không khớp: mong muốn {target_time_str}, TikTok hiển thị '{selected_time_text}'")
                            except Exception as ex_t:
                                logger.warning(f"Lỗi chọn giờ: {ex_t}")

                # Kiểm tra lại ảnh bìa trước khi đăng: gắn sản phẩm / điền caption / hẹn giờ có thể làm TikTok đặt lại bìa
                if cover_path and os.path.exists(cover_path):
                    try:
                        if os.environ.get("BEBAT_DEBUG_COVER"):
                            await (page.locator("text=Edit cover").first).scroll_into_view_if_needed()
                            await page.wait_for_timeout(800)
                            await page.screenshot(path="/tmp/cover_stage75.png")
                        still_ok = False
                        for _ in range(12):  # thumbnail có thể trống tạm thời khi TikTok nạp lại
                            now_sig = await self._cover_thumb_sig(page)
                            if cover_applied and cover_sig_ok is not None and self._img_diff(now_sig, cover_sig_ok) <= 0.06:
                                still_ok = True
                                break
                            await page.wait_for_timeout(1000)
                        if not still_ok:
                            print("[HTML Check 7.5] Ảnh bìa bị đặt lại hoặc chưa áp dụng -> áp dụng lại trước khi đăng")
                            cover_applied = await self._apply_cover(page, cover_path)
                            await inject_kill_overlays(page)
                        print(f"[HTML Check 7.5] Ảnh bìa trước khi đăng: {'OK' if cover_applied else 'KHÔNG áp dụng được'}")
                    except Exception as ex_cv:
                        logger.warning(f"Kiểm tra lại ảnh bìa lỗi: {ex_cv}")

                # Bước 6: Đợi video upload & kiểm tra bản quyền hoàn tất
                logger.info("Chờ kiểm tra bản quyền và xử lý video...")
                await page.wait_for_timeout(4000)

                # Chụp screenshot trạng thái đã sẵn sàng
                ready_screenshot = f"{screenshot_dir}/ready_{timestamp}.png"
                await page.screenshot(path=ready_screenshot)
                logger.info(f"Đã chụp ảnh màn hình sẵn sàng: {ready_screenshot}")

                if dry_run:
                    logger.info("Chế độ DRY-RUN (Mô phỏng): Dừng trước khi bấm xuất bản chính thức.")
                    await browser.close()
                    return {
                        "success": True,
                        "status": "SCHEDULED" if is_scheduled else "READY_TO_POST",
                        "is_scheduled": is_scheduled,
                        "product_attached": product_attached,
                        "product_title": attached_product_title,
                        "cover_applied": cover_applied,
                        "message": f"Mô phỏng thành công! Video đã sẵn sàng trên TikTok Studio (Sản phẩm: {attached_product_title or 'Chưa gắn'}).",
                        "screenshot": ready_screenshot,
                        "dry_run": True,
                    }

                # Bước 7: Bấm nút ĐĂNG hoặc LÊN LỊCH
                if schedule_datetime and not is_scheduled:
                    raise RuntimeError("Không thể chọn thời gian Lên lịch trên TikTok Studio. Hệ thống chủ động dừng để tránh xuất bản nhầm thành 'Đăng ngay hôm nay'!")

                logger.info(f"Đang tiến hành bấm nút xuất bản (chế độ: {'LÊN LỊCH' if is_scheduled else 'ĐĂNG NGAY'})...")
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await page.wait_for_timeout(1000)

                # CHỈ chọn đúng nút xuất bản của form. TUYỆT ĐỐI không dùng has-text("Post"/"Đăng"):
                # nó khớp mục menu "Posts"/"Bài đăng" ở thanh bên -> bấm nhầm rời trang -> hiện hộp thoại "Thoát?".
                submit_btn = page.locator('button[data-e2e="post_video_button"]').first
                if await submit_btn.count() == 0:
                    submit_btn = page.get_by_role(
                        "button", name=re.compile(r"^\s*(Đăng|Post|Lên lịch|Schedule)\s*$", re.IGNORECASE)
                    ).last

                # Chờ nút submit sẵn sàng (enabled) tối đa 25s
                for _ in range(25):
                    if await submit_btn.count() > 0 and await submit_btn.is_enabled():
                        break
                    await page.wait_for_timeout(1000)

                if await submit_btn.count() == 0 or not await submit_btn.is_enabled():
                    raise RuntimeError("Không tìm thấy nút Đăng/Lên lịch (hoặc nút vẫn bị khóa). Dừng, không bấm nút nào khác.")

                await submit_btn.scroll_into_view_if_needed()
                await page.wait_for_timeout(800)
                btn_text = (await submit_btn.inner_text()).strip()
                print(f"[HTML Check 8] Nút submit sẵn sàng ('{btn_text}'), tiến hành click...")
                await submit_btn.click()
                clicked_submit = True
                logger.info("Đã bấm nút xuất bản trên TikTok Studio")

                await page.wait_for_timeout(3000)

                # Hộp thoại "Bạn có chắc muốn thoát?" = đã bấm nhầm -> bấm Hủy/Cancel, KHÔNG bấm Thoát, rồi báo lỗi
                leave_dlg = page.locator('div[role="dialog"]:has-text("thoát"), div[role="dialog"]:has-text("Leave"), div[role="dialog"]:has-text("Exit"), div[role="dialog"]:has-text("discard")').first
                if await leave_dlg.count() > 0 and await leave_dlg.is_visible():
                    cancel = leave_dlg.locator('button:text-is("Hủy"), button:text-is("Cancel"), button:text-is("Stay")').first
                    if await cancel.count() > 0:
                        await cancel.click()
                    raise RuntimeError("Hộp thoại 'Bạn có chắc muốn thoát?' xuất hiện: đã bấm nhầm nút rời trang, bài CHƯA được đăng.")

                # Popup xác nhận "Continue to post?" (TikTok còn đang kiểm tra nội dung) -> bấm "Post now".
                # Hộp thoại này KHÔNG có role="dialog" nên tìm theo vai trò + tên nút CHÍNH XÁC, không bao giờ bấm Thoát/Discard/Cancel.
                confirm_btn = page.get_by_role(
                    "button",
                    name=re.compile(r"^\s*(Post now|Đăng ngay|Post anyway|Vẫn đăng|Continue|Tiếp tục|Confirm|Xác nhận)\s*$", re.IGNORECASE),
                )
                for _ in range(10):
                    if "/tiktokstudio/content" in page.url:
                        break
                    if await confirm_btn.count() > 0 and await confirm_btn.first.is_visible():
                        print("[HTML Check 8.1] Popup xác nhận (đang kiểm tra nội dung) -> bấm Post now...")
                        await confirm_btn.first.click()
                        await page.wait_for_timeout(2500)
                        break
                    await page.wait_for_timeout(1000)

                # Chờ TikTok xác nhận đã nhận bài: chuyển sang trang quản lý nội dung hoặc hiện thông báo thành công
                submitted_ok = False
                for _ in range(40):
                    if "/tiktokstudio/content" in page.url or await page.locator('text=/Your video (is being|has been) (uploaded|scheduled)|Video published|Video scheduled|đã được (đăng|lên lịch)/i').count() > 0:
                        submitted_ok = True
                        break
                    await page.wait_for_timeout(1000)
                print(f"[HTML Check 9] URL sau khi đăng: {page.url} (xác nhận={submitted_ok})")
                if not submitted_ok:
                    raise RuntimeError("Đã bấm xuất bản nhưng TikTok không xác nhận (không chuyển trang/không có thông báo). Không coi là thành công.")

                final_screenshot = f"{screenshot_dir}/submitted_{timestamp}.png"
                await page.screenshot(path=final_screenshot)

                await browser.close()
                return {
                    "success": True,
                    "status": "SCHEDULED" if is_scheduled else "COMPLETED",
                    "is_scheduled": is_scheduled,
                    "product_attached": product_attached,
                    "product_title": attached_product_title,
                    "cover_applied": cover_applied,
                    "message": "🎉 Đã xuất bản video thành công lên TikTok Studio kèm giỏ hàng!",
                    "screenshot": final_screenshot,
                }

            except Exception as e:
                err_screenshot = f"{screenshot_dir}/error_{timestamp}.png"
                try:
                    await page.screenshot(path=err_screenshot)
                except Exception:
                    pass
                await browser.close()
                logger.error(f"Lỗi tự động hóa TikTok Studio: {e}", exc_info=True)
                return {
                    "success": False,
                    "error": str(e),
                    "screenshot": err_screenshot,
                    "submitted": locals().get("clicked_submit", False),
                }

    def publish(
        self,
        video_path: str,
        caption: str = "",
        product_id: str = "",
        product_title: str = "",
        product_query: str = "",
        schedule_datetime: Optional[datetime] = None,
        dry_run: bool = False,
        attach_product: bool = False,
        max_attempts: int = 3,
        cover_path: str = "",
    ) -> Dict[str, Any]:
        """Phương thức đồng bộ (Synchronous wrapper) để gọi từ Django views, tasks hoặc Celery.
        Tự thử lại tối đa `max_attempts` lần với lỗi tạm thời. KHÔNG thử lại sau khi đã bấm xuất bản
        (tránh đăng trùng) hay khi cần đăng nhập lại."""
        result: Dict[str, Any] = {"success": False, "error": "Chưa chạy"}
        for attempt in range(1, max_attempts + 1):
            with profile_lock(self.profile_dir):
                result = asyncio.run(
                    self._async_publish(
                        video_path=video_path,
                        caption=caption,
                        product_id=product_id,
                        product_title=product_title,
                        product_query=product_query,
                        schedule_datetime=schedule_datetime,
                        dry_run=dry_run,
                        attach_product=attach_product,
                        cover_path=cover_path,
                    )
                )
            if result.get("success"):
                return result
            err = str(result.get("error", ""))
            if result.get("submitted") or "đăng nhập" in err.lower() or "không tìm thấy file" in err.lower():
                return result
            logger.warning(f"TikTok Studio lần {attempt}/{max_attempts} thất bại: {err}")
            time.sleep(3 * attempt)
        return result
