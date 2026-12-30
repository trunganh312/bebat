import os
import tempfile
import re
import time
import asyncio
import logging
from datetime import datetime
from typing import Dict, Any, Optional

from .browser_base import BrowserAutomatorBase, profile_lock

logger = logging.getLogger(__name__)

PROFILES_ROOT = os.path.expanduser("~/.bebat/shopee_profiles")
UPLOAD_URL = "https://banhang.shopee.vn/creator-center/video-upload/upload"


class ShopeeVideoAutomator(BrowserAutomatorBase):
    """Tự động hóa đăng Shopee Video qua Kênh Người Bán (banhang.shopee.vn). Mỗi shop 1 profile đăng nhập riêng."""

    def __init__(self, headless: bool = True, browser_channel=None, profile_key: str = "default"):
        super().__init__(headless=headless, browser_channel=browser_channel, profile_key=profile_key, root=PROFILES_ROOT)

    @staticmethod
    async def _logged_in(context, page) -> bool:
        """Đã đăng nhập khi có cookie phiên người bán và không đứng ở trang đăng nhập (accounts.shopee.vn)."""
        # Chỉ coi là đã đăng nhập khi TRANG THẬT nằm ở banhang (không bị chuyển sang accounts.shopee).
        # Cookie cũ còn sót lại không đủ: Shopee vẫn giữ cookie khi phiên đã hết hạn.
        url = page.url.lower()
        return "banhang.shopee.vn" in url and "accounts.shopee" not in url and "/login" not in url

    async def _async_connect(self, timeout_s: int = 300) -> Dict[str, Any]:
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            context, err = await self._open_context(p, headless=False)
            if context is None:
                return {"success": False, "error": err}
            try:
                page = await context.new_page()
                await page.goto(UPLOAD_URL, wait_until="domcontentloaded", timeout=45000)
                await page.wait_for_timeout(6000)  # đợi Shopee chuyển hướng (nếu chưa đăng nhập)
                if not await self._logged_in(context, page):
                    print("[LOGIN] Vui lòng đăng nhập KÊNH NGƯỜI BÁN SHOPEE của shop này trong cửa sổ vừa mở (quét mã QR cho nhanh)...")
                    for _ in range(timeout_s):
                        if await self._logged_in(context, page) and "banhang.shopee.vn" in page.url:
                            break
                        await page.wait_for_timeout(1000)
                if not await self._logged_in(context, page):
                    return {"success": False, "error": f"Hết thời gian chờ đăng nhập Shopee ({timeout_s // 60} phút)."}
                await page.wait_for_timeout(2000)  # để phiên kịp ghi xuống profile
                return {"success": True, "message": "Đã kết nối Kênh Người Bán Shopee cho shop này. Phiên đăng nhập đã được lưu."}
            finally:
                await context.close()

    def connect(self) -> Dict[str, Any]:
        """Mở cửa sổ trình duyệt để người dùng tự đăng nhập Shopee Seller cho shop (1 lần)."""
        with profile_lock(self.profile_dir):
            return asyncio.run(self._async_connect())

    def is_connected(self) -> bool:
        """Kiểm tra thật (không mở cửa sổ): mở trang đăng video bằng phiên của shop, xem có bị chuyển sang đăng nhập không."""
        async def _check():
            from playwright.async_api import async_playwright
            if not os.path.isdir(self.profile_dir):
                return False
            async with async_playwright() as p:
                context, _ = await self._open_context(p, headless=True)
                if context is None:
                    return False
                try:
                    page = await context.new_page()
                    await page.goto(UPLOAD_URL, wait_until="domcontentloaded", timeout=45000)
                    await page.wait_for_timeout(6000)
                    return await self._logged_in(context, page)
                except Exception:
                    return False
                finally:
                    await context.close()
        with profile_lock(self.profile_dir):
            return asyncio.run(_check())

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def fit_title(caption: str, limit: int = 150) -> str:
        """Shopee giới hạn tiêu đề 150 ký tự (gồm cả hashtag): cắt ở ranh giới từ, không cắt đứt hashtag."""
        text = re.sub(r"\s+", " ", caption or "").strip()
        if len(text) <= limit:
            return text
        cut = text[:limit]
        if " " in cut:
            cut = cut[: cut.rfind(" ")]
        return cut.strip()

    @staticmethod
    async def _type_title_with_hashtags(page, editor, title: str) -> int:
        """Gõ tiêu đề; mỗi #hashtag gõ phím thật rồi chọn đúng gợi ý -> hashtag thật (span[data-type=hashtag])."""
        await editor.click()
        await page.keyboard.press("Control+A")
        await page.keyboard.press("Backspace")
        for part in re.split(r"(#[^\s#]+)", title):
            if not part:
                continue
            if not part.startswith("#"):
                await page.keyboard.insert_text(part)
                continue
            await page.keyboard.type(part, delay=35)
            picked = False
            items = page.locator('[class*="CaptionInput---searchItem"]')
            for _ in range(8):
                await page.wait_for_timeout(500)
                n = await items.count()
                if n == 0:
                    continue
                for i in range(n):
                    first = ((await items.nth(i).inner_text()).strip().splitlines() or [""])[0].strip()
                    if first.lower() == part.lower():
                        await items.nth(i).click()
                        picked = True
                        break
                break
            if picked:
                await page.wait_for_timeout(300)
            else:
                await page.keyboard.press("Escape")
            await page.keyboard.insert_text(" ")
        return await editor.locator('span[data-type="hashtag"]').count()

    @staticmethod
    def _norm(text: str) -> str:
        return re.sub(r"[\s,.;:()\-]+", " ", (text or "").lower()).strip()

    @staticmethod
    async def _apply_cover_frame(page, ratio: float) -> bool:
        """Shopee không cho tải ảnh bìa: chọn đúng khung hình đẹp nhất (theo tỉ lệ thời gian) trong dải khung của video."""
        try:
            await page.locator("text=/Chỉnh sửa Ảnh/").first.click(timeout=15000)
            bars = page.locator('[class*="FrameModal---frameBar"]')
            await bars.first.wait_for(state="visible", timeout=15000)
            n = await bars.count()
            idx = max(0, min(n - 1, int(round(max(0.0, min(1.0, ratio)) * (n - 1)))))
            await bars.nth(idx).click()
            await page.wait_for_timeout(800)
            await page.get_by_role("button", name="Xác nhận", exact=True).last.click(timeout=10000)
            for _ in range(15):
                if await bars.count() == 0 or not await bars.first.is_visible():
                    await page.wait_for_timeout(800)
                    return True
                await page.wait_for_timeout(1000)
            return False
        except Exception as e:
            logger.warning(f"Không chọn được ảnh bìa Shopee: {e}")
            try:
                await page.keyboard.press("Escape")
            except Exception:
                pass
            return False

    @staticmethod
    async def _pick_product(page, product_id: str, product_title: str) -> str:
        """
        Mở hộp thoại 'Thêm sản phẩm' và tick đúng sản phẩm: ưu tiên khớp mã sản phẩm Shopee (data-row-key),
        sau đó mới khớp theo tên. Không thấy -> raise kèm danh sách gợi ý (không bao giờ chọn đại sản phẩm khác).
        """
        await page.locator("text=/Thêm sản phẩm/").first.click()
        search = page.locator('input[placeholder*="Tìm kiếm tên sản phẩm"]').first
        await search.wait_for(state="visible", timeout=15000)
        await page.wait_for_selector("tr.eds-react-table-row", timeout=15000)
        pid = (product_id or "").strip()
        rows = page.locator("tr.eds-react-table-row")

        async def find_row():
            n = await rows.count()
            seen = []
            for i in range(n):
                row = rows.nth(i)
                key = (await row.get_attribute("data-row-key")) or ""
                name = ShopeeVideoAutomator._norm(await row.inner_text())
                seen.append((key, name[:70]))
                if pid and key == pid:
                    return row, seen
            want = ShopeeVideoAutomator._norm(product_title)
            if want:
                for i in range(n):
                    if want in ShopeeVideoAutomator._norm(await rows.nth(i).inner_text()):
                        return rows.nth(i), seen
            return None, seen

        target, seen = await find_row()
        if target is None and (product_title or "").strip():
            await search.fill(product_title.strip())
            await page.locator('button:has-text("Áp dụng")').first.click()
            await page.wait_for_timeout(2500)
            target, seen2 = await find_row()
            seen = seen2 or seen
        if target is None:
            await page.keyboard.press("Escape")
            hint = "; ".join(f"{k}: {n}" for k, n in seen[:6])
            raise RuntimeError(f"Không tìm thấy sản phẩm Shopee (ID '{pid}', tên '{product_title}'). Một số sản phẩm của shop: {hint}. Điền đúng Item ID Shopee ở Cấu Hình Shop.")
        await target.locator(".eds-react-checkbox, input[type=checkbox]").first.click(force=True)
        await page.wait_for_timeout(500)
        await page.get_by_role("button", name="Xác nhận", exact=True).last.click()
        await page.wait_for_timeout(1500)
        chosen = await page.locator("text=/Thêm sản phẩm\\s*\\(\\s*\\d+\\s*\\/\\s*6\\s*\\)/").first.inner_text()
        if re.search(r"\(\s*0\s*/", chosen):
            raise RuntimeError("Đã bấm xác nhận nhưng chưa gắn được sản phẩm (vẫn 0/6).")
        return chosen.strip()

    @staticmethod
    async def _set_schedule(page, target: datetime) -> str:
        """Chọn 'Lên lịch đăng bài sau', chọn ngày + giờ (phút bước 5), đọc lại để xác nhận."""
        await page.locator('label:has-text("Lên lịch đăng bài sau")').first.click()
        await page.wait_for_timeout(800)
        want_date = target.strftime("%d-%m-%Y")
        minute = min(int(round(target.minute / 5) * 5), 55)
        want_time = f"{target.hour:02d}:{minute:02d}"

        # ---- ngày
        await page.locator(".eds-react-date-picker__input").first.click()
        await page.wait_for_timeout(800)
        for _ in range(14):
            month = (await page.locator(".eds-react-date-picker__header .date-box .month").first.inner_text()).strip()
            year = (await page.locator(".eds-react-date-picker__header .date-box .year").first.inner_text()).strip()
            # Shopee ghi "Th01".."Th12" -> so theo số, không so chuỗi
            if int(re.sub(r"\D", "", month) or 0) == target.month and year == str(target.year):
                break
            await page.locator(".eds-react-date-picker__header .btn-arrow-default:has(.icon-arrow-right)").first.click()
            await page.wait_for_timeout(400)
        clicked = await page.evaluate(
            """(d) => {
                const cells = [...document.querySelectorAll('.eds-react-date-picker__table-cell')]
                  .filter(e => !e.className.includes('disabled') && !e.className.includes('out-of-range') && e.innerText.trim() === String(d));
                if (!cells.length) return false;
                cells[0].click();
                return true;
            }""",
            target.day,
        )
        await page.wait_for_timeout(800)
        got_date = await page.locator('input[placeholder="Select Date"]').first.input_value()
        if not clicked or got_date != want_date:
            raise RuntimeError(f"Không chọn được ngày hẹn Shopee: hiển thị '{got_date}', cần '{want_date}'")

        # ---- giờ
        await page.locator(".eds-react-time-picker__input").first.click()
        await page.wait_for_timeout(800)
        lists = page.locator(".eds-react-time-picker__popup ul.time-list")
        await lists.nth(0).locator(f'.time-box:text-is("{target.hour:02d}")').first.click()
        await lists.nth(1).locator(f'.time-box:text-is("{minute:02d}")').first.click()
        await page.locator('.eds-react-time-picker__popup button:has-text("Xác nhận")').first.click()
        await page.wait_for_timeout(800)
        got_time = await page.locator('input[placeholder="Select Time"]').first.input_value()
        if got_time != want_time:
            raise RuntimeError(f"Không chọn được giờ hẹn Shopee: hiển thị '{got_time}', cần '{want_time}'")
        return f"{got_date} {got_time}"

    async def _async_publish(
        self,
        video_path: str,
        caption: str = "",
        product_title: str = "",
        schedule_datetime: Optional[datetime] = None,
        dry_run: bool = False,
        product_id: str = "",
        cover_time_ratio: Optional[float] = None,
    ) -> Dict[str, Any]:
        from playwright.async_api import async_playwright

        if not os.path.exists(video_path):
            return {"success": False, "error": f"Không tìm thấy file video: {video_path}"}

        shot_dir = os.path.join(tempfile.gettempdir(), "shopee_video_runs")
        os.makedirs(shot_dir, exist_ok=True)
        ts = int(time.time())
        clicked_submit = False

        async with async_playwright() as p:
            context, err = await self._open_context(p, headless=self.headless)
            if context is None:
                return {"success": False, "error": err}
            try:
                page = await context.new_page()
                await page.goto(UPLOAD_URL, wait_until="domcontentloaded", timeout=45000)
                await page.wait_for_timeout(3000)

                if not await self._logged_in(context, page):
                    if self.headless:
                        return {"success": False, "error": "Shopee yêu cầu đăng nhập. Hãy kết nối Kênh Người Bán Shopee cho shop (cửa sổ đăng nhập) rồi đăng lại."}
                    print("[LOGIN] Vui lòng đăng nhập Kênh Người Bán Shopee của shop trong cửa sổ vừa mở (chờ tối đa 5 phút)...")
                    for _ in range(300):
                        if await self._logged_in(context, page) and "banhang.shopee.vn" in page.url:
                            break
                        await page.wait_for_timeout(1000)
                    if not await self._logged_in(context, page):
                        return {"success": False, "error": "Hết thời gian chờ đăng nhập Shopee (5 phút)."}
                    await page.goto(UPLOAD_URL, wait_until="domcontentloaded", timeout=45000)
                    await page.wait_for_timeout(3000)

                # 1. Upload video
                await page.locator("input[type=file]").first.set_input_files(video_path)
                await page.wait_for_selector("text=Tải thành công", timeout=180000)
                await page.wait_for_timeout(1500)
                print("[Shopee 1] Đã tải video lên")

                # Ảnh bìa: chọn khung hình đẹp nhất đã chấm điểm (khung thật của video)
                cover_applied = False
                if cover_time_ratio is not None:
                    cover_applied = await self._apply_cover_frame(page, float(cover_time_ratio))
                    print(f"[Shopee 1.5] Ảnh bìa: {'đã chọn khung đẹp nhất' if cover_applied else 'KHÔNG chọn được (dùng khung mặc định của Shopee)'}")

                # 2. Tiêu đề + hashtag thật
                title = self.fit_title(caption)
                editor = page.locator('[class*="CaptionInput---editor"]').first
                real_tags = await self._type_title_with_hashtags(page, editor, title)
                want_tags = len(set(t.lower() for t in re.findall(r"#[^\s#]+", title)))
                print(f"[Shopee 2] Tiêu đề {len(title)}/150 ký tự, hashtag thật {real_tags}/{want_tags}")
                await page.keyboard.press("Escape")

                # 3. Sản phẩm
                product_label = ""
                if (product_title or "").strip() or (product_id or "").strip():
                    product_label = await self._pick_product(page, product_id, product_title)
                    print(f"[Shopee 3] Đã gắn sản phẩm: {product_label}")

                # 4. Thời gian đăng
                scheduled_label = ""
                if schedule_datetime:
                    scheduled_label = await self._set_schedule(page, schedule_datetime)
                    print(f"[Shopee 4] Đã hẹn giờ: {scheduled_label}")

                ready = f"{shot_dir}/ready_{ts}.png"
                await page.screenshot(path=ready, full_page=True)
                if dry_run:
                    return {"success": True, "status": "SCHEDULED" if schedule_datetime else "READY_TO_POST", "is_scheduled": bool(schedule_datetime),
                            "product_attached": bool(product_label), "cover_applied": cover_applied, "message": "Mô phỏng Shopee thành công (chưa bấm Đăng).", "screenshot": ready, "dry_run": True}

                # 5. Bấm Đăng (đúng nút, không phải 'Lưu bản nháp')
                submit = page.get_by_role("button", name="Đăng", exact=True).last
                if await submit.count() == 0 or not await submit.is_enabled():
                    raise RuntimeError("Không thấy nút Đăng (hoặc đang bị khóa).")
                await submit.click()
                clicked_submit = True
                print("[Shopee 5] Đã bấm Đăng")

                # 6. Popup xác nhận (chỉ các nút cho phép) + chờ Shopee xác nhận
                ok = False
                for _ in range(40):
                    if "/video-upload/upload" not in page.url:
                        ok = True
                        break
                    # Tuyệt đối không có "Đăng" (trùng nút đăng chính -> đăng 2 lần) và không có Hủy/Lưu bản nháp
                    confirm = page.get_by_role("button", name=re.compile(r"^(Xác nhận|Tiếp tục|Vẫn đăng|Đăng ngay)$"))
                    if await confirm.count() > 0 and await confirm.first.is_visible():
                        await confirm.first.click()
                        await page.wait_for_timeout(1500)
                        continue
                    if await page.locator("text=/đăng (thành công|bài thành công)|đã lên lịch|lên lịch thành công/i").count() > 0:
                        ok = True
                        break
                    await page.wait_for_timeout(1000)
                final = f"{shot_dir}/submitted_{ts}.png"
                await page.screenshot(path=final)
                print(f"[Shopee 6] URL sau khi đăng: {page.url} (xác nhận={ok})")
                if not ok:
                    raise RuntimeError("Đã bấm Đăng nhưng Shopee không xác nhận (không chuyển trang / không có thông báo). Không coi là thành công.")
                return {"success": True, "status": "SCHEDULED" if schedule_datetime else "COMPLETED", "is_scheduled": bool(schedule_datetime),
                        "product_attached": bool(product_label), "cover_applied": cover_applied, "message": "Đã đăng Shopee Video thành công.", "screenshot": final}
            except Exception as e:
                err_shot = f"{shot_dir}/error_{ts}.png"
                try:
                    await page.screenshot(path=err_shot)
                except Exception:
                    pass
                logger.error(f"Lỗi tự động hóa Shopee Video: {e}", exc_info=True)
                return {"success": False, "error": str(e), "screenshot": err_shot, "submitted": clicked_submit}
            finally:
                await context.close()

    def publish(self, video_path: str, caption: str = "", product_title: str = "", schedule_datetime: Optional[datetime] = None,
                dry_run: bool = False, max_attempts: int = 2, product_id: str = "",
                cover_time_ratio: Optional[float] = None) -> Dict[str, Any]:
        """Đồng bộ. Thử lại lỗi tạm thời, KHÔNG thử lại sau khi đã bấm Đăng (tránh đăng trùng) hay khi cần đăng nhập."""
        result: Dict[str, Any] = {"success": False, "error": "Chưa chạy"}
        for attempt in range(1, max_attempts + 1):
            with profile_lock(self.profile_dir):
                result = asyncio.run(self._async_publish(video_path, caption, product_title, schedule_datetime, dry_run, product_id, cover_time_ratio))
            if result.get("success"):
                return result
            err = str(result.get("error", ""))
            if result.get("submitted") or "đăng nhập" in err.lower() or "không tìm thấy" in err.lower():
                return result
            logger.warning(f"Shopee lần {attempt}/{max_attempts} thất bại: {err}")
            time.sleep(3 * attempt)
        return result
